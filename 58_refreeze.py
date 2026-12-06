"""
Step 58 - the stock personality screen, two amended freezes on TRAIN only (2010-01-01 to 2021-12-31):
FREEZE B (roadmap row 58, the corrected gap-fill null) and FREEZE C (roadmap row 59, the residual-gap trend).

ROADMAP ROWS 58 AND 59, AS REGISTERED 2026-10-01 BEFORE ANY HOLDOUT WAS READ (printed in the report as written; see ROW58,
ROW59 below; the script checks its copies against research/roadmap.md)

THE RULE (expands rows 58 and 59; fixed in this header before either freeze was run)
    data       row 20's TRAIN panel, rebuilt by 20_stock_screen.build_panel() loaded read-only through importlib: the same
               165 stocks and the same loaders, which stop reading each file at the first line dated after 2021-12-31 and
               assert it. This script asserts again that the calendar ends on or before 2021-12-31, and refuses to start if
               data/fo_stocks_2021-12-31.csv is missing (build_panel would otherwise fetch it from NSE). Nothing is
               downloaded. No file written by the holdout stages (results/23_*, results/25_*, stock_spread_log.csv,
               stock_forward_ledger.csv) is opened: read_text() refuses those names.
    FREEZE B, row 58: row 21's procedure with ONE change
      same     the eight metrics from 20_stock_screen.panel_metrics; null A = 300 joint date permutations and null B = the
               20-day block version, from streams 0 and 1 of numpy default_rng(7).spawn(4), run by 21_stock_null.run_null;
               the Hurst standardisation, the close-to-close / open-to-open agreement rule (21_stock_null.dual), the
               per-metric bars (95th percentile of the largest |score| across stocks), the composite and its
               sign-consistency rule (21_stock_null.composite), the composite bar (95th percentile, method 'higher', of
               the best composite per repetition) and the p-value, all through 21_stock_null.assemble and summarise.
      changed  the gap-fill null, replaced by stage one's diagnostic D3 (21_stock_null.py, the reflection lines in main()),
               reused as written, because it is a block inside main() and not a function: each eligible big-gap day keeps
               its own up and down excursions from the open; on each of 300 repetitions each day's path is reflected about
               the open with probability one half, so a fill becomes an extension of the same size and an extension a
               fill. The flips come from stream 3 of default_rng(7).spawn(4), the stream D3 used, so the corrected
               numbers reproduce D3's published ones exactly. gap-fill z = -(fill rate - mean) / sd of that stock's 300
               reflection draws (negative = its gaps come back more often than chance = reversion).
      checks   before anything is frozen: the seven time-series bars, the Hurst null means and sds and every registered
               composite are reproduced from results/21_null.json (the registered shuffle null is re-run on stream 2 for
               this check only), and the corrected bars, composites and list of stocks beating the bar equal D3's.
      selection  as row 22 (22_freeze_rules.py): composite highest first, ties by the largest |score| - bar (rounded to 6
               decimals as stage one's file held it), stable sort in row 20's stock order; the top five whether or not
               they clear; each gets ONE rule from row 22's fixed table, 22_freeze_rules.rule_spec, by its strongest
               metric (largest |score| - bar), direction from that score's sign.
      stability (not graded)  the corrected null re-drawn from stream 2 instead of 3; the five it picks are recorded.
    FREEZE C, row 59
      metric   the residual gap r_t = ln(open_t / close_t-1) - beta x ln(NIFTYopen_t / NIFTYclose_t-1), beta = the
               least-squares slope, with an intercept, of the stock's log gap on NIFTY's log gap over every TRAIN day on
               which both exist (20_stock_screen.gap_beta); its lag-1 autocorrelation with row 20's
               heteroskedasticity-robust z. A gap has one definition only, the open against the previous close, so row
               59's 'BOTH close-to-close and open-to-open definitions where applicable' does not apply to it.
      bar      row 21's null-A bar for this metric (95th percentile over 300 joint permutations of the largest |z| across
               the 165 stocks), reproduced here; it does not depend on the gap-fill null.
      selection  the five with the largest z - bar among stocks whose z is above the bar (positive = trend). The ranking
               is on the z scale because the bar is a z bar and stage one's margins are in z; ranking the same stocks by
               the raw autocorrelation is the other reading of 'largest positive autocorrelation', and the five it would
               give are recorded in the file, not used.
      rule     row 22's fixed table, residual gap, trend: at today's official close go WITH the sign of today's residual
               gap (long above 0, short below 0, no trade at exactly 0 or when a price is missing); exit at the next
               official open; stock futures; unhedged is the rule, the NIFTY-hedged version (short beta x the position's
               value in NIFTY futures over the same close-to-open, long if the stock leg is short) the second column.
               beta is frozen to 6 decimals and the TRAIN numbers are computed with that frozen value.
    TRAIN numbers  22_freeze_rules.rule_trades and train_numbers, after costs.py: futures 0.0568% of value a round trip
               (the hedged column pays it on 1 + beta), cash intraday 0.0352%. In-sample, so flattering; given so the
               holdout can reproduce them before it reads 2022.
    FREEZE files  results/22b_frozen_rules.json and results/22c_frozen_rules.json, laid out as results/22_frozen_rules.json;
               SHA-256 of the 'rules' list by 22_freeze_rules.rules_sha256; 22_freeze_rules.verify is called after each
               write. Re-runs keep the original timestamp when the rules hash the same, and refuse when they differ
               (flag --force). No lot-size file is fetched: sizing uses the 2021-12-31 F&O bhavcopy already on disk.
    REPORT     results/58_refreeze.md, written from the frozen files.

Run:
  .venv/bin/python 58_refreeze.py           (prints both selections)
  .venv/bin/python 58_refreeze.py --save    (freezes B and C, then writes the report)
  flags: --reps N (default 300; any other value is a timing run and refuses --save); --force (re-freeze)
"""
import argparse
import importlib.util
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True        # this step creates only its four registered files, not even bytecode caches

import numpy as np                    # noqa: E402
import pandas as pd                   # noqa: E402

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from mclib import CAPITAL, MARGIN_PCT, check_markdown, of   # noqa: E402

RESULTS = ROOT / "results"
NULL_JSON = RESULTS / "21_null.json"
TRAIN_CSV = RESULTS / "20_personality_train.csv"
A_JSON = RESULTS / "22_frozen_rules.json"
OUT_B = RESULTS / "22b_frozen_rules.json"
OUT_C = RESULTS / "22c_frozen_rules.json"
REPORT = RESULTS / "58_refreeze.md"
TOP = 5
FOCUS = "HDFCBANK"
REFLECTION_STREAM = 3     # default_rng(7).spawn(4)[3]: the stream stage one's diagnostic D3 drew its flips from
STABILITY_STREAM = 2      # the registered gap-fill stream, used for the not-graded stability check only
CASH_POSITION = CAPITAL / TOP

ROW58 = ("| 58 | STOCK SCREEN, FREEZE B: the corrected gap-fill null (AMENDMENT registered 2026-10-01 after TRAIN exposed "
         "the defect, before any holdout was read) | re-run row 21 with the gap-fill null replaced by one that keeps each "
         "day's own range and randomises only its direction; everything else unchanged; take the top five by composite and "
         "attach rules by row 22's fixed table; hash and timestamp to results/22b_frozen_rules.json | row 20's TRAIN arrays "
         "only, hard-clipped at 2021-12-31; the agent may not read anything row 23 writes | TRAIN only; graded by stage 2b "
         "on the same holdout as freeze A | as row 23 | as row 23, but with THREE freezes and up to fifteen rules on one "
         "holdout the family bar for any claimed pass is t above about 2.9, not 2.6 | not run | PROPOSED |")
ROW59 = ("| 59 | STOCK SCREEN, FREEZE C: the residual-gap trend (AMENDMENT registered 2026-10-01 from row 21's TRAIN results, "
         "before any holdout was read) | the five stocks whose residual gap, their own overnight move with beta times "
         "NIFTY's removed, has the largest positive lag-1 autocorrelation beyond its null bar on BOTH close-to-close and "
         "open-to-open definitions where applicable; rule from row 22's fixed table: at the close go in the direction of "
         "today's residual gap, exit at the next open, stock futures, unhedged as primary and NIFTY-hedged as a second "
         "column; hash and timestamp to results/22c_frozen_rules.json | as row 58 | as row 58 | stock futures from "
         "costs.py | as row 58 | not run | PROPOSED |")

FORBIDDEN_NAMES = ("stock_spread_log.csv", "stock_forward_ledger.csv")


def read_text(p: Path) -> str:
    """Every file this step reads goes through here; the holdout stages' files are refused by name."""
    n = Path(p).name
    if n.startswith(("23_", "25_")) or n in FORBIDDEN_NAMES:
        raise SystemExit(f"refusing to open {n}: it belongs to the holdout stages, which this step may not read")
    return Path(p).read_text()


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ----------------------------------------------------------------------------- the gap-fill draws
def gapfill_draws(m20, P, N, reps, rng_shuffle, rng_reflect):
    """Per stock: the real fill and extension rates, the registered shuffle null (if a generator is given) and the
    corrected reflection null. The reflection lines are stage one's D3 from 21_stock_null.py, as written there."""
    fill, ext, n_elig = np.empty(N), np.empty(N), np.empty(N, int)
    shuf = np.empty((reps, N)) if rng_shuffle is not None else None
    refl = np.empty((reps, N))
    for j in range(N):
        g, u, d = m20.gapfill_inputs(P["gap"][:, j], P["up"][:, j], P["dn"][:, j])
        n_elig[j], fill[j] = len(g), m20.fill_rate(g, u, d)
        if rng_shuffle is not None:
            for r in range(reps):
                p = rng_shuffle.permutation(len(g))
                shuf[r, j] = m20.fill_rate(g, u[p], d[p])
        fi = np.where(g > 0, d <= -g + 1e-12, u >= -g - 1e-12).astype(float)     # reached yesterday's close
        ei = np.where(g > 0, u >= g - 1e-12, d <= -g + 1e-12).astype(float)      # went as far the other way
        ext[j] = ei.mean()
        for r in range(reps):
            flip = rng_reflect.random(len(g)) < 0.5
            refl[r, j] = np.where(flip, ei, fi).mean()
    return fill, ext, n_elig, shuf, refl


def standardise(fill, null):
    mu, sd = null.mean(axis=0), null.std(axis=0, ddof=1)
    return -(fill - mu) / sd, -(null - mu) / sd, mu, sd


def rank_composite(M, kept, S_real, A):
    """Row 22's ranking: composite highest first, ties by the largest |score| - bar (6 decimals, as stage one's file)."""
    bars = A["_bars"]
    margin = np.abs(S_real) - bars
    i = margin.argmax(axis=1)
    rows = np.arange(len(kept))
    df = pd.DataFrame({"symbol": kept, "composite": A["_comp_real"].astype(int), "direction": A["_dir_real"].astype(int),
                       "mixed": A["_mixed_real"].astype(bool), "p_value": np.round(A["_p"], 6),
                       "beats_composite_bar": A["_comp_real"] > A["composite_bar"],
                       "strongest_metric": [M[k] for k in i], "strongest_score": np.round(S_real[rows, i], 6),
                       "strongest_margin_over_bar": np.round(margin[rows, i], 6),
                       "metrics_beyond_bar": [[m for k, m in enumerate(M) if abs(S_real[j, k]) > bars[k]] for j in rows]})
    return df.sort_values(["composite", "strongest_margin_over_bar"], ascending=[False, False], kind="mergesort")


# ----------------------------------------------------------------------------- the five together (as row 22)
def together(daily_by_name: dict, cal, bets_year: float) -> dict:
    daily = pd.DataFrame(daily_by_name).reindex(cal).fillna(0.0)
    traded = pd.DataFrame({s: daily[s] != 0 for s in daily})
    corr = daily.corr().to_numpy()
    pooled = np.concatenate([daily.loc[traded[s], s].to_numpy() for s in daily])
    book = daily.mean(axis=1)
    n_any = max(int((traded.sum(axis=1) >= 1).sum()), 1)
    return {"bets_per_year_all_five": round(bets_year, 1),
            "edge_per_bet_pct": round(float(pooled.mean() * 100), 4),
            "spread_per_bet_pct": round(float(pooled.std(ddof=1) * 100), 4),
            "edge_over_spread": round(float(pooled.mean() / pooled.std(ddof=1)), 4),
            "law_sharpe_if_independent": round(float(pooled.mean() / pooled.std(ddof=1) * np.sqrt(bets_year)), 2),
            "realised_sharpe_equal_weight_book": round(float(book.mean() / book.std(ddof=1) * np.sqrt(250)), 2),
            "mean_pairwise_correlation_of_daily_pnl": round(float(corr[np.triu_indices(len(corr), 1)].mean()), 3),
            "days_two_or_more_trade_share_of_trade_days": round(float((traded.sum(axis=1) >= 2).sum() / n_any), 3),
            "note": "in-sample; bets on the same day move together, so the independent-bets figure is a ceiling"}


def sizing(m20, names, instrument):
    fo = pd.read_csv(m20.FO_CSV).set_index("symbol")
    per = []
    for s in names:
        cv = float(fo.loc[s, "value_per_contract_rs"])
        per.append({"symbol": s, "implied_lot_2021_12_31": int(fo.loc[s, "implied_lot"]),
                    "futures_close_2021_12_31": float(fo.loc[s, "near_close"]),
                    "contract_value_2021_12_31_rs": round(cv), "margin_at_13pct_of_2021_value_rs": round(cv * MARGIN_PCT / 100),
                    "cash_position_rs": CASH_POSITION})
    margins = sorted(p["margin_at_13pct_of_2021_value_rs"] for p in per)
    return {"source": "data/fo_stocks_2021-12-31.csv (the 2021-12-31 F&O bhavcopy stage one saved): lot = traded value / "
                      "contracts / near-month close",
            "lot_today": "not read: this stage may not download anything, and today's lot-size file is not on disk for "
                         "these names; the holdout or row 24 reads it",
            "instrument": instrument, "per_name": per,
            "futures_names_carried_at_once_one_lot_each": int((np.cumsum(margins) <= CAPITAL).sum()),
            "futures_margin_assumption": f"{MARGIN_PCT:.0f}% of contract value (mclib.MARGIN_PCT, a NIFTY figure; not a SPAN "
                                         "run; single-stock margins are set per stock and are likely higher)",
            "notional_of_one_lot_each_rs": round(sum(p["contract_value_2021_12_31_rs"] for p in per)),
            "cash_intraday_assumption": "no leverage: The test capital split Rs 2 lakh a name; cash has no lot"}


def native(o):
    """numpy scalars and arrays to plain Python, for json.dumps."""
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(f"not JSON serialisable: {type(o)}")


def plain(obj):
    """A JSON round trip, so the rules are hashed exactly as they will be read back from the file."""
    return json.loads(json.dumps(obj, default=native))


def write_frozen(m22, path: Path, doc: dict, force: bool) -> dict:
    """Hash first; keep the original timestamp when the rules are unchanged; refuse when they differ."""
    doc = plain(doc)
    assert m22.rules_sha256(doc["rules"]) == doc["rules_sha256"], "the rules changed between hashing and writing"
    if path.exists():
        old = json.loads(read_text(path))
        if old["rules_sha256"] != doc["rules_sha256"] and not force:
            raise SystemExit(f"{path.name} on disk hashes {old['rules_sha256']}, these rules hash {doc['rules_sha256']}; "
                             "refusing (use --force)")
        if old["rules_sha256"] == doc["rules_sha256"]:
            doc["frozen_at"] = old["frozen_at"]
            print(f"[freeze] {path.name}: rules unchanged; keeping the original freeze time {doc['frozen_at']}")
    path.write_text(json.dumps(doc, indent=1))
    m22.verify(path)
    print(f"[freeze] wrote {path.name} at {doc['frozen_at']}; hash {doc['rules_sha256']} verified")
    return doc


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--reps", type=int, default=300)
    ap.add_argument("--report", action="store_true", help="rewrite the report from the frozen files only")
    args = ap.parse_args()
    t0 = time.time()
    m20 = load("s20", "20_stock_screen.py")
    m21 = load("s21", "21_stock_null.py")
    m22 = load("s22", "22_freeze_rules.py")
    if args.save and args.reps != m21.REPS:
        raise SystemExit(f"--save needs the registered {m21.REPS} repetitions")
    if not m20.FO_CSV.exists():
        raise SystemExit(f"{m20.FO_CSV.name} is missing; this step may not download it")
    for t, n in ((ROW58, 58), (ROW59, 59)):
        print(f"[row {n}] registered text {m20.registered_row_check(t, n)}")
    if args.report:
        docB, docC = (m22.verify(p) for p in (OUT_B, OUT_C))
        write_report(m22, docB, docC, json.loads(read_text(A_JSON)), json.loads(read_text(NULL_JSON)))
        return
    M, reps = list(m21.METRICS), args.reps

    # ---- data: row 20's panel, hard-clipped
    B = m20.build_panel()
    cal, gn, P, kept = B["cal"], B["gn"], B["P"], B["kept"]
    N, T = len(kept), len(cal)
    assert cal.max() <= pd.Timestamp(m20.CUT) and cal.min() >= pd.Timestamp(m20.TRAIN_START), "calendar outside TRAIN"
    j21 = json.loads(read_text(NULL_JSON))
    t20 = pd.read_csv(TRAIN_CSV).set_index("symbol")
    frozenA = json.loads(read_text(A_JSON))
    m22.verify(A_JSON)
    assert kept == [r["symbol"] for r in j21["per_stock"]], "stock order differs from row 21's file"
    real = pd.DataFrame(m20.panel_metrics(P, N), index=kept)
    for k in m21.RAW_KEYS:
        assert np.allclose(real[k].to_numpy(), t20.loc[kept, k].to_numpy(), rtol=1e-4, atol=1e-6), f"{k} differs from row 20"
    print(f"[check] real metrics for {N} stocks match results/20_personality_train.csv")

    # ---- the nulls: row 21's streams
    rngA, rngB, rngG, rngR = np.random.default_rng(m21.SEED).spawn(4)
    rawA = m21.run_null(m20, P, N, reps, lambda: rngA.permutation(T), "null A, joint permutation")
    rawB = m21.run_null(m20, P, N, reps, lambda: m21.block_order(rngB, T), "null B, 20-day blocks")
    fill, ext, n_elig, shuf, refl = gapfill_draws(m20, P, N, reps, rngG, rngR)
    hmu = {t: rawA[f"hurst_{t}"].mean(axis=0) for t in ("cc", "oo")}
    hsd = {t: rawA[f"hurst_{t}"].std(axis=0, ddof=1) for t in ("cc", "oo")}
    realraw = {k: real[k].to_numpy() for k in m21.RAW_KEYS}
    gzR_real, gzR_null, rmu, rsd = standardise(fill, refl)      # corrected (freeze B)
    gzG_real, gzG_null, _, _ = standardise(fill, shuf)          # registered (reproduction check only)
    S_real, _, _ = m21.assemble(realraw, hmu, hsd, gzR_real)
    S_A, _, _ = m21.assemble(rawA, hmu, hsd, gzR_null)
    S_B, _, _ = m21.assemble(rawB, hmu, hsd, gzR_null)
    A = m21.summarise(S_A, S_real, rawA, reps)
    Bn = m21.summarise(S_B, S_real, rawB, reps)

    checks = {}
    if reps == m21.REPS:
        # the registered run, reproduced: proof that everything but the gap-fill null is unchanged
        S_real_g, _, _ = m21.assemble(realraw, hmu, hsd, gzG_real)
        S_A_g, _, _ = m21.assemble(rawA, hmu, hsd, gzG_null)
        S_B_g, _, _ = m21.assemble(rawB, hmu, hsd, gzG_null)
        Ag, Bg = m21.summarise(S_A_g, S_real_g, rawA, reps), m21.summarise(S_B_g, S_real_g, rawB, reps)
        regA, regB = j21["null_A_joint_permutation"], j21["null_B_block_20_days"]
        assert Ag["bars"] == regA["bars"] and Bg["bars"] == regB["bars"], "registered bars not reproduced"
        assert Ag["composite_bar"] == regA["composite_bar"] and Ag["best_composite_per_rep"] == regA["best_composite_per_rep"]
        rg = rank_composite(M, kept, S_real_g, Ag).set_index("symbol")
        ps21 = pd.DataFrame(j21["per_stock"]).set_index("symbol")
        assert (rg.loc[kept, "composite"].to_numpy() == ps21.loc[kept, "composite"].to_numpy()).all()
        assert (rg.loc[kept, "strongest_metric"].to_numpy() == ps21.loc[kept, "strongest_metric"].to_numpy()).all()
        assert [s for s in kept if rg.loc[s, "beats_composite_bar"]] == j21["result"]["stocks_beating_composite_bar"]
        for t in ("cc", "oo"):
            assert np.allclose(np.round(hmu[t], 6), ps21.loc[kept, f"hurst_null_mean_{t}"], atol=2e-6)
            assert np.allclose(np.round(hsd[t], 6), ps21.loc[kept, f"hurst_null_sd_{t}"], atol=2e-6)
        # the corrected null equals stage one's D3
        D3 = j21["diagnostics_added_after_the_run"]["D3_reflection_null_for_gapfill"]
        assert A["bars"] == D3["bars"] and A["composite_bar"] == D3["composite_bar"], "D3 bars not reproduced"
        beatB = [s for j, s in enumerate(kept) if A["_comp_real"][j] > A["composite_bar"]]
        assert beatB == D3["stocks_beating"], "D3's stocks beating the bar not reproduced"
        assert {str(k): int(v) for k, v in zip(*np.unique(A["_comp_real"], return_counts=True))} == D3["composite_counts"]
        assert all(A["share_of_reps_best_composite_at_least"][k] == D3["best_composite_share_at_least"][k] for k in "1234")
        assert (A["_comp_real"] == ps21.loc[kept, "diag_composite_reflection_gapfill"].to_numpy()).all()
        assert (A["_dir_real"] == ps21.loc[kept, "diag_direction_reflection_gapfill"].to_numpy()).all()
        checks = {"registered_run_reproduced": "null A and null B bars, the composite bar, the best composite on every "
                                               "repetition, every stock's composite and strongest metric, the 13 stocks "
                                               "beating the bar and the Hurst null means and sds equal results/21_null.json",
                  "corrected_null_equals_stage_one_D3": "bars, composite bar, composite counts, shares of repetitions, the 9 "
                                                        "stocks and every stock's composite and direction equal "
                                                        "results/21_null.json diagnostics D3"}
        print(f"[check] {checks}")
    else:
        beatB = [s for j, s in enumerate(kept) if A["_comp_real"][j] > A["composite_bar"]]

    # ---- FREEZE B selection
    rankedB = rank_composite(M, kept, S_real, A)
    topB = rankedB.head(TOP)
    print(f"\ncorrected null: composite bar {A['composite_bar']}, gap-fill bar {A['bars']['gapfill']:.4f}; {len(beatB)} stocks "
          f"beat it: {beatB}")
    print(rankedB.head(12).drop(columns=["metrics_beyond_bar"]).to_string(index=False))

    # stability (not graded): the reflection draws from the other stream
    rng_s = np.random.default_rng(m21.SEED).spawn(4)[STABILITY_STREAM]
    _, _, _, _, refl_s = gapfill_draws(m20, P, N, reps, None, rng_s)
    gz_s_real, gz_s_null, _, _ = standardise(fill, refl_s)
    S_real_s, _, _ = m21.assemble(realraw, hmu, hsd, gz_s_real)
    S_A_s, _, _ = m21.assemble(rawA, hmu, hsd, gz_s_null)
    A_s = m21.summarise(S_A_s, S_real_s, rawA, reps)
    rank_s = rank_composite(M, kept, S_real_s, A_s)
    stability = {"stream": f"default_rng(7).spawn(4)[{STABILITY_STREAM}] in place of [{REFLECTION_STREAM}]",
                 "gapfill_bar": round(A_s["bars"]["gapfill"], 4), "composite_bar": A_s["composite_bar"],
                 "stocks_beating": [s for j, s in enumerate(kept) if A_s["_comp_real"][j] > A_s["composite_bar"]],
                 "top_five": list(rank_s.head(TOP)["symbol"]),
                 "same_five_names": set(rank_s.head(TOP)["symbol"]) == set(topB["symbol"]),
                 "same_five_in_same_order": list(rank_s.head(TOP)["symbol"]) == list(topB["symbol"])}
    print(f"[stability, not graded] {stability}")

    # ---- FREEZE B rules and TRAIN numbers
    rulesA = {x["nse_symbol_on_2021_12_31"]: x for x in frozenA["rules"]}
    rankA = {x["nse_symbol_on_2021_12_31"]: x["rank"] for x in frozenA["rules"]}
    rulesB, trainB, dailyB = [], {}, {}
    for rank, r in enumerate(topB.itertuples(index=False), 1):
        s, metric = r.symbol, r.strongest_metric
        direction = "reversion" if r.strongest_score < 0 else "trend"
        row20 = t20.loc[s]
        beta = float(row20["beta_gap"])
        try:
            spec = m22.rule_spec(metric, direction, beta)
        except ValueError as e:        # gap-fill pointing to trend: row 22's fixed table has no rule for it
            raise SystemExit(f"{s}: strongest metric {metric} ({direction}) has no rule in row 22's fixed table ({e}); "
                             "not frozen")
        rulesB.append({"rank": rank, "nse_symbol_on_2021_12_31": s, "isin": row20["isin"], "eod2_file": row20["eod2_file"],
                       "chosen_by": {"strongest_metric": metric, "direction": direction},
                       "prices": m22.PRICES, **spec,
                       "skip": "no trade on a day any price the rule needs is missing; a name stops trading on the date its "
                               "futures stop (row 23, from the per-date symbol list)"})
        j = kept.index(s)
        tr = m22.rule_trades(m20, B, j, metric, direction, beta)
        years = (pd.Timestamp(row20["last_train_day"]) - pd.Timestamp(row20["first_train_day"])).days / 365.25
        k = {m: i for i, m in enumerate(M)}
        trainB[s] = {"composite": int(r.composite), "direction": int(r.direction), "p_value": float(r.p_value),
                     "beats_composite_bar": bool(r.beats_composite_bar), "metrics_beyond_bar": r.metrics_beyond_bar,
                     "strongest_metric": metric, "strongest_score": float(r.strongest_score),
                     "strongest_margin_over_bar": float(r.strongest_margin_over_bar),
                     "scores": {m: round(float(S_real[j, k[m]]), 6) for m in M}, "bars_null_A_corrected": A["bars"],
                     "raw": {c: (None if pd.isna(row20[c]) else float(row20[c])) for c in
                             ("ac1_cc", "ac1_oo", "vr5_cc", "vr5_oo", "vr20_cc", "vr20_oo", "hurst_cc", "hurst_oo",
                              "ac1_session", "ac1_gap", "ac1_resid_gap", "gapfill_rate", "beta_gap", "train_days")},
                     "gap_extension_rate": round(float(ext[j]), 6),
                     "gapfill_reflection_null_mean": round(float(rmu[j]), 6),
                     "gapfill_reflection_null_sd": round(float(rsd[j]), 6),
                     "gapfill_eligible_days": int(n_elig[j]),
                     "freeze_A_rank": rankA.get(s), "train_years": round(years, 2),
                     "rule_on_train_in_sample": m22.train_numbers(tr, years)}
        dailyB[s] = tr["net"]
        if s in rulesA:     # the same stock and rule as freeze A must give byte-identical rules and TRAIN numbers
            a = {kk: v for kk, v in rulesA[s].items() if kk != "rank"}
            b = plain({kk: v for kk, v in rulesB[-1].items() if kk != "rank"})
            assert m22.canonical(a) == m22.canonical(b), f"{s}: rule differs from freeze A's"
            assert (json.dumps(frozenA["train_numbers"][s]["rule_on_train_in_sample"], sort_keys=True)
                    == json.dumps(json.loads(json.dumps(trainB[s]["rule_on_train_in_sample"])), sort_keys=True)), \
                f"{s}: TRAIN numbers differ from freeze A's"
    rulesB = plain(rulesB)
    hB = m22.rules_sha256(rulesB)
    lawB = together(dailyB, cal, sum(v["rule_on_train_in_sample"]["trades_per_year"] for v in trainB.values()))

    # ---- FREEZE C selection
    barR = A["bars"]["ac1_resid_gap"]
    assert barR == j21["null_A_joint_permutation"]["bars"]["ac1_resid_gap"] or reps != m21.REPS
    zC = realraw["ac1_resid_gap_z"]
    dfC = pd.DataFrame({"symbol": kept, "z": np.round(zC, 6), "autocorrelation": np.round(real["ac1_resid_gap"].to_numpy(), 6),
                        "margin_over_bar": np.round(zC - barR, 6), "beta": [round(B["betas"][s], 6) for s in kept]})
    aboveC = dfC[dfC["z"] > barR]
    rankedC = aboveC.sort_values("margin_over_bar", ascending=False, kind="mergesort")
    topC = rankedC.head(TOP)
    altC = aboveC.sort_values("autocorrelation", ascending=False, kind="mergesort").head(TOP)
    assert len(topC) == TOP and (topC["z"] > barR).all()
    print(f"\nresidual gap: bar {barR:.4f}; {len(aboveC)} stocks above it on the trend side")
    print(rankedC.head(8).to_string(index=False))

    rulesC, trainC, dailyC, dailyCh = [], {}, {}, {}
    for rank, r in enumerate(topC.itertuples(index=False), 1):
        s = r.symbol
        row20 = t20.loc[s]
        j = kept.index(s)
        beta6 = round(float(B["betas"][s]), 6)
        gs = P["gap"][:, j]
        n_beta = int((np.isfinite(gs) & np.isfinite(gn)).sum())
        spec = m22.rule_spec("ac1_resid_gap", "trend", beta6)
        rulesC.append({"rank": rank, "nse_symbol_on_2021_12_31": s, "isin": row20["isin"], "eod2_file": row20["eod2_file"],
                       "chosen_by": {"metric": "ac1_resid_gap", "direction": "trend",
                                     "why": "row 59 selects on the residual gap alone, whatever the stock's strongest metric"},
                       "prices": m22.PRICES, **spec,
                       "parameters": {
                           "beta": beta6,
                           "beta_estimation": "least-squares slope, with an intercept, of the stock's daily log gap "
                                              "ln(open_t / close_t-1) on NIFTY 50's daily log gap ln(open_t / close_t-1), over "
                                              "every TRAIN day (2010-01-01 to 2021-12-31) on which both exist after row 20's "
                                              "hygiene: numpy.polyfit(nifty_gap, stock_gap, 1)[0] (gap_beta in "
                                              "20_stock_screen.py); estimated once on TRAIN, frozen to 6 decimals, never "
                                              "re-estimated",
                           "beta_days": n_beta,
                           "residual_gap": "ln(stock open_t / stock close_t-1) - beta x ln(NIFTY 50 open_t / NIFTY 50 "
                                           "close_t-1); the regression's intercept is NOT subtracted",
                           "signal_sign": "+1, go LONG, if the residual gap is above 0; -1, go SHORT, if it is below 0; "
                                          "exactly 0, or any of the four prices missing: no trade",
                           "flat_open_case": "a stock that opens exactly on its previous close has residual gap -beta x "
                                             "NIFTY's gap, so it is a SHORT after a NIFTY gap up and a LONG after a NIFTY gap "
                                             "down (TRAIN: a median 5.2% of days open exactly on the previous close)",
                           "known_at": "once the stock and NIFTY 50 have opened on day t (about 09:15); acted on at day "
                                       "t's close",
                           "stock_prices": "eod2 'Open' and 'Close' (cash market), used as the futures' prices in TRAIN",
                           "nifty_prices": "data/NIFTY 50_day.csv 'open' and 'close', NIFTY 50's official index values",
                           "position": "one position per signal day, opened at day t's close and closed at day t+1's "
                                       "open, so positions never overlap",
                           "both_definitions": "not applicable: a gap has one definition, the open against the previous "
                                               "close; there is no open-to-open gap"},
                       "skip": "no trade on a day any price the rule needs is missing (the stock's open and close, NIFTY's "
                               "open and previous close); a name stops trading on the date its futures stop (row 23, from "
                               "the per-date symbol list)"})
        # TRAIN numbers with the frozen 6-decimal beta, for the signal and for the hedge
        Pc = dict(P)
        Pc["resid"] = P["resid"].copy()
        Pc["resid"][:, j] = gs - beta6 * gn
        tr = m22.rule_trades(m20, {**B, "P": Pc}, j, "ac1_resid_gap", "trend", beta6)
        s6, sf = np.sign(Pc["resid"][:, j]), np.sign(P["resid"][:, j])
        sign_changes = int((np.isfinite(s6) & np.isfinite(sf) & (s6 != sf)).sum())
        years = (pd.Timestamp(row20["last_train_day"]) - pd.Timestamp(row20["first_train_day"])).days / 365.25
        tn = m22.train_numbers(tr, years)
        h = tr["net_hedged"].to_numpy()
        sig = np.sign(Pc["resid"][:-1, j])
        sig = sig[np.isfinite(sig) & (sig != 0)]
        tn.update({"t_stat_net_hedged": round(float(h.mean() / h.std(ddof=1) * np.sqrt(len(h))), 2),
                   "sd_net_hedged_pct": round(float(h.std(ddof=1) * 100), 4),
                   "hit_rate_after_cost_hedged": round(float((h > 0).mean()), 4),
                   "worst_trade_hedged_pct": round(float(h.min() * 100), 3),
                   "long_signal_share": round(float((sig > 0).mean()), 4)})
        for lab, sl in (("2010_2014", slice("2010", "2014")), ("2015_2021", slice("2015", "2021"))):
            p = tr.loc[sl]
            tn[f"mean_net_pct_{lab}"] = round(float(p["net"].mean() * 100), 4)
            tn[f"mean_net_hedged_pct_{lab}"] = round(float(p["net_hedged"].mean() * 100), 4)
        tn["by_year"] = {str(y): {"trades": int(len(g)), "mean_net_pct": round(float(g["net"].mean() * 100), 4),
                                  "mean_net_hedged_pct": round(float(g["net_hedged"].mean() * 100), 4)}
                         for y, g in tr.groupby(tr.index.year)}
        cv21 = float(pd.read_csv(m20.FO_CSV).set_index("symbol").loc[s, "value_per_contract_rs"])
        trainC[s] = {"residual_gap_autocorrelation": float(r.autocorrelation), "z": float(r.z),
                     "flat_open_share_train": round(float(row20["zero_gap_share"]), 4),
                     "rs_per_trade_one_lot_at_2021_contract_value": {"unhedged": round(tn["mean_net_pct"] / 100 * cv21),
                                                                     "hedged": round(tn["mean_net_hedged_pct"] / 100 * cv21),
                                                                     "contract_value_2021_12_31_rs": round(cv21)},
                     "bar_null_A": barR, "margin_over_bar": float(r.margin_over_bar), "beta": beta6, "beta_days": n_beta,
                     "composite_corrected_null": int(A["_comp_real"][j]), "direction_corrected_null": int(A["_dir_real"][j]),
                     "mixed_corrected_null": bool(A["_mixed_real"][j]),
                     "scores_corrected_null": {m: round(float(S_real[j, i]), 6) for i, m in enumerate(M)},
                     "train_years": round(years, 2),
                     "days_whose_signal_changes_with_the_unrounded_beta": sign_changes,
                     "rule_on_train_in_sample": tn}
        dailyC[s], dailyCh[s] = tr["net"], tr["net_hedged"]
    rulesC = plain(rulesC)
    hC = m22.rules_sha256(rulesC)
    betsC = sum(v["rule_on_train_in_sample"]["trades_per_year"] for v in trainC.values())
    lawC = together(dailyC, cal, betsC)
    lawC["hedged_second_column"] = together(dailyCh, cal, betsC)

    for x in rulesB:
        s = x["nse_symbol_on_2021_12_31"]
        print(f"B {x['rank']}. {s:11s} {x['rule_id']}; TRAIN {trainB[s]['rule_on_train_in_sample']['mean_net_pct']:+.4f}% "
              f"t {trainB[s]['rule_on_train_in_sample']['t_stat_net']}")
    for x in rulesC:
        s = x["nse_symbol_on_2021_12_31"]
        t = trainC[s]["rule_on_train_in_sample"]
        print(f"C {x['rank']}. {s:11s} beta {x['parameters']['beta']}; TRAIN unhedged {t['mean_net_pct']:+.4f}% t "
              f"{t['t_stat_net']}; hedged {t['mean_net_hedged_pct']:+.4f}% t {t['t_stat_net_hedged']}")
    print(f"rules sha256: B {hB}; C {hC}; A {frozenA['rules_sha256']}")

    # ---- HDFCBANK and the overlaps
    jf = kept.index(FOCUS)
    posB = list(rankedB["symbol"]).index(FOCUS) + 1
    focus = {"composite_corrected": int(A["_comp_real"][jf]), "direction_corrected": int(A["_dir_real"][jf]),
             "rank_corrected_of_165": posB, "metrics_beyond_bar": rankedB.set_index("symbol").loc[FOCUS, "metrics_beyond_bar"],
             "gapfill_score_corrected": round(float(S_real[jf, 7]), 4), "gapfill_bar_corrected": round(A["bars"]["gapfill"], 4),
             "fill_rate": round(float(fill[jf]), 4), "extension_rate": round(float(ext[jf]), 4),
             "residual_gap_z": round(float(zC[jf]), 4),
             "residual_gap_rank_of_165_most_trend_first": int((zC > zC[jf]).sum()) + 1,
             "beats_composite_bar": bool(A["_comp_real"][jf] > A["composite_bar"])}
    namesA = [x["nse_symbol_on_2021_12_31"] for x in frozenA["rules"]]
    namesB, namesC = list(topB["symbol"]), list(topC["symbol"])
    overlap = {"B_and_A": [s for s in namesB if s in namesA], "C_and_A": [s for s in namesC if s in namesA],
               "C_and_B": [s for s in namesC if s in namesB],
               "distinct_rules_across_A_B_C": len({m22.canonical({k: v for k, v in x.items() if k != "rank"})
                                                   for x in frozenA["rules"] + rulesB + rulesC})}
    print(f"[HDFCBANK] {focus}\n[overlap] {overlap}")
    if not args.save:
        print("[not saved] run with --save to freeze B and C and write the report")
        return

    # ---- freeze B, then C (hash first; nothing after 2021-12-31 has been read)
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    verify_txt = ("load 22_freeze_rules.py with importlib and call verify('{p}'); it raises unless the rules block hashes "
                  "to rules_sha256")
    hash_covers = ("the 'rules' list only, serialised as json.dumps(rules, sort_keys=True, separators=(',', ':'), "
                   "ensure_ascii=True) and encoded as ASCII (rules_sha256() in 22_freeze_rules.py)")
    all_b = rankedB.drop(columns=["metrics_beyond_bar"]).copy()
    all_b["gapfill_score_corrected"] = [round(float(S_real[kept.index(s), 7]), 6) for s in all_b["symbol"]]
    docB = {"row": 58, "freeze": "B", "frozen_at": now, "hash_algorithm": "sha256", "rules_sha256": hB,
            "hash_covers": hash_covers, "verify": verify_txt.format(p="results/22b_frozen_rules.json"),
            "registered_text": ROW58, "registered_text_check": m20.registered_row_check(ROW58, 58),
            "selection": {
                "method": "row 21's procedure with the gap-fill null replaced by the reflection null (stage one's D3 code, "
                          "stream 3 of default_rng(7).spawn(4)); null A composite, highest first; ties by the largest "
                          "|score| - bar; top five whether or not they clear the composite bar",
                "composite_bar_null_A": A["composite_bar"], "bars_null_A": A["bars"],
                "share_of_reps_best_composite_at_least": A["share_of_reps_best_composite_at_least"],
                "stocks_beating_composite_bar": beatB, "count": len(beatB),
                "composite_counts": {str(k): int(v) for k, v in zip(*np.unique(A["_comp_real"], return_counts=True))},
                "mixed": int(A["_mixed_real"].sum()),
                "null_B_block_20_days_shown_beside": {"bars": Bn["bars"], "composite_bar": Bn["composite_bar"],
                                                      "stocks_beating": [s for j, s in enumerate(kept)
                                                                         if Bn["_comp_real"][j] > Bn["composite_bar"]]},
                "checks": checks, "stability_not_graded": stability,
                "ranking_top_12": [{"symbol": r.symbol, "composite": int(r.composite),
                                    "largest_margin_over_bar": round(float(r.strongest_margin_over_bar), 4),
                                    "strongest_metric": r.strongest_metric} for r in rankedB.head(12).itertuples()],
                "all_165_under_the_corrected_null": all_b.to_dict(orient="records"),
                "hdfcbank": focus, "overlap_with_freeze_A": overlap["B_and_A"], "overlap_across_freezes": overlap},
            "rules": rulesB, "train_numbers": trainB, "five_together_train": lawB,
            "notes": ["The top five under the corrected null are freeze A's five names with the same gap-fill rule; only "
                      "GODREJCP and OBEROIRLTY swap ranks 3 and 4, so the rules block hashes differently while every rule "
                      "and every TRAIN number is identical to freeze A's (checked byte for byte). Freeze B puts no new rule "
                      "on the holdout." if overlap["B_and_A"] == namesA else
                      "Freeze B differs from freeze A; see overlap_with_freeze_A.",
                      "The corrected gap-fill null keeps each big-gap day's own range and flips only its direction, so a "
                      "fill counts as reversion only when it beats an extension of the same size on the same day.",
                      "Fill assumption, open print and demerger checks: as results/22_frozen_rules.json's notes."],
            "sizing_facts": sizing(m20, namesB, "cash equity intraday")}
    docB = write_frozen(m22, OUT_B, docB, args.force)

    now = datetime.now().astimezone().isoformat(timespec="seconds")
    docC = {"row": 59, "freeze": "C", "frozen_at": now, "hash_algorithm": "sha256", "rules_sha256": hC,
            "hash_covers": hash_covers, "verify": verify_txt.format(p="results/22c_frozen_rules.json"),
            "registered_text": ROW59, "registered_text_check": m20.registered_row_check(ROW59, 59),
            "selection": {
                "method": "residual-gap lag-1 autocorrelation, robust z (row 20), against row 21's null-A bar for that metric; "
                          "stocks with z above the bar ranked by z - bar, largest first; the top five",
                "bar_null_A": barR, "stocks_above_bar_trend": int(len(aboveC)),
                "stocks_below_minus_bar_reversion": int((dfC["z"] < -barR).sum()),
                "both_definitions": "not applicable: the residual gap is a close-to-open series with no open-to-open "
                                    "counterpart, so it is ranked on its one z",
                "ranking_all_above_bar": rankedC.to_dict(orient="records"),
                "fifth_place_margin_z": round(float(rankedC["z"].iloc[TOP - 1] - rankedC["z"].iloc[TOP]), 6),
                "alternative_reading_not_used": {"key": "the raw autocorrelation instead of the z, same stocks above the bar",
                                                 "top_five": list(altC["symbol"])},
                "hdfcbank": {k: focus[k] for k in ("residual_gap_z", "residual_gap_rank_of_165_most_trend_first")},
                "overlap_with_freeze_A": overlap["C_and_A"], "overlap_with_freeze_B": overlap["C_and_B"],
                "overlap_across_freezes": overlap},
            "rules": rulesC, "train_numbers": trainC, "five_together_train": lawC,
            "notes": ["The unhedged rule is primary; the NIFTY-hedged column shorts beta x the position's value in NIFTY "
                      "futures over the same close-to-open and pays futures cost on 1 + beta.",
                      "'Any price the rule needs' in each rule's skip line means: the stock's and NIFTY's previous close "
                      "and today's open for the signal, the stock's close today for the entry, its next open for the exit, "
                      "and NIFTY's next open for the hedge (rule_trades in 22_freeze_rules.py also skips a day whose next "
                      "NIFTY open is missing; NIFTY's calendar is the panel's, so in TRAIN this never binds).",
                      "TRAIN split, as stage one split it (in-sample): " + "; ".join(
                          f"{s} {v['rule_on_train_in_sample']['mean_net_pct_2010_2014']:+.3f}% a trade in 2010-2014, "
                          f"{v['rule_on_train_in_sample']['mean_net_pct_2015_2021']:+.3f}% in 2015-2021" for s, v in trainC.items()),
                      "TRAIN enters at the official close, a 30-minute average, and exits at the official open; a live order "
                      "near 15:29 gets the last traded price, so part of a measured overnight move may not be collectable.",
                      "NIFTY's own open in 2010 sits almost on its previous close, so in 2010 the residual gap is close to "
                      "the raw gap.",
                      "The TRAIN numbers use the cash stock's official open and close as the futures prices; the futures' "
                      "own prices differ by the basis."],
            "sizing_facts": sizing(m20, namesC, "stock futures, front month")}
    docC = write_frozen(m22, OUT_C, docC, args.force)

    write_report(m22, docB, docC, frozenA, j21)
    print(f"[done] {time.time() - t0:.1f} s")


# ----------------------------------------------------------------------------- the report
def table(d, df):
    """A markdown table exactly as formatted here (no number re-parsing, so signs and digits stay as written)."""
    d.lines += df.to_markdown(index=False, disable_numparse=True).splitlines() + [""]


def write_report(m22, docB, docC, frozenA, j21):
    d = m22.Doc()
    selB, selC = docB["selection"], docC["selection"]
    overlap, focus = selB["overlap_across_freezes"], selB["hdfcbank"]
    stab = selB["stability_not_graded"]
    namesA = [x["nse_symbol_on_2021_12_31"] for x in frozenA["rules"]]
    namesB = [x["nse_symbol_on_2021_12_31"] for x in docB["rules"]]
    namesC = [x["nse_symbol_on_2021_12_31"] for x in docC["rules"]]
    tB, tC = docB["train_numbers"], docC["train_numbers"]
    n_kept = j21["stocks"]
    same_rule = len({x["rule_id"] for x in docB["rules"]}) == 1 and docB["rules"][0]["rule_id"] == "gapfill_fade_at_open"
    rule_b = ("all with the gap-fill fade at the open, cash intraday" if same_rule else
              "; ".join(f"{x['nse_symbol_on_2021_12_31']} {m22.plain_rule(x)}" for x in docB["rules"]))
    same_as_a = set(namesB) == set(namesA) and same_rule and all(x["rule_id"] == "gapfill_fade_at_open" for x in frozenA["rules"])

    # ---- the answer, then two paragraphs
    d.raw(f"Under the corrected gap-fill test, which F&O stocks show a personality in 2010-2021? {selB['count']} of {n_kept} "
          f"clear luck's bar. Freeze B: {', '.join(namesB)}, {rule_b}.")
    d.raw()
    d.raw(f"Freeze C: {', '.join(namesC)}, all with one rule: at the close go the way of today's residual gap, exit at the "
          "next open, stock futures, unhedged (NIFTY-hedged shown beside).")
    d.raw()
    reg_gf = j21["diagnostics_added_after_the_run"]["D1_reflection_check"]["stocks_registered_gapfill_beyond_bar"]
    d.para(f"Freeze B. A stock has a personality when two or more of its eight scores clear luck's bar, all pointing one way "
           f"(the composite); luck's bar is the best score shuffled dates give across all {n_kept} stocks, topped in only 5 of "
           f"100 shuffles. Stage one's gap-fill test paired each gap with another day's range, and news days bring both, so "
           f"{reg_gf} stocks passed. The corrected test keeps each day's own range and flips only its direction: "
           f"{selB['count']} clear" + (", and the top five are freeze A's five with the same rule." if same_as_a else "."))
    rC = [v["rule_on_train_in_sample"] for v in tC.values()]
    d.para(f"Freeze C. A stock's residual gap is its own overnight move: its gap minus beta (the share of NIFTY's gap it "
           f"copies) times NIFTY's gap. In {selC['stocks_above_bar_trend']} stocks it repeats the next night more often than "
           f"luck allows (trend); C takes the five where it repeats most and holds each overnight in its direction. On TRAIN, "
           f"the years that chose them and so "
           f"flattering, that kept {min(x['mean_net_pct'] for x in rC):+.3f}% to {max(x['mean_net_pct'] for x in rC):+.3f}% a "
           f"trade after cost, t-stat {min(x['t_stat_net'] for x in rC):.1f} to {max(x['t_stat_net'] for x in rC):.1f} (the "
           f"average in luck-wobbles from zero).")

    d.h("The registered rows, printed as written")
    ok = all(doc["registered_text_check"] == "matches the roadmap" for doc in (docB, docC))
    d.para("Rows 58 and 59 of research/roadmap.md, registered 2026-10-01 before any holdout was read. "
           + ("The copy held in 58_refreeze.py matches the roadmap word for word." if ok else
              f"Check against the roadmap: row 58 {docB['registered_text_check']}; row 59 {docC['registered_text_check']}."))
    d.code("\n\n".join(m22.wrap_row(t) for t in (ROW58, ROW59)))

    # ---- freeze B
    d.h("Freeze B: the corrected gap-fill test")
    rows = []
    for x in docB["rules"]:
        s = x["nse_symbol_on_2021_12_31"]
        t = tB[s]
        rows.append({"stock": s, "scores beyond luck's bar": ", ".join(m22.SHORT[m] for m in t["metrics_beyond_bar"]),
                     "how many (composite)": str(t["composite"]),
                     "big gaps that came back / ran on as far": f"{t['raw']['gapfill_rate'] * 100:.0f}% / {t['gap_extension_rate'] * 100:.0f}%",
                     "gap-fill score, corrected (z)": f"{t['scores']['gapfill']:+.2f}",
                     "rank in freeze A": str(t["freeze_A_rank"]) if t["freeze_A_rank"] else "not in A",
                     "TRAIN profit a trade after cost, %": f"{t['rule_on_train_in_sample']['mean_net_pct']:+.3f}"})
    d.para("One row is one frozen name, all with the rule 'fade a big opening gap at the open toward yesterday's close, cash "
           "intraday'; the scores are defined in results/20_stock_screen.md (autocorrelation: does today's move predict "
           "tomorrow's; variance ratio and Hurst: do moves cancel out over 5, 20 or more days), and z is luck-wobbles from "
           "zero, negative when big gaps come back (reversion).")
    table(d, pd.DataFrame(rows))
    moved = [(s, tB[s]["freeze_A_rank"], k + 1) for k, s in enumerate(namesB) if tB[s]["freeze_A_rank"] != k + 1]
    if len(moved) == 2 and moved[0][1] == moved[1][2] and moved[1][1] == moved[0][2]:
        change = f"{moved[0][0]} and {moved[1][0]} swap ranks {moved[0][2]} and {moved[1][2]}"
    else:
        change = "the order is " + ", ".join(namesB)
    d.para(f"What this table says: all five clear with room (the corrected gap-fill bar is {selB['bars_null_A']['gapfill']:.2f}); "
           + (f"the only change from freeze A is that {change}, and every rule and TRAIN profit is A's to the last digit."
              if same_as_a else f"against freeze A, {change}."))

    # ---- freeze C
    d.h("Freeze C: the residual-gap trend")
    rows = []
    for x in docC["rules"]:
        s = x["nse_symbol_on_2021_12_31"]
        t = tC[s]
        tn = t["rule_on_train_in_sample"]
        rows.append({"stock": s, "share of NIFTY's gap it copies (beta)": f"{t['beta']:.2f}",
                     "residual gap repeats (autocorrelation)": f"{t['residual_gap_autocorrelation']:+.3f}",
                     "luck-wobbles (z)": f"{t['z']:.2f}",
                     "profit a trade after cost, %": f"{tn['mean_net_pct']:+.3f}",
                     "profit in luck-wobbles (t-stat)": f"{tn['t_stat_net']:.2f}",
                     "NIFTY-hedged profit a trade after cost, %": f"{tn['mean_net_hedged_pct']:+.3f}",
                     "NIFTY-hedged, in luck-wobbles (t-stat)": f"{tn['t_stat_net_hedged']:.2f}"})
    tpy = np.mean([v["rule_on_train_in_sample"]["trades_per_year"] for v in tC.values()])
    d.para(f"One row is one frozen name on TRAIN after the futures cost of {m22.FUT_COST['round_trip_pct_of_value']:.4f}% a round "
           f"trip, about {tpy:.0f} trades a year each; the autocorrelation runs from -1 to +1, above 0 when today's residual gap "
           f"and tomorrow's point the same way, its z must clear luck's bar of {selC['bar_null_A']:.2f}, and the hedged version "
           f"also sells beta times the position in NIFTY futures.")
    table(d, pd.DataFrame(rows))
    extra = [v["beta"] * m22.FUT_COST["round_trip_pct_of_value"] for v in tC.values()]
    losers = [s for s, v in tC.items() if v["rule_on_train_in_sample"]["mean_net_hedged_pct"] <= 0]
    best = max(tC, key=lambda s: tC[s]["rule_on_train_in_sample"]["mean_net_pct"])
    d.para(f"What this table says: all five made money after cost in TRAIN, {best} most, but the hedge's second futures round "
           f"trip costs {min(extra):.2f}% to {max(extra):.2f}% a trade more"
           + (f" and turns {', '.join(losers)} into a loss." if losers else "."))
    early = [s for s, v in tC.items() if v["rule_on_train_in_sample"]["mean_net_pct_2010_2014"]
             > 2 * max(v["rule_on_train_in_sample"]["mean_net_pct_2015_2021"], 0)]
    late = [s for s in tC if s not in early]
    alt = [s for s in selC["alternative_reading_not_used"]["top_five"] if s not in namesC]
    out = [s for s in namesC if s not in selC["alternative_reading_not_used"]["top_five"]]
    d.para(f"Worth noticing: {', '.join(early)} made most of their TRAIN profit in 2010-2014 and kept "
           + ", ".join(f"{tC[s]['rule_on_train_in_sample']['mean_net_pct_2015_2021']:+.2f}%" for s in early)
           + f" a trade in 2015-2021, while {' and '.join(late)} did better later. {namesC[-1]} beat "
           f"{selC['ranking_all_above_bar'][TOP]['symbol']} to fifth place by {selC['fifth_place_margin_z']:.3f} of a z, and "
           f"ranking by the raw autocorrelation instead would have picked {' and '.join(alt)} in place of {' and '.join(out)}.")

    # ---- hashes, overlaps, HDFCBANK
    d.h("Hashes, overlaps and HDFCBANK")
    d.para("Each frozen file carries a SHA-256 hash of its rules, a fingerprint that changes if one character of a rule "
           "changes; the holdout must check it with verify() in 22_freeze_rules.py before reading any later data.")
    d.para(f"Freeze B: results/22b_frozen_rules.json, frozen {docB['frozen_at']}, SHA-256 {docB['rules_sha256']}.")
    d.para(f"Freeze C: results/22c_frozen_rules.json, frozen {docC['frozen_at']}, SHA-256 {docC['rules_sha256']}.")
    nb, nc = len(overlap["B_and_A"]), len(overlap["C_and_A"]) + len(overlap["C_and_B"])
    d.para(f"Overlap: freeze B holds {'the same five names as' if nb == 5 else f'{nb} of the names of'} freeze A, and freeze C "
           f"shares {'none' if nc == 0 else nc} with A or B, so the three freezes put {overlap['distinct_rules_across_A_B_C']} "
           f"distinct rules on the holdout. Drawing the corrected test's coin flips from another random stream picks "
           + ("the same five in the same order." if stab["same_five_in_same_order"] else
              ("the same five names in another order." if stab["same_five_names"] else f"{', '.join(stab['top_five'])}.")))
    trend_word = {1: "trend", -1: "reversion", 0: "no direction"}[focus["direction_corrected"]]
    d.para(f"HDFCBANK under the corrected test: its one score beyond the bar is gap-fill, now pointing to {trend_word} (after a "
           f"big gap it ran on as far {focus['extension_rate'] * 100:.0f}% of the time and came back {focus['fill_rate'] * 100:.0f}%), "
           f"a composite of {focus['composite_corrected']}, which does not beat luck's bar of {selB['composite_bar_null_A']}; "
           f"it ranks {focus['rank_corrected_of_165']} of {n_kept}, and on the residual gap, z {focus['residual_gap_z']:.2f}, "
           f"it ranks {focus['residual_gap_rank_of_165_most_trend_first']} of {n_kept}. Terms not glossed here: GLOSSARY.md.")
    d.para("Three freezes, A, B and C, will now be graded on the same holdout (2022-01-01 to 2026-05-15, which no rule has "
           "seen), so any claimed pass must clear a t-stat of about 2.9, not 2.6, because more rules tried on the same data "
           "give luck more chances.")

    # ---- takeaways
    d.h("The three things to take away")
    d.para(f"1. Fixing the gap-fill luck test still leaves {selB['count']} of {n_kept} stocks with a personality, and "
           + ("the top five are freeze A's five with the same fade: the fair test agrees their big gaps really do come back, "
              "so freeze B adds no new rule." if same_as_a else f"freeze B is {', '.join(namesB)}."))
    nums = {1: "one", 2: "two", 3: "three", 4: "four", 5: "all five"}
    d.para(f"2. Freeze C is the one new bet: {', '.join(namesC)}, whose own overnight moves tend to repeat. In TRAIN "
           f"{nums.get(len(early), 'none')} of them earned mostly before 2015, and every trade enters at the official close, "
           "an average price no single order gets.")
    d.para(f"3. HDFCBANK still has no personality: under the fair test its big gaps ran on a little more often than they came "
           "back. With three freezes on one holdout, a pass needs a t-stat above about 2.9.")
    REPORT.write_text("\n".join(d.lines).rstrip() + "\n")
    probs = check_markdown(REPORT)
    print(f"[report] wrote {REPORT.name}; markdown check: {'ok' if not probs else '; '.join(probs)}")


if __name__ == "__main__":
    main()
