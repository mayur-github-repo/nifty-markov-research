"""
Step 14 - the simple report: two tables, plain English, raw counts.

This is a READ-ONLY replacement view of the same counting that step 9 (10_all_cases.py) does.
It changes nothing about the definitions or the arithmetic. It changes the presentation:

    one row per case, sorted with the highest probability at the top,
    the raw fraction next to every headline number so a thin row is obvious at a glance,
    and every statistical extra pushed to the last columns with a one-line explanation.

    TABLE A   asked at today's close   -> predicts TOMORROW'S GAP      (know today, or yesterday+today)
    TABLE B   asked at 09:15 tomorrow  -> predicts TOMORROW'S SESSION  (the gap is now on the screen)

The few lines of shared logic (band thresholds, Wilson bound) are copied rather than imported so this
script keeps producing the same numbers while other scripts in the folder are being edited.

Run:
  .venv/bin/python 14_simple_report.py                      print it
  .venv/bin/python 14_simple_report.py --save               also write results/14_simple_report.md
  flags: --min-n 20 (smallest case to print), --start YYYY-MM-DD
"""
import argparse

import numpy as np
import pandas as pd

from mclib import RESULTS, load_tradeable_daily, add_legs

# ---- copied from 10_all_cases.py so this script is independent of edits there --------------------
GAP_FLAT, SESSION_FLAT = 0.15, 0.25          # FLAT half-widths, in percent
BANDS = ["DN", "FLAT", "UP"]
TRUST_N = 50                                 # below this many days the row is marked "too few"


def band(x, flat):
    return pd.cut(x, [-np.inf, -flat, flat, np.inf], labels=["DN", "FLAT", "UP"]).astype("object")


def wilson_low(k, n, z=1.96):
    """Wilson score lower bound in percent, from raw counts. Correct at k = 0 and k = n."""
    if n <= 0:
        return 0.0
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half) * 100
# -------------------------------------------------------------------------------------------------

# the five events he asked for, each as the list of bands it contains
EVENTS = {"UP": ["UP"], "FLAT": ["FLAT"], "DN": ["DN"],
          "not UP": ["FLAT", "DN"], "not DN": ["UP", "FLAT"]}
HEADERS = ["case", "n", "UP%", "FLAT%", "DN%", "not UP%", "not DN%",
           "best", "fraction", "95% low", "trust"]


def load(start=None):
    d = add_legs(load_tradeable_daily())
    if start:
        d = d.loc[start:]
    d = d.dropna(subset=["gap_pct", "sess_pct"]).copy()
    d["G"] = band(d["gap_pct"], GAP_FLAT)
    d["S"] = band(d["sess_pct"], SESSION_FLAT)
    d["X"] = d["G"] + "/" + d["S"]
    d["h1"] = d["X"].shift(1)                # today, as known at today's close
    d["h2"] = d["X"].shift(2)                # yesterday
    return d


def say_day(when, label):
    g, s = label.split("/")
    return f"{when} gap {g}, session {s}"


def case_words(keys, values):
    """Plain-English name for a case. keys are column names, values their band labels."""
    bits = []
    for k, v in zip(keys, values):
        if k == "h2":
            bits.append(say_day("yesterday", v))
        elif k == "h1":
            bits.append(say_day("today", v))
        elif k == "G":
            bits.append(f"tomorrow's gap {v}")
    return "; ".join(bits)


def one_row(g, target, words):
    """Count the five events for one case and return the finished row dict."""
    n = len(g)
    c = g[target].value_counts().reindex(BANDS).fillna(0).astype(int).to_dict()
    hits = {name: sum(c[b] for b in bands) for name, bands in EVENTS.items()}
    best = max(EVENTS, key=lambda e: (hits[e], -list(EVENTS).index(e)))   # deterministic tie-break
    return {"case": words, "n": n,
            **{f"{e}%": hits[e] / n * 100 for e in EVENTS},
            "best": best, "hits": hits[best],
            "best%": hits[best] / n * 100, "95% low": wilson_low(hits[best], n),
            "trust": "too few" if n < TRUST_N else "ok"}


def build(d, groups, target, min_n):
    rows = []
    for keys in groups:
        sub = d.dropna(subset=keys)
        for key, g in sub.groupby(keys, sort=True):
            key = key if isinstance(key, tuple) else (key,)
            if len(g) < min_n:
                continue
            rows.append(one_row(g, target, case_words(keys, key)))
    # deterministic sort: highest probability first, then the bigger sample, then alphabetical
    rows.sort(key=lambda r: (-round(r["best%"], 6), -r["n"], r["case"]))
    return rows


def base_line(d, target):
    n = len(d)
    c = d[target].value_counts().reindex(BANDS).fillna(0).astype(int).to_dict()
    h = {name: sum(c[b] for b in bands) for name, bands in EVENTS.items()}
    return ("With nothing known at all, over all " + f"{n:,} days: "
            + ", ".join(f"{e} {h[e] / n * 100:.1f}%" for e in EVENTS) + ".")


def table_md(rows):
    out = ["| " + " | ".join(HEADERS) + " |", "|" + "---|" * len(HEADERS)]
    for r in rows:
        cells = [r["case"], f"{r['n']}",
                 f"{r['UP%']:.1f}%", f"{r['FLAT%']:.1f}%", f"{r['DN%']:.1f}%",
                 f"{r['not UP%']:.1f}%", f"{r['not DN%']:.1f}%",
                 r["best"], f"{r['hits']}/{r['n']}", f"{r['95% low']:.1f}%", r["trust"]]
        for c in cells:
            assert "|" not in c, f"pipe character in cell: {c!r}"
        assert len(cells) == len(HEADERS)
        out.append("| " + " | ".join(cells) + " |")
    return out


def document(d, a):
    A = build(d, [["h1"], ["h2", "h1"]], "G", a.min_n)
    B = build(d, [["G"], ["h1", "G"], ["h2", "h1", "G"]], "S", a.min_n)
    L = [
        "# The simple table - what happened next, and how often",
        "",
        f"{len(d):,} trading days, {d.index.min().date()} to {d.index.max().date()}. "
        f"Cases shown: every one that occurred at least {a.min_n} times. Nothing is dropped.",
        "",
        # one warning, written as short source lines so it renders as a single line of text
        "**Warning.** These are historical counts from a search over thousands of cases. A separate",
        "null test (results/12_null_benchmark.md) shows this same search pulls a 13-point best edge out",
        "of pure noise, the same as the best found here, so every row below is a hypothesis, not proof.",
        "",
        "What the two words mean:",
        "",
        "- **gap** = a day's open vs the previous close. UP above +0.15%, DN below -0.15%, else FLAT.",
        "- **session** = a day's close vs its own open. UP above +0.25%, DN below -0.25%, else FLAT.",
        "",
        "What the columns mean:",
        "",
        "- **case** = what you already know; **n** = how many days in history matched it (small n, weak evidence).",
        "- **UP% / FLAT% / DN%** = share of those n days where the predicted move landed in that band.",
        "- **not UP%** = FLAT + DN. **not DN%** = UP + FLAT. Two bands added, so these are always the larger numbers.",
        "- **best / fraction** = the biggest of the five and its raw count: 34/107 = happened 34 times in",
        "  107 days. It is always a \"not\" event because those add two bands; read UP% / DN% for direction.",
        "- **95% low** = the lowest true probability that could plausibly have produced what we saw, given how "
        "few days it was measured on; rank by this when comparing rows of different sizes.",
        f"- **trust** = \"too few\" when the case happened fewer than {TRUST_N} times.",
        "",
        "Rows are sorted with the highest probability at the top.",
        "",
        "## Table A - at today's close, predicting TOMORROW'S GAP",
        "",
        base_line(d, "G"),
        "",
        *table_md(A),
        "",
        "## Table B - at 09:15 tomorrow with the gap on screen, predicting TOMORROW'S SESSION",
        "",
        base_line(d, "S"),
        "",
        *table_md(B),
        "",
        f"Table A: {len(A)} rows. Table B: {len(B)} rows. "
        f"Same data and same counting as step 9; only the layout differs.",
        "",
    ]
    return L, A, B


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-n", type=int, default=20, help="smallest case to print (default 20)")
    ap.add_argument("--start", default=None, help="first date to analyse, e.g. 2020-01-01")
    ap.add_argument("--save", action="store_true", help="write results/14_simple_report.md")
    a = ap.parse_args()

    d = load(a.start)
    lines, A, B = document(d, a)
    text = "\n".join(lines)
    print(text)

    widest = max(len(x) for x in lines)
    print(f"\n[check] max line length = {widest} characters; "
          f"table A rows = {len(A)}, table B rows = {len(B)}")
    if widest > 200:
        print("[check] WARNING: a line is over 200 characters - shorten a header or a case name.")

    if a.save:
        RESULTS.mkdir(exist_ok=True)
        path = RESULTS / "14_simple_report.md"
        path.write_text(text)
        print(f"[saved {path}]")
