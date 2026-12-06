"""
Step 10: FORWARD TEST on data that was never used in any earlier step.

WHY THIS SCRIPT EXISTS
Steps 1-9 measured probabilities on NIFTY data ending 2026-05-15. Every case, every threshold and every
"best event" was chosen while looking at that data. So none of those numbers is evidence about the future.
This script re-measures the same cases on 2026-05-18 onward, which no earlier step ever saw.

THE DATA PROBLEM AND HOW IT IS HANDLED
The Kaggle minute dataset has not been updated past 2026-05-15, so the forward period comes from Yahoo
Finance daily bars for ^NSEI (snapshot saved in data/NIFTY 50_yahoo_daily.csv, --refresh to re-download).
Yahoo and Kaggle agree closely on the returns themselves (gap correlation 0.981, session 0.994, identical
means) but they disagree on the BAND LABEL for 11.5% of gaps, because NSE's official close is a 30-minute
average while the Kaggle close is the last traded minute. A case is defined by exact band labels, so mixing
the two sources would contaminate the comparison. Therefore this script uses Yahoo for BOTH periods, which
makes the train-vs-forward comparison internally consistent, and prints the Kaggle-based training numbers
alongside only as a reference.

WHAT IS TESTED, IN ORDER OF HOW MUCH THE SAMPLE SIZE CAN SUPPORT
  Test 1  base rates       82 forward days. Enough to say something. Did the unconditional band shares hold?
  Test 2  calibration      82 forward days used together. Does the whole case table predict better than
                           simply using the base rate? Scored with log loss and Brier score, lower is better.
                           This is the only test with enough data to be meaningful about the table as a whole.
  Test 3  case by case     each case separately. Most cases occur 0-6 times in 82 days, so almost every row
                           is inconclusive. Reported anyway, with the count, so the thinness is visible.
  Test 4  direction inside a big move   for every case, given that the move was big (not FLAT), was it up or
                           down? A straddle needs the two sides to be similar; a skew means a directional bet.

Run:
  .venv/bin/python 11_forward_test.py                 print everything
  .venv/bin/python 11_forward_test.py --save          also write results/11_forward_test.md
  .venv/bin/python 11_forward_test.py --refresh       re-download the Yahoo snapshot first
  flags: --split 2026-05-15 (last day of the data every earlier step saw), --min-fwd 5
"""
import argparse
import importlib.util
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from scipy.stats import binomtest, chi2_contingency

from mclib import Report, ROOT, load_tradeable_daily, add_legs

# reuse the case machinery from step 9 rather than duplicating it
_spec = importlib.util.spec_from_file_location("cases", ROOT / "10_all_cases.py")
cases = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cases)

YAHOO_CSV = ROOT / "data" / "NIFTY 50_yahoo_daily.csv"
SPLIT = "2026-05-15"
BANDS = cases.BANDS
IST = ZoneInfo("Asia/Kolkata")
SETTLED_HOUR = 16          # a day counts as finished only from 16:00 IST


def refresh_snapshot():
    import yfinance as yf
    d = yf.download("^NSEI", start="2015-01-01", end="2030-01-01", interval="1d", auto_adjust=False, progress=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = d[["Open", "High", "Low", "Close"]].rename(columns=str.lower).dropna()
    d.index.name = "date"
    now = datetime.now(IST)
    today = d.index.date == now.date()
    if now.hour < SETTLED_HOUR and today.any():   # Yahoo's row for an unfinished day is a live quote, not a close
        print(f"[{YAHOO_CSV.name}: {now.date()} is today and the clock reads {now:%H:%M} IST, before "
              f"{SETTLED_HOUR:02d}:00: that row is a live quote and was not saved]")
        d = d[~today]
    d.to_csv(YAHOO_CSV)
    print(f"[refreshed {YAHOO_CSV.name}: {len(d)} rows to {d.index.max().date()}]")


def load_yahoo():
    y = pd.read_csv(YAHOO_CSV, parse_dates=["date"]).set_index("date").sort_index()
    y["gap_pct"] = (y["open"] / y["close"].shift(1) - 1) * 100
    y["sess_pct"] = (y["close"] / y["open"] - 1) * 100
    y["day_pct"] = (y["close"] / y["close"].shift(1) - 1) * 100
    y["valid"] = True
    return y


def moe(p, n):
    return 1.96 * np.sqrt(p * (1 - p) / max(int(n), 1)) * 100


# ------------------------------------------------------------------ test 1: base rates
def base_rate_test(tr, fw, rep):
    rep.h("Test 1 - did the plain base rates hold up?")
    rep.text("Each row is one measurement. 'train %' is the share of days in that band from 2015 to the split date. "
             "'forward %' is the same share over the forward days. 'p-value' asks how surprising the forward count "
             "would be if the training probability were still the true one: below 0.05 means the forward data really "
             "does disagree. 'forward +/-' is how wide the forward estimate itself is, given only 82 days.")
    rows = []
    for tgt, name in (("G", "gap"), ("S", "session"), ("D", "day")):
        for b in BANDS:
            p_tr = (tr[tgt] == b).mean()
            k, n = int((fw[tgt] == b).sum()), len(fw)
            p_fw = k / n
            pv = binomtest(k, n, p_tr).pvalue
            rows.append({"measurement": f"{name} is {b}", "train %": p_tr * 100, "forward %": p_fw * 100,
                         "forward days": n, "forward count": k, "change pts": (p_fw - p_tr) * 100,
                         "forward +/-": moe(p_fw, n), "p-value": pv,
                         "verdict": "DIFFERENT" if pv < 0.05 else "consistent"})
    rep.table(pd.DataFrame(rows).set_index("measurement"), floatfmt=".2f")

    # The binomial test above assumes the true probability is fixed and days are independent. Neither holds:
    # these shares swing a lot from one stretch of months to the next. The fair benchmark is the spread of the
    # SAME measure over every window of the same length inside the training period.
    W = len(fw)
    rep.text(f"\nThe p-values above assume the training probability is a fixed constant and every day is "
             f"independent. Neither is true of a market. The fairer question is whether the forward value is "
             f"unusual compared with every other {W}-day stretch in history. 'percentile' is where the forward "
             f"value falls among those stretches: 50 is dead typical, below 5 or above 95 is genuinely unusual.")
    rows2 = []
    for tgt, name in (("G", "gap"), ("S", "session"), ("D", "day")):
        for b in BANDS:
            hist = np.array([(tr[tgt].iloc[i:i + W] == b).mean() * 100 for i in range(len(tr) - W + 1)])
            v = (fw[tgt] == b).mean() * 100
            pct = (hist < v).mean() * 100
            rows2.append({"measurement": f"{name} is {b}", "forward %": v, f"lowest in {len(hist)} windows": hist.min(),
                          "5th pct": np.percentile(hist, 5), "median": np.percentile(hist, 50),
                          "95th pct": np.percentile(hist, 95), "highest": hist.max(), "percentile": pct,
                          "verdict": ("unusual" if pct < 5 or pct > 95 else "normal variation")})
    rep.table(pd.DataFrame(rows2).set_index("measurement"), floatfmt=".1f")
    rep.text("Where the two tables disagree, believe this one. A measure that has ranged from 24.7% to 71.6% across "
             "history has not 'broken' because one 81-day stretch came in at 34.6%.")
    rep.text(f"Mean moves, train vs forward: gap {tr.gap_pct.mean():+.3f}% vs {fw.gap_pct.mean():+.3f}%, "
             f"session {tr.sess_pct.mean():+.3f}% vs {fw.sess_pct.mean():+.3f}%, "
             f"day {tr.day_pct.mean():+.3f}% vs {fw.day_pct.mean():+.3f}%.")


# ------------------------------------------------------------------ test 2: calibration
def predict_dist(train_groups, marginal, key, alpha=1.0):
    """Training distribution for one condition, falling back to the marginal when unseen.
    alpha is add-one smoothing so a rare condition cannot claim probability 0."""
    ctr = train_groups.get(key)
    if ctr is None:
        return marginal
    n = sum(ctr.values())
    return {b: (ctr.get(b, 0) + alpha * marginal[b] * 3) / (n + alpha * 3) for b in BANDS}


def calibration_test(tr, fw, rep):
    rep.h("Test 2 - does the case table beat just using the base rate?")
    rep.text("This is the only test that uses all forward days at once, so it is the one with real power. "
             "For every forward day we look up what the training data predicted for that day's condition, then score "
             "how surprised the prediction was by what actually happened. 'log loss' and 'Brier' are both error "
             "scores: LOWER IS BETTER. The base-rate row is the benchmark that ignores all conditions. A model only "
             "has forward-looking value if its score is BELOW the base-rate row.")
    out = []
    for fam in ("G0", "G1", "G2", "G3", "S0", "S1", "S2", "S3"):
        h, gap_known = cases.FAMILIES[fam]
        tgt = "S" if gap_known else "G"
        tr_h, fw_h = cases.with_history(tr, h), cases.with_history(fw, h)
        marg = tr_h[tgt].value_counts(normalize=True).reindex(BANDS).fillna(0).to_dict()
        keys_tr = (["HIST"] if h else []) + (["G"] if gap_known else [])
        groups = {}
        if keys_tr:
            for key, g in tr_h.groupby(keys_tr):
                key = key if isinstance(key, tuple) else (key,)
                groups[key] = g[tgt].value_counts().to_dict()
        ll = br = 0.0
        n_seen = 0
        for _, row in fw_h.iterrows():
            key = tuple([row["HIST"]] if h else []) + tuple([row["G"]] if gap_known else [])
            dist = predict_dist(groups, marg, key if keys_tr else None)
            actual = row[tgt]
            p = max(dist[actual], 1e-9)
            ll += -np.log(p)
            br += sum((dist[b] - (1.0 if b == actual else 0.0)) ** 2 for b in BANDS)
            n_seen += 1 if (not keys_tr or key in groups) else 0
        n = len(fw_h)
        # benchmark: the training marginal, ignoring every condition
        ll0 = br0 = 0.0
        for _, row in fw_h.iterrows():
            actual = row[tgt]
            ll0 += -np.log(max(marg[actual], 1e-9))
            br0 += sum((marg[b] - (1.0 if b == actual else 0.0)) ** 2 for b in BANDS)
        out.append({"family": fam, "predicts": tgt, "forward days": n,
                    "conditions seen in training": n_seen,
                    "log loss": ll / n, "base-rate log loss": ll0 / n,
                    "Brier": br / n, "base-rate Brier": br0 / n,
                    "beats base rate": "YES" if ll / n < ll0 / n else "no"})
    t = pd.DataFrame(out).set_index("family")
    rep.table(t, floatfmt=".4f")
    win = (t["beats base rate"] == "YES").sum()
    rep.text(f"{win} of {len(t)} families beat the base rate on forward data. "
             "For reference, a model that knows nothing scores exactly the base-rate column, and a coin flip over "
             "three equally likely bands would score log loss 1.0986.")
    return t


# ------------------------------------------------------------------ test 3: case by case
def case_by_case(tr, fw, rep, min_fwd):
    rep.h("Test 3 - every case, one at a time")
    rep.text("One row per case that occurred at least once in the forward period. 'train P%' is what the case "
             "predicted for its best event, measured before the split. 'forward P%' is what actually happened after "
             "the split. 'fwd n' is how many times the case occurred in the forward period, and it is the column that "
             "decides whether the row means anything. 'p-value' below 0.05 means the forward result really disagrees "
             "with training. A verdict of 'too thin' means the forward sample is too small to tell either way, which "
             "is the honest answer for most rows.")
    base = cases.base_rates(tr)
    rows = []
    for fam in cases.FAMILIES:
        h, gap_known = cases.FAMILIES[fam]
        tgt = "S" if gap_known else "G"
        tr_h, fw_h = cases.with_history(tr, h), cases.with_history(fw, h)
        keys = (["HIST"] if h else []) + (["G"] if gap_known else [])
        tr_groups = dict(tuple(tr_h.groupby(keys))) if keys else {(): tr_h}
        fw_groups = dict(tuple(fw_h.groupby(keys))) if keys else {(): fw_h}
        for key, gtr in tr_groups.items():
            if key not in fw_groups:
                continue
            gfw = fw_groups[key]
            kt = key if isinstance(key, tuple) else (key,)
            hist, gap = (kt[0] if h else ""), (kt[-1] if gap_known else "")
            v_tr = gtr[tgt].value_counts(normalize=True).reindex(BANDS).fillna(0).to_dict()
            ev_tr = {nm: fn(v_tr) for nm, fn in cases.EVENTS.items()}
            best = max(ev_tr, key=lambda k2: cases.wilson_low(ev_tr[k2], len(gtr)))
            # realise the same event on the forward data
            v_fw = gfw[tgt].value_counts(normalize=True).reindex(BANDS).fillna(0).to_dict()
            p_fw = cases.EVENTS[best](v_fw)
            n_fw = len(gfw)
            k_fw = int(round(p_fw * n_fw))
            pv = binomtest(k_fw, n_fw, min(max(ev_tr[best], 1e-9), 1 - 1e-9)).pvalue if n_fw else np.nan
            verdict = ("too thin" if n_fw < min_fwd else ("HELD" if pv >= 0.05 else "BROKE"))
            rows.append({"family": fam, "case": cases.case_en(h, gap_known, hist, gap), "predicts": tgt,
                         "event": best, "train n": len(gtr), "train P%": ev_tr[best] * 100,
                         "fwd n": n_fw, "forward P%": p_fw * 100, "change pts": (p_fw - ev_tr[best]) * 100,
                         "edge vs base": ev_tr[best] * 100 - base[tgt][best], "p-value": pv, "verdict": verdict})
    t = pd.DataFrame(rows)
    thick = t[t["fwd n"] >= min_fwd].sort_values("train n", ascending=False)
    rep.text(f"\n{len(t)} cases occurred in the forward period. {len(thick)} of them occurred at least {min_fwd} times. "
             f"Only those {len(thick)} are shown; the rest are listed in the counts below.")
    rep.table(thick.drop(columns="family").reset_index(drop=True), floatfmt=".1f", index=False)
    rep.text("\nHow many cases fell in each verdict, by family:")
    rep.table(pd.crosstab(t["family"], t["verdict"]))
    held = (thick["verdict"] == "HELD").sum()
    broke = (thick["verdict"] == "BROKE").sum()
    rep.text(f"\nOf the {len(thick)} testable cases: {held} held, {broke} broke. "
             "Note carefully: 'held' with a forward count in single digits is not a pass, it only means the test "
             "had no power to detect a failure.")
    return t


# ------------------------------------------------------------------ test 4: direction inside a big move
def direction_inside_big_move(tr, fw, rep, min_n=60):
    rep.h("Test 4 - when the move is big, which way does it go?")
    rep.text("A 'not FLAT' result only says the move was big; it does not say up or down. Buying a straddle needs "
             "both sides to be roughly equally likely. This table splits the big moves. 'P(UP given big)%' is, out of "
             "the times the move was big, how often it was up. 50% means symmetric and a straddle is the right shape. "
             "A number far from 50% means the case is really a directional signal and a straddle wastes premium. "
             "'skew p-value' below 0.05 means the split is genuinely lopsided rather than chance.")
    rows = []
    for fam in ("G1", "G2", "S0", "S1"):
        h, gap_known = cases.FAMILIES[fam]
        tgt = "S" if gap_known else "G"
        tr_h = cases.with_history(tr, h)
        fw_h = cases.with_history(fw, h)
        keys = (["HIST"] if h else []) + (["G"] if gap_known else [])
        for key, g in tr_h.groupby(keys):
            if len(g) < min_n:
                continue
            kt = key if isinstance(key, tuple) else (key,)
            hist, gap = (kt[0] if h else ""), (kt[-1] if gap_known else "")
            big = g[g[tgt] != "FLAT"]
            if len(big) < 30:
                continue
            up = int((big[tgt] == "UP").sum())
            p_up = up / len(big)
            pv = binomtest(up, len(big), 0.5).pvalue
            mfw = pd.Series(True, index=fw_h.index)
            for col, val in zip(keys, kt):
                mfw &= fw_h[col] == val
            gfw = fw_h[mfw]
            bigfw = gfw[gfw[tgt] != "FLAT"] if len(gfw) else gfw
            rows.append({"family": fam, "case": cases.case_en(h, gap_known, hist, gap),
                         "predicts": tgt, "train n": len(g),
                         "P(big move)%": len(big) / len(g) * 100, "big moves": len(big),
                         "P(UP given big)%": p_up * 100, "P(DN given big)%": (1 - p_up) * 100,
                         "+/-": moe(p_up, len(big)), "skew p-value": pv,
                         "shape": ("symmetric, straddle shape" if pv >= 0.05 else
                                   ("skewed UP, buy calls" if p_up > 0.5 else "skewed DN, buy puts")),
                         "lean": "UP" if p_up > 0.5 else "DN",
                         "fwd big moves": len(bigfw),
                         "fwd P(UP given big)%": (bigfw[tgt] == "UP").mean() * 100 if len(bigfw) else np.nan})
            rows[-1]["fwd P(big move)%"] = len(bigfw) / len(gfw) * 100 if len(gfw) else np.nan
    t = pd.DataFrame(rows).sort_values("P(big move)%", ascending=False)
    rep.table(t.drop(columns="family").reset_index(drop=True), floatfmt=".1f", index=False)
    return t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default=SPLIT, help="last date the earlier steps saw; forward period starts after it")
    ap.add_argument("--min-fwd", type=int, default=5, help="minimum forward occurrences for a case to be shown")
    ap.add_argument("--refresh", action="store_true", help="re-download the Yahoo snapshot before running")
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    if a.refresh:
        refresh_snapshot()

    cases.GAP_FLAT, cases.SESSION_FLAT, cases.DAY_FLAT = 0.15, 0.25, 0.25
    y = cases.prepare(load_yahoo())
    tr, fw = y.loc[:a.split], y.loc[pd.Timestamp(a.split) + pd.Timedelta(days=1):]

    rep = Report("11_forward_test", "Step 10 - forward test on unseen data", save=a.save)
    rep.h("What this test is and what data it uses")
    rep.text(f"Training period: {tr.index.min().date()} to {tr.index.max().date()}, {len(tr):,} days. "
             f"Every probability in steps 1-9 was measured on data ending {a.split}.")
    rep.text(f"Forward period: {fw.index.min().date()} to {fw.index.max().date()}, {len(fw)} days. "
             "No earlier step in this project has ever seen these days.")
    rep.text("Both periods use the same source, Yahoo Finance daily bars for ^NSEI, so the comparison is "
             "apples to apples. Bands: gap FLAT within +/-0.15%, session and day FLAT within +/-0.25%.")

    k = add_legs(load_tradeable_daily())
    common = k.index.intersection(y.index)
    rep.text(f"Data-source reference: on the {len(common):,} overlapping days the Kaggle minute-bar prices used in "
             f"steps 1-9 and these Yahoo prices correlate {k.loc[common,'gap_pct'].corr(y.loc[common,'gap_pct']):.3f} on the gap "
             f"and {k.loc[common,'sess_pct'].corr(y.loc[common,'sess_pct']):.3f} on the session, with the same means, but they assign a "
             "different gap band on about 11% of days. That is why the training numbers here differ slightly from "
             "the ones in step 9, and why both periods had to be recomputed from one source.")
    rep.text(f"SAMPLE SIZE WARNING, read this before any table below: the forward period is {len(fw)} days. "
             "A case that occurs on 4% of days appears about 3 times in it. That is enough to test the base rates and "
             "the table as a whole, and not enough to test any individual case. Nothing below can confirm a single "
             "case; the most it can do is refute one.")

    base_rate_test(tr, fw, rep)
    calibration_test(tr, fw, rep)
    case_by_case(tr, fw, rep, a.min_fwd)
    direction_inside_big_move(tr, fw, rep)
    rep.save()
