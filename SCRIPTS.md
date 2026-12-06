# simple-MC — Markov chains on NIFTY 50, step by step

A learning project: build transition matrices for NIFTY 50 from raw price data, test whether they
carry any information, and check whether a rule built on them survives trading costs.
Every number is produced by the scripts here from the CSVs in `data/`. Scripts print their results;
nothing is written to disk unless you add `--save`, which writes `results/<script>.md` as a one-time record.

## Setup (once)

```bash
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
```

Data: see `DATA.md` for every dataset and the command that fetches it into `data/`.

## Run everything

```bash
.venv/bin/python run_all.py
```

Or one step at a time. Flags: `--save` writes the report to `results/`, `--start 2024-01-01` limits the data window.

| file | script | question it answers |
|---|---|---|
| 01 | `01_two_state_daily.py` | today UP/DOWN -> tomorrow UP/DOWN. The first transition matrix. |
| 02 | `02_close_definition_check.py` | does the effect survive on a tradeable price instead of NSE's averaged close? |
| 03 | `03_overnight_intraday.py` | split each day into gap (close->open) and session (open->close); chains between legs. |
| 04 | `04_overnight_backtest.py` | hold overnight only, with costs; in-sample, out-of-sample, cost sensitivity, per year. |
| 05 | `05_order_selection.py` | how many past steps matter? AIC/BIC and out-of-sample log-loss for order 0..4. |
| 06 | `06_gap_size_bands.py` | does the SIZE of the gap change what the session does? 5 gap bands; full sample vs recent windows. |
| 07 | `07_joint_state_lookup.py` | given the last k+1 days' gap and session (direction + size), what does tomorrow do? `--query` answers one history. |
| 08 | `08_rolling_window.py` | the key probabilities recomputed on a sliding 250-day window, one row per quarter: shows drift over time. |
| 09 | `09_conditional_session.py` | the 09:15 question: given the last h days AND today's gap, what does the session do? `--h`, `--hist`, `--gap`. |
| 10 | `10_all_cases.py` | every case in one table: 8 families G0-G3 (predict tomorrow's gap) and S0-S3 (predict tomorrow's session), `--query`. |
| 11 | `11_holdout_test.py` | measure on early data, score on later data never used. `--sweep` repeats it at five split dates. |
| 11 | `11_forward_test.py` | forward-test the one surviving case on data the analysis never saw; pulls fresh Yahoo bars with `--refresh`. |
| 12 | `12_null_benchmark.py` | **read this before step 9's results.** Runs the same search on memoryless data to show what edge pure noise produces. |
| 13 | `13_kill_test.py` | the frozen straddle case tested on 6 other indices plus a mirror-image control. |
| 14 | `14_simple_report.py` | **start here.** Every case in one plain table: case, count, UP/FLAT/DN/not-UP/not-DN, raw fraction, sorted. |
| 15 | `15_today.py` | where the market is right now: current state from the newest complete Yahoo day, next-day gap odds, then session odds for each gap outcome. Odds are counted only from days up to the freeze date (2026-05-15, `--freeze-at`), so the days since stay unseen for forward testing. Drops today's row before 16:00 IST (live quote, not a close). Re-run any day. |
| 16 | `16_intraday_15min.py` | would 15-minute bars fix the sample-size wall? Bar-to-bar and two-bar memory, first bar/hour -> rest of day, time of day, cost hurdle at 0.10% round trip, slot-wise shuffle null. TRAIN before 2024, TEST 2024 on. |
| 17 | `17_turn_of_month.py` | the turn-of-month rule (buy close T-2, sell close T+3), frozen before the data was read: in-sample 2000-14, out-of-sample 2015+, four pass gates, futures carry shown separately. First idea in the project to survive its gates. |
| 18 | `18_opening_range.py` | the first-hour question: opening-range 50%-midpoint rule (N = 5/15/30 min), bounce version, plain ORB, hold control; first hour -> rest of day; what the gap says about the first hour. 1-minute bars, 0.10% round trip, slot-permuted null, TRAIN before 2024, TEST 2024 on. |
| 19 | `19_intraday_patterns.py` | do box breakouts, failed breakouts (PO3), fair value gaps and inverse FVGs earn 0.10% cost on 15-min and 5-min bars? Pre-registered rules, slot-permuted null, TRAIN before 2024, TEST 2024 on. |
| 27 | `27_overnight_1515.py` | long at 15:15 when the day is up so far, exit next open; 15:15 vs 15:29 decision compared; in-sample only, the pass is forward-only. `27_collect_1515.py` builds the forward file `data/NIFTY 50_1515.csv` (run daily after 16:00 IST; not in run_all). |
| 30 | `30_vol_forecast.py` | does India VIX + realised vol forecast tomorrow's move size better than VIX alone, and does a 1-day short straddle sized by it pay? Downloads `data/INDIA VIX_yahoo_daily.csv` with `--refresh`. |
| 31 | `31_rolling_persistence.py` | do intraday patterns 'work for a while'? 23 fixed rules, pick the trailing 2/3/6-month best, trade next month; rank persistence vs a stationary null. |
| 32 | `32_hmm_regimes.py` | hidden Markov model (2 and 3 Gaussian states, from-scratch Baum-Welch, yearly walk-forward) on daily returns vs trailing realised vol, for move size and direction. |
| 29 | `29_structures.py` | which instrument to trade the turn-of-month rule with: spot, futures, at-the-money call, deep in-the-money call, short at-the-money put, short 5% put, bull call spread, all priced on the same 133 events off India VIX, ranked by profit per rupee of margin and by worst case, with a non-window control block. |
| 33 | `33_first_candle.py` | the first-candle option scalp from the user's video: solid 09:15 candle, pullback entry, stop at the candle's 50% level, target +20% of premium, option priced minute by minute off India VIX. `33_collect_0915.py` stores 09:15-09:54 bars daily to `data/NIFTY 50_0915.csv` for a clean forward test (run after 16:00 IST; not in run_all). |
| 34 | `34_pockets.py` | the user's thesis on 200 NSE stocks (Kaggle daily 2000-2022, `--download` once): 8 daily rules, rolling t-stat over 6/12/24 months, a pocket = t > 2; does a rule in a pocket keep paying next quarter, and does the pocket outlive the window needed to see it? Block-bootstrap null. ~4 min. |
| 35 | `35_monthly_strangle.py` | does selling a monthly 5%-out-of-the-money strangle on NIFTY pay? Rule frozen in the script header before the single run; cost charged as 1.5% of each leg's premium; out-of-sample 2015+, 135 months, five pass gates. |
| 36 | `36_short_vol_rescore.py` | the short-volatility line re-scored with option-appropriate costs (percent of premium, verified STT): weekly and monthly at-the-money straddles held to real expiries since Feb 2019, plus the hypothetical one-day construct file 30 used. The square-root-of-time check. |
| 37 | `37_cross_sectional_reversal.py` | the Medallion-shaped test on 181 NSE stocks: rank by 1-day and 5-day return, long the losers, short the winners, hold 1 and 5 days; gross edge, bet win rate, Sharpe-law inputs, break-even cost, and the sign flip between paying the spread and earning it. |
| 39 | `39_range_trade.py` | the user's hypothesis as he meant it: after the first hour forms a range, take any trade in either direction from anywhere inside it, small target, wide stop. Targets 5 to 30 points, stops 2x to 10x, long, short and coin-flip, futures and option-selling, position-in-range split, random-minute comparison. The discount broker cost, after-cost only. |
| 41 | `41_regime_split.py` | does a downtrend help? Turn-of-month, the weekly straddle and the five-day reversal re-scored inside each regime, with NIFTY's 200-day average deciding, plus a trend-following control so you can see what the filter is worth on its own. |
| 51 | `51_one_to_one.py` | the owner's 1:1 target-and-stop question at every 15 minutes from 09:20 to 15:00, 5 to 50 points, long and short, graded as a bought option; found a selling pattern into the close at 15:00. |
| 52 | `52_option_economics.py` | what an intraday NIFTY option really costs a buyer on real minute prices, how rich the first print is, and three buyer signals re-scored on real prices. |
| - | `collect_1min.py` | stores every NIFTY minute from 09:15 to 15:29 for a clean forward set; run at least weekly after 16:00 IST. Not in run_all. |
| 42 | `42_monthly_reversal.py` | Jegadeesh 1990 on Indian stocks: rank 181 names by last month's return, long the losers and short the winners, hold one month, charged at the delivery cost a monthly hold actually pays. Long-only and 12-minus-1 momentum arms for contrast. |
| 91 | `91_corr_pairs.py` | the owner's correlation-matrix pairs idea as a pre-registered test: at each month-end the 10 F&O stock pairs whose daily returns moved most alike over the past year (row 83's eight pairs left out), traded the next month with row 83's z rule, at most 3 pairs at Rs 7.5 lakh a leg; plus BANKNIFTY/FINNIFTY on official daily closes fetched once from niftyindices.com (`--fetch`, kept in `data/row91_indices/`). FAILED 2026-10-17 (`results/91_corr_pairs.md`). |
| 92 | `92_reconcile_78_81.py` | an audit, not a strategy: why row 78's C5 (sell Friday, buy back Monday) and row 81's T-2 to T-1 cell give two results for the same Tuesday-expiry trade. Rebuilds both through their own scripts, ties each to its published figure and saved trade file, lines the weeks up, shows every leg as each script prices it, and splits the gap: the two rules part only in 6 holiday weeks. Writes `results/92_reconcile_78_81.md`, `92_weeks.csv` and `92_context.csv` with `--save` (2026-10-20). |
| 93 | `93_intraday_pairs.py` | the owner's correlation idea at its own speed: intraday pairs on 15-minute bars built from the Kaggle Nifty-100 5-minute set (`data/kaggle_nifty100_5min/`), both legs cash intraday, flat by 14:50; cell 1 re-picks the 10 pairs whose 15-minute moves matched best over the previous 40 days (3 open), cell 2 the notebook's top 3 by price levels; row 83's z rule, fills one 5-minute bar after the signal. Writes `results/93_intraday_pairs.md`, `93_trades.csv` and `93_selections.csv` with `--save`; `--selftest` runs 14 synthetic checks. FAILED 2026-10-22. |
| 94 | `94_stop_levels.py` | does any stop level make T1 (row 77) better for the risk taken? Six stops tried one at a time on row 77's 385 weeks, checked at the daily closes from Tuesday to the day before exit: a loss of 1x, 2x or 3x the premium collected, or of Rs 2,500, 5,000 or 7,500 a lot. Daily marks from row 79's comp_b(), stops by row 87's apply_stop(); the 2x level must reproduce row 87 before anything new is shown. Writes `results/94_stop_levels.md`, `94_weeks.csv` and `94_daily_marks.csv` with `--save`. FAILED 2026-11-07. |
| 95 | `95_leg_buyback.py` | buy back only the leg under threat: on row 77's 385 weeks, each leg is watched on its own at the daily closes from Tuesday to the day before exit and bought back alone when NIFTY's close has gone half the way to its strike (version 1) or its price has doubled (version 2); the other leg is kept to the last close. Each leg is marked as row 79 marks it and must add up to comp_b()'s marks before anything new is shown. Writes `results/95_leg_buyback.md`, `95_weeks.csv` and `95_daily_marks.csv` with `--save`. FAILED 2026-11-07. |
| 96 | `96_sizing_stress.py` | how many lots of T1 (row 77) survive a week like 2 Nov 2026? A measurement with a decision rule: (A) the worst losing run on row 77's 385 weeks marked at every daily close (through row 79's comp_b()) joined with the forward ledger's settled weeks; (B) every week since March 2008, how far NIFTY's daily closes ran from the entry close in the sigmas T1 places its strikes with; (C) what the largest such week would cost the ledger's current position, by row 77's formula at India VIX x 1.25 and row 77's cost(). The risk-managed size is the smaller of the lots that keep (A) and (C) within 20% of the test capital. Writes results/96_sizing_stress.md and, with `--save`, results/96_stress_weeks.csv. |
| 97 | `97_vix_sizing.py` | size T1 (row 77) by India VIX, or 3 lots every week? A lot table worked out once at row 96's reference position (row 96's largest move, 3.06 sigmas, kept within 20% of the test capital: 0 to 5 lots by India VIX) is applied to each of row 77's 385 weeks at its Monday India VIX, through row 79's comp_b() daily marks, and compared with 3 lots every week on profit a year per rupee of worst run in 2019-2023 and 2024 on (the bar of rows 87, 94 and 95). Also reports both books on the forward ledger's settled weeks. Writes results/97_vix_sizing.md and, with `--save`, results/97_weeks.csv. |
| tracker | `tracker.py` | the strategy tracker: checks every number in research/strategy_tracker.json against the exact text of the results file and line it cites, and with `--save` rebuilds research/strategy-tracker.md, the plain list of what passed on paper, what still trades, the one check each needs before real money, the watch list, what was killed and every other row in one line. Refuses to write if any number is not found word for word. Owner's real-market list is section 1 |

Steps 16, 18 and 19 split by date (`--test-from`, default 2024-01-01). With `--start` later than that the TRAIN half is empty; pass both flags together, e.g. `--start 2020-01-01 --test-from 2024-01-01`. File numbers 20-26, 28 and 29 are reserved in `research/roadmap.md` for proposed rows. The number in the first column is the file prefix, the same number the roadmap uses.

Step 9 scores six events per case: `UP`, `FLAT`, `DN`, `not UP` (FLAT+DN), `not DN` (UP+FLAT), `not FLAT` (UP+DN).
The compound three are what an option seller or straddle buyer acts on. Rank by the **95% low** column, the
Wilson score lower bound, which already penalises small samples, and check **edge vs base** so you are not
just rediscovering the unconditional rate. `--min-n` only controls which rows print; `--min-n 1` prints all
2,192 cases (saved once as `results/10_all_cases_unfiltered.md`).

Steps 6, 8 and 9 overlap: step 9 is the full enumeration, step 6 is the gap forecast on its own, step 8 adds the
direction-vs-volatility significance tests. Consolidate them if the overlap ever gets in the way.
| 10 | `11_holdout_test.py` | measure on early data, score on later data never used. `--sweep` repeats it at five split dates. |
| 9 | `10_all_cases.py` | the catalogue: all 364 cases in plain English with every outcome probability. `--query` answers one case with its equation. |
| 9 | `10_enumerate_rank.py` | every combination enumerated and ranked, with compound "not up" events and a multiple-testing guard. `--hist`/`--gap` answers one case. |

`mclib.py` holds the shared pieces: data loading, the standard transition table, the printer, the `--save`/`--start` flags.
`run_all.py` runs every step in order and prints. `requirements.txt` pins package versions.

## How to read a transition table

```
| today \ tomorrow | UP    | DOWN  | n    | P(UP) | edge vs base |
| **UP**           | 56.9% | 43.1% | 4033 | 56.9% | +3.5 pts     |
| **DOWN**         | 49.4% | 50.6% | 3521 | 49.4% | -4.0 pts     |
n = 7,554 pairs. Base rate P(UP) = 53.4%. Chi-square p = 0.0000 -> rows differ
```

- Row = the state you are in now. Column = the state next period. Each row sums to 100%.
- `n` = how many times that row state occurred. Under ~100, distrust the row.
- `P(positive)` repeats the column we care about; `edge vs base` is how far it sits from the
  unconditional rate. **The edge is the result, not the raw percentage.** 70% means nothing if the
  base rate is 67%.
- Chi-square p < 0.05 means the rows really differ; otherwise the state carries no usable information.

## Notation used in steps 6-8

| symbol | meaning | values |
|---|---|---|
| `G_t` | **gap** = open(t) vs close(t-1) | UP / FLAT / DN, FLAT if \|gap\| < 0.15% |
| `S_t` | **session** = close(t) vs open(t) | UP / FLAT / DN, FLAT if \|move\| < 0.25% |
| `D_t` | **day** = close(t) vs close(t-1) | UP / FLAT / DN, FLAT if \|move\| < 0.25% |
| `X_t` | the day label, written `GAP/SESSION` (gap first, it happens first) | 9 values, e.g. `UP/DN` = gapped up then sold off |

`X_t` deliberately excludes `D_t`: the day result is the sum of the two legs, so `UP/DN` can end up, down or flat.
Quantities the scripts estimate:

**S_t and D_t are different measurements.** A day can be `S_t = DN` (closed below its own open) and
`D_t = UP` (closed above yesterday) at the same time. Always say which one a percentage refers to.

**Every case predicts only the next unknown event**, never two steps ahead. There are exactly two
decision points, and history is cumulative (knowing 2 days back includes yesterday and today):

| you are standing at | you know | next unknown event | families in step 9 |
|---|---|---|---|
| today's close, 15:30 | `X(t)`, and optionally `X(t-1)`, `X(t-2)` | tomorrow's gap `G(t+1)` | `G0` `G1` `G2` `G3` |
| tomorrow, 09:15 | the same, plus `G(t+1)` on screen | tomorrow's session `S(t+1)` | `S0` `S1` `S2` `S3` |

To go further you wait, look at the screen, and ask the next question. `D` is a summary of a day already
described by `G` and `S`, so it is opt-in: `--show-day` in steps 8 and 9, `--show-later` in step 6.
- Step 9 catalogues all of the above plus `D_t` (the close-to-close day, three bands there rather than two)
  and the combined events `P(not down) = P(up) + P(flat)` and `P(not up) = P(down) + P(flat)`.
- Step 9 enumerates all of those conditions and adds compound outcomes:
  `P(S_t != UP | C) = P(S_t = FLAT | C) + P(S_t = DN | C)` and `P(S_t != DN | C) = P(S_t = FLAT | C) + P(S_t = UP | C)`.
  Every estimate is a plain count ratio: `P_hat(S_t = s | C) = N(C and S_t = s) / N(C)`.

## Conventions

- Two price sources, never mixed inside one test. **Tradeable** = 09:15 first-bar open and last 1-minute bar before 15:30 from the minute file.
  **Official** = the Kaggle daily file, extended past 2026-05-19 with Yahoo `^NSEI` (verified identical on 2,786 overlapping days).
  They disagree: the official close is a 30-minute average, 6.6 points from the last print on a median day, and the two
  assign a different `GAP/SESSION` label on 17% of days. Step 10 re-establishes any case on official prices before testing it forward.
- Tradeable prices = 09:15 first-bar open and last 1-minute bar before 15:30 from the minute file.
  NSE's official daily close is a 30-minute average, which inflates day-to-day correlation by
  construction, so it is used only as a cross-check.
- Days with fewer than 300 one-minute bars (outage, special session, partial data) are invalid;
  gaps and positions touching them are dropped.
- Ties (return exactly 0) count as DOWN and are reported.
- Two-part day labels are written GAP/SESSION, in the order they happen: `UP/DN` = gapped up, then sold off during the session.
- Costs in the backtest are one number per side (slippage + all charges). Exact STT/exchange rates
  are not modelled; the cost-sensitivity table and `breakeven_cost_per_side_%` cover that.

New to the terms? `GLOSSARY.md` explains every one in plain words. Design log, data facts and parked ideas: `NOTES.md`. Literature notes: `research/`. **What to do next, and every idea tried or proposed with its pass criterion: `research/roadmap.md`.**
