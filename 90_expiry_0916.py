"""
ROW 90 - the expiry-day at-the-money straddle SOLD AT THE 09:16 BAR'S OPEN, held to settlement, on SENSEX (rissin Upstox
bars) and NIFTY 2025-01 to 2026-07-24 (Dhan bars). Row 57's rule on months and an instrument it never saw.

THE ROW: research/roadmap.md row 90, registered 2026-10-15 before any expiry-day minute price was read for this rule; the
report prints it as written, read at run time.

HOW THE ROW'S WORDS ARE APPLIED (fixed before any outcome was computed; printed in the report)
    days        NIFTY: every day 2025-01-01 to 2026-07-24 on which dhan_loader's nearest weekly contract (expiry code 1, matched
                to NSE's own expiries, so holiday shifts are already in it) expires that same day. SENSEX: every day in the
                rissin Upstox file (sensex_loader.load_near('rissin'), row 70's reader) whose nearest expiry is that same day;
                the list is checked against the expiry days in BSE's daily files (row 89's list).
    clock       bars are stamped at the start of the minute: the 09:16 bar covers 09:16:00-09:16:59. Its OPEN is the first
                trade at or after 09:16:00, about 60 seconds after the open. The 09:15 bar's open is the day's first print.
    index at    NIFTY: Dhan's spot at the 09:15 stamp. Dhan's spot is the CLOSE of its minute (checked: it equals
    09:16       data/NIFTY 50_minute.csv's close), so the 09:15 stamp is the last index value before 09:16:00, within a few
                points of the 09:16 bar's open. Using the 09:16 stamp would peek up to 59 seconds ahead. SENSEX: the 09:16
                bar's open in row 70's index file (data/options/sensex/cache/codepyx23_SENSEX_index.csv.gz, to 2026-07-02).
    strike      K = the strike nearest the index at 09:16 at which BOTH the call and the put traded in the 09:16 bar (a bar
                with volume above zero; the files hold trades, not quotes, so "quoted" means "traded"); a tie goes to the
                lower strike. No distance cap (the row sets none); the gap to the nearest listed strike is reported.
    entries     GRADED: sell the call and the put at K at the 09:16 bar's open. REPORTED, NOT GRADED: the same K sold at the
                09:15 bar's open (the first print) and at the 09:17 bar's open. Same K for all three, as in row 57, so the
                entry time changes the price paid and nothing else. A day whose 09:15 or 09:17 bar at K is missing for either
                leg is left out of that reported cell only, and counted.
    settlement  the expiry-day index close, which fixes the payout: payoff = |settlement - K| a unit. NIFTY: the official
                close in data/NIFTY 50_day.csv (row 57's source); after 2026-05-19, where that file ends, the same number
                from NSE's own daily F&O file (nifty_daily_panel.csv.gz, column underlying; checked equal to the official
                close on every shared day). SENSEX: row 89's settlement (BSE's daily file, UndrlygPric), taken from
                89_sensex_expiry_straddle.build() loaded read-only; Yahoo's daily close only if row 89 has no figure.
    cost        NIFTY: costs.option_round_trip(premium x 65, payoff x 65, legs=2), plus costs.option_half_spread(minute, 0)
                a unit per leg on the entry side only (settlement is not a trade): Rs 0.125 at 09:16 and 09:17, Rs 0.50 at
                09:15. SENSEX: costs.option_round_trip_bse(premium x 20, payoff x 20, legs=2) plus a STATED Rs 0.25 a unit
                per leg on the entry side, at all three entries. Both charge exchange fees on the settlement side, which is
                not a trade (a few rupees), as rows 48, 57 and 89 did.
    gate        for each instrument: profit per expiry day after cost at the 09:16 entry above zero with t above 2.24
                (t = mean / (standard deviation / square root of the number of days)). Pooled verdict: the 09:16 entry keeps
                the edge if both cells pass; on one instrument only if one passes; no if neither.
    break-even  the half-spread at which an entry's mean is zero: mean(profit with no half-spread) / (2 legs x lot).
    sizing      the test capital; short-straddle margin ASSUMED at 13% of notional (0.13 x average index level x lot), rows 57
                and 89's assumption, not a SPAN run; risk-managed and all-in through mclib.size_on_capital.
    tie-out     row 57's own 2020-2024 day table (57_first_print.build(), loaded read-only) priced by THIS file's per-day
                code: its expiry days, its strike (re-picked here from the Kaggle chains with this file's strike picker at
                the 09:15 bar and the index's 09:15 open, row 57's rule), its 09:16 opens re-read by this file's reader, lot
                75, costs.option_half_spread('09:16', 0). It must give row 57's published 250 days, Rs +732, t 1.97.

Run:  .venv/bin/python 90_expiry_0916.py [--save] [--no-tieout]
      --save writes results/90_expiry_0916.md and results/90_trades.csv (one row per instrument and expiry day).
"""
import argparse
import importlib.util
import textwrap
import time

import numpy as np
import pandas as pd

import costs
import dhan_loader as dl
import mclib
import sensex_loader as sl
from mclib import Report, of, size_on_capital, sizing_table, worst_run_rs

ROOT = mclib.ROOT
NAME = "90_expiry_0916"
WRAP = 140
GATE_T = 2.24
ENTRIES = ("09:15", "09:16", "09:17")
GRADED = "09:16"
ENTRY_NAME = {"09:15": "09:15 open (the first print), reported", "09:16": "09:16 open, GRADED",
              "09:17": "09:17 open, reported"}
NIFTY_START, NIFTY_END = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-07-24")
PANEL = ROOT / "data" / "options" / "nifty_daily_panel.csv.gz"
YAHOO_SX = ROOT / "data" / "SENSEX_yahoo_daily.csv"
MARGIN_PCT = 0.13
SENSEX_HALF_SPREAD = 0.25
INST = {"NIFTY": dict(lot=65, step=50, rt=costs.option_round_trip, hs=lambda m: costs.option_half_spread(m, 0)),
        "SENSEX": dict(lot=20, step=100, rt=costs.option_round_trip_bse, hs=lambda m: SENSEX_HALF_SPREAD)}


def hm(s: str) -> int:
    return int(s[:2]) * 60 + int(s[3:5])


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def table(rep, df):
    """Cells exactly as formatted (tabulate is told not to re-read numbers, so the + signs stay)."""
    rep.parts.append(df.to_markdown(index=True, disable_numparse=True) + "\n")
    print(df.to_string())


def registered_row():
    for ln in (ROOT / "research" / "roadmap.md").read_text().splitlines():
        if ln.startswith("| 90 |"):
            return ln
    return "(row 90 not found in research/roadmap.md)"


def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 1 and x.std(ddof=1) > 0 else np.nan


def nearest_listed(level, step):
    lo = np.floor(level / step) * step
    return int(lo) if level - lo <= lo + step - level else int(lo + step)


# ------------------------------------------------------------------------------------------------- the per-day code
def with_minute(bars):
    ts = bars["timestamp"]
    return bars.assign(m=ts.dt.hour.to_numpy() * 60 + ts.dt.minute.to_numpy())


def pick_strike(bars, k_minute, level):
    """The strike nearest `level` at which both the call and the put traded in the bar stamped k_minute; tie -> lower."""
    at = bars[(bars["m"] == hm(k_minute)) & (bars["volume"] > 0)]
    legs = at.groupby("strike")["type"].nunique()
    cands = [int(k) for k, n in legs.items() if n == 2]
    if not cands:
        return None
    return min(cands, key=lambda k: (abs(k - level), k))


def opens_at(bars, K, minutes=ENTRIES):
    """The OPEN of each leg's traded bar at strike K in each minute; NaN when that leg did not trade in that minute."""
    b = bars[(bars["strike"] == K) & (bars["volume"] > 0)]
    lk = {(t, int(m)): float(o) for t, m, o in zip(b["type"], b["m"], b["open"])}
    return {f"{leg}_{mn}": lk.get((leg, hm(mn)), np.nan) for mn in minutes for leg in ("CE", "PE")}


def straddle_pnl(ce, pe, settle, K, lot, rt, half_spread):
    """Rs a lot after cost: sell call + put at K, hold to settlement. half_spread in Rs a unit per leg, entry side only."""
    ce, pe, settle, K = (np.asarray(v, float) for v in (ce, pe, settle, K))
    prem = (ce + pe) * lot
    pay = np.abs(settle - K) * lot
    return prem - pay - rt(prem, pay, legs=2) - 2 * half_spread * lot


def price(df, inst, entry, half_spread=None):
    c = INST[inst]
    hs = c["hs"](entry) if half_spread is None else half_spread
    return pd.Series(straddle_pnl(df[f"CE_{entry}"], df[f"PE_{entry}"], df["settle"], df["K"], c["lot"], c["rt"], hs),
                     index=df.index)


# ------------------------------------------------------------------------------------------------- the two data sets
def build_nifty():
    codes = dl.expiry_codes()
    c1 = codes[codes["expiry_code"] == 1]
    exp_days = sorted(pd.Timestamp(d) for d in c1.loc[c1["date"] == c1["expiry"], "date"]
                      if NIFTY_START <= pd.Timestamp(d) <= NIFTY_END)
    spot = dl.load_spot(NIFTY_START, NIFTY_END)
    s915 = spot[spot.index.strftime("%H:%M") == "09:15"]
    s915 = pd.Series(s915.to_numpy(float), index=s915.index.normalize())
    s916 = spot[spot.index.strftime("%H:%M") == "09:16"]
    s916 = pd.Series(s916.to_numpy(float), index=s916.index.normalize())      # the 09:16 CLOSE: a check only, never graded
    official = mclib.load_official_daily("2024-06-01")["close"]
    pan = pd.read_csv(PANEL, usecols=["date", "underlying"], parse_dates=["date"]).dropna()
    und = pan.groupby("date")["underlying"].median()
    shared = official.index.intersection(und.index)
    shared = shared[shared >= NIFTY_START]
    check = dict(days=len(shared), max_diff=float((official[shared] - und[shared]).abs().max()) if len(shared) else np.nan,
                 official_last=official.index.max())
    rows, drops = [], []
    for d in exp_days:
        if d not in s915.index:
            drops.append((d, "no index value at 09:16")); continue
        level = float(s915[d])
        bars = with_minute(dl.load_dhan(d))
        bars = bars[(bars["expiry"] == d) & (bars["m"] <= hm("09:17"))]
        K = pick_strike(bars, GRADED, level)
        if K is None:
            drops.append((d, "no strike with both legs traded in the 09:16 bar")); continue
        if d in official.index:
            S, src = float(official[d]), "NIFTY 50_day.csv official close"
        elif d in und.index:
            S, src = float(und[d]), "NSE daily F&O file, underlying"
        else:
            drops.append((d, "no settlement")); continue
        K_alt = pick_strike(bars, GRADED, float(s916[d])) if d in s916.index else None
        alt = opens_at(bars, K_alt, (GRADED,)) if K_alt is not None else {"CE_09:16": np.nan, "PE_09:16": np.nan}
        rows.append({"date": d, "level": level, "K": K, "K0": nearest_listed(level, 50), "settle": S, "settle_src": src,
                     **opens_at(bars, K), "K_alt": K_alt if K_alt is not None else np.nan,
                     "CE_alt": alt["CE_09:16"], "PE_alt": alt["PE_09:16"]})
    return pd.DataFrame(rows).set_index("date"), pd.DataFrame(drops, columns=["date", "reason"]), check


def build_sensex():
    ex = sl.expiries("rissin")
    near = ex.groupby("date")["expiry"].min()
    exp_days = sorted(pd.Timestamp(d) for d, e in near.items() if d == e)
    ix = sl.load_index()
    b16 = ix[ix.index.strftime("%H:%M") == "09:16"]
    o916 = pd.Series(b16["open"].to_numpy(float), index=b16.index.normalize())
    o916 = o916[~o916.index.duplicated()]
    m89 = load("row89", "89_sensex_expiry_straddle.py")
    r89, _, _, _ = m89.build()
    r89 = r89.set_index("date")
    y = pd.read_csv(YAHOO_SX, parse_dates=["date"]).set_index("date")["close"]
    lo, hi = min(exp_days), max(exp_days)
    bse_days = {pd.Timestamp(d) for d in r89.index if lo - pd.Timedelta(days=3) <= d <= pd.Timestamp("2026-07-31")}
    last_r = ex["date"].max()
    only_bse = {d: ("after the rissin file ends" if d > last_r else "the rissin file holds no bars of the contract "
                    "expiring that day") for d in sorted(bse_days - set(exp_days))}
    listcheck = dict(rissin=len(exp_days), bse=len(bse_days), only_rissin=sorted(set(exp_days) - bse_days),
                     only_bse=only_bse, index_last=ix.index.max())
    rows, drops = [], []
    for d in exp_days:
        if d not in o916.index:
            drops.append((d, f"no 09:16 index bar: row 70's index file ends {ix.index.max().date()}" if d > ix.index.max()
                          else "no 09:16 index bar: row 70's index file has no bars that day")); continue
        level = float(o916[d])
        bars = with_minute(sl.load_near("rissin", d))
        bars = bars[(bars["expiry"] == d) & (bars["m"] <= hm("09:17"))]
        K = pick_strike(bars, GRADED, level)
        if K is None:
            drops.append((d, "no strike with both legs traded in the 09:16 bar")); continue
        if d in r89.index:
            S, src = float(r89.loc[d, "settle"]), "row 89: " + str(r89.loc[d, "settle_src"])
        elif d in y.index:
            S, src = float(y[d]), "Yahoo close (row 89 has no figure)"
        else:
            drops.append((d, "no settlement")); continue
        op = opens_at(bars, K)
        if max(op["CE_09:16"], op["PE_09:16"]) > 0.05 * level:
            raise SystemExit(f"{d.date()}: an open price looks like an index level, not a premium")
        rows.append({"date": d, "level": level, "K": K, "K0": nearest_listed(level, 100), "settle": S, "settle_src": src,
                     **op})
    return pd.DataFrame(rows).set_index("date"), pd.DataFrame(drops, columns=["date", "reason"]), listcheck


# ------------------------------------------------------------------------------------------------- tie-out with row 57
def tie_out():
    t0 = time.time()
    m57 = load("row57", "57_first_print.py")
    w, _ = m57.build()
    p = w[w["status"].isin([m57.OK_EXACT, m57.OK_NEAR]) & (w["dte"] == 0)].copy()
    from option_chain_loader import load_chain
    same_k = same_open = 0
    mine = {}
    for d, r in p.iterrows():
        bars = with_minute(load_chain(d))
        bars = bars[bars["expiry"] == bars["expiry"].iloc[0]] if "expiry" in bars else bars
        K = pick_strike(bars, "09:15", float(r["S_open"]))
        same_k += int(K == int(r["K"]))
        op = opens_at(bars, int(r["K"]), ("09:16",))
        same_open += int(op["CE_09:16"] == r["CE0_o16"] and op["PE_09:16"] == r["PE0_o16"])
        mine[d] = (op["CE_09:16"], op["PE_09:16"])
    ce = np.array([mine[d][0] for d in p.index])
    pe = np.array([mine[d][1] for d in p.index])
    x = straddle_pnl(ce, pe, p["S_set"], p["K"], mclib.LOT, costs.option_round_trip, costs.option_half_spread("09:16", 0))
    x = pd.Series(x, index=p.index)
    return dict(n=len(x), mean=float(x.mean()), t=tstat(x), total=float(x.sum()), worst=float(x.min()),
                run=worst_run_rs(x.values), same_k=same_k, same_open=same_open, secs=time.time() - t0)


# ------------------------------------------------------------------------------------------------- tables
def qlab(per):
    return f"{per.year} Q{per.quarter}"


def cell_stats(x):
    x = x.dropna()
    return dict(n=len(x), win=int((x > 0).sum()), mean=float(x.mean()) if len(x) else np.nan, t=tstat(x),
                total=float(x.sum()), worst=float(x.min()) if len(x) else np.nan,
                worst_date=x.idxmin() if len(x) else None, run=worst_run_rs(x.values))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--no-tieout", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    data, drops, info = {}, {}, {}
    data["NIFTY"], drops["NIFTY"], info["NIFTY"] = build_nifty()
    print(f"[nifty] {len(data['NIFTY'])} days, {time.time() - t0:.0f}s", flush=True)
    data["SENSEX"], drops["SENSEX"], info["SENSEX"] = build_sensex()
    print(f"[sensex] {len(data['SENSEX'])} days, {time.time() - t0:.0f}s", flush=True)
    tie = None if a.no_tieout else tie_out()
    if tie:
        print(f"[tie-out] {tie}", flush=True)

    P, Z, ST = {}, {}, {}
    for inst, df in data.items():
        for e in ENTRIES:
            P[(inst, e)] = price(df, inst, e)
            Z[(inst, e)] = price(df, inst, e, half_spread=0.0)
            ST[(inst, e)] = cell_stats(P[(inst, e)])
    passes = {inst: bool(ST[(inst, GRADED)]["mean"] > 0 and ST[(inst, GRADED)]["t"] > GATE_T) for inst in data}
    n_pass = sum(passes.values())
    verdict = ("YES on both" if n_pass == 2 else "NO on both" if n_pass == 0 else
               "ONLY ON " + [k for k, v in passes.items() if v][0])

    rep = Report(NAME, "Row 90: the expiry-day straddle sold at 09:16 on SENSEX and on NIFTY 2025-2026", save=a.save)
    sn, ss = ST[("NIFTY", GRADED)], ST[("SENSEX", GRADED)]
    first = "YES" if n_pass == 2 else "NO" if n_pass == 0 else "ONLY ON " + [k for k, v in passes.items() if v][0]
    rep.headline = (f"Is it working after cost? {first}. Sold at 09:16, NIFTY earns Rs {sn['mean']:+,.0f} a lot per expiry day "
                    f"(t {sn['t']:.2f}), worst run Rs {sn['run']:,.0f}; SENSEX Rs {ss['mean']:+,.0f} (t {ss['t']:.2f}), "
                    f"worst run Rs {ss['run']:,.0f}.")
    print("\n" + rep.headline)

    rep.h("The registered row (research/roadmap.md, read at run time)")
    rep.text("```\n" + registered_row() + "\n```")
    say(rep, "Words like t, worst losing run, half-spread and settlement are explained in GLOSSARY.md. In short: t says how "
             "sure we can be that the average is not luck; this row asks for t above 2.24. The worst losing run is the "
             "biggest drop of the running rupee total from a high point to a later low point.")

    rep.h("The answer in plain words")
    for inst in ("NIFTY", "SENSEX"):
        s = ST[(inst, GRADED)]
        say(rep, f"{inst}: sold at the 09:16 open on {s['n']} expiry days, the straddle made Rs {s['mean']:+,.0f} a lot per "
                 f"expiry day after cost, t {s['t']:.2f}. It made money on {of(s['win'], s['n'])} days. "
                 f"{'PASS' if passes[inst] else 'FAIL'}: the bar was profit above zero AND t above {GATE_T}; t came in at "
                 f"{s['t']:.2f}.")
    say(rep, f"Pooled verdict: {verdict}. " + (
        "The 09:16 entry keeps the edge on both instruments." if n_pass == 2 else
        "The 09:16 entry does not keep the edge on either instrument." if n_pass == 0 else
        "The 09:16 entry keeps the edge on one instrument only, so it is not a general rule."))

    rep.h("How the row's words were applied")
    for line in [
        "Days: NIFTY = every day from 2025-01-01 to 2026-07-24 on which the nearest weekly NIFTY contract in the Dhan file "
        "expires that day. SENSEX = every day in the rissin Upstox file whose nearest weekly contract expires that day.",
        "The files hold trades, not quotes. 'Both legs quoted' is read as 'both the call and the put traded in that one-minute "
        "bar'. A bar's OPEN is its first trade; the 09:16 bar's open is the first trade at or after 09:16:00.",
        "The index at 09:16: NIFTY uses Dhan's index value stamped 09:15. Dhan's index value is the CLOSE of its minute, so the "
        "09:15 stamp is the last level before 09:16:00 (the 09:16 stamp would peek up to 59 seconds ahead). SENSEX uses the "
        "09:16 bar's open in row 70's index file.",
        "Strike: the strike nearest the index at 09:16 at which both legs traded in the 09:16 bar; a tie goes to the lower "
        "strike. The same strike is used for the 09:15 and 09:17 entries, so only the price paid changes.",
        "Settlement (the payout) is the expiry day's official index close. NIFTY: data/NIFTY 50_day.csv, row 57's source; "
        "after 2026-05-19, where that file ends, the same figure from NSE's own daily F&O file. SENSEX: row 89's figure "
        "from BSE's daily file.",
        "Cost: The discount broker charges from costs.py on the entry and the settlement, plus half the bid-ask gap on each leg when "
        "selling. NIFTY: Rs 0.125 a unit at 09:16 and 09:17, Rs 0.50 at 09:15 (costs.option_half_spread). SENSEX: a stated "
        "Rs 0.25 a unit at every entry. Lots: NIFTY 65, SENSEX 20, on every day as registered (SENSEX's lot was 10 before "
        "January 2025, row 70's note)."]:
        say(rep, "- " + line)

    # ---- checks on the data
    rep.h("Checks on the data")
    ni, si = info["NIFTY"], info["SENSEX"]
    say(rep, f"NIFTY settlement: NSE's daily F&O file and data/NIFTY 50_day.csv agree on all {ni['days']} shared days from "
             f"2025 (largest gap {ni['max_diff']:.2f} points). data/NIFTY 50_day.csv ends {ni['official_last'].date()}.")
    vc = data["NIFTY"]["settle_src"].value_counts()
    say(rep, "NIFTY settlement source by day: " + "; ".join(f"{k}: {v}" for k, v in vc.items()) + ".")
    vc = data["SENSEX"]["settle_src"].value_counts()
    say(rep, "SENSEX settlement source by day: " + "; ".join(f"{k}: {v}" for k, v in vc.items()) + ".")
    say(rep, f"SENSEX expiry days: the rissin file has {si['rissin']}; BSE's daily files (row 89) have {si['bse']} in the "
             f"same window. Only in rissin: {', '.join(str(d.date()) for d in si['only_rissin']) or 'none'}. Only in BSE: "
             f"{'; '.join(f'{d.date()} ({why})' for d, why in si['only_bse'].items()) or 'none'}. Row 70's index file ends "
             f"{si['index_last'].date()}.")
    for inst in ("NIFTY", "SENSEX"):
        df, dr = data[inst], drops[inst]
        miss = {e: int(df[[f"CE_{e}", f"PE_{e}"]].isna().any(axis=1).sum()) for e in ("09:15", "09:17")}
        say(rep, f"{inst}: days left out of the reported cells because a leg at the strike did not trade in that bar: "
                 f"09:15 {miss['09:15']}, 09:17 {miss['09:17']}.")
        gap = (df["K"] - df["K0"]).abs()
        say(rep, f"{inst}: {len(df)} expiry days priced. The strike was the nearest listed one on {of((gap == 0).sum(), len(df))} "
                 f"days; the largest gap was {gap.max():,.0f} points. Dropped: " +
            ("; ".join(f"{r.date.date()} ({r.reason})" for r in dr.itertuples()) if len(dr) else "none") + ".")

    dn = data["NIFTY"]
    alt = pd.Series(straddle_pnl(dn["CE_alt"], dn["PE_alt"], dn["settle"], dn["K_alt"], INST["NIFTY"]["lot"],
                                 costs.option_round_trip, costs.option_half_spread(GRADED, 0)), index=dn.index).dropna()
    say(rep, f"NIFTY index check: had the strike been picked from Dhan's index value stamped 09:16 (that minute's close, "
             f"up to 59 seconds after the entry) it would differ on {int((dn['K_alt'] != dn['K']).sum())} of {len(dn)} days, "
             f"and the 09:16 sale would make Rs {alt.mean():+,.0f} a lot per expiry day (t {tstat(alt):.2f}) instead of "
             f"Rs {ST[('NIFTY', GRADED)]['mean']:+,.0f}. A check only; the graded figure uses the 09:15 stamp.")

    # ---- tie-out
    rep.h("Tie-out: this file's code on row 57's own 2020-2024 data")
    if tie is None:
        say(rep, "Not run in this pass (--no-tieout).")
    else:
        say(rep, "One row is one figure for the expiry-day straddle sold at the 09:16 first trade, 2020 to 2024-10, lot 75. "
                 "The columns are row 57's published figure (results/57_first_print.md) and this file's code on row 57's own "
                 "day table.")
        tt = pd.DataFrame({"row 57 published": ["250", "+732", "+1.97", "+182,883", "-27,335", "-48,081", "", ""],
                           "this file": [f"{tie['n']}", f"{tie['mean']:+,.0f}", f"{tie['t']:+.2f}", f"{tie['total']:+,.0f}",
                                         f"{tie['worst']:+,.0f}", f"-{tie['run']:,.0f}",
                                         of(tie['same_k'], tie['n']), of(tie['same_open'], tie['n'])]},
                          index=["expiry days", "Rs a lot per expiry day after cost", "t", "total, Rs a lot",
                                 "worst day, Rs a lot", "worst losing run, Rs a lot",
                                 "strike re-picked by this file = row 57's strike", "09:16 opens re-read = row 57's"])
        table(rep, tt)
        ok = (tie["n"] == 250 and round(tie["mean"]) == 732 and abs(tie["t"] - 1.97) < 0.005)
        say(rep, "What this table says: " + ("this file's pricing code reproduces row 57's published figure exactly, so the "
                 "NIFTY cell below is row 57's arithmetic on new months." if ok else
                 "this file's code does NOT reproduce row 57's figure exactly; the differences are shown above."))

    # ---- main results
    rep.h("The result, each instrument and each entry minute")
    say(rep, "One row is one instrument sold at one entry minute and held to settlement. The columns are the expiry days "
             "priced, the days that made money, the profit per expiry day after all cost for one lot, t, the total, the "
             "worst single day, the worst losing run, the half-spread paid and the half-spread at which profit would be zero.")
    rows = []
    for inst in ("NIFTY", "SENSEX"):
        for e in ENTRIES:
            s = ST[(inst, e)]
            be = Z[(inst, e)].dropna().mean() / (2 * INST[inst]["lot"])
            rows.append({"instrument, entry": f"{inst} (lot {INST[inst]['lot']}), {ENTRY_NAME[e]}",
                         "expiry days": f"{s['n']}", "days that made money": of(s['win'], s['n']),
                         "Rs a lot per expiry day": f"{s['mean']:+,.0f}", "t": f"{s['t']:+.2f}",
                         "total, Rs a lot": f"{s['total']:+,.0f}",
                         "worst day, Rs": f"{s['worst']:+,.0f} ({s['worst_date'].date()})",
                         "worst losing run, Rs": f"-{s['run']:,.0f}",
                         "half-spread paid, Rs a unit": f"{INST[inst]['hs'](e):.3f}",
                         "break-even half-spread, Rs a unit": f"{be:.2f}"})
    table(rep, pd.DataFrame(rows).set_index("instrument, entry"))
    say(rep, "What this table says: " + " ".join(
        f"{inst} sold at 09:16 makes Rs {ST[(inst, GRADED)]['mean']:+,.0f} a lot per expiry day at t "
        f"{ST[(inst, GRADED)]['t']:.2f} ({'PASS' if passes[inst] else 'FAIL'}); at the first print Rs "
        f"{ST[(inst, '09:15')]['mean']:+,.0f} (t {ST[(inst, '09:15')]['t']:.2f}), at 09:17 Rs "
        f"{ST[(inst, '09:17')]['mean']:+,.0f} (t {ST[(inst, '09:17')]['t']:.2f})." for inst in ("NIFTY", "SENSEX")))

    # ---- richness
    rep.h("How much of the first print's richness is gone by 09:16 and 09:17")
    say(rep, "One row is one instrument, on the days all three entries were priced. The columns are the straddle's price "
             "for one lot at the first print, at the 09:16 open and at the 09:17 open (averages), how much cheaper it was "
             "at 09:16 and 09:17, and the profit after cost per expiry day at each entry on these same days.")
    rows = []
    for inst in ("NIFTY", "SENSEX"):
        df, lot = data[inst], INST[inst]["lot"]
        both = df[[f"{l}_{e}" for e in ENTRIES for l in ("CE", "PE")]].notna().all(axis=1)
        d = df[both]
        prem = {e: (d[f"CE_{e}"] + d[f"PE_{e}"]) * lot for e in ENTRIES}
        prof = {e: P[(inst, e)][both].mean() for e in ENTRIES}
        f16, f17 = prem["09:15"] - prem["09:16"], prem["09:15"] - prem["09:17"]
        rows.append({"instrument": inst, "days": f"{both.sum()}",
                     "first print, Rs a lot": f"{prem['09:15'].mean():,.0f}",
                     "09:16 open, Rs a lot": f"{prem['09:16'].mean():,.0f}",
                     "09:17 open, Rs a lot": f"{prem['09:17'].mean():,.0f}",
                     "cheaper by 09:16, Rs (%)": f"{f16.mean():,.0f} ({f16.mean() / prem['09:15'].mean() * 100:.1f}%)",
                     "cheaper by 09:17, Rs (%)": f"{f17.mean():,.0f} ({f17.mean() / prem['09:15'].mean() * 100:.1f}%)",
                     "days cheaper at 09:16": of((f16 > 0).sum(), len(f16)),
                     "profit at first print, Rs": f"{prof['09:15']:+,.0f}",
                     "profit at 09:16, Rs": f"{prof['09:16']:+,.0f}",
                     "profit at 09:17, Rs": f"{prof['09:17']:+,.0f}",
                     "share of first-print profit kept at 09:16 / 09:17":
                         (f"{prof['09:16'] / prof['09:15'] * 100:.0f}% / {prof['09:17'] / prof['09:15'] * 100:.0f}%"
                          if prof["09:15"] > 0 else "n/a (first print not profitable)")})
        info[inst]["rich"] = rows[-1]
    table(rep, pd.DataFrame(rows).set_index("instrument"))
    say(rep, "What this table says: " + " ".join(
        f"on {r['instrument']} the straddle is Rs {r['cheaper by 09:16, Rs (%)']} cheaper a lot by the 09:16 open and "
        f"Rs {r['cheaper by 09:17, Rs (%)']} by 09:17; the profit kept at 09:16 / 09:17 is "
        f"{r['share of first-print profit kept at 09:16 / 09:17']} of the first print's." for r in rows) +
        " Part of the fall is ordinary time decay and the index's own move in that minute, not only richness.")

    # ---- by quarter
    rep.h("By quarter")
    say(rep, "One row is one calendar quarter of one instrument. The columns are the expiry days and the profit per expiry "
             "day after cost for one lot at each entry, with the days the graded 09:16 entry made money.")
    rows = []
    for inst in ("NIFTY", "SENSEX"):
        df = data[inst]
        q = df.index.to_period("Q")
        for per in sorted(q.unique()):
            m = q == per
            x16 = P[(inst, GRADED)][m].dropna()
            rows.append({"instrument, quarter": f"{inst} {per.year} Q{per.quarter}", "expiry days": f"{m.sum()}",
                         "Rs a lot per day, 09:15": f"{P[(inst, '09:15')][m].mean():+,.0f}",
                         "Rs a lot per day, 09:16 (graded)": f"{x16.mean():+,.0f}",
                         "Rs a lot per day, 09:17": f"{P[(inst, '09:17')][m].mean():+,.0f}",
                         "days 09:16 made money": of((x16 > 0).sum(), len(x16))})
    tq = pd.DataFrame(rows).set_index("instrument, quarter")
    table(rep, tq)
    qn = {inst: [(k, P[(inst, GRADED)][data[inst].index.to_period("Q") == k].mean())
                 for k in sorted(data[inst].index.to_period("Q").unique())] for inst in data}
    say(rep, "What this table says: " + " ".join(
        f"{inst} at 09:16 was above zero in {sum(v > 0 for _, v in qn[inst])} of {len(qn[inst])} quarters"
        f" (best {qlab(max(qn[inst], key=lambda z: z[1])[0])}, worst {qlab(min(qn[inst], key=lambda z: z[1])[0])})."
        for inst in ("NIFTY", "SENSEX")) + " A quarter here holds 1 to 14 expiry days; 2026 Q3 is only a few days (the files end in July 2026), so its "
        "figure means little.")

    rep.h("By year")
    say(rep, "One row is one calendar year of one instrument at the graded 09:16 entry. The columns are the expiry days, "
             "the profit per expiry day after cost for one lot, t and the days that made money.")
    rows = []
    for inst in ("NIFTY", "SENSEX"):
        x = P[(inst, GRADED)].dropna()
        for yr, g in x.groupby(x.index.year):
            rows.append({"instrument, year": f"{inst} {yr}", "expiry days": f"{len(g)}",
                         "Rs a lot per expiry day": f"{g.mean():+,.0f}", "t": f"{tstat(g):+.2f}",
                         "days that made money": of((g > 0).sum(), len(g))})
    table(rep, pd.DataFrame(rows).set_index("instrument, year"))
    say(rep, "What this table says: each year's figure is shown so a pattern that faded is visible; a year with few "
             "days has a wide range of luck either way.")

    # ---- sizing
    rep.h("Position size on the test capital (09:16 entry)")
    for inst in ("NIFTY", "SENSEX"):
        x = P[(inst, GRADED)].dropna()
        margin = MARGIN_PCT * data[inst]["level"].mean() * INST[inst]["lot"]
        sz = size_on_capital(x.values, margin)
        say(rep, f"{inst}: margin ASSUMED at 13% of notional, Rs {margin:,.0f} a lot (not a SPAN run).")
        sizing_table(rep, sz, float(x.mean()), "expiry day")
        months = (x.index.max().to_period("M") - x.index.min().to_period("M")).n + 1
        say(rep, f"{inst} per month: {len(x)} expiry days over {months} months, about Rs "
                 f"{x.sum() / months * sz['risk_lots']:+,.0f} a month at the risk-managed size and Rs "
                 f"{x.sum() / months * sz['all_in_lots']:+,.0f} all-in.")

    # ---- worst days
    rep.h("The five worst days at 09:16")
    say(rep, "One row is one expiry day. The columns are the index at 09:16, the strike, the two legs' 09:16 opens, the "
             "settlement and the day's result in Rs a lot after cost.")
    rows = []
    for inst in ("NIFTY", "SENSEX"):
        x = P[(inst, GRADED)].dropna().nsmallest(5)
        for d, v in x.items():
            r = data[inst].loc[d]
            rows.append({"instrument, day": f"{inst} {d.date()}", "index at 09:16": f"{r['level']:,.1f}",
                         "strike": f"{int(r['K'])}", "call open": f"{r['CE_09:16']:.2f}",
                         "put open": f"{r['PE_09:16']:.2f}", "settlement": f"{r['settle']:,.2f}",
                         "Rs a lot": f"{v:+,.0f}"})
    table(rep, pd.DataFrame(rows).set_index("instrument, day"))
    say(rep, "What this table says: the losses come from days the index ended far from the morning's strike; a short "
             "straddle loses without limit on such a day.")

    rep.h("Verdict")
    for inst in ("NIFTY", "SENSEX"):
        s = ST[(inst, GRADED)]
        say(rep, f"{inst}: {'PASS' if passes[inst] else 'FAIL'}. Rs {s['mean']:+,.0f} a lot per expiry day after cost at "
                 f"09:16, t {s['t']:.2f} against the bar of {GATE_T}, over {s['n']} expiry days.")
    say(rep, f"Against the first print: sold at the 09:15 open the same straddle made Rs {ST[('NIFTY', '09:15')]['mean']:+,.0f} "
             f"a lot on NIFTY (t {ST[('NIFTY', '09:15')]['t']:.2f}) and Rs {ST[('SENSEX', '09:15')]['mean']:+,.0f} on SENSEX "
             f"(t {ST[('SENSEX', '09:15')]['t']:.2f}). Row 57 found the same pattern on NIFTY 2020-2024: Rs +1,326 at the first "
             "print and Rs +732 (t 1.97) 60 seconds late. Most of the money sits in the first minute, which a retail order "
             "may not reach.")
    say(rep, f"Pooled: {verdict}. Known limits: one-minute bars are trades, not quotes, so a 09:16 open is a price someone "
             "got, not proof a retail order would fill there; the SENSEX half-spread is stated, not measured; the margin "
             "is an assumption. This report is research, not advice.")

    if a.save:
        out = []
        for inst in ("NIFTY", "SENSEX"):
            df = data[inst].copy()
            for e in ENTRIES:
                df[f"pnl_{e}"] = P[(inst, e)]
            df.insert(0, "instrument", inst)
            out.append(df.reset_index())
        trades = pd.concat(out, ignore_index=True)
        rep.save()
        tmp = ROOT / "results" / "90_trades.csv.tmp"
        trades.to_csv(tmp, index=False)
        tmp.replace(ROOT / "results" / "90_trades.csv")
        print("[saved results/90_trades.csv]")
    print(f"[done in {time.time() - t0:.0f}s]")


if __name__ == "__main__":
    main()
