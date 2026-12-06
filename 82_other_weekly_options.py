"""
ROW 82 - row 77's rule on other weekly options: BANKNIFTY, FINNIFTY and MIDCPNIFTY, each with its OWN move.

THE RULE: roadmap row 82, registered 2026-10-15 before any of these option prices was read for it; the report prints the
row as written, read from research/roadmap.md at run time.

HOW THE ROW'S WORDS WERE IMPLEMENTED (fixed before any outcome was computed; printed in the report)
    weeks      calendar weeks Monday to Sunday of r76.load_close()'s trading days (NIFTY's official calendar, as row 77
               and 82_fetch.week_days()); entry = the week's first trading day, exit = its last (a special weekend session
               in that calendar counts, as in row 77). A week belongs to the window, and to TRAIN or TEST, by its entry
               day (row 77 split by expiry; this row's periods are calendar months of weeks).
    weekly     "a week in which the instrument listed weekly options": the entry day's NSE file lists at least two
               expiries of the instrument from the entry day to 14 calendar days later (a monthly-only listing never has
               two expiries 14 days apart).
    contract   E = the nearest expiry of the instrument in the entry day's file falling after the week's calendar
               Friday. If E is more than 7 days after that Friday it is not "next week's contract": the week is skipped
               (this happens when next week's expiry was moved forward onto this week's Friday by a holiday).
    traded     a contract traded that day if its NSE contracts count is above zero and its NSE close above zero. Prices
               are NSE's daily close.
    move       on the entry day, in E's own chain: of the strikes where both the call and the put traded, the one where
               |call - put| is smallest (a tie goes to the lower strike); F = K + call - put; m = (call + put) /
               (0.7979 x F).
    strikes    put: the traded put strike nearest F exp(-1.5 m); call: the traded call strike nearest F exp(+1.5 m); a
               tie goes to the lower strike; no distance cap.
    buyback    at the exit close: NSE close if the contract traded that day; else NSE settlement if the row is there
               and above zero; else (absent from the file) r77.bs_price(F_exit, K, days left / 365, 1.25 x m /
               sqrt(entry days to expiry / 365)), which is the entry move scaled to the days left x 1.25, floored at
               intrinsic and Rs 0.05. F_exit = the exit day's parity forward of E found the same way (if no strike
               has both legs traded: the same on settlement prices; then UDiFF's underlying price).
    cost       per leg costs.option_round_trip(sale x u, buyback x u, legs=1) + 2 x half-spread x u, u units:
               u = 100,000 / F (Rs 1 lakh of index notional at the entry) or a fixed lot (15 BANKNIFTY, 65 NIFTY).
    grade      on the per-Rs-1-lakh series: BANKNIFTY TEST mean above zero with t above 2 AND TRAIN mean above zero.
               The per-lot-of-15 series is shown beside it; if the two disagree the report says so.
    t          mean / (standard deviation / sqrt(n)), standard deviation with n - 1.
    break-even the half-spread at which the period's mean is zero: mean(P&L with no spread) / mean(4 x u), Rs a unit.
    sizing     lots of 15 on the test capital with mclib.size_on_capital: margin 11% of notional per strangle lot (row 76's
               naked-strangle assumption, not a SPAN run), averaged over the TEST weeks; TEST mean a week; worst run
               over the whole BANKNIFTY record.
    NIFTY      the same steps on data/options/nifty_daily_panel.csv.gz (a band of strikes around the index), weeks
               from 2019-02-11 (row 77's first week) to entry 2026-09-30; "absent from the file" = absent from the
               stored band, as in row 77. Reported beside row 77's published always-trade VIX version, paired by week.

Run:  .venv/bin/python 82_other_weekly_options.py [--save]
"""
import importlib
import re
import textwrap
from collections import Counter

import numpy as np
import pandas as pd

import costs
import mclib
from mclib import CAPITAL, DD_LIMIT, Report, rs, worst_run_rs

r76 = importlib.import_module("76_weekly_otm_selling")
r77 = importlib.import_module("77_monday_friday_strangle")
fx = importlib.import_module("82_fetch")

ROOT = mclib.ROOT
Z, ROOT2PI, SKEW = 1.5, 0.7979, 1.25
NOTIONAL = 100_000
LOTS = {"BANKNIFTY": 15, "NIFTY": 65}
HALF_SPREAD = {"BANKNIFTY": 0.20, "FINNIFTY": 0.10, "MIDCPNIFTY": 0.10, "NIFTY": 0.10}
WINDOW = {"BANKNIFTY": ("2016-06-01", "2024-11-30"), "FINNIFTY": ("2021-01-01", "2024-11-30"),
          "MIDCPNIFTY": ("2023-01-01", "2024-11-30"), "NIFTY": ("2019-02-11", "2026-09-30")}
TRAIN_END = pd.Timestamp("2020-12-31")
SINCE = pd.Timestamp("2024-01-01")
STRANGLE_MARGIN = 0.11
WEEKLY_LOOK, MAX_AFTER_FRI = 14, 7
WRAP = 140
SKIPS = ["last trading day under 3 days after the first", "entry day's prices missing", "no weekly options listed",
         "no expiry within 7 days after the Friday", "no strike with both call and put traded", "a leg had no traded strike",
         "exit day's prices missing", "no exit forward for the formula"]


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


# ----------------------------------------------------------------------------- the rule
def traded(ch):
    return ch[(ch.contracts > 0) & (ch.close > 0)]


def parity(ch, col="close", need_trade=True):
    """(K, call, put, F) at the strike of chain `ch` (one date, one expiry) where |call - put| is smallest."""
    t = traded(ch) if need_trade else ch[ch[col] > 0]
    c = t[t.type == "CE"].drop_duplicates("strike").set_index("strike")[col]
    p = t[t.type == "PE"].drop_duplicates("strike").set_index("strike")[col]
    both = c.index.intersection(p.index).sort_values()
    if len(both) == 0:
        return None
    d = (c[both] - p[both]).abs()
    K = float(d.idxmin())                          # first minimum of a sorted index: a tie goes to the lower strike
    return K, float(c[K]), float(p[K]), K + float(c[K]) - float(p[K])


def nearest_traded(ch, kind, target):
    t = traded(ch)
    t = t[t.type == kind].sort_values("strike")
    if t.empty:
        return None
    return t.iloc[int(np.argmin((t.strike - target).abs().to_numpy()))]


def exit_forward(ch):
    """The exit day's forward of E: parity on traded closes, else on settlement prices, else UDiFF's underlying."""
    if ch is None or ch.empty:
        return np.nan, "none"
    p = parity(ch)
    if p is not None:
        return p[3], "traded"
    p = parity(ch, col="settle", need_trade=False)
    if p is not None:
        return p[3], "settlement"
    u = ch.underlying.dropna()
    return (float(u.iloc[0]), "underlying") if len(u) else (np.nan, "none")


def leg_pnl(px_in, px_out, u, hs):
    """Rupees on one sold leg of u units: premium kept minus the discount broker's charges minus the half-spread both ways."""
    charges = costs.option_round_trip(px_in * u, px_out * u, legs=1)
    nospread = (px_in - px_out) * u - charges
    return nospread - 2 * hs * u, nospread


def run(sym, by_day, weeks, fetched_days, band=False):
    """One row per calendar week of the instrument's window: the trade, or the reason it was skipped."""
    lo, hi = (pd.Timestamp(x) for x in WINDOW[sym])
    hs, lot = HALF_SPREAD[sym], LOTS.get(sym)
    rows = []
    for w in weeks.itertuples():
        if not (lo <= w.entry <= hi):
            continue
        rec = {"symbol": sym, "entry": w.entry, "exit": w.exit, "skip": ""}
        rows.append(rec)
        fri = w.week.start_time.normalize() + pd.Timedelta(days=4)
        if (w.exit - w.entry).days < 3:
            rec["skip"] = SKIPS[0]
            continue
        if w.entry not in fetched_days:
            rec["skip"] = SKIPS[1]
            continue
        ch0 = by_day.get(w.entry)
        ch0 = ch0 if ch0 is not None else pd.DataFrame(columns=["expiry"])
        exps = pd.DatetimeIndex(sorted(ch0.expiry.unique()))
        if ((exps >= w.entry) & (exps <= w.entry + pd.Timedelta(days=WEEKLY_LOOK))).sum() < 2:
            rec["skip"] = SKIPS[2]
            continue
        later = exps[exps > fri]
        if len(later) == 0 or (later[0] - fri).days > MAX_AFTER_FRI:
            rec["skip"] = SKIPS[3]
            continue
        E = later[0]
        rec["expiry"] = E
        ch = ch0[ch0.expiry == E]
        par = parity(ch)
        if par is None:
            rec["skip"] = SKIPS[4]
            continue
        K0, c0, p0, F = par
        m = (c0 + p0) / (ROOT2PI * F)
        put = nearest_traded(ch, "PE", F * np.exp(-Z * m))
        call = nearest_traded(ch, "CE", F * np.exp(Z * m))
        if put is None or call is None or not m > 0:
            rec["skip"] = SKIPS[5]
            continue
        if w.exit not in fetched_days:
            rec["skip"] = SKIPS[6]
            continue
        ch1 = by_day.get(w.exit)
        E1 = E
        if ch1 is not None and E not in set(ch1.expiry):
            # AMENDED AT REVIEW (data quirk, before any outcome was computed): NSE re-dated a live contract between entry
            # and exit (MIDCPNIFTY's Wednesday-to-Monday expiry change in August 2023; the 22 Jan 2024 holiday moving
            # that Monday's expiry to the Saturday 20 Jan session). The same contract is then listed up to 3 days
            # earlier than on the entry day; it is bought back under its new date, counted as 'redated'.
            moved = [e for e in set(ch1.expiry) if E - pd.Timedelta(days=3) <= e < E and e >= w.exit]
            if moved:
                E1 = max(moved)
                rec["redated"] = True
        ch1 = ch1[ch1.expiry == E1] if ch1 is not None else None
        T0, T1 = (E - w.entry).days / 365, (E1 - w.exit).days / 365
        sig = m / np.sqrt(T0)
        rec.update({"F": F, "K_atm": K0, "straddle": c0 + p0, "m": m, "days_entry": (E - w.entry).days,
                    "days_exit": (E1 - w.exit).days})
        if band:                                   # the 1.5-move target lay beyond the strikes stored that day
            rec["band_edge"] = bool(F * np.exp(-Z * m) < ch.strike.min() or F * np.exp(Z * m) > ch.strike.max())
        F1, F1_src = np.nan, ""
        legs = {}
        for tag, row in (("put", put), ("call", call)):
            K, kind = float(row.strike), row.type
            q = None
            if ch1 is not None and not ch1.empty:
                hit = ch1[(ch1.strike == K) & (ch1.type == kind)]
                q = hit.iloc[0] if len(hit) else None
            if q is not None and q.contracts > 0 and q.close > 0:
                out, src = float(q.close), "close"
            elif q is not None and pd.notna(q.settle) and q.settle > 0:
                out, src = float(q.settle), "settlement"
            else:
                if not F1_src:
                    F1, F1_src = exit_forward(ch1)
                if not np.isfinite(F1):
                    break
                out, src = float(r77.bs_price(F1, K, T1, SKEW * sig, kind)), "formula"
            legs[tag] = (K, float(row.close), out, src)
        if len(legs) < 2:
            rec["skip"] = SKIPS[7]
            continue
        u_lakh = NOTIONAL / F
        tot, tot0, tot_lot = 0.0, 0.0, 0.0
        for tag, (K, pin, pout, src) in legs.items():
            v, v0 = leg_pnl(pin, pout, u_lakh, hs)
            rec.update({f"{tag}_K": K, f"{tag}_in": pin, f"{tag}_out": pout, f"{tag}_src": src,
                        f"{tag}_dist_m": abs(np.log(K / F)) / m, f"{tag}_lakh": v})
            tot, tot0 = tot + v, tot0 + v0
            if lot:
                tot_lot += leg_pnl(pin, pout, lot, hs)[0]
        rec.update({"F_exit": F1, "F_exit_src": F1_src, "u_lakh": u_lakh, "credit_lakh": (legs["put"][1] + legs["call"][1]) * u_lakh,
                    "pnl_lakh": tot, "pnl_lakh_nospread": tot0})
        if lot:
            rec["pnl_lot"] = tot_lot
            rec["credit_lot"] = (legs["put"][1] + legs["call"][1]) * lot
    out = pd.DataFrame(rows)
    out["half"] = np.where(out.entry <= TRAIN_END, "TRAIN", "TEST")
    out["year"] = out.entry.dt.year
    return out


# ----------------------------------------------------------------------------- data
def load_bhav():
    days = pd.read_csv(fx.DAYS, parse_dates=["date"])
    fetched = set(days.loc[days.fetched, "date"])
    ch = pd.read_csv(fx.OUT, parse_dates=["date", "expiry"])
    by = {}
    for (d, s), g in ch.groupby(["date", "symbol"]):
        by.setdefault(s, {})[d] = g
    return by, fetched, days


def load_nifty():
    p = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                    usecols=["date", "expiry", "strike", "type", "close", "settle", "contracts", "underlying"])
    p["strike"] = p.strike.astype(float)
    return {d: g for d, g in p.groupby("date")}, set(p.date.unique())


def nifty_weeks():
    c = r76.load_close()
    td = c.index[(c.index >= WINDOW["NIFTY"][0]) & (c.index <= "2026-10-04")]
    rows = [{"week": per, "entry": g.iloc[0], "exit": g.iloc[-1]}
            for per, g in pd.Series(td, index=td).groupby(td.to_period("W-SUN"))
            if per.start_time + pd.Timedelta(days=4) <= c.index.max()]     # a week the close file has not finished
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- statistics
def tstat(x):
    x = pd.Series(x).dropna()
    return x.mean() / (x.std() / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else np.nan


def breakeven(g):
    return g.pnl_lakh_nospread.mean() / (4 * g.u_lakh).mean() if len(g) else np.nan


def line(label, g, col="pnl_lakh"):
    v = g[col]
    return {"instrument and period": label, "weeks": len(v), "Rs a week": v.mean(), "t": tstat(v),
            "weeks won %": (v > 0).mean() * 100 if len(v) else np.nan, "worst week Rs": v.min(),
            "worst run Rs": worst_run_rs(v.to_numpy()),
            "premium sold Rs": (g.credit_lakh if col == "pnl_lakh" else g.credit_lot).mean(),
            "break-even half-spread Rs/unit": breakeven(g)}


# ----------------------------------------------------------------------------- report
def registered_row():
    for ln in (ROOT / "research" / "roadmap.md").read_text().splitlines():
        if ln.startswith("| 82 |"):
            return ln
    return "(row 82 not found in research/roadmap.md)"


def main():
    args = mclib.cli_args()
    rep = Report("82_other_weekly_options", "Row 82 - row 77's Monday-to-Friday strangle on BANKNIFTY, FINNIFTY and "
                 "MIDCPNIFTY", save=args.save)
    wk, _ = fx.week_days()
    by, fetched, days = load_bhav()
    res = {s: run(s, by.get(s, {}), wk, fetched) for s in fx.SYMS}
    nby, nfetched = load_nifty()
    res["NIFTY"] = run("NIFTY", nby, nifty_weeks(), nfetched, band=True)
    allw = pd.concat(res.values(), ignore_index=True)
    tr = {s: d[d.skip == ""].copy() for s, d in res.items()}
    bn = tr["BANKNIFTY"]
    write(rep, args, res, tr, bn, days)
    if args.save:
        allw.to_csv(mclib.RESULTS / "82_weeks.csv", index=False, date_format="%Y-%m-%d")
    rep.save()


def write(rep, args, res, tr, bn, days):
    btr, bte = bn[bn.half == "TRAIN"], bn[bn.half == "TEST"]
    t_te, t_tr = tstat(bte.pnl_lakh), tstat(btr.pnl_lakh)
    passes = bool(bte.pnl_lakh.mean() > 0 and t_te > 2 and btr.pnl_lakh.mean() > 0)
    passes_lot = bool(bte.pnl_lot.mean() > 0 and tstat(bte.pnl_lot) > 2 and btr.pnl_lot.mean() > 0)
    margin = float((STRANGLE_MARGIN * bte.F * LOTS["BANKNIFTY"]).mean())
    sz = mclib.size_on_capital(bte.pnl_lot.to_numpy(), margin, record_rs=bn.pnl_lot.to_numpy())
    rep.answer(passes, bte.pnl_lot.mean() * sz["risk_lots"], "week", sz["risk_dd"],
               prefix=("YES, as history (BANKNIFTY weeklies ended Nov 2024)" if passes else "NO"))
    say(rep, f"BANKNIFTY lost its weekly expiry in November 2024, so this tests the mechanism only. In the TEST years "
             f"2021-01 to 2024-11 the sale made Rs {bte.pnl_lakh.mean():+,.1f} a week per Rs 1 lakh of BANKNIFTY "
             f"(t {t_te:+.2f}) and Rs {bte.pnl_lot.mean():+,.0f} a week per lot of 15; in TRAIN, 2016-06 to 2020-12, "
             f"Rs {btr.pnl_lakh.mean():+,.1f} per Rs 1 lakh (t {t_tr:+.2f}). Row 82 {'PASSES' if passes else 'FAILS'} "
             f"its gate.")
    rep.h("What was tested, what happened, what it means")
    say(rep, "Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first "
             "appear. Every rupee figure is after the discount broker's charges (costs.py) and the stated half-spread, per Rs 1 "
             "lakh of index notional (the index value the position stands for) unless it says per lot.")
    say(rep, "What was tested. Row 77 sells NIFTY's next-week strangle (a put below the index and a call above it, "
             "both sold) at Monday's close and buys it back at Friday's close, with the distance set by India VIX. "
             "India VIX is NIFTY's alone, so here each instrument measures its own expected move from its own "
             "at-the-money straddle (the call plus the put at the strike nearest the forward), then sells the put and "
             "the call 1.5 of those moves away. Same days, same buyback, three other weekly option markets.")
    say(rep, f"What happened. BANKNIFTY, the graded instrument, made Rs {bte.pnl_lakh.mean():+,.1f} a week per Rs 1 lakh "
             f"in TEST over {len(bte)} weeks, t-stat {t_te:+.2f} (the luck-wobble count: above 2 means luck alone "
             f"rarely does it), and Rs {btr.pnl_lakh.mean():+,.1f} in TRAIN over {len(btr)} weeks. "
             + "; ".join(f"{s}: Rs {tr[s].pnl_lakh.mean():+,.1f} a week over {len(tr[s])} weeks (t {tstat(tr[s].pnl_lakh):+.2f})"
                         for s in ("FINNIFTY", "MIDCPNIFTY", "NIFTY")) + ".")
    gate_txt = ("Row 82 PASSES: TEST above zero with t above 2 and TRAIN above zero." if passes else
                "Row 82 FAILS its gate (TEST above zero with t above 2 AND TRAIN above zero): "
                + ", ".join(x for x, bad in (("TEST is not above zero", bte.pnl_lakh.mean() <= 0),
                                             ("TEST t is not above 2", not t_te > 2),
                                             ("TRAIN is not above zero", btr.pnl_lakh.mean() <= 0)) if bad) + ".")
    lot_txt = ("" if passes == passes_lot else
               f" Per lot of 15 the gate would read {'PASS' if passes_lot else 'FAIL'}; the registered grade uses the "
               f"per-Rs-1-lakh series (fixed before the run).")
    say(rep, f"What it means. {gate_txt}{lot_txt} BANKNIFTY has had no weekly expiry since November 2024, so even a "
             f"pass could not be traded today; FINNIFTY and MIDCPNIFTY lost theirs at the same time.")

    rep.h("The rule, as registered (row 82, printed as written)")
    rep.text("```\n" + "\n".join(textwrap.wrap(registered_row(), 120, break_long_words=False, break_on_hyphens=False))
             + "\n```")
    rep.h("How the row's words were implemented (fixed before any outcome was computed)")
    doc = __doc__.split("HOW THE ROW'S WORDS WERE IMPLEMENTED")[1].split("Run:")[0]
    rep.text("```\nHOW THE ROW'S WORDS WERE IMPLEMENTED" + doc.rstrip() + "\n```")
    say(rep, "A lot of 15 is a fixed unit for comparison (row 64's lot); BANKNIFTY's real lot was 40, 20, 25 and 15 at "
             "different times between 2016 and 2024. The 11% margin is an assumption, not an exchange margin (SPAN) "
             "calculation.")
    rep.h("AMENDED AT REVIEW")
    say(rep, AMENDED if AMENDED else "Nothing. No part of the registered rule was changed.")

    # ------------------------------------------------------------------ data
    rep.h("The data and the weeks")
    n_need, n_got = len(days), int(days.fetched.sum())
    say(rep, f"NSE's daily F&O file (the bhavcopy: NSE's official end-of-day price list, one row per contract) was "
             f"fetched once for each entry and exit day: {n_got} of {n_need} needed days fetched "
             f"({n_need - n_got} not fetched). Of the fetched files, {int((days.fetched & (days.rows == 0)).sum())} held no "
             f"contract of the three symbols expiring within 21 days (the weeks after the weekly contracts ended). "
             f"NIFTY uses the project's stored daily option panel instead.")
    wkend = {s: int((g.exit.dt.weekday >= 5).sum()) for s, g in tr.items()}
    say(rep, "Special weekend sessions in NSE's calendar (the 2020 Budget Saturday, Diwali evening sessions, three "
             "Saturday sessions in 2024) count as the week's last trading day, as in row 77; traded weeks that exited on "
             "one: " + ", ".join(f"{s} {k}" for s, k in wkend.items()) + ".")
    say(rep, "One row is one instrument. 'calendar weeks' counts every week of its window; each later column counts "
             "weeks skipped for that reason; 'traded' is what is left.")
    cnt = []
    for s, d in res.items():
        c = Counter(d.skip)
        row = {"instrument": s, "window": f"{WINDOW[s][0][:7]} to {WINDOW[s][1][:7]}", "calendar weeks": len(d)}
        row.update({k: c.get(k, 0) for k in SKIPS})
        row["traded"] = c.get("", 0)
        cnt.append(row)
    cnt = pd.DataFrame(cnt).set_index("instrument")
    cnt = cnt.loc[:, (cnt != 0).any(axis=0) | cnt.columns.isin(["traded", "calendar weeks"])]
    rep.table(cnt, floatfmt=".0f")
    say(rep, "What this table says: " + "; ".join(
        f"{s} traded {r['traded']} of {r['calendar weeks']} weeks" for s, r in cnt.iterrows()) +
        ". Weeks without a listed weekly contract are the start and end of each instrument's weekly era.")
    bsk = res["BANKNIFTY"]
    nob = bsk[bsk.skip == SKIPS[4]].entry.dt.strftime("%Y-%m-%d").tolist()
    say(rep, f"BANKNIFTY's weeks with no strike where both next week's call and put traded at the entry close: "
             f"{', '.join(nob) if nob else 'none'}. The rule cannot measure the move then, so it does not trade. "
             f"FINNIFTY's {int((res['FINNIFTY'].skip == SKIPS[4]).sum())} such weeks are mostly 2021-2022, when its "
             f"next-week contract hardly traded on the entry day; MIDCPNIFTY's {int((res['MIDCPNIFTY'].skip == SKIPS[4]).sum())} "
             f"are mostly its first months. Re-dated contracts bought back under their new date (AMENDED AT REVIEW): "
             f"{int(sum(d.get('redated', pd.Series(dtype=bool)).fillna(False).astype(bool).sum() for d in res.values()))}.")
    if {"2020-03-23", "2020-03-30"} <= set(nob):
        say(rep, "2020-03-23 and 2020-03-30 are the March 2020 crash weeks. BANKNIFTY's TRAIN figure does not include "
                 "them: at those Monday closes next week's contract barely traded (on 2020-03-23 one call and two puts of "
                 "the 1 April contract, at no common strike), so the rule had no move to measure. They are disclosed, "
                 "not re-priced: any price for them would be a rule chosen after seeing the result.")
    last = {k: tr[k].sort_values("entry").iloc[-1] for k in ("FINNIFTY", "MIDCPNIFTY") if len(tr[k])}
    if last:
        say(rep, "FINNIFTY's and MIDCPNIFTY's last traded weeks (" + ", ".join(
            f"{k} entry {r.entry.date()}, contract expiring {r.expiry.date()}" for k, r in last.items()) +
            ") sold the month's last contract: it was next week's contract, and a weekly expiring that week was "
            "still listed.")
    st = bn[(bn.put_src == "settlement") | (bn.call_src == "settlement")]
    for _, r in st.iterrows():
        leg = "put" if r.put_src == "settlement" else "call"
        say(rep, f"BANKNIFTY's one settlement-priced buyback: week of {r.entry.date()}, the {r[f'{leg}_K']:,.0f} {leg} sold "
                 f"at Rs {r[f'{leg}_in']:,.2f}, bought back at NSE's settlement price Rs {r[f'{leg}_out']:,.2f} with "
                 f"the forward near {r.F:,.0f} at entry; a sane price for a far out-of-the-money option.")

    say(rep, "One row is one instrument. The columns count bought-back legs (two a week) by where the buyback price came "
             "from: NSE's close (the contract traded that day), NSE's settlement price (it did not trade), or the "
             "Black-Scholes formula (the strike was absent from the file, or for NIFTY from the stored band).")
    src = []
    for s, g in tr.items():
        c = Counter(list(g.put_src) + list(g.call_src))
        src.append({"instrument": s, "legs": 2 * len(g), "close": c.get("close", 0), "settlement": c.get("settlement", 0),
                    "formula": c.get("formula", 0),
                    "sold strike at the edge of the stored band": int(g.band_edge.sum()) if "band_edge" in g else 0})
    src = pd.DataFrame(src).set_index("instrument")
    rep.table(src, floatfmt=".0f")
    say(rep, "What this table says: " + "; ".join(
        f"{s} {of(r['settlement'], r['legs'])} legs at settlement and {of(r['formula'], r['legs'])} by formula"
        for s, r in src.iterrows()) + ". The band-edge column (NIFTY only) counts weeks where the 1.5-move strike may "
        "have lain beyond the panel's stored strikes, so the nearest stored strike was sold instead.")

    # ------------------------------------------------------------------ results
    rep.h("Results per Rs 1 lakh of index notional")
    say(rep, "One row is one instrument and period. Columns: weeks traded; average rupees a week after cost per Rs 1 "
             "lakh of index notional; t-stat; share of weeks that made money; worst single week; worst losing run "
             "(the largest fall of the running total from a high, added week by week); average premium sold; and the "
             "half-spread a unit, each way, at which the period's average would be zero.")
    rows = [line("BANKNIFTY TRAIN 2016-06 to 2020-12", btr), line("BANKNIFTY TEST 2021-01 to 2024-11 (graded)", bte),
            line("BANKNIFTY whole 2016-06 to 2024-11", bn), line("BANKNIFTY since 2024", bn[bn.entry >= SINCE])]
    for s in ("FINNIFTY", "MIDCPNIFTY"):
        g = tr[s]
        rows += [line(f"{s} whole {WINDOW[s][0][:7]} to 2024-11", g), line(f"{s} since 2024", g[g.entry >= SINCE])]
    g = tr["NIFTY"]
    rows += [line("NIFTY cross-check 2019-02 to 2026-09", g), line("NIFTY cross-check since 2024", g[g.entry >= SINCE])]
    tab = pd.DataFrame(rows).set_index("instrument and period")
    rep.table(ints(tab, "weeks"), floatfmt=",.2f")
    be = breakeven(bte)
    say(rep, f"What this table says: BANKNIFTY's graded TEST weeks averaged Rs {bte.pnl_lakh.mean():+,.2f} per Rs 1 lakh "
             f"(t {t_te:+.2f}); its worst week was Rs {bn.pnl_lakh.min():+,.0f} and its worst run Rs "
             f"{worst_run_rs(bn.pnl_lakh.to_numpy()):,.0f} per Rs 1 lakh over the whole record. The TEST average "
             f"would be zero at a half-spread of Rs {be:,.2f} a unit against the Rs {HALF_SPREAD['BANKNIFTY']:.2f} "
             f"charged.")

    rep.h("BANKNIFTY per lot of 15")
    say(rep, "One row is one period. Columns as above, in rupees per lot of 15 units (a fixed unit; the lot's notional "
             "rises with the index, so later years weigh more than in the per-lakh table).")
    lots = pd.DataFrame([line("TRAIN 2016-06 to 2020-12", btr, "pnl_lot"), line("TEST 2021-01 to 2024-11", bte, "pnl_lot"),
                         line("whole 2016-06 to 2024-11", bn, "pnl_lot"),
                         line("since 2024", bn[bn.entry >= SINCE], "pnl_lot")]).set_index("instrument and period")
    lots = lots.drop(columns=["break-even half-spread Rs/unit"])
    rep.table(ints(lots, "weeks"), floatfmt=",.2f")
    say(rep, f"What this table says: per lot of 15 the TEST weeks averaged Rs {bte.pnl_lot.mean():+,.0f} (t "
             f"{tstat(bte.pnl_lot):+.2f}), TRAIN Rs {btr.pnl_lot.mean():+,.0f}; the worst week cost Rs "
             f"{-bn.pnl_lot.min():,.0f} a lot.")
    mclib.sizing_table(rep, sz, bte.pnl_lot.mean(), "week", unit="lot", what="lots of 15")

    rep.h("By year")
    say(rep, "One row is one calendar year of entry days. Columns: each instrument's average rupees a week per Rs 1 lakh "
             "after cost, and the number of weeks it traded that year.")
    yr = {}
    for s, g in tr.items():
        a = g.groupby("year").pnl_lakh.agg(["mean", "size"])
        yr[f"{s} Rs/week"] = a["mean"]
        yr[f"{s} weeks"] = a["size"]
    yr = pd.DataFrame(yr)
    shown = yr.copy()
    for c in shown.columns:
        shown[c] = [("-" if pd.isna(x) else (f"{int(x)}" if c.endswith("weeks") else f"{x:+,.1f}")) for x in yr[c]]
    rep.table(shown)
    worst_yr = yr["BANKNIFTY Rs/week"].idxmin()
    pos = int((yr["BANKNIFTY Rs/week"] > 0).sum())
    say(rep, f"What this table says: BANKNIFTY made money in {pos} of {int(yr['BANKNIFTY Rs/week'].notna().sum())} "
             f"years; its weakest year was {worst_yr} (Rs {yr.loc[worst_yr, 'BANKNIFTY Rs/week']:+,.1f} a week).")

    rep.h("BANKNIFTY's worst weeks")
    say(rep, "One row is one of BANKNIFTY's five worst weeks per Rs 1 lakh. Columns: entry and exit days, the contract's "
             "expiry, the forward F at entry, the expected move m as % of F, each strike sold with what it was sold and "
             "bought back at (Rs a unit), and the week's result per Rs 1 lakh and per lot of 15.")
    w = bn.nsmallest(5, "pnl_lakh")[["entry", "exit", "expiry", "F", "m", "put_K", "put_in", "put_out", "call_K",
                                      "call_in", "call_out", "pnl_lakh", "pnl_lot"]].copy()
    for c in ("entry", "exit", "expiry"):
        w[c] = w[c].dt.strftime("%Y-%m-%d")
    w["m"] = w.m * 100
    shown = w.rename(columns={"m": "move m %", "put_K": "put strike", "put_in": "put sold", "put_out": "put bought",
                              "call_K": "call strike", "call_in": "call sold", "call_out": "call bought",
                              "pnl_lakh": "Rs per 1 lakh", "pnl_lot": "Rs per lot of 15"})
    rep.table(shown.set_index("entry"), floatfmt=",.1f")
    say(rep, f"What this table says: the worst week, entered {w.entry.iloc[0]}, cost Rs {-w.pnl_lakh.iloc[0]:,.0f} per "
             f"Rs 1 lakh (Rs {-w.pnl_lot.iloc[0]:,.0f} a lot of 15); in a falling market the nearest put that traded "
             f"can sit much closer to the index than the 1.5-move target, and the rule sells it anyway (no cap).")

    # ------------------------------------------------------------------ NIFTY cross-check
    rep.h("NIFTY cross-check: own-straddle move against row 77's India VIX move (reported, not graded)")
    n = tr["NIFTY"].copy()
    b77 = pd.read_csv(mclib.RESULTS / "77_trades_always.csv", parse_dates=["week_start"])
    b77 = b77[b77.z == 1.5][["week_start", "strangle_fri"]].rename(columns={"week_start": "entry", "strangle_fri": "row77_lot"})
    pair = n[["entry", "pnl_lot", "pnl_lakh"]].merge(b77, on="entry", how="inner")
    say(rep, f"Row 77's published always-trade 1.5-sigma strangle (results/77_trades_always.csv, per lot of 65, its own "
             f"half-spread of Rs 0.05 a unit) against the same rule with NIFTY's own straddle move (per lot of 65, the "
             f"registered Rs 0.10 half-spread: Rs {4 * 0.05 * 65:.0f} a week more cost than row 77's). {len(pair)} weeks "
             f"are in both; {len(n) - len(pair)} only here, {len(b77) - len(pair)} only in row 77.")
    say(rep, "One row is one period of the weeks both versions traded. Columns: weeks, then each version's average "
             "rupees a week per lot of 65 and its t-stat, the average difference, and how closely the two weekly "
             "results move together (correlation, 1 = in step).")
    cr = []
    for label, g in (("all paired weeks", pair), ("2019-02 to 2023-12", pair[pair.entry < SINCE]),
                     ("since 2024", pair[pair.entry >= SINCE])):
        cr.append({"period": label, "weeks": len(g), "own move Rs/week": g.pnl_lot.mean(), "own move t": tstat(g.pnl_lot),
                   "row 77 VIX Rs/week": g.row77_lot.mean(), "row 77 t": tstat(g.row77_lot),
                   "difference Rs/week": (g.pnl_lot - g.row77_lot).mean(),
                   "difference t": tstat(g.pnl_lot - g.row77_lot), "correlation": g.pnl_lot.corr(g.row77_lot),
                   "own worst week": g.pnl_lot.min(), "row 77 worst week": g.row77_lot.min(),
                   "own worst run": worst_run_rs(g.pnl_lot.to_numpy()), "row 77 worst run": worst_run_rs(g.row77_lot.to_numpy())})
    cr = pd.DataFrame(cr).set_index("period")
    rep.table(ints(cr, "weeks"), floatfmt=",.2f")
    a = cr.loc["all paired weeks"]
    say(rep, f"What this table says: on the {int(a.weeks)} paired weeks the own-move version averaged Rs "
             f"{a['own move Rs/week']:+,.0f} a lot a week and row 77's VIX version Rs {a['row 77 VIX Rs/week']:+,.0f}; "
             f"their weekly results correlate {a.correlation:.2f}.")
    say(rep, "One row is one calendar year of the paired weeks: each version's rupees a week per lot of 65.")
    py = pair.assign(year=pair.entry.dt.year).groupby("year").agg(weeks=("pnl_lot", "size"), own_move=("pnl_lot", "mean"),
                                                                    row77_vix=("row77_lot", "mean"))
    rep.table(py, floatfmt=",.0f")
    say(rep, f"What this table says: the own-move version was ahead in {int((py.own_move > py.row77_vix).sum())} of "
             f"{len(py)} years.")

    rep.h("Files")
    say(rep, "82_fetch.py (the data step), 82_other_weekly_options.py (this report), data/options/row82_chains.csv.gz "
             "(the three symbols' option rows for every entry and exit day), results/82_fetch_days.csv (every needed day, "
             "fetched or not), results/82_weeks.csv (every instrument-week: the trade or the reason it was skipped).")


def of(k, n):
    return mclib.of(k, n)


def ints(df, col):
    """Show a count column as whole numbers (a numeric table is otherwise printed in one float format)."""
    out = df.copy()
    out[col] = [f"{int(x)}" for x in out[col]]
    return out


AMENDED = ("One data quirk, found before any outcome was computed: twice NSE changed the expiry date of a MIDCPNIFTY "
           "contract while it was held. Week of 2023-08-14: the contract sold as expiring Wednesday 23 August was listed "
           "on the exit day as expiring Monday 21 August (MIDCPNIFTY's expiry moved from Wednesday to Monday; the strike "
           "lists match). Week of 2024-01-15: the contract sold as expiring Monday 22 January expired on Saturday 20 "
           "January, the exit day, because 22 January 2024 was declared a holiday. As registered, both legs would be "
           "'absent from that day's file' with no forward to price them, and the weeks would drop. Amended: when the "
           "sold expiry is missing on the exit day, the same contract listed up to 3 days earlier is bought back. It "
           "applies to these 2 MIDCPNIFTY weeks only; no BANKNIFTY, FINNIFTY or NIFTY week is touched.")

if __name__ == "__main__":
    main()
