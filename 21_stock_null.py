"""
Step 21 - the stock personality screen, part 2: the nulls (TRAIN 2010-01-01 to 2021-12-31 only).

ROADMAP ROW 21, AS REGISTERED (printed in the report as written; see ROW21 below)

THE RULE (expands row 21; fixed in this header before the null was run)
    data       row 20's TRAIN panel, rebuilt by 20_stock_screen.build_panel() (loaded read-only through importlib), so the
               real metrics and every null metric come from one function, 20_stock_screen.panel_metrics. The real values
               are checked against results/20_personality_train.csv before anything else. Nothing after 2021 is read.
    metrics    eight: ac1, vr5, vr20 and hurst (each measured on close-to-close AND on open-to-open returns),
               ac1_session, ac1_gap, ac1_resid_gap and gapfill.
    null A (GRADED)  the joint date permutation: 300 repetitions; each draws ONE random ordering of the 2,978 TRAIN
               dates and applies it to every stock's return rows at once (close-to-close, open-to-open, session, gap and
               residual gap together). Each day's cross-section, the market's shared move, stays intact; every stock's
               memory is destroyed.
    null B (shown beside)  the same with 20-day blocks: the dates are cut into consecutive 20-day blocks (the last one
               18 days) and the block order is permuted jointly. It keeps 19 of every 20 neighbouring-day pairs, so by
               construction it cannot test 1-day or 5-day memory: for those metrics its bar sits near the real value. It
               is read for vr20 and hurst; the verdict uses null A.
    gap-fill null  within each stock, the eligible big-gap days' up and down excursions from the open are re-paired
               with their gaps by one random permutation per repetition (300). All three are first divided by that
               day's trailing 20-day gap spread, so a big gap is not paired with a calm day's excursion purely through
               volatility clustering. The same draws serve null A and null B.
    seed       7: numpy default_rng(7) spawns three independent streams, for null A, null B and the gap-fill null.
    z          ac1, vr5, vr20 and the three single-series autocorrelations: row 20's robust z. hurst: (H - mean) / sd
               of that stock's 300 null-A values, the same standardisation applied to the real value and to every null
               draw (null B's too). gapfill: -(rate - mean) / sd of that stock's 300 shuffles; the minus puts reversion
               (a fill rate above chance) on the negative side, like every other metric.
    score      single-series metrics: the z. Dual metrics: if the close-to-close and open-to-open z agree in sign, that
               sign times the smaller of the two sizes; otherwise 0 (the metric does not count).
    per-metric bar  the 95th percentile over the 300 repetitions of the largest |score| across all stocks.
    composite  for each stock, the metrics whose |score| is above their bar; if all point the same way (all negative =
               reversion, all positive = trend) the composite is how many there are; if they point both ways it is 0
               and the stock is flagged 'mixed'. One function scores the real data and every repetition.
    composite bar  the 95th percentile (numpy method 'higher', an observed value, since composites are whole numbers)
               of the best composite across stocks on each repetition. A stock has a personality only if its composite
               is ABOVE that bar under null A. Its p-value is the share of repetitions whose best composite reaches it.
    recorded   per repetition: the largest |score| per metric (and the largest |z| of each single version), the best
               composite, and how many stocks beat the composite bar; per stock: every z and score, its composite,
               direction and strongest metric. Written to results/21_null.json.

DIAGNOSTICS ADDED AFTER THE RUN (not graded; nothing here feeds row 22's selection; the graded numbers above are
reproduced exactly, checked against the first saved file before it is overwritten)
    Why: the registered gap-fill null passed 155 of 165 stocks. Re-pairing a gap with ANOTHER day's range breaks the
    same-day link between the size of a gap and the size of that day's range (news days have both), so it rewards
    every stock, whether or not its gaps reverse.
    D1 reflection check, per stock: F = share of eligible gaps whose day reached yesterday's close; E = share whose day
               travelled the same distance further away from it. Keeping each day's own range and flipping only its
               direction at random gives chance = (F + E) / 2, so z = n (F - E) / sqrt(sum of (fill_i - ext_i)^2),
               negative = reversion.
    D2 the composite without gap-fill: the same null-A draws and the same seven per-metric bars; the composite bar
               recomputed from them.
    D3 the composite with the reflection null in gap-fill's slot: 300 reflection draws per stock (a fourth stream
               from seed 7), standardised like the shuffle, its own bar, the composite bar recomputed.

Run:
  .venv/bin/python 21_stock_null.py          (prints)
  .venv/bin/python 21_stock_null.py --save   (also writes results/21_null.json)
  flags: --reps N (default 300; any other value is a timing run and refuses --save)
"""
import argparse
import importlib.util
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
OUT_JSON = RESULTS / "21_null.json"
REPS, BLOCK, SEED, QUANT = 300, 20, 7, 0.95

ROW21 = ("| 21 | STOCK PERSONALITY SCREEN, part 2: the nulls | time-series metrics: 300 repetitions, each ONE permutation of the "
         "date index applied to every stock jointly, which keeps the shared market structure and destroys each stock's memory, "
         "plus a 20-day block version; GAP-FILL gets its own null, shuffling the pairing of each stock's gaps with its session "
         "paths within that stock, because a joint date permutation keeps each day intact and cannot test it. On every "
         "repetition record the best single metric and the best composite across all stocks; the 95th percentile is the bar | "
         "row 20's TRAIN arrays only | TRAIN only | none | a stock has a personality only if its composite beats the null's "
         "95th percentile of the best composite | not run | PROPOSED |")

DUAL = ("ac1", "vr5", "vr20", "hurst")
SINGLE = ("ac1_session", "ac1_gap", "ac1_resid_gap", "gapfill")
METRICS = DUAL + SINGLE
RAW_KEYS = ("ac1_cc_z", "ac1_oo_z", "vr5_cc_z", "vr5_oo_z", "vr20_cc_z", "vr20_oo_z", "hurst_cc", "hurst_oo",
            "ac1_session_z", "ac1_gap_z", "ac1_resid_gap_z")


def load20():
    spec = importlib.util.spec_from_file_location("s20", ROOT / "20_stock_screen.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def dual(zc, zo):
    """Counts only when the two versions agree in sign; then the weaker of the two."""
    zc, zo = np.asarray(zc, float), np.asarray(zo, float)
    agree = (np.sign(zc) == np.sign(zo)) & (zc != 0)
    return np.where(agree, np.sign(zc) * np.minimum(np.abs(zc), np.abs(zo)), 0.0)


def composite(scores, bars):
    """scores (..., 8), bars (8,) -> composite, direction (-1 reversion, +1 trend, 0 none or mixed), mixed flag."""
    beyond = np.abs(scores) > bars
    n_rev = (beyond & (scores < 0)).sum(-1)
    n_tr = (beyond & (scores > 0)).sum(-1)
    mixed = (n_rev > 0) & (n_tr > 0)
    comp = np.where(mixed, 0, n_rev + n_tr)
    direction = np.where(comp == 0, 0, np.where(n_rev > 0, -1, 1))
    return comp, direction, mixed


def block_order(rng, T, block=BLOCK):
    starts = np.arange(0, T, block)
    return np.concatenate([np.arange(s, min(s + block, T)) for s in starts[rng.permutation(len(starts))]])


def run_null(m20, P, N, reps, order_fn, label):
    raw = {k: np.empty((reps, N)) for k in RAW_KEYS}
    t0 = time.time()
    for r in range(reps):
        rows = m20.panel_metrics(P, N, order_fn())
        for k in RAW_KEYS:
            raw[k][r] = [row[k] for row in rows]
        if r == 0:
            print(f"[{label}] first repetition {time.time() - t0:.2f} s; {reps} repetitions expected in about "
                  f"{(time.time() - t0) * reps / 60:.1f} min")
    print(f"[{label}] {reps} repetitions in {time.time() - t0:.1f} s")
    return raw


def assemble(raw, hmu, hsd, gz):
    """Scores (..., N, 8) from raw z's, the Hurst standardisation and the gap-fill z."""
    hz_cc = (raw["hurst_cc"] - hmu["cc"]) / hsd["cc"]
    hz_oo = (raw["hurst_oo"] - hmu["oo"]) / hsd["oo"]
    cols = [dual(raw["ac1_cc_z"], raw["ac1_oo_z"]), dual(raw["vr5_cc_z"], raw["vr5_oo_z"]),
            dual(raw["vr20_cc_z"], raw["vr20_oo_z"]), dual(hz_cc, hz_oo),
            raw["ac1_session_z"], raw["ac1_gap_z"], raw["ac1_resid_gap_z"], gz]
    return np.stack([np.broadcast_to(c, np.shape(cols[0])) for c in cols], axis=-1), hz_cc, hz_oo


def summarise(scores_null, scores_real, raw_null, reps):
    """Bars, composites and the per-repetition record for one null."""
    max_abs = np.abs(scores_null).max(axis=1)                      # (reps, 8)
    bars = np.quantile(max_abs, QUANT, axis=0)
    comp_null, _, _ = composite(scores_null, bars)
    best = comp_null.max(axis=1)
    comp_bar = int(np.quantile(best, QUANT, method="higher"))
    comp_real, dir_real, mixed_real = composite(scores_real, bars)
    pval = np.array([(1 + (best >= c).sum()) / (1 + reps) if c > 0 else 1.0 for c in comp_real])
    single_max = {k: np.abs(raw_null[k]).max(axis=1) for k in RAW_KEYS if k.endswith("_z")}
    return {"bars": dict(zip(METRICS, bars.tolist())), "composite_bar": comp_bar,
            "max_abs_score_per_rep": {m: max_abs[:, i].round(4).tolist() for i, m in enumerate(METRICS)},
            "max_abs_single_version_z_per_rep": {k: v.round(4).tolist() for k, v in single_max.items()},
            "bars_single_version_z": {k: float(np.quantile(v, QUANT)) for k, v in single_max.items()},
            "best_composite_per_rep": best.tolist(),
            "stocks_beating_composite_bar_per_rep": (comp_null > comp_bar).sum(axis=1).tolist(),
            "share_of_reps_best_composite_at_least": {str(k): float((best >= k).mean()) for k in range(1, 6)},
            "_comp_real": comp_real, "_dir_real": dir_real, "_mixed_real": mixed_real, "_p": pval, "_bars": bars}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--reps", type=int, default=REPS)
    args = ap.parse_args()
    if args.save and args.reps != REPS:
        raise SystemExit(f"--save needs the registered {REPS} repetitions")
    t0 = time.time()
    m20 = load20()
    print(f"[row 21] registered text {m20.registered_row_check(ROW21, 21)}")
    B = m20.build_panel()
    P, kept, N = B["P"], B["kept"], len(B["kept"])
    T = len(B["cal"])

    # the real metrics, from the same function, checked against row 20's saved table
    real = pd.DataFrame(m20.panel_metrics(P, N), index=kept)
    saved = pd.read_csv(ROOT / "results" / "20_personality_train.csv").set_index("symbol").loc[kept]
    for k in RAW_KEYS:
        assert np.allclose(real[k].to_numpy(), saved[k].to_numpy(), rtol=1e-4, atol=1e-6), f"{k} differs from row 20's file"
    print(f"[check] real metrics for {N} stocks match results/20_personality_train.csv")

    rngA, rngB, rngG, rngR = np.random.default_rng(SEED).spawn(4)    # the first three are the registered streams
    rawA = run_null(m20, P, N, args.reps, lambda: rngA.permutation(T), "null A, joint permutation")
    rawB = run_null(m20, P, N, args.reps, lambda: block_order(rngB, T), "null B, 20-day blocks")

    # gap-fill: its own null, within each stock
    fill_real, fill_null, n_elig = np.empty(N), np.empty((args.reps, N)), np.empty(N, int)
    ext_real, refl_z, refl_null = np.empty(N), np.empty(N), np.empty((args.reps, N))
    for j in range(N):
        g, u, d = m20.gapfill_inputs(P["gap"][:, j], P["up"][:, j], P["dn"][:, j])
        n_elig[j], fill_real[j] = len(g), m20.fill_rate(g, u, d)
        for r in range(args.reps):
            p = rngG.permutation(len(g))
            fill_null[r, j] = m20.fill_rate(g, u[p], d[p])
        # D1 and D3 (added after the run): the reflection check
        fi = np.where(g > 0, d <= -g + 1e-12, u >= -g - 1e-12).astype(float)
        ei = np.where(g > 0, u >= g - 1e-12, d <= -g + 1e-12).astype(float)
        ext_real[j] = ei.mean()
        q = ((fi - ei) ** 2).sum()
        refl_z[j] = -(len(g) * (fi.mean() - ei.mean()) / np.sqrt(q)) if q > 0 else 0.0
        for r in range(args.reps):
            flip = rngR.random(len(g)) < 0.5
            refl_null[r, j] = np.where(flip, ei, fi).mean()
    assert np.allclose(fill_real, saved["gapfill_rate"].to_numpy(), rtol=1e-4), "gap-fill differs from row 20's file"
    fmu, fsd = fill_null.mean(axis=0), fill_null.std(axis=0, ddof=1)
    gz_real, gz_null = -(fill_real - fmu) / fsd, -(fill_null - fmu) / fsd

    hmu = {t: rawA[f"hurst_{t}"].mean(axis=0) for t in ("cc", "oo")}
    hsd = {t: rawA[f"hurst_{t}"].std(axis=0, ddof=1) for t in ("cc", "oo")}
    realraw = {k: real[k].to_numpy() for k in RAW_KEYS}
    S_real, hz_cc_real, hz_oo_real = assemble(realraw, hmu, hsd, gz_real)
    S_A, _, _ = assemble(rawA, hmu, hsd, gz_null)
    S_B, _, _ = assemble(rawB, hmu, hsd, gz_null)
    A = summarise(S_A, S_real, rawA, args.reps)
    Bn = summarise(S_B, S_real, rawB, args.reps)

    # ---- diagnostics added after the run (not graded; nothing here feeds row 22's selection)
    b7 = A["_bars"][:7]
    c7_null, _, _ = composite(S_A[..., :7], b7)
    best7 = c7_null.max(axis=1)
    bar7 = int(np.quantile(best7, QUANT, method="higher"))
    c7_real, d7_real, m7_real = composite(S_real[:, :7], b7)
    rmu, rsd = refl_null.mean(axis=0), refl_null.std(axis=0, ddof=1)
    SR_A, SR_real = S_A.copy(), S_real.copy()
    SR_A[..., 7], SR_real[:, 7] = -(refl_null - rmu) / rsd, -(fill_real - rmu) / rsd
    barsR = np.quantile(np.abs(SR_A).max(axis=1), QUANT, axis=0)
    cR_null, _, _ = composite(SR_A, barsR)
    bestR = cR_null.max(axis=1)
    barR = int(np.quantile(bestR, QUANT, method="higher"))
    cR_real, dR_real, mR_real = composite(SR_real, barsR)
    diag = {"note": "added after the run, not graded; nothing here feeds row 22's selection",
            "D1_reflection_check": {"stocks": N, "stocks_fill_above_extension": int((fill_real > ext_real).sum()),
                                    "median_fill": float(np.median(fill_real)), "median_extension": float(np.median(ext_real)),
                                    "median_shuffle_null_mean": float(np.median(fmu)),
                                    "median_reflection_chance": float(np.median((fill_real + ext_real) / 2)),
                                    "stocks_registered_gapfill_beyond_bar": int((np.abs(S_real[:, 7]) > A["_bars"][7]).sum()),
                                    "stocks_reflection_beyond_its_bar_reversion": int(((SR_real[:, 7] < 0) & (np.abs(SR_real[:, 7]) > barsR[7])).sum()),
                                    "stocks_reflection_beyond_its_bar_trend": int(((SR_real[:, 7] > 0) & (np.abs(SR_real[:, 7]) > barsR[7])).sum()),
                                    "reflection_gapfill_bar": float(barsR[7])},
            "D2_without_gapfill": {"composite_bar": bar7, "best_composite_share_at_least": {str(k): float((best7 >= k).mean()) for k in range(1, 5)},
                                   "stocks_beating": [s for j, s in enumerate(kept) if c7_real[j] > bar7],
                                   "composite_counts": {str(k): int(v) for k, v in zip(*np.unique(c7_real, return_counts=True))},
                                   "mixed": int(m7_real.sum())},
            "D3_reflection_null_for_gapfill": {"composite_bar": barR, "bars": dict(zip(METRICS, barsR.tolist())),
                                               "best_composite_share_at_least": {str(k): float((bestR >= k).mean()) for k in range(1, 5)},
                                               "stocks_beating": [s for j, s in enumerate(kept) if cR_real[j] > barR],
                                               "composite_counts": {str(k): int(v) for k, v in zip(*np.unique(cR_real, return_counts=True))},
                                               "mixed": int(mR_real.sum())}}

    margin = np.abs(S_real) - A["_bars"]
    strongest = margin.argmax(axis=1)
    per_stock = []
    for j, s in enumerate(kept):
        i = strongest[j]
        rec = {"symbol": s, "eod2_file": saved.loc[s, "eod2_file"],
               "composite": int(A["_comp_real"][j]), "direction": int(A["_dir_real"][j]),
               "mixed": bool(A["_mixed_real"][j]), "p_value": float(A["_p"][j]),
               "beats_composite_bar": bool(A["_comp_real"][j] > A["composite_bar"]),
               "composite_block_null": int(Bn["_comp_real"][j]),
               "beats_composite_bar_block_null": bool(Bn["_comp_real"][j] > Bn["composite_bar"]),
               "strongest_metric": METRICS[i], "strongest_score": float(S_real[j, i]),
               "strongest_margin_over_bar": float(margin[j, i]),
               "metrics_beyond_bar": [m for k, m in enumerate(METRICS) if abs(S_real[j, k]) > A["_bars"][k]],
               "gapfill_eligible_days": int(n_elig[j]), "gapfill_rate": float(fill_real[j]),
               "gapfill_null_mean": float(fmu[j]), "gapfill_null_sd": float(fsd[j]),
               "hurst_null_mean_cc": float(hmu["cc"][j]), "hurst_null_sd_cc": float(hsd["cc"][j]),
               "hurst_null_mean_oo": float(hmu["oo"][j]), "hurst_null_sd_oo": float(hsd["oo"][j]),
               "hurst_cc_z": float(hz_cc_real[j]), "hurst_oo_z": float(hz_oo_real[j]),
               "diag_gap_extension_rate": float(ext_real[j]), "diag_reflection_z": float(refl_z[j]),
               "diag_composite_without_gapfill": int(c7_real[j]), "diag_direction_without_gapfill": int(d7_real[j]),
               "diag_mixed_without_gapfill": bool(m7_real[j]),
               "diag_beats_bar_without_gapfill": bool(c7_real[j] > bar7),
               "diag_composite_reflection_gapfill": int(cR_real[j]), "diag_direction_reflection_gapfill": int(dR_real[j]),
               "diag_beats_bar_reflection_gapfill": bool(cR_real[j] > barR)}
        for k, m in enumerate(METRICS):
            rec[f"score_{m}"] = float(S_real[j, k])
        for k in RAW_KEYS:
            if k.endswith("_z"):
                rec[k] = float(realraw[k][j])
        per_stock.append({k: (round(v, 6) if isinstance(v, float) else v) for k, v in rec.items()})

    beat_A = [r["symbol"] for r in per_stock if r["beats_composite_bar"]]
    beat_B = [r["symbol"] for r in per_stock if r["beats_composite_bar_block_null"]]
    print("\nper-metric bars (95th percentile of the largest |score| across stocks):")
    print(pd.DataFrame({"null A (graded)": A["bars"], "null B (20-day blocks)": Bn["bars"],
                        "largest real |score|": dict(zip(METRICS, np.abs(S_real).max(axis=0)))}).round(3).to_string())
    print(f"composite bar: null A {A['composite_bar']}, null B {Bn['composite_bar']}; "
          f"share of null-A repetitions with a best composite >= 1/2/3: "
          f"{A['share_of_reps_best_composite_at_least']['1']:.3f}/{A['share_of_reps_best_composite_at_least']['2']:.3f}/"
          f"{A['share_of_reps_best_composite_at_least']['3']:.3f}")
    ps = pd.DataFrame(per_stock).set_index("symbol")
    print(f"real composites (null A bars): {ps['composite'].value_counts().sort_index().to_dict()}; mixed {int(ps['mixed'].sum())}")
    print(f"stocks beating the composite bar: null A {len(beat_A)} {beat_A}; null B {len(beat_B)} {beat_B}")
    print(ps.sort_values(["composite", "strongest_margin_over_bar"], ascending=False)
          [["composite", "direction", "mixed", "metrics_beyond_bar", "strongest_metric", "strongest_score",
            "strongest_margin_over_bar", "p_value"]].head(12).to_string())
    if "HDFCBANK" in ps.index:
        print(ps.loc["HDFCBANK", [f"score_{m}" for m in METRICS] + ["composite", "strongest_metric"]].to_string())
    print("\nDIAGNOSTICS ADDED AFTER THE RUN (not graded):")
    print(json.dumps(diag, indent=1))

    if args.save:
        clean = lambda d: {k: v for k, v in d.items() if not k.startswith("_")}
        if OUT_JSON.exists():                      # the graded numbers must be exactly those of the first saved run
            old = json.loads(OUT_JSON.read_text())
            same = (old["null_A_joint_permutation"]["bars"] == A["bars"]
                    and old["null_A_joint_permutation"]["composite_bar"] == A["composite_bar"]
                    and old["null_B_block_20_days"]["bars"] == Bn["bars"]
                    and old["result"]["stocks_beating_composite_bar"] == beat_A
                    and [(r["symbol"], r["composite"], r["strongest_metric"]) for r in old["per_stock"]]
                    == [(r["symbol"], r["composite"], r["strongest_metric"]) for r in per_stock])
            if not same:
                raise SystemExit("graded numbers differ from the saved results/21_null.json; not overwritten")
            print("[check] graded numbers identical to the saved results/21_null.json")
        out = {"row": 21, "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "registered_text": ROW21,
               "registered_text_check": m20.registered_row_check(ROW21, 21),
               "train": [m20.TRAIN_START, m20.CUT], "trading_days": T, "stocks": N, "repetitions": args.reps,
               "block_days": BLOCK, "seed": SEED, "quantile": QUANT, "metrics": list(METRICS),
               "dual_metrics": list(DUAL), "sign_convention": "negative = reversion, positive = trend",
               "null_A_joint_permutation": clean(A), "null_B_block_20_days": clean(Bn),
               "result": {"stocks_beating_composite_bar": beat_A, "count": len(beat_A),
                          "stocks_beating_composite_bar_block_null": beat_B, "count_block_null": len(beat_B)},
               "diagnostics_added_after_the_run": diag,
               "per_stock": per_stock, "runtime_s": round(time.time() - t0, 1)}
        RESULTS.mkdir(exist_ok=True)
        OUT_JSON.write_text(json.dumps(out, indent=1))
        print(f"[saved] {OUT_JSON.relative_to(ROOT)}")
    print(f"[done] {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
