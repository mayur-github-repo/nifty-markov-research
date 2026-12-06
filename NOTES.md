# simple-MC — design notes

Project: learn Markov chains / HMMs by building transition matrices for NIFTY 50.
Deliverable agreed (2026-09-09): matrices + statistical check + one simple backtest with costs.

## Data (simple-MC/data/, downloaded via kagglehub, Kaggle dataset debashis74017/nifty-50-minute-data v18)
- NIFTY 50_day.csv      1990-07-03 -> 2026-05-19 (8,720 rows). Real OHLC only from 1995-11-03; before that O=H=L=C (close-only chains can still use 1990+).
- NIFTY 50_minute.csv   2015-01-09 -> 2026-05-15 (1.05M rows). 10 days have after-15:30 bars (Diwali Muhurat) -> filter 09:15-15:30.
- Also 5/15/60-minute files. Volume is always 0 (index).
- Daily close != last minute close (median 6.6 pts): NSE official close is last-30-min average. Use day file for daily states.

## Step log
1. Two-state daily chain (UP/DOWN by close-to-close) -> 01_two_state_daily.py
   Result: P(UP|UP)=57%, P(UP|DOWN)=49%, base 53%. Stable 1996+/2015+/2021+. chi2 p<0.001. Two-step matrix = base rate (memory = 1 day).
1b. Close-definition check -> 02_close_definition_check.py
   Official close is a 30-min average (Working-1960 artifact risk). With last tradeable minute bar the row spread drops 7.9 -> 6.1 pts, still p=0.001.
   Open-to-open shows NO effect (spread -1.8, p=0.36). => Backtests must use minute-bar closes.
2. Overnight vs intraday legs -> 03_overnight_intraday.py  (tradeable minute prices 2015+, n=2,793; official file 1996+ as cross-check)
   - NIFTY gaps UP on 67% of days but the session (open->close) is up only 47%; mean session return is negative even after gap-ups.
     => the index's drift is earned overnight, not during the session (classic overnight-return anomaly). Overnight leg = 39% of daily variance.
   - A/B: today UP (or session up) -> tomorrow gap up 70% vs 63-64% after a down day/session. p<0.001. THIS is where step-1's memory lives.
   - C: gap direction -> session direction: no continuation, no significant fade in tradeable data (p=0.35). Mean session after gap-up = -0.08%.
   - D: 2nd-order (yesterday DAY, today GAP) -> session: not significant 2015+ (p=0.13); weak 1996+ (DOWN+GD -> session down 56%).
   - E: full gap fill by close: 36% after gap-up, 30% after gap-down (p=0.006) - gaps mostly hold.
   - Official-file gap stats differ (61% gap-up, 301 zero gaps): close-average artifact again. Trust the minute-bar numbers.
   - Per-year check: gap-up rate 60-77% and session-up <53% in EVERY year 2015-2024 => structural, not one regime.
     Weakening in 2025 (57%) and reversed in 2026 YTD (46%, 89 days). Gap distribution skew -2.3: many small gap-ups, rare big gap-downs.
     Cumulative 2015-2026, before costs: overnight-only +2053%, session-only -87%, buy&hold +186%.
     Mean gap 0.112%/day vs round-trip cost ~0.10%+ => cost check decides everything; "overnight-only" is NOT yet a strategy.
   - Footnote: 15 days with <300 bars dropped, so ~15 gaps span two sessions. Negligible; fix in backtest step.

3. Overnight backtest with costs -> 04_overnight_backtest.py (results/04_overnight_backtest.md)
   - Before costs overnight_all = +1983% vs buy&hold +177%. At 0.05%/side it is +28%; breakeven cost 0.055%/side. OOS 2022+: -34%, breakeven 0.032%.
     => the raw overnight anomaly is not tradeable for a retail account and has decayed since 2022.
   - overnight_after_up (in-sample filter, from Table A): at 0.05%/side +77%, Sharpe 0.76, maxDD -19%; OOS 2022+: +17%, Sharpe 0.64, maxDD -7.6%, breakeven 0.065%/side.
     Fewer trades (1475), higher mean gap (0.14%). Underperforms buy&hold on return, beats it on drawdown.
   - KEY CHECK: Table A on 2015-2021 alone is NOT significant (UP->GU 72.6% vs DOWN->GU 69.2%, p=0.14). The full-sample effect is driven by 2022+.
     So the up-day filter was invisible before 2022 and its 2022+ numbers are in-sample (hindsight). No validated edge yet.
     Only honest test: forward-test on data after 2026-05 (dataset updates weekly). Buy&hold benchmark fixed to use consecutive valid closes (+186%).
   - session_only: -99%. Buy&hold ignores costs.
4. Order selection -> 05_order_selection.py (results/05_order_selection.md)
   - DAY direction 2015+ (tradeable): BIC picks order 1 (barely), AIC order 3. OOS log-loss: no order clearly beats order 0 (all ~0.692 vs ln2=0.693).
   - DAY direction 1996+ (official): AIC and BIC both pick order 1; order 1 beats order 0 OOS (0.6863 vs 0.6899). Artifact caveat.
   - Joint 4-state (gap x session): BIC picks order 0; order 2 already has rows with 59 obs, order 3 rows with 4 obs. Nothing beats order 0 OOS.
   => Answer to "how many steps back": 1 at most for direction; extra lags of direction add nothing; extra STATES cost more than they give.

5. Gap-size bands -> 06_gap_size_bands.py (bands: <-0.5, -0.5..-0.1, +/-0.1, 0.1..0.5, >0.5 %)
   - Gap SIZE matters where gap DIRECTION did not: big gaps either way -> session up more often (BIG_DN 54.6%, BIG_UP 52.6% vs base 46.9%, p=0.002).
     BIG_DN is the only band with a positive mean session (+0.08%): an intraday bounce after big gap-downs (n=218, margin +/-6.6 pts -> borderline).
   - Small gaps (the most common, 1,154 SMALL_UP days) fade slightly: session up only 43.8%.
   - Big gaps rarely fill fully by the close (14% / 19%) vs 34% base. FLAT row is tautological (tiny gap -> fill is a coin toss).
   - Gap band says nothing about tomorrow's gap direction (p=0.30).
   - Window demo: last 2y / 1y / 6m -> nothing significant; row margins 9-29 pts. Shows why 6-month matrices cannot be trusted.

6. Same analysis on the LAST 2 YEARS only (run_all.py --start 2024-05-15; 2024-05-15 -> 2026-05-14, ~490 days)
   - 01: P(UP|UP)=52.5%, P(UP|DOWN)=47.6%, base 50.0%, p=0.32 -> no day-to-day memory; up/down is a coin flip now (was 53% up).
   - 03: gap up 56.6% (was 67%), session up 46.6%, mean gap +0.046%/day (was +0.111%). Overnight edge more than halved.
         Day UP -> gap up 62% vs 50% after DOWN (p=0.01, margin +/-6) is the only significant leg effect left. Gap->session, 2nd-order, fill: nothing.
   - 04: buy&hold +6.8% (2y); overnight_all -24% at 0.05%/side, breakeven 0.023%/side; after-up +1%; session -48%.
         Last 30% of window (2025-10-07+): every rule negative, market itself -5%. The overnight anomaly is gone in this window.
   - 05: BIC picks order 0 on every series; no order beats order 0 out of sample. Zero usable memory in direction.
   - 06: gap size -> session direction not significant (36-39 big-gap days, margins 16 pts). Big gaps almost never fully fill (3% / 5%, p<0.0001):
         the one gap finding that holds in both windows (full sample 14% / 19%).
   => Regime shift confirmed: the 2015-2024 overnight drift and 1-day momentum have faded. Only "big gaps hold" survives.

7. Joint gap/session state lookup -> 07_joint_state_lookup.py  (state = GAP/SESSION, gap first because it happens first; 3 bands each; --k previous days; --query one history)
   - k=0: 9 states, all >=168 days. Strongest rows: UP/UP (session up after gap up) -> tomorrow gap up 73% (+6 vs base 67%), day up 62% (+9).
     UP/DN (gap up faded to a down session) -> tomorrow gap up only 62% (-5), the only state with a non-negative mean session (+0.00%).
     Two-stage: after ANY state, if tomorrow gaps up, day-up is 54-73%; if tomorrow gaps down, day-up is 24-36% -> the gap is most of the day.
   - k=1: 81 states, only 14 have >=50 days. Not usable with magnitude bands on 2,800 days; the query mode shows the margins (+/-14 pts at n=47).
   - Label order was session/gap until 2026-09-10; flipped to gap/session at user's request. Numbers unchanged, only names swapped.
8. Rolling window -> 08_rolling_window.py (250-day window, quarterly rows; --plot writes results/08_rolling_window.png on request)
   - gap-up share sat at 65-77% for every window ending 2016-2021, fell to ~55-60% through 2022-2025 and ~45-50% in 2026.
   - P(up|up)-P(up|down) spread swings between -10 and +15 pts window to window with +/- ~12: the 1-day memory is never visible in a single year.

9. Conditional session -> 09_conditional_session.py  (the 09:15 question: P(S_t | last h days, G_t); --h/--hist/--gap; notation G/S/D/X in README)
   - h=0, P(S_t | G_t): the gap barely moves the SESSION distribution (P(S=UP) 35.3% / 32.7% / 31.0% for gap DN/FLAT/UP)
     but it decides the DAY: P(D=UP) 24.6% / 47.2% / 67.2%. Restates step 2: the gap IS the day, the session is a coin flip.
   - h=1, P(S_t | X_t-1, G_t): 27 conditions, 14 with >=50 days. History significant ONLY inside gap UP (p=2e-06).
     DECOMPOSED: direction-only test p=0.13 (nothing), size-only test p=6e-07. So the state predicts VOLATILITY, not direction.
     Confirmed by |session| autocorr +0.251 vs signed session autocorr -0.071. This is ARCH/GARCH clustering, well known.
   - h=2: 242 conditions, only 7 with >=50 days. Magnitude bands + 2 days of history is not estimable on 2,800 days.
   - Best single row for a day trade: X_t-1=UP/UP & G_t=UP (317 days) -> P(D=UP) 73.8% +/-4.8, but mean session -0.10%:
     the whole gain is the gap you already missed. Same shape as the overnight anomaly.
   - Removed the coarse 2-band two-stage table from 07 (superseded by this script's 3-band version).
   - --hist/--gap query now also prints complements P(S not DN) / P(S not UP) / P(S not FLAT), the most likely single outcome,
     the matching dates when n<=40, AND the same question at every shallower history depth (backing off) so the user can see
     whether the deep condition adds anything. Worked example (UP/FLAT > DN/FLAT, gap UP): n=17, most likely S=UP at 35.3% +/-22.7
     vs 31.0% +/-2.3 knowing only the gap -> deep history adds nothing measurable.

10. Enumerate + rank -> 10_enumerate_rank.py  (all combinations; compound "not up"/"not down"; binomial multiple-testing guard; --plot)
   - h=2 with gap known: 243 possible conditions, only 7 reach 50 days (all require gap UP, since gap UP was 2/3 of days).
   - WINNER, survives multiple testing: C = {X_t-2=UP/UP, X_t-1=UP/UP, G_t=UP}, n=54.
       P(S=FLAT)=50.0% (base 30%, binom p=0.0016), P(D=UP)=87.0% (47/54; base for gap-UP days 67.2%, binom p=0.0008, expected# 0.005).
       mean day +0.561% = gap +0.440% + session +0.121%. The ONLY condition found with a positive mean session.
       Per-year D=UP: 100/83/86/50/100/82/100/75/100/-/100 - consistent. BUT zero occurrences in 2024 and 2026:
       the setup needs 3 straight gap-ups, which became rare as the gap-up rate fell 70% -> 55%. ~5 trades/year, and drying up.
   - Ranked by P(S != UP): {UP/UP, UP/FLAT, gap UP} 80.6% (n=72) is the strongest "do not expect a trending-up session".
   - Every other top row fails the multiple-testing guard (expected# >= 1): they are the luckiest of 7, not edges.
   - User's query C = {X_t-2=UP/FLAT, X_t-1=DN/FLAT, G_t=UP}: N(C)=17 days -> FLAT 35.3% +/-22.7. Anecdote, not a probability.
   - Gap-unknown mode (--no-gap): P(G_t=UP) ranges only 45-64% across the 14 populated 2-day histories -> history barely predicts the gap.

10. Case catalogue -> 10_all_cases.py  (plain-English rows; --query one case with its equation; --all prints the deep families)
   - Enumeration: 6 families, 364 conditions. Evening (gap unknown): E0=1, E1=9, E2=81. Morning (gap known): M0=3, M1=27, M2=243.
     With >=50 days: E1 9/9, M1 18/27, but E2 only 14/81 and M2 only 7/243. Deep history is not estimable on 2,789 days.
   - D_t here is 3-band (flat if |day| < 0.25%): base up 40.5%, flat 26.2%, down 33.3%. (Step 8 uses a 2-band D.)
   - Dominant structural fact: P(D=down | gap down) = 62.1% and P(D=up | gap down) = 17.1%; P(D=up | gap up) = 53.0%.
     But this is largely ARITHMETIC - the gap is part of the day - not a prediction. Baseline for M1/M2 rows was therefore
     changed to the same-gap M0 row, which isolates what history adds on top of the gap.
   - Multiple comparisons: 312 estimates checked at n>=50; ~16 would clear their own margin by chance. Every single row is a
     lead to forward-test, never a discovered edge. The script prints this warning itself.
   - Strongest surviving history effect: X_t-2=UP/UP, X_t-1=UP/UP, G_t=UP -> P(D=up) 74.1% vs 53.0% for gap-up alone (n=54, +/-11.7).
     One row out of 243; needs forward testing.

10. All cases in one table -> 10_all_cases.py (results/10_all_cases.md is THE analysis document; regenerate with --save)
   - Restructured 2026-09-10 to match the two real decision points, history cumulative:
       G0-G3 asked at today's close  -> predict G(t+1)   known: nothing / X(t) / X(t-1),X(t) / X(t-2),X(t-1),X(t)
       S0-S3 asked at 09:15 tomorrow -> predict S(t+1)   same, plus G(t+1) on screen
     3,280 cases possible. Reliable (>=50 days): G0 1, G1 9, G2 14, G3 0, S0 3, S1 18, S2 7, S3 0.
     G3 (729 cases) and S3 (2,187) have ZERO reliable rows -> 3 days of history is not estimable on 2,789 days. Hard wall.
   - Six events scored per case (UP/FLAT/DN/not UP/not DN/not FLAT) so option-selling cases are covered, ranked by
     Wilson score lower bound ("95% low") rather than raw probability, plus edge vs the unconditional base rate.
   - Unfiltered doc: results/10_all_cases_unfiltered.md (--min-n 1 --out ...). 2,192 cases.
     NOISE PROOF from it: 1,176 cases show 100% probability and every one was seen on 1-2 days; their best Wilson low is 34.2%.
     By contrast the 500+ day bucket has max raw 80.6% and Wilson low 79.1%. Raw percentages at small n are pure noise.
   - Base rates to beat (all days): G not FLAT 80.6%, G not DN 75.9%, G UP 56.5%; S not UP 67.6%, S not DN 62.3%, S DN 37.7%.
   - RULE (user, 2026-09-10): every case predicts ONLY the next unknown event. Gap not yet seen -> predict G(t) only.
     Gap seen -> predict S(t) only. D(t) is opt-in (--show-day / --show-later in steps 6, 8, 9). Applied to 07, 09, 10.
   - CAREFUL WITH WORDS: S(t)=DN means below TODAY'S OPEN. D(t)=DN means below YESTERDAY'S CLOSE. Different numbers.
     After a gap DN: S(t)=DN is 37.9% but D(t)=DN is 62.1%. Never say "the day was down" without saying which measure.
   - With gap known, the session distribution barely moves: P(S=DN) is 37.9 / 36.3 / 38.1% for gap DN / FLAT / UP.
     The gap tells you almost nothing about the session that follows it.
   - Best gap forecast: yesterday gapped up then rose -> today gaps up 65.0% +/-4.2 (488 days) vs base 56.5%.
   - Top row overall: X_t-2=UP/UP, X_t-1=UP/UP, G_t=UP -> P(D=UP) 74.1% but n=54, +/-11.7. Two-day histories all have wide margins.
   - Deleted 10_full_enumeration.py, 10_enumerate_rank.py and their outputs on 2026-09-10 (duplicates of this script, user's call).


11. Forward test -> 11_forward_test.py (2026-09-10)
   - Kaggle is STILL on version 18; minute file ends 2026-05-15, daily 2026-05-19. No new Kaggle data since May.
     Filled the gap with Yahoo ^NSEI daily (data/NIFTY 50_day_yahoo.csv, --refresh re-downloads). Yahoo == Kaggle daily to the paisa
     (median diff 0.00 on open AND close over 2,786 overlapping days) => Yahoo carries the OFFICIAL averaged close, not the last print.
     Yahoo vs minute-bar close: median 6.6 pts apart; the (G,S) label differs on 17.1% of days. So never splice Yahoo onto a minute-bar finding.
   - The case DOES exist on official prices in-sample, stronger than on minute bars: 96/110 = 87.3% [79.8-92.3] vs 69.9% base, edge +17.4
     (minute bars: 89/107 = 83.2%, edge +13.1). So the finding is not a minute-bar artifact.
   - FORWARD RESULT 2026-05-20 to 2026-09-10 (80 trading days): condition fired 3 times, event hit 3/3 = 100%, CI 43.8-100.
     Binomial p vs this window's 57.5% base = 0.19. NOT significant. 3 hits is what luck produces one time in five.
     One of the 3 cleared the 0.25% threshold by only 0.03 pts, so it is threshold-fragile too.
   - POWER: ~46 occurrences needed for an 80%-power test of a +17.4 pt edge. At 3.9% firing rate that is ~1,180 days, about 5 years.
     80 days gave 7% of what a decision needs. VERDICT: not confirmed, not rejected. Re-run periodically with --refresh.

11. HOLDOUT TEST -> 11_holdout_test.py  (--sweep for the multi-split summary). THE MOST IMPORTANT RESULT SO FAR.
   - Kaggle dataset still v18, ends 2026-05-15, so a true forward test is IMPOSSIBLE today. Re-run with --split moved once it updates.
   - Design: probabilities AND the winning event are chosen on TRAIN only; TEST is scored blind. Every case, not a hand-picked few.
   - Sweep over 5 split dates (2020-2024):
       sign survival 50-78% (coin flip = 50%), mean edge 5.4 pts in train -> 2.4 pts in test,
       probabilities drift DOWN 6.2 pts on average, correlation(train edge, test edge) significant in only 1 of 5 splits.
   - CONCLUSION: no case validated. Edges shrink by more than half out of sample and the sign survives barely better than chance.
     Train probabilities are systematically optimistic: when train says 84%, expect ~72%.
   - The straddle candidate (today gap DN session UP; tomorrow gap UP -> session not FLAT) COLLAPSED:
     train 89.7% -> test 64.3%, drift -25 pts on 28 test days. Do not trade it.
   - Direction check: in the not-FLAT cases the UP and DN shares are close in both halves, so they are genuinely
     non-directional. But the not-FLAT rate itself fell sharply in 2023-2026 -> absolute FLAT thresholds make every
     not-FLAT case decay together when volatility falls. This is the argument for VOLATILITY-SCALED bands (parked item 1).
12. Doc formatting: tables over 200 rows are split into one section per family (10_all_cases_unfiltered.md was unreadable as one slab).

13. NULL BENCHMARK -> 12_null_benchmark.py (results/12_null_benchmark.md). Seed 7, 300 reps, deterministic.
   THE PROJECT'S BOTTOM LINE. Runs the identical step-9 search on fake histories with the same band shares but no memory.
   - iid null:   mean 51.6 reliable cases (real 53), mean largest edge 13.03 pts (real 13.12), P(noise beats real max) = 0.44
   - block null (20-day blocks, keeps the +0.25 |session| autocorrelation): mean largest edge 18.59 pts, P(noise beats real max) = 0.98
   - Honest bar for the BEST case in an enumeration: 17.4 pts (iid) or 24.3 pts (block). The project's best is 13.1 pts.
   => The entire step-9 enumeration produced nothing distinguishable from noise. Independently confirms research/evidence-audit.md
      (which got null max 13.2, P=0.45 by a different route). A warning to this effect is now printed at the top of step 9's output.
   - The bar only applies when you pick the winner AFTER looking. A single pre-registered case is judged by an ordinary test.

14. KILL TEST -> 13_kill_test.py (results/13_kill_test.md). THE CASE IS DEAD, CONCLUSIVELY.
   Frozen hypothesis: X(t-1)=DN/UP and G(t)=UP -> S(t) not FLAT. Pass = edge >=8 pts, one-sided p<0.05, n>=50.
   Tested on 7 instruments outside the discovery set: PASS on NIFTY FMCG (+8.8, p=0.023) and NIFTY AUTO (+8.9, p=0.007). FAIL on
   NIFTY BANK (+5.7), IT (-0.7), PHARMA (+2.3), METAL (+3.0), SENSEX (+5.7, p=0.007 but under the bar). 2 of 7.
   THE CONTROL SETTLES IT: the mirror-image condition (X(t-1)=UP/DN and G(t)=DN), which has no reason to work, ALSO passes 2 of 7 -
   NIFTY IT +9.0 (p=0.003) and NIFTY AUTO +9.8 (p=0.0007). AUTO passes BOTH ways and the mirror scores HIGHER than the real case.
   Verified independently: AUTO real +8.9 vs mirror +9.8; IT real -0.7 vs mirror +9.0.
   => The condition has no directional content. What it detects is volatility clustering: after any big-gap day the session tends
      to be big too, whichever way the condition points. Correlations with NIFTY 50: SENSEX 0.99, BANK 0.89, AUTO 0.81, METAL 0.71,
      FMCG 0.66, IT 0.60, PHARMA 0.54 - so SENSEX was nearly the same test again, and it failed.
   Sensex needed 20 artefact days removed (Yahoo backfills the open from the prior close on some old rows).
15. Simple report -> 14_simple_report.py, and 15_today.py for the current state. Built to the user's format spec, see the memory note.
16. Freeze in 15_today.py (2026-09-11). User asked: "should we keep one set of data for forward testing?" Yes. Before this,
   15_today.py counted its odds from every Yahoo row up to the as-of date, so each --refresh quietly folded new days into the
   training counts. Now: --freeze-at (default 2026-05-15 = 11_forward_test.SPLIT) caps the counts; the current state is read
   from the newest complete row. --freeze-at none restores the in-sample lookup. Frozen counts: 2,797 days / 2,795 pairs;
   83 forward days as of 2026-09-11. Difference vs unfrozen is small (X(t)=DN/UP -> gap UP 53.1% frozen vs 52.8% all).
   LIVE-PRICE GUARD: a --refresh at 14:43 IST on 2026-09-11 saved close 23,436.20; the final close was 23,398.10. Yahoo serves a
   running quote until the official close is published. The script now drops the newest row when it is today's date and the
   IST clock is before 16:00, and prints the run time. Re-refreshed after close; the snapshot now holds the final bar.
   What "re-run through today" means: Kaggle files are untouched. --refresh appends new daily bars to the separate Yahoo
   snapshot only. The Kaggle set through 2026-05-15 is the training set; Yahoo rows after it are the forward-test set.
   2026-09-11 observation: gap -0.884% (DN, least likely band at 23.1%), session +0.549% (UP). State X(t)=DN/UP, X(t-1)=FLAT/FLAT.
   Stray file data/NIFTY 50_day_yahoo.csv was created outside this session; not used by any script; flagged for the user.
17. 15-minute timeframe -> 16_intraday_15min.py, results/16_intraday_15min.md (2026-09-11, Kaggle 15-minute file, so NOT
   comparable to the Yahoo-based steps 11 and 15). 69,898 bars / 2,796 days; TRAIN before 2024 (55,273 bars), TEST 2024+ (14,625).
   FLAT chosen on TRAIN so 30% of bars are FLAT: +/-0.037%.
   - The sample-size wall does go away: thinnest two-bar row has 4,697 cases vs ~50 days on daily data.
   - A direction edge exists: after a DN bar, next bar UP 37.9% vs base 35.2% (+2.7 pts TRAIN, +3.9 TEST); DN>DN -> UP +4.6 / +5.3.
     Null = permute each time slot ACROSS days (keeps time-of-day seasonality, breaks within-day sequence): 95th pct 0.7 / 1.7 pts
     TRAIN, 1.5 / 3.4 TEST; 0/100 shuffles matched the real edge. So the counts carry real memory.
   - But it is worth nothing in money: mean |move| per bar 0.100% TRAIN / 0.089% TEST vs 0.10% round-trip cost; break-even tilt
     would be 100 pts, real tilt 3-5 pts. Best gross gain anywhere (short the 09:15 bar) +0.0475% TRAIN, +0.0253% TEST = half the cost.
   - First bar -> rest of day: +2.3 pts (p=0.06) TRAIN, +1.1 (p=0.67) TEST. Noise. First hour: +3.5 (p=0.004) TRAIN, +2.0 (p=0.39) TEST.
   - What does persist at 15 min is SIZE: |return| lag-1 autocorrelation +0.318 TRAIN / +0.301 TEST; 09:15 bar averages 0.221% abs
     move vs ~0.08% midday (U-shape). Use, if anything, as a volatility filter for the daily work, not for direction.
   Advisor note applied mid-build: a within-day shuffle would have destroyed seasonality and made the null too easy to beat.
18. Opening range / 50% midpoint -> 18_opening_range.py, results/18_opening_range.md (2026-09-11, user's point 2, the "MS trading
   analysis" rule). 1-minute Kaggle, TRAIN 2,208 days before 2024 / TEST 583 days, 0.10% round trip, 50 slot-shuffled nulls.
   Midpoint rule (N=5/15/30, with/without stop, exit 10:15 or 15:15), bounce version, plain ORB, hold control: NO variant has positive
   net anywhere. Best TRAIN gross (ORB with stop, exit 15:15) +0.021/+0.038/+0.050% -> net -0.080/-0.062/-0.050; TEST net
   -0.112/-0.078/-0.076 (t -5.6/-3.7/-3.7). Hold control net -0.10..-0.14: NIFTY intraday drift is negative, so rules "beat being
   long" by losing less. 9/36 variants above the null on TRAIN, 1/36 on TEST, 0 in both.
   First hour -> rest of day: UP->UP 367/660 (55.6%), DN->DN 496/883 (56.2%), p=2.8e-05 TRAIN; p=0.33 TEST. Gap UP -> first hour DN
   646/1124 (57.5%) TRAIN, 133/225 (59.1%) TEST, mean -0.077/-0.081%: a partial gap fade, under cost.
   Literature: Zarattini & Aziz 2023 (QQQ ORB) earn from a 10R fat-tail TARGET, 24% win rate, not from calling direction.
19. ICT / FVG / PO3 / consolidation breakout -> 19_intraday_patterns.py, results/19_intraday_patterns.md (2026-09-11, point 5).
   Pre-registered definitions, entries at bar close (no intrabar look-ahead), 15-min K=8 R=4 and 5-min K=24 R=12, 30 slot-permuted nulls.
   Net per trade TRAIN/TEST: P1 box breakout -0.077/-0.101; P2 failed breakout (PO3) -0.104/-0.093; P3 FVG -0.088/-0.094;
   P4 inverse FVG -0.120/-0.045 (63 trades); P5 control -0.113/-0.106. 5-min: same picture. P3 has a real UP tilt (+4.8 ±3.0 TRAIN,
   +8.0 ±5.7 TEST) worth a tenth of the cost. 6 variants -> bar = max over 6 nulls; nothing clears in both periods.
   No peer-reviewed FVG/PO3/ICT literature exists; one practitioner backtest attributes the FVG "edge" to intrabar look-ahead.
   HOLDOUT SPENT: the 2024+ Kaggle window has now been read by steps 16, 18 and 19. New intraday ideas need the Yahoo forward set or
   a new holdout date.
20. Regime check (point 3, no files; scratch only). Market changed in ONE place: the overnight leg. Banded gap UP 52.9% (2020-23) ->
   40.0% (2024+), chi2 p=2e-10; mean overnight +0.13 -> +0.05 %/day; P(session not FLAT | gap UP) 72.5 -> 61.2. Session bands did not
   move (p>=0.35). Change points: gap UP 2020-03 (+), 2021-07 (-), 2024-12 (-, unreverted); |session| 2016-12, 2020-01, 2021-02,
   2022-10; the 2023 session-DN drop is the fixed ±0.25% band absorbing more days when vol halved -> vol-scaled bands, not a shorter
   window. Same enumeration on 2024+ (580 days): best real edge 16.6 vs noise mean 16.2 (95th 23.3). Verdict: report full sample
   and 2022+/2024+ side by side, never one alone; a row visible only in the short window is not a finding.
21. Single stocks (point 1, no files) and thematic/options/ML (point 4, no files): see research/roadmap.md.
22. Roadmap -> research/roadmap.md (2026-09-11). Thesis: index direction is not the edge; the candidates are (a) low-turnover
   calendar (turn-of-month, row 17), (b) positive-carry option structures (short put / deep ITM, rows 29), (c) volatility size
   (row 30). Strategy registry with 13 killed rows and 7 proposed (17, 20-25, 26, 27, 28, 29, 30). Reserved numbers: do not reuse.
   Ranked next: 17 turn-of-month -> 27 conditional overnight entered at 15:15 -> 30 volatility forecast for premium selling.
   Row 27 needs its own 15:15 collector writing a separate file; never use 15_today.py --refresh for it (live quote would be
   stored as a close, and the 16:00 guard would then drop it). Relabel figures: 17.1% = joint GAP/SESSION label, 11.5% = gap band.
23. First gate run (2026-09-12): rows 17, 27, 30, 31, 32 built and graded against criteria written in research/roadmap.md beforehand.
   17 turn-of-month (17_turn_of_month.py): OOS 2015+ 136 events, gross +0.499 / net +0.399 / net+carry +0.266 %/event, t 2.11,
      bootstrap p 0.019, without 2021 +0.283 (t 1.46), positive years 7/12 = 58.3% (63.6% on complete years). Gates i-iii PASS, iv FAIL.
      2024+ 28 events -0.26 net. Secondary T-4..T+3: net +0.710, t 3.34, REPORTED ONLY, never switched to. Official vs 15:29 close
      differs -0.025 %/event: averaging artefact negligible over 5 sessions. SURVIVES thinly; instrument choice open (row 29).
   27 overnight at 15:15 (27_overnight_1515.py, 27_collect_1515.py): 15:15 vs 15:29 sign label differs 4.1% of nights (the 12.4%
      figure was the 3-band gap label), edge difference ~0. D>0 nights net +0.0525 %/night 2015-21 (t 2.35), +0.0247 2022+, +0.0013
      since 2024 (293 nights). Post-2022 gap between D>0 and D<=0 nights is D<=0 turning negative (-0.1055, t -3.67). t=2 needs
      674-1,808 nights, so the 250-night rule cannot resolve it. Collector works (yfinance 1m ^NSEI has a 15:15 bar; 375 bars/day),
      writes data/NIFTY 50_1515.csv, idempotent, skips today before 16:00 IST. Command: .venv/bin/python 27_collect_1515.py once a
      day after 16:00 IST. NOT in run_all (network). Grade NOT YET TESTABLE.
   30 vol forecast (30_vol_forecast.py, data/INDIA VIX_yahoo_daily.csv 2008-03-03..): TEST 2024+ log-loss base 1.0986, VIX-alone
      1.0476, RV20 1.0773, full 1.0501 (full-VIX +0.0025, CI [-0.0037,+0.0089]). 1-day short ATM straddle at 0.10%/leg loses in every
      sizing (-0.067..-0.093 %/day). IV-RV gap +0.107 %/day before cost = variance premium; break-even ~0.054%/leg. FAIL.
   31 rolling persistence (31_rolling_persistence.py): 23 rules, 229,739 trades. Spearman between adjacent windows +0.20/+0.23/+0.31
      (W=2/3/6) but a stationary null (shuffle each rule's window results over time) reproduces it (P 0.05/0.26/0.67). Trailing-best pick
      next month: gross +0.03, net -0.07 %/trade every W; "stop when it stops" no better; all-history pick beats trailing at every W.
      Most-picked rule = short the 09:15 bar (28% of months). Criterion PASS (less bad than random), NOT A STRATEGY.
   32 HMM (32_hmm_regimes.py, from-scratch numpy Baum-Welch, synthetic recovery 93.8% state match): K=2 calm sd 0.86% share 70% /
      wild sd 2.24% share 30%; K=3 BIC best. |move| log-loss 2015+: K=3 1.0164 vs RV20 1.0069 (loses), base 1.0986; 2024+: K=3 1.0173
      vs RV20 1.0337 (wins). Direction worse than base rate every period. FAIL: a volatility detector no better than 20-day RV.
   Registered 17, 27, 30, 31, 32 in run_all.py (not the collector). Registry result/status columns filled; "Review 2026-09-12" appended.
24. Readability fix (2026-09-12, user complaint about 17_turn_of_month.md): GLOSSARY.md written (every term, plain words, one project
   example each); "Report template" section added above (row sentence + one line per column before each table, "What this table says:"
   after, gates in prose, terms glossed on first use). 17_turn_of_month.py report text rewritten to the template; calculations and all
   numbers byte-identical (OOS +0.499 gross / +0.399 net / t 2.11 / p 0.0185 / 7/12 years). Older reports (10-16, 18, 19, 27, 30-32) still
   use the old style; rewrite on request, numbers unchanged. Rows 33 (first-candle option scalp) and 34 (pockets across stocks) added to the
   registry before their data was read; both building.
25. Second gate (2026-09-12): 33 first-candle option scalp FAIL both halves (see registry row 33; break-even win rate ~36% vs realised 35%,
   stop hit 54% at ~9% of premium; 09:15-09:54 collector widened to 40 bars so forward trades can be scored; 7 days stored).
   34 pockets on 181 stocks + NIFTY (data/stocks/, Kaggle bhavesh09, 31 MB; 19 stocks excluded for unadjusted jumps; 82 stock-years under
   Rs 10 dropped): pockets median 2/3/4 months at W=6/12/24, months left after detection -4/-9/-20, 12-15% of pockets outlive W. Conditional
   next-period net beats unconditional and block null at W=6/12 (gap +1.4/+0.9 %/mo) not W=24; top-20 cross-section +9.4 %/mo BUT 96-98% of
   picks are R2/R3 (overnight, gap fade), and R3 is +0.82%/day in the thinnest stock-years 2001-10, +0.04% in liquid 2011-22, -0.002% on
   NIFTY: opening-print noise, not an edge; no single-stock spread is in any "net". Best real trailing-12m t 11.53 vs block-null bar 10.45.
   FAIL all W: the pocket ends before the window can see it. Literature (pockets-literature.md) predicted exactly this.
   Registered 33 and 34 in run_all.py (34 needs data/stocks/ present; ~4 min).
26. Screenshot research (2026-09-14, user's request): research/baum-hmm.md (Baum's 1972 Inequalities III chapter, the two equations symbol by
   symbol, forward algorithm and Baum-Welch, a hand-workable toy, why file 32 failed, seven ranked upgrades), research/medallion-cornell.md
   (Cornell's SSRN paper plus the Guo & Liu rebuttal, the documented trading record, the edge arithmetic), research/black-scholes.md (the three
   screenshots as one derivation, the legend filled in, the Greeks, where the model breaks on NIFTY). All three web-sourced; baum-hmm.md got a
   dedicated citation-verification pass.
   KEY FACTS WORTH KEEPING: Baum's inequality predates Dempster-Laird-Rubin's EM paper by seven years and the priority is argued in print by both
   sides in the 1977 JRSS-B discussion (DLR pp. 3, 10, 29, 34). Welch's own 2003 Shannon Lecture never mentions cryptanalysis (full-issue grep,
   zero hits); the codebreaking origin comes from the obituary. No source documents Renaissance trading an HMM at any frequency; the recorded turn
   is that Baum abandoned mathematical trading for fundamental analysis and Simons recruited James Ax instead (Zuckerman p. 25). Brown and Mercer
   joined in 1993 from IBM Research.
   INDEPENDENT EVIDENCE THAT MATCHES OUR FILE 32 FAIL: Shu, Yu & Mulvey 2024 (arXiv 2402.05272) ran a plain Gaussian HMM regime strategy on the
   S&P 500, DAX and Nikkei 1990-2023 at 10bps a side: turnover 141-290%/yr and it UNDERPERFORMS buy-and-hold on the S&P (8.5 vs 10.2) and DAX
   (6.4 vs 6.8). The one positive published result (Bulla et al. 2011) needed a median filter cutting switches 50-65%, its gain is a 41%
   volatility cut, and its S&P return edge of ~18.5bps/yr dies near 20bps one-way. Dacco & Satchell 1999 explain why: small misclassification at
   the turning points destroys the advantage. No study tests regime switching on Indian equities net of Indian costs.
   THE SHARPE LAW, the most useful thing in medallion-cornell.md: annual Sharpe ~ (edge per bet / its spread) x sqrt(bets per year). Medallion
   0.015 x sqrt(~30m trades) -> above 2. Turn-of-month is 0.181 per event, TWELVE TIMES better per bet, but fires 11.3 times a year -> 0.61. The
   project's binding constraint is bets per year, not signal quality.
27. Third gate (2026-09-14): 29_structures.py settles the instrument question for turn-of-month -> FRONT-MONTH FUTURES (+2.14% per rupee of margin
   per event at 13% margin, Rs 2,390/lot of 75, worst event -37.1%); short ATM put is the lower-drawdown fallback (+1.70%, worst -24.5%, but delta
   0.45 and ~23% of its profit is premium earned on any five days per the 1,450-block control). The ATM call leads on profit per rupee (+5.46%) with
   a NEGATIVE median event and t 0.89: leverage, not edge. 2024+ (28 events): all seven structures negative; only the two short puts keep a
   positive median. Calendar bug found and fixed before file 35: the last monthly expiry falls past the end of NIFTY 50_day.csv and the naive
   step-back rule invented an expiry 7 days early; such events are now dropped (133 of 136 priced).
   35_monthly_strangle.py: rule frozen in the header and dated before one run. +Rs 736/month, 102/135 wins, t 0.39, bootstrap p 0.19, worst month
   -Rs 173,506 (Mar 2020), drawdown -Rs 189,328 vs total profit +Rs 99,342. FAIL 4 of 5 gates.
   COST-MODEL FINDING, REOPENS ROW 30: file 35 charged 1.5% of premium (Rs 133 against Rs 8,841 collected) and cost was no longer the binding
   constraint. File 30 charged 0.10% of SPOT per leg against a straddle whose premium was 0.726% of spot = about 28% of premium, roughly ten times a
   realistic options cost. File 30's FAIL is therefore partly an artefact of charging index costs to an options trade. New row 36 re-scores the
   short-volatility line at 1.5% and 3.0% of premium, only on dates where an option of that tenor actually existed. NOT YET RUN.
28. Medallion vs market regime (2026-09-15, coordinator, scratch only; Medallion year table from research/medallion-cornell.md, S&P 500 and
   VIX from yfinance). GROSS return vs S&P annual return: Spearman -0.43 (n=31, p=0.01); mean gross 86.2% in the 9 S&P down years vs 57.8% in
   the 22 up years. GROSS vs mean VIX: -0.06 (p 0.74); vs S&P realised vol: +0.01 (p 0.96); high-vol years 71.0% vs low-vol 60.9%, not
   significant. Restricted to 2003-2018 (stable fee regime, capped book): vs S&P -0.14 (p 0.61). So the user's item-12 instinct holds on
   DIRECTION over the full sample (driven by 2000-02 and 2008), not on volatility; and it fades in the capped era. Net returns give the same
   sign (-0.31) but are distorted by the 2001-02 fee rise. Cornell's own regression beta about -1.0 is consistent.
   Costs verified 2026-09-15 on zerodha.com/charges: futures STT 0.05% on SELL (confirms the 6.1bp statutory round trip), NSE 0.00183%/side,
   stamp 0.002% buy; OPTIONS STT 0.15% on sell on premium (NOT 0.0625%), NSE 0.03553% on premium, stamp 0.003% buy, Rs 20/order.
   Rows 36 and 37 registered before their data was read; both building.
29. 36_short_vol_rescore.py (2026-09-15): weekly ATM straddle held to expiry, Feb 2019 on, TRAIN 252 / TEST 124 weeks. TEST +0.186%/wk
   t 2.15 at 1.5% of premium, +0.165% t 1.91 at 3.0%; wins 82/124; worst week 2020-03-13 -Rs 88,471 (3.3x premium); drawdown Rs 90,937 = 6-7
   months of profit. Gate needs t>2 at BOTH costs -> FAIL by 0.09. Sqrt-of-time: predicted gross gap +0.206%/wk, actual +0.207%. Monthly:
   t 0.37/0.27, FAIL. Hypothetical one-day at 1.5%: +0.096%/day t 4.02 (premium 0.726 / payout 0.619 match file 30 exactly) -> file 30's
   cost FAIL was the cost model. Statutory options round trip = 0.38% of weekly premium (STT 0.15% on sell from 1 Apr 2026, NSE 0.03553%,
   Rs 40 brokerage); 1.5%/3.0% are 4x/8x that. Assumptions: margin 13% of notional; India VIX (30-day) used to price 4-day options ignores
   term structure. Power: t=2 at 3.0% needs ~135 weeks. NEXT = forward ledger of weekly straddles, rule frozen, no tuning.
30. research/renaissance-people-and-papers.md (2026-09-15): 15 named Renaissance scientists with verifiable public records; public papers
   only, no personal data. Read first: Baum 1972 (free scan), Brown/Della Pietra/Della Pietra/Mercer 1993 (EM on a large hidden-structure
   model, free on ACL Anthology), Berger/Della Pietra/Della Pietra 1996 (maximum entropy = combining many weak features under one principle,
   the closest published shape to Simons' "many subtle anomalies"). Six recurring methods: HMM+EM, max-entropy/log-linear, n-gram and
   class-based sequence models, error-correcting codes / signal-from-noise, Bayesian estimation on very large data, careful data cleaning.
   None of them published trading research. Brown & Mercer's IBM speech/translation background now VERIFIED (ACL Anthology); baum-hmm.md
   patched accordingly. The IDA market paper has a publicly described title ("Probabilistic Models for and Prediction of Stock Market
   Behavior", Simons, Baum + two unnamed, via Zuckerman) but remains unverified and undated; the "1964" is unconfirmed.
   SUPERSEDED 2026-09-17: the IDA market paper is now verified from a PRIMARY source. Reference [3] of Baum, Petrie, Soules & Weiss 1970 cites
   "Baum, Gaines, Petrie, Simons, Probabilistic models for stock market behavior" - four authors including a Gaines that Zuckerman's retelling
   omits, and a different title from the one in circulation. See research/baum-papers-read.md.
31. 37_cross_sectional_reversal.py (2026-09-15): 181 stocks, close-to-close only, missing days not forward-filled, OOS 2015-2022-02.
   Gross annual Sharpe OOS: A1 (1d sort/1d hold) -0.21, A5 0.81, B1 0.61, B5 (5d/5d) 0.87; in-sample 2.02 for B5. Bet win rate 51.6%.
   B5: edge/bet +0.110%, spread 6.11%, ratio 0.018, ~8,500 overlapping bets/yr; Sharpe law predicts 1.66, realised 0.87 -> same-day bets
   correlated; effective N far below nominal. Break-even 0.143% RT vs verified statutory+brokerage 0.083% (Rs 20 on Rs 1 lakh; statutory-only
   0.0355%; delivery schedule 0.238%). Net Sharpe B5: 0.37 statutory, 0.26 at 0.10% gate, 1.82 earning the spread; A1: -2.10 / -2.50 / +3.39.
   Decile curve: 1-day sort does NOT revert next day (D1-D10 -0.019%) but reverts over days 1-5 (+0.117%); 5-day sort slopes right way both.
   High-vol years in-sample Sharpe 2.58 vs 1.34; 2008 = 3.61; 2020 = 0.95. Dropping |sort-day return|>20% raises the edge (+0.126%): not a
   corporate-action artefact. Long-only bottom decile beats owning all stocks by +0.021% gross, -0.022% after delivery cost. Survivorship
   (2022 list) flatters everything. One coding bug (hold-5 book-active check) fixed after first run, named in the report; no rule changed.
   GRADE CORRECTED SAME DAY: FAIL BOTH GATES. The 0.083% is the equity INTRADAY schedule; a 5-day hold is DELIVERY (STT 0.1% both sides,
   0.238% RT) so break-even 0.143% fails; and retail cannot short cash stocks overnight, so cash long-short is not implementable. Stock-futures
   version registered as row 38 (statutory 0.059% + explicit spread assumption; historical F&O universe from the F&O bhavcopy). Verdict on the
   user's vibration thesis: mechanism right, timescale wrong; daily version pays only
   the spread-earner; weekly reversal is real, 51.6%, and thin for a retail account.
32. research/tick-data-and-costs.md (2026-09-15). No broker API sells historical ticks; all give candles (Kite 1-min from ~2015, Rs 500/mo;
   Dhan 1/5/15/25/60-min 5 yrs, Rs 499/mo; Upstox/Angel/Fyers/the discount broker free, candles only). Live: Kite full mode 5+5 depth, 3,000
   instruments/socket, throttled to ~1 tick/s (2 for NIFTY) = a 1-second sample; Dhan 5-depth plus 20-level (50 instr.) and 200-level (1).
   A tick archive starts the day the recorder is switched on. Buying history: NSE Data & Analytics "Historical Order & Trade" (spec v1.19,
   2 Sep 2026), price on request; TickData (NSE since 2012) and LSEG licence-only. Storage: ~30k ticks/day per liquid future, 184-byte
   packets, 1 instrument ~1.5 GB/yr raw, 50 instruments ~75 GB raw / ~19 GB zstd. Kaggle 1-min NIFTY file is 1,048,739 rows / 57.6 MB.
   Medallion "1960s tick data" is an uncited blog phrase; secondary sources say Straus built a cleaned price database from the mid-1980s.
   COSTS RE-VERIFIED (NSE levies page updated 17 Apr 2026; circular FA64232 for exchange charges): futures STT sell 0.05% (from 1 Apr 2026),
   option premium sell STT 0.15%, exercised 0.15% of intrinsic; NSE txn Rs 1.73/lakh futures, Rs 35.03/lakh option premium. NIFTY futures
   round trip on a Rs 17-lakh lot: statutory Rs 961 = 0.0566%; with Rs 20x2 brokerage Rs 1,009 = 0.0593%. Earlier 0.061% slightly high;
   USE 0.059% (Zerodha/Dhan) or 0.057% (The discount broker). Broker choice moves futures by Rs 0-47 per round trip; the 0.10% gate stands with
   ~0.04 pts left for the unmeasured spread. Recorder design: Kite full mode, NIFTY+BANKNIFTY fronts + top-20 stock futures, Parquet/zstd
   per day, ~33 MB/day; enables a forward microstructure test in 6-12 months, no backtest before today.
33. research/medallion-what-they-traded.md (2026-09-15). Arithmetic: 100k executions / 8k names = 12.5/day; over a 2-day hold ~25 child
   orders per position and ~1 million position round trips a year (not 30 million bets). Strategy class = cross-sectional short-term reversal,
   1-5 days (six core papers read from working-paper PDFs). Lehmann 1990: losers +0.86-1.24%/wk gross, ~zero at 0.40% one-way (retail tier).
   Avramov-Chordia-Goyal 2006: 0.82%/wk long-short gross; large liquid losers 0.37%/wk vs 0.52% institutional round trip -> "not attainable
   after costs". Khandani-Lo 2007: all-stock daily contrarian 1.38%/day (1995) -> 0.13% (2007); LARGEST DECILE ~0 gross every year; Aug 7-9
   2007 -1.16/-2.83/-2.86% unleveraged. de Groot et al. 2011: 100-500 largest with throttled turnover 30-50 bp/wk net on institutional costs,
   capacity ~USD 150m. Nagel 2012: reversal 0.30%/day at traded prices, 0.18% at quote midpoints (the gap = bid-ask bounce only the quote-
   poster earns); +1 normalised VIX point adds +0.22 pp/day; large liquid stocks ~0 at low VIX, ~0.1%/day at high VIX.
   LAWSUIT (Dec 2003; Millennium paid $20m in 2007): per Judge Gammerman's redacted order the three strategies were (1) a POSIT order-matching
   probe to reveal information POSIT kept confidential (implemented, ITG countered, abandoned): execution/information; (2) an NYSE/Nasdaq
   limit-order-book strategy (never implemented, no detail); (3) swaps alleged to breach short-sale rules, type undisclosed: financing/
   regulatory. NO FORMULA FOR ANY IS PUBLIC. Renaissance denied all; no finding of fact.
   2020: the circulating "149% gross" fails the fee identity ((149-5)x0.56 = 80.6, not 76 net) and is excluded; only 76% net is documented.
   Open funds: RIEF holds 6-12 months, targets S&P +400-600bp, ~2.5:1; RIDA/RIDGE months to a year; capacity constraint, not a handicap.
   For this reader: a two-day cash hold costs ~22bp statutory (delivery STT 0.1% each side) against a documented large-cap gross of 0-0.2%/day.
34. research/video-what-winners-do.md + research/transcripts/mzdgrDCeozI_ex-tudor-quant-pm-no-new-idea-15-years.txt (2026-09-17). "Odds on
   Open", 2026-04-30, guest Tom Costello (ex-JPM/Moore/Tudor per his own account, unverified), 76 min, auto-captions via youtube-transcript-api
   (now in .venv). Winners: model other participants' incentives ("the antelope with a limp"); small systematic edge repeated, made boring;
   backtests are fiction, only audited live years count. Bottom 40%: treat the market as a casino and chase a trick that is "right all the time",
   his example being premium selling (the gamma trap = file 35 exactly); market-time risk on/off; walk the retail path mean reversion -> index arb
   -> momentum -> factors -> horizon hopping (= this registry's row history in order). ~30 numbers quoted, none sourced. Contradictions recorded:
   he re-hedges decay where the roadmap kills; "market making loses when vol spikes" vs row 37's higher Sharpe in high-vol years.
   APPLIED: "Whose mistake are we trading?" section added to the roadmap (the registry splits on it: 17/36/37 name a counterparty, every dead
   price-pattern row does not); results/paper_trades.csv created with headers (roadmap step 4). NOT applied: a stop-loss on row 36 would change
   the frozen rule; recorded as a sizing note, needs its own row if wanted.
35. 36_ledger.py + data/straddle_ledger.csv + results/36_ledger.md (2026-09-17). Back-filled 17 weekly cycles, entry 2026-05-20 to expiry
   2026-09-15, all SETTLED, all marked backfilled=True. Forward net +0.197%/wk at 1.5% cost (Rs 3,598/lot), +0.177% at 3.0%; wins 11/17;
   t 1.08 / 0.98. Worst week entry 2026-06-10, index +3.33%, Rs -32,188 (2.2x premium). Gap risk (loss > 2x premium) 0/17 forward, 1/141 combined.
   COMBINED n=141: mean +0.187% / +0.167%, t 2.37 at 1.5% and 2.11 at 3.0% -> clears both gates; drawdown Rs 90,937 = 6-7 months of profit.
   HONEST CAVEAT, kept in the registry: all 17 predate the 2026-09-15 freeze. They were not used to choose the rule (file 36's data ended
   2026-05-19) but they were not collected live either; the clean re-grade is carried by post-freeze weeks, first entry 2026-09-16.
   Yahoo closes match the official NSE close exactly on every overlapping day since 2024 (Yahoo lacks 4 Saturday special sessions).
   Data note: Yahoo had 2026-09-16 with a NaN close 11 hours after the session, so that cycle is pending; 2026-09-14 was Ganesh Chaturthi.
   Idempotent (CSV md5 identical across 3 runs); OPEN rows re-price tdays at settlement, SETTLED rows are never rewritten.
   Command, weekly after 16:00 IST on expiry Tuesday: .venv/bin/python 36_ledger.py --refresh --save
36. 39_tiny_target.py (2026-09-17, the user's hypothesis). 1-min NIFTY, TRAIN 2015-2019 / TEST 2020-2026-05; entry A = first minute after 10:15
   crossing the 09:15-10:15 midpoint, short; B = random minute control; C = mirror long. Target 5 pts, stops 10/15/25/50.
   TEST entry A realised win rate 65.9 / 73.8 / 83.1 / 88.8% vs required-before-cost 66.7 / 75.0 / 83.3 / 90.9%: SHORT AT EVERY STOP.
   Required AFTER the 0.059% futures round trip: 141 / 131 / 120 / 111% = impossible; the ~11-point cost exceeds the 5-point target.
   Net expectancy -11.20 / -11.30 / -11.06 / -11.97 pts (t -48.6 / -40.3 / -31.8 / -23.1). Control B worse by 0.04-0.67 pts.
   Slot-permuted null (30 reps, seed 7) beaten at stops 10 and 25 (0/30 matched): MEAN REVERSION TO THE MIDPOINT IS REAL, worth <=0.67 pts
   against ~11 pts of cost, i.e. 17x to 266x too small.
   Option version: a 1% move in the 2-day ATM put is 2.5 index points, NOT the 3-5 assumed; with spot frozen the put decays -12.0% of premium
   by 15:15, so time decay alone reaches the 10-point stop. Best cell 65.1% realised vs 90.2% required, net -1.59% of premium (t -16.9).
   GRADE: FAIL. Gate 1 fails everywhere by 23-49 wobbles; gate 2 passes only at stop 25.
   FIX MADE DURING THE BUILD, worth remembering: the first version filled the 5-point target at the touching bar's LOW (+3.4 pts per hit of
   free slippage). Corrected to a resting-limit fill that is never better than the limit; TEST net moved -9.12 -> -11.20. Always fill a limit
   order at the limit, never at the bar extreme.
   In-sample-flavoured: files 18, 31 and 33 already read this 1-minute file; a FAIL is the stronger evidence.
37. colab/ (2026-09-17). The user's two Colab notebooks were extracted through the browser (monaco editor models) and saved:
   notebook1_research_nifty50.txt (29 cells, 7,192 lines; _raw.txt keeps the untrimmed copy) and notebook2_quant_trading_system.txt (12 cells).
   REVIEW OF NOTEBOOK 1 (colab/notebook1_review.md): no cell implements the test he described. Nothing marks the 09:15-10:15 high, low or
   midpoint; "10:15" appears only in three docstring examples. His impression that "the target is always achieved" comes from cells 9-15,
   which have NO STOP AT ALL. Two cells are worth keeping: cell 25 (per-minute feature table, correctly causal) and cell 29 ("probabily main
   code", the target-before-stop test). Worst bugs: (1) cell 23 lines 4981/4993 write the WHOLE DAY's high onto every minute via
   group['high_so_far'].max(), so 09:16 knows the day's high (cell 25 already fixes this); (2) cell 29's live call has the ratio INVERTED,
   target 0.3% and stop 0.15%, a stop half the target, so every number he has seen describes the opposite trade. Also: cell 26 NameError at
   line 6152, cell 24 returns 0% instead of raising at line 5398, cells 6 and 10 resample across the overnight boundary.
   Credit: no cell exits on the entry bar, and cell 29 assumes the stop hit first on a two-sided bar, which matters because 5.1% of 1-minute
   bars span 15+ points, enough to contain both a 5-point target and a 10-point stop.
   Biggest gaps vs row 39: his target is 0.3% (about 70 points) against row 39's 5 points, a 14x difference; and his code charges NO COST
   anywhere in 7,192 lines. Break-even at 1:2/1:3/1:5/1:10 is 66.7/75.0/83.3/90.9% before cost and 158.7/144.0/129.3/116.0% after a 13.8-point
   round trip against a 5-point target: above 100%, so the trade cannot break even at any win rate. Three edits fix it without a rewrite:
   points not percent, subtract cost and print the break-even line, add the 09:15-15:30 / 300-bar filter to cell 25.
   REVIEW OF NOTEBOOK 2 (colab/notebook2_review.md), the hmmlearn 1-minute HMM: biggest leak is model.predict(X_all) / predict(X_train) in
   cells 9-11, which run Viterbi over the WHOLE sequence, so minute t's state uses minutes after t. Compounding it, cell 8 builds segment_id
   and then never passes `lengths` to fit/predict, so hmmlearn treats eight years as one unbroken sequence and estimates transitions across
   overnight gaps.
   BASE RATES computed from data/NIFTY 50_minute.csv (n = 964,468 minutes whose next 30 bars are same-day): up 0.1% within 30 min
   390,414/964,468 = 40.5%; down 0.1% 401,619/964,468 = 41.6%; take-profit-before-stop 350,174/713,153 = 49.1%. The notebook's THRESH 0.60
   needs +19.5 points over base, and the 09:15 minute ALONE already gives 60.0% with no model.
   BREAK-EVEN after the verified 0.059% futures round trip, TP = SL = 0.1%: (0.001+0.00059)/0.002 = 79.5% (vs 50% before cost), rising to
   89.9% once the 26.1% of windows that time out are charged the round trip. The notebook's THRESH 0.55 is 24.5 points below break-even.
   BIC will pick 6, the ceiling of range(2,7): params 43/68/95/124/155, so the whole climb K=2->6 needs only ~756 nats on ~730,000 minutes,
   about 0.0002 nats per minute per step, a hundredth of what file 32's daily HMM gained per observation. The loop's ceiling picks K, not the data.
   CARRY INTO ROW 40: the realised-vol features, the parameter-count + BIC table (its n_params_gaussian_hmm is correct), the per-state stats
   table, the day-boundary guard. LEAVE BEHIND: the 1-minute horizon, Viterbi decoding, RSI/MACD, the VIX join, the 0.60/0.55 thresholds.
   Three pasteable edits delivered: an O(T.K^2) forward-only filtered decoder (note: predict_proba is SMOOTHED and correct only on a prefix's
   last row; prefix-per-minute over the full file is O(T^2) and will not finish); walk-forward match selection capped at pos-30 with a
   30-minute clock bucket and a printed base rate; a cost-derived threshold with expected net per trade including timeouts.
   Other fixes (not leaks): ffill().bfill() back-fills from the future (harmless as run, wrong as written); the scaler save path in cell 8 does
   not match the load path in cells 9-11; cell 12 looks in /content/ for files written to Drive; X_val is built and never scored; FEATURES mixes
   raw log_ret with four z-scored columns; vix_close_z is computed but unused, so the VIX inner join only trims rows.
   VERDICT: the notebook cannot support a trading decision as written. What it estimates is volatility, not direction: both barriers swing
   together with the clock while the take-profit-first share stays flat at 48-50% all day.
38. 42_monthly_reversal.py (2026-09-17). 181 clean names (19 excluded for unadjusted jumps; 82 stock-years under Rs 10 blanked), 265 month-ends
   2000-01 to 2022-01, IS 167 / OOS 85 months. A long-short: +0.290%/mo gross (t 0.94), net delivery +0.079% (t 0.26), 44/85 months up.
   B long-only losers: +2.097% gross (t 2.37), net +1.887% vs D own-everything +1.656%, margin +0.231% (t 0.53). C 12-1 momentum, the contrast
   arm, BEATS the tested idea OOS: +0.712% (t 1.82). Break-even 0.327% RT vs 0.238% delivery payable: cost is not the killer, noise is.
   Decile curve OOS D1 2.097 -> D10 1.533, spread +0.565%/mo vs Jegadeesh's ~2.49% (US 1934-87, abstract-level, unverified): same sign, a fifth
   of the size. Sharpe law: edge 0.324% / spread 12.86% = 0.0252, ~408 bets/yr promises 0.51, series delivers 0.35 (correlated bets again).
   GRADE: FAIL (gate 1 t 0.94 < 2; gate 2 passes; both required). 12-1 momentum is NOT promoted on this evidence; it would need its own row.
39. research/indian-stock-data-sources.md (2026-09-17). RECOMMENDED NEXT DOWNLOAD for rows 20-25: eod2 (git clone --depth 1 of eod2_data),
   1.29 GB, the only source that is daily, carries the open, is split/bonus adjusted AND runs to 2026-09-11, so it can both train and grade.
   THREE KAGGLE LISTINGS ARE MATERIALLY WRONG: debashis74017's 5-minute set actually runs to 2026-04-09 (not Feb 2022) with 6 columns, not
   "55 indicators", which PROMOTES it to usable; zafaraliii is ONE stock (Eicher, 2024), not Nifty-50; paramamithra downloads a 22-byte,
   zero-file archive. akshaypawar7's bhavcopy covers only 2022-02-01 to 2022-08-17, so it cannot supply the 2021-12-31 F&O list; 205 names as
   of Feb 2022 is the available proxy. Always verify a Kaggle listing against the downloaded metadata before planning around it.
40. research/baum-papers-read.md (2026-09-17), the three PDFs read page by page.
   FILE IDENTITY: "Statistical_Inference_..._Baum_Ted-Petrie.pdf" = Baum & Petrie 1966 (p.1554, received 4 April 1966). "A Maximization
   Technique...pdf" = Baum, Petrie, Soules & Weiss 1970 (header "1970, Vol. 41, No. 1, 164-171"). The "inequality...ecology" file is BYTE-
   IDENTICAL to the 1966 file (same md5, same 816,499 bytes, identical page 1): BAUM & EAGON 1967 IS STILL MISSING FROM DISK.
   1966: maximum likelihood is consistent but converges to the truth's EQUIVALENCE CLASS, at root-n rate with variance set by the inverse
   information matrix, which goes singular exactly when two states' parameters converge. That is the formal reason nearly-equal means are the
   hard case, i.e. why file 32's bands pass and its direction fails.
   1970 MAPPED TO FILE 32: the p.171 transition and initial formulas and the p.170 Gaussian mean/variance (Corollary 4.1) are line-for-line
   em_step; forward_log / backward_log implement the p.168 recursions. File 32 is a faithful 1970 implementation differing only by working in
   logarithms.
   THREE THINGS THE PAPERS ADD: (1) 1970 p.168 explicitly EXCLUDES Cauchy because it is not log-concave, so Student-t, the obvious fat-tail fix
   for returns, forfeits the convergence guarantee; (2) 1970 p.166 states the local-maximum / limit-cycle caveat outright, which is the published
   justification for file 32's random restarts (until now folklore); (3) reference [3] verifies the IDA market paper, see entry 26 above.
   SIMULATION FROM FILE 32'S OWN FIT: 2,794 days recover the spread ratio about 10x more sharply than the 0.169-point mean gap, giving t about
   2.1 even in the oracle case. Direction was never going to be identifiable at this sample size.
   ROW 40 BLOCKER FIXED IN THE REGISTRY: every intraday file on disk starts 2015-01-09, so the row's "walk-forward 2010+, scored 2015+" was
   impossible; the split is now fit through 2019, score 2020+ and 2024+. Parameter counts at 2,794 days: univariate 7 / 14 at K = 2 / 3,
   bivariate 13 / 23, b_ij(k) 23 / 53 untied and 18 / 28 tied; a naive K^2-state run with a free transition matrix gives 35 and is a different model.
41. Option cost levels verified (2026-09-17, user-supplied breakdown, recomputed and confirmed). One lot NIFTY option at Rs 100 premium
   (Rs 7,500 a leg, Rs 15,000 turnover): STT 0.15% on the SELL premium Rs 11.25; NSE txn 0.03553% on turnover Rs 5.33; SEBI 0.0001% Rs 0.02;
   stamp 0.003% on the BUY premium Rs 0.23; GST 18% on (brokerage + NSE + SEBI). Zerodha at Rs 20/order: Rs 64.98 = 0.866% of premium.
   The discount broker at Rs 0: Rs 17.78 = 0.237%. File 36's own statutory figure for a weekly straddle is 0.38% of premium, which sits between them.
   ALL THREE EXCLUDE THE BID-ASK SPREAD, which is the only unmeasured term left in row 36.
   So the pre-registered 1.5% and 3.0% levels are 2-6x and 3-12x the verified statutory+brokerage cost. Re-running 36_short_vol_rescore.py
   --cost 0.9,0.25 (rule, split and data unchanged; the saved report was NOT overwritten): TEST weekly +0.194%/wk t 2.25 at 0.9%, +0.203%
   t 2.35 at 0.2%, 82/124 wins both. With the pre-registered levels that is t 2.35 / 2.25 / 2.15 / 1.91 at 0.2 / 0.9 / 1.5 / 3.0%.
   ROW 36'S GRADE IS NOT CHANGED. Moving a threshold after seeing the result is what the registry forbids, however good the reason. Recorded
   instead: 3.0% is now known to be several times the real schedule, the result survives every plausible cost, the ledger still decides.
   Broker choice on options matters far more than on futures: Rs 65 vs Rs 18 a round trip is 0.87% vs 0.24% of a Rs 7,500 premium.
   Cost note: Zerodha charges 2026-09-11 -> futures statutory round trip ~0.059% (re-verified 2026-09-15; STT on sell 0.05% since Apr 2026) before spread; the
   project's 0.10% round trip is conservative for the index, not for single stocks whose spread must be measured.

## Decision time is 15:15, not 15:30 (user, 2026-09-11; checked on Kaggle minute data, 2,794 days)
- A gap forecast is only useful if it exists before the user can still trade, i.e. by ~15:15. After 15:30 GIFT Nifty and
  other markets give the gap away, so "knowing tomorrow's gap odds at the close" has no trade attached.
- Reading S(t) at 15:15 instead of 15:30 changes the SESSION band label on 7.5% of days (209/2,794). The 15:15->15:30 move
  averages +0.006%, mean |move| 0.078%, std 0.111%; it exceeds 0.10% on 25.4% of days.
- Reading the GAP from the 15:15 close instead of the 15:30 close changes the gap label on 12.4% of days.
- Consequence: every "at the close" table in steps 9, 10, 14, 15 is usable at 15:15 with that label noise; entry for any
  overnight rule should be 15:15, and the step 4 overnight machinery should be re-run with a 15:15 entry (see roadmap).

## FLAT threshold choice (checked 2026-09-10)
- Defaults: gap +/-0.10%, session +/-0.25%, day +/-0.25%. These are a CHOICE, now exposed as --gap-flat / --sess-flat / --day-flat.
- Measured leg sizes: median |gap| 0.274% (std 0.636), median |session| 0.430% (std 0.844), median |day| 0.528% (std 1.020).
  The gap is only ~1.6x smaller than the session, but 0.10 vs 0.25 is a 2.5x difference -> the gap FLAT band is proportionally too tight.
  Band shares at the defaults: gap FLAT 19.4% vs session FLAT 29.9%. --gap-flat 0.16 balances them (31.0% vs 29.9%).
- SENSITIVITY WARNING: the top edge-vs-base cases CHANGE when the threshold changes.
    gap-flat 0.10 -> top is "today gap UP session FLAT; tomorrow gap FLAT" -> not DN 72.4%, edge +10.1
    gap-flat 0.16 -> top is "today gap DN session UP; tomorrow gap UP"     -> not FLAT 84.5%, edge +14.4
    gap-flat 0.25 -> top is "today gap UP session FLAT; tomorrow gap UP"   -> not UP 77.9%, edge +10.2
  Only one theme survives both 0.10 and 0.16: after (today gap DN, session UP) with tomorrow gapping UP, the session
  makes a BIG move either way (not FLAT), edge +9.9 to +14.4 pts on ~100-135 days. Everything else is threshold-fragile.
- CHANGED 2026-09-10 on the user's instruction: gap FLAT is now +/-0.15% everywhere (steps 6, 7, 8, 9). Bands are now balanced:
  gap FLAT 29.4% vs session FLAT 29.9%. Step 6's 5-band edges moved from +/-0.1 to +/-0.15 for the same reason.
  Both documents regenerated. Case counts at >=100 days fell (G2 14 -> 1, S1 18 -> 12) because FLAT now absorbs more days.
  Top edge at 100+ days: (today gap DN, session UP; tomorrow gap UP) -> session not FLAT 83.2%, 95% low 75.0%, edge +13.1 on 107 days.
  That is the one case that survived every threshold setting tested, so it is the only candidate worth a forward test.

11. TWO validation scripts, both kept, they answer different questions:
   a) 11_forward_test.py  - REAL forward test of the one straddle case, on genuinely new data pulled from Yahoo (^NSEI)
      for 2026-05-20 to 2026-09-10. Solves the "Kaggle is still v18" problem. Careful: Yahoo carries the OFFICIAL close
      (30-min average), which disagrees with our minute-bar close and relabels 17% of days, so it re-establishes the case
      on official prices first, then tests forward on official prices. Same ruler both sides.
      RESULT: condition fired 3 times in 80 days, event hit 3 of 3. Under the null p = 0.19, so NOT significant.
      Power calc in the script: ~46 occurrences (~1,180 trading days, ~5 years) needed to decide. We have 7% of that.
      Also 1 of the 3 hits cleared the 0.25% threshold by under 0.10 pts, so it is threshold-fragile too.
   b) 11_holdout_test.py  - ALL cases, internal splits, event chosen on train and scored blind on test.
   - Kaggle dataset still v18 ending 2026-05-15 (re-downloaded 2026-09-10, byte-identical); Yahoo is the way to extend it.
   - Design: probabilities AND the winning event are chosen on TRAIN only; TEST is scored blind. All cases, not cherry-picked.
   - Five splits 2020-2024: sign survival averages 65% (coin flip 50%); mean train edge 5.4 pts shrinks to 2.4 pts out of sample.
     Only 1 of 5 splits reaches p<0.05 on the train-edge/test-edge correlation, and trying 5 splits is itself multiple testing.
   - 2023 split is the worst: sign survival exactly 50%, mean test edge -0.19, correlation 0.07 (p=0.71).
   - Calibration is systematically optimistic: train 83.7% -> test 72.4%; train 74.2% -> test 68.4%.
   - The "straddle" case (today gap DN session UP; tomorrow gap UP) -> train 89.7%, test 64.3%, drift -25 pts on 28 test days. DEAD.
   - Cause of much of the drift: absolute FLAT thresholds + falling volatility. G not-FLAT base fell 73.5% -> 63.5% between halves.
     => the parked "volatility-scaled bands" idea from day one is now the highest-value next step.
   - VERDICT: no single case is tradeable. A faint, unstable ~2pt residual edge is consistent with Simons' "subtle anomalies"
     but is nowhere near actionable alone.

## 2026-11-14: ROW 97 - SIZING T1 BY INDIA VIX PASSES ON STUDIED WEEKS, AT A THIRD LESS PROFIT (owner: "yes, register the VIX sizing test as row 97")

Row 96's VIX grid (reported only) suggested reading T1's lot count from India VIX each Monday; the owner approved a registered
test. Registered before any lot count was applied to any week. Lot table, worked out once at row 96's reference position
(NIFTY 25,044.65, 8-day expiry, 1.5-sigma strikes, row 96's 3.0566-sigma move on a Friday, legs at India VIX x 1.25, row 96's own
functions): 5 lots below India VIX about 10.3, 4 to about 12.8, 3 to about 17, 2 to about 25, 1 to about 46, none above; a few
narrow bands jump back where strikes round to the 50-point grid. Ties out to comp_b(), 44,865 and row 94's 1.02 / 1.55. On Rs 10
lakh, VIX book against 3 lots: score (profit a year per rupee of worst run on daily marks) 1.13 / 1.02 in 2019-2023 and 2.03 /
1.55 from 2024 on, so the bar is met; worst run 68,226 against 134,594; but Rs 98,277 against 144,483 a year, because it sat out
the four March-April 2020 weeks above India VIX 46 (the most profitable kind, as row 80 found). It cuts size when danger is
already priced (1 lot in the week of 2020-03-09, 2 in the election week of 2024-06-03), not for a calm-market surprise (the week
of 2 Nov 2026, India VIX 15.50, 3 lots either way). Weeks already studied, so the table is a candidate for future weeks; T1's
size stays 3 lots (row 96). Script 97_vix_sizing.py; report results/97_vix_sizing.md; results/97_weeks.csv. The row 77 chat
flagged that the table, fixed at today's NIFTY, makes the 20% check easier on 2019-2023 weeks; stated in the report. Next free
row: 98.

## 2026-11-07: ROW 95 FAILS - CLOSING ONLY THE THREATENED LEG DOES NOT HELP T1 (owner: "Register draft A")

The owner asked how to cut T1's losses: exit a losing week early, or close one leg. Answered first from the files: every exit
and filter tried so far made T1 worse (rows 75, 80, 87, 94), and rows 30, 40 and 65 found nothing beyond India VIX. Two
summaries were worked out from graded results only: row 77's 65 losing weeks have a median of Rs -1,136, and the 8 beyond
Rs -5,000 hold 53.5% of the money lost; under row 94's stops the average losing week grew to Rs -2,885 to -3,561. Two untested
drafts were offered; the owner chose draft A (draft B, taking profit early at 50% or 75% of the premium, is not registered).
Registered as row 95 in its words before any leg-by-leg mark, any index path inside a week or any buyback was computed for it.
Script 95_leg_buyback.py (row 77's week loop as comp_b() runs it, each leg marked on its own as row 79 marks it); report
results/95_leg_buyback.md; results/95_weeks.csv; results/95_daily_marks.csv. Twelve readings were fixed before the first run:
checks from the close after entry to the close before exit; 'half the way' is the midpoint between the entry close and the
strike, on NIFTY's official close; 'twice its sale price' is on row 79's mark; each leg is checked on its own and bought back at
most once; losing weeks are at or below zero; halves by week start; row 87's bar; sizes as rows 87 and 94. Checks passed before
anything new was shown: comp_b() to the paisa; the two legs' marks add up to comp_b()'s on all 1,837 day-marks; each leg's
last-close result equals row 77's saved put and call results on all 385 weeks; mark sources 2,067 / 0 / 67; row 79's 44,865 /
-23,981 / -34,064; row 94's saved no-stop weeks and day-marks.
RESULT, per lot of 65 a week after cost: no exit +953; by the index +587 (63 weeks with a buyback, 21 better than holding); by
the leg's price +776 (93 weeks, 29 better). Per rupee of worst run, 2019-2023 / since 2024: no exit 1.02 / 1.55; by the index
0.47 / 1.07; by the leg's price 1.96 / 0.89. Average losing week: no exit -2,628 over 65 weeks; by the index -2,914 over 79; by
the leg's price -2,008 over 90. Money lost in all losing weeks: -170,796 / -230,200 / -180,744. The week of 2024-06-03 cost both
versions Rs 40,117 a lot; the price version's biggest help was the week of 2020-03-09 (-5,353 against -23,981). Verdict and
post-mortem: roadmap row 95 and the twenty-second gate.
Report wording: after the first run the report gained the money lost in all losing weeks and the key weeks in its conclusions,
and two sentences were fixed; it was then re-run with --save. results/95_weeks.csv and results/95_daily_marks.csv came out
identical byte for byte; no number, rule or grade changed. Tracker: row 95 in sections 7 and 8, a key number under T1, the
change log and the extracts. Next free row: 96.

## 2026-11-07: ROW 94 FAILS - NO STOP LEVEL MAKES T1 (ROW 77) BETTER FOR THE RISK TAKEN (owner: "Yes, register 94")

Registered at the owner's request in the words of the draft shown to them on 2026-11-03, before any figure for a level other
than row 87's 2x was computed. Known beforehand, and stated in the row: row 77's weekly results; row 79's daily marks and its
counts of weeks marked below Rs -5,000 / -10,000 / -20,000 / -30,000; row 87's 2x stop in full; the forward weeks of 19 and 26
Oct; and the main chat's early look at the forward week of 2 Nov (outside this row's data). Script 94_stop_levels.py (row 79's
comp_b() for the daily marks, row 87's apply_stop() for each level); report results/94_stop_levels.md; results/94_weeks.csv and
results/94_daily_marks.csv. Ten readings were fixed in the script before the first run: a stop watches the closes after entry
and before exit; it fires at or below the level on the running result after row 77's cost(); the capital levels are Rs 2,500 /
5,000 / 7,500 a lot whatever the premium; halves by the week's start; row 87's per-rupee measure; 'helps' means strictly higher
in both halves; the test capital sizes as row 87. Checks passed before anything new was shown: row 77 to the paisa, row 79's marks,
and row 87's 2x stop on every week, every day-mark, every published figure and both sizes.
RESULT, per lot of 65 a week after cost: no stop +953 (2019-2023 +905, since 2024 +1,039); every level earned less (1x premium
+818, 2x +775, 3x +866, Rs 2,500 +728, Rs 5,000 +695, Rs 7,500 +762). Per rupee of worst run, 2019-2023 / 2024 on: no stop
1.02 / 1.55; 1x premium 2.13 / 0.98 and Rs 2,500 1.80 / 0.98 beat it in 2019-2023 only, by getting out early in the week of
2020-03-09 (Rs -3,891 against -23,981 held), and lost from 2024, where five levels sold the week of 2024-06-03 at Rs -29,298
against +10,961 held. 70 stops in all, 16 better than holding. 25 of 140 leg prices at the stop closes came from row 77's
formula, including the call on 2024-06-04. On the test capital (in-sample): no stop 4 lots; 1x premium and Rs 2,500 5 lots. Verdict
and post-mortem: roadmap row 94 and the twenty-first gate.
Report wording: the first run named the 3x level "closest to the bar", by a measure set before the run; the text was reworded
to name the two levels that beat no stop in 2019-2023 and the weeks behind them, show which stop closes used the formula, and
fix one table's number format, then re-run with --save. results/94_weeks.csv and results/94_daily_marks.csv came out identical
byte for byte; no number, rule or grade changed. Tracker: row 94 added to sections 7 and 8, a key number under T1, the change
log, and the extracts. A first `tracker.py --all` showed 7 FAILED quotes in row 25's extracts: results/23_stock_holdout.md
was rewritten at 03:22 IST on 2026-11-07 by another session's stock ledger run, which re-quoted them at 03:26. Final
`tracker.py --all --save`: 193 numbers and 1,750 extract numbers, 0 FAILED (36 extract quotes reported MOVED, as before).
Next free row: 95.

## 2026-10-26: STATUS REVIEW FROM DAY ONE (research/status-2026-10-26.md), owner's request

The owner came back after a gap and asked what was done from day one, what the results are and what to do next. The new status
file replaces status-2026-10-15.md as "where we stand"; its numbers are copied from the strategy tracker. Checked on 26 Oct:
neither forward ledger has been run (no data/strangle77_ledger.csv or data/strangle86_ledger.csv), so week 1 (19-23 Oct) will
be written as backfilled when they next run. data/live is empty, so the collector has never run. No live fill exists. Proposed
next tests (none registered): a forward-only ledger for row 92's Friday-to-Monday sale; real margin from NSE SPAN files; and,
lowest priority, index-rebalance days at the close.

## 2026-10-24: THE PAIRS LINE IS CLOSED (owner's decision after rows 83, 91 and 93)

The owner, after row 93's result: "Close the pairs line. Nothing more on pairs for now." Recorded in research/roadmap.md (row 93's status and the twentieth gate) and in
the strategy tracker's change log. No row, rule or result changed. The downloaded 5-minute set stays in
data/kaggle_nifty100_5min/ (970 MB; its 2015-02 to 2018-09 part is unused by any test). Next free row: 94.

## 2026-10-22: ROW 93 FAILS - INTRADAY PAIRS ON 15-MINUTE BARS, THE OWNER'S CORRELATION IDEA AT ITS OWN SPEED (both cells)

Registered before any intraday stock price was read (owner: "Yes: register row 93 exactly as drafted, and yes to downloading
the 249.8 MB Kaggle 5-minute Nifty 100 set (debashis74017, version 13) into its own new folder. Then run it once and report.").
Amended the same day after the download and a check of timestamps only, before any price was read, to add cell 2 (owner:
"Yes: amend row 93 now, before any price is read, with cell 2 exactly as written in the notes file (my notebook's price-level
ranking, top 3 pairs, same trade rule). Then write the script and run both cells once."). Report: results/93_intraday_pairs.md;
script 93_intraday_pairs.py; results/93_trades.csv; results/93_selections.csv. Data: Kaggle
debashis74017/stock-market-data-nifty-100-stocks-5-min-data v13 (238 MiB download, 103 files, CC0) in data/kaggle_nifty100_5min/,
fetched by kagglehub with no login; bars are labelled by their start, 09:15-15:25; the files stop part-way through 2026-04-09.
Rule: both legs cash intraday; 15-minute bars from three 5-minute bars; pairs re-chosen at every month-end from the 40 days
before; row 83's z rule on 20 bars (in at 2, out at 0); fills at the next 5-minute close; flat at about 14:50 (The discount broker's equity
square-off is 15:00 since 2026-08-03); Rs 7.5 lakh a leg; cost costs.equity_round_trip plus 0.02% a side, 0.0755% a leg a round
trip; bar t above 3.0 and both TEST halves positive. CELL 1 (10 pairs by the correlation of 15-minute moves, 3 open): TEST
2020-01 to 2026-03, 7,818 trades, Rs -105,041 a month (t -12.05), 2020-2023 Rs -5,838,154, since 2024 Rs -2,039,927, 0 of 7 TEST
years positive, break-even +0.0083% a leg. CELL 2 (the notebook's top 3 by price levels, among its 52 tickers in the set):
4,902 trades, Rs -45,329 a month (t -5.58), break-even +0.0292%. Context: filled at the signal close with no wait, break-even
rises only to 0.023% and 0.036% a leg, still under the 0.0355% statutory charges alone; row 83's eight pairs traded the same way
Rs -96,877 a month (t -7.42). Even Rs 1 lakh a leg breaks the 20% limit. No corporate-action mark fired; SIEMENS' -33.1% demerger
gap (2025-04-07) was not marked because NIFTY opened -5.04% that day; ABB/SIEMENS signalled that day but every place was taken.
Checks: 14 synthetic checks pass; a separate rewrite of cells 1 and 2, written from this row alone, matched all 14,459 trades (pair, day, side, signal and fill times, reason; profits to the paisa) and all 1,118 selected pairs. With rows 83 and 91 this is the third
registered pairs test to fail, at daily and 15-minute speeds.

## 2026-10-20: ROW 92 - ROWS 78 AND 81 RECONCILED: THE FRIDAY-TO-MONDAY GAP IS SIX HOLIDAY WEEKS (audit for tracker D1)

Registered as an audit before either cell was rebuilt (roadmap row 92: no pass mark, no new trade, nothing tuned). Report:
results/92_reconcile_78_81.md; script 92_reconcile_78_81.py (every week in results/92_weeks.csv, context in
results/92_context.csv). Both cells rebuild exactly through their own functions (78_day_combinations.run, 81_tminus_grid.grid_b):
row 78's C5 Rs +283.0 a week (t 1.7) and row 81's T-2 to T-1 Rs +397.6 (t 3.1), 56 Tuesday-expiry weeks each; both saved trade
files reproduce in full (4,446 and 64,431 rows). 50 weeks are the same trade in both rows to the rupee (same days, contract,
strikes and prices; every buyback at the traded close). The other 6 of each are holiday weeks: the week's contract expired on a
Monday (20 Oct 2025, 2 Mar, 30 Mar and 13 Apr 2026) or Monday was shut (26 Jan and 14 Sep 2026). There row 78's calendar-week rule
('Mon' = the next week's first trading day; the contract = the first expiry after the buyback day) holds the NEXT week's contract,
11 days out, and lost Rs 6,273 in all; row 81's trading-day rule trades Thursday (once Wednesday) to Friday on the expiring
contract and made Rs +148. Gap Rs 114.7 a week = 0.0 from matched weeks + 2.6 from row 81's six + 112.0 from row 78's six. Neither
script has a coding error; each figure is right for its own rule. Reconciled figure (reported, not graded; both rows had read
these weeks): the 50 matched weeks, Rs +442.4 a week per lot after cost (t 3.2), 2025 expiries +301.4 (t 5.0), 2026 +515.0 (t
2.5), worst week -3,937.8. Context: for every other row-78 combination against its row-81 twin (C1-C10 at 1.5 sigma, C5 at 1.0 and
2.0) the matched weeks also agree to the rupee, so all the Tuesday-expiry differences between the two rows come from holiday weeks
the two day rules place differently; cells that sell earlier in the week part more often, because row 81 counts trading days. Data
facts found: Tuesday 21 Oct 2025 (Diwali) is in the daily files but traded only 60 minutes (13:45-14:44), and that week's contract
expired on Monday 20 Oct; Sunday 1 Feb 2026 (Budget day) is a full session with no India VIX close, so both rows skip the 3 Feb
2026 contract. Tracker: D1 now states the cause; row 92 added to the row index; one changelog line. Not changed: rows 78 and 81,
and tracker entry T2, whose check still says "First reconcile rows 78 and 81" (now done). A forward ledger of the Friday-to-Monday
sale would need a stated holiday-week rule: the two rows chose differently, and it decided 6 of 56 weeks.

## 2026-10-20: THE STRATEGY TRACKER (research/strategy-tracker.md, tracker.py), owner's request

The owner felt the sessions kept saying "nothing works" and asked for a document of the strategies they might trade, with their
data, "so you don't also get hallucinated, and I don't miss out on any strategies". Six read-only agents read every roadmap row
and results file. They extracted 1,689 numbers, each with its file, line and exact text, and a script found every one word for
word. The page sorts all 94 rows: section 2, paper passes you can still trade (T1 row 77, T2 rows 78/81, T3 row 60, T4 row 48,
T5 row 89, T6 row 23); 3, evidence whose instrument is gone (64, 82, 76, 88); 4, watch list (17, 27, 44, 86); 5, passed then
killed (51/54/56, 36/45, 41); 6, open disagreements; 7, every other row in one line; 8, change log. Section 1, the owner's
real-market list, starts empty. Data: research/strategy_tracker.json (173 numbers on the page). tracker.py re-checks each quote
against its file and refuses to write the page on any miss; `--save` writes it. Found while building it: earlier summaries
named "four paper passes" and dropped rows 78's C4/C6/C10, 81 and 89. Rows 78 (C5) and 81 (T-2 to T-1) give two different
results for what looks like the same Friday-to-Monday trade under Tuesday expiry, +283.0 (t 1.7) against +397.6 (t 3.1).
Nothing reconciles them yet (tracker D1).

## 2026-10-17: ROW 91 FAILS - THE OWNER'S CORRELATION-MATRIX PAIRS IDEA, TESTED AS A REGISTERED ROW (both cells)

Registered before any price was read; the owner approved the draft and the niftyindices.com fetch (their words, relayed by the
coordinating session: "Freeze row 91 as drafted, and yes, fetch the NIFTY BANK and NIFTY FINANCIAL SERVICES daily closes from
niftyindices.com or NSE for cell 2."). Report: results/91_corr_pairs.md. CELL 1: at each of 91 month-ends (2019-02 to 2026-08) the
10 F&O-list stocks pairs with the highest correlation of daily log returns over 252 days, no stock twice, row 83's eight pairs
passed over; 910 places filled by 74 pairs (PFC/RECLTD 81 months, BAJAJFINSV/BAJFINANCE 80, ACC/AMBUJACEM 78, BPCL/HINDPETRO 64);
traded the next month with row 83's rule, 3 slots at Rs 7.5 lakh a leg. TEST (exits 2020-01 to 2026-09): 537 trades, Rs -1,808 a
month (t -0.16 on 81 months), since 2024 Rs -257,542; 3 of 7 TEST years positive (2020 +5.4 lakh, 2021 -3.6 lakh); break-even
0.0686% a leg against 0.0868% charged (row 83's eight pairs: 0.29%). The 3 slots were full on 77% of days: 1,408 signals skipped
for want of a slot, 32 at an exit close, 3 open at the end dropped. With row 83's pairs kept in (context): Rs -2,764 a month (t
-0.24). CELL 2, BANKNIFTY/FINNIFTY (the pair the owner's Colab chart drew): official daily closes from niftyindices.com, 1,922
days 2019-01-01 to 2026-09-30 for each, none of NIFTY's 1,425 trading days 2021-2026 missing, so testable and the bar became t
2.24; entries from 2021-02: 66 trades, Rs -1,363 a month (t -1.51), break-even -0.0268% (loses before cost). Sizes: risk-managed
Rs 1 lakh a leg (below one real stock lot) Rs -241 a month, worst run Rs 129,754; all-in Rs 7.5 lakh a leg, worst run Rs 973,152
(97% of capital). Corporate-action rule: 36 stocks marked and dropped (VEDL on its 2026-04-30 demerger day; TMPV on 2019-10-29 and
ADANIENT on 2019-05-20, by moves that are not their known demergers; the rest, e.g. YESBANK 2018-09-21, ZEEL 2019-01-25,
INDUSINDBK 2020-03-26, are moves the rule cannot tell from a demerger); 1 forced close (CHOLAFIN/M&MFIN, M&MFIN 2020-07-22). 16
list symbols have no eod2 file (HDFC 53 months, MINDTREE 45, IDFC 38, ...). Engine check: with one pair always selected and no
slot limit the book engine reproduces 83_pairs.simulate on row 83's 8 pairs exactly (1,726 trades), and a separate rewrite of cell
1 written from the row and the script's header alone matched all 602 trades, the 36 marks and the 910 selected places. Data note:
niftyindices.com's old Backpage.aspx address now answers with its HTML page; the BackPage/ path that jugaad-data 0.35.5 uses
works, one request per index per month (186 raw answers kept in data/row91_indices/raw/). Files: 91_corr_pairs.py,
results/91_corr_pairs.md, results/91_trades.csv, data/row91_indices/.

## 2026-10-15 07:20 IST: THE SIMONS BATCH REPORTED (rows 82-87, 72, 75, 44; 88-89 still running)

Results in the roadmap rows and the nineteenth gate. PASS: row 82 as history (row 77's rule on BANKNIFTY weeklies, TEST t 4.17,
TRAIN t 1.96; MIDCPNIFTY t 6.86; FINNIFTY t 1.61; 874 NSE files fetched to data/options/row82_chains.csv.gz); row 44 on its
registered (survivorship-biased) data only. FAIL: 83 pairs (index pair t -2.37; stock book t 2.21 vs 2.24), 84 VIX spike (t 0.89 on
16 trades), 85 stock-futures reversal (break-even = cost), 86 SENSEX (TEST t 2.63 but TRAIN lost), 87 crash plans (stop and wing both
lower profit per rupee of worst run), 72 gap-up put (BANKNIFTY 53.9% vs 53%), 75 timing by recent months (-2.36 against always-on).
Data faults found by the agents and handled at review: VEDL (2026-04-30), ADANIENT (2015-06-03) and TMPV (2025-10-14) demergers
unadjusted in eod2; data/stocks/HAL.csv is a byte copy of HINDALCO.csv; BSE re-dated SENSEX's 2025-01-10 contracts to 2025-01-07
and NSE re-dated two MIDCPNIFTY contracts. Row 23's script now stops at its own fee check after costs.py's 2026-10-02 equity-fee
change (row 75 re-priced it). New rows 88 (pooled strangle across five indices, a measurement) and 89 (row 48 on SENSEX) running.

## 2026-10-15 06:20 IST: ROWS 82-85 REGISTERED; FIVE TESTS RUN IN PARALLEL (owner: "new next strategy, Simons", 2 hours)

The HMM line is closed (rows 32, 80, 40). The next Simons-shaped ideas that fit this project's evidence, each registered in the
roadmap before its data was read: 82 = row 77's Monday-to-Friday rule replicated on BANKNIFTY, FINNIFTY and MIDCPNIFTY weekly
options with each index's own at-the-money straddle as the move (an independent instrument, as row 64 was for the closing dip;
needs about 880 NSE bhavcopies of entry and exit days, stored in data/options/row82_chains.csv.gz); 83 = pairs mean reversion,
BANKNIFTY/NIFTY and eight same-sector stock pairs, z of the log ratio over 20 days, in at 2, out at 0 or 10 days; 84 = sell the
NIFTY straddle after India VIX closes 20% above its 20-day average (the volatility crush), against a same-trade control; 85 = the
Medallion-shaped weekly reversal in single-stock futures at a retail size (3 losers long, 3 winners short), survivorship-free from
2019; and row 75 (registered 2026-10-04, never run), the owner's "patterns come and go". One subagent per row, each writing only
its own script and results; the coordinator alone edits roadmap, NOTES and the status file. Deadline 08:10 IST.

## 2026-10-15: ROW 40 AMENDED AND RUN - THE TWO-INPUT HMM FAILS AS FORECASTER AND AS STRIKE SIGMA

Amended at the owner's request before any fit (tied transition-dependent bivariate HMM, K = 3, 28 parameters, per
research/baum-papers-read.md 5.4 and the 6. checklist; fit through 2019, refit yearly, scored 2020+ and 2024+; baselines India
VIX, RV20, intraday RV alone, each scale-fitted on the training years; plus row 77's strikes placed by a level-matched HMM
sigma). 40_hmm_rv_sigma.py builds realised volatility from data/NIFTY 50_15minute.csv and, after 2026-05-18, from Dhan's
one-minute spot at 09:29..15:29 (identical on 339 common days: correlation 1.0000); writes results/40_hmm_rv_sigma.md,
40_forecasts.csv and 40_trades.csv; runs in about 12 s (the pair-state forward-backward is vectorised). A synthetic check (not
in the script; run once from the shell) recovered a known tied model and 96.8% of its states. RESULT: return-band log-loss
2020+ HMM 1.0525 vs India VIX 1.0434 (RV20 1.0630, intraday RV 1.0754, base 1.0985); 2024+ 1.0803 vs 1.0655; strike sigma at
VIX's average distance Rs -113 a lot a week against the published strangle (t -2.12, 329 weeks), breached 2.7% vs 1.5%; BIC
prefers the plain two-input K = 3 to the tied one. The HMM line is closed in all three tradeable roles (rows 32, 80, 40).

## 2026-10-15: YAHOO DAILY REFRESHES GUARDED AT WRITE TIME - A LIVE DAY IS NEVER SAVED AS A CLOSE

The three Yahoo daily writers (11_forward_test.refresh_snapshot, also behind 15_today and 36_ledger --refresh; 30_vol_forecast's
refresh_snapshot; 13_kill_test.fetch_sensex) now drop a row dated today (IST) just before saving if the clock reads before 16:00
(SETTLED_HOUR, as in the collectors) and print a line naming it; fetch_sensex also drops blank closes, as the other two did. Columns,
readers and older rows unchanged (synthetic-data test, data/ untouched). A market-hours refresh now ends at the previous session.

## 2026-10-15: ROWS 79 AND 80 - THE POOLED SHORT-VOLATILITY BOOK (measured) AND THE HMM SWITCH (FAIL)

Registered at the owner's request before any pooled figure, HMM state or VIX level was lined up with a trade (row 78 was taken
by the options session minutes earlier, so these are 79-80; that session then took 81). 79_short_vol_book.py rebuilds rows 60,
77 and 48 through their own functions (tie-out exact, all six published figures and all 385 row-77 weeks to the paisa), marks
row 77 at every daily close, and writes results/79_daily_book.csv and 79_components.csv for later rows. 80_hmm_switch.py replays
row 32's seed-7 generator (synthetic check run silently, then K = 2 and 3 fits per year in row 32's order), so every fit is row
32's: its yearly wild-day counts 2010-2025 and final parameters match the report exactly; it reads 79_components.csv and writes
results/80_signals.csv (P(wild tomorrow) for K = 2 and 3 plus India VIX, every trading day from 2010). FINDINGS: weekly correlations
of the three passes 0.11-0.27, one shared crash week (2020-03-09, Rs -46,022 at one lot each); margin binds at 2 lots of each on
The test capital (Rs +23,773 a month on paper, worst run 113,166); row 77 marked daily has a worst run of Rs 44,865 a lot (4 lots, not 5)
and a worst mid-week mark of -34,064. The HMM switch skipped the trades that earned most (row 77 skipped weeks +3,114 a lot,
part (1) -2.69 luck-wobbles; row 60 -2.40) and matches a same-rate VIX rule (-0.49, -0.60). The status file's "one bet" line,
written before row 79 ran, is corrected there and in the seventeenth gate. Runtime: row 79 about 40 s, row 80 about 110 s.

## 2026-10-15: REOPEN AUDIT - research/status-2026-10-15.md; row 76 k=1 correction; rows 72, 74, 75 never finished

Rows 76 (2026-10-13/14) and 77 (2026-10-15, sell Monday buy back Friday, PASS on paper) were run by
other sessions and have no NOTES entry of their own; see the roadmap rows and results/76_*, 77_*. Rows 72, 74 and 75, recorded below
as RUNNING, stopped without output (no scripts, no results). Status written for the owner: no confirmed strategy; paper passes 60/64
(closing dip, untested since NSE's closing auction of 2026-08-03), 77, 48 (first-minute fill), 23 (backfilled forward, fading), 76
k=2 (slot gone). Correction: row 76's k=1 Monday-to-Tuesday cell is not a pass (worst week 50-70 weeks of profit against 26; 2019-23
below the bar); the 2026-10-13 answer had called it supported. Rows 60, 48 and 77 are one short-volatility bet; pooled worst run and
row 77's mid-week marks never computed (2024-06-03 week: 13 June 22,100 put sold at Rs 89.65, closed Tue Rs 631.50, Fri Rs 14.60;
the week books +Rs 10,961 a lot; checked in nifty_daily_panel.csv.gz).
HMM: row 32 closed for direction; proposed, not registered: a calm/wild skip switch against a same-rate India VIX cut, and row 40
re-scoped as row 77's strike sigma. Data bug: Yahoo NIFTY and VIX rows for 2026-09-30 were saved at 10:55 IST (NIFTY close 22,709.80,
real 22,620.45). Ledgers: every forward file stopped 2026-09-11 to 2026-10-04; the stock and straddle "forward" ledgers were backfilled,
not live. Web check (Tribune, Outlook Money, NSE CMTR75479): F&O to 15:40 from 2026-08-03, derivatives close = VWAP 15:10-15:40.

## 2026-10-04: ROWS 74 AND 75 REGISTERED AND RUNNING (owner: "patterns come and go"; "update for the new CAS")

Owner's thesis: strategies work for a while and then change, maybe in cycles; judge them on recent months too, and always show when each
worked. Saved as feedback memory (feedback-recent-windows). Row 75 tests it directly on the project's own strategies: each strategy's
after-cost monthly profit rebuilt at today's costs; for every strategy, profit by year and half-year, rolling 3/6/12 months, best and worst
stretches, runs test and autocorrelation for cycles; the gate: a timing rule "trade only if the last L months were positive", L in
{2,3,6,12} chosen on each strategy's first half, graded on its second half against always on, pooled with a monthly block bootstrap.
Row 74 = what NSE's closing auction (from 2026-08-03) changes for the strategies OTHER than the closing dip (row 73, registered by the
other session, owns the dip under CAS and reserves post-CAS 15:00-15:40 option minutes): facts from NSE's own circulars, before/after
splits of the freeze A and C forward ledgers, option close against last trade, settlement against the last index, and draft rules.
A SECOND CLAUDE SESSION is active in this project (rows 72-73 and the DLSA branch: research/deep-statarb.md, stock-futures-facts.md);
both sessions append to the roadmap and NOTES, so always re-read before writing and take the next free row number.

## 2026-10-03: ROW 72 REGISTERED AND RUNNING - THE 09:20 GAP-UP PUT, RETESTED (owner's request)

Row 71's one surviving state (09:20-09:29, gap up, index at or above the open, high first: 1:1 short at 0.10% hit first 55.3% of 114 in
2015-19 and 59.5% of 126 in 2020-26), retested on data never read for it: BANKNIFTY's index minutes 2015-2026 (on disk) and any validated
pre-2015 NIFTY minute source; gate: pooled target-first share above the put's 53% break-even with a day-clustered t above 2, 100+
trades. Reported: BANKNIFTY's put on real prices 2020-24 at its Rs 0.225 measured spread, and NIFTY's newest minutes as a tally.

## 2026-10-03: NSE'S CLOSING AUCTION CHANGES THE LAST HALF HOUR - THE CLOSING DIP MUST BE RE-TESTED (row 73)

Web (Business Standard, Outlook Money, Open, Sahi, 2026; validate against NSE's circular): from 2026-08-03 F&O-list stocks stop continuous
trading at 15:15 and close in a cash-market auction (reference price 15:15-15:20, orders 15:20-15:30 with entry freezing at a random moment
in 15:28-15:30, matching 15:30-15:35); NSE's F&O segment, index options included, now trades to 15:40, not 15:30; NIFTY's closing value
is built from the constituents' auction prices; brokers moved intraday square-off times (Sahi: CAS stocks 15:10, F&O 15:24; the discount broker's
cash square-off 15:00 per row 23's agent). Every closing-dip figure (rows 60, 64, 70) comes from the old 15:30 close, so it is untested
under the new structure: all NIFTY 50 stocks are in the auction, so the spot index stops moving continuously at 15:15 while options trade
on for 25 minutes. Buying back at 15:25 instead of 15:29 is a different trade: on row 60's graded months the straddle stood a median Rs
-47 a lot of 75 from 15:00 at 15:25 against Rs -326 at 15:29 (2020-24: -169 and -240). Collector updated for the new hours (close window
14:59:30-15:40:30, candles 09:15-15:40 pulled at 15:50; README crontab 58 14 and 50 15; selftest 118 PASS). Row 73 registered (row 72 was
taken by another session's 09:20 gap-up put retest): the dip on post-2026-08-03 data, exits 15:29 and 15:39, graded at 60 and 120 days.

## 2026-10-02: ROW 71 FAILS - THE COLAB PROBABILITY MACHINE IS NOT CALIBRATED OUT OF SAMPLE

results/71_colab_probability.md: the owner's cells 25 and 29, rebuilt exactly and run at every minute of 2020-2026 against earlier
days only, lose after option cost in all six cells and do not beat random minutes; its 60%+ readings came true about 48% of the time.
This closes the matching family with rows 46, 47 and 51. One state to retest someday, not an edge: 09:20-09:29 after a gap up, index at
or above the open, high first, buy the put (55.3% to 59.5%). Delivered: colab/cell29_improved.py, and data/INDIA VIX_minute.csv.

## 2026-10-02: ROW 71 REGISTERED AND RUNNING - THE OWNER'S COLAB CELLS 25 AND 29 AT EVERY MINUTE

The owner's probability machine (cell 25's per-minute features, cell 29's tolerance matching with his default bands, one trade per
15 minutes) run at every minute 09:20-14:25 of 2020-2026 against earlier days only; 1:1 at 0.10/0.20/0.30%, both directions, 50-minute
limit; trades when the matched share is at least 60% or 70% with 30+ matches, bought as ATM options on real prices at the measured
spread; six cells, Bonferroni 2.64 on daily sums, AND above a random-minute null's 95th percentile. Also: a probability table and a
calibration table for the owner, and colab/cell29_improved.py (past days only, counts, 95% range, break-even share after cost and
decay, expected rupees). Owner asked what a "row" is and for the top three strategies; cost example (costs.py): one NIFTY lot of 65
at Rs 100 costs Rs 28.49 round trip all-in (Rs 15.49 charges + Rs 13.00 bid-ask), 0.44% of premium; at Rs 200, Rs 43.97 (0.34%).

## 2026-10-02: ROW 70 FAILS NARROWLY - SENSEX HAS THE DIP, HALF AS DEEP

results/70_sensex_close_dip.md: on 329 ordinary days (2024-10 to 2026-07, Hugging Face rissin data validated against BSE), selling the ATM
straddle at 15:00 and buying back at 15:29 made Rs +77 a lot of 20 a day after BSE charges and a stated 0.10%-of-price half-spread, t 1.78
against 2; same shape as NIFTY (nothing at 15:15, 10:30 or 13:00; half the fall in the last minute) but 0.83% of the straddle against
NIFTY's 1.91%. New data sources: data/options/sensex/ (rissin Upstox bars, codepyx23 SENSEX minute index, BSE daily records). Post-hoc
only: wilder days +181 (t 2.55), calmer days -26; would need its own registered test. The closing dip now: NIFTY PASS (row 60, measured
spread), BANKNIFTY PASS (row 64), SENSEX same direction, not significant (row 70).

## 2026-10-02: ROW 70 REGISTERED AND RUNNING - THE CLOSING DIP ON SENSEX (owner's request)

Same rule as rows 60 and 64 on BSE's SENSEX weekly options (relaunched May 2023): sell the ATM straddle at 15:00, buy back at 15:29;
ordinary days graded, t above 2 after the discount broker charges at BSE's own exchange rate (new costs.option_round_trip_bse) plus a STATED
half-spread of 0.10% of each leg's price (NIFTY's measured share; no SENSEX quotes exist here), break-even reported. Data chosen on
coverage and validation only before any 15:00-15:29 price is read: first the Dhan file's expiry codes 2 and 3, then Kaggle; validated
against BSE's daily records. If no SENSEX minute source exists, the agent stops and says so.

## 2026-10-02: ROW 69 FAILS - THE SKEW DOES NOT PREDICT NEXT WEEK'S RETURN (2009-2018)

results/69_skew_return.md: slope +0.121% a week per 0.10 of SKEW, t +0.76 (bar 2), on 524 untouched weeks; the thirds' gap +0.29% (t
1.23). Row 65's reported-only +0.71% sits 3.7 luck-wobbles above this: a forking-paths finding. The skew branch is closed (rows 65, 66, 69
all fail). Lesson kept: a reported-only line found after looking at several lines must always get its own registered re-test before
anyone acts on it.

## 2026-10-02: ROW 69 REGISTERED AND RUNNING - THE CLEAN RE-TEST OF THE SKEW-RETURN LINE

research/skew-return-design.md: Kaggle amogharyan10/nifty-daily-options-data-apr-2026 (MIT, 1.1 GB, NSE daily records 2001-06 to
2026-06; every expiry before 2019-02-14 monthly), in data/options/kaggle_amogharyan10/ with MANIFEST.txt. The 25-delta strikes trade on
98-100% of week-ends from 2009, so the graded window is 2009-01-02 to 2019-01-18 (524 weeks), years never used for this question.
Official close with a 10-contract floor (never settle, never last trade). Gate: band-intercept slope b > 0 with Newey-West t > 2 AND
top-minus-bottom third > 0, thirds cut from the previous 156 same-band weeks only. Power: passes 86-95% if row 65's line is real at its
size, 32-45% at half, 3% if nothing. The design's three additions (days-to-expiry bands, futures carry, the floor and evening-session
rule) accepted before any data was read.

## 2026-10-02: ROWS 67-68 FAIL - GIORDANO'S MODELS DO NOT SURVIVE PUBLICATION; costs.py NSE equity charge corrected

results/67_giordano.md: after publication RAAM's Sharpe after cost is 0.31 against its benchmark's 0.39 and AAM's 0.47 against SPY's
0.87; even on the papers' own months the text-faithful rebuild makes about half the printed Sharpe, so the printed 1.94 and 2.53 are not
reproducible from the papers. The India version (9 ETFs) ties NIFTYBEES (0.49 against 0.47) with a shallower worst fall (18% against
31% of capital). costs.py: NSE's equity transaction charge raised from 0.00297% to 0.00307% a side (The discount broker and Zerodha charge pages,
checked by the row-67 agent): equity intraday Rs 35.25 -> 35.48 per Rs 1 lakh round trip, delivery 222.25 -> 222.48, ETF 70.09 -> 70.56
per Rs 2 lakh. That moves the stock-screen results by about Rs 0.23 per Rs 1 lakh a trade, below every report's rounding, and changes no
verdict; reports pick it up at their next re-run.

## 2026-10-02: ROWS 65-66 FAIL - NIFTY'S WEEKLY SKEW IS NOT A USABLE EDGE (one lead to re-test)

results/65_vol_skew.md: SKEW worsens the week's volatility forecast (DM -1.59); hedged put minus call D = +Rs 159 a lot a week (t 0.54,
underpowered); naked 25-delta put, call and strangle all within luck; measured out-of-the-money half-spread Rs 0.05. REPORTED-ONLY LEAD:
the week's index return rises 0.71% per 0.10 of SKEW (t +2.71 on 2023-2026), the direction the US literature reports (skew and variance
premia predict returns). It needs a registered test on data never used for it; candidate: Kaggle amogharyan10's NSE daily NIFTY option
records from 2001 (monthly expiries), graded on years before 2019. A design agent drafts it first.

## 2026-10-02: GIORDANO PAPERS READ; ROWS 67-68 REGISTERED AND RUNNING

research/giordano-aam-raam.md: RAAM (public April-May 2018; CMT JOTA reprint 2020) ranks 11 ETFs monthly on 4-month momentum,
RiskMetrics volatility and 4-month average correlation, minus a +-2 ATR-band trend flag; holds the best 5 at 20%, negative-momentum slots
to SHY. AAM (public 22 May 2019) does the same on 11 sector ETFs with a crisis basket. The papers never give the factor weights; section 7
freezes every gap and calibrates the band and weights only on the papers' own months. Published, before costs and with no cash rate
subtracted: RAAM Sharpe 1.94 vs 0.56 (Salient index), 2008 +2.36% (a GAIN; the owner's transcript said a loss); AAM 2.53 vs 0.53. Row 67:
both models unchanged after publication (RAAM Jun 2018-Sep 2026, 100 months; AAM Jun 2019-Sep 2026, 88), Sharpe after cost over T-bills
must beat the benchmark by 2.24 luck-wobbles. Row 68: the RAAM engine on 9 Indian ETFs (TEST Jan 2019-Aug 2026, 92 months) against
NIFTYBEES. Costs AMENDED AT REGISTRATION under the owner's never-inflate rule: the drafts used costs.py's 0.2222% share-delivery figure
(stock STT both sides); row 67 uses a stated 0.05% one-way for liquid US ETFs, row 68 a new sourced costs.etf_round_trip (no STT on
gold, gilt or liquid ETFs, 0.001% on the sale of equity ETF units). Power: only a large edge is visible in 88-100 months.

## 2026-10-02: VOL-SKEW DESIGN DONE; ROWS 65-66 REGISTERED AND RUNNING

research/vol-skew-design.md: skew measured from real out-of-the-money prices (implied deviation re-solved from Black-76 on the parity
forward, read at the 25-delta points, SKEW = (put - call) / at-the-money), once a week at 14:31-14:45 on the first day after expiry.
Dhan's iv column fails put-call parity and is not used. Literature: skew and variance premia predict US index RETURNS at monthly or longer
horizons, not volatility; index puts are overpriced (Bondarenko); about 42% of the skew is premium (Kozhan-Neuberger-Schneider); NIFTY's
premium is real but cut by costs (Garg-Vipul). New here: no earlier row used an out-of-the-money price. Row 65 = does SKEW improve the
week's realised-variance forecast (TEST 176 weeks; prior near zero); row 66 = hedged put profit minus hedged call profit after cost at a
frozen measured out-of-the-money spread (power: sees a put 13-21% dearer a week). Both registered verbatim from the draft before any
skew was computed; step zero freezes spreads and measures power on TRAIN before TEST is read.

## 2026-10-02: THREE NEW TRACKS (owner: "go ahead with your recommendations")

(1) A read-only quote collector for real bid and ask at the open and close (not included in this repo). (2) Giordano's AAM (NAAIM 2019) and RAAM (CMT
JOTA 2020), phase 1: read the papers, draft registrations; the decisive test is the unchanged model on its own ETF universe after
publication. (3) NIFTY's volatility skew, phase 1: literature and draft registrations (skew as a signal; put against call premium).
Phase-2 tests launch only after the coordinator registers their rows. The closing dip stays the lead.

## 2026-10-02: ROW 64 PASSES - THE CLOSING DIP IS MARKET-WIDE (BANKNIFTY)

Row 64 (results/64_banknifty_close_dip.md), restarted on the saved downloads (all 1,203 files md5-verified): selling BANKNIFTY's ATM
straddle at 15:00 and buying it back at 15:29 made Rs +138 a lot of 15 a day on 943 ordinary days 2020-24 after cost at BANKNIFTY's own
measured spread (Rs 0.225), t 7.66, every year t above 2; nothing at 15:15 or at 10:30 or 13:00; the last minute carries 35% of the fall.
The restart reused banknifty_chain_loader.py from the stopped first run (only its docstring changed); the md5 check, an exact NIFTY
tie-out and one trade recomputed by hand cover it. THE CLOSING DIP NOW STANDS ON: NIFTY untouched months t 3.34 at the measured spread
(row 60), NIFTY partly-seen months and 2020-24, BANKNIFTY 2020-24 t 7.66, and mid-quotes falling with last trades to about 15:28 (row
62). What is still unmeasured is the last minute in quotes; on quotes to about 15:28 alone it was Rs +83 a lot a day (t 1.04). Next: the
owner's 15:29 bid-ask log or a discount broker-API quote recorder, then a one-lot live trial.

## 2026-10-02: COST FIX AT THE MEASURED SPREAD - COMPLETE (all nine scripts; row 60 now passes its bar)

The owner's standing rule (2026-09-17 and 2026-09-18: never inflate a cost to kill a strategy; one cost, from costs.py; fix
every file in place). Every option row from 43 on charged an assumed Rs 0.50 half-spread a unit per leg per side. Each script
now charges costs.option_half_spread(minute, days to expiry) on each leg at entry and at exit, row 62's medians: Rs 0.50 in
the 09:15 minute (unmeasured), 0.125 at 09:16-09:20, 0.10 ordinary days, 0.075 one day out, expiry day 0.075 then 0.025 from
14:00; a settlement exit pays none.

Each headline was predicted by the subtraction rule before its re-run; every re-run matched (means to the rupee where each
trade's minutes were known in advance). Rows 45 (statutory charge only) and 36 (0.39% of premium) never charged the Rs 0.50
and are untouched. Reports show one spread basis plus the break-even; gates registered at Rs 0.50 are graded at the measured
spread with one sentence saying so. Done: 56, 60-61, 57, 48, 50, 53, 43, 51, 52. Nothing is half-done or unstarted.

| row | headline at the assumed Rs 0.50 | headline at the measured spread | verdict changed? |
|---|---|---|---|
| 56 | 15:00 put Rs -48 a trade (t -1.47), straddle 10:16-15:15 Rs -8 a day (t -0.07): NO | put Rs +15 (t 0.47), straddle Rs +117 (t 1.12): NO | no, both FAIL |
| 60 | 15:00-to-15:29 ordinary days, graded months, Rs +87 a lot a day (t 1.39): NO | Rs +209 (t 3.34): YES, about Rs 15,193 a month at 5 lots of 65 | YES: FAIL to PASS |
| 61 | call sold at 15:01 Rs -100 a trade (t -0.97): NO | Rs -37 (t -0.36): NO | no |
| 57 | call sold at the 09:16 first trade to 09:30 Rs -43 a day (t -1.06); expiry straddle sold at 09:16 to settlement Rs +675 (t 1.82): NO | call Rs +16 (t 0.39); expiry straddle Rs +732 (t 1.97): NO | no, FAIL (the straddle misses t 2 by 0.03) |
| 48 | expiry straddle sold at the 09:15 open, held to settlement, test Rs +2,076 a day (t 2.79): YES, Rs 35,514 a month at 4 lots | unchanged, since the 09:15 minute keeps Rs 0.50 (only the open-close-average sensitivity and the 09:16 carry-over move) | no, PASS on the rule, unconfirmed as tradeable |
| 50 | straddle sold at NSE's close, bought back at the next first trade, test Rs -65 a night a lot of 65 (t -0.58); his rule minus control -3.68: NO, loses Rs 1,325 a month | straddle Rs -12 (t -0.11); rule minus control unchanged (both legs pay the same spread): NO, loses Rs 248 a month | no |
| 53 | max-OI straddle sold at the expiry-day open, test Rs -366 a day (t -0.50) against the at-the-money straddle's Rs +1,737: NO | unchanged, since both sell in the 09:15 minute (Rs 0.50 kept); only the 09:16-close sensitivity moves (+Rs 48.75 a straddle) | no |
| 43 | intraday straddle 10:16 to 15:15 on the one-year workbook, Rs +377 a day after the statutory charge alone (t 1.57), Rs +227 with the Rs 0.50 secondary: NO | Rs +352 after charges and the measured spread, one basis for the real and formula rows (t 1.47): NO | no |
| 51 | 15:00 put after a falling quarter-hour, 0.12% target and stop: PASS on the hit rate; model money Rs +38 a trade (t 1.47), real workbook Rs +73 (t 0.73): YES, Rs 2,512 a month at 7 lots, not confirmed | model Rs +101 (t 3.95), real workbook Rs +136 (t 1.37); 3 cells now pass, the headline cell unchanged: YES, Rs 9,623 a month at 10 lots, not confirmed | no, PASS on the rule, unconfirmed |
| 52 | buyer re-scores on the workbook: first candle Rs -345 a trade (t -2.16), bought put Rs -159 (t -1.50), chart match Rs -952 (t -2.25); an hour of one option all in Rs 123 / Rs 181 (ordinary / expiry): NO | first candle Rs -285 (t -1.65), bought put Rs -100 (t -0.94), chart match Rs -890 (t -2.10); all-in hour Rs 62 / Rs 116: NO | no |

Row 60's pass is on minute closes. Row 62's quotes reach only about 15:28, where the sale kept Rs +83 a lot a day (t 1.04, 63
days); much of the fall comes in the last minute, which no quote covers. results/close_spread_log.csv or a one-lot live trial
settles it; the report, its first lines and the roadmap status carry this beside the pass. Its full-spread buy-back column
(a second cost level) is gone; the tie-out still checks all 23 peek figures (60_peek_close_dip.py untouched).

Row 62's own re-pricing table assumed Rs 0.075-0.134 for open-minute trades and found no graded verdict changing. costs.py
keeps Rs 0.50 for the unquoted 09:15 minute, so rows 48, 50, 53 and 57 moved less than it estimated (row 57's 09:16 straddle
t 1.97, not 1.99), and the verdict that did change, row 60's graded cell, is one it did not re-price. results/62 is left as is.

Fixed on the way, no rule changed: the header checks of rows 52, 53, 56, 57 and 60 compared the whole roadmap line, so they
flagged any graded row; they now compare the registered cells only. Row 50's fetch log lived in a deleted session folder;
its printed figures are now a documented fallback. Row 43's primary was the statutory charge alone; its real and formula
rows now both carry the measured spread. Row 56 quotes rows 43 and 51 at their re-priced figures.

A pre-existing gap, not changed: untouched tables in rows 43, 48, 50, 51, 56 and 57 never had the template's one line per
column; every table changed here has them.

## 2026-10-02: ROW 53 FAILS - MAX PAIN IS NOT REAL ON NIFTY; costs.py GETS THE MEASURED SPREAD

Row 53 (results/53_pinning.md): the index settles FARTHER from the previous day's biggest open-interest strike than from the plain
nearest strike (194 points on test, t -7.23); the max-OI pile is usually an out-of-the-money wall. The max-OI straddle loses (test Rs
-366 a day per lot of 65); the ATM arm reproduces row 48. My brief misattributed the 14-15% first-print richness to row 57: that is rows
48 and 50's one-year figure; row 57's five-year figure is 7.5% (the agent used the files' figures).
costs.py now carries option_half_spread(hhmm, days_to_expiry), row 62's medians: Rs 0.50 in the 09:15 minute (unmeasured), 0.125 at
09:16-09:20, 0.10 on ordinary days, 0.075 one day before expiry, 0.075 then 0.025 after 14:00 on expiry day. Row 55's running agent
was told to use it; a cost-correction agent re-prices rows 43, 45, 48, 50, 51, 52, 53, 56, 57 and 60-61 in place.

## 2026-10-02: ROW 63 FAILS - THE OPENING-AUCTION FADE FADED IN 2026

Row 63 (results/63_open_fade_basket.md): the frozen gap-fade on 51 strong TRAIN faders (26 still in F&O) lost Rs -87 per Rs 1 lakh a
trade on 2026-05-18 to 2026-09-25 (daily t -1.61, 1,273 trades); bottom third and all 160 lost too; the TRAIN ranking stopped sorting
(rank correlation -0.12 forward against +0.49 on 2022-2026); every group was already losing in Jan-May 2026. So freeze A's paper pass
rests on a pattern that has been weakening market-wide; its own five made +81 a trade forward (t 0.96) at the same cost. SEBI's 2025 F&O
eligibility changes removed most of the thin stocks where the fade was strongest. 37% of forward trades exit at the official close,
which a discount broker intraday position can no longer reach (3:00 PM square-off, unverified).

## 2026-10-02: ROW 62 - THE REAL SPREAD IS Rs 0.10, NOT Rs 0.50; THE CLOSING DIP CLEARS ITS BAR AT THE REAL SPREAD

Row 62 (results/62_real_spread.md), 94 days of NSE snapshots with bid and ask, 2023-08 to 2025-12: the at-the-money NIFTY half-spread is a
median Rs 0.10 a unit on ordinary days from 09:20 to 15:30 (90th percentile Rs 0.15), Rs 0.05 on expiry days (Rs 0.025 after 14:00);
the 09:15 minute is unmeasured (keep Rs 0.50 there). Checked by me per half-year at 15:00-15:30: Rs 0.075 (2023-H2), 0.10 (2024-H1,
2024-H2, 2025-H2), about 0.1% of the option's price, so applying it to the graded months is reasonable. The closing dip is in the
mid-quotes (Rs -150 a lot to about 15:28, against the last trade's Rs -147). The Rs 0.50 basis was a placeholder five times too high;
the costs.py constant OPTION_RT_PCT_OF_PREMIUM = 0.39% already implied about 0.075% of premium a crossing, close to the measured spread.
Subtraction rule (each Rs 0.10 of half-spread = Rs 30 a lot of 75 a day for a two-leg round trip): row 60's graded 15:00-to-15:29
ordinary cell Rs +87 (t 1.39) at Rs 0.50 becomes Rs +207 (t 3.31) at Rs 0.10 and Rs +192 (t 3.07) at the cautious Rs 0.15; partly-seen
months Rs +206 (t 3.16); discovery Rs +177 (t 7.4); the 15:01 entry Rs +167 (t 2.59). The worst run can only shrink when every day gains
the same amount. CAVEAT: on real bids and asks to about 15:28 the trade kept Rs +83 a lot a day (t 1.04, 63 days); the minute bars fall
about another Rs 100 in the last minute, and no quote data covers 15:28-15:30, so the pass leans on the final minute. The live 15:29
bid-ask log (results/close_spread_log.csv) or a one-lot trial settles it. Per the owner's standing rule (2026-09-18: never inflate costs;
fix the files in place), every option report is to be re-priced at the measured spread once rows 53 and 55 finish.

## 2026-10-02: STOCK SCREEN GRADED (A passes on paper, C fails); CLOSING DIP FAILS ITS BAR; ROW 63 REGISTERED

Freeze A (rows 23-25, results/23_stock_holdout.md): 5 of 5 pass on 2022-2026 after cash intraday cost (MARICO +270 per Rs 1 lakh a trade,
t 6.65; DABUR +140, t 3.36; OBEROIRLTY +157, t 2.75; GODREJCP +170, t 3.65; TRENT +192, t 3.41); book Rs 2 lakh a name, about Rs 18,622 a
month, worst run Rs 56,925. But the placebo: the fade made money on 123 of 165 stocks (median +96), the five beat random baskets only
narrowly (p 0.019; 0.042 liquidity-matched), so it is the opening auction's habit, not a personality; yet TRAIN fade profit predicts
holdout fade profit across stocks (rank correlation 0.50). The fresh run and the interrupted run agree to the rupee on every graded
figure. Forward since 2026-05-18: 211 trades, +Rs 260 a trade (t 1.75). Web (unverified): since 7 Sep 2026 pre-open order entry ends at a
random moment between 9:08 and 9:10; the discount broker's cash intraday square-off moved to 3:00 PM; F&O stocks close in a closing auction from 3
Aug 2026. Protocol slip, harmless: the agent displayed three raw price rows of marico.csv before the hash check.
Freeze C (stage 2b, results/23b_stock_holdout.md): 0 of 5; the drift split puts the profit on continuation days, the averaged close.
TATAPOWER cleared t 2.9 but missed the 20% limit by Rs 176 on a 2021-size lot; not a real pass.
Rows 60-61 (results/60_closing_dip.md): FAIL on the bar. The 15:00 to 15:29 straddle sale is positive in all three periods at the Rs 0.50
half-spread (2020-24 +57, graded +87, partly seen +86 a lot a day), break-even Rs 0.69-0.79: the spread decides (row 62). The last-minute
drop recurs and is larger; the 15:25 zig-zag does not. Row 61 fails.
Row 63 registered: the frozen fade on the top third of stocks by TRAIN fade profit (the five excluded), graded on the forward months
2026-05-18 on, t on daily book returns. Running with row 55; rows 53 and 62 also running.

## 2026-10-01: STOCK SCREEN FREEZES B AND C (rows 58-59, results/58_refreeze.md)

Freeze B (corrected gap-fill null: keep each day's own range, randomise only its direction) = freeze A's five names with identical
rules, so it needs no separate holdout; 9 of 165 clear the bar. Freeze C = the residual-gap trend: CHOLAFIN, BALKRISIND, TATAPOWER,
JKCEMENT, RAIN; at the official close go with the sign of today's residual gap, exit at the next official open, stock futures. Its
TRAIN edge (+0.061% to +0.177% a trade, t 3.0 to 7.1, in-sample) may be the 30-minute-average close: a late-session drift sits
inside the next "gap" measured from the averaged close, and the residual gap has no open-to-open guard. Stage 2b grades C with a
placebo on all 165 and a split by whether the session continued the gap; bar t above 2.9 as registered (2.81 for 10 distinct rules
reported beside it). If C passes, the Kaggle 5-minute NIFTY-100 stock set (debashis74017, CC0, 250 MB zip, 2015-02 to 2026-04) can
measure the last-trade-versus-official-close gap directly for the NIFTY-100 names; it needs the owner's yes.

## 2026-10-01: ROW 50 FAILS; THE CLOSING DIP (in-sample peek for row 60, not a grade)

Row 50 (results/50_overnight_decay.md): selling at NSE's close and buying back at the next first trade loses (test straddle Rs -65 a
night, t -0.58). His directional rule is the wrong way round: the index keeps going overnight the way the last hour went (his rule
minus control -3.68 wobbles on test, -2.97 on train). The loss is the rich first print; a 09:16 buyback added Rs 944 a night on 62
workbook nights (t 4.60). NSE's option close is a 30-minute average that sits about Rs 218 a night above the 15:29 last trade.

Row 60 discovery peek, Kaggle 2020-01 to 2024-10, IN-SAMPLE, 60_peek_close_dip.py (the row 60 agent
must reproduce these numbers). Sell the at-the-money straddle at the 15:00 close, one lot of 75, the discount broker charges on each leg:
  ordinary days, 943: to 15:15 Rs +29 at zero spread (t 1.77), break-even half-spread Rs 0.10; to 15:29 Rs +207 (t 8.62), Rs +132 at a
  Rs 0.25 half-spread, Rs +57 at Rs 0.50 (t 2.37), break-even Rs 0.69; Rs -18 if the 15:29 buyback pays a FULL Rs 1.00 spread.
  expiry days, 252: to 15:29 Rs +373 (t 4.69), Rs +223 at Rs 0.50 (t 2.81).
  same 15- and 29-minute sales at 10:30 and 13:00: all lose, so the fall belongs to the close.
  path of the 15:00 straddle, ordinary days, median per lot: 15:05 -71, 15:15 -86, 15:20 -75, 15:25 -169, 15:27 -131, 15:28 -176, 15:29
  -240 (1.9% of a Rs 13,489 straddle); every year positive (2020-24 falls 209, 165, 239, 132, 509). The zig-zag at 15:25 and in the last
  minute looks like forced selling when brokers close intraday positions (a hypothesis, not verified). About Rs 1.6 a leg per unit is
  far more than one tick of spread, so it is probably a real price concession, but only a record of the bid and ask can say what a buyer
  pays at 15:25-15:29.
POWER: the untouched Dhan months hold about 112 ordinary days; at sd Rs 737 a t of 2.5 needs Rs +174 a day at the Rs 0.50 half-spread,
three times the in-sample Rs +57. That window can show sign and size, not clear the gate, unless the real spread is small.

## 2026-10-01: ROWS 56 AND 57 ON FIVE YEARS OF REAL PRICES - both FAIL; rows 60-61 registered; one wording error of mine fixed

Row 56 (results/56_real_minute_options.md). The 15:00 pattern is real in the INDEX (62.2% of 554 resolved trades hit the target first)
and loses through a bought put: Rs -10 / -48 / -123 a lot a trade at half-spreads Rs 0.25 / 0.50 / 1.00 (t -0.32 / -1.47 / -3.76),
break-even half-spread Rs 0.18. Bought at 15:01, the fill a real order gets: Rs -114 (t -3.67) even at zero spread. Control (call after
a rise) Rs -161 (t -5.41). All five of row 51's best cells lose. Intraday straddle 10:16 to 15:15, 1,194 days: Rs -8 a day (t -0.07);
expiry days Rs +373 (t 1.17). Cost of time: Rs 48 a lot-hour for the straddle on ordinary days, Rs 209 on expiry days. The mechanism:
after 15:00 an at-the-money option sheds about Rs 4.4 a lot a minute, about 24 times an even spread over the day. On the workbook
(2025-26) row 51 had the same put at Rs +73 (t 0.73, 124 trades); the gap to Rs -48 is about one standard error, so it is luck-sized.
Row 54 closed as a trade; collect_1min.py keeps running for every intraday row.

Row 57 (results/57_first_print.md). The first print is rich (not a bad record: equals NSE's official open on all 996 legs; flat-open
days 3.6% rich, t 8.0), but 78% (ordinary) and 65% (expiry) of the fall to 09:30 happens inside the first minute. Sold at the 09:16 first
trade: the call to 09:30 Rs -43 (t -1.06); the expiry-day straddle to settlement Rs +675 a day (t 1.82, both halves positive), the nearest
miss in the project; at the first trade Rs +304 (t 4.99) and Rs +1,326 (t 3.52). Row 49's live log settles it and doubles as the
forward test of the 09:16 straddle. Report line 1 changed to a plain NO (the agent had written "NOT PROVEN" / "ONLY ON EXPIRY DAYS").

MY ERROR, fixed before any data was read: row 60's first wording said the workbook was never used for a trade after 15:00. False: row 51
bought single options at the workbook's 15:00 close and held them to 15:15. Rows 60 and 61 are now graded only on months no test has
read at the minute level: 2025-01-01 to 2025-07-02 and 2026-07 in rahultr1's Dhan file (1.88 GB, download waits for the owner's yes);
Kaggle 2020-24 is their discovery sample and the workbook is "partly seen".

THE SPREAD IS THE ONE UNMEASURED COST. The Rs 0.50 half-spread used as "primary" in every option row is an assumption, never measured.
Each Rs 0.10 of half-spread is Rs 15 a lot a round trip per leg (75 x 2 sides x 0.10). Break-evens now sit at Rs 0.18 (row 56) and Rs 0.21
(row 57's call), so the measured spread decides whether those near-misses are alive, though none turns significant on its own. gmshroff's
Kaggle snapshots (NSE option chain with bid and ask, about every 63 seconds, about 5 days per weekly version, 0.2-0.65 GB each) can
measure it at 09:15, 15:00, 15:15 and 15:29; download waits for the owner's yes.

## 2026-10-01: FIVE YEARS OF REAL MINUTE OPTION CHAINS (research/kaggle-option-chains.md)

Kaggle ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024, NIFTY folder only: 1,203 daily files, 2020-01-01 to 2024-10-31,
1-minute open/high/low/close with volume and open interest, EVERY strike (median 90) on the NEAREST weekly expiry, rows only for minutes
that traded. No bid or ask. Licence "Unknown": private research only, never republish. Day open/high/low match NSE's official daily file on
99.6% of 76,576 contract-days; a second independent 2024 upload agrees within Rs 1.50 on the at-the-money straddle all day. 2.96 GB at
data/options/kaggle_ayushsacri/ (gzipping would recover ~2.4 GB; the loader would need .csv.gz in two places). Read it ONLY through
option_chain_loader.py: load_chain(start, end, fill=False). Other Kaggle sets checked and rejected: pariminikhil (one price per minute, no
OHLC, 2024-10 to 2026-03), senthilkumarvaithi (2024 only, forward-filled), samardubey (9.91 GB, unverified bar size), rahultr1 Dhan file
(ATM plus or minus 10 strikes, 2025-01 to 2026-07, 1.88 GB: the natural next download if disk allows, since it covers the years after
2024-10), gmshroff (the only one with bid and ask, but split into 117 weekly versions). Disk after the download: about 20 GiB free, 96% used.
Rows 56 (the 15:00 pattern's real money, the intraday straddle, cost of time) and 57 (the first print minute by minute, and whether selling
60 seconds late still pays) were registered before this data was read for any test.

## 2026-10-01: SELF-AUDIT of the 2026-09-18 and 2026-09-30 answers (the user asked for it; four real errors)

1. WRONG, the biggest: "buying the option from 10:16 to 15:15 costs about Rs 1,300 in time decay, five times row 46's edge". Wrong twice.
   Theta is not a pure cost: under fair pricing the gamma a buyer owns pays it back in expectation, and a first-passage trade realises that
   gamma at exit on both outcomes. And the figure came from the Black-Scholes-off-VIX theta, which overstates intraday decay. Row 43's REAL
   prices: the non-expiry-day short straddle 10:16-15:15 made Rs +59 a day, so a buyer's net cost of time for one leg over five hours is about
   Rs 30. Expiry days are different: there the short straddle made Rs +1,497, so buying options on expiry day really is expensive.
2. WRONG SCOPE: every intraday directional test (rows 16, 18, 19, 39, 46, 47) was graded at FUTURES cost, 0.0568% of notional. The user
   trades OPTIONS intraday. Option STT is 0.15% of PREMIUM, and an at-the-money weekly premium is under 1% of the index, so per unit of
   directional exposure the statutory charge is roughly an order of magnitude smaller. "No combination works" is a futures verdict only;
   the option version was never tested on real prices. Rows 51 and 52 now do it.
3. BIAS DIRECTION: rows 43 and 45 showed the formula prices options too high, more at entry than at exit intraday (15% at 10:16, 4% at 15:15).
   That flatters every option SELLER (rows 29's short-put fallback, 30, 35, 36, 39's option half) and penalises every option BUYER (row 33,
   the only buying test). All five rows are flagged MODEL-PRICED in the registry.
4. SMALLER: (a) the Sharpe of 1.56 quoted on 2026-09-30 was on formula prices; on real prices t 1.35 over 143 weeks gives about 0.8.
   (b) The 2026-09-18 read-out of file 39's TRAIN table said "the 13-point cost"; 13 points is the 2026 figure, and in 2015-2019 the cost was
   5 to 6 points. The mechanism (target smaller than cost) was right, the number was not. (c) The 2026-09-18 "top three" were the weekly
   straddle (now withdrawn), the overnight trade (unproven since 2024) and turn-of-month (negative since 2024), and its "2 lots, Rs 7,300 a
   week" sizing was wrong even before the withdrawal.
STANDING GAPS, not errors but promises not kept: rows 20-25 (stocks with a personality) asked for three times and never built; and row 38 as
designed needs dozens of single-stock-futures positions, each several lakh of notional, which the test capital cannot fund.
CORRECTIONS TO THE SELF-AUDIT ITSELF (same day, from rows 51 and 52): (i) the replacement figure "about Rs 30 per option over five
hours" was also off: row 43's Rs +59 was AFTER the seller's Rs 48.7 charges; measured directly, an option held 10:16-15:15 on an ordinary
day lost Rs 11 to Rs 54 depending on method, within luck of zero (wobble Rs 95), and Rs 24 per hour; expiry day Rs 627 and Rs 96 per hour.
(ii) Point 3 above said the formula penalised file 33's buyer. Row 52 found the opposite for that rule: real prices -2.56% of premium vs the
formula's -2.09%, because real stop-outs cost 15% of premium, not 12%. The level bias is real; its net effect on a short-hold buyer is
path-dependent. Never infer a trade's real-price result from the formula's level bias.
NEW BRANCHES (2026-10-01): row 50 sell options at the close and buy back next morning (the user's own observation; Muravyev & Ni 2020 and
Bhat, Pandey & Rao 2024 to be verified); row 51 1:1 target and stop at any time of day, graded as an option trade; row 52 what intraday options
really cost a buyer, plus re-scores of rows 33, 16 and 46 on real prices; row 53 expiry-day pinning, waiting for row 50's pre-expiry chains;
and a hunt for minute-level full option chains on Kaggle. Only row 50's agent may fetch from NSE.

## 2026-09-18: the user's rules, the row-39 rebuild, and the community scan

USER'S RULES, stated with force, now in memory and applied to every results/*.md: one cost (The discount broker, costs.py); after-cost only;
The test capital capital with exactly two sizes, risk-managed (worst drawdown <= 20%) and all-in; first line of every report is
"Is it working after cost? YES/NO, earns Rs X, worst run Rs Y"; plain-phrase column headers; short continuous prose for him,
the long version here. He had understood none of: gross/net, points, % of spot, IS/OOS, t-stat, drawdown, backfilled, settled.
Taught in chat 2026-09-18; he asked to be taught BEFORE anything else.

ROW 39 REBUILT (39_range_trade.py; 39_tiny_target retired). His real hypothesis: anywhere inside the first-hour range, any direction,
small target, wide stop. FUTURES: 0/48 versions win; every one loses 10-17 pts a trade against a 10.7-pt cost; wider stop lifts the
target-first rate 69->99% and the break-even rate 79->94% together. Position in range does not matter (he was right); 94% of entries were
simply the 10:16 bar. Short > long, both lose. OPTION-SELLING: model says sell ATM call 30/60, Rs 272/lot/trade, t 7.18, ~Rs 16.6k/month
at 3 lots; BUT coin-flip earns 68% of it and random entry loses only via less decay time, so it is the intraday variance premium (file
36's edge), not the range; AND it is a Black-Scholes price off a 30-day VIX with a full day's decay charged in a 5-hour hold, biased to
the seller (file 33's caveat). Carried to ROW 43: intraday short straddle on REAL option prices, BLOCKED ON DATA.
POST-MORTEM (long-term step 9, first use): assumption violated = small target + wide stop is a free lunch; the required win rate rises
exactly as fast as the realised one. No data error. New question = row 43.

COMMUNITY AND CODE (research/community-and-code.md). The three links are Abhishek Basumallick's ValuePickr notes thread, his
moderated Quant Investing thread (five Nifty 500 quarterly top-10/20 backtests, in-sample, pre-cost) and his intelsense blog (Q30 live NAV
~47% CAGR 2020-22, rules withheld). Grades: opinion / anecdote-with-numbers / anecdote. His one design this project has NEVER tested in any
form: a quarterly equal-weight top-10 basket -> candidate row 44. His 200-DMA regime filter = row 41, still unrun.
Quant Guild notebook: 3-state Gaussian HMM on 351 days of NVDA, smoothed labels, no forecast/rule/cost/baseline/holdout; says so itself.
Shu, Yu & Mulvey Table 4 verified: at 10bps the HMM strategy returned LESS than buy-and-hold on S&P (8.5 vs 10.2) and DAX, more on Nikkei,
higher Sharpe on all three. Honest reading: lower volatility, index-like return. Matches file 32.
24 REPOS SCANNED: 5 charge Indian costs, ~14 hold out-of-sample, 6 correct for multiple testing, NONE pre-registers. Worth reading:
rajmaurya0904/bhav (REAL expired NIFTY option chains + Indian cost model, MIT) - THIS MAY UNBLOCK ROW 43 and lets us check rows 35/36's
Black-Scholes pricing against traded premiums; codewithpom/nifty-straddle-vix-router (prints its own in-sample inflation beside its
walk-forward, MIT); eslazarev/purged-cross-validation (CPCV + deflated Sharpe, MIT). Nobody has published an out-of-sample, post-cost
edge on Indian data; what is public is the honesty machinery and two Indian repos with real premiums.

## THE COST MODEL (costs.py, 2026-09-17) - read this before quoting any net figure

The user challenged the cost assumption and was right. Two figures were too high, in the direction that kills
strategies silently.

  charged before          verified at the discount broker/Shoonya      pessimistic planning card
  index / futures  0.10% RT      0.0568% of contract value          0.07%
  option           1.5-3.0% of premium   0.24% per leg, 0.231% for a 2-leg straddle   0.6% of premium
  equity intraday  (various)     0.0352%                            0.05%
  equity delivery  0.238%        0.2222%                            0.25%

Nearly all of it is statutory and identical at every broker, so broker choice moves a futures round trip by half a
basis point and an option round trip by about a third. Rates and sources are in costs.py's docstring; it is now the
single place any script may get a cost from.

A COST CHANGE IS A SUBTRACTION, NOT A RE-RUN. Cost enters as a fixed amount per trade, so the mean shifts by exactly
the cost difference and the spread does not move: t_new = t_old + delta/SE, with SE = mean_old / t_old. Use that to
predict the answer, then re-run only to confirm it and to wire the new default in. Every number in the 2026-09-17
correction review of research/roadmap.md was predicted this way first and confirmed second.

WHAT MOVED: the weekly straddle (row 36) clears t > 2 at every realistic cost, +0.201% a week at t 2.33 from either
old column; the gate it failed was written at 3.0% of premium. The overnight trade (rows 4 and 27) is strongly
positive before 2024: +0.0957% a night at t 4.28 for 2015-21 and +0.0680% at t 3.06 for 2022+. Since 2024 it is
+0.0445% at t 1.43, hit 164/293, needing 573 nights for t = 2.
WHAT DID NOT: files 16, 18, 19, 33, 35, 37 cash, 39 and 42 all still fail, each checked by arithmetic rather than
assumed. File 39's cost is 13.3 index points against a 5-point target at any broker.
WHAT WAS PROMOTED: row 38, the five-day stock reversal in single-stock futures. It breaks even at 0.143% a round
trip, which loses to the 0.222% delivery cost in cash but clears 0.057% in futures.
NOT RETROACTIVELY MOVED: the pre-registered 0.10% gate on rows already graded. Corrected figures sit beside the
originals so both are visible.
The user's capital is the test capital. An overnight NIFTY futures lot needs about Rs 2.3 lakh of margin, so four lots is
the arithmetic limit and two is realistic. SIZING CORRECTED from file 36's own re-run: a short straddle lot needs
about Rs 2.35 lakh at test-period index levels, NOT the Rs 1.6 lakh quoted earlier, so three lots is 71% of capital
and five lots cannot be funded at all. It earns Rs 3,636 a week a lot at the verified cost and its worst recorded
drawdown is Rs 89,692 a lot. Gap risk is priced nowhere in this project.

TWO THINGS THE RE-RUNS SETTLED THAT ARITHMETIC COULD NOT. (1) In files 18 and 19 the permuted null shifts by exactly
the same constant as the real result, so every null comparison there is cost-invariant. (2) In file 33 the win-rate
gate and the money gate now disagree: the required win rate falls to 29.0% and 34.3% against a realised 38.1% and
37.3%, so gate 1 passes, yet the average trade still loses because 493 of 1,679 trades ended on the TIME STOP, which
a two-outcome calculation does not describe. When those two disagree, the money is the answer.

EVERY CORRECTED SCRIPT KEEPS A --legacy-cost FLAG that reproduces its original report digit for digit.

LEDGER CORRECTED TOO (36_ledger.py, the file that actually runs every week): default now 0.39% of premium, five cost
levels side by side. Forward 17 weeks +0.211%/week (t 1.16); combined 141 weeks +0.203% (t 2.57); 0.231% gives
+0.205%/2.59 and 0.54% gives +0.201%/2.54. The subtraction identity was checked programmatically and reproduces the
mean to 5 decimals and t to 0.001 at every level. The CSV still stores nets at 1.5/3.0 only and 0.39% is recomputed
from stored prices, exact for all 17 rows; adding a net_0p39 column is a schema migration, not done.
FIRST LIVE WEEK HAS NOT OPENED: Yahoo's snapshot still ends 2026-09-15, so the 2026-09-16 entry cannot appear yet and
cannot settle before 2026-09-22. Never pair --legacy-cost with --save (no code guard, same as file 36).

## Report template (2026-09-12, user request; every results/*.md must follow it)
The reader is new to this field. Keep every table, but around each one:
- BEFORE the table: one sentence saying what one row is. Then one line per column: the column name, what it means in plain words, and its unit.
- AFTER the table: one sentence starting "What this table says:" naming the single finding. If there is a surprise, one sentence starting "Worth noticing:".
- Verdict / gate lines are prose, not code. Example: "Gate 1 asked whether the average trade made money after costs by more than luck
  would explain. It made 0.40% per trade across 136 trades, about twice the luck wobble, so it passes."
- No statistical term appears without a plain-word gloss the first time it is used, and a pointer to GLOSSARY.md at the top of the report.
- No paragraph over 4 lines. Short sentences. Numbers in tables, not in prose, unless one number is the point.

## Folder policy (2026-09-10, user request)
- Scripts PRINT. Nothing is written unless run with --save (one-time snapshot to results/). --start YYYY-MM-DD trims the window.
- Every file must have a clear reason to exist (see README table). No auto-generated artefacts.

## Literature: pockets of predictability (research/pockets-literature.md, 2026-09-12, web-sourced, validate before quoting)
- The user's thesis has an academic name: pockets of predictability (Farmer, Schmidt & Timmermann, JoF 2023). Claim 1, that predictability
  comes and goes in pockets: STRONGLY SUPPORTED (US: pockets cover 15-24% of days, mean 9-14 months, recur; India: Hiremath & Kumari 2014
  find linear predictability in 1991-96 and 2003-05 blocks and none after 2006; Sing & Singh 2024 find 4-5 short spells 2014-2020).
- Claim 2, that a pocket can be spotted from trailing performance early enough to trade after costs: OPEN, leaning NO. FST's original
  detection used a two-sided kernel (looked at future days); with a one-sided rule the evidence "is notably weaker and often disappears".
  Cakici et al. ran 19,440 variants: at 10 bp per trade no significant alpha 1990-2016. Two papers ran "pick the recent best, trade it
  forward": Neely-Weller-Ulrich (FX) 1976-90 winner made -1.14%/yr 1991-2005; Sullivan-Timmermann-White (DJIA, 7,846 rules) end-1986 best
  made 2.8%/yr 1987-96, p 0.32. Decay after publication: McLean & Pontiff ~26-58%.
- Window: literature detects with 12-36 months and estimates with 2-5 years; break tests beat fixed windows (Pesaran-Timmermann 2002:
  64.3% vs 61.3% sign hits); Pesaran-Timmermann 2007: often optimal to KEEP pre-break data (matches file 31: expanding beat trailing).
  Timmermann 2008 admits no data-driven rule picks the length. Detection lag ~ pocket duration, so the pocket is half over when seen.
- For file 34: report W = 6/12/24 as a band; block-bootstrap null on the conditional next-period return; single-pair bar across 1,600
  stock-rule pairs is about t > 4 (Bonferroni), t > 2 fires ~37 times a month on noise; split pre/post-2015; a pocket at one W only is noise.

## Literature: features that predict (research/features-that-work.md, 2026-09-11, web-sourced, validate before quoting)
- Seven feature classes checked against the 0.10% round-trip floor: global overnight returns, India VIX, expiry calendar,
  day-of-week / turn-of-month, FII/DII flows, realized-vol regime, overnight premium.
- Verdicts: US->NIFTY gap causality is real but explains the gap by construction (GIFT Nifty), zero residual edge. India VIX
  predicts volatility level (robust), not direction (folklore). Day-of-week dead since rolling settlement 2003. FII/DII flows
  follow returns, do not lead. Overnight premium documented but decayed to ~0 post-2020 in the US and cannot clear 0.10%/day.
- Only candidate with international top-journal evidence + mechanism + turnover that survives cost: TURN-OF-MONTH long
  (Etula et al. RFS 2020; Maher & Parikh 2013 for India, in-sample only). Pre-registered rule: buy close T-2, sell close T+3,
  T = last session of the month; in-sample 2000-2014 sanity only, OOS 2015+ (~140 events, need ~90 for t=2). Kaggle daily file
  starts 1990-07-03, so the split is feasible. Pass: net mean >0 with t>2, beats random same-length blocks p<0.05, survives
  dropping the best year, positive in >=60% of years. Any fail -> stop; do not tune the window.
- Many primary PDFs were 403-blocked; those items are marked *unverified* in the document.
- NOT BUILT YET. Candidate step 17 if the user wants it: 17_turn_of_month.py.

## Literature (research/markov-order-selection-literature.md, web-sourced, validate before quoting)
- Order selection: Katz 1981 -> BIC consistent, AIC over-fits binary order-1 chains ~14-17% of the time. Anderson-Goodman 1957 LR test of order.
- Indian Markov-chain papers all ASSUME order 1 and never test it; the only peer-reviewed order test on daily direction (Fielitz & Bhargava 1973) finds weak, non-stationary lag-1 memory only.
- Expected effect size in the literature: 0.5-2 pp transition differences. Ours: ~6-7 pp on close-to-close (partly averaging artifact), 3 pp on gaps.
- Overnight anomaly: Cooper, Cliff & Gulen 2008 (S&P 500: equity premium earned overnight). Matches our step 2 exactly. No academic NIFTY study found.
- Our step-4 outcome (BIC -> order 0/1, nothing beats order 0 OOS) is what the literature predicts.

## Parked scenarios (for upcoming analysis)
- State boundaries: (a) fixed % bands e.g. <-1%, -1..-0.25, ±0.25 flat, 0.25..1, >1%  (b) volatility-scaled bands (k × rolling 20d std)  (c) both with a switch.
- Rolling-window transition matrix (e.g. 250-day window stepped monthly): plot P(UP|UP)-P(UP|DOWN) over time to SEE regime drift. Bridge to HMM.
- Intraday chains on 15-min / 60-min bars (files already downloaded): first-hour direction -> rest of day; bar-to-bar chain within a day.
- Backtest candidate #1: hold overnight only (buy last bar, sell 09:15 open), optionally only after UP days; compare to buy-and-hold and session-only.
- Gap states: open vs previous close (gap up / flat / gap down) as a separate chain, and joint with day direction.
- Extreme days: after a ±2% day, what is the next-day distribution? (watch sample size)
- Intraday chains: 15-minute and 60-minute bars, first-hour -> rest-of-day.
- Second-order chain (last two days) to test the Markov property itself.
- Backtest: enter at close in state X, exit next open (gap play) or next close; costs = 0.05% slippage + charges.
- Later: hidden Markov model (Baum-Welch) with 2-3 latent regimes on daily returns.
