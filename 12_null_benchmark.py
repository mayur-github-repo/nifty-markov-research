"""
Step 11: what edge does PURE NOISE produce from this same search?

THE PROBLEM THIS SOLVES
Step 9 enumerates thousands of cases and reports the best ones. Any such search finds something, even in
data with no memory at all, because it is looking in thousands of places. So "we found a 13-point edge" is
meaningless until you know what a 13-point edge is worth against nothing. This script measures that.

METHOD
Build fake NIFTY histories that have the SAME band shares as the real one but NO memory whatsoever, then run
the identical step-9 search on them and record what it finds. Two kinds of fake history:

  iid        each day's (gap, session) label drawn independently from the real joint distribution.
             Destroys every kind of day-to-day dependence. The cleanest null.
  block      the real label sequence resampled in contiguous blocks of BLOCK days, wrapped circularly.
             Keeps short-range clustering (quiet stretches follow quiet stretches, which is real and
             measured: |session| autocorrelation is +0.25) while destroying any longer structure.
             This is the harder, fairer null for FLAT and not-FLAT events.

For each fake history we record, using exactly the step-9 procedure:
  how many cases clear the minimum-days bar, how many show an edge of at least THRESHOLD points,
  and the single largest edge found anywhere in the enumeration.

WHAT THE OUTPUT MEANS
If the real data's numbers sit in the middle of the fake distribution, the search found nothing. The
"honest bar" is the 95th percentile of the fake maximum edge: only an edge above that is worth a second look.

Run:
  .venv/bin/python 12_null_benchmark.py                 200 repetitions of each null
  .venv/bin/python 12_null_benchmark.py --reps 400 --save
  flags: --min-n 50, --threshold 10, --block 20, --seed 7 (fixed seed, so results are reproducible)
"""
import argparse
import importlib.util

import numpy as np
import pandas as pd

from mclib import Report, ROOT, load_tradeable_daily, add_legs

_spec = importlib.util.spec_from_file_location("cases", ROOT / "10_all_cases.py")
cases = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cases)

# the families the project actually reads results from; G3/S3 have no reliable rows so they only add cost
FAMS = ["G0", "G1", "G2", "S0", "S1", "S2"]


def enumerate_once(labels: pd.Series, min_n: int, threshold: float):
    """Run the step-9 search on a sequence of GAP/SESSION labels. Returns (reliable cases, hits, max edge)."""
    g, s = zip(*(x.split("/") for x in labels))
    d = pd.DataFrame({"G": list(g), "S": list(s)}, index=pd.RangeIndex(len(labels)))
    d["D"] = d["S"]                      # unused by these families; keeps prepare-compatible shape
    d["X"] = d["G"] + "/" + d["S"]
    for slot in (1, 2, 3):
        d[f"h{slot}"] = d["X"].shift(slot)
    base = cases.base_rates(d)
    rows = []
    for fam in FAMS:
        rows += cases.rows_for(d, fam, min_n, False, base)
    if not rows:
        return 0, 0, np.nan
    t = pd.DataFrame(rows)
    return len(t), int((t["edge vs base"] >= threshold).sum()), float(t["edge vs base"].max())


def iid_draw(rng, probs, n):
    return pd.Series(rng.choice(probs.index.to_numpy(), size=n, p=probs.to_numpy()))


def block_draw(rng, real, n, block):
    starts = rng.integers(0, len(real), size=int(np.ceil(n / block)))
    idx = np.concatenate([(np.arange(st, st + block) % len(real)) for st in starts])[:n]
    return pd.Series(real.to_numpy()[idx])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--min-n", type=int, default=50)
    ap.add_argument("--threshold", type=float, default=10.0)
    ap.add_argument("--block", type=int, default=20)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()

    cases.GAP_FLAT, cases.SESSION_FLAT, cases.DAY_FLAT = 0.15, 0.25, 0.25
    real = cases.prepare(add_legs(load_tradeable_daily()))
    real_labels = real["X"].dropna().reset_index(drop=True)
    probs = real_labels.value_counts(normalize=True)

    rep = Report("12_null_benchmark", "Step 11 - what pure noise produces from the same search", save=a.save)
    rep.text(f"Real history: {len(real_labels):,} days, {len(probs)} distinct GAP/SESSION labels. "
             f"Search settings copied from step 9: families {', '.join(FAMS)}, minimum {a.min_n} days per case, "
             f"six events per case, best event chosen by Wilson lower bound, edge measured against the base rate.")
    rep.text(f"Repetitions: {a.reps} per null. Random seed {a.seed}, so re-running gives identical numbers.")

    r_cases, r_hits, r_max = enumerate_once(real_labels, a.min_n, a.threshold)
    rep.h("What the search found on the REAL data")
    rep.text(f"Cases clearing {a.min_n} days: {r_cases}.  "
             f"Cases with an edge of at least {a.threshold:.0f} points: {r_hits}.  "
             f"Largest edge found anywhere: {r_max:.1f} points.")

    rows = []
    for name in ("iid", "block"):
        rng = np.random.default_rng(a.seed)
        recs = []
        for _ in range(a.reps):
            lab = (iid_draw(rng, probs, len(real_labels)) if name == "iid"
                   else block_draw(rng, real_labels, len(real_labels), a.block))
            recs.append(enumerate_once(lab, a.min_n, a.threshold))
        arr = pd.DataFrame(recs, columns=["cases", "hits", "max_edge"])
        rows.append({
            "null": name if name == "iid" else f"block ({a.block}d)",
            "mean reliable cases": arr["cases"].mean(),
            "real reliable cases": r_cases,
            f"mean cases with edge >= {a.threshold:.0f}": arr["hits"].mean(),
            f"real cases with edge >= {a.threshold:.0f}": r_hits,
            f"P(noise gives >= {r_hits} such cases)": (arr["hits"] >= r_hits).mean(),
            "mean largest edge": arr["max_edge"].mean(),
            "95th pct of largest edge": arr["max_edge"].quantile(0.95),
            "real largest edge": r_max,
            "P(noise beats real max)": (arr["max_edge"] >= r_max).mean(),
        })
    t = pd.DataFrame(rows).set_index("null").T
    rep.h("What the same search found on data with no memory at all")
    rep.text("Each column is one kind of fake history. Read the pairs: 'mean ...' is what noise produced on "
             "average, 'real ...' is what the actual NIFTY data produced. The two 'P(...)' rows are the ones that "
             "matter: they are the probability that pure noise matches or beats the real result. A P above about "
             "0.05 means the real result is not distinguishable from noise.")
    rep.table(t, floatfmt=".2f")

    rep.h("The honest bar")
    for r in rows:
        rep.text(f"{r['null']}: an edge must exceed {r['95th pct of largest edge']:.1f} points to be outside the top "
                 f"5% of what this search produces from noise. The project's best is {r_max:.1f} points.")
    rep.text("Note this is a bar for the BEST case in an enumeration, which is the right comparison when you pick "
             "the winner after looking. If you fix one case in advance and test only that, the ordinary "
             "significance test applies instead and the bar is far lower.")
    rep.save()
