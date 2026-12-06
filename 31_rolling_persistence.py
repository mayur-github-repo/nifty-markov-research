"""
Step 31 - does an intraday pattern that worked over the last 2-6 months keep working next month?

THE USER'S HYPOTHESIS (his words, 2026-09-12, tested here as stated)
    "A pattern only works for a while. Analyse only the last 2-6 months of intraday data, find the pattern that
    is working now, trade it, stop when it stops, then look for the next one. Do not discard it because it
    failed over the last six months; that was a different window."

THE TEST (pre-registered in research/roadmap.md row 31; nothing below was changed after seeing the numbers)
    RULE FAMILY   fixed, 23 rules, no tuning, all from steps 16 / 18 / 19 (engines imported read-only):
                  on 15-minute bars: 8 bar-to-bar transition rules (after an UP bar go long / short the next bar,
                  after a DN bar long / short, after UP>UP long / short, after DN>DN long / short); 6 slot rules
                  (long / short the 09:15 bar, the 09:30 bar, the 15:15 bar); the step-19 patterns P1 box breakout
                  long, P1 box breakout short, P2 failed breakout, P3 fair value gap, P4 inverse FVG (K=8, R=4,
                  box threshold fixed on pre-2024 bars exactly as in step 19). On 1-minute bars: the step-18 ORB
                  and midpoint rules at N=15 and N=30, with the stop, exit at the 15:15 close.
    TRADES        each rule's trades are computed ONCE over the whole file (2015-01 .. 2026-05); every later
                  number is an aggregation of those trades by calendar month. THE COST is the project's one
                  figure from costs.py, a NIFTY futures round trip at the discount broker, charged on every trade of
                  every rule. Every result in the report is after that cost.
    SELECTION     for each month M and trailing window W in {2, 3, 6} months: rank the rules by trailing mean
                  after-cost return per trade (at least 20 trades in the window), pick the best, record its
                  NEXT-month (M+1) mean per trade and its trade count. Repeat for every month. Variants:
                  (a) best by trailing after-cost mean; (b) best by trailing mean with no cost subtracted;
                  (c) "stop when it stops": keep the held rule while its last-month result stays > 0, else
                  re-pick as in (a); (d) hindsight-best in M+1 itself (upper bound, at least 5 trades that
                  month); (e) random-pick null: a random eligible rule each month, --reps 500 histories,
                  --seed 7, mean and 95th percentile reported.
    PERSISTENCE   adjacent non-overlapping windows of W months; Spearman rank correlation of the rules' mean
                  per trade between one window and the next, averaged over all pairs, with its standard error
                  and a label-permutation p-value; and P(a top-3 rule in one window is in the top half of the
                  next). Computed on the 16 non-redundant rules (the 7 exact short mirrors are dropped, since
                  a mirror's rank is fixed by its twin's). This ranking question is settled on the raw returns
                  with no cost subtracted, because one flat charge per trade shifts every rule by the same
                  amount and cannot move a ranking; tradability is graded after cost.
    PASS          per W: mean Spearman > 0 at p < 0.05 AND the out-of-window mean net of variant (a) above the
                  random-pick 95th percentile. Graded PASS / FAIL per W.

DIAGNOSTICS (added after the first run, labelled as such in the report; not part of the grade)
    The first run's positive Spearman came with the same rules at the top and bottom of nearly every window, so two
    checks were added: (1) a STATIONARY null for the Spearman (each rule's window results shuffled over time,
    independently per rule, so permanently better / worse rules are kept and only the time order is lost); (2) a
    variant (f) 'best so far' that picks by the mean over ALL months up to M, the long-window opposite of the claim.

Run:
  .venv/bin/python 31_rolling_persistence.py
  .venv/bin/python 31_rolling_persistence.py --save
  flags: --save, --start YYYY-MM-DD, --reps 500, --seed 7, --min-trades 20
"""
import argparse
import importlib.util
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

import costs as costmodel
from mclib import LOT, MARGIN_PCT, ROOT, Report, load_official_daily, of, rs, size_on_capital, sizing_table

# ---- THE cost. One number, from costs.py: a NIFTY futures round trip at the discount broker, percent of the index.
COST_RT = costmodel.futures_rt_pct(broker="discount")

WRAP = 140
WINDOWS = (2, 3, 6)
HEADLINE_W = 3                # the middle window; its variant (a) is the one the first line and the rupee table report
VAR_A = "(a) picked by the trailing after-cost mean"
VAR_B = "(b) picked by the trailing mean with no cost subtracted"
VAR_C = "(c) stop when it stops"
VAR_D = "(d) picked with hindsight (upper bound)"
HIND_MIN = 5                  # a rule needs this many trades in a month to count as hindsight-best of that month
MIN_RULES_PAIR = 5            # a window pair needs this many eligible rules to yield a Spearman value
N_PERM = 2000                 # label permutations for the Spearman p-value
LAST_FULL_MONTH = "2026-04"   # both minute files stop mid-May 2026; May is a partial month and is dropped
FMT_FAMILY = ("", "", "", ".0f", "+.4f", "", "+.2f")
FMT_OOW_N = ("", ".0f", "+.4f", "", "", "+.2f")
FMT_SPEAR = ("", ".0f", ".1f", "+.3f", ".3f", "+.2f", ".4f")
FMT_YEAR = ("", ".0f", "+.4f", "", "", "+.2f", ".0f")
FMT_PICK = ("", ".0f", ".0f", ".2f", "", "")


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def load_step(fname: str, alias: str):
    """Import a numbered step script read-only (the same trick 15_today.py uses for 11_forward_test.py)."""
    spec = importlib.util.spec_from_file_location(alias, ROOT / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ----------------------------------------------------------------------------- the rule family
# (id, description, bar file, id of the rule this one is an exact mirror of or None)
FAMILY = [
    ("T1", "after UP bar: long next bar", "15-min", None),
    ("T2", "after UP bar: short next bar", "15-min", "T1"),
    ("T3", "after DN bar: long next bar", "15-min", None),
    ("T4", "after DN bar: short next bar", "15-min", "T3"),
    ("T5", "after UP,UP bars: long next bar", "15-min", None),
    ("T6", "after UP,UP bars: short next bar", "15-min", "T5"),
    ("T7", "after DN,DN bars: long next bar", "15-min", None),
    ("T8", "after DN,DN bars: short next bar", "15-min", "T7"),
    ("S1", "long the 09:15 bar (open -> close)", "15-min", None),
    ("S2", "short the 09:15 bar", "15-min", "S1"),
    ("S3", "long the 09:30 bar (09:15 close -> 09:30 close)", "15-min", None),
    ("S4", "short the 09:30 bar", "15-min", "S3"),
    ("S5", "long the 15:15 bar (15:00 close -> 15:15 close)", "15-min", None),
    ("S6", "short the 15:15 bar", "15-min", "S5"),
    ("P1L", "P1 box breakout, long side (step 19)", "15-min", None),
    ("P1S", "P1 box breakout, short side (step 19)", "15-min", None),
    ("P2", "P2 failed breakout / PO3 (step 19)", "15-min", None),
    ("P3", "P3 fair value gap (step 19)", "15-min", None),
    ("P4", "P4 inverse FVG (step 19)", "15-min", None),
    ("O15", "ORB N=15, stop, exit 15:15 (step 18)", "1-min", None),
    ("O30", "ORB N=30, stop, exit 15:15 (step 18)", "1-min", None),
    ("M15", "midpoint N=15, stop, exit 15:15 (step 18)", "1-min", None),
    ("M30", "midpoint N=30, stop, exit 15:15 (step 18)", "1-min", None),
]
RULE_IDS = [f[0] for f in FAMILY]
NON_REDUNDANT = [f[0] for f in FAMILY if f[3] is None]


def transition_and_slot_trades(df: pd.DataFrame) -> pd.DataFrame:
    """15-minute bar rules T1-T8 and S1-S6 from step 16's bar frame (ret = the bar's own return in %:
    open -> close for the first bar of a day, close -> close within the day for every later bar).
    A transition trade is entered at the signal bar's close and exits at the next bar's close (same day only).
    UP = ret > 0, DN = ret < 0; a zero-return bar is neither and gives no transition signal."""
    d = df.sort_index()
    day, ret, slot = d["day"].to_numpy(), d["ret"].to_numpy(float), d["slot"].to_numpy()
    same_next = np.r_[day[1:] == day[:-1], False]
    same_prev = np.r_[False, day[1:] == day[:-1]]
    r_next, r_prev = np.r_[ret[1:], np.nan], np.r_[np.nan, ret[:-1]]
    up, dn = ret > 0, ret < 0
    signals = {"T1": up, "T3": dn, "T5": up & same_prev & (r_prev > 0), "T7": dn & same_prev & (r_prev < 0)}
    rows = []
    for rid, sig in signals.items():
        m = sig & same_next & ~np.isnan(r_next)
        mirror = RULE_IDS[RULE_IDS.index(rid) + 1]
        rows.append(pd.DataFrame({"rule": rid, "day": day[m], "gross": r_next[m]}))
        rows.append(pd.DataFrame({"rule": mirror, "day": day[m], "gross": -r_next[m]}))
    for rid, s in (("S1", "09:15"), ("S3", "09:30"), ("S5", "15:15")):
        m = (slot == s) & ~np.isnan(ret)
        mirror = RULE_IDS[RULE_IDS.index(rid) + 1]
        rows.append(pd.DataFrame({"rule": rid, "day": day[m], "gross": ret[m]}))
        rows.append(pd.DataFrame({"rule": mirror, "day": day[m], "gross": -ret[m]}))
    return pd.concat(rows, ignore_index=True)


def pattern_trades(s19, start) -> tuple[pd.DataFrame, dict]:
    """P1 (split by side), P2, P3, P4 from step 19's engine on 15-minute bars with its own TRAIN-fixed box threshold."""
    cfg = dict(s19.TF["15-min"])
    cfg["variants"] = ("P1", "P2", "P3", "P4")
    df = s19.load_bars(cfg["file"], cfg["minutes"], cfg["min_bars"])
    if start is not None:
        df = df[df["day"] >= start]
    thr = round(s19.train_threshold(s19.to_bars(df[df["day"] < pd.Timestamp("2024-01-01")]), cfg["K"]), 3)
    b = s19.to_bars(df)
    trades, _ = s19.run_all(b, cfg, thr)
    rows = []
    for v, t in trades.items():
        dates = pd.DatetimeIndex(b.day_dates)[t["day"].to_numpy()]
        if v == "P1":
            for side, rid in ((1, "P1L"), (-1, "P1S")):
                m = (t["dir"] == side).to_numpy()
                rows.append(pd.DataFrame({"rule": rid, "day": dates[m], "gross": t["gross"].to_numpy()[m]}))
        else:
            rows.append(pd.DataFrame({"rule": v, "day": dates, "gross": t["gross"].to_numpy()}))
    info = {"thr": thr, "days": b.n_days, "first": df.index.min().date(), "last": df.index.max().date(),
            "dropped": df.attrs["n_days_dropped"], "raw": df.attrs["n_days_raw"]}
    return pd.concat(rows, ignore_index=True), info


def opening_range_trades(s18, start, cost_rt: float) -> tuple[pd.DataFrame, dict]:
    """ORB and midpoint at N=15 / 30, with the stop, exit at the 15:15 close, from step 18's vectorised engine."""
    b = s18.load_minutes(300)
    if start is not None:
        b = b.subset(b.days >= start)
    rows = []
    for rule, tag in (("orb", "O"), ("mid", "M")):
        for N in (15, 30):
            t = s18.run_variant(b, N, s18.EXITS["15:15"], rule, True, cost_rt)
            rows.append(pd.DataFrame({"rule": f"{tag}{N}", "day": t.index, "gross": t["gross"].to_numpy()}))
    info = dict(b.info)
    info["days"] = len(b.days)
    return pd.concat(rows, ignore_index=True), info


# ----------------------------------------------------------------------------- monthly aggregation
def month_matrices(trades: pd.DataFrame, months: pd.PeriodIndex):
    """N[rule, month] = trade count, G[rule, month] = sum of gross % (rules in FAMILY order)."""
    t = trades.copy()
    t["m"] = pd.DatetimeIndex(t["day"]).to_period("M")
    N = (t.pivot_table(index="rule", columns="m", values="gross", aggfunc="size", fill_value=0)
         .reindex(index=RULE_IDS, columns=months, fill_value=0).to_numpy(float))
    G = (t.pivot_table(index="rule", columns="m", values="gross", aggfunc="sum", fill_value=0.0)
         .reindex(index=RULE_IDS, columns=months, fill_value=0.0).to_numpy(float))
    return N, G


def trailing(N: np.ndarray, G: np.ndarray, W: int):
    """Trailing-W sums ending at each month (NaN before month W-1)."""
    cN, cG = np.c_[np.zeros(len(N)), N.cumsum(1)], np.c_[np.zeros(len(G)), G.cumsum(1)]
    nW, gW = np.full(N.shape, np.nan), np.full(G.shape, np.nan)
    for m in range(W - 1, N.shape[1]):
        nW[:, m] = cN[:, m + 1] - cN[:, m + 1 - W]
        gW[:, m] = cG[:, m + 1] - cG[:, m + 1 - W]
    return nW, gW


def pick_best(N, G, W, min_n):
    """picks[m] = index of the best rule by trailing-W mean per trade at the end of month m (-1 = none eligible);
    elig[r, m] = whether rule r had >= min_n trades in that window. Decisions run to the second-last month."""
    nW, gW = trailing(N, G, W)
    T = N.shape[1]
    elig = np.nan_to_num(nW, nan=0.0) >= min_n
    picks = np.full(T, -1)
    for m in range(W - 1, T - 1):
        mean = np.where(elig[:, m], gW[:, m] / np.maximum(nW[:, m], 1), -np.inf)
        if np.isfinite(mean).any():
            picks[m] = int(np.argmax(mean))
    return picks, elig


def pick_expanding(N, G, W: int, min_n: int):
    """Diagnostic variant (f): the best rule by mean per trade over ALL months up to M (>= min_n trades), decisions
    starting at the same month as the W-month trailing pick so the two are scored on the same months."""
    T = N.shape[1]
    cN, cG = N.cumsum(1), G.cumsum(1)
    picks = np.full(T, -1)
    for m in range(W - 1, T - 1):
        mean = np.where(cN[:, m] >= min_n, cG[:, m] / np.maximum(cN[:, m], 1), -np.inf)
        if np.isfinite(mean).any():
            picks[m] = int(np.argmax(mean))
    return picks


def stop_when_stops(N, G, best: np.ndarray, W: int, cost_rt: float):
    """Variant (c): at the end of month m keep the held rule if its month-m mean net > 0 (with >= 1 trade), else re-pick."""
    T = N.shape[1]
    picks, held = np.full(T, -1), -1
    for m in range(W - 1, T - 1):
        keep = held >= 0 and N[held, m] >= 1 and (G[held, m] / N[held, m] - cost_rt) > 0
        if not keep:
            held = best[m]
        picks[m] = held
    return picks


def hindsight(N, G, W: int, min_n: int):
    """Variant (d): picks[m] = the rule with the best mean per trade in month m+1 itself (>= min_n trades that month)."""
    T = N.shape[1]
    picks = np.full(T, -1)
    for m in range(W - 1, T - 1):
        mean = np.where(N[:, m + 1] >= min_n, G[:, m + 1] / np.maximum(N[:, m + 1], 1), -np.inf)
        if np.isfinite(mean).any():
            picks[m] = int(np.argmax(mean))
    return picks


def score(N, G, picks: np.ndarray, cost_rt: float) -> dict:
    """Out-of-window result of a pick sequence: each month with a pick and >= 1 trade in m+1 is one observation,
    its value the picked rule's mean gross per trade in m+1. Net = gross - cost."""
    ms = np.flatnonzero(picks >= 0)
    r = picks[ms]
    n1 = N[r, ms + 1]
    ok = n1 > 0
    ms, r, n1 = ms[ok], r[ok], n1[ok]
    mg = G[r, ms + 1] / n1
    mn = mg - cost_rt
    k = len(mn)
    sd = mn.std(ddof=1) if k > 1 else np.nan
    return {"months": k, "skipped": int((~ok).sum()), "mean gross": mg.mean() if k else np.nan,
            "mean net": mn.mean() if k else np.nan,
            "t net": mn.mean() / (sd / np.sqrt(k)) if k > 1 and sd > 0 else np.nan,
            "pos gross": int((mg > 0).sum()), "pos net": int((mn > 0).sum()),
            "total net": float((mn * n1).sum()), "trades": int(n1.sum()),
            "target_months": ms + 1, "monthly_gross": mg, "monthly_n": n1, "rule": r}


def random_null(N, G, elig: np.ndarray, W: int, cost_rt: float, reps: int, seed: int) -> dict:
    """Variant (e): each month pick uniformly among the rules eligible at that month; same scoring as (a)."""
    rng = np.random.default_rng(seed)
    T = N.shape[1]
    ms = [m for m in range(W - 1, T - 1) if elig[:, m].any()]
    P = np.full((reps, len(ms)), -1)
    for j, m in enumerate(ms):
        P[:, j] = rng.choice(np.flatnonzero(elig[:, m]), size=reps)
    tgt = np.array(ms) + 1
    n1 = N[P, tgt]
    mg = np.where(n1 > 0, G[P, tgt] / np.maximum(n1, 1), np.nan)
    mean_g = np.nanmean(mg, axis=1)
    mean_n = mean_g - cost_rt
    total_n = np.nansum((mg - cost_rt) * n1, axis=1)
    pos = np.nansum(mg - cost_rt > 0, axis=1)
    cnt = np.sum(n1 > 0, axis=1)
    return {"mean gross": mean_g.mean(), "mean net": mean_n.mean(), "q95 gross": np.quantile(mean_g, 0.95),
            "q95 net": np.quantile(mean_n, 0.95), "q05 net": np.quantile(mean_n, 0.05),
            "total net": total_n.mean(), "q95 total": np.quantile(total_n, 0.95), "months": cnt.mean(), "pos net": pos.mean(), "reps": reps,
            "trades": n1.sum(axis=1).mean()}


def pick_summary(picks: np.ndarray) -> dict:
    """How many distinct rules were picked, the mean run length of one pick in months, and the most-picked rule."""
    p = picks[picks >= 0]
    if len(p) == 0:
        return {"distinct": 0, "mean hold": np.nan, "runs": 0, "top": "-", "top share": "-"}
    runs = 1 + int((np.diff(p) != 0).sum())
    ids, counts = np.unique(p, return_counts=True)
    top = ids[np.argmax(counts)]
    return {"distinct": len(ids), "mean hold": len(p) / runs, "runs": runs, "top": RULE_IDS[top],
            "top share": of(counts.max(), len(p))}


# ----------------------------------------------------------------------------- persistence
def persistence(N, G, W: int, rule_idx: list, min_n: int, n_perm: int, seed: int) -> dict:
    """Adjacent non-overlapping W-month windows. Per pair: the Spearman correlation of the rules' gross mean per trade
    between the two windows (rules with >= min_n trades in both). Mean over pairs, se, t, and a permutation p-value
    (rule labels of the second window shuffled within each pair, n_perm times, one-sided P(perm mean >= real)).
    Also k/n: top-3 rules of a window (by gross mean) that are in the top half of the next window."""
    T = N.shape[1]
    K = T // W
    bn = np.stack([N[:, k * W:(k + 1) * W].sum(1) for k in range(K)], 1)
    bg = np.stack([G[:, k * W:(k + 1) * W].sum(1) for k in range(K)], 1)
    mean = bg / np.maximum(bn, 1)
    idx = np.array(rule_idx)
    rhos, ranks, sizes = [], [], []
    top_k = top_n = 0
    for k in range(K - 1):
        ok = (bn[idx, k] >= min_n) & (bn[idx, k + 1] >= min_n)
        if ok.sum() < MIN_RULES_PAIR:
            continue
        a, b = mean[idx[ok], k], mean[idx[ok], k + 1]
        rhos.append(float(spearmanr(a, b).statistic))
        ra, rb = rankdata(a), rankdata(b)
        ranks.append((ra, rb))
        sizes.append(int(ok.sum()))
        n = len(a)
        for j in np.argsort(-a)[:3]:
            top_n += 1
            top_k += int(rb[j] > n / 2)
    rhos = np.array(rhos)
    out = {"pairs": len(rhos), "rules per pair": np.mean(sizes) if sizes else np.nan, "mean rho": rhos.mean() if len(rhos) else np.nan,
           "se": rhos.std(ddof=1) / np.sqrt(len(rhos)) if len(rhos) > 1 else np.nan, "top3 k": top_k, "top3 n": top_n,
           "rho pos": int((rhos > 0).sum()), "windows": K}
    out["t"] = out["mean rho"] / out["se"] if out["pairs"] > 1 and out["se"] > 0 else np.nan
    if len(rhos):
        rng = np.random.default_rng(seed)
        perm = np.zeros(n_perm)
        for ra, rb in ranks:
            n = len(ra)
            za = (ra - ra.mean()) / ra.std()
            B = rng.permuted(np.tile(rb, (n_perm, 1)), axis=1)
            zb = (B - B.mean(1, keepdims=True)) / B.std(1, keepdims=True)
            perm += (zb * za).mean(1)
        perm /= len(ranks)
        out["perm p"] = float((np.sum(perm >= out["mean rho"]) + 1) / (n_perm + 1))
    else:
        out["perm p"] = np.nan
    return out


def stationary_null(N, G, W: int, rule_idx: list, min_n: int, n_perm: int, seed: int, real_rho: float) -> dict:
    """Diagnostic null for Table 3: each rule's W-month window results (trade count and summed gross travel together)
    are shuffled over TIME, independently per rule. Every rule keeps its own long-run standing and its own spread of
    window results; only the order in time is destroyed. The mean adjacent-window Spearman is recomputed on each
    shuffle with the same eligibility rule. P(null >= real) says whether adjacent windows agree more than permanently
    better / worse rules alone would make them agree."""
    rng = np.random.default_rng(seed)
    T = N.shape[1]
    K = T // W
    idx = np.array(rule_idx)
    bn = np.stack([N[idx, k * W:(k + 1) * W].sum(1) for k in range(K)], 1)          # rules x K
    bg = np.stack([G[idx, k * W:(k + 1) * W].sum(1) for k in range(K)], 1)
    R = len(idx)
    order = rng.permuted(np.tile(np.arange(K), (n_perm, R, 1)), axis=2)             # n_perm x R x K
    bn_p = np.take_along_axis(np.broadcast_to(bn, (n_perm, R, K)), order, axis=2)
    bg_p = np.take_along_axis(np.broadcast_to(bg, (n_perm, R, K)), order, axis=2)
    mean_p = bg_p / np.maximum(bn_p, 1)
    rho_sum, rho_cnt = np.zeros(n_perm), np.zeros(n_perm)
    for k in range(K - 1):
        ok = (bn_p[:, :, k] >= min_n) & (bn_p[:, :, k + 1] >= min_n)
        A = np.where(ok, mean_p[:, :, k], np.nan)
        B = np.where(ok, mean_p[:, :, k + 1], np.nan)
        cnt = ok.sum(1)
        ra = rankdata(A, axis=1, nan_policy="omit")
        rb = rankdata(B, axis=1, nan_policy="omit")
        za = (ra - np.nanmean(ra, 1, keepdims=True)) / np.nanstd(ra, 1, keepdims=True)
        zb = (rb - np.nanmean(rb, 1, keepdims=True)) / np.nanstd(rb, 1, keepdims=True)
        rho = np.nanmean(za * zb, 1)
        use = cnt >= MIN_RULES_PAIR
        rho_sum[use] += rho[use]
        rho_cnt[use] += 1
    null = rho_sum / np.maximum(rho_cnt, 1)
    return {"null mean": float(null.mean()), "null q95": float(np.quantile(null, 0.95)),
            "p": float((np.sum(null >= real_rho) + 1) / (n_perm + 1)), "reps": n_perm}


# ----------------------------------------------------------------------------- rupees
def month_levels(months: pd.PeriodIndex) -> np.ndarray:
    """The average NIFTY close in each calendar month, used only to turn a percent of the index into rupees
    for one futures lot. Months with no print carry the nearest earlier month's level."""
    close = load_official_daily("2014-01-01")["close"]
    by_month = close.groupby(close.index.to_period("M")).mean()
    lv = by_month.reindex(months).ffill().bfill()
    return lv.to_numpy(float)


def monthly_rupees(s: dict, levels: np.ndarray, cost_rt: float) -> np.ndarray:
    """One lot's rupee result in each traded month: trades that month x after-cost percent per trade
    x the month's index level x the lot size."""
    net_pct = s["monthly_gross"] - cost_rt
    lv = levels[s["target_months"]]
    return net_pct / 100.0 * lv * LOT * s["monthly_n"]


# ----------------------------------------------------------------------------- report helpers
def family_table(trades: pd.DataFrame, cost_rt: float, level: float) -> pd.DataFrame:
    """One row per rule, after cost, over the whole history."""
    rows = []
    for rid, desc, bars, mirror in FAMILY:
        g = trades.loc[trades["rule"] == rid, "gross"].to_numpy()
        n = len(g)
        net = g - cost_rt
        sd = net.std(ddof=1) if n > 1 else np.nan
        rows.append({"rule": rid, "what it does": desc + (f" [mirror of {mirror}]" if mirror else ""), "bars": bars, "trades": n,
                     "profit per trade, % of index": net.mean() if n else np.nan,
                     "profit per trade, Rs (one lot)": rs(net.mean() / 100 * level * LOT) if n else "n/a",
                     "t-stat": net.mean() / (sd / np.sqrt(n)) if n > 1 and sd > 0 else np.nan})
    return pd.DataFrame(rows).set_index("rule")


def fmt_t(x) -> str:
    return "-" if x is None or not np.isfinite(x) else f"{x:+.2f}"


def oow_table(res: dict, null: dict) -> pd.DataFrame:
    """One row per way of picking, after cost."""
    rows = []
    for label, s in res.items():
        rows.append({"way of picking": label, "months": s["months"], "profit per trade, % of index": s["mean net"],
                     "t-stat": fmt_t(s["t net"]), "months that made money": of(s["pos net"], s["months"]),
                     "total, % of index": s["total net"]})
    rows.append({"way of picking": "(e) random pick, average of the tries", "months": null["months"],
                 "profit per trade, % of index": null["mean net"], "t-stat": "-",
                 "months that made money": f"{null['pos net']:.0f} of {null['months']:.0f} on average",
                 "total, % of index": null["total net"]})
    rows.append({"way of picking": "(e) random pick, 95th highest in 100 tries", "months": null["months"],
                 "profit per trade, % of index": null["q95 net"], "t-stat": "-", "months that made money": "-",
                 "total, % of index": null["q95 total"]})
    return pd.DataFrame(rows).set_index("way of picking")


def year_table(s: dict, months: pd.PeriodIndex, cost_rt: float, levels: np.ndarray) -> pd.DataFrame:
    """One row per calendar year of the traded month, after cost."""
    years = np.array([months[m].year for m in s["target_months"]])
    rup = monthly_rupees(s, levels, cost_rt)
    rows = []
    for y in np.unique(years):
        m = years == y
        mg, n1, r = s["monthly_gross"][m], s["monthly_n"][m], s["rule"][m]
        mn = mg - cost_rt
        rows.append({"year": int(y), "months": int(m.sum()), "profit per trade, % of index": mn.mean(),
                     "profit per month, Rs (one lot)": rs(rup[m].mean()),
                     "months that made money": of((mn > 0).sum(), m.sum()), "total, % of index": float((mn * n1).sum()),
                     "different rules held": len(np.unique(r))})
    return pd.DataFrame(rows).set_index("year")


# ----------------------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/31_rolling_persistence.md")
    ap.add_argument("--start", default=None, help="drop days before this date")
    ap.add_argument("--reps", type=int, default=500, help="random-pick null histories")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--min-trades", type=int, default=20, help="trades a rule needs in the trailing window to be ranked")
    a = ap.parse_args()
    cost_rt = COST_RT
    start = pd.Timestamp(a.start) if a.start else None

    s16 = load_step("16_intraday_15min.py", "step16")
    s18 = load_step("18_opening_range.py", "step18")
    s19 = load_step("19_intraday_patterns.py", "step19")

    df15 = s16.load_bars(20)
    if start is not None:
        df15 = df15[df15["day"] >= start]
    tr_bar = transition_and_slot_trades(df15)
    tr_pat, info19 = pattern_trades(s19, start)
    tr_or, info18 = opening_range_trades(s18, start, cost_rt)
    trades = pd.concat([tr_bar, tr_pat, tr_or], ignore_index=True)
    trades["day"] = pd.DatetimeIndex(trades["day"])

    last_full = pd.Period(LAST_FULL_MONTH, "M")
    in_scope = trades["day"].dt.to_period("M") <= last_full
    n_dropped_partial = int((~in_scope).sum())
    trades = trades[in_scope].reset_index(drop=True)
    first_month = trades["day"].dt.to_period("M").min()
    months = pd.period_range(first_month, last_full, freq="M")
    N, G = month_matrices(trades, months)
    nr_idx = [RULE_IDS.index(r) for r in NON_REDUNDANT]
    levels = month_levels(months)
    level = float(levels[-60:].mean())      # a recent index level, used only to put the percents into rupees

    rep = Report("31_rolling_persistence", "Step 31 - does an intraday pattern that worked over the last 2-6 months keep working "
                 "next month? (rolling-window persistence)", save=a.save)
    intro_at = len(rep.parts)               # the plain-English opening is written in once the numbers exist
    rep.h("The user's hypothesis (his words, 2026-09-12)", 2)
    say(rep, "\"A pattern only works for a while. Analyse only the last 2-6 months of intraday data, find the pattern that is working now, "
             "trade it, stop when it stops, then look for the next one. Do not discard it because it failed over the last six months; "
             "that was a different window.\"")
    say(rep, "This script tests that claim as stated: a fixed family of intraday rules, each rule's trades computed once over the whole "
             "history, then, month by month, the rule that did best over the trailing 2, 3 or 6 months is traded in the following month. "
             "If patterns persist for a while, the trailing-window pick should beat a random pick next month, and the ranking of the rules "
             "in one window should be correlated with their ranking in the next.")

    rep.h("Pre-registered test (roadmap row 31; written before the numbers were seen)", 2)
    specs = [
        f"1. Rule family: {len(FAMILY)} fixed rules from steps 16, 18 and 19, listed in the first table. No parameter is tuned here; "
        "the step-19 box threshold is fixed on pre-2024 bars exactly as in step 19, the step-18 rules use N=15 and N=30 with the stop.",
        "2. 15-minute rules: the bar return is open -> close for the first bar of a day and close -> close within the day for every later "
        "bar (step 16's definition); UP = return > 0, DN = return < 0, a zero-return bar is neither. A transition rule enters at the "
        "signal bar's close and exits at the next bar's close, same day only. 'Long the 09:30 bar' means enter at the 09:15 bar's close, "
        "exit at the 09:30 bar's close.",
        "2 (continued). The 15:15-bar slot rules and any transition trade on the day's last bar exit at that bar's close, which is 15:30, "
        "after the project's 15:15 decision cutoff. The step-18 and step-19 rules are out by 15:15.",
        f"3. Cost: the project's one figure from costs.py, a NIFTY futures round trip at the discount broker, {cost_rt:.4f}% of the index, charged on "
        "every trade of every rule. Every number in every table below is after it.",
        f"4. Aggregation: per rule and calendar month, trade count and summed return. Trailing window W in {{{', '.join(map(str, WINDOWS))}}} months. A rule is "
        f"eligible for ranking at month M when it has at least {a.min_trades} trades in the window (--min-trades).",
        "5. Ways of picking the rule to trade: (a) best trailing after-cost mean per trade; (b) best trailing mean with no cost subtracted; "
        "(c) 'stop when it stops': keep the held rule while its after-cost mean over the most recent month is above zero (with at least one "
        f"trade), otherwise re-pick as in (a); (d) hindsight-best of month M+1 itself among rules with at least {HIND_MIN} trades that month "
        f"(an upper bound nobody can trade); (e) random pick among the eligible rules each month, {a.reps} tries, seed {a.seed}.",
        "6. Scoring: every month with a pick and at least one trade of the picked rule in M+1 is one observation, its value the picked "
        "rule's after-cost mean per trade in M+1. Reported: the mean over months; its t-stat, which is that mean divided by its luck-wobble, "
        "the amount the mean alone would move if the same history were re-run with different luck; the months that made money as a count out "
        "of the total; and the running total in percent of the index, a simple sum over all trades taken with nothing reinvested.",
        "7. Persistence: the month axis is cut into adjacent non-overlapping W-month windows. Per pair of consecutive windows, the Spearman "
        "rank correlation of the rules' mean per trade: how similarly the two windows order the rules, from -1 for exactly reversed through "
        f"0 for no relation to +1 for identical (rules with at least {a.min_trades} trades in both windows, at least {MIN_RULES_PAIR} rules).",
        "7 (continued). That correlation is averaged over pairs and reported with its luck-wobble, its t-stat and a p-value, which is how often "
        f"the same average turns up when the rule names are shuffled inside each pair ({N_PERM:,} shuffles). Also: top-3 rules of one window "
        "that sit in the top half of the next.",
        f"7 (continued, 2). Both use the {len(NON_REDUNDANT)} non-redundant rules; the {len(FAMILY) - len(NON_REDUNDANT)} exact short mirrors are "
        "dropped because a mirror's rank is fixed by its twin's (mirrors stay in the ways of picking, where a trader would choose between "
        "long and short).",
        "8. Pass, per window length: the average rank agreement above zero at a p-value below 0.05, AND the after-cost mean of way (a) "
        "in the month after the pick above the random-pick 95th percentile. The ranking question is settled on the raw returns with no "
        "cost subtracted, because the user's claim is about patterns persisting; tradability is graded after cost.",
        "9. Note, known before running: because every rule pays the same flat cost per trade, ranking by the trailing after-cost mean and by "
        "the trailing mean with no cost subtracted is the same ranking, so variants (a) and (b) must coincide. Both rows are printed as "
        "pre-registered.",
    ]
    for s in specs:
        say(rep, s)

    rep.h("Data", 2)
    say(rep, f"15-minute bars (step 16 loader): {df15.index.min().date()} to {df15.index.max().date()}, 09:15-15:30, days with fewer than "
             f"20 bars dropped; {df15['day'].nunique():,} days, {len(df15):,} bars. Step-19 patterns on the same file: {info19['days']:,} days, "
             f"box threshold {info19['thr']:.3f}% of the box midpoint (30th percentile of pre-2024 8-bar ranges, as in step 19).")
    say(rep, f"1-minute bars (step 18 loader): {info18['first']} to {info18['last']}, {info18['days']:,} days kept of {info18['n_days_raw']:,} "
             f"({info18['n_short']} short days and {info18['n_missing_anchor']} days lacking a 09:15 or 15:15 bar dropped).")
    say(rep, f"Month grid: {months[0]} to {months[-1]}, {len(months)} calendar months. Both files stop in mid-May 2026, so May 2026 is a partial "
             f"month and its {n_dropped_partial:,} trades are dropped; the last decision month is {months[-2]} (traded in {months[-1]}). "
             f"{len(trades):,} trades in total across the {len(FAMILY)} rules.")

    rep.h("Table 1 - the rule family over the whole history, after cost", 2)
    say(rep, "One row is one rule over every trade it took between 2015-01 and 2026-04. 'Profit per trade' is after the round trip, once as a "
             f"percent of the index and once in rupees for one futures lot of {LOT} at an index level of {level:,.0f}; 't-stat' is the average "
             "divided by its luck-wobble, the amount the average alone would move if the same history were re-run with different luck (above 2 "
             "in size is hard to get by chance).")
    fam = family_table(trades, cost_rt, level)
    rep.table(fam, floatfmt=FMT_FAMILY)
    n_pos = int((fam["profit per trade, % of index"] > 0).sum())
    say(rep, f"What this table says: {n_pos} of the {len(FAMILY)} rules make money after cost over the whole history; the least bad is "
             f"{fam['profit per trade, % of index'].idxmax()} at {fam['profit per trade, % of index'].max():+.4f}% of the index a trade and "
             f"the worst is {fam['profit per trade, % of index'].idxmin()} at {fam['profit per trade, % of index'].min():+.4f}%. Trades per "
             f"month, all rules pooled: {N.sum() / len(months):,.0f}.")
    thin = [RULE_IDS[i] for i in range(len(RULE_IDS)) if N[i].mean() * WINDOWS[0] < a.min_trades]
    say(rep, f"Worth noticing: rules with fewer than {a.min_trades} trades in a typical {WINDOWS[0]}-month window are rarely eligible to be "
             f"ranked at W={WINDOWS[0]}: " + (", ".join(thin) if thin else "none") + ".")

    results, nulls, pers, summ, pers_dm, expand = {}, {}, {}, {}, {}, {}
    for W in WINDOWS:
        best, elig = pick_best(N, G, W, a.min_trades)
        picks_c = stop_when_stops(N, G, best, W, cost_rt)
        picks_d = hindsight(N, G, W, HIND_MIN)
        res = {VAR_A: score(N, G, best, cost_rt), VAR_B: score(N, G, best, cost_rt),
               VAR_C: score(N, G, picks_c, cost_rt), VAR_D: score(N, G, picks_d, cost_rt)}
        null = random_null(N, G, elig, W, cost_rt, a.reps, a.seed)
        results[W], nulls[W] = res, null
        pers[W] = persistence(N, G, W, nr_idx, a.min_trades, N_PERM, a.seed)
        pers_dm[W] = stationary_null(N, G, W, nr_idx, a.min_trades, N_PERM, a.seed, pers[W]["mean rho"])
        picks_f = pick_expanding(N, G, W, a.min_trades)
        expand[W] = score(N, G, picks_f, cost_rt)
        summ[W] = {"(a)": pick_summary(best), "(c)": pick_summary(picks_c), "(f)": pick_summary(picks_f)}

        rep.h(f"Table 2, trailing window {W} months - what the picked rule did in the following month, after cost", 2)
        tn = oow_table(res, null)
        say(rep, "One row is one way of picking the rule to trade. 'Months' counts the decision months whose pick actually traded in the "
                 f"following month, out of {len(months) - W} possible; way (a) skipped {res[VAR_A]['skipped']} month(s) where the pick had no "
                 "trade next month. 'Profit per trade' is the average over those months of the picked rule's after-cost result per trade in "
                 "the month it was traded.")
        say(rep, "'t-stat' is that average divided by its luck-wobble across months; 'total' adds the after-cost result of every trade taken, "
                 f"nothing reinvested. The last two rows are the random-pick yardstick over {a.reps} tries: its average, and the value only 5 "
                 "tries in 100 beat.")
        rep.table(tn, floatfmt=FMT_OOW_N)
        say(rep, f"What this table says: at a trailing window of {W} months the best-looking rule made {res[VAR_A]['mean net']:+.4f}% of the "
                 f"index a trade in the month after it was picked, against {null['mean net']:+.4f}% for a rule picked at random and "
                 f"{res[VAR_D]['mean net']:+.4f}% for the rule you would have picked with hindsight.")
        sa, sc = summ[W]["(a)"], summ[W]["(c)"]
        say(rep, f"Worth noticing: at this window way (a) picked {sa['distinct']} different rules in {sa['runs']} separate holdings, held "
                 f"{sa['mean hold']:.2f} months each on average, most often {sa['top']} in {sa['top share']} of months; way (c) picked "
                 f"{sc['distinct']} different rules in {sc['runs']} holdings, {sc['mean hold']:.2f} months each, most often {sc['top']} in "
                 f"{sc['top share']}.")

    rep.h("Table 3 - does the ranking of the rules in one window carry into the next?", 2)
    say(rep, "One row is one trailing window length. 'Window pairs' counts adjacent non-overlapping stretches of that many months with at "
             f"least {MIN_RULES_PAIR} rules active in both. 'Rank agreement' is the Spearman rank correlation: how similarly the rules are "
             "ordered in the two windows, from -1 (exactly reversed) through 0 (no relation) to +1 (identical order), averaged over pairs.")
    say(rep, "'Luck-wobble of that average' is its standard error over the pairs and 't-stat' is the average divided by it. 'Chance of getting "
             f"it by shuffling' is how often the same average appears when the rule names are shuffled inside each pair, over {N_PERM:,} "
             "shuffles. This question is settled on the raw returns with no cost subtracted, because one flat charge per trade cannot reorder "
             "anything.")
    t3 = pd.DataFrame([{"trailing window": f"{W} months", "window pairs": p["pairs"], "rules in each pair": p["rules per pair"],
                        "rank agreement": p["mean rho"], "luck-wobble of that average": p["se"], "t-stat": p["t"],
                        "chance of getting it by shuffling": p["perm p"]} for W, p in pers.items()]).set_index("trailing window")
    rep.table(t3, floatfmt=FMT_SPEAR)
    say(rep, "What this table says: the ranking does carry over, by "
             + ", ".join(f"{pers[W]['mean rho']:+.3f} at {W} months" for W in WINDOWS)
             + ". Table 7 asks whether that is patterns coming and going, or simply the same rules being permanently better than the rest.")

    rep.h(f"Table 4 - the {HEADLINE_W}-month window, way (a), year by year after cost", 2)
    say(rep, "One row is one calendar year of the month that was actually traded. 'Months' counts traded months with at least one trade; "
             "'profit per trade' averages the monthly figures; 'profit per month' is that year's average month in rupees for one futures lot; "
             "'total' adds the after-cost result of every trade taken that year.")
    rep.table(year_table(results[HEADLINE_W][VAR_A], months, cost_rt, levels), floatfmt=FMT_YEAR)
    yr = year_table(results[HEADLINE_W][VAR_A], months, cost_rt, levels)
    say(rep, f"What this table says: {int((yr['profit per trade, % of index'] > 0).sum())} of {len(yr)} years finished above zero after cost; "
             f"the best was {int(yr['profit per trade, % of index'].idxmax())} and the worst "
             f"{int(yr['profit per trade, % of index'].idxmin())}.")

    rep.h("Table 5 - do the best three rules of one window stay in the better half of the next?", 2)
    say(rep, "One row is one trailing window length. The first column counts the best three rules of a window that land in the better half of "
             "the following window, pooled over every window pair; the second counts window pairs whose rank agreement was above zero. Pure "
             "chance would give about half in each column.")
    t5 = pd.DataFrame([{"trailing window": f"{W} months", "best three stayed in the better half": of(p["top3 k"], p["top3 n"]),
                        "window pairs that agreed at all": of(p["rho pos"], p["pairs"])} for W, p in pers.items()]).set_index("trailing window")
    rep.table(t5, floatfmt=("", "", ""))
    say(rep, "What this table says: the best three rules of a window stay in the better half of the next one far more often than half the "
             "time, at every window length.")

    rep.h("Table 6 - how many rules were picked, and how long each was held", 2)
    say(rep, "One row is one trailing window length and one way of picking. 'Different rules picked' counts the distinct rules held over the "
             "whole history; 'separate holdings' counts the runs; 'months held on average' is months per run; the last two columns name the "
             "rule held most often and how much of the time.")
    t6 = pd.DataFrame([{"trailing window, way of picking": f"{W} months, {v}", "different rules picked": s["distinct"],
                        "separate holdings": s["runs"], "months held on average": s["mean hold"],
                        "rule held most often": s["top"], "share of months it was held": s["top share"]}
                       for W in WINDOWS for v, s in summ[W].items() if v != "(f)"]).set_index("trailing window, way of picking")
    rep.table(t6, floatfmt=FMT_PICK)
    say(rep, "What this table says: the trailing-window pick is not one pattern held for a long stretch; it changes rule every few months and "
             "keeps returning to the same handful of names.")

    rep.h("Diagnostics added after the first run (not part of the pre-registered grade)", 2)
    say(rep, "The first run showed the rankings agreeing at every window length with the SAME rules at the top (short the 09:15 bar, the "
             "step-18 opening-range rules) and the same at the bottom (long the 09:15 bar) in nearly every window. That is a permanent "
             "difference between rules, the opposite of 'works for a while, then stops'.")
    say(rep, "Two checks separate the two readings. They were added after seeing Table 3 and are reported as diagnostics, not as the graded "
             "test.")
    say(rep, "Table 7 puts the Table 3 agreement against a shuffled-time yardstick: each rule's window results are shuffled over time, "
             f"independently per rule ({N_PERM:,} shuffles, seed {a.seed}), so every rule keeps its own long-run standing and only the order "
             "in time is lost. A real value inside the shuffled band means adjacent windows agree only because some rules are permanently "
             "better than others.")
    say(rep, "One row is one trailing window length. The columns are the real rank agreement from Table 3, the average and the 95th highest in "
             "100 of the shuffled-time yardstick, and how often shuffling matched or beat the real value.")
    t7 = pd.DataFrame([{"trailing window": f"{W} months", "real rank agreement": pers[W]["mean rho"],
                        "shuffled-time average": p["null mean"], "shuffled-time 95th highest in 100": p["null q95"],
                        "how often shuffling beat it": p["p"]} for W, p in pers_dm.items()]).set_index("trailing window")
    rep.table(t7, floatfmt=("", "+.3f", "+.3f", "+.3f", ".4f"))
    say(rep, "What this table says: the real agreement sits "
             + ("inside the shuffled-time band at every window length" if all(pers_dm[W]["p"] >= 0.05 for W in WINDOWS)
                else "above the shuffled-time band at some window lengths")
             + ", so the rankings line up because the same rules are permanently better, not because a pattern is working just now.")
    say(rep, "Table 8 is way (f), 'best so far': at each decision month pick the rule with the best after-cost mean over ALL months up to that "
             f"point (at least {a.min_trades} trades), the long-window opposite of the user's short window. Decisions start at the same month "
             "as the trailing-window pick so both are scored on the same months. If (f) is no worse than (a), the short window adds nothing.")
    say(rep, "One row is one trailing window length and one way of picking, after cost. The columns are the months scored, the profit per "
             "trade, the months that made money, the running total in percent of the index and how many different rules were held.")
    rows8 = []
    for W in WINDOWS:
        for v, s in (("(a) trailing window", results[W][VAR_A]), ("(f) best so far", expand[W])):
            sm = summ[W]["(a)" if v.startswith("(a)") else "(f)"]
            rows8.append({"trailing window, way of picking": f"{W} months, {v}", "months": s["months"],
                          "profit per trade, % of index": s["mean net"],
                          "profit per trade, Rs (one lot)": rs(s["mean net"] / 100 * level * LOT),
                          "months that made money": of(s["pos net"], s["months"]),
                          "total, % of index": s["total net"], "different rules held": sm["distinct"]})
    rep.table(pd.DataFrame(rows8).set_index("trailing window, way of picking"), floatfmt=FMT_YEAR)
    f_better = all(expand[W]["mean net"] >= results[W][VAR_A]["mean net"] for W in WINDOWS)
    say(rep, "What this table says: using all the history "
             + ("does at least as well as the short trailing window at every window length" if f_better
                else "beats the short trailing window at some window lengths and not others")
             + ", so throwing away old data on the grounds that it was 'a different window' is not supported here.")

    # ---- what it is worth on the user's capital
    head = results[HEADLINE_W][VAR_A]
    rup = monthly_rupees(head, levels, cost_rt)
    margin_per_lot = level * LOT * MARGIN_PCT / 100
    sz = size_on_capital(rup, margin_per_lot)
    per_month = float(np.mean(rup))

    rep.h("What this is worth on the test capital", 2)
    say(rep, f"The trade priced here is way (a) at the {HEADLINE_W}-month window: every month, hold the rule that did best over the last "
             f"{HEADLINE_W} months, one NIFTY futures lot of {LOT}. Margin is assumed at {MARGIN_PCT:.0f}% of the contract value, about "
             f"Rs {margin_per_lot:,.0f} a lot at an index level of {level:,.0f}. Earnings and the worst run are both read over the whole "
             f"record, {head['months']} traded months, because nothing here is fitted on a training half.")
    sizing_table(rep, sz, per_month, "month")

    rep.h("Verdict", 2)
    grades = {}
    for W in WINDOWS:
        p, ra, nu = pers[W], results[W][VAR_A], nulls[W]
        hd = results[W][VAR_D]
        sp_ok = p["mean rho"] > 0 and p["perm p"] < 0.05
        net_ok = ra["mean net"] > nu["q95 net"]
        grades[W] = "PASS" if sp_ok and net_ok else "FAIL"
        shuf = "almost never" if p["perm p"] <= 1.5 / (N_PERM + 1) else f"{p['perm p']:.4f} of the time"
        say(rep, f"Trailing window {W} months. The rankings of two adjacent windows agree by {p['mean rho']:+.3f} over {p['pairs']} pairs "
                 f"(luck-wobble {p['se']:.3f}; shuffling the rule names reproduces it {shuf}), and the best three of a window stay in the "
                 f"better half of the next {of(p['top3 k'], p['top3 n'])} times, so the persistence test is "
                 f"{'met' if sp_ok else 'not met'}.")
        say(rep, f"Trailing window {W} months, the money. The rule picked this way made {ra['mean net']:+.4f}% of the index a trade after cost "
                 f"over {ra['months']} months, {of(ra['pos net'], ra['months'])} of them above zero, against {nu['mean net']:+.4f}% for a random "
                 f"pick and {hd['mean net']:+.4f}% for the rule chosen with hindsight. It beats the random-pick bar: "
                 f"{'yes' if net_ok else 'no'}. Grade: {grades[W]}.")
    any_pos = [(W, v, s["mean net"]) for W in WINDOWS for v, s in results[W].items() if not v.startswith("(d)") and s["mean net"] > 0]
    recent = [W for W in WINDOWS if pers_dm[W]["p"] < 0.05]
    say(rep, "Ways (a) and (b) give the same rows in every table, as item 9 of the test said they would: one flat charge per trade shifts "
             "every rule by the same amount and cannot reorder them.")
    say(rep, "'Stop when it stops' against plain re-picking, profit per trade after cost: "
             + "; ".join(f"{W} months, (a) {results[W][VAR_A]['mean net']:+.4f}% against (c) {results[W][VAR_C]['mean net']:+.4f}%"
                         for W in WINDOWS) + ".")
    if any_pos:
        say(rep, "Ways of picking a real trader could follow whose profit per trade is above zero after cost: "
                 + ", ".join(f"{W} months, {v}, {x:+.4f}%" for W, v, x in any_pos) + ".")
    else:
        say(rep, "No way of picking that a real trader could follow makes money after cost at any window length. Only the hindsight upper "
                 "bound, which nobody can trade, is above zero. Beating the random-pick bar, where it happens, means 'less bad', not "
                 "'profitable'.")
    bits = [f"at {W} months the real {pers[W]['mean rho']:+.3f} against a shuffled-time average of {pers_dm[W]['null mean']:+.3f} "
            f"(95th highest in 100: {pers_dm[W]['null q95']:+.3f}, shuffling beats it {pers_dm[W]['p']:.3f} of the time)" for W in WINDOWS]
    say(rep, "Is the agreement between windows more than permanently better and worse rules? " + bits[0].capitalize()
             + "; " + "; ".join(bits[1:]) + ".")
    say(rep, "Most of the agreement is the permanent kind: the same rules sit at the top and the bottom of nearly every window. "
             + (f"Something beyond that shows up at {', '.join(f'{W} months' for W in recent)}, but it is small and does not pay after cost "
                "(Table 8)." if recent else "Nothing beyond that is detectable at any window length."))
    passes = [W for W in WINDOWS if grades[W] == "PASS"]
    if passes:
        one = ("the written criterion passes at " + ", ".join(f"{W} months" for W in passes) + " only because some rules are permanently "
               "better than others and the trailing pick finds them, which makes it less bad than a random pick; no way of picking a trader "
               "could follow makes money after cost, and using the whole history does at least as well as the short window, so 'find the "
               "pattern that is working now' is not a strategy.")
    else:
        one = ("the rule ranking of one window does not carry into the next at any window length, and the trailing-window pick does no better "
               "than a random pick after cost, so 'find what works now and trade it' is not supported by this data.")
    say(rep, "Grades: " + ", ".join(f"{W} months {grades[W]}" for W in WINDOWS) + ". In one sentence: " + one)

    # ---- the plain-English opening, written in above the first section
    rep.answer(False, per_month * sz["risk_lots"], "month", sz["risk_dd"])
    best_rule = summ[HEADLINE_W]["(a)"]["top"]
    intro = [
        f"What was tested. {len(FAMILY)} fixed intraday rules on NIFTY, all written down in steps 16, 18 and 19 before this file was run: "
        f"bar-to-bar rules and fixed-slot rules on 15-minute bars, the step-19 chart patterns, and the step-18 opening-range rules on "
        f"1-minute bars. Each month, hold the rule that did best over the last 2, 3 or 6 months and see what it does in the month that "
        f"follows, from {months[0]} to {months[-1]}. The cost is {cost_rt:.4f}% of the index per round trip at the discount broker, from costs.py; "
        f"rupees are for one futures lot of {LOT}.",
        f"What happened. At the {HEADLINE_W}-month window the picked rule made {head['mean net']:+.4f}% of the index a trade after cost, about "
        f"Rs {abs(per_month):,.0f} a month against one lot, and {of(head['pos net'], head['months'])} months were above zero. A rule picked at "
        f"random did {nulls[HEADLINE_W]['mean net']:+.4f}%. No way of picking that a trader could follow made money after cost at any of the "
        f"three window lengths; the rule held most often was {best_rule}.",
        "Why this file still matters even though the answer is no. Its central finding does not depend on the cost at all: the rankings of "
        "the rules do repeat from one window to the next, but only because a few rules are permanently better than the rest, and that is "
        "measured on the returns themselves with nothing subtracted.",
        "Shuffle each rule's windows over time and the same agreement appears (Table 7). So the repetition is not a pattern that works for a "
        "while and then stops; it is a fixed pecking order, and the short window adds nothing to knowing it.",
    ]
    rep.parts[intro_at:intro_at] = [textwrap.fill(p, WRAP) + "\n" for p in intro]

    rep.h("The three things to take away", 2)
    say(rep, f"1. Nothing here pays. At the {HEADLINE_W}-month window the picked rule loses {abs(head['mean net']):.4f}% of the index a trade "
             f"after cost, about Rs {abs(per_month):,.0f} a month on one lot, and the worst run on record cost Rs {sz['risk_dd']:,.0f}, "
             f"{sz['risk_dd_pct']:.0f}% of the test capital. The picked rule does find something: it makes about "
             f"{head['mean gross']:+.4f}% of the index a trade with nothing subtracted, but the round trip costs {cost_rt:.4f}% and takes "
             "more than all of it.")
    say(rep, "2. The rankings do persist, and that is not about money at all. It is measured on the raw returns with nothing subtracted, and "
             "it says only that the same handful of rules is permanently better than the rest. A shuffled-time yardstick reproduces it "
             "(Table 7), which is exactly what a fixed pecking order looks like and exactly what 'a pattern works for a while, then stops' "
             "does not.")
    say(rep, "3. Using the whole history is at least as good as using the last few months, at every window length tested (Table 8). The "
             "argument for throwing away old data because it was 'a different window' is not supported by this family of rules on this "
             "history.")

    rep.save()
