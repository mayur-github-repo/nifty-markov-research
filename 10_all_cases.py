"""
Step 9: every case, in one table.

THE TWO DECISION POINTS

  1. Today's close, 15:30. You know today's gap and today's session, and the same for however many
     earlier days you care to look back. Tomorrow has not started. The next unknown event is TOMORROW'S GAP.
         predict  G(t+1)

  2. Tomorrow, 09:15. The gap is now on your screen. You know everything from point 1 plus that gap.
     The next unknown event is TOMORROW'S SESSION.
         predict  S(t+1)

Nothing predicts past the next unknown event. To go further you wait, look at the screen, and ask the
next question. History is cumulative: knowing 2 days back always includes knowing yesterday and today.

THREE MEASUREMENTS PER DAY - different numbers, between different prices, never interchangeable.
A day can be S = DN (closed below its own open) and D = UP (closed above yesterday) at the same time.

    G(t) = gap     = open(t)  vs close(t-1)     default FLAT within +/-0.15%   (--gap-flat)
    S(t) = session = close(t) vs open(t)        default FLAT within +/-0.25%   (--sess-flat)
    D(t) = day     = close(t) vs close(t-1)     default FLAT within +/-0.25%   (--day-flat)

    The FLAT half-widths are a CHOICE, not a fact. They are different for the gap and the session because
    the two legs have different typical sizes; the script prints the resulting band shares so you can see
    what your choice did, and every threshold is a flag so you can test another one.
    X(t) = ( G(t), S(t) ), written GAP/SESSION, 9 values. It does not contain D(t).

THE EIGHT FAMILIES

    asked at today's close, predicting G(t+1):
      G0   nothing known                              (none)                                   1 case
      G1   today                                      X(t)                                     9
      G2   yesterday and today                        X(t-1), X(t)                            81
      G3   3 days: t-2, yesterday, today              X(t-2), X(t-1), X(t)                   729

    asked at 09:15 tomorrow, predicting S(t+1):
      S0   tomorrow's gap only                        G(t+1)                                   3
      S1   today + tomorrow's gap                     X(t), G(t+1)                            27
      S2   yesterday, today + tomorrow's gap          X(t-1), X(t), G(t+1)                   243
      S3   3 days + tomorrow's gap                    X(t-2), X(t-1), X(t), G(t+1)          2187
                                                                                    total   3280

THE SIX EVENTS SCORED FOR EVERY CASE

    single band       UP            FLAT            DN
    compound          not UP        = FLAT + DN     you are safe selling calls / an upside spread
                      not DN        = UP   + FLAT   you are safe selling puts / a downside spread
                      not FLAT      = UP   + DN     a big move either way, a straddle buyer's event
    FLAT on its own is the straddle seller's event. All six are ranked together.

THE ESTIMATOR

    P(event | condition C) = N(C and event) / N(C)                  a plain count, nothing fitted
    margin of error (95%)  = 1.96 * sqrt( p (1 - p) / N(C) )

    "95% low" is the Wilson score lower bound - the honest worst case for the true probability given how
    few days the case was seen on. It is what you should rank by. A case seen 3 times at 100% has a
    Wilson low of 29.8%: three coin flips landing heads is not evidence of a 100% event. A case seen
    600 times at 65% has a Wilson low near 61%. This replaces any arbitrary minimum-days cutoff:
    --min-n only decides which rows are PRINTED, the Wilson bound decides which are BELIEVABLE.

    "edge vs base" compares the case against the same event's unconditional rate over all days.
    A 79% "not DN" means nothing if "not DN" happens 76% of the time anyway.

Run:
  .venv/bin/python 10_all_cases.py                  master table, every case with >= 50 days
  .venv/bin/python 10_all_cases.py --min-n 1 --out 10_all_cases_unfiltered --save    EVERY case, no cutoff
  .venv/bin/python 10_all_cases.py --family S1      one family only
  .venv/bin/python 10_all_cases.py --show-day       also report D(t+1), a summary rather than a next event
  .venv/bin/python 10_all_cases.py --query "UP/FLAT,DN/FLAT"            history oldest first -> predicts G(t+1)
  .venv/bin/python 10_all_cases.py --query "UP/FLAT,DN/FLAT" --gap UP   same, gap now seen -> predicts S(t+1)
  .venv/bin/python 10_all_cases.py --gap-flat 0.15 --sess-flat 0.25    try other FLAT half-widths
  flags: --start YYYY-MM-DD, --save, --out NAME (write to results/NAME.md instead of 10_all_cases.md)
"""
import argparse
import numpy as np
import pandas as pd
from mclib import Report, load_tradeable_daily, add_legs

GAP_FLAT, SESSION_FLAT, DAY_FLAT = 0.15, 0.25, 0.25
BANDS = ["UP", "FLAT", "DN"]
# how each history slot is spoken about, slot 1 = the most recent day you know
SLOT_EN = {1: "today", 2: "yesterday", 3: "2 days ago"}
SLOT_MATH = {1: "X(t)", 2: "X(t-1)", 3: "X(t-2)"}
TARGET_EN = {"G": "G(t+1) tomorrow's gap: open vs today's close",
             "S": "S(t+1) tomorrow's session: close vs tomorrow's open",
             "D": "D(t+1) tomorrow's day: close vs today's close"}
TARGET_SHORT = {"G": "GAP", "S": "SESSION", "D": "DAY"}
FAMILIES = {f"{p}{h}": (h, p == "S") for p in ("G", "S") for h in (0, 1, 2, 3)}
KNOWN_EN = {0: "nothing", 1: "today", 2: "yesterday + today", 3: "3 days: t-2, yesterday, today"}


def band(x, flat):
    return pd.cut(x, [-np.inf, -flat, flat, np.inf], labels=["DN", "FLAT", "UP"]).astype("object")


def moe(p, n):
    return 1.96 * np.sqrt(p * (1 - p) / max(int(n), 1)) * 100


def wilson_low(p, n, z=1.96):
    """Wilson score lower bound, in percent. Handles p = 0 and p = 1 correctly, unlike p +/- margin."""
    n = int(n)
    if n <= 0:
        return 0.0
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half) * 100


# every event we score, as a function of the three band probabilities (each in 0..1)
EVENTS = {
    "UP": lambda v: v["UP"],
    "FLAT": lambda v: v["FLAT"],
    "DN": lambda v: v["DN"],
    "not UP": lambda v: v["FLAT"] + v["DN"],
    "not DN": lambda v: v["UP"] + v["FLAT"],
    "not FLAT": lambda v: v["UP"] + v["DN"],
}


def base_rates(d):
    """Unconditional probability of every event, per target, so 'edge vs base' is meaningful."""
    out = {}
    for tgt in ("G", "S", "D"):
        v = d[tgt].value_counts(normalize=True).reindex(BANDS).fillna(0).to_dict()
        out[tgt] = {name: fn(v) * 100 for name, fn in EVENTS.items()}
    return out


def day_en(x):
    g, s = x.split("/")
    return f"gap {g}, session {s}"


def case_en(h, gap_known, hist, gap):
    """hist is oldest-first, e.g. 'UP/FLAT > DN/FLAT' for h=2 (yesterday then today)."""
    bits = []
    if h:
        parts = hist.split(" > ")
        for slot, lab in zip(range(h, 0, -1), parts):     # first part is the oldest slot
            bits.append(f"{SLOT_EN[slot]}: {day_en(lab)}")
    if gap_known:
        bits.append(f"tomorrow: gap {gap}")
    return "; ".join(bits) if bits else "nothing known"


def case_math(h, gap_known, hist, gap):
    parts = []
    if h:
        for slot, lab in zip(range(h, 0, -1), hist.split(" > ")):
            parts.append(f"{SLOT_MATH[slot]}={lab}")
    if gap_known:
        parts.append(f"G(t+1)={gap}")
    return ", ".join(parts) if parts else "(none)"


def prepare(d):
    """Each row is the day being PREDICTED (t+1). History columns look backwards from it."""
    d = d.dropna(subset=["gap_pct", "sess_pct", "day_pct"]).copy()
    d["G"] = band(d["gap_pct"], globals()["GAP_FLAT"])
    d["S"] = band(d["sess_pct"], globals()["SESSION_FLAT"])
    d["D"] = band(d["day_pct"], globals()["DAY_FLAT"])
    d["X"] = d["G"] + "/" + d["S"]
    for slot in (1, 2, 3):
        d[f"h{slot}"] = d["X"].shift(slot)          # h1 = today, h2 = yesterday, h3 = 2 days ago
    return d


def with_history(d, h):
    """Add a HIST column holding the oldest-first history string, and drop rows missing it."""
    cols = [f"h{s}" for s in range(h, 0, -1)]       # oldest slot first
    sub = d.dropna(subset=cols) if cols else d.copy()
    sub = sub.assign(HIST=sub[cols[0]] if cols else "")
    for c in cols[1:]:
        sub["HIST"] = sub["HIST"] + " > " + sub[c]
    return sub


def targets_for(gap_known, show_day):
    return (["S"] if gap_known else ["G"]) + (["D"] if show_day else [])


def rows_for(d, fam, min_n, show_day=False, base=None):
    h, gap_known = FAMILIES[fam]
    sub = with_history(d, h)
    keys = (["HIST"] if h else []) + (["G"] if gap_known else [])
    groups = sub.groupby(keys) if keys else [((), sub)]
    out = []
    for key, g in groups:
        key = key if isinstance(key, tuple) else (key,)
        hist, gap = (key[0] if h else ""), (key[-1] if gap_known else "")
        n = len(g)
        if n < min_n:
            continue
        for tgt in targets_for(gap_known, show_day):
            v = g[tgt].value_counts(normalize=True).reindex(BANDS).fillna(0).to_dict()
            ev = {name: fn(v) for name, fn in EVENTS.items()}                 # 0..1
            # rank the six events by their Wilson lower bound, not by the raw percentage
            best = max(ev, key=lambda k: wilson_low(ev[k], n))
            row = {"family": fam, "condition": case_math(h, gap_known, hist, gap),
                   "in words": case_en(h, gap_known, hist, gap), "predicting": TARGET_EN[tgt], "n": n}
            row.update({f"{k}%": ev[k] * 100 for k in EVENTS})
            row.update({"best event": best, "its P%": ev[best] * 100,
                        "95% low": wilson_low(ev[best], n), "+/-": moe(ev[best], n),
                        "edge vs base": ev[best] * 100 - (base[tgt][best] if base else np.nan)})
            out.append(row)
    return out


def counts_table(d, min_n):
    rows = []
    for fam, (h, gk) in FAMILIES.items():
        seen = {r["condition"] for r in rows_for(d, fam, 1, base=BASE)}
        ok = {r["condition"] for r in rows_for(d, fam, min_n, base=BASE)}
        rows.append({"family": fam, "asked at": "09:15 tomorrow" if gk else "today's close",
                     "what is known": KNOWN_EN[h] + (" + tomorrow's gap" if gk else ""),
                     "predicts": "S(t+1) session" if gk else "G(t+1) gap",
                     "cases possible": (9 ** h) * (3 if gk else 1),
                     "cases that occurred": len(seen), f"cases with >= {min_n} days": len(ok)})
    return pd.DataFrame(rows).set_index("family")


def answer_query(d, hist_parts, gap, rep, min_n, show_day):
    """hist_parts is oldest-first, so the LAST entry is today."""
    h = len(hist_parts)
    sub = with_history(d, h)
    m = pd.Series(True, index=sub.index)
    if h:
        m &= sub["HIST"] == " > ".join(hist_parts)
    if gap:
        m &= sub["G"] == gap
    g = sub[m]
    hist_str = " > ".join(hist_parts)
    cond = case_math(h, bool(gap), hist_str, gap)
    tgts = targets_for(bool(gap), show_day)
    rep.h(f"Query: {case_en(h, bool(gap), hist_str, gap)}")
    rep.text(f"Condition C = ({cond}).")
    when = "09:15 tomorrow, the gap is on the screen" if gap else "today's close, tomorrow has not started"
    rep.text(f"Asked at {when}. Next unknown event: {TARGET_EN[tgts[0]]}.")
    if not gap:
        rep.text("Tomorrow's session is NOT predicted here - it is two steps away. Once you see the gap, "
                 "re-run the same query with --gap UP / FLAT / DN.")
    if g.empty:
        rep.text("N(C) = 0. This combination never occurred in the data."); return
    n = len(g)
    rep.text(f"N(C) = {n}{'' if n >= min_n else f'   <-- under {min_n} days, the margins below are too wide to act on'}.")
    for tgt in tgts:
        vc = g[tgt].value_counts(normalize=True).reindex(BANDS).fillna(0)
        rep.text(f"\n  {TARGET_EN[tgt]}")
        for b in BANDS:
            rep.text(f"      P( {tgt}(t+1) = {b:4s} | C ) = {vc[b]*100:5.1f}%   +/- {moe(vc[b], n):4.1f}   "
                     f"[{int(round(vc[b]*n))} of {n} days]")
        rep.text(f"      P( {tgt}(t+1) != UP | C ) = {(vc['FLAT']+vc['DN'])*100:5.1f}%        "
                 f"P( {tgt}(t+1) != DN | C ) = {(vc['UP']+vc['FLAT'])*100:5.1f}%")
        rep.text(f"      most likely: {tgt}(t+1) = {vc.idxmax()} at {vc.max()*100:.1f}%")
    if h:
        rep.text("\n  Same question with less history (fewer conditions means more days and tighter margins):")
        cmp_rows = []
        for j in range(h, -1, -1):
            hj = hist_parts[h - j:] if j else []
            sj = with_history(d, j)
            mj = pd.Series(True, index=sj.index)
            if j:
                mj &= sj["HIST"] == " > ".join(hj)
            if gap:
                mj &= sj["G"] == gap
            gj = sj[mj]
            if gj.empty:
                continue
            vc = gj[tgts[0]].value_counts(normalize=True).reindex(BANDS).fillna(0) * 100
            cmp_rows.append({"condition": case_math(j, bool(gap), " > ".join(hj), gap), "n": len(gj),
                             "UP%": vc["UP"], "FLAT%": vc["FLAT"], "DN%": vc["DN"],
                             "most likely": vc.idxmax(), "its P%": vc.max(), "+/-": moe(vc.max() / 100, len(gj))})
        rep.table(pd.DataFrame(cmp_rows), floatfmt=".1f", index=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-n", type=int, default=50)
    ap.add_argument("--family", default=None, choices=list(FAMILIES))
    ap.add_argument("--query", default=None, help='history OLDEST FIRST, last entry is today, e.g. "UP/FLAT,DN/FLAT"')
    ap.add_argument("--gap", default=None, choices=BANDS, help="tomorrow's gap band, if 09:15 has passed")
    ap.add_argument("--show-day", action="store_true", help="also report D(t+1), a summary rather than a next event")
    ap.add_argument("--gap-flat", type=float, default=GAP_FLAT, help="FLAT half-width for the gap, in percent")
    ap.add_argument("--sess-flat", type=float, default=SESSION_FLAT, help="FLAT half-width for the session, in percent")
    ap.add_argument("--day-flat", type=float, default=None, help="FLAT half-width for the day (defaults to --sess-flat)")
    ap.add_argument("--out", default="10_all_cases", help="report filename stem under results/")
    ap.add_argument("--start", default=None); ap.add_argument("--save", action="store_true")
    a = ap.parse_args()

    globals()["GAP_FLAT"] = a.gap_flat
    globals()["SESSION_FLAT"] = a.sess_flat
    globals()["DAY_FLAT"] = a.day_flat if a.day_flat is not None else a.sess_flat
    GAP_FLAT, SESSION_FLAT, DAY_FLAT = a.gap_flat, a.sess_flat, globals()["DAY_FLAT"]
    d = prepare(add_legs(load_tradeable_daily()).loc[a.start:])
    BASE = base_rates(d)
    globals()["BASE"] = BASE
    rep = Report(a.out, f"Step 9 - every case in one table (min days = {a.min_n})", save=a.save)
    rep.text(f"{len(d):,} trading days, {d.index.min().date()} to {d.index.max().date()}.")
    rep.text(f"G = open vs previous close, FLAT within +/-{GAP_FLAT}%.  S = close vs same day's open, FLAT within +/-{SESSION_FLAT}%.  "
             f"D = close vs previous close, FLAT within +/-{DAY_FLAT}%.  X = GAP/SESSION.")
    rep.text("**READ THIS BEFORE BELIEVING ANY ROW BELOW.** This script searches thousands of cases and reports the "
             "best ones, so it finds something even in data with no memory at all. Step 11 (12_null_benchmark.py) "
             "measures exactly what this same search produces from pure noise: on memoryless data with the same band "
             "shares it finds ~52 reliable cases and a largest edge of about 13 points, and on noise that also keeps "
             "the real volatility clustering it finds a largest edge of about 19 points. The largest edge in the real "
             "NIFTY data is 13.1 points. In other words the headline finding of this document is indistinguishable "
             "from noise, and the bar an edge must clear to mean anything is roughly 17 to 24 points, not 10. "
             "Treat every row here as a hypothesis to be tested on other data, never as a measured probability.")
    rep.text("At today's close the next unknown event is tomorrow's gap. At 09:15 tomorrow it is tomorrow's session. "
             "Nothing here predicts past the next unknown event.")
    shares = pd.DataFrame({t: d[t].value_counts(normalize=True).reindex(BANDS) * 100 for t in ("G", "S", "D")}).T
    shares.insert(0, "FLAT half-width %", [GAP_FLAT, SESSION_FLAT, DAY_FLAT])
    shares.index = ["G gap", "S session", "D day"]
    shares["median |move| %"] = [d.gap_pct.abs().median(), d.sess_pct.abs().median(), d.day_pct.abs().median()]
    shares["std %"] = [d.gap_pct.std(), d.sess_pct.std(), d.day_pct.std()]
    rep.h("What your FLAT thresholds did")
    rep.text("The half-widths are a choice. This table shows the share of days each band captured, next to the "
             "typical size of that leg. Change them with --gap-flat / --sess-flat / --day-flat and re-run.")
    rep.table(shares, floatfmt=".2f")

    if a.query or a.gap:
        answer_query(d, [s.strip() for s in (a.query or "").split(",") if s.strip()], a.gap, rep, a.min_n, a.show_day)
    else:
        rep.h("Base rates - the same six events over all days, with no condition at all")
        rep.text("Every 'edge vs base' below is measured against this table. Beating it is the only thing that counts.")
        rep.table(pd.DataFrame(BASE).T.rename_axis("target"), floatfmt=".1f")

        rep.h("How many cases exist")
        rep.table(counts_table(d, a.min_n), floatfmt=".0f")

        rep.h("What every column means")
        rep.text("Read this once and every table below becomes readable. One ROW is one case: a set of things you "
                 "already know. One COLUMN is one fact measured over the days that matched that case.")
        rep.table(pd.DataFrame([
            ("condition", "What you know, in symbols. X(t) is today's label written GAP/SESSION; X(t-1) is yesterday's; "
                          "G(t+1) is tomorrow's gap once you can see it."),
            ("in words", "The same thing in plain English."),
            ("n", "How many days in history matched this case. Every percentage in the row comes from these n days "
                  "and nothing else, so this column decides how much the row is worth."),
            ("UP%, FLAT%, DN%", "Of those n days, the share that ended in each band. The three always add up to 100%."),
            ("not UP%", "FLAT% plus DN%: the move was anything except up. The number a call seller cares about."),
            ("not DN%", "UP% plus FLAT%: anything except down. The number a put seller cares about."),
            ("not FLAT%", "UP% plus DN%: a big move, either direction. The number a straddle buyer cares about."),
            ("best event", "Which of those six events came out strongest for this row, after allowing for how few "
                           "days it was measured on."),
            ("its P%", "The raw percentage of that best event. Never read this column on its own."),
            ("95% low", "The cautious version of it, explained in the next section. Rank rows by this."),
            ("+/-", "How far the raw percentage could be off in either direction, from sample size alone."),
            ("edge vs base", "The raw percentage minus the same event's rate across all days with no condition at all. "
                             "This is the only column that says whether knowing the condition helped. Zero means it "
                             "told you nothing, and a negative number means you would do better ignoring it."),
        ], columns=["column", "what it means"]), index=False)

        rep.h("What the '95% low' column means")
        rep.text(
            "A probability here is only a count: the case happened N times, and the event happened on some of them.\n"
            "When N is small that fraction is unreliable. Toss a fair coin 3 times and getting 3 heads is common, "
            "but the raw number reads 100%.\n\n"
            "**95% low** is the fix. It is the lowest true probability that could still comfortably have produced what "
            "we saw, at 95% confidence. Its textbook name is the Wilson score lower bound. Examples:\n\n"
            "| seen | event happened | raw % | 95% low |\n|---|---|---|---|\n"
            "| 3 | 3 | 100.0 | 29.8 |\n| 17 | 12 | 70.6 | 47.0 |\n| 50 | 40 | 80.0 | 67.0 |\n"
            "| 250 | 180 | 72.0 | 66.1 |\n| 600 | 390 | 65.0 | 61.1 |\n\n"
            "Read it as *the evidence supports at least this much*. Rank by this column, never by the raw percentage. "
            "It also makes any arbitrary minimum-days rule unnecessary, because a thin case is penalised automatically.")

        fams = [a.family] if a.family else list(FAMILIES)
        t = pd.DataFrame([r for f in fams for r in rows_for(d, f, a.min_n, a.show_day, BASE)])
        cols = (["family", "condition", "in words", "predicting", "n"] + [f"{k}%" for k in EVENTS]
                + ["best event", "its P%", "95% low", "+/-", "edge vs base"])
        if len(t) > 200:
            rep.h(f"Master table - {len(t)} rows, every case seen on at least {a.min_n} day(s)")
            rep.text("Split into one table per family so each stays readable, and sorted with the most-observed "
                     "cases first. Rows near the bottom of each family were seen on only a handful of days.")
            for fam in fams:
                part = t[t["family"] == fam].sort_values("n", ascending=False)
                if part.empty:
                    continue
                h_, gk_ = FAMILIES[fam]
                rep.h(f"{fam}: you know {KNOWN_EN[h_]}{' plus tomorrow gap' if gk_ else ''}"
                      f" -> predicting tomorrow's {'session, close vs its own open' if gk_ else 'gap, open vs today close'}"
                      f"  ({len(part)} cases)", level=3)
                rep.table(part[[c for c in cols if c not in ("family", "predicting")]], floatfmt=".1f", index=False)
        else:
            rep.h(f"Master table - {len(t)} rows, every case seen on at least {a.min_n} day(s)")
            rep.table(t[cols], floatfmt=".1f", index=False)

        show = ["in words", "predicting", "n", "best event", "its P%", "95% low", "edge vs base"]
        rep.h("Ranked by 95% low (Wilson lower bound) - the trustworthy ranking, compound events included")
        rep.table(t.sort_values("95% low", ascending=False).head(20)[show], floatfmt=".1f", index=False)
        rep.h("Ranked by edge vs base - the cases that actually beat doing nothing")
        rep.table(t.sort_values("edge vs base", ascending=False).head(20)[show], floatfmt=".1f", index=False)
        rep.h("Ranked by raw probability - what a naive scan would pick, shown for comparison")
        rep.text("Read the n and 95% low columns beside each raw percentage before believing any of it.")
        rep.table(t.sort_values("its P%", ascending=False).head(20)[show], floatfmt=".1f", index=False)

        if a.min_n < 50:
            rep.h("Why a small case cannot be trusted")
            rep.text("Cases grouped by how many days they were seen on. 'max raw P%' is the best-looking number in "
                     "that bucket; 'max 95% low' is what survives once the sample size is taken into account. "
                     "The gap between the two columns is the noise you would be trading on.")
            bucket = pd.cut(t["n"], [0, 2, 5, 10, 20, 50, 100, 500, 10 ** 9],
                            labels=["1-2", "3-5", "6-10", "11-20", "21-50", "51-100", "101-500", "500+"])
            nb = t.groupby(bucket, observed=True).agg(cases=("n", "size"), max_raw_P=("its P%", "max"),
                                                      median_raw_P=("its P%", "median"), max_95_low=("95% low", "max"),
                                                      cases_at_100pct=("its P%", lambda x: int((x >= 99.99).sum())))
            rep.table(nb, floatfmt=".1f")
    rep.save()
