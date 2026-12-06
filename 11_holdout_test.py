"""
Step 10: do these probabilities survive on data they were not measured on?

WHY THIS IS A HOLDOUT TEST AND NOT A FORWARD TEST
The Kaggle dataset still ends 2026-05-15, so there is no newer data to forward test on. Instead we cut the
history in two. Every probability is measured on the TRAIN half only. The TEST half is then scored with
those numbers, exactly as if we had traded it blind. Re-run this after the dataset updates to get a real
forward test by moving --split forward.

WHAT IS TESTED
Every case in every family, not a hand-picked few. For each case the winning event is chosen using TRAIN
ONLY, then that same event is looked up in TEST. Choosing on train and scoring on test is the whole point:
it is what stops us from finding a pattern and then admiring it in the same data.

THE THREE QUESTIONS THIS ANSWERS
  1. Calibration   when train says 70%, does test deliver 70%?
  2. Sign survival when train says an edge is positive, is it still positive in test?
  3. Correlation   across all cases, does a bigger train edge mean a bigger test edge?
                   A correlation near zero means the whole exercise has no predictive value.

Run:
  .venv/bin/python 11_holdout_test.py                          split at 2023-01-01
  .venv/bin/python 11_holdout_test.py --split 2022-01-01       train shorter, test longer
  .venv/bin/python 11_holdout_test.py --min-n 30 --save        write results/11_holdout_test.md
"""
import argparse
import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from mclib import Report, load_tradeable_daily, add_legs

import importlib
_ac = importlib.import_module("10_all_cases") if False else None   # names re-declared below to stay standalone

GAP_FLAT, SESSION_FLAT, DAY_FLAT = 0.15, 0.25, 0.25
BANDS = ["UP", "FLAT", "DN"]
SLOT_EN = {1: "today", 2: "yesterday", 3: "2 days ago"}
SLOT_MATH = {1: "X(t)", 2: "X(t-1)", 3: "X(t-2)"}
FAMILIES = {f"{p}{h}": (h, p == "S") for p in ("G", "S") for h in (0, 1, 2, 3)}
EVENTS = {"UP": lambda v: v["UP"], "FLAT": lambda v: v["FLAT"], "DN": lambda v: v["DN"],
          "not UP": lambda v: v["FLAT"] + v["DN"], "not DN": lambda v: v["UP"] + v["FLAT"],
          "not FLAT": lambda v: v["UP"] + v["DN"]}


def band(x, flat):
    return pd.cut(x, [-np.inf, -flat, flat, np.inf], labels=["DN", "FLAT", "UP"]).astype("object")


def moe(p, n):
    return 1.96 * np.sqrt(p * (1 - p) / max(int(n), 1)) * 100


def prepare(d):
    d = d.dropna(subset=["gap_pct", "sess_pct", "day_pct"]).copy()
    d["G"] = band(d["gap_pct"], GAP_FLAT)
    d["S"] = band(d["sess_pct"], SESSION_FLAT)
    d["D"] = band(d["day_pct"], DAY_FLAT)
    d["X"] = d["G"] + "/" + d["S"]
    for slot in (1, 2, 3):
        d[f"h{slot}"] = d["X"].shift(slot)
    return d


def with_history(d, h):
    cols = [f"h{s}" for s in range(h, 0, -1)]
    sub = d.dropna(subset=cols) if cols else d.copy()
    sub = sub.assign(HIST=sub[cols[0]] if cols else "")
    for c in cols[1:]:
        sub["HIST"] = sub["HIST"] + " > " + sub[c]
    return sub


def case_en(h, gap_known, hist, gap):
    bits = []
    if h:
        for slot, lab in zip(range(h, 0, -1), hist.split(" > ")):
            g, s = lab.split("/")
            bits.append(f"{SLOT_EN[slot]}: gap {g}, session {s}")
    if gap_known:
        bits.append(f"tomorrow: gap {gap}")
    return "; ".join(bits) if bits else "nothing known"


def event_probs(g, tgt):
    v = g[tgt].value_counts(normalize=True).reindex(BANDS).fillna(0).to_dict()
    return {k: fn(v) for k, fn in EVENTS.items()}, v


def collect(d_train, d_test, min_n):
    """One row per case: the event is picked on TRAIN, then scored on TEST."""
    base_tr = {t: event_probs(d_train, t)[0] for t in ("G", "S")}
    base_te = {t: event_probs(d_test, t)[0] for t in ("G", "S")}
    rows = []
    for fam, (h, gap_known) in FAMILIES.items():
        tgt = "S" if gap_known else "G"
        tr, te = with_history(d_train, h), with_history(d_test, h)
        keys = (["HIST"] if h else []) + (["G"] if gap_known else [])
        groups = tr.groupby(keys) if keys else [((), tr)]
        for key, gtr in groups:
            key = key if isinstance(key, tuple) else (key,)
            hist, gap = (key[0] if h else ""), (key[-1] if gap_known else "")
            n_tr = len(gtr)
            if n_tr < min_n:
                continue
            m = pd.Series(True, index=te.index)
            if h: m &= te["HIST"] == hist
            if gap_known: m &= te["G"] == gap
            gte = te[m]
            n_te = len(gte)
            ev_tr, bands_tr = event_probs(gtr, tgt)
            best = max(ev_tr, key=lambda k: ev_tr[k])                     # chosen on TRAIN only
            p_tr = ev_tr[best]
            row = {"family": fam, "case": case_en(h, gap_known, hist, gap), "predicts": tgt,
                   "event": best, "n train": n_tr, "P train%": p_tr * 100,
                   "edge train": (p_tr - base_tr[tgt][best]) * 100, "n test": n_te}
            if n_te:
                ev_te, bands_te = event_probs(gte, tgt)
                p_te = ev_te[best]
                row.update({"P test%": p_te * 100, "edge test": (p_te - base_te[tgt][best]) * 100,
                            "drift": (p_te - p_tr) * 100,
                            "inside train CI": "yes" if abs(p_te - p_tr) * 100 <= moe(p_tr, n_tr) else "no",
                            "tr UP%": bands_tr["UP"] * 100, "tr DN%": bands_tr["DN"] * 100,
                            "te UP%": bands_te["UP"] * 100, "te DN%": bands_te["DN"] * 100})
            else:
                row.update({"P test%": np.nan, "edge test": np.nan, "drift": np.nan, "inside train CI": "no test days",
                            "tr UP%": np.nan, "tr DN%": np.nan, "te UP%": np.nan, "te DN%": np.nan})
            rows.append(row)
    return pd.DataFrame(rows), base_tr, base_te


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="2023-01-01", help="first day of the test half")
    ap.add_argument("--min-n", type=int, default=50, help="minimum TRAIN days for a case to be tested")
    ap.add_argument("--min-n-test", type=int, default=20, help="minimum TEST days before a case counts in the summaries")
    ap.add_argument("--sweep", action="store_true", help="repeat the test at several split dates and summarise")
    ap.add_argument("--out", default="11_holdout_test"); ap.add_argument("--save", action="store_true")
    a = ap.parse_args()

    d = prepare(add_legs(load_tradeable_daily()))

    if a.sweep:
        rep = Report(a.out + "_sweep", "Step 10 - holdout test repeated at several split dates", save=a.save)
        rep.text("One row per split date. The same test, re-run with the train/test boundary moved. "
                 "If the edges were real, every row would show high sign survival and a positive correlation.")
        rows = []
        for sp in ("2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01", "2024-01-01"):
            trx, tex = d.loc[:sp].iloc[:-1], d.loc[sp:]
            tx, btr, bte = collect(trx, tex, a.min_n)
            okx = tx[tx["n test"] >= a.min_n_test]
            posx = okx[okx["edge train"] > 0]
            r, p = (pearsonr(okx["edge train"], okx["edge test"]) if len(okx) > 2 else (np.nan, np.nan))
            rows.append({"split": sp, "train days": len(trx), "test days": len(tex), "cases tested": len(okx),
                         "cases w/ +edge in train": len(posx),
                         "sign survived %": (posx["edge test"] > 0).mean() * 100 if len(posx) else np.nan,
                         "mean edge train": posx["edge train"].mean() if len(posx) else np.nan,
                         "mean edge test": posx["edge test"].mean() if len(posx) else np.nan,
                         "mean drift": okx["drift"].mean(), "correlation": r, "p-value": p})
        sw = pd.DataFrame(rows).set_index("split")
        rep.h("Every split date")
        rep.text("**sign survived %** of the cases that beat the base rate in train, how many still beat it in test. "
                 "50% is a coin flip. **mean drift** how far the test probability fell below the train probability, "
                 "in percentage points. **correlation** between train edge and test edge across cases, with its p-value; "
                 "a p-value above 0.05 means the pattern could easily be chance.")
        rep.table(sw, floatfmt=".2f")
        rep.h("Verdict")
        rep.text(f"Sign survival across splits: {sw['sign survived %'].min():.0f}% to {sw['sign survived %'].max():.0f}% "
                 f"(coin flip = 50%). Mean edge shrinks from {sw['mean edge train'].mean():+.1f} points in train to "
                 f"{sw['mean edge test'].mean():+.1f} in test. Probabilities drift down by {-sw['mean drift'].mean():.1f} "
                 f"points on average. Splits where the correlation is unlikely to be chance: "
                 f"{int((sw['p-value'] < 0.05).sum())} of {len(sw)}.")
        rep.save()
        raise SystemExit

    tr, te = d.loc[:a.split].iloc[:-1], d.loc[a.split:]
    rep = Report(a.out, f"Step 10 - holdout test, split at {a.split}", save=a.save)
    rep.text(f"TRAIN {tr.index.min().date()} to {tr.index.max().date()}, {len(tr):,} days.   "
             f"TEST {te.index.min().date()} to {te.index.max().date()}, {len(te):,} days.")
    rep.text("The dataset ends 2026-05-15, so this is a holdout test, not a live forward test. Every probability "
             "is measured on TRAIN. The winning event for each case is also chosen on TRAIN. TEST is only scored.")

    t, base_tr, base_te = collect(tr, te, a.min_n)
    ok = t[(t["n test"] >= a.min_n_test)].copy()

    rep.h("How to read the tables below")
    rep.text("**case** the situation in plain words. **event** the outcome that was most likely in the train half; "
             "`not FLAT` means a big move in either direction, `not UP` means flat or down, `not DN` means flat or up.\n"
             "**n train / n test** how many days the case occurred in each half. **P train% / P test%** how often the "
             "event happened in each half. **edge train / edge test** that probability minus the same event's "
             "unconditional rate in that same half, so a positive edge means the case beat knowing nothing.\n"
             "**drift** P test minus P train, in percentage points; near zero means the case held up. "
             "**inside train CI** whether the test result landed inside the train estimate's 95% margin of error.")

    rep.h("Question 1 - calibration: when train said X%, what did test deliver?")
    rep.text("Cases are grouped by their train probability. If these numbers were real, the two columns would match.")
    buckets = pd.cut(ok["P train%"], [0, 50, 60, 70, 80, 90, 100])
    cal = ok.groupby(buckets, observed=True).agg(cases=("P train%", "size"), mean_P_train=("P train%", "mean"),
                                                 mean_P_test=("P test%", "mean"), mean_drift=("drift", "mean"),
                                                 median_n_test=("n test", "median"))
    rep.table(cal, floatfmt=".1f")

    rep.h("Question 2 - sign survival: did a positive train edge stay positive in test?")
    pos = ok[ok["edge train"] > 0]
    kept = (pos["edge test"] > 0).mean() * 100 if len(pos) else np.nan
    neg = ok[ok["edge train"] <= 0]
    kept_neg = (neg["edge test"] <= 0).mean() * 100 if len(neg) else np.nan
    rep.table(pd.DataFrame([
        {"group": "cases with a POSITIVE edge in train", "cases": len(pos), "still positive in test %": kept,
         "mean edge train": pos["edge train"].mean(), "mean edge test": pos["edge test"].mean()},
        {"group": "cases with a NEGATIVE or zero edge in train", "cases": len(neg), "still positive in test %": 100 - kept_neg,
         "mean edge train": neg["edge train"].mean(), "mean edge test": neg["edge test"].mean()},
    ]).set_index("group"), floatfmt=".1f")
    rep.text("A coin flip would keep the sign about 50% of the time. Well above 50% means something real survived; "
             "near 50% means the train edges were noise.")

    rep.h("Question 3 - correlation: does a bigger train edge predict a bigger test edge?")
    def corr_row(name, sub):
        if len(sub) < 3:
            return {"set": name, "cases": len(sub), "correlation": np.nan, "p-value": np.nan, "verdict": "too few cases"}
        r, p = pearsonr(sub["edge train"], sub["edge test"])
        return {"set": name, "cases": len(sub), "correlation": r, "p-value": p,
                "verdict": "could easily be chance" if p >= 0.05 else "unlikely to be chance"}
    rep.table(pd.DataFrame([corr_row("all tested cases", ok),
                            corr_row("cases with 50+ test days", ok[ok["n test"] >= 50]),
                            corr_row("cases with 100+ test days", ok[ok["n test"] >= 100])]).set_index("set"), floatfmt=".3f")
    rep.text("A correlation near 0 means the train edges carried no information about the future. "
             "Near 1 would mean they carried it perfectly. Anything above about 0.3 is worth pursuing.")

    rep.h("Did the market itself change between the two halves?")
    rep.text("The unconditional rate of every event, measured separately in each half. If these moved, then every "
             "case moved with them, and that is a change in the market, not a failure of one particular case. "
             "This is why 'edge' is always measured against the base rate of the SAME half.")
    cmp_base = pd.DataFrame({f"{t} train": base_tr[t] for t in ("G", "S")} | {f"{t} test": base_te[t] for t in ("G", "S")}) * 100
    rep.table(cmp_base.T, floatfmt=".1f")

    rep.h("Direction check on the big-move cases")
    rep.text("`not FLAT` says a big move happened but not which way. These columns split it: "
             "**tr UP% / tr DN%** are the train shares of up and down; **te UP% / te DN%** the same in test. "
             "If UP and DN are close, the case is a straddle, not a directional trade.")
    nf = ok[ok["event"] == "not FLAT"].sort_values("edge train", ascending=False)
    if len(nf):
        rep.table(nf[["family", "case", "n train", "tr UP%", "tr DN%", "n test", "te UP%", "te DN%",
                      "P train%", "P test%", "drift"]].head(15), floatfmt=".1f", index=False)
    else:
        rep.text("No case had `not FLAT` as its train-best event at this split.")

    rep.h("The same test repeated at other split dates")
    rep.text("One split could be lucky. This repeats the whole procedure at several cut points. "
             "**sign survival** is the share of positive-train-edge cases that were still positive in test; 50% is a coin flip. "
             "**mean edge train / test** show how much of the edge survived. **corr** is the correlation between a case's "
             "train edge and its test edge, with its p-value beside it.")
    multi = []
    for sp in ["2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01", "2024-01-01"]:
        tr_i, te_i = d.loc[:sp].iloc[:-1], d.loc[sp:]
        if len(tr_i) < 300 or len(te_i) < 200:
            continue
        ti, btr, bte = collect(tr_i, te_i, a.min_n)
        oki = ti[ti["n test"] >= a.min_n_test]
        if len(oki) < 3:
            continue
        posi = oki[oki["edge train"] > 0]
        r, p = pearsonr(oki["edge train"], oki["edge test"])
        multi.append({"split": sp, "train days": len(tr_i), "test days": len(te_i), "cases tested": len(oki),
                      "sign survival %": (posi["edge test"] > 0).mean() * 100 if len(posi) else np.nan,
                      "mean edge train": posi["edge train"].mean() if len(posi) else np.nan,
                      "mean edge test": posi["edge test"].mean() if len(posi) else np.nan,
                      "corr": r, "corr p": p})
    md = pd.DataFrame(multi).set_index("split")
    rep.table(md, floatfmt=".2f")
    rep.text(f"Across these splits sign survival averages {md['sign survival %'].mean():.0f}% "
             f"(a coin flip is 50%), and a mean train edge of {md['mean edge train'].mean():.1f} points "
             f"shrinks to {md['mean edge test'].mean():.1f} points out of sample. "
             f"{int((md['corr p'] < 0.05).sum())} of {len(md)} splits reach a correlation that is unlikely to be chance. "
             "Trying several splits is itself a form of multiple testing, so treat a single significant split with suspicion.")

    rep.h("The cases with the largest train edge, and what actually happened to them")
    show = ["family", "case", "predicts", "event", "n train", "P train%", "edge train", "n test", "P test%", "edge test", "drift", "inside train CI"]
    rep.table(ok.sort_values("edge train", ascending=False).head(20)[show], floatfmt=".1f", index=False)

    rep.h("Every tested case")
    rep.table(t.sort_values(["family", "edge train"], ascending=[True, False])[show], floatfmt=".1f", index=False)
    rep.save()
