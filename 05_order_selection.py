"""
Step 4: how many past steps should the chain look at?  (Markov chain ORDER selection)

A k-th order chain predicts tomorrow from the last k states. Order 0 = no memory (just the base rate).
We fit k = 0..4 on the daily direction sequence and compare with:
  log-likelihood LL(k) = sum over contexts c and outcomes j of n_cj * log(n_cj / n_c)
  free parameters  p(k) = S^k * (S - 1)          (S = number of states)
  AIC = -2 LL + 2 p            BIC = -2 LL + p ln(N)     (lower is better; BIC penalises order harder and is consistent)
and, separately, by fitting on the first part of the sample and scoring the last part out-of-sample:
  log-loss (average -log P(actual next state)) with add-one smoothing so unseen contexts are not log(0)
  accuracy (share of days the most likely state was right) vs the majority-class baseline.

Sequences tested:
  DAY  (UP/DOWN, S=2)   tradeable 2015+ and official 1996+ (the official close carries the averaging artifact)
  GAP x INTRA joint state per day (GU/GD x IU/ID, S=4)  tradeable 2015+  -> rows go thin fast: order 2 = 48 params, order 3 = 192

Run:  .venv/bin/python 05_order_selection.py       (add --save to write results/05_order_selection.md)
"""
from collections import Counter, defaultdict
import numpy as np
import pandas as pd
from mclib import Report, cli_args, load_official_daily, load_tradeable_daily, add_legs

MAX_ORDER = 4
TRAIN_FRACTION = 0.7


def contexts(seq, k):
    """Yield (context tuple of last k states, next state) pairs."""
    for i in range(k, len(seq)):
        yield tuple(seq[i - k:i]), seq[i]


def fit(seq, k):
    counts = defaultdict(Counter)
    for c, nxt in contexts(seq, k):
        counts[c][nxt] += 1
    return counts


def log_likelihood(counts):
    ll = 0.0
    for c, ctr in counts.items():
        n_c = sum(ctr.values())
        for n_cj in ctr.values():
            ll += n_cj * np.log(n_cj / n_c)
    return ll


def in_sample_table(seq, states):
    S = len(states)
    rows = []
    for k in range(MAX_ORDER + 1):
        counts = fit(seq, k)
        N = len(seq) - k
        ll = log_likelihood(counts)
        p = S ** k * (S - 1)
        cells = S ** k * S
        min_row = min(sum(ctr.values()) for ctr in counts.values())
        rows.append({"order_k": k, "N_pairs": N, "params": p, "log_lik": ll,
                     "AIC": -2 * ll + 2 * p, "BIC": -2 * ll + p * np.log(N),
                     "contexts_seen": len(counts), "of_possible": S ** k, "min_count_in_a_row": min_row,
                     "avg_count_per_cell": N / cells})
    df = pd.DataFrame(rows).set_index("order_k")
    df["AIC_best"] = np.where(df.AIC == df.AIC.min(), "<--", "")
    df["BIC_best"] = np.where(df.BIC == df.BIC.min(), "<--", "")
    return df


def out_of_sample_table(seq, states):
    S = len(states)
    split = int(len(seq) * TRAIN_FRACTION)
    train, test = seq[:split], seq[split:]
    majority = Counter(train).most_common(1)[0][0]
    rows = []
    for k in range(MAX_ORDER + 1):
        counts = fit(train, k)
        loss, correct, n = 0.0, 0, 0
        history = list(train[-k:]) if k else []
        for c, actual in contexts(history + list(test), k):
            ctr = counts.get(c, Counter())
            tot = sum(ctr.values())
            probs = {s: (ctr.get(s, 0) + 1) / (tot + S) for s in states}      # add-one smoothing
            loss += -np.log(probs[actual])
            correct += max(probs, key=probs.get) == actual
            n += 1
        rows.append({"order_k": k, "test_days": n, "log_loss": loss / n, "accuracy_%": correct / n * 100})
    df = pd.DataFrame(rows).set_index("order_k")
    df["beats_order0_logloss"] = np.where(df.log_loss < df.log_loss.iloc[0], "yes", "no")
    baseline = np.mean([s == majority for s in test]) * 100
    return df, baseline, (len(train), len(test))


def run(seq, states, label, rep):
    rep.h(f"{label}: {len(seq):,} days, S={len(states)} states")
    rep.text("In-sample fit (lower AIC/BIC is better):")
    rep.table(in_sample_table(seq, states), floatfmt=".1f")
    oos, baseline, (ntr, nte) = out_of_sample_table(seq, states)
    rep.text(f"Out-of-sample: fit on first {ntr:,} days, score last {nte:,} days. Always-predict-majority-class accuracy = {baseline:.1f}%.")
    rep.table(oos, floatfmt=".4f")


if __name__ == "__main__":
    args = cli_args()
    rep = Report("05_order_selection", "Step 4 - Markov chain order selection (how many past steps matter?)", save=args.save)
    trd = add_legs(load_tradeable_daily()).loc[args.start:]
    seq = trd["DAY"].dropna().tolist()
    run(seq, ["UP", "DOWN"], "DAY direction, tradeable close (minute file)", rep)
    off = add_legs(load_official_daily(args.start or "1996-01-01"))
    run(off["DAY"].dropna().tolist(), ["UP", "DOWN"], "DAY direction, official close (day file; averaging artifact applies)", rep)
    joint = (trd["GAP"] + "/" + trd["INTRA"]).dropna().tolist()
    run(joint, ["GU/IU", "GU/ID", "GD/IU", "GD/ID"], "Joint (gap, session) state per day, tradeable", rep)
    rep.text("How to read: BIC is the conservative choice of order; AIC over-fits slightly by design. "
             "Out-of-sample log-loss is the final judge: an order only helps if its log-loss is below order 0's.")
    rep.save()
