"""
Step 27 - conditional overnight hold, decided at 15:15 (roadmap row 27; re-run of step 4 with the real decision time).

THE RULE (pre-registered in research/roadmap.md row 27, copied verbatim, not tuned here):
    one state, fixed here: D(t) > 0 as read at 15:15 (price at 15:15 above yesterday's close);
    long 15:15 -> 09:15 open on those days only. Control: every night, and D(t) <= 0 nights

In minute-bar terms: D(t) > 0 means the 15:15 minute-bar close is above yesterday's 15:29 minute-bar close.
Buy at the 15:15 close, sell at the next day's 09:15 open. A third control reads the same state at 15:29 and
enters at 15:29 - that is what step 4 did - so the reader sees what the earlier decision time costs.

WHY 15:15 (NOTES.md, "Decision time is 15:15"): after 15:30 GIFT Nifty gives the gap away and nothing can be
traded; a rule that needs the 15:29 close is not a rule anyone can follow.

DATA: data/NIFTY 50_minute.csv (Kaggle, 2015-01-09 to 2026-05-15), 09:15-15:30 bars, days with < 300 bars
dropped exactly as mclib.load_tradeable_daily does. A night is tradeable only when yesterday, today and tomorrow
are all valid days.

SPLIT: 2015-2021 and 2022-2026-05 side by side. BOTH ARE IN-SAMPLE. Step 4 already read the 2022+ rows for
the overnight rule, so nothing in this file is out of sample. The roadmap says the pass is FORWARD-ONLY:
    forward mean gap per night > 0.10% at p<0.05, 250-night stopping rule (research/evidence-audit.md sec 5 item 5)
The forward series is collected by 27_collect_1515.py into data/NIFTY 50_1515.csv (Yahoo ^NSEI 1-minute bars).
Grade until then: NOT YET TESTABLE. The pre-registered threshold is never moved after seeing a result.

COST: the project's one figure, from costs.py: a NIFTY futures round trip at the discount broker. Rupees are for one lot of 75
at the index level on the night; margin 13% of contract value.

Run:  .venv/bin/python 27_overnight_1515.py                (prints only)
      .venv/bin/python 27_overnight_1515.py --save         (also writes results/27_overnight_1515.md)
      flags: --start YYYY-MM-DD, --split YYYY-MM-DD (default 2022-01-01)
Deterministic: no random numbers anywhere.
"""
import argparse
import math
import textwrap

import numpy as np
import pandas as pd

import costs
from mclib import DATA, LOT, MARGIN_PCT, MIN_BARS, Report, of, rs, size_on_capital, sizing_table, worst_run_rs

COST_RT = costs.futures_rt_pct("discount")                 # percent of contract value per round trip, THE cost
FORWARD_CSV = DATA / "NIFTY 50_1515.csv"
WRAP = 140
RULE = ("one state, fixed here: D(t) > 0 as read at 15:15 (price at 15:15 above yesterday's close); "
        "long 15:15 -> 09:15 open on those days only. Control: every night, and D(t) <= 0 nights")
PASS = ("forward mean gap per night > 0.10% at p<0.05, 250-night stopping rule (research/evidence-audit.md sec 5 item 5)")
ROWS = [("up at 15:15, buy at 15:15", "ret_1515", "D1515", True, "c1515"),
        ("up at 15:29, buy at 15:29 (what step 4 did)", "ret_1529", "D1529", True, "c1529"),
        ("down at 15:15, buy at 15:15 (control)", "ret_1515", "D1515", False, "c1515"),
        ("every night, buy at 15:15 (control)", "ret_1515", None, None, "c1515")]


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


# ----------------------------------------------------------------------------- data
def build_days(min_bars: int = MIN_BARS) -> pd.DataFrame:
    """One row per trading day with the four prices the rule needs, plus the validity flags."""
    mn = pd.read_csv(DATA / "NIFTY 50_minute.csv", parse_dates=["date"]).set_index("date").sort_index()
    mn.index = mn.index.floor("min")            # a few 2015 bars are stamped hh:mm:01; 15:15:01 is the 15:15 bar
    mn = mn.between_time("09:15", "15:30")
    day = mn.index.normalize()
    g = mn.groupby(day)
    d = pd.DataFrame({"o0915": g["open"].first(), "c1529": g["close"].last(), "bars": g.size()})
    upto = mn.between_time("09:15", "15:15")
    g15 = upto.groupby(upto.index.normalize())
    d["c1515"] = g15["close"].last()
    d["valid"] = d["bars"] >= min_bars
    d["prev_valid"] = d["valid"].shift(1, fill_value=False)
    d["next_valid"] = d["valid"].shift(-1, fill_value=False)
    d["prev_c1529"] = d["c1529"].shift(1)
    d["next_o0915"] = d["o0915"].shift(-1)
    d["tradeable"] = d["valid"] & d["prev_valid"] & d["next_valid"] & d["c1515"].notna()
    d["D1515"] = d["c1515"] > d["prev_c1529"]
    d["D1529"] = d["c1529"] > d["prev_c1529"]
    d["ret_1515"] = (d["next_o0915"] / d["c1515"] - 1) * 100
    d["ret_1529"] = (d["next_o0915"] / d["c1529"] - 1) * 100
    d.loc[~d["tradeable"], ["ret_1515", "ret_1529"]] = np.nan
    return d


def series(d: pd.DataFrame, ret_col: str, state_col, want, base_col: str):
    """(% return before cost, index level at entry) on the nights the strategy trades."""
    r = d[ret_col]
    if state_col is not None:
        r = r.where(d[state_col] == want)
    m = r.notna()
    return r[m], d.loc[m, base_col]


def stats(gross: pd.Series, base: pd.Series) -> dict:
    """Everything after cost; rupees for one lot at the index level on the night."""
    n = len(gross)
    if n == 0:
        return {"n": 0}
    net = gross - COST_RT
    rupees = net / 100 * base * LOT
    se = net.std(ddof=1) / math.sqrt(n) if n > 1 else np.nan
    eq = (1 + net / 100).cumprod()
    return {"n": n, "mean_%": net.mean(), "sigma_%": net.std(ddof=1), "se": se, "t": net.mean() / se if se and se > 0 else np.nan,
            "hits": int((net > 0).sum()), "total_%": (eq.iloc[-1] - 1) * 100, "mean_rs": rupees.mean(), "rupees": rupees,
            "dd_rs": worst_run_rs(rupees), "margin": float((base * LOT * MARGIN_PCT / 100).mean())}


def nights_for_t2(s: dict) -> str:
    if s["n"] == 0 or not (s["mean_%"] > 0):
        return "not reachable (the average night is not positive)"
    need = math.ceil((2 * s["sigma_%"] / s["mean_%"]) ** 2)
    return f"{need:,} nights ({'within' if need <= 250 else 'beyond'} the 250-night stopping rule)"


def scoreable_forward_nights() -> int:
    if not FORWARD_CSV.exists():
        return 0
    f = pd.read_csv(FORWARD_CSV).sort_values("date")
    has_exit = f["open_0915"].shift(-1).notna()
    consecutive = f["prev_close_1529"].shift(-1).notna()
    return int((f["prev_close_1529"].notna() & has_exit & consecutive).sum())


def block(p: pd.DataFrame) -> pd.DataFrame:
    """One row per strategy over one period, after cost, one lot."""
    out = {}
    for name, rc, sc, want, bc in ROWS:
        s = stats(*series(p, rc, sc, want, bc))
        if s["n"] == 0:
            out[name] = {"nights held": 0}
            continue
        out[name] = {"nights held": f"{s['n']:,}", "nights that made money": of(s["hits"], s["n"]),
                     "profit per night, % of index": f"{s['mean_%']:+.4f}", "profit per night, Rs (one lot)": rs(s["mean_rs"]),
                     "t-stat": f"{s['t']:+.2f}", "total over the period, %": f"{s['total_%']:+.0f}",
                     "worst losing run, Rs (one lot)": f"-{s['dd_rs']:,.0f}"}
    df = pd.DataFrame(out).T
    df.index.name = "strategy"
    return df


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/27_overnight_1515.md")
    ap.add_argument("--start", default=None, help="first date to analyse, e.g. 2018-01-01 (default: whole file)")
    ap.add_argument("--split", default="2022-01-01", help="first day of the second in-sample period")
    a = ap.parse_args()
    split = pd.Timestamp(a.split)

    d = build_days()
    if a.start:
        d = d.loc[pd.Timestamp(a.start):]
    tr = d[d["tradeable"]]
    p1, p2 = tr[tr.index < split], tr[tr.index >= split]
    r24 = tr.loc["2024-01-01":]
    lab1 = f"{p1.index.min().date()} to {p1.index.max().date()}" if len(p1) else "empty"
    lab2 = f"{p2.index.min().date()} to {p2.index.max().date()}" if len(p2) else "empty"
    rule = lambda p: stats(*series(p, "ret_1515", "D1515", True, "c1515"))
    s_all, s1, s2, s24 = rule(tr), rule(p1), rule(p2), rule(r24)
    c2 = stats(*series(p2, "ret_1529", "D1529", True, "c1529"))
    u2 = stats(*series(p2, "ret_1515", None, None, "c1515"))
    dis = int((tr["D1515"] != tr["D1529"]).sum())
    fwd_n = scoreable_forward_nights()
    sz = size_on_capital(s2["rupees"], s2["margin"], record_rs=s_all["rupees"])

    rep = Report("27_overnight_1515", "Step 27 - hold overnight when the day is up at 15:15, after cost (roadmap row 27)", save=a.save)
    rep.answer(False, s2["mean_rs"] * sz["risk_lots"], "night", sz["risk_dd"], prefix="NO, not proven yet")
    say(rep, f"The pass is forward-only and the forward file holds {fwd_n} scoreable nights of the 250 it asks for, so the grade is NOT YET "
             f"TESTABLE. The rupee figure above is what the rule made on past data it had already been read off, not a test result.")

    say(rep, f"What was tested. At 15:15, the last moment anyone can act before the close, check whether NIFTY is above yesterday's close. "
             f"If it is, buy one futures lot at the 15:15 price and sell it at the 09:15 open the next morning; otherwise stay out. Three "
             f"controls: the same rule read and entered at 15:29 (what step 4 did), the down days, and every night unconditionally. "
             f"Tradeable minute-bar prices {d.index.min().date()} to {d.index.max().date()}, {len(tr):,} tradeable nights. The cost is "
             f"{COST_RT:.4f}% of the contract value per round trip at the discount broker, from costs.py; rupees are for one lot of {LOT}.")
    say(rep, f"What happened. Over {lab1} the rule made {s1['mean_%']:+.4f}% of the index a night, Rs {s1['mean_rs']:,.0f} a lot, t-stat "
             f"{s1['t']:.2f} (the average is {s1['t']:.1f} times its luck-wobble; above 2 is hard to get by chance). Over {lab2} it made "
             f"{s2['mean_%']:+.4f}% a night, Rs {s2['mean_rs']:,.0f} a lot, t-stat {s2['t']:.2f}, on {s2['n']:,} nights. Since 2024, the "
             f"stretch closest to what the forward test will meet, it made Rs {s24['mean_rs']:,.0f} a night at t-stat {s24['t']:.2f}, "
             f"which luck alone could produce. Deciding at 15:15 instead of 15:29 changes the label on {of(dis, len(tr))} of nights and "
             f"costs {c2['mean_%'] - s2['mean_%']:+.4f} points a night in the second period.")
    say(rep, f"Why it is not proven. Both periods are in-sample: step 4 had already read the 2022+ data for the overnight rule, so these "
             f"numbers estimate the size of the prize, they do not test it. The registry's pass mark is written on forward nights only: "
             f"{PASS}. At the second period's average and spread a t-stat of 2 needs {nights_for_t2(s2)}; at the since-2024 figures it needs "
             f"{nights_for_t2(s24)}. What no table here prices: the overnight gap that pays the rule can also open far against it with no "
             f"chance to exit, and a bid-ask spread crossed at 15:15 and 09:15 is not in the cost.")

    for lab, p in ((lab2, p2), (lab1, p1)):
        rep.h(f"Every strategy, {lab}, in-sample", 2)
        say(rep, "One row is one strategy over the period, after cost, one lot. 'Profit per night' is the average over the nights held; "
                 "'t-stat' is that average divided by its luck-wobble; 'worst losing run' is the largest fall from a high point to a later "
                 "low point of the running rupee total.")
        rep.table(block(p))
        s = rule(p)
        u = stats(*series(p, "ret_1515", None, None, "c1515"))
        say(rep, f"What this table says: the rule made Rs {s['mean_rs']:,.0f} a night against Rs {u['mean_rs']:,.0f} for holding every night, "
                 f"so the up-at-15:15 condition is doing work in this period; the t-stat of {s['t']:.2f} is on data the rule was read off.")

    rep.h("Year by year, the rule against every night, after cost", 2)
    say(rep, "One row is one calendar year. The rule's nights, how many made money, its profit per night and the year's total, then the "
             "profit per night of holding every night instead.")
    yr = {}
    for y, p in tr.groupby(tr.index.year):
        s = rule(p)
        u = stats(*series(p, "ret_1515", None, None, "c1515"))
        yr[str(y)] = {"nights the rule held": s["n"], "nights that made money": of(s["hits"], s["n"]) if s["n"] else "",
                      "profit per night, Rs (one lot)": rs(s.get("mean_rs", np.nan)), "total for the year, %": f"{s.get('total_%', np.nan):+.1f}",
                      "every night instead, Rs per night": rs(u["mean_rs"])}
    yt = pd.DataFrame(yr).T
    yt.index.name = "year"
    rep.table(yt)
    say(rep, "What this table says: the good years are 2015, 2017, 2019, 2021 and 2023; 2025 and the part of 2026 in the file are negative.")

    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One futures lot needs about Rs {s2['margin']:,.0f} of overnight margin at {MARGIN_PCT:.0f}% of the contract value at "
             f"{lab2[:4]}+ index levels. Earnings are the {lab2} average; the worst run is the worst on the whole record.")
    sizing_table(rep, sz, s2["mean_rs"], "night")

    rep.h("The forward test", 2)
    say(rep, f"Roadmap row 27, verbatim: \"{RULE}\". Pass criterion, verbatim: \"{PASS}\". The forward series is collected by "
             f"27_collect_1515.py into data/NIFTY 50_1515.csv from Yahoo 1-minute bars (run once a day after 16:00 IST; Yahoo keeps about "
             f"7 days) and is scored on that file alone. Scoreable nights so far: {fwd_n} of 250. Nothing passes or fails until then; stop "
             f"early if the running average sits at the since-2024 level or below.")
    rep.save()


if __name__ == "__main__":
    main()
