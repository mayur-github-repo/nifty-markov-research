"""Run every step in order and print. No AI involved: python + pandas + scipy only.
Run:  .venv/bin/python run_all.py                        whole history
      .venv/bin/python run_all.py --start 2024-05-15     last two years only
      add --save to also write results/<step>.md
Flags are passed through to every step (02 accepts none and is skipped when flags are given).
"""
import subprocess, sys, time
from pathlib import Path

STEPS = ["01_two_state_daily.py", "02_close_definition_check.py", "03_overnight_intraday.py",
         "04_overnight_backtest.py", "05_order_selection.py", "06_gap_size_bands.py", "07_joint_state_lookup.py", "08_rolling_window.py", "09_conditional_session.py", "10_all_cases.py", "11_holdout_test.py", "11_forward_test.py", "12_null_benchmark.py", "13_kill_test.py", "14_simple_report.py", "15_today.py", "16_intraday_15min.py", "17_turn_of_month.py", "18_opening_range.py", "19_intraday_patterns.py", "27_overnight_1515.py", "30_vol_forecast.py", "31_rolling_persistence.py", "32_hmm_regimes.py", "29_structures.py", "33_first_candle.py", "34_pockets.py", "35_monthly_strangle.py", "36_short_vol_rescore.py", "37_cross_sectional_reversal.py", "39_range_trade.py", "41_regime_split.py", "46_chart_match.py", "47_find_combination.py", "42_monthly_reversal.py", "43_real_straddle.py", "45_real_price_check.py", "48_expiry_day.py", "51_one_to_one.py", "52_option_economics.py"]
root = Path(__file__).resolve().parent
for s in STEPS:
    t = time.time()
    print(f"\n{'#'*30} {s} {'#'*30}", flush=True)
    if s.startswith("02") and sys.argv[1:]:
        print("[skipped: takes no flags]"); continue
    r = subprocess.run([sys.executable, str(root / s), *sys.argv[1:]], cwd=root)
    if r.returncode:
        sys.exit(f"{s} failed with exit code {r.returncode}")
    print(f"[{s} done in {time.time()-t:.1f}s]")
print("\nAll steps done.")
