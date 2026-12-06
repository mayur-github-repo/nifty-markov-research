"""
ROW 94 - DOES ANY STOP LEVEL MAKE T1 (ROW 77) BETTER FOR THE RISK TAKEN? Six stop levels, tested one at a time. A
measurement with a bar.

THE ROW (registered in research/roadmap.md row 94 on 2026-11-07 at the owner's request, in the words of the draft shown
to the owner on 2026-11-03; a risk-design check on weeks rows 77, 79 and 87 already studied, so it is not new evidence
that the trade works)
    The trade: row 77 unchanged (every week, 1.5 moves, one lot of 65), with its position valued at every daily close,
    built the same way as row 87 (79_short_vol_book.py's comp_b() for the marks, 87_crash_plan.py's apply_stop()).
    STOP LEVELS, tested one at a time, each checked at the daily closes from Tuesday to the day before exit; if hit,
    both legs are bought back at that close. By premium: a loss of 1x the premium collected (1:1), 2x (row 87's level,
    repeated as a check) or 3x (1:3). By capital, at 4 lots on the test capital: a loss of 1%, 2% or 3% of capital, which is
    Rs 2,500, 5,000 or 7,500 a lot.
    DATA as rows 79 and 87 (data/options/nifty_daily_panel.csv.gz 2019-02 to 2026-09; India VIX and NIFTY as row 76).
    COST: row 77's cost() on every buyback.
    BAR: a level 'helps' only if its profit a year per rupee of worst run on daily marks beats no stop in both 2019-2023
    and 2024 on, the same bar as row 87. With 6 levels tried one could pass by luck, so a level that helps only becomes
    a candidate to check on future weeks.

READINGS OF THE ROW, fixed before the first run and printed in the report (READINGS below).

Run:  .venv/bin/python 94_stop_levels.py [--save]     (about a minute: the option panel is read twice)
WRITES ONLY with --save: results/94_stop_levels.md, results/94_weeks.csv (one row a week: what no stop and each level
booked, and each level's stop close) and results/94_daily_marks.csv (one row per trading day of each week, each level's
running result). DOWNLOADS NOTHING.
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


r87 = load_module("r87_for_94", "87_crash_plan.py")
r79, r77, r76 = r87.r79, r87.r77, r87.r76
LOT, NAKED_PCT = r87.LOT, r87.NAKED_PCT
HALVES, half_of, years_of, apply_stop = r87.HALVES, r87.half_of, r87.years_of, r87.apply_stop
tstat, fmt = r79.tstat, r79.fmt
WRAP = 140
CAP_LOTS = 4                       # the row's 'at 4 lots on the test capital' sets the rupees of the three capital levels
WHOLE = "2019-2026"

# (column, name in the report, short name for table headers, kind, size). 'premium': stop at -size x the premium
# collected; 'capital': stop at -size x the test capital / 4 lots, the same rupees a lot every week
LEVELS = [("p1", "1x premium (1:1)", "1x premium", "premium", 1.0),
          ("p2", "2x premium (row 87's level)", "2x premium", "premium", 2.0),
          ("p3", "3x premium (1:3)", "3x premium", "premium", 3.0),
          ("c1", "1% of capital (Rs 2,500 a lot)", "Rs 2,500", "capital", 0.01),
          ("c2", "2% of capital (Rs 5,000 a lot)", "Rs 5,000", "capital", 0.02),
          ("c3", "3% of capital (Rs 7,500 a lot)", "Rs 7,500", "capital", 0.03)]
PLANS = [("none", "no stop", "no stop")] + [(c, n, s) for c, n, s, _, _ in LEVELS]
NAME = {c: n for c, n, _ in PLANS}
SHORT = {c: s for c, _, s in PLANS}
CSV_NAME = {"none": "no_stop", "p1": "stop_1x_premium", "p2": "stop_2x_premium", "p3": "stop_3x_premium",
            "c1": "stop_rs2500", "c2": "stop_rs5000", "c3": "stop_rs7500"}

# row 87's published figures that the rebuild must give, as printed in results/87_crash_plan.md (lines 22, 115-120,
# 227-228): weeks, Rs a week, worst run on daily marks, profit a year per rupee of worst run, stops hit
PUB87 = {("2019-2023", "none"): ("247", "+905", "44,865", "1.02", "-"),
         ("2019-2023", "p2"): ("247", "+807", "51,595", "0.79", "2"),
         ("2024 on", "none"): ("138", "+1,039", "34,113", "1.55", "-"),
         ("2024 on", "p2"): ("138", "+716", "34,135", "1.07", "4"),
         (WHOLE, "none"): ("385", "+953", "44,865", "1.07", "-"),
         (WHOLE, "p2"): ("385", "+775", "51,595", "0.76", "6")}
PUB87_BETTER = "1"                 # 'booked more than holding on in 1 of them'
# risk-managed lots, Rs a week at that size, its worst run, all-in lots, Rs a week all-in, worst run all-in % of capital
PUB87_SIZE = {"none": ("4", "+3,813", "179,459", "5", "+4,766", "22%"),
              "p2": ("3", "+2,324", "154,785", "5", "+3,873", "26%")}

READINGS = [
    "Which closes a stop watches. 'From Tuesday to the day before exit' is read as row 87 read it: every daily close "
    "after the entry close and before the exit close. When Monday is a holiday the entry is Tuesday's close and the "
    "stops watch from Wednesday. A stopped week books its mark at the stop close and stays out of the market until the "
    "next week's entry, so its running result stays flat after the stop.",
    "When a level is hit. At the first such close where the position's running result after cost (what buying both "
    "legs back at that close would book, after row 77's cost()) is at or below the level, as row 87. By premium: minus "
    "1, 2 or 3 times the premium collected for both legs at the entry close; 2 times is row 87's trigger exactly. By "
    "capital: minus Rs 2,500, 5,000 or 7,500 a lot, which is 1%, 2% or 3% of the test capital over 4 lots, the same rupees "
    "every week whatever the premium. The 4 lots only set these rupees; each level's own the test capital sizes are "
    "reported apart.",
    "How a close is priced, as row 79: each leg at that day's NSE close if it traded, else NSE's settlement price, else "
    "row 77's formula (Black-Scholes at India VIX x 1.25, at least intrinsic value). A stop buys back at that close's "
    "mark, so row 77's cost() is charged on every buyback.",
    "The halves and the years. A week belongs to '2024 on' (since 2024) if it starts on or after 1 January 2024, as "
    "rows 79 and 87 split it. 'By year' also goes by the week's start.",
    "Profit a year per rupee of worst run is row 87's measure: a span's total divided by its length in years (from its "
    "first entry to its last exit), divided by its worst run on daily marks, the largest fall of the running total "
    "measured at every daily close. Higher is better.",
    "'Helps' means strictly higher than no stop in both halves. A level that never fires in a half scores the same as "
    "no stop there, so it cannot help.",
    "A stop 'ended better than holding' when what it booked at the stop close is more than row 77 booked at the week's "
    "last close.",
    "Checks before anything new. Row 77's 385 weeks are rebuilt through comp_b() to the paisa. No stop must give row "
    "79's worst run on daily marks (44,865), worst week (-23,981) and worst mid-week mark (-34,064). The 2x level must "
    "equal row 87's stop week by week (results/87_weeks.csv) and day by day (results/87_daily_marks.csv), and give its "
    "published figures: 6 stops, 1 better than holding, Rs +807 / +716 a week, worst run 51,595 / 34,135, 0.79 / 1.07 "
    "a year per rupee of worst run, and its the test capital sizes. If any check fails, the script stops.",
    "The two the test capital sizes, as row 87: 'risk-managed' is the most whole lots whose worst run on daily marks over "
    "2019-2026 stays within 20% of the test capital, and never more than margin allows; 'all-in' is the most the margin "
    "allows. Margin is an assumption, not the exchange's SPAN: 11% of the contract value at the last week's index. A "
    "stop does not lower margin. Both sizes are set on the whole record, in-sample.",
    "Weeks outside the data. The panel ends in September 2026, so the forward weeks from 19 October 2026 are not in "
    "this row. What a stop would have done in them needs its own registered row.",
]


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def trigger(kind, size, credit):
    return -size * credit if kind == "premium" else -size * CAPITAL / CAP_LOTS


# ----------------------------------------------------------------------------- build
def build():
    """Row 77 with its daily marks from comp_b(), then each stop level applied to every week's path by row 87's
    apply_stop(). Returns comp_b()'s weeks, marks and price counts, one row a week and one row per (week, day)."""
    b79, mk79, src79 = r79.comp_b()
    by_week = {ws: g for ws, g in mk79.groupby("week_start", sort=False)}
    W, M = [], []
    for _, w in b79.iterrows():
        g = by_week[w["week_start"]]
        path = list(zip(g["date"], g["run"]))
        mon, fri = w["week_start"], w["exit"]
        rec = {"week_start": mon, "exit": fri, "expiry": w["expiry"], "half": half_of(mon), "S0": w["S0"],
               "vix0": w["vix0"], "put_strike": w["put_strike"], "call_strike": w["call_strike"], "credit": w["credit"],
               "worst_mid": w["worst_mid"], "worst_mid_date": w["worst_mid_date"], "none": path[-1][1]}
        runs = {"none": [v for _, v in path]}
        for c, _, _, kind, size in LEVELS:
            hit, out = apply_stop(path, mon, fri, trigger(kind, size, w["credit"]))
            rec[c] = out[-1][1]
            rec[c + "_date"] = hit[0] if hit else pd.NaT
            runs[c] = [v for _, v in out]
        W.append(rec)
        for i, (d, _) in enumerate(path):
            M.append({"date": d, "week_start": mon, **{c: runs[c][i] for c, _, _ in PLANS}})
    wk, mk = pd.DataFrame(W), pd.DataFrame(M)
    for c, _, _ in PLANS:
        mk[c + "_chg"] = mk.groupby("week_start")[c].diff().fillna(mk[c])
    mk["half"] = [half_of(d) for d in mk["week_start"]]
    return b79, mk79, src79, wk, mk


# ----------------------------------------------------------------------------- summaries
def stats(wk, mk, c, sel, yrs):
    """One plan on the weeks `sel` (a boolean mask over wk), with that span's length in years."""
    w = wk[sel]
    x = w[c].to_numpy(float)
    chg = mk[mk["week_start"].isin(w["week_start"])][c + "_chg"].to_numpy(float)
    wr = worst_run_rs(chg)
    py = x.sum() / yrs
    if c == "none":
        n_stop = n_better = np.nan
    else:
        st = w[w[c + "_date"].notna()]
        n_stop, n_better = len(st), int((st[c] > st["none"]).sum())
    return {"weeks": len(x), "Rs a week": x.mean(), "t": tstat(x), "won": (x > 0).mean() * 100,
            "worst week, Rs": x.min(), "worst run on daily marks, Rs": wr, "profit a year, Rs": py,
            "profit a year per rupee of worst run": py / wr if wr > 0 else np.nan,
            "weeks stopped": n_stop, "stops better than holding": n_better}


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
    return {c: all(r[(h, c)] > r[(h, "none")] for h in HALVES) for c, *_ in LEVELS}


# ----------------------------------------------------------------------------- checks
def checks(wk, mk, t, sz):
    """Ties no stop and the 2x level to row 87's saved files and published figures, and no stop to row 79's."""
    rows = []
    s87 = pd.read_csv(mclib.RESULTS / "87_weeks.csv", parse_dates=["week_start", "stop_date"])
    m = wk.merge(s87[["week_start", "unprot", "stop", "stop_date"]], on="week_start", how="outer", indicator=True)
    both = m[m["_merge"] == "both"]
    g1, g2 = float((both["none"] - both["unprot"]).abs().max()), float((both["p2"] - both["stop"]).abs().max())
    dates = bool(((both["p2_date"] == both["stop_date"]) | (both["p2_date"].isna() & both["stop_date"].isna())).all())
    ok1 = len(both) == len(wk) == len(s87) and g1 < 0.006 and g2 < 0.006 and dates
    rows.append({"check": "no stop and the 2x level against row 87's saved weeks (results/87_weeks.csv)",
                 "result": f"{len(both)} of {len(s87)} weeks; largest gaps Rs {g1:.4f} and Rs {g2:.4f} (the file keeps 2 "
                           f"decimals); stop closes {'the same' if dates else 'DIFFERENT'}", "same": "yes" if ok1 else "NO"})
    d87 = pd.read_csv(mclib.RESULTS / "87_daily_marks.csv", parse_dates=["date", "week_start"])
    m = mk.merge(d87[["date", "week_start", "unprot", "stop"]], on=["date", "week_start"], how="outer", indicator=True)
    both = m[m["_merge"] == "both"]
    g3, g4 = float((both["none"] - both["unprot"]).abs().max()), float((both["p2"] - both["stop"]).abs().max())
    ok2 = len(both) == len(mk) == len(d87) and g3 < 0.006 and g4 < 0.006
    rows.append({"check": "no stop and the 2x level against row 87's saved daily marks (results/87_daily_marks.csv)",
                 "result": f"{len(both):,} of {len(d87):,} day-marks; largest gaps Rs {g3:.4f} and Rs {g4:.4f}",
                 "same": "yes" if ok2 else "NO"})
    wr = worst_run_rs(mk["none_chg"].to_numpy())
    ok3 = round(wr) == 44865 and round(wk["none"].min()) == -23981 and round(wk["worst_mid"].min()) == -34064
    rows.append({"check": "row 79's published marks: worst run on daily marks 44,865, worst week -23,981, worst mark -34,064",
                 "result": f"{wr:,.0f}; {wk['none'].min():,.0f}; {wk['worst_mid'].min():,.0f}", "same": "yes" if ok3 else "NO"})
    T = t.set_index(["span", "col"])
    got, ok4 = [], True
    for (h, c), pub in PUB87.items():
        r = T.loc[(h, c)]
        g = (f"{r['weeks']:,.0f}", f"{r['Rs a week']:+,.0f}", f"{r['worst run on daily marks, Rs']:,.0f}",
             f"{r['profit a year per rupee of worst run']:.2f}", "-" if c == "none" else f"{r['weeks stopped']:.0f}")
        ok4 &= g == pub
        got.append(f"{h} {NAME[c].split(' (')[0]}: {' / '.join(g)}")
    better = f"{T.loc[(WHOLE, 'p2'), 'stops better than holding']:.0f}"
    ok4 &= better == PUB87_BETTER
    rows.append({"check": "row 87's published figures (weeks / Rs a week / worst run / per rupee / stops) and 1 stop "
                          "better than holding", "result": "; ".join(got) + f"; better than holding {better}",
                 "same": "yes" if ok4 else "NO"})
    S = sz.set_index("col")
    gs, ok5 = [], True
    for c, pub in PUB87_SIZE.items():
        r = S.loc[c]
        g = (f"{r['risk-managed lots']}", f"{r['Rs a week at risk-managed']:+,.0f}", f"{r['worst run at risk-managed, Rs']:,.0f}",
             f"{r['all-in lots']}", f"{r['Rs a week all-in']:+,.0f}", f"{r['worst run all-in, % of capital']:.0f}%")
        ok5 &= g == pub
        gs.append(f"{NAME[c].split(' (')[0]}: {' / '.join(g)}")
    rows.append({"check": "row 87's the test capital sizes (risk-managed lots / Rs a week / worst run / all-in lots / Rs a week "
                          "/ worst run %)", "result": "; ".join(gs), "same": "yes" if ok5 else "NO"})
    return rows, ok1 and ok2 and ok3 and ok4 and ok5


def stop_sources(wk):
    """How each sold leg was priced at every level's stop close, by comp_b()'s own rule: NSE's close if it traded that
    day, else NSE's settlement price, else row 77's formula (the strike is not in that day's file)."""
    days = sorted({d for c, *_ in LEVELS for d in wk[c + "_date"].dropna()})
    p = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                    usecols=["date", "expiry", "strike", "type", "close", "settle", "contracts"])
    p = p[p["date"].isin(days)].set_index(["date", "expiry", "type", "strike"]).sort_index()
    out = {}
    for c, *_ in LEVELS:
        for _, w in wk[wk[c + "_date"].notna()].iterrows():
            kinds = []
            for kind, K in (("PE", w["put_strike"]), ("CE", w["call_strike"])):
                try:
                    q = p.loc[(w[c + "_date"], w["expiry"], kind, K)]
                    kinds.append("close" if q["contracts"] > 0 and q["close"] > 0 else "settle")
                except KeyError:
                    kinds.append("formula")
            out[(c, w["week_start"])] = kinds
    return out


def registered_row():
    text = (ROOT / "research" / "roadmap.md").read_text()
    m = re.search(r"^\| 94 \|.*$", text, flags=re.M)
    return m.group(0) if m else "(row 94 not found in the roadmap)"


# ----------------------------------------------------------------------------- main
def main():
    args = mclib.cli_args()
    t0 = time.time()
    rep = Report("94_stop_levels", "Row 94 - does any stop level make T1 (row 77) better for the risk taken?",
                 save=args.save)
    print("[1] rebuilding row 77 and its daily marks through row 79's comp_b() ...", flush=True)
    b79, mk79, src79, wk, mk = build()
    tie, okb = r79.tie_b(b79)
    print(pd.DataFrame(tie).set_index("component").to_string())
    if not okb:
        print("TIE-OUT FAILED: comp_b() does not reproduce row 77's published weeks. Stopping before anything new.")
        return 1
    t = table(wk, mk)
    sz, margin, last = sizes(wk, mk)
    chk, okc = checks(wk, mk, t, sz)
    print(pd.DataFrame(chk).set_index("check").to_string())
    if not okc:
        print("CHECK FAILED: the rebuild does not reproduce rows 79 and 87. Stopping before anything new.")
        return 1
    print(f"[2] {len(wk)} weeks, {len(mk):,} day-marks; reading how the stop closes were priced ... "
          f"({time.time() - t0:.0f}s)", flush=True)
    srcs = stop_sources(wk)
    write(rep, wk, mk, t, sz, margin, last, tie, chk, src79, srcs)
    if args.save:
        cols = ["week_start", "exit", "expiry", "half", "S0", "vix0", "put_strike", "call_strike", "credit", "worst_mid",
                "worst_mid_date", "none"] + [x for c, *_ in LEVELS for x in (c, c + "_date")]
        ren = {**CSV_NAME, **{c + "_date": CSV_NAME[c] + "_close" for c, *_ in LEVELS}}
        wk[cols].round(2).rename(columns=ren).to_csv(mclib.RESULTS / "94_weeks.csv", index=False, date_format="%Y-%m-%d")
        mk[["date", "week_start", "half"] + [c for c, _, _ in PLANS]].round(2).rename(columns=CSV_NAME).to_csv(
            mclib.RESULTS / "94_daily_marks.csv", index=False, date_format="%Y-%m-%d")
        print("[saved results/94_weeks.csv, results/94_daily_marks.csv]")
    rep.save()
    print(f"[done] {time.time() - t0:.0f}s")
    return 0


# ----------------------------------------------------------------------------- the report
TAB_FMT = {"weeks": "{:,.0f}", "Rs a week": "{:+,.0f}", "t": "{:.2f}", "won": "{:.0f}%", "worst week, Rs": "{:+,.0f}",
           "worst run on daily marks, Rs": "{:,.0f}", "profit a year, Rs": "{:+,.0f}",
           "profit a year per rupee of worst run": "{:.2f}", "weeks stopped": "{:,.0f}",
           "stops better than holding": "{:,.0f}"}


def span_table(t, h):
    out = t[t["span"] == h].drop(columns=["span", "col"]).set_index("plan")
    out = fmt(out, TAB_FMT)
    for c in ("weeks stopped", "stops better than holding"):
        out[c] = ["-" if isinstance(v, float) and np.isnan(v) else v for v in out[c]]
    return out


def write(rep, wk, mk, t, sz, margin, last, tie, chk, src79, srcs):
    close = r76.load_close()
    T = t.set_index(["span", "col"])
    PR, WR, RW, WW = ("profit a year per rupee of worst run", "worst run on daily marks, Rs", "Rs a week",
                      "worst week, Rs")
    h1, h2 = HALVES
    n = len(wk)
    lv = [c for c, *_ in LEVELS]
    helps = verdicts(t)
    yes = [c for c in lv if helps[c]]
    gap = lambda c: min(T.loc[(h, c), PR] - T.loc[(h, "none"), PR] for h in HALVES)
    nst = {c: int(T.loc[(WHOLE, c), "weeks stopped"]) for c in lv}
    nbt = {c: int(T.loc[(WHOLE, c), "stops better than holding"]) for c in lv}
    pair = lambda c: (f"{T.loc[(h1, c), PR]:.2f} against {T.loc[(h1, 'none'), PR]:.2f} in {h1}, "
                      f"{T.loc[(h2, c), PR]:.2f} against {T.loc[(h2, 'none'), PR]:.2f} from 2024")
    names = lambda cs: " and ".join([", ".join(SHORT[c] for c in cs[:-1]), SHORT[cs[-1]]] if len(cs) > 1 else
                                    [SHORT[c] for c in cs])
    levels_n = lambda k: "No level" if k == 0 else ("1 level" if k == 1 else f"{k} levels")
    up1 = [c for c in lv if T.loc[(h1, c), PR] > T.loc[(h1, "none"), PR]]
    up2 = [c for c in lv if T.loc[(h2, c), PR] > T.loc[(h2, "none"), PR]]
    one_half = [c for c in lv if (c in up1) != (c in up2)]
    vals = lambda cs, h: " and ".join(f"{T.loc[(h, c), PR]:.2f}" for c in cs)
    # the single week where a stop gained most against holding, and the one where it cost most
    eff = pd.DataFrame({c: wk[c] - wk["none"] for c in lv})
    gi, ci = eff.max(axis=1).idxmax(), eff.min(axis=1).idxmin()
    g_lv = [c for c in lv if abs(eff.loc[gi, c] - eff.loc[gi].max()) < 0.5]
    c_lv = [c for c in lv if abs(eff.loc[ci, c] - eff.loc[ci].min()) < 0.5]
    gw, cw = wk.loc[gi], wk.loc[ci]
    key_weeks = (f"The stops' biggest gain was the week of {gw['week_start'].date()}: {names(g_lv)} bought back at "
                 f"Rs {gw[g_lv[0]]:+,.0f} against Rs {gw['none']:+,.0f} held to the last close (the week's worst mid-week "
                 f"mark was Rs {gw['worst_mid']:+,.0f}). Their biggest cost was the week of {cw['week_start'].date()}: "
                 f"{names(c_lv)} bought back at Rs {cw[c_lv[0]]:+,.0f} against Rs {cw['none']:+,.0f} held.")

    # ---------------- first line
    nw, nwr = T.loc[(WHOLE, "none"), RW], T.loc[(WHOLE, "none"), WR]
    if yes:
        c = max(yes, key=gap)
        ans = (f"YES ON PAPER, for {', '.join(NAME[x] for x in yes)}, as a candidate only: profit a year per rupee of worst "
               f"run on daily marks beat no stop in both halves ({NAME[c]}: {pair(c)}). It earns Rs "
               f"{T.loc[(WHOLE, c), RW]:+,.0f} a week a lot, worst run on daily marks Rs {T.loc[(WHOLE, c), WR]:,.0f}, "
               f"against no stop's Rs {nw:+,.0f} and Rs {nwr:,.0f}. Six levels were tried on weeks already studied, so "
               f"it needs future weeks before it counts.")
    else:
        ans = (f"NO. None of the 6 stop levels beat no stop on profit a year per rupee of worst run on daily marks in both "
               f"{h1} and 2024 on. With no stop T1 earns Rs {nw:+,.0f} a week a lot, worst run on daily marks "
               f"Rs {nwr:,.0f}; "
               + ("every level earned less a week." if all(T.loc[(WHOLE, c), RW] < nw for c in lv) else
                  f"{sum(T.loc[(WHOLE, c), RW] < nw for c in lv)} of the 6 levels earned less a week.")
               + (f" {names(up1)} scored higher in {h1} ({vals(up1, h1)} against {T.loc[(h1, 'none'), PR]:.2f}) but lower "
                  f"from 2024 ({vals(up1, h2)} against {T.loc[(h2, 'none'), PR]:.2f})."
                  if up1 and not up2 else ""))
    rep.headline = textwrap.fill(f"Is a stop working after cost? {ans}", WRAP)
    print("\n" + rep.headline)

    say(rep, "Terms are explained in plain words in GLOSSARY.md; new ones are explained where they first appear. Every "
             "rupee figure is after the discount broker's charges and row 77's half-spread of Rs 0.05 a unit on every order, through "
             "row 77's own cost function, per lot of 65 units. This row is a measurement with a bar. It is not new "
             "evidence that the strangle has an edge: every week in it was already read by rows 77, 79 and 87.")
    say(rep, "What was tested. T1 (row 77) sells a NIFTY strangle at the close of each week's first trading day: a put "
             "about 1.5 'moves' below the index and a call 1.5 moves above it, on next week's contract, one lot of 65. "
             "It buys both back at the close of the week's last trading day. It has no stop. This row adds one stop at a "
             "time. Each is checked at every close from Tuesday to the day before exit (usually Thursday). If the "
             "position's loss at that close reaches the level, both legs are bought back there and the week is over. "
             "Three levels are set by the premium collected: a loss of 1, 2 or 3 times it. Three are set by capital: a "
             "loss of Rs 2,500, 5,000 or 7,500 a lot, which is 1%, 2% or 3% of the test capital at 4 lots. A level 'helps' "
             "only if it earns more profit a year per rupee of its worst run, measured at every daily close, than no "
             "stop, in both 2019-2023 and 2024 on.")
    less = [c for c in lv if T.loc[(WHOLE, c), RW] < nw]
    say(rep, f"What happened. Depending on the level, the stop fired in {min(nst.values())} to {max(nst.values())} of "
             f"{n} weeks (" + ", ".join(f"{SHORT[c]} {nst[c]}" for c in lv) + "). Across the six levels, "
             f"{sum(nbt.values())} of {sum(nst.values())} stops ended better than holding to the week's last close. "
             + (f"Every level earned less a week than no stop (Rs {nw:+,.0f}): "
                if len(less) == len(lv) else f"{len(less)} of the 6 levels earned less a week than no stop (Rs {nw:+,.0f}): ")
             + ", ".join(f"{SHORT[c]} Rs {T.loc[(WHOLE, c), RW]:+,.0f}" for c in lv) + ". "
             + (f"{len(yes)} level{'s' if len(yes) != 1 else ''} cleared the bar. " if yes else "No level cleared the bar. ")
             + key_weeks)

    rep.h("The bar, level by level")
    say(rep, "One row is one stop level. Each pair of columns gives that level's profit a year per rupee of worst run on "
             "daily marks, and no stop's, in one half; 'helps' is yes only if the level is higher in both halves.")
    vt = pd.DataFrame([{"level": NAME[c], f"{h1}, level": T.loc[(h1, c), PR], f"{h1}, no stop": T.loc[(h1, 'none'), PR],
                        f"{h2}, level": T.loc[(h2, c), PR], f"{h2}, no stop": T.loc[(h2, 'none'), PR],
                        "helps": "yes" if helps[c] else "no"} for c in lv]).set_index("level")
    rep.table(vt, floatfmt=".2f")
    say(rep, f"What this table says: {levels_n(len(yes)).lower() if not yes else levels_n(len(yes))} "
             f"clear{'s' if len(yes) <= 1 else ''} the bar"
             + (f" ({names(yes)})" if yes else "")
             + f". In {h1}, {levels_n(len(up1)).lower()} scored higher than no stop"
             + (f" ({names(up1)})" if up1 else "")
             + f"; from 2024, {levels_n(len(up2)).lower()} did" + (f" ({names(up2)})" if up2 else "") + ".")

    rep.h("The row, as registered (printed as written)")
    rep.text("```\n" + "\n".join(textwrap.wrap(registered_row(), 120, break_on_hyphens=False, break_long_words=False))
             + "\n```")

    rep.h("How the row was read, fixed before the first run")
    say(rep, f"The row leaves {len(READINGS)} points open. Each was settled in the script before any result was computed:")
    for i, x in enumerate(READINGS, 1):
        say(rep, f"{i}. {x}")
    say(rep, "Nothing was amended at review.")

    # ---------------- step zero
    rep.h("Step zero: rows 77, 79 and 87 rebuilt to the paisa")
    say(rep, "One row is one check. 'result' is what this script got; 'same' must be yes before anything new is shown.")
    tz = [{"check": "row 77 'always trade' 1.5 sigma through comp_b(); published " + x["published"],
           "result": x["rebuilt"], "same": x["same"]} for x in tie] + chk
    rep.table(pd.DataFrame(tz).set_index("check"))
    say(rep, "What this table says: row 77 is rebuilt exactly as published, and the 2x level reproduces row 87's stop on "
             "every week, every day and every published figure, so the other five levels are built the same way.")

    # ---------------- the three spans
    cols_note = ("'Rs a week' is the average result per lot after cost. 't' is the luck-wobble (t-stat): the average "
                 "divided by how much luck alone moves it; above 2 is rarely luck. 'won' is the share of weeks that made "
                 "money. 'worst week' is the worst single week as booked. 'worst run on daily marks' is the largest fall "
                 "of the running total, measured at every daily close. 'profit a year per rupee of worst run' is the "
                 "bar: higher is better. 'weeks stopped' counts weeks the level fired; 'stops better than holding' counts "
                 "those that booked more than holding to the last close.")
    for h, title in ((WHOLE, f"All {n} weeks, 2019-2026"), (h1, "2019-2023"), (h2, "Since 2024 (2024 on)")):
        rep.h(title)
        k = int(T.loc[(h, "none"), "weeks"])
        say(rep, f"One row is no stop or one stop level, on the {k} weeks of {h if h != WHOLE else 'the whole record'}. "
                 + (cols_note if h == WHOLE else "Columns as in the table for all weeks."))
        rep.table(span_table(t, h), floatfmt=".2f")
        lw = [c for c in lv if T.loc[(h, c), RW] < T.loc[(h, "none"), RW]]
        sr = [c for c in lv if T.loc[(h, c), WR] < T.loc[(h, "none"), WR]]
        ww = [c for c in lv if T.loc[(h, c), WW] > T.loc[(h, "none"), WW] + 0.5]
        say(rep, f"What this table says: "
                 + (f"every level earned less a week than no stop (Rs {T.loc[(h, 'none'), RW]:+,.0f}). "
                    if len(lw) == len(lv) else
                    f"{len(lw)} of the 6 levels earned less a week than no stop (Rs {T.loc[(h, 'none'), RW]:+,.0f}). ")
                 + (f"{levels_n(len(sr))} had a smaller worst run on daily marks than no stop's "
                    f"Rs {T.loc[(h, 'none'), WR]:,.0f}"
                    + (f" ({', '.join(f'{SHORT[c]} Rs {T.loc[(h, c), WR]:,.0f}' for c in sr)})" if sr else "")
                    + ". ")
                 + (f"{levels_n(len(ww))} had a smaller worst week than no stop's Rs {T.loc[(h, 'none'), WW]:+,.0f}"
                    + (f" ({', '.join(f'{SHORT[c]} Rs {T.loc[(h, c), WW]:+,.0f}' for c in ww)})" if ww else "")
                    + ". ")
                 + f"Per rupee of worst run, no stop scored {T.loc[(h, 'none'), PR]:.2f}; the levels scored "
                 + ", ".join(f"{T.loc[(h, c), PR]:.2f} ({SHORT[c]})" for c in lv) + ".")

    # ---------------- what the stops did
    rep.h("What the stops did")
    say(rep, "One row is one stop level, on all weeks. 'booked at the stops' adds up what each stopped week booked at its "
             "stop close; 'held to the last close' adds up what row 77 booked in the same weeks; 'the stops' effect' is "
             "the difference. 'stops on a formula-priced close' counts stops where at least one leg had no NSE price that "
             "day and was valued by row 77's formula, the least reliable kind of mark.")
    sd = []
    for c in lv:
        st = wk[wk[c + "_date"].notna()]
        nform = sum("formula" in srcs[(c, ws)] for ws in st["week_start"])
        sd.append({"level": NAME[c], "weeks stopped": len(st), "better than holding": int((st[c] > st["none"]).sum()),
                   "worse than holding": int((st[c] < st["none"]).sum()), "booked at the stops, Rs": st[c].sum(),
                   "held to the last close, Rs": st["none"].sum(), "the stops' effect, Rs": (st[c] - st["none"]).sum(),
                   "stops on a formula-priced close": nform})
    sd = pd.DataFrame(sd).set_index("level")
    rep.table(fmt(sd, {"booked at the stops, Rs": "{:+,.0f}", "held to the last close, Rs": "{:+,.0f}",
                       "the stops' effect, Rs": "{:+,.0f}"}), floatfmt=",.0f")
    eff_l = sd["the stops' effect, Rs"]
    neg = [c for c in lv if eff_l[NAME[c]] < 0]
    worse_all, stops_all = int(sd["worse than holding"].sum()), int(sd["weeks stopped"].sum())
    say(rep, f"What this table says: in {len(neg)} of the 6 levels the stops booked less in all than holding on to the "
             f"week's last close would have; the stops' effect ran from Rs {eff_l.min():+,.0f} to Rs {eff_l.max():+,.0f} a "
             f"lot over the whole record. Across the six levels, {worse_all} of the {stops_all} stops ended worse than "
             f"holding.")

    # ---------------- every stopped week
    rep.h("Every week a stop fired")
    any_stop = wk[wk[[c + "_date" for c in lv]].notna().any(axis=1)].copy()
    say(rep, f"One row is one week in which at least one level fired ({len(any_stop)} weeks). 'premium' is what the "
             f"strangle collected; 'NIFTY by the last close' is the index move from the entry close to the week's last "
             f"close; 'worst mid-week mark' is the lowest daily-close valuation before the exit day; 'no stop' is what "
             f"row 77 booked. Each level's column is what it booked, or '-' if it did not fire that week.")
    ew = pd.DataFrame({"week of": any_stop["week_start"].dt.date, "premium, Rs": any_stop["credit"],
                       "NIFTY by the last close, %": (close.reindex(any_stop["exit"]).to_numpy()
                                                      / any_stop["S0"].to_numpy() - 1) * 100,
                       "worst mid-week mark, Rs": any_stop["worst_mid"], "no stop, Rs": any_stop["none"]})
    for c in lv:
        ew[SHORT[c]] = [f"{v:+,.0f}" if pd.notna(d) else "-" for v, d in zip(any_stop[c], any_stop[c + "_date"])]
    ew = ew.set_index("week of")
    rep.table(fmt(ew, {"premium, Rs": "{:,.0f}", "NIFTY by the last close, %": "{:+.1f}",
                       "worst mid-week mark, Rs": "{:+,.0f}", "no stop, Rs": "{:+,.0f}"}), floatfmt="+.1f")
    ended_pos = int((any_stop["none"] > 0).sum())
    say(rep, f"What this table says: in {ended_pos} of these {len(any_stop)} weeks the strangle still ended the week "
             f"with a profit when held to the last close, so every stop that fired in them turned a winning week into a "
             f"loss. A stop booked more than holding only in weeks whose loss kept growing after the stop close. "
             + key_weeks)

    # ---------------- by year
    rep.h("By year")
    yb = by_year(wk, mk)
    piv = lambda col: yb.pivot(index="year", columns="col", values=col)[[c for c, _, _ in PLANS]].rename(columns=SHORT)
    say(rep, "One row is one calendar year, by the week's start (2019 starts in February and 2026 ends in September). Each "
             "column is no stop or one stop level. First, the average result a week, rupees per lot after cost.")
    a = piv("Rs a week")
    rep.table(a, floatfmt="+,.0f")
    d = {c: a[SHORT[c]] - a["no stop"] for c in lv}
    ny = len(a)
    say(rep, f"What this table says: no stop made money in {int((a['no stop'] > 0).sum())} of {ny} years. Against no "
             f"stop, each level's years lower / the same / higher: "
             + ", ".join(f"{SHORT[c]} {int((d[c] < -0.005).sum())} / {int((d[c].abs() <= 0.005).sum())} / "
                         f"{int((d[c] > 0.005).sum())}" for c in lv) + ".")
    say(rep, "Weeks stopped in each year, with how many of them ended better than holding in brackets.")
    s1, s2 = piv("weeks stopped"), piv("stops better than holding")
    sy = s1.drop(columns=["no stop"]).copy()
    for col in sy.columns:
        sy[col] = [f"{int(a_)} ({int(b_)})" for a_, b_ in zip(s1[col], s2[col])]
    rep.table(sy)
    tot = s1.drop(columns=["no stop"]).sum(axis=1)
    say(rep, f"What this table says: the stops fired most in {', '.join(str(y) for y in tot.nlargest(2).index)} "
             f"({', '.join(f'{int(v)}' for v in tot.nlargest(2))} stops across the six levels). In no year did one level "
             f"have more than {int(s2.drop(columns=['no stop']).max().max())} stops that ended better than holding.")
    say(rep, "The worst single week in each year, rupees per lot.")
    wy = piv("worst week, Rs")
    rep.table(wy, floatfmt="+,.0f")
    worse_y = {c: [str(y) for y in wy.index if wy.loc[y, SHORT[c]] < wy.loc[y, "no stop"] - 0.5] for c in lv}
    say(rep, "What this table says: a stop can only change a year's worst week when it fires in that week. A level made "
             "a year's worst week worse than no stop in: "
             + "; ".join(f"{SHORT[c]} {', '.join(worse_y[c]) if worse_y[c] else 'no year'}" for c in lv) + ".")
    say(rep, "The worst losing run on daily marks inside each year, rupees per lot.")
    wry = piv("worst run on daily marks, Rs")
    rep.table(wry, floatfmt=",.0f")
    smaller = {c: [str(y) for y in wry.index if wry.loc[y, SHORT[c]] < wry.loc[y, "no stop"] - 0.5] for c in lv}
    say(rep, "What this table says: a level had a smaller worst run than no stop in: "
             + "; ".join(f"{SHORT[c]} {', '.join(smaller[c]) if smaller[c] else 'no year'}" for c in lv)
             + f". No stop's worst year was {wry['no stop'].idxmax()} (Rs {wry['no stop'].max():,.0f}).")
    say(rep, "Profit a year per rupee of worst run inside each year (the bar's measure, year by year; higher is better).")
    pv = piv("profit a year per rupee of worst run")
    rep.table(pv, floatfmt=".2f")
    beat = {c: int((pv[SHORT[c]] > pv["no stop"] + 1e-9).sum()) for c in lv}
    say(rep, f"What this table says: year by year, each level scored higher than no stop per rupee of worst run in this "
             f"many of the {ny} years: " + ", ".join(f"{SHORT[c]} {beat[c]}" for c in lv) + ".")

    # ---------------- the test capital
    rep.h("What it means on the test capital")
    say(rep, f"Margin is an assumption, not the exchange's SPAN figure: 11% of the contract value, about Rs {margin:,.0f} "
             f"a lot at the last week's index (NIFTY {last['S0']:,.0f}, week of {last['week_start'].date()}). A stop does "
             f"not lower it. One row is no stop or one level, on all {n} weeks. 'worst run' is on daily marks, 2019-2026. "
             f"'risk-managed lots' is the most whole lots whose worst run stays within 20% of the test capital, and never more "
             f"than margin allows; 'set by' says which limit binds. 'all-in lots' is the most the margin allows. Both are "
             f"sized on the whole record, in-sample.")
    szt = sz.drop(columns=["col"]).set_index("plan")
    rep.table(fmt(szt, {"worst run, one lot, Rs": "{:,.0f}", "Rs a week at risk-managed": "{:+,.0f}",
                        "worst run at risk-managed, Rs": "{:,.0f}", "Rs a week all-in": "{:+,.0f}",
                        "worst run all-in, % of capital": "{:.0f}%"}))
    S = sz.set_index("col")
    rk = lambda c: S.loc[c, "Rs a week at risk-managed"]
    more = [c for c in lv if rk(c) > rk("none")]
    since = lambda c: (f"since 2024 {SHORT[c]} earned Rs {T.loc[(h2, c), RW]:+,.0f} a week a lot against no stop's "
                       f"Rs {T.loc[(h2, 'none'), RW]:+,.0f}")
    say(rep, f"What this table says: with no stop T1 carries {S.loc['none', 'risk-managed lots']} lots at the risk-managed "
             f"size, Rs {rk('none'):+,.0f} a week, worst run Rs {S.loc['none', 'worst run at risk-managed, Rs']:,.0f}. "
             + (f"{levels_n(len(more))} earned more a week at its own risk-managed size ("
                + ", ".join(f"{SHORT[c]}: {S.loc[c, 'risk-managed lots']} lots, Rs {rk(c):+,.0f}" for c in more)
                + "), because its worst run on record is smaller; that size is set in-sample, and "
                + "; ".join(since(c) for c in more)
                if more else "No level earned more a week at its own risk-managed size")
             + f". At the all-in size, {S.loc['none', 'all-in lots']} lots, margin binds for every plan.")

    # ---------------- pricing
    rep.h("How the marks were priced")
    say(rep, "One row is one kind of mark. The first three rows count every mid-week mark of the two sold legs (row 79's "
             "counts); the last counts the legs at the stop closes of all six levels together.")
    allstops = [k for kk in srcs.values() for k in kk]
    pr = pd.DataFrame([{"marks": "sold legs, every mid-week close (row 79)", "NSE close": src79["close"],
                        "settlement": src79["settle"], "formula": src79["formula"]},
                       {"marks": "sold legs at the stop closes, six levels", "NSE close": allstops.count("close"),
                        "settlement": allstops.count("settle"), "formula": allstops.count("formula")}]).set_index("marks")
    rep.table(pr, floatfmt=",.0f")
    say(rep, f"What this table says: {allstops.count('formula')} of the {len(allstops)} leg prices at the stop closes "
             f"came from row 77's formula. Row 29 found that Black-Scholes off India VIX is biased, so those stops are the "
             f"least reliable figures here. The rest are NSE's own closing prices.")
    wi = wk.set_index("week_start")
    fr = [{"week of": ws.date(), "stop close": wi.loc[ws, c + "_date"].date(),
           "legs priced by the formula": " and ".join(nm for nm, s in zip(("put", "call"), k) if s == "formula"),
           "booked at the stop, Rs": wi.loc[ws, c], "no stop, Rs": wi.loc[ws, "none"], "level": SHORT[c]}
          for (c, ws), k in srcs.items() if "formula" in k]
    if fr:
        fr = (pd.DataFrame(fr).groupby(["week of", "stop close", "legs priced by the formula", "booked at the stop, Rs",
                                        "no stop, Rs"], sort=True)["level"].agg(", ".join).reset_index())
        say(rep, "One row is one stop close where at least one sold leg had no NSE price and was valued by the formula; "
                 "'level' lists the stop levels that bought back there.")
        rep.table(fmt(fr, {"booked at the stop, Rs": "{:+,.0f}", "no stop, Rs": "{:+,.0f}"}), index=False)
        g_formula = [c for c in g_lv if "formula" in srcs[(c, gw["week_start"])]]
        c_formula = [c for c in c_lv if "formula" in srcs[(c, cw["week_start"])]]
        say(rep, f"What this table says: the stops' biggest gain (week of {gw['week_start'].date()}) "
                 + ("rests on a formula price" if g_formula else "rests on NSE's own closing prices")
                 + f", and their biggest cost (week of {cw['week_start'].date()}) "
                 + ("rests on a formula price." if c_formula else "rests on NSE's own closing prices."))

    # ---------------- conclusions
    rep.h("What this measurement says")
    say(rep, f"1. {'No stop level makes T1 better for the risk taken' if not yes else 'Some stop levels clear the bar'} by "
             f"the row's bar: profit a year per rupee of worst run on daily marks, higher than no stop in both "
             f"{h1} and 2024 on. "
             + (f"{', '.join(NAME[c] for c in yes)} cleared it; with 6 levels tried on weeks already studied, that makes "
                f"{'it a candidate' if len(yes) == 1 else 'them candidates'} to check on future weeks, not proof."
                if yes else
                (f"{names(one_half)} scored higher than no stop in one half only: "
                 + "; ".join(f"{SHORT[c]} {pair(c)}" for c in one_half) + ". "
                 if one_half else "Every level scored lower than no stop in both halves. ")
                + key_weeks))
    say(rep, f"2. Stops on daily closes fire after the fall. Across the six levels {sum(nst.values())} stops fired; "
             f"{sum(nbt.values())} ended better than holding to the week's last close and {worse_all} worse. "
             + ("In most stopped weeks the position recovered some of its loss by the last close, so the stop locked in "
                "a bigger loss than holding booked." if worse_all > stops_all / 2 else
                "In most stopped weeks the loss kept growing after the stop close, so the stop saved money there."))
    say(rep, f"3. On the test capital, no stop carries {S.loc['none', 'risk-managed lots']} lots at the risk-managed size, "
             f"Rs {rk('none'):+,.0f} a week. "
             + (f"{names(more)} earned more a week at {'its' if len(more) == 1 else 'their'} own risk-managed size ("
                + ", ".join(f"{SHORT[c]} {S.loc[c, 'risk-managed lots']} lots, Rs {rk(c):+,.0f}" for c in more)
                + f"), but that size is set in-sample: it rests on cutting no stop's worst run, which came in "
                  f"{wry['no stop'].idxmax()} (Rs {wry['no stop'].max():,.0f} that year), and "
                + "; ".join(since(c) for c in more) + "."
                if more else "No level earned more a week at its own risk-managed size.")
             + " Margin, not the stop, limits the all-in size.")
    say(rep, "4. The limits. Stops are checked only at daily closes. A real stop can fire during the day at a worse "
             "price, and this data has no intraday prices for these weeks. Some crash-week marks come from row 77's "
             "formula. The forward weeks from 19 October 2026 are outside this row's data; what a stop would have done in "
             "them needs its own registered row.")
    say(rep, "5. All of this is on paper, on weeks already read by rows 77, 79 and 87, so it is not new evidence that the "
             "strangle earns money. It is a measurement of what the data says, not advice.")


if __name__ == "__main__":
    raise SystemExit(main())
