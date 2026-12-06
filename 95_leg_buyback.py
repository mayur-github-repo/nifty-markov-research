"""
ROW 95 - BUY BACK ONLY THE LEG UNDER THREAT. Does closing just the threatened leg of T1 (row 77), and keeping the other,
make it better for the risk taken? Two versions, tested one at a time. A measurement with a bar.

THE ROW (registered in research/roadmap.md row 95 on 2026-11-07 at the owner's request, in the words of draft A shown to
the owner the same day; a risk-design check on weeks rows 77, 79, 87 and 94 already studied, so it is not new evidence that
the trade works)
    The trade: row 77 unchanged, valued at every daily close as rows 87 and 94 did. Checked at each close from Tuesday to
    the day before exit: when one leg is threatened, buy back only that leg and keep the other to Friday; each leg can be
    bought back at most once. Two versions, one at a time:
      BY THE INDEX: NIFTY's close has moved half the way from Monday's close to that leg's strike.
      BY THE LEG'S PRICE: that leg's close is twice its sale price (it has lost its own premium).
    DATA as rows 79, 87 and 94 (data/options/nifty_daily_panel.csv.gz 2019-02 to 2026-09; India VIX and NIFTY as row 76;
    each leg marked as row 79 marks it). COST: row 77's cost() on each leg, on every buyback.
    BAR: a version helps only if its profit a year per rupee of worst run on daily marks beats no exit in both 2019-2023 and
    since 2024 (the bar of rows 87 and 94). With 2 versions, a pass is only a candidate for future weeks.

READINGS OF THE ROW, fixed before the first run and printed in the report (READINGS below).

Run:  .venv/bin/python 95_leg_buyback.py [--save]     (under a minute: the option panel is read twice)
WRITES ONLY with --save: results/95_leg_buyback.md, results/95_weeks.csv (one row a week: each leg's strike, sale price,
buyback close and result under each version) and results/95_daily_marks.csv (one row per trading day of each week: NIFTY's
close, each leg's mark and how it was priced, and each version's running result). DOWNLOADS NOTHING.
"""
import importlib.util
import re
import textwrap
import time

import numpy as np
import pandas as pd

import mclib
from mclib import CAPITAL, DD_LIMIT, ROOT, Report, worst_run_rs


def load_module(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


r87 = load_module("r87_for_95", "87_crash_plan.py")
r79, r77, r76 = r87.r79, r87.r77, r87.r76
LOT, Z, NAKED_PCT = r77.LOT, 1.5, r87.NAKED_PCT
HALVES, half_of, years_of = r87.HALVES, r87.half_of, r87.years_of
tstat, fmt = r79.tstat, r79.fmt
WRAP = 140
WHOLE = "2019-2026"
LEGS = (("PE", "put"), ("CE", "call"))
# no exit (row 77 as published) and the two registered versions
PLANS = [("none", "no exit", "no exit"), ("idx", "by the index (NIFTY half the way to the strike)", "by the index"),
         ("px", "by the leg's price (twice its sale price)", "by the leg's price")]
VERS = [c for c, _, _ in PLANS if c != "none"]
NAME = {c: n for c, n, _ in PLANS}
SHORT = {c: s for c, _, s in PLANS}

READINGS = [
    "Which closes are checked. 'Each close from Tuesday to the day before exit' is read as rows 87 and 94 read it: every "
    "daily close after the entry close and before the exit close. When Monday is a holiday the entry is Tuesday's close and "
    "the checks start on Wednesday.",
    "'Monday's close' is the entry close, the close of the week's first trading day, the same close row 77 set the strikes "
    "from. 'Friday' is the week's last trading day, row 77's exit close.",
    "By the index. The put is threatened at the first checked close where NIFTY's close is at or below the point half way "
    "between the entry close and the put's strike; the call at the first checked close where NIFTY's close is at or above "
    "the point half way between the entry close and the call's strike. NIFTY's close is the official close row 77 uses "
    "(row 76's file).",
    "By the leg's price. A leg is threatened at the first checked close where its mark is at least twice its sale price. "
    "The mark is row 79's: that day's NSE close if the option traded, else NSE's settlement price, else row 77's formula "
    "(Black-Scholes at India VIX x 1.25, at least intrinsic value).",
    "Each leg is checked on its own. A threatened leg is bought back at that close's mark, with row 77's cost() on that leg, "
    "and stays closed. The other leg is kept and checked at each later close; it is bought back early only if its own "
    "trigger fires, otherwise at the week's last close, as row 77. If both legs are threatened at the same close (possible "
    "only by the leg's price), both are bought back there.",
    "A week's running result at each close is the closed legs' booked results plus the open legs' marks after cost; at "
    "the exit close it is the week's result. The worst run on daily marks is measured on this running result, as rows 87 "
    "and 94 measured theirs.",
    "'Early buybacks, and how many of them beat holding': a week counts once if at least one leg was bought back early; it "
    "beat holding if the week's result is more than row 77's for that week. Leg buybacks are also counted by leg.",
    "'Losing weeks' are weeks whose result is at or below zero; the average losing week is their average.",
    "The halves, the years and the bar. A week belongs to 'since 2024' if it starts on or after 1 January 2024, as rows 79, "
    "87 and 94 split it; 'by year' also goes by the week's start. Profit a year per rupee of worst run is row 87's measure "
    "(a span's total divided by its length in years from its first entry to its last exit, divided by its worst run on "
    "daily marks). 'Helps' means strictly higher than no exit in both halves.",
    "Checks before anything new. Row 77's 385 weeks through row 79's comp_b() to the paisa; this script's own marks summed "
    "over the two legs equal comp_b()'s mark on every day; each leg's last-close result equals row 77's saved put and call "
    "results on every week; the mid-week marks are priced as row 79 counted them (2,067 NSE closes, 0 settlements, 67 by "
    "the formula); no exit gives row 79's worst run on daily marks (44,865), worst week (-23,981) and worst mid-week mark "
    "(-34,064), and equals row 94's saved no-stop weeks and day-marks. If any check fails, the script stops.",
    "The two the test capital sizes, as rows 87 and 94: 'risk-managed' is the most whole lots whose worst run on daily marks over "
    "2019-2026 stays within 20% of the test capital, and never more than margin allows; 'all-in' is the most the margin allows. "
    "Margin is an assumption, not the exchange's SPAN: 11% of the contract value at the last week's index. A buyback does "
    "not change the margin taken at entry. Both sizes are set on the whole record, in-sample.",
    "Weeks outside the data. The panel ends in September 2026, so the forward weeks from 19 October 2026 are not in this "
    "row. What a buyback would have done in them needs its own registered row.",
]


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def pct(a, b):
    return (a / b - 1) * 100


# ----------------------------------------------------------------------------- build
def build():
    """Row 77's week loop exactly as comp_b() and row 87 run it, with each leg marked on its own at every close. Returns
    one row a week and one row per (week, trading day), and the count of mid-week marks by how they were priced."""
    close, vix = r76.load_close(), r76.load_vix()
    p = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                    usecols=["date", "expiry", "strike", "type", "close", "settle", "last", "contracts"])
    p = p.assign(px=p["close"])
    traded = p[(p.contracts > 0) & (p.px > 0)]
    sell_g = {k: g for k, g in traded.groupby(["date", "expiry", "type"])}
    px_all = p.set_index(["date", "expiry", "type", "strike"]).sort_index()
    exps = pd.DatetimeIndex(sorted(p.expiry.unique()))
    td = close.index[(close.index >= "2019-02-11") & (close.index <= p.date.max())]
    weeks = pd.Series(td, index=td).groupby(td.to_period("W-SUN"))
    src = {"close": 0, "settle": 0, "formula": 0}
    W, M = [], []
    for _, days in weeks:                                   # row 77's own week loop, unchanged
        mon, fri = days.iloc[0], days.iloc[-1]
        if (fri - mon).days < 3 or mon not in vix.index:
            continue
        later = exps[exps > fri]
        if len(later) == 0:
            continue
        E = later[0]
        if E not in close.index:
            continue
        S0 = close[mon]
        sig = vix[mon] / 100 * np.sqrt((E - mon).days / 365)
        legs = []
        for kind, sgn in (("PE", -1), ("CE", 1)):
            ch = sell_g.get((mon, E, kind))
            sh = r77.snap(ch, S0 * np.exp(sgn * Z * sig), kind, 1e9) if ch is not None else None
            if sh is not None:
                legs.append((kind, sh.strike, float(sh.px)))
        if len(legs) < 2:                                   # row 77's strangle needs both legs
            continue
        K = {kind: k for kind, k, _ in legs}
        P0 = {kind: px for kind, _, px in legs}
        mk = {}                                             # (leg, day) -> (mark, how priced, result after cost)
        for d in days:
            for kind, k, px0 in legs:
                if d == mon:
                    out, s = px0, "sale"                    # marked at the price it was sold at
                else:
                    try:
                        q = px_all.loc[(d, E, kind, k)]
                    except KeyError:
                        q = None
                    if q is None:
                        out, s = r77.bs_price(close[d], k, (E - d).days / 365, vix.get(d, vix[mon]) / 100 * 1.25, kind), "formula"
                    elif q.contracts > 0 and q.px > 0:
                        out, s = float(q.px), "close"
                    else:
                        out, s = float(q.settle), "settle"
                    if d != fri:
                        src[s] += 1
                mk[(kind, d)] = (out, s, (px0 - out) * LOT - r77.cost(px0, out))
        level = {"PE": S0 - 0.5 * (S0 - K["PE"]), "CE": S0 + 0.5 * (K["CE"] - S0)}
        hit = {"none": lambda kind, d: False,
               "idx": lambda kind, d: close[d] <= level["PE"] if kind == "PE" else close[d] >= level["CE"],
               "px": lambda kind, d: mk[(kind, d)][0] >= 2 * P0[kind]}
        mids = [d for d in days if mon < d < fri]
        rec = {"week_start": mon, "exit": fri, "expiry": E, "half": half_of(mon), "S0": S0, "vix0": vix[mon],
               "put_strike": K["PE"], "call_strike": K["CE"], "put_px": P0["PE"], "call_px": P0["CE"],
               "credit": (P0["PE"] + P0["CE"]) * LOT, "put_level": level["PE"], "call_level": level["CE"],
               "S_exit": close[fri]}
        runs = {}
        for c, _, _ in PLANS:
            shut = {}
            for kind, _, _ in legs:
                for d in mids:
                    if hit[c](kind, d):
                        shut[kind] = d
                        break
            runs[c] = [sum(mk[(kind, shut[kind])][2] if kind in shut and shut[kind] <= d else mk[(kind, d)][2]
                           for kind, _, _ in legs) for d in days]
            rec[c] = runs[c][-1]
            for kind, leg in LEGS:
                rec[f"{c}_{leg}_close"] = shut.get(kind, pd.NaT)
                rec[f"{c}_{leg}"] = mk[(kind, shut[kind])][2] if kind in shut else mk[(kind, fri)][2]
                rec[f"{c}_{leg}_priced"] = mk[(kind, shut[kind])][1] if kind in shut else ""
        rec["worst_mid"] = min(runs["none"][i] for i, d in enumerate(days) if mon < d < fri) if mids else np.nan
        W.append(rec)
        for i, d in enumerate(days):
            M.append({"date": d, "week_start": mon, "nifty": close[d], "put_mark": mk[("PE", d)][0],
                      "put_priced": mk[("PE", d)][1], "call_mark": mk[("CE", d)][0], "call_priced": mk[("CE", d)][1],
                      **{c: runs[c][i] for c, _, _ in PLANS}})
    wk, mk = pd.DataFrame(W), pd.DataFrame(M)
    for c, _, _ in PLANS:
        mk[c + "_chg"] = mk.groupby("week_start")[c].diff().fillna(mk[c])
    mk["half"] = [half_of(d) for d in mk["week_start"]]
    return wk, mk, src


# ----------------------------------------------------------------------------- summaries
def early(w, c):
    return w[w[f"{c}_put_close"].notna() | w[f"{c}_call_close"].notna()]


def stats(wk, mk, c, sel, yrs):
    """One plan on the weeks `sel` (a boolean mask over wk), with that span's length in years."""
    w = wk[sel]
    x = w[c].to_numpy(float)
    chg = mk[mk["week_start"].isin(w["week_start"])][c + "_chg"].to_numpy(float)
    wr = worst_run_rs(chg)
    py = x.sum() / yrs
    lose = x[x <= 0]
    out = {"weeks": len(x), "Rs a week": x.mean(), "t": tstat(x), "won": (x > 0).mean() * 100, "losing weeks": len(lose),
           "average losing week, Rs": lose.mean() if len(lose) else np.nan, "worst week, Rs": x.min(),
           "worst run on daily marks, Rs": wr, "profit a year, Rs": py,
           "profit a year per rupee of worst run": py / wr if wr > 0 else np.nan}
    if c == "none":
        out.update({"weeks with an early buyback": np.nan, "of them better than holding": np.nan})
    else:
        e = early(w, c)
        out.update({"weeks with an early buyback": len(e), "of them better than holding": int((e[c] > e["none"]).sum())})
    return out


def table(wk, mk):
    yrs = years_of(wk)
    yrs[WHOLE] = (wk["exit"].max() - wk["week_start"].min()).days / 365.25
    rows = []
    for h in HALVES + [WHOLE]:
        sel = (wk["half"] == h) if h != WHOLE else pd.Series(True, index=wk.index)
        for c, n, _ in PLANS:
            rows.append({"span": h, "col": c, "plan": n, **stats(wk, mk, c, sel, yrs[h])})
    return pd.DataFrame(rows)


def by_year(wk, mk):
    out = []
    for y, g in wk.groupby(wk["week_start"].dt.year):
        yrs = (g["exit"].max() - g["week_start"].min()).days / 365.25
        for c, _, _ in PLANS:
            out.append({"year": y, "col": c, **stats(wk, mk, c, wk["week_start"].isin(g["week_start"]), yrs)})
    return pd.DataFrame(out)


def sizes(wk, mk):
    last = wk.iloc[-1]
    margin = NAKED_PCT * last["S0"] * LOT
    rows = []
    for c, n, _ in PLANS:
        z = mclib.size_on_capital(wk[c].to_numpy(float), margin, record_rs=mk[c + "_chg"].to_numpy(float))
        raw = int((CAPITAL * DD_LIMIT) // z["dd_per_lot"]) if z["dd_per_lot"] > 0 else z["all_in_lots"]
        rows.append({"col": c, "plan": n, "worst run, one lot, Rs": z["dd_per_lot"], "risk-managed lots": z["risk_lots"],
                     "set by": "margin" if raw > z["all_in_lots"] else "worst run",
                     "Rs a week at risk-managed": z["mean_per_trade_1lot"] * z["risk_lots"],
                     "worst run at risk-managed, Rs": z["risk_dd"], "all-in lots": z["all_in_lots"],
                     "Rs a week all-in": z["mean_per_trade_1lot"] * z["all_in_lots"],
                     "worst run all-in, % of capital": z["all_in_dd_pct"]})
    return pd.DataFrame(rows), margin, last


def verdicts(t):
    r = t.set_index(["span", "col"])["profit a year per rupee of worst run"]
    return {c: all(r[(h, c)] > r[(h, "none")] for h in HALVES) for c in VERS}


# ----------------------------------------------------------------------------- checks
def checks(wk, mk, src, b79, mk79):
    rows = []
    m = mk.merge(mk79[["date", "week_start", "run"]], on=["date", "week_start"], how="outer", indicator=True)
    both = m[m["_merge"] == "both"]
    g1 = float((both["none"] - both["run"]).abs().max())
    ok1 = len(both) == len(mk) == len(mk79) and g1 < 0.005
    rows.append({"check": "the two legs' own marks, added up, against row 79's comp_b() mark on every day",
                 "result": f"{len(both):,} of {len(mk79):,} day-marks; largest gap Rs {g1:.4f}", "same": "yes" if ok1 else "NO"})
    pub = pd.read_csv(mclib.RESULTS / "77_trades_always.csv", parse_dates=["week_start"])
    pub = pub[pub["z"] == Z].dropna(subset=["strangle_fri"])
    m = wk.merge(pub[["week_start", "put_fri", "call_fri"]], on="week_start", how="outer", indicator=True)
    both = m[m["_merge"] == "both"]
    g2 = float(max((both["none_put"] - both["put_fri"]).abs().max(), (both["none_call"] - both["call_fri"]).abs().max()))
    ok2 = len(both) == len(wk) == len(pub) and g2 < 0.01
    rows.append({"check": "each leg's last-close result against row 77's saved put and call results (results/77_trades_always.csv)",
                 "result": f"{len(both)} of {len(pub)} weeks, both legs; largest gap Rs {g2:.4f}", "same": "yes" if ok2 else "NO"})
    ok3 = (src["close"], src["settle"], src["formula"]) == (2067, 0, 67)
    rows.append({"check": "mid-week leg marks by how they were priced, against row 79's counts (2,067 / 0 / 67)",
                 "result": f"{src['close']:,} / {src['settle']:,} / {src['formula']:,}", "same": "yes" if ok3 else "NO"})
    wr = worst_run_rs(mk["none_chg"].to_numpy())
    ok4 = round(wr) == 44865 and round(wk["none"].min()) == -23981 and round(wk["worst_mid"].min()) == -34064
    rows.append({"check": "row 79's published marks: worst run on daily marks 44,865, worst week -23,981, worst mark -34,064",
                 "result": f"{wr:,.0f}; {wk['none'].min():,.0f}; {wk['worst_mid'].min():,.0f}", "same": "yes" if ok4 else "NO"})
    s94 = pd.read_csv(mclib.RESULTS / "94_weeks.csv", parse_dates=["week_start"])
    d94 = pd.read_csv(mclib.RESULTS / "94_daily_marks.csv", parse_dates=["date", "week_start"])
    a = wk.merge(s94[["week_start", "no_stop"]], on="week_start", how="outer", indicator=True)
    b = mk.merge(d94[["date", "week_start", "no_stop"]], on=["date", "week_start"], how="outer", indicator=True)
    ga = float((a.loc[a["_merge"] == "both", "none"] - a.loc[a["_merge"] == "both", "no_stop"]).abs().max())
    gb = float((b.loc[b["_merge"] == "both", "none"] - b.loc[b["_merge"] == "both", "no_stop"]).abs().max())
    ok5 = (a["_merge"] == "both").all() and (b["_merge"] == "both").all() and ga < 0.006 and gb < 0.006
    rows.append({"check": "no exit against row 94's saved no-stop weeks and day-marks (results/94_weeks.csv, 94_daily_marks.csv)",
                 "result": f"{int((a['_merge'] == 'both').sum())} weeks, {int((b['_merge'] == 'both').sum()):,} day-marks; "
                           f"largest gaps Rs {ga:.4f} and Rs {gb:.4f} (the files keep 2 decimals)",
                 "same": "yes" if ok5 else "NO"})
    return rows, ok1 and ok2 and ok3 and ok4 and ok5


def registered_row():
    text = (ROOT / "research" / "roadmap.md").read_text()
    m = re.search(r"^\| 95 \|.*$", text, flags=re.M)
    return m.group(0) if m else "(row 95 not found in the roadmap)"


# ----------------------------------------------------------------------------- main
def main():
    args = mclib.cli_args()
    t0 = time.time()
    rep = Report("95_leg_buyback", "Row 95 - buy back only the leg under threat (T1, row 77)", save=args.save)
    print("[1] rebuilding row 77 through row 79's comp_b() ...", flush=True)
    b79, mk79, _ = r79.comp_b()
    tie, okb = r79.tie_b(b79)
    print(pd.DataFrame(tie).set_index("component").to_string())
    if not okb:
        print("TIE-OUT FAILED: comp_b() does not reproduce row 77's published weeks. Stopping before anything new.")
        return 1
    print(f"[2] the same loop with each leg marked on its own ... ({time.time() - t0:.0f}s)", flush=True)
    wk, mk, src = build()
    chk, okc = checks(wk, mk, src, b79, mk79)
    print(pd.DataFrame(chk).set_index("check").to_string())
    if not okc:
        print("CHECK FAILED: the leg-by-leg loop does not reproduce rows 77, 79 and 94. Stopping before anything new.")
        return 1
    print(f"[3] {len(wk)} weeks, {len(mk):,} day-marks ({time.time() - t0:.0f}s)", flush=True)
    write(rep, wk, mk, src, tie, chk)
    if args.save:
        out = wk.copy()
        out.round(2).to_csv(mclib.RESULTS / "95_weeks.csv", index=False, date_format="%Y-%m-%d")
        cols = ["date", "week_start", "half", "nifty", "put_mark", "put_priced", "call_mark", "call_priced"] + [c for c, _, _ in PLANS]
        mk[cols].round(2).to_csv(mclib.RESULTS / "95_daily_marks.csv", index=False, date_format="%Y-%m-%d")
        print("[saved results/95_weeks.csv, results/95_daily_marks.csv]")
    rep.save()
    print(f"[done] {time.time() - t0:.0f}s")
    return 0


# ----------------------------------------------------------------------------- the report
TAB_FMT = {"weeks": "{:,.0f}", "Rs a week": "{:+,.0f}", "t": "{:.2f}", "won": "{:.0f}%", "losing weeks": "{:,.0f}",
           "average losing week, Rs": "{:+,.0f}", "worst week, Rs": "{:+,.0f}", "worst run on daily marks, Rs": "{:,.0f}",
           "profit a year, Rs": "{:+,.0f}", "profit a year per rupee of worst run": "{:.2f}",
           "weeks with an early buyback": "{:,.0f}", "of them better than holding": "{:,.0f}"}


def span_table(t, h):
    out = t[t["span"] == h].drop(columns=["span", "col"]).set_index("plan")
    out = fmt(out, TAB_FMT)
    for c in ("weeks with an early buyback", "of them better than holding"):
        out[c] = ["-" if isinstance(v, float) and np.isnan(v) else v for v in out[c]]
    return out


def write(rep, wk, mk, src, tie, chk):
    T = t_ = table(wk, mk)
    T = t_.set_index(["span", "col"])
    PR, WR, RW, WW, AL, LW = ("profit a year per rupee of worst run", "worst run on daily marks, Rs", "Rs a week",
                              "worst week, Rs", "average losing week, Rs", "losing weeks")
    h1, h2 = HALVES
    n = len(wk)
    helps = verdicts(t_)
    yes = [c for c in VERS if helps[c]]
    nw, nwr, nal = T.loc[(WHOLE, "none"), RW], T.loc[(WHOLE, "none"), WR], T.loc[(WHOLE, "none"), AL]
    pair = lambda c: (f"{T.loc[(h1, c), PR]:.2f} against {T.loc[(h1, 'none'), PR]:.2f} in {h1}, "
                      f"{T.loc[(h2, c), PR]:.2f} against {T.loc[(h2, 'none'), PR]:.2f} since 2024")
    sz, margin, last = sizes(wk, mk)
    S = sz.set_index("col")

    # ---------------- first line
    if yes:
        c = max(yes, key=lambda v: min(T.loc[(h, v), PR] - T.loc[(h, "none"), PR] for h in HALVES))
        ans = (f"YES ON PAPER for the version {' and '.join(SHORT[v] for v in yes)}, as a candidate only: profit a year per rupee "
               f"of worst run on daily marks beat no exit in both halves ({SHORT[c]}: {pair(c)}). It earns "
               f"Rs {T.loc[(WHOLE, c), RW]:+,.0f} a week a lot, worst run on daily marks Rs {T.loc[(WHOLE, c), WR]:,.0f}, "
               f"against no exit's Rs {nw:+,.0f} and Rs {nwr:,.0f}. Two versions were tried on weeks already studied, so it "
               f"needs future weeks before it counts.")
    else:
        ans = (f"NO. Neither version beat no exit on profit a year per rupee of worst run on daily marks in both {h1} and "
               f"since 2024. With no exit T1 earns Rs {nw:+,.0f} a week a lot, worst run on daily marks Rs {nwr:,.0f}; "
               + "; ".join(f"{SHORT[c]} it earns Rs {T.loc[(WHOLE, c), RW]:+,.0f}, worst run Rs {T.loc[(WHOLE, c), WR]:,.0f}"
                           for c in VERS) + ".")
    ans += (f" The average losing week: no exit Rs {nal:+,.0f}; "
            + "; ".join(f"{SHORT[c]} Rs {T.loc[(WHOLE, c), AL]:+,.0f}" for c in VERS) + ".")
    rep.headline = textwrap.fill(f"Is closing only the threatened leg working after cost? {ans}", WRAP)
    print("\n" + rep.headline)

    say(rep, "Terms are explained in plain words in GLOSSARY.md; new ones are explained where they first appear. Every "
             "rupee figure is after the discount broker's charges and row 77's half-spread of Rs 0.05 a unit on every order, through "
             "row 77's own cost function, per lot of 65 units. This row is a measurement with a bar. It is not new "
             "evidence that the strangle has an edge: every week in it was already read by rows 77, 79, 87 and 94.")
    say(rep, "What was tested. T1 (row 77) sells a NIFTY strangle at the close of each week's first trading day: a put "
             "about 1.5 'moves' below the index and a call 1.5 moves above it, on next week's contract, one lot of 65. "
             "It buys both back at the close of the week's last trading day. This row watches each leg on its own at "
             "every close from Tuesday to the day before exit. When a leg is threatened, only that leg is bought back; the "
             "other is kept to the last close unless it is threatened later. Two versions decide 'threatened'. BY THE "
             "INDEX: NIFTY's close has moved half the way from the entry close to that leg's strike. BY THE LEG'S PRICE: "
             "that leg's close is at least twice what it was sold for, so it has lost its own premium. A version 'helps' "
             "only if it earns more profit a year per rupee of its worst run, measured at every daily close, than no exit, "
             "in both 2019-2023 and since 2024.")
    eb = {c: early(wk, c) for c in VERS}
    nb = {c: int((eb[c][c] > eb[c]["none"]).sum()) for c in VERS}
    legs_n = {c: (int(wk[f"{c}_put_close"].notna().sum()), int(wk[f"{c}_call_close"].notna().sum())) for c in VERS}
    say(rep, "What happened. " + " ".join(
        f"{SHORT[c].capitalize()}, a leg was bought back early in {len(eb[c])} of {n} weeks ({legs_n[c][0]} puts, "
        f"{legs_n[c][1]} calls); {nb[c]} of those weeks ended better than holding, and the version earned "
        f"Rs {T.loc[(WHOLE, c), RW]:+,.0f} a week against Rs {nw:+,.0f}." for c in VERS)
        + f" {'No version' if not yes else ', '.join(SHORT[c] for c in yes)} cleared the bar.")

    rep.h("The bar, version by version")
    say(rep, "One row is one version. Each pair of columns gives that version's profit a year per rupee of worst run on "
             "daily marks, and no exit's, in one half; 'helps' is yes only if the version is higher in both halves.")
    vt = pd.DataFrame([{"version": NAME[c], f"{h1}, version": T.loc[(h1, c), PR], f"{h1}, no exit": T.loc[(h1, 'none'), PR],
                        "since 2024, version": T.loc[(h2, c), PR], "since 2024, no exit": T.loc[(h2, 'none'), PR],
                        "helps": "yes" if helps[c] else "no"} for c in VERS]).set_index("version")
    rep.table(vt, floatfmt=".2f")
    up = {h: [c for c in VERS if T.loc[(h, c), PR] > T.loc[(h, "none"), PR]] for h in HALVES}
    say(rep, f"What this table says: {'neither version clears' if not yes else ' and '.join(SHORT[c] for c in yes) + ' clear' + ('s' if len(yes) == 1 else '')} "
             f"the bar. In {h1}, {('both versions' if len(up[h1]) == 2 else (SHORT[up[h1][0]] if up[h1] else 'neither version'))} "
             f"scored higher than no exit; since 2024, "
             f"{('both versions' if len(up[h2]) == 2 else (SHORT[up[h2][0]] if up[h2] else 'neither version'))} did.")

    rep.h("The row, as registered (printed as written)")
    rep.text("```\n" + "\n".join(textwrap.wrap(registered_row(), 120, break_on_hyphens=False, break_long_words=False))
             + "\n```")

    rep.h("How the row was read, fixed before the first run")
    say(rep, f"The row leaves {len(READINGS)} points open. Each was settled in the script before any result was computed:")
    for i, x in enumerate(READINGS, 1):
        say(rep, f"{i}. {x}")
    say(rep, "Nothing was amended at review.")

    # ---------------- step zero
    rep.h("Step zero: rows 77, 79 and 94 rebuilt to the paisa")
    say(rep, "One row is one check. 'result' is what this script got; 'same' must be yes before anything new is shown.")
    tz = [{"check": "row 77 'always trade' 1.5 sigma through comp_b(); published " + x["published"],
           "result": x["rebuilt"], "same": x["same"]} for x in tie] + chk
    rep.table(pd.DataFrame(tz).set_index("check"))
    say(rep, "What this table says: each leg is marked exactly as row 79 marked the pair, so no exit is row 77 as published, "
             "and every difference below comes from the buybacks alone.")

    # ---------------- the three spans
    cols_note = ("'Rs a week' is the average result per lot after cost. 't' is the luck-wobble (t-stat): the average divided "
                 "by how much luck alone moves it; above 2 is rarely luck. 'won' is the share of weeks that made money. "
                 "'losing weeks' counts weeks at or below zero, and 'average losing week' is their average. 'worst week' is "
                 "the worst single week as booked. 'worst run on daily marks' is the largest fall of the running total, "
                 "measured at every daily close. 'profit a year per rupee of worst run' is the bar: higher is better. 'weeks "
                 "with an early buyback' counts weeks where at least one leg was bought back before the last close; 'of them "
                 "better than holding' counts those that booked more than row 77.")
    for h, title in ((WHOLE, f"All {n} weeks, 2019-2026"), (h1, "2019-2023"), (h2, "Since 2024")):
        rep.h(title)
        k = int(T.loc[(h, "none"), "weeks"])
        span_words = {WHOLE: f"the {k} weeks of the whole record", h1: f"the {k} weeks of 2019-2023",
                      h2: f"the {k} weeks starting on or after 1 January 2024"}[h]
        say(rep, f"One row is no exit or one version, on {span_words}. "
                 + (cols_note if h == WHOLE else "Columns as in the table for all weeks."))
        rep.table(span_table(t_, h), floatfmt=".2f")
        say(rep, "What this table says: " + " ".join(
            f"{SHORT[c].capitalize()}, T1 earned Rs {T.loc[(h, c), RW]:+,.0f} a week against no exit's "
            f"Rs {T.loc[(h, 'none'), RW]:+,.0f}, with {T.loc[(h, c), LW]:.0f} losing weeks averaging "
            f"Rs {T.loc[(h, c), AL]:+,.0f} against {T.loc[(h, 'none'), LW]:.0f} averaging Rs {T.loc[(h, 'none'), AL]:+,.0f}, "
            f"a worst run of Rs {T.loc[(h, c), WR]:,.0f} against Rs {T.loc[(h, 'none'), WR]:,.0f}, and "
            f"{T.loc[(h, c), PR]:.2f} per rupee of worst run against {T.loc[(h, 'none'), PR]:.2f}." for c in VERS))

    # ---------------- what the buybacks did
    rep.h("What the buybacks did")
    say(rep, "One row is one version, on all weeks. 'both legs bought back' counts weeks where the second leg was also "
             "threatened later. 'the buybacks' effect' adds up, over the weeks with a buyback, the version's result minus "
             "row 77's. 'bought back on a formula-priced close' counts leg buybacks whose price came from row 77's formula, "
             "the least reliable kind of mark.")
    bd = []
    for c in VERS:
        e = eb[c]
        nform = int(sum((wk[f"{c}_{leg}_priced"] == "formula").sum() for _, leg in LEGS))
        bd.append({"version": NAME[c], "weeks with an early buyback": len(e), "better than holding": nb[c],
                   "worse than holding": int((e[c] < e["none"]).sum()), "puts bought back": legs_n[c][0],
                   "calls bought back": legs_n[c][1],
                   "both legs bought back": int((e[f"{c}_put_close"].notna() & e[f"{c}_call_close"].notna()).sum()),
                   "the buybacks' effect, Rs": float((e[c] - e["none"]).sum()), "bought back on a formula-priced close": nform})
    bd = pd.DataFrame(bd).set_index("version")
    rep.table(fmt(bd, {"the buybacks' effect, Rs": "{:+,.0f}"}), floatfmt=",.0f")
    eff = bd["the buybacks' effect, Rs"]
    say(rep, "What this table says: " + " ".join(
        f"{SHORT[c].capitalize()}, {int(bd.loc[NAME[c], 'worse than holding'])} of the {int(bd.loc[NAME[c], 'weeks with an early buyback'])} "
        f"weeks with a buyback ended worse than holding, and the buybacks changed the total by Rs {eff[NAME[c]]:+,.0f} a lot "
        f"over the whole record." for c in VERS))

    # ---------------- biggest gains and costs
    close = r76.load_close()
    for c in VERS:
        rep.h(f"The weeks where buying back {'by the index' if c == 'idx' else 'by the leg' + chr(39) + 's price'} mattered most")
        e = eb[c].assign(effect=eb[c][c] - eb[c]["none"])
        pick = pd.concat([e.nlargest(5, "effect"), e.nsmallest(5, "effect")])
        say(rep, "One row is one week: the five weeks where the buyback's effect was best and the five where it was worst. "
                 "'bought back' says which leg was closed early and at which close; 'NIFTY by then' is the index move from the "
                 "entry close to that close; 'NIFTY by the last close' is the move to the week's last close; 'no exit' is what "
                 "row 77 booked.")
        rows = []
        for _, w in pick.iterrows():
            bits, firsts = [], []
            for kind, leg in LEGS:
                d = w[f"{c}_{leg}_close"]
                if pd.notna(d):
                    bits.append(f"{leg} {d.date()}")
                    firsts.append(d)
            d0 = min(firsts)
            rows.append({"week of": w["week_start"].date(), "bought back": ", ".join(bits),
                         "NIFTY by then, %": pct(close[d0], w["S0"]), "NIFTY by the last close, %": pct(w["S_exit"], w["S0"]),
                         "premium, Rs": w["credit"], "no exit, Rs": w["none"], "this version, Rs": w[c], "effect, Rs": w["effect"]})
        rep.table(fmt(pd.DataFrame(rows).set_index("week of"),
                      {"NIFTY by then, %": "{:+.1f}", "NIFTY by the last close, %": "{:+.1f}", "premium, Rs": "{:,.0f}",
                       "no exit, Rs": "{:+,.0f}", "this version, Rs": "{:+,.0f}", "effect, Rs": "{:+,.0f}"}), floatfmt="+.1f")
        top, bot = e.nlargest(1, "effect").iloc[0], e.nsmallest(1, "effect").iloc[0]
        say(rep, f"What this table says: {'the biggest help' if top['effect'] > 0 else 'no buyback helped; the least costly'} "
                 f"was the week of {top['week_start'].date()} (Rs {top[c]:+,.0f} against Rs {top['none']:+,.0f} held); the "
                 f"biggest cost was the week of {bot['week_start'].date()} (Rs {bot[c]:+,.0f} against Rs {bot['none']:+,.0f} "
                 f"held). {int((e['effect'] > 0).sum())} of the {len(e)} weeks with a buyback came out better and "
                 f"{int((e['effect'] < 0).sum())} worse. A leg bought back after a move that then reverses gives up that "
                 f"leg's recovery.")

    # ---------------- by year
    rep.h("By year")
    yb = by_year(wk, mk)
    piv = lambda col: yb.pivot(index="year", columns="col", values=col)[[c for c, _, _ in PLANS]].rename(columns=SHORT)
    say(rep, "One row is one calendar year, by the week's start (2019 starts in February and 2026 ends in September). Each "
             "column is no exit or one version. First, the average result a week, rupees per lot after cost.")
    a = piv("Rs a week")
    rep.table(a, floatfmt="+,.0f")
    d = {c: a[SHORT[c]] - a["no exit"] for c in VERS}
    say(rep, f"What this table says: no exit made money in {int((a['no exit'] > 0).sum())} of {len(a)} years. Against no "
             f"exit, each version's years lower / higher: "
             + ", ".join(f"{SHORT[c]} {int((d[c] < -0.005).sum())} / {int((d[c] > 0.005).sum())}" for c in VERS) + ".")
    say(rep, "Weeks with an early buyback in each year, with how many of them ended better than holding in brackets.")
    s1, s2 = piv("weeks with an early buyback"), piv("of them better than holding")
    sy = s1.drop(columns=["no exit"]).copy()
    for col in sy.columns:
        sy[col] = [f"{int(x)} ({int(y)})" for x, y in zip(s1[col], s2[col])]
    rep.table(sy)
    say(rep, "What this table says: " + "; ".join(
        f"{SHORT[c]}, {int(s2[SHORT[c]].sum())} of {int(s1[SHORT[c]].sum())} weeks with a buyback ended better than holding"
        for c in VERS) + ".")
    say(rep, "Losing weeks in each year and their average, rupees per lot: 'n / average'.")
    l1, l2 = piv("losing weeks"), piv("average losing week, Rs")
    ly = l1.copy()
    for col in ly.columns:
        ly[col] = [f"{int(x)} / {y:+,.0f}" if x > 0 else "0 / -" for x, y in zip(l1[col], l2[col])]
    rep.table(ly)
    say(rep, "What this table says: " + "; ".join(
        f"{SHORT[c]} had more losing weeks than no exit in {int((l1[SHORT[c]] > l1['no exit']).sum())} of {len(l1)} years and "
        f"fewer in {int((l1[SHORT[c]] < l1['no exit']).sum())}" for c in VERS) + ".")
    say(rep, "The worst single week in each year, rupees per lot.")
    wy = piv("worst week, Rs")
    rep.table(wy, floatfmt="+,.0f")
    say(rep, "What this table says: " + "; ".join(
        f"{SHORT[c]} made the year's worst week smaller in {int((wy[SHORT[c]] > wy['no exit'] + 0.5).sum())} years and "
        f"bigger in {int((wy[SHORT[c]] < wy['no exit'] - 0.5).sum())}" for c in VERS) + ".")
    say(rep, "The worst losing run on daily marks inside each year, rupees per lot.")
    wry = piv("worst run on daily marks, Rs")
    rep.table(wry, floatfmt=",.0f")
    say(rep, "What this table says: " + "; ".join(
        f"{SHORT[c]} had a smaller worst run than no exit in {int((wry[SHORT[c]] < wry['no exit'] - 0.5).sum())} years and a "
        f"bigger one in {int((wry[SHORT[c]] > wry['no exit'] + 0.5).sum())}" for c in VERS)
        + f". No exit's worst year was {wry['no exit'].idxmax()} (Rs {wry['no exit'].max():,.0f}).")
    say(rep, "Profit a year per rupee of worst run inside each year (the bar's measure, year by year; higher is better).")
    pv = piv("profit a year per rupee of worst run")
    rep.table(pv, floatfmt=".2f")
    say(rep, "What this table says: year by year, " + "; ".join(
        f"{SHORT[c]} scored higher than no exit in {int((pv[SHORT[c]] > pv['no exit'] + 1e-9).sum())} of {len(pv)} years"
        for c in VERS) + ".")

    # ---------------- the test capital
    rep.h("What it means on the test capital")
    say(rep, f"Margin is an assumption, not the exchange's SPAN figure: 11% of the contract value, about Rs {margin:,.0f} "
             f"a lot at the last week's index (NIFTY {last['S0']:,.0f}, week of {last['week_start'].date()}). A buyback does "
             f"not change the margin taken at entry. One row is no exit or one version, on all {n} weeks. 'worst run' is on "
             f"daily marks, 2019-2026. 'risk-managed lots' is the most whole lots whose worst run stays within 20% of Rs 10 "
             f"lakh, and never more than margin allows; 'set by' says which limit binds. 'all-in lots' is the most the margin "
             f"allows. Both are sized on the whole record, in-sample.")
    rep.table(fmt(sz.drop(columns=["col"]).set_index("plan"),
                  {"worst run, one lot, Rs": "{:,.0f}", "Rs a week at risk-managed": "{:+,.0f}",
                   "worst run at risk-managed, Rs": "{:,.0f}", "Rs a week all-in": "{:+,.0f}",
                   "worst run all-in, % of capital": "{:.0f}%"}))
    rk = lambda c: S.loc[c, "Rs a week at risk-managed"]
    say(rep, f"What this table says: with no exit T1 carries {S.loc['none', 'risk-managed lots']} lots at the risk-managed "
             f"size, Rs {rk('none'):+,.0f} a week, worst run Rs {S.loc['none', 'worst run at risk-managed, Rs']:,.0f}. "
             + " ".join(f"{SHORT[c].capitalize()} it carries {S.loc[c, 'risk-managed lots']} lots, Rs {rk(c):+,.0f} a week, "
                        f"worst run Rs {S.loc[c, 'worst run at risk-managed, Rs']:,.0f}." for c in VERS)
             + " These sizes are set in-sample.")

    # ---------------- pricing
    rep.h("How the marks were priced")
    say(rep, "One row is one kind of mark. The first row counts every mid-week mark of the two sold legs (row 79's counts); "
             "the others count the legs bought back early under each version.")
    pr = [{"marks": "both legs, every mid-week close (row 79)", "NSE close": src["close"], "settlement": src["settle"],
           "formula": src["formula"]}]
    for c in VERS:
        v = pd.concat([wk[f"{c}_{leg}_priced"] for _, leg in LEGS])
        v = v[v != ""]
        pr.append({"marks": f"legs bought back, {SHORT[c]}", "NSE close": int((v == "close").sum()),
                   "settlement": int((v == "settle").sum()), "formula": int((v == "formula").sum())})
    rep.table(pd.DataFrame(pr).set_index("marks"), floatfmt=",.0f")
    say(rep, "What this table says: " + "; ".join(
        f"{SHORT[c]}, {pr[i + 1]['formula']} of {pr[i + 1]['NSE close'] + pr[i + 1]['settlement'] + pr[i + 1]['formula']} "
        f"leg buybacks were priced by row 77's formula" for i, c in enumerate(VERS))
        + ". Row 29 found that Black-Scholes off India VIX is biased, so formula-priced buybacks are the least reliable "
          "figures here.")

    # ---------------- conclusions
    rep.h("What this measurement says")
    def key_weeks(c):
        e = early(wk, c).assign(effect=lambda x: x[c] - x["none"])
        top, bot = e.nlargest(1, "effect").iloc[0], e.nsmallest(1, "effect").iloc[0]
        return (f"its {'biggest help' if top['effect'] > 0 else 'least costly buyback'} was the week of "
                f"{top['week_start'].date()} (Rs {top[c]:+,.0f} against Rs {top['none']:+,.0f} held), its biggest cost the "
                f"week of {bot['week_start'].date()} (Rs {bot[c]:+,.0f} against Rs {bot['none']:+,.0f} held)")
    lost = {c: float(wk.loc[wk[c] <= 0, c].sum()) for c, _, _ in PLANS}
    say(rep, f"1. {'Neither version makes T1 better for the risk taken' if not yes else 'A version clears the bar'} by the "
             f"row's bar: profit a year per rupee of worst run on daily marks, higher than no exit in both {h1} and since "
             f"2024. " + " ".join(f"{SHORT[c].capitalize()}: {pair(c)}; {key_weeks(c)}." for c in VERS)
             + (" With 2 versions tried on weeks already studied, a pass is only a candidate to check on future weeks."
                if yes else ""))
    say(rep, "2. The owner's measure, the average losing week: no exit Rs "
             f"{nal:+,.0f} over {T.loc[(WHOLE, 'none'), LW]:.0f} losing weeks; "
             + "; ".join(f"{SHORT[c]} Rs {T.loc[(WHOLE, c), AL]:+,.0f} over {T.loc[(WHOLE, c), LW]:.0f}" for c in VERS)
             + f". The money lost in all losing weeks together: no exit Rs {lost['none']:+,.0f}; "
             + "; ".join(f"{SHORT[c]} Rs {lost[c]:+,.0f}" for c in VERS)
             + f". Average week: no exit Rs {nw:+,.0f}; "
             + "; ".join(f"{SHORT[c]} Rs {T.loc[(WHOLE, c), RW]:+,.0f}" for c in VERS) + ".")
    say(rep, "3. Since 2024: no exit Rs " f"{T.loc[(h2, 'none'), RW]:+,.0f} a week; "
             + "; ".join(f"{SHORT[c]} Rs {T.loc[(h2, c), RW]:+,.0f}, {T.loc[(h2, c), PR]:.2f} per rupee of worst run against "
                         f"{T.loc[(h2, 'none'), PR]:.2f}" for c in VERS) + ".")
    say(rep, "4. The limits. The rule is checked only at daily closes; this data has no prices from during the day, and a "
             "real order would fill at a different price. After one leg is closed the trade is one-sided for the rest of the "
             "week. Some crash-week marks come from row 77's formula. The forward weeks from 19 October 2026 are outside "
             "this row's data; what a buyback would have done in them needs its own registered row.")
    say(rep, "5. All of this is on paper, on weeks already read by rows 77, 79, 87 and 94, so it is not new evidence that "
             "the strangle earns money. It is a measurement of what the data says, not advice.")


if __name__ == "__main__":
    raise SystemExit(main())
