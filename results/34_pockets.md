Is it working after cost? NO, and the profit below is on paper only. It earns about Rs 24,770 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 137,719 (14% of capital).

# Step 34 - pockets of predictability across NSE stocks: does what worked lately keep working?

What was tested. 181 NSE stocks plus NIFTY 50, daily bars from 2001-01 to 2022-01, with eight rules fixed before the data was read. For each
stock and rule a rolling t-stat is read at every month end: the average divided by its luck-wobble, the amount the average alone would move
if the same history were re-run with different luck, where above 2 is hard to get by chance. A POCKET is a run of month ends where that
t-stat stays above 2.

The question is whether a pocket keeps paying after you notice it, and whether it lasts long enough to be noticed at all. The cost is the
0.0568% round trip at the discount broker, from costs.py, and every figure below is after it.

What happened. The typical pocket ends 4 to 20 months before a trailing window of 6, 12 or 24 months is long enough to see it, so the second
gate fails at every window length. The basket that follows the thesis honestly, the 20 best-looking pairs with the two opening-print rules
left out, shows about Rs 24,770 a month on the test capital, but that figure ignores every stock's own bid-ask spread, which in the thin third of
these names is several times the charges taken out here.

Why this file still matters even though the answer is no. Its central finding has nothing to do with cost: a pocket of predictability ends 4
to 20 months before a trailing window can detect it. That is a statement about timing, not about charges: this rewrite roughly halved the
cost and the middle pocket still lasts 2, 3 and 4 months at the three window lengths, exactly as before.

The rest of the answer is about where the paper profit lives, not about charges either: it sits almost entirely in R2 and R3, the two rules
that trade at a single stock's opening print, and that print is the first trade of the day in a thin name (Tables 11 and 12).

Terms are explained in plain words in GLOSSARY.md (project root).

## The user's thesis (his words, 2026-09-12)

"A strategy works for months to a few years, then stops. Look at the recent window, trade what works now, stop when it fails. The open
question is how long the window should be."

This file tests that claim on 181 NSE stocks plus NIFTY 50 with eight fixed daily rules. If the claim holds, a rule that has been working
for a stock over the last stretch of months (a 'pocket') should keep working for a while after we notice it, and the pocket should last
longer than the time it takes to notice it.

## Pre-registered test (roadmap row 34; written before the numbers were seen)

1. Rule family, fixed, one daily after-cost return series per stock and rule. The cost is the project's one figure from costs.py, a round
trip at the discount broker, 0.0568% of the position's value, charged as 0.0284% per unit of position changed each day (so flat -> long -> flat pays
one round trip, and a long -> short flip pays one too). Every number in every table below is after it:

   R1: two-state chain: long after an up day, short after a down day, hold 1 day.

   R2: overnight after an up day: long close -> next open.

   R3: gap fade: short the session after a gap up > 0.5%, long after a gap down < -0.5%.

   R4: 5-day reversal: long if the last 5 days fell, short if they rose, hold 1 day.

   R5: 20-day reversal: same with 20 days, hold 5 days (five tranches).

   R6: 12-1 momentum: long next month if the 12-month return excluding the last month > 0, else flat.

   R7: turn-of-month: long close T-2 -> close T+3.

   R8: HMM calm-state long: long when filtered P(calm) > 0.5, else flat (file 32 model, yearly refit).

2. A t-stat is the average divided by its luck-wobble, the amount the average alone would move if the same history were re-run with
different luck; above 2 is hard to get by luck. It is read here on the daily after-cost mean over a trailing window of 6, 12 or 24 months
(126, 252 or 504 trading days) at every month end, with at least 80% of the window's days present.

2 (continued). A POCKET is a run of consecutive month ends whose t-stat stays above 2. Reported: how many pockets, how long the average one
and the middle one last (the middle one has half the pockets shorter and half longer), how much of the time a pair sits in one, and whether
pockets bunch up in particular years.

3. The user's test: at every month end whose trailing t-stat is above 2, take the rule's after-cost mean over the NEXT 3, 6 and 12 months
(in percent a month, the daily mean times 21). Compare it with the same stock-rule pair's average over the same length of time taken across
ALL its month ends. The difference, averaged over events, is THE EXTRA.

3 (continued). A block-bootstrap bar (see item 6) works the same extra out on fake histories with no persistence in them; the real extra
must beat the value only 5 in 100 fake histories exceed.

4. The basket: at each month end pick the 20 stock-rule pairs with the highest trailing t-stat, hold 3 months equal weight as three rolling
cohorts (one third of the money re-picked each month), against 200 tries of 20 eligible pairs picked at random. Reported: profit per month,
its t-stat over months, and the months that made money as a count out of the total.

4 (continued). Diagnostic rows, not graded: every eligible pair equal weight, and the 20 pairs with the lowest trailing t-stat.

5. The window question: the middle pocket's length at each window, and the months left after it could have been spotted, which is its length
minus the window. A pocket that lasts 8 months found with a 12-month window was over 4 months before it could be seen.

6. Null: circular block bootstrap (fake histories built by re-drawing whole 60-day chunks of each series, wrapped around, so streaks of
volatility survive but no stretch of good performance is tied to the next), 200 repetitions, seed 7, independently per series inside that
series' own date range. It also gives the multiple-comparisons bar: the best trailing-12-month t-stat found anywhere across all pairs on
fake data, at the value only 5 tries in 100 beat, against the best real one.

7. Pass, per window length: the extra above zero AND above the fake-history bar at every stretch of 3, 6 and 12 months ahead, AND the middle
pocket longer than the window itself. Each stretch is also reported on its own so a partial pass is visible.

8. Known before running: a longer window makes the rolling t-stat smoother, so pockets measured at 24 months are mechanically longer than at
6; that is why a pocket's length is always compared with its own window.

8 (continued). Re-drawing each pair on its own also destroys the way stocks move together. That makes the search bar in item 6 harder to
clear than a joint re-draw would, but it makes the bar in item 3 softer, because events that really arrive together are counted as if they
were independent.

## Data

Read from data/stocks/ (201 files; run with --download to refresh from Kaggle bhavesh09/nse-200-scripts-ohlc-daily-20002022).

Calendar: NIFTY 50 trading days 2000-01-03 to 2022-02-11, 5,503 days. Stock rows on days the index did not trade (2018-11-11 (Sun),
2019-04-28 (Sun)) are dropped: 7 stock(s) affected. Missing days inside a stock's own range are carried forward (zero return that day):
2,384 stock-days in total.

SPLIT CHECK: 19 of 200 stocks have at least one close-to-close day above +100% or below -50% (53 such days); they are EXCLUDED entirely.
Kept: 181 stocks + NIFTY 50 = 182 names x 8 rules = 1,456 series.

Among the kept names the largest single-day move is 64.4% (M&MFIN); two names with well-known splits, INFY 26.5%, RELIANCE 21.4% at most in
a day, show no split-sized jump, so the file is back-adjusted and the 19 excluded names are the residue the uploader missed.

One row is one excluded stock. 'Days beyond the limits' counts the days whose close-to-close move was above +100% or below -50%, which is
what an unadjusted split or bonus looks like; the last column lists the first three of them with the move in percent.

| stock      | first day   | last day   |   trading days |   days beyond the limits | the first three of them                                                           |
|:-----------|:------------|:-----------|---------------:|-------------------------:|:----------------------------------------------------------------------------------|
| BALKRISIND | 2000-01-03  | 2022-02-11 |           4184 |                        1 | EXTREME:1 day(s) (2006-01-27 +17329%); lowprice_years:2000-2001(2)                |
| BERGEPAINT | 2000-01-03  | 2022-02-11 |           5500 |                        2 | EXTREME:2 day(s) (2004-08-24 +398%; 2004-08-25 -79%); lowprice_years:2000-2004(5) |
| COLPAL     | 2008-01-02  | 2022-02-11 |           3488 |                        3 | EXTREME:3 day(s) (2013-08-27 -51%; 2014-03-22 +102%; 2015-02-28 +103%)            |
| DIVISLAB   | 2008-01-02  | 2022-02-11 |           3487 |                        4 | EXTREME:4 day(s) (2013-08-27 -51%; 2014-03-22 +101%; 2014-03-24 -50%; ...)        |
| GODREJPROP | 2010-01-06  | 2022-02-11 |           2998 |                        2 | EXTREME:2 day(s) (2010-05-05 +114%; 2012-03-06 -54%)                              |
| GUJGASLTD  | 2008-01-02  | 2022-02-11 |           3409 |                        1 | EXTREME:1 day(s) (2016-12-19 -80%)                                                |
| HAVELLS    | 2008-01-02  | 2022-02-11 |           3488 |                        4 | EXTREME:4 day(s) (2010-05-10 +419%; 2012-07-30 -80%; 2014-03-22 +399%; ...)       |
| HCLTECH    | 2000-01-12  | 2022-02-11 |           5493 |                        2 | EXTREME:2 day(s) (2000-11-27 +107%; 2000-11-29 -51%)                              |
| HEROMOTOCO | 2000-01-03  | 2022-02-11 |           5501 |                        2 | EXTREME:2 day(s) (2001-03-12 +384%; 2001-03-14 -79%)                              |
| LUPIN      | 2000-01-03  | 2022-02-11 |           5455 |                        1 | EXTREME:1 day(s) (2001-09-10 +1149%); lowprice_years:2000-2001(2)                 |
| MINDTREE   | 2008-01-02  | 2022-02-11 |           3488 |                        4 | EXTREME:4 day(s) (2013-01-24 -51%; 2014-03-22 +307%; 2014-03-24 -75%; ...)        |
| NATCOPHARM | 2008-01-02  | 2022-02-11 |           3413 |                        5 | EXTREME:5 day(s) (2013-10-30 -79%; 2014-03-22 +407%; 2014-03-24 -80%; ...)        |
| NATIONALUM | 2000-01-03  | 2022-02-11 |           5500 |                        1 | EXTREME:1 day(s) (2011-03-15 -55%)                                                |
| SUNPHARMA  | 2000-01-03  | 2022-02-11 |           5500 |                        2 | EXTREME:2 day(s) (2000-03-06 +176%; 2000-03-08 -68%)                              |
| TATAMOTORS | 2000-01-03  | 2022-02-11 |           5500 |                       14 | EXTREME:14 day(s) (2003-05-09 -68%; 2003-05-12 +215%; 2003-06-11 -64%; ...)       |
| TECHM      | 2006-08-29  | 2022-02-11 |           3830 |                        1 | EXTREME:1 day(s) (2015-03-19 -51%)                                                |
| TORNTPHARM | 2008-01-02  | 2022-02-11 |           3486 |                        2 | EXTREME:2 day(s) (2010-04-30 +112%; 2013-07-22 -51%)                              |
| UPL        | 2000-01-03  | 2022-02-11 |           5468 |                        1 | EXTREME:1 day(s) (2004-01-23 -92%)                                                |
| YESBANK    | 2005-07-13  | 2022-02-11 |           4111 |                        1 | EXTREME:1 day(s) (2020-03-06 -56%)                                                |

What this table says: 19 names carry unadjusted jumps and are out of every table below; TATAMOTORS alone has 14 such days.

Worth noticing: the limits are porous. A 1:1 bonus lands at -50% plus the day's move, so it is caught only half the time. Among the KEPT
names there are 33 days with a move between 30% and 50% in size; they stay in, as pre-registered, and each one inflates the t-stat of
whichever rule happened to be on the right side of it for a whole window.

PRICE FLOOR (a data-quality filter decided after a 5-stock test run and before the full run; the rule family and the test are unchanged):
back-adjusted prices are rounded to Rs 0.01, so a stock whose adjusted price was Rs 2 in 2000 moves 0.5% per tick and every reversal rule
'earns' the rounding. Stock-years whose median adjusted close is below Rs 10 are removed from every series: 82 stock-years, 19,543 stock-
days, 26 stocks affected, calendar years 2000 to 2020.

Series length: 4 kept stock(s) have fewer than 504 rows (listed after 2019) and never reach a 24-month window. Return series start
2001-01-01 (signals use 2000 as warm-up); month grid 2001-01 to 2022-01, 253 month ends; the partial final month 2022-02 is not a month end.

Days with the open exactly equal to the previous close: 4.5% of stock-days in 2001-2010 and 4.8% in 2011-2022; they count as zero gaps for
R2 and R3.

HMM (R8): fitted per stock on daily log returns, first fit once 750 training days exist (about 3 years), yearly refit, 2,121 fits in total,
mean 27 EM rounds per fit, 2.0 minutes on 11 worker(s). The fit is coarser than file 32's to keep the runtime down: one k-means start plus
one random start of 10 EM rounds each, plus last year's fit as a warm start, the best of the three run to convergence with at most 100
rounds (file 32 uses five starts of 20 rounds and up to 300). R8 series start about three years after the stock's first day.

COST (caveat): the 0.0568% round trip from costs.py is the exchange's and the government's charges on a NIFTY position. A single stock's own
bid-ask spread, the difference between the price you can buy at and the price you can sell at, is not in it and is not measured anywhere in
this file; in the thin third of these names it is several times larger than the charges. Every after-cost figure for a stock here is
therefore a ceiling, not an account figure.

OPENING PRINT (caveat, known before the run but its size was not): R2 and R3 are the two rules that trade at the day's opening price. For a
single stock that price is the first trade of the day, which in a thin stock can sit far from where size could be dealt, and for most of
this history there was no pre-open call auction to settle it (the auction's start date is not verified in this file).

A profit that lives in that print is not money you can collect. The Diagnostics section splits R2 and R3 by liquidity and by the two halves
of the history for this reason.

SURVIVORSHIP (the list contains only names that were still in the NIFTY 200 in 2022, so companies that collapsed earlier are missing): this
flatters every long-only rule (R6, R7, R8) in level, because the kept names went up on average. It does not by itself create persistence of
a rule's edge, which is what is tested.

## Table 1 - the rule family over the whole history, all kept names pooled, after cost

One row is one rule, pooled over every kept stock and NIFTY itself. 'Stock-rule pairs' counts the pairs with more than a year of data;
'daily results' counts the daily after-cost returns behind the row; 'profit per day' and 'profit per month' are averages over all of them,
the monthly figure being the daily one multiplied by 21 trading days.

A 't-stat' is the average divided by its luck-wobble, the amount the average alone would move if the same history were re-run with different
luck; above 2 in size is hard to get by chance. The last column counts complete position changes in a year.

| rule   |   stock-rule pairs |   daily results |   profit per day, % |   profit per month, % |   middle pair's t-stat | pairs with a t-stat above 2   | pairs with a t-stat below -2   |   round trips a year |
|:-------|-------------------:|----------------:|--------------------:|----------------------:|-----------------------:|:------------------------------|:-------------------------------|---------------------:|
| R1     |                181 |          626350 |             +0.0495 |                +1.039 |                  +1.03 | 56 of 181 (31%)               | 5 of 181 (3%)                  |                  128 |
| R2     |                181 |          626350 |             +0.0854 |                +1.793 |                  +5.10 | 154 of 181 (85%)              | 3 of 181 (2%)                  |                  128 |
| R3     |                181 |          626350 |             +0.2798 |                +5.875 |                  +7.55 | 158 of 181 (87%)              | 0 of 181 (0%)                  |                  132 |
| R4     |                181 |          626350 |             -0.0483 |                -1.014 |                  -1.08 | 2 of 181 (1%)                 | 44 of 181 (24%)                |                   53 |
| R5     |                181 |          626350 |             -0.0400 |                -0.839 |                  -1.00 | 1 of 181 (1%)                 | 31 of 181 (17%)                |                   12 |
| R6     |                181 |          626350 |             +0.0583 |                +1.225 |                  +1.89 | 82 of 181 (45%)               | 0 of 181 (0%)                  |                    1 |
| R7     |                181 |          626350 |             +0.0633 |                +1.329 |                  +3.11 | 145 of 181 (80%)              | 0 of 181 (0%)                  |                   13 |
| R8     |                170 |          484142 |             +0.0643 |                +1.350 |                  +1.75 | 74 of 170 (44%)               | 0 of 170 (0%)                  |                   14 |

What this table says: over the whole history, R3 is the best rule at +5.88% per month and R4 the worst at -1.01%; R4, R5 lose after cost on
average.

Worth noticing: 672 of the 1,456 stock-rule pairs have a t-stat above 2 over the WHOLE history, most of them in R3; R3 trades at the opening
print, and +5.88% a month after cost from a daily rule on single stocks is far beyond anything the index gave in steps 1-19, so the
Diagnostics section asks where it comes from.

## Table 2 - how many pockets, how long they last, how much of the time a pair is in one

One row is one window length and one rule ('all' pools the eight rules). 'Months that could be judged' counts the month ends where the
trailing t-stat could be worked out, summed over every stock-rule pair. 'Pockets' counts the runs of consecutive month ends with a t-stat
above 2.

'Average pocket' and 'middle pocket' are how long a run lasts in months: the middle one is the value with half the pockets shorter and half
longer. 'Time spent in a pocket' is how many of the judged months sat above a t-stat of 2.

| window   | rule   |   months that could be judged |   pockets |   average pocket, months |   middle pocket, months |   longest pocket, months | time spent in a pocket   |
|:---------|:-------|------------------------------:|----------:|-------------------------:|------------------------:|-------------------------:|:-------------------------|
| 6 months | R1     |                         29364 |       531 |                     2.40 |                     2.0 |                       18 | 1273 of 29364 (4%)       |
| 6 months | R2     |                         29364 |      1831 |                     5.43 |                     4.0 |                       53 | 9948 of 29364 (34%)      |
| 6 months | R3     |                         29347 |      1597 |                     6.84 |                     3.0 |                      151 | 10926 of 29347 (37%)     |
| 6 months | R4     |                         29365 |       196 |                     1.87 |                     1.0 |                       11 | 367 of 29365 (1%)        |
| 6 months | R5     |                         29366 |       244 |                     1.76 |                     1.0 |                        8 | 429 of 29366 (1%)        |
| 6 months | R6     |                         24097 |       564 |                     2.33 |                     1.0 |                       15 | 1314 of 24097 (5%)       |
| 6 months | R7     |                         29410 |       985 |                     2.42 |                     2.0 |                       14 | 2385 of 29410 (8%)       |
| 6 months | R8     |                         22472 |       582 |                     2.13 |                     1.0 |                       12 | 1239 of 22472 (6%)       |
| 6 months | all    |                        222785 |      6530 |                     4.27 |                     2.0 |                      151 | 27881 of 222785 (13%)    |

| window    | rule   |   months that could be judged |   pockets |   average pocket, months |   middle pocket, months |   longest pocket, months | time spent in a pocket   |
|:----------|:-------|------------------------------:|----------:|-------------------------:|------------------------:|-------------------------:|:-------------------------|
| 12 months | R1     |                         28503 |       445 |                     3.77 |                     2.0 |                       31 | 1676 of 28503 (6%)       |
| 12 months | R2     |                         28503 |      1238 |                     9.85 |                     6.0 |                      110 | 12195 of 28503 (43%)     |
| 12 months | R3     |                         28503 |      1007 |                    14.11 |                     4.0 |                      201 | 14213 of 28503 (50%)     |
| 12 months | R4     |                         28504 |       123 |                     2.79 |                     1.0 |                       14 | 343 of 28504 (1%)        |
| 12 months | R5     |                         28505 |       122 |                     2.23 |                     1.0 |                       14 | 272 of 28505 (1%)        |
| 12 months | R6     |                         26272 |       511 |                     3.91 |                     2.0 |                       22 | 1999 of 26272 (8%)       |
| 12 months | R7     |                         28543 |       970 |                     4.02 |                     2.0 |                       33 | 3904 of 28543 (14%)      |
| 12 months | R8     |                         21704 |       502 |                     3.86 |                     2.0 |                       20 | 1936 of 21704 (9%)       |
| 12 months | all    |                        219037 |      4918 |                     7.43 |                     3.0 |                      201 | 36538 of 219037 (17%)    |

| window    | rule   |   months that could be judged |   pockets |   average pocket, months |   middle pocket, months |   longest pocket, months | time spent in a pocket   |
|:----------|:-------|------------------------------:|----------:|-------------------------:|------------------------:|-------------------------:|:-------------------------|
| 24 months | R1     |                         26716 |       355 |                     6.25 |                     3.0 |                       60 | 2219 of 26716 (8%)       |
| 24 months | R2     |                         26716 |       808 |                    17.42 |                     7.0 |                      192 | 14078 of 26716 (53%)     |
| 24 months | R3     |                         26716 |       573 |                    29.05 |                     7.0 |                      210 | 16645 of 26716 (62%)     |
| 24 months | R4     |                         26717 |        80 |                     3.67 |                     1.5 |                       28 | 294 of 26717 (1%)        |
| 24 months | R5     |                         26717 |        61 |                     3.36 |                     1.0 |                       26 | 205 of 26717 (1%)        |
| 24 months | R6     |                         26489 |       448 |                     6.07 |                     3.0 |                       45 | 2719 of 26489 (10%)      |
| 24 months | R7     |                         26744 |       834 |                     6.80 |                     3.0 |                       64 | 5671 of 26744 (21%)      |
| 24 months | R8     |                         20124 |       446 |                     5.47 |                     2.0 |                       37 | 2441 of 20124 (12%)      |
| 24 months | all    |                        206939 |      3605 |                    12.28 |                     4.0 |                      210 | 44272 of 206939 (21%)    |

What this table says: a stock-rule pair is in a pocket 13% of the time with a 6-month window, 17% with 12 months and 21% with 24, and the
middle pocket lasts 2, 3 and 4 months.

Worth noticing: for a pair with no edge at all a t-stat above 2 happens about 2.3% of the time by luck, so these shares are far higher than
luck alone. That is because many pairs (the long-only rules on names that survived to 2022 above all) have a positive average over the whole
history, and a rolling window over such a pair sits above 2 for long stretches.

Worth noticing: with a 12-month window most pockets belong to R2; the longest single pocket in the data is 210 months.

## Table 3 - do pockets bunch up in particular years? Share of pairs in a pocket, by year and rule, 12-month window

One row is one calendar year. The R1 to R8 columns and 'all' give the share of that year's judged months whose trailing 12-month t-stat was
above 2, in percent. The last column is the index's own average close-to-close move that year, in percent a month, for context.

|   year | R1   | R2   | R3   | R4   | R5   | R6   | R7   | R8   | all   |   NIFTY itself, % a month |
|-------:|:-----|:-----|:-----|:-----|:-----|:-----|:-----|:-----|:------|--------------------------:|
|   2001 | 8%   | 30%  | 45%  | 4%   | 0%   | 0%   | 0%   | -    | 13%   |                    -1.200 |
|   2002 | 10%  | 58%  | 77%  | 3%   | 1%   | 1%   | 15%  | -    | 24%   |                     0.400 |
|   2003 | 13%  | 58%  | 81%  | 3%   | 1%   | 23%  | 20%  | -    | 29%   |                     4.600 |
|   2004 | 13%  | 56%  | 70%  | 0%   | 0%   | 17%  | 28%  | 0%   | 25%   |                     1.200 |
|   2005 | 9%   | 57%  | 81%  | 0%   | 0%   | 18%  | 34%  | 23%  | 28%   |                     2.700 |
|   2006 | 5%   | 51%  | 86%  | 0%   | 1%   | 15%  | 32%  | 26%  | 27%   |                     3.100 |
|   2007 | 6%   | 48%  | 84%  | 1%   | 1%   | 8%   | 5%   | 14%  | 21%   |                     4.000 |
|   2008 | 15%  | 32%  | 86%  | 0%   | 0%   | 2%   | 6%   | 1%   | 19%   |                    -5.400 |
|   2009 | 13%  | 31%  | 75%  | 1%   | 0%   | 5%   | 8%   | 11%  | 19%   |                     5.400 |
|   2010 | 3%   | 49%  | 73%  | 1%   | 0%   | 14%  | 33%  | 24%  | 25%   |                     1.500 |
|   2011 | 7%   | 33%  | 73%  | 1%   | 1%   | 2%   | 10%  | 2%   | 17%   |                    -2.200 |
|   2012 | 4%   | 23%  | 66%  | 2%   | 0%   | 4%   | 13%  | 5%   | 15%   |                     2.100 |
|   2013 | 5%   | 23%  | 59%  | 1%   | 1%   | 2%   | 13%  | 4%   | 14%   |                     0.700 |
|   2014 | 6%   | 42%  | 41%  | 1%   | 1%   | 12%  | 14%  | 14%  | 17%   |                     2.400 |
|   2015 | 6%   | 63%  | 30%  | 1%   | 2%   | 13%  | 17%  | 12%  | 18%   |                    -0.200 |
|   2016 | 4%   | 44%  | 29%  | 2%   | 2%   | 2%   | 8%   | 3%   | 12%   |                     0.300 |
|   2017 | 3%   | 51%  | 35%  | 2%   | 1%   | 10%  | 15%  | 13%  | 16%   |                     2.200 |
|   2018 | 3%   | 42%  | 43%  | 1%   | 1%   | 5%   | 3%   | 5%   | 13%   |                     0.300 |
|   2019 | 4%   | 32%  | 29%  | 3%   | 2%   | 1%   | 0%   | 1%   | 9%    |                     1.100 |
|   2020 | 4%   | 20%  | 21%  | 0%   | 0%   | 2%   | 1%   | 3%   | 7%    |                     1.600 |
|   2021 | 7%   | 78%  | 21%  | 0%   | 1%   | 15%  | 30%  | 18%  | 21%   |                     1.900 |
|   2022 | 4%   | 83%  | 24%  | 0%   | 2%   | 7%   | 40%  | 7%   | 21%   |                     0.200 |

What this table says: the share of series in a pocket swings from 7% (2020) to 29% (2003), so pockets arrive together in some years and
vanish in others rather than one stock at a time.

Worth noticing: across the 22 years the pocket share and the index's own return have a Spearman rank correlation (how similarly two lists
are ordered, from -1 to +1) of +0.42 (p = 0.053); pocket years lean towards the index's good years but the link is weak, and the R3 column
falls steadily from the 2000s to the 2020s whatever the index did.

## Table 4 - the user's test: after a pocket is seen, what does the rule make next?

One row is one window length and one length of time looked at afterwards. 'Events' counts the month ends with a trailing t-stat above 2 and
a full stretch of data ahead, summed over every stock-rule pair. 'After a pocket' is what the rule then made over that stretch, in percent a
month.

'Usual result' is what the same pairs made over the same length of time averaged over ALL their month ends, and 'the extra' is the first
minus the second: positive means what worked lately kept working better than usual.

The 'fake histories' columns are the same extra worked out on block-bootstrapped histories, which keep each series' streakiness but tie no
good stretch to the next: the average over 200 tries, and the value only 5 tries in 100 beat. 'Clears the bar' means the real extra is above
zero and above that value.

| window   |   months ahead |   events |   after a pocket, % a month |   usual result, % a month |   the extra, % a month |   fake histories, average extra |   fake histories, 95th highest in 100 |   how often the fake beat the real | clears the bar   |
|:---------|---------------:|---------:|----------------------------:|--------------------------:|-----------------------:|--------------------------------:|--------------------------------------:|-----------------------------------:|:-----------------|
| 6 months |              3 |    27178 |                      +5.371 |                    +4.095 |                 +1.276 |                          -0.005 |                                +0.064 |                              0.000 | yes              |
| 6 months |              6 |    26512 |                      +5.321 |                    +4.133 |                 +1.188 |                          -0.073 |                                -0.017 |                              0.000 | yes              |
| 6 months |             12 |    25169 |                      +5.167 |                    +4.207 |                 +0.960 |                          -0.108 |                                -0.067 |                              0.000 | yes              |

| window    |   months ahead |   events |   after a pocket, % a month |   usual result, % a month |   the extra, % a month |   fake histories, average extra |   fake histories, 95th highest in 100 |   how often the fake beat the real | clears the bar   |
|:----------|---------------:|---------:|----------------------------:|--------------------------:|-----------------------:|--------------------------------:|--------------------------------------:|-----------------------------------:|:-----------------|
| 12 months |              3 |    35567 |                      +4.792 |                    +4.002 |                 +0.790 |                          -0.090 |                                -0.044 |                              0.000 | yes              |
| 12 months |              6 |    34512 |                      +4.741 |                    +4.051 |                 +0.690 |                          -0.120 |                                -0.070 |                              0.000 | yes              |
| 12 months |             12 |    32766 |                      +4.581 |                    +4.106 |                 +0.475 |                          -0.136 |                                -0.096 |                              0.000 | yes              |

| window    |   months ahead |   events |   after a pocket, % a month |   usual result, % a month |   the extra, % a month |   fake histories, average extra |   fake histories, 95th highest in 100 |   how often the fake beat the real | clears the bar   |
|:----------|---------------:|---------:|----------------------------:|--------------------------:|-----------------------:|--------------------------------:|--------------------------------------:|-----------------------------------:|:-----------------|
| 24 months |              3 |    43390 |                      +3.913 |                    +3.859 |                 +0.054 |                          -0.134 |                                -0.090 |                              0.000 | yes              |
| 24 months |              6 |    42559 |                      +3.859 |                    +3.873 |                 -0.014 |                          -0.145 |                                -0.104 |                              0.000 | no               |
| 24 months |             12 |    41297 |                      +3.761 |                    +3.863 |                 -0.102 |                          -0.151 |                                -0.113 |                              0.025 | no               |

What this table says: the real extra is above zero in 7 of the 9 boxes and clears both conditions, above zero and above the fake-history
bar, in 7 of 9. The extra after a pocket is larger than streakiness alone produces in most boxes, and it shrinks as the window grows; Table
5 and the Diagnostics say which rules carry it.

Worth noticing: the fake histories themselves produce an extra of -0.107% a month on average, not zero. The usual-result column includes the
trailing window's own days, because they are the forward returns of earlier month ends, so picking a high trailing window lifts that column
and pushes the extra down by arithmetic alone. The real data carries the same bias, which is why the fake histories, not zero, set the bar.

The bar is a soft one: the fake histories are drawn one pair at a time, so the 25,169 or more events in a box are treated as independent,
while Table 3 shows pockets arriving together in calendar years. The fake histories are therefore packed too tightly around their average,
and the last column reads as more certain than it is. Read the extra's sign and size, not that column.

## Table 5 - the same test rule by rule, 12-month window, next 3 months, each rule against its own bar

One row is one rule. 'Events' counts the month ends with a trailing 12-month t-stat above 2 and three months of data ahead, over every name.
The three middle columns are as in Table 4, in percent a month; the bar is the same one, worked out on this rule's pairs alone.

| rule   |   events |   after a pocket, % a month |   usual result, % a month |   the extra, % a month |   fake histories, 95th highest in 100 | clears the bar   |
|:-------|---------:|----------------------------:|--------------------------:|-----------------------:|--------------------------------------:|:-----------------|
| R1     |     1642 |                      +3.551 |                    +2.596 |                 +0.956 |                                -0.036 | yes              |
| R2     |    11713 |                      +2.447 |                    +2.175 |                 +0.271 |                                +0.036 | yes              |
| R3     |    14085 |                      +8.571 |                    +7.128 |                 +1.443 |                                +0.071 | yes              |
| R4     |      340 |                      -0.113 |                    -0.162 |                 +0.048 |                                +0.361 | no               |
| R5     |      267 |                      -0.836 |                    -0.242 |                 -0.594 |                                +0.129 | no               |
| R6     |     1939 |                      +2.803 |                    +1.852 |                 +0.951 |                                -0.015 | yes              |
| R7     |     3689 |                      +1.586 |                    +1.465 |                 +0.121 |                                -0.043 | yes              |
| R8     |     1892 |                      +2.230 |                    +1.762 |                 +0.468 |                                -0.081 | yes              |

What this table says: the extra is largest for R3 (+1.443% a month) and smallest for R5 (-0.594%); 7 of 8 rules show a positive extra on the
real data and 6 of 8 (R1, R2, R3, R6, R7, R8) clear their own bar.

Worth noticing: R2 and R3 supply 25798 of 35567 (73%) of the events, so the pooled extra in Table 4 is mostly theirs.

## Table 6 - the 20 best-looking stock-rule pairs each month, held 3 months

One row is one window length and one way of choosing which pairs to hold. 'Months' counts the months with at least one third of the money
invested; 'profit per month' is the basket's average after-cost return, in percent; 't-stat' is that average divided by its luck-wobble
across months.

'Months that made money' is a count out of the total; for the random rows it is the average share over 200 tries, and how often a random try
matched the real basket. 'Decision months' counts the month ends with at least 20 eligible pairs. The rows marked diagnostic are not graded;
the two without R2/R3 repeat the contest with the two opening-print rules removed.

| window   | how the pairs were chosen                                    |   months |   profit per month, % |   t-stat | months that made money                    |   decision months |
|:---------|:-------------------------------------------------------------|---------:|----------------------:|---------:|:------------------------------------------|------------------:|
| 6 months | the 20 best-looking                                          |      248 |                +9.719 |   +23.50 | 246 of 248 (99%)                          |               248 |
| 6 months | 20 picked at random, average                                 |      248 |                +1.663 |   +12.37 | 83% on average                            |               248 |
| 6 months | 20 picked at random, 95th highest in 100                     |      248 |                +1.798 |   +14.01 | random matched the real 0.000 of the time |               248 |
| 6 months | every eligible pair, equal weight (diagnostic)               |      248 |                +1.661 |   +15.46 | 221 of 248 (89%)                          |               248 |
| 6 months | the 20 worst-looking (diagnostic)                            |      248 |                -0.898 |    -5.50 | 91 of 248 (37%)                           |               248 |
| 6 months | the 20 best-looking without R2/R3 (diagnostic)               |      248 |                +2.183 |    +9.11 | 183 of 248 (74%)                          |               248 |
| 6 months | 20 at random without R2/R3, 95th highest in 100 (diagnostic) |      248 |                +0.690 |    +4.83 | random matched the real 0.000 of the time |               248 |

| window    | how the pairs were chosen                                    |   months |   profit per month, % |   t-stat | months that made money                    |   decision months |
|:----------|:-------------------------------------------------------------|---------:|----------------------:|---------:|:------------------------------------------|------------------:|
| 12 months | the 20 best-looking                                          |      243 |               +10.287 |   +23.85 | 242 of 243 (100%)                         |               243 |
| 12 months | 20 picked at random, average                                 |      243 |                +1.610 |   +12.10 | 82% on average                            |               243 |
| 12 months | 20 picked at random, 95th highest in 100                     |      243 |                +1.764 |   +13.68 | random matched the real 0.000 of the time |               243 |
| 12 months | every eligible pair, equal weight (diagnostic)               |      243 |                +1.621 |   +15.03 | 215 of 243 (88%)                          |               243 |
| 12 months | the 20 worst-looking (diagnostic)                            |      243 |                -1.010 |    -5.37 | 85 of 243 (35%)                           |               243 |
| 12 months | the 20 best-looking without R2/R3 (diagnostic)               |      243 |                +2.477 |    +9.67 | 192 of 243 (79%)                          |               243 |
| 12 months | 20 at random without R2/R3, 95th highest in 100 (diagnostic) |      243 |                +0.703 |    +5.04 | random matched the real 0.000 of the time |               243 |

| window    | how the pairs were chosen                                    |   months |   profit per month, % |   t-stat | months that made money                    |   decision months |
|:----------|:-------------------------------------------------------------|---------:|----------------------:|---------:|:------------------------------------------|------------------:|
| 24 months | the 20 best-looking                                          |      233 |                +9.791 |   +24.38 | 233 of 233 (100%)                         |               233 |
| 24 months | 20 picked at random, average                                 |      233 |                +1.514 |   +11.49 | 82% on average                            |               233 |
| 24 months | 20 picked at random, 95th highest in 100                     |      233 |                +1.678 |   +13.22 | random matched the real 0.000 of the time |               233 |
| 24 months | every eligible pair, equal weight (diagnostic)               |      233 |                +1.520 |   +14.29 | 204 of 233 (88%)                          |               233 |
| 24 months | the 20 worst-looking (diagnostic)                            |      233 |                -1.331 |    -5.48 | 76 of 233 (33%)                           |               233 |
| 24 months | the 20 best-looking without R2/R3 (diagnostic)               |      233 |                +2.124 |    +8.38 | 185 of 233 (79%)                          |               233 |
| 24 months | 20 at random without R2/R3, 95th highest in 100 (diagnostic) |      233 |                +0.713 |    +4.99 | random matched the real 0.000 of the time |               233 |

What this table says: picking the 20 best-looking pairs each month beats the random-pick bar at every window length; it makes +9.72, +10.29,
+9.79% a month at 6, 12 and 24 months against a random bar of +1.80, +1.76, +1.68%.

Worth noticing: without R2 and R3 the 20 best-looking make +2.18, +2.48, +2.12% a month against a random bar of +0.69, +0.70, +0.71%, so it
still beats random at 6, 12, 24 months; the 20 worst-looking make -0.90, -1.01, -1.33%.

## Table 7 - the window question: how long a pocket lasts against how long it takes to see it

One row is one window length, which is also how many months of history the rolling t-stat needs, so it is how long you must wait before a
pocket can be spotted at all. 'Middle' and 'average pocket' are how long the runs last in months.

'Months left after spotting it' is the pocket's length minus that wait: negative means the pocket was typically over before it could be
seen. The last three columns are the same figures on the fake histories, which have no persistence built into them, against the real ones.

|   window, months you must wait |   pockets |   middle pocket, months |   average pocket, months |   middle months left after spotting it |   average months left after spotting it | pockets that outlive the wait   |   fake histories, middle pocket | fake histories, time in a pocket   | real, time in a pocket   |
|-------------------------------:|----------:|------------------------:|-------------------------:|---------------------------------------:|----------------------------------------:|:--------------------------------|--------------------------------:|:-----------------------------------|:-------------------------|
|                              6 |      6530 |                     2.0 |                     4.27 |                                   -4.0 |                                   -1.73 | 1092 of 6530 (17%)              |                            2.00 | 12%                                | 13%                      |
|                             12 |      4918 |                     3.0 |                     7.43 |                                   -9.0 |                                   -4.57 | 756 of 4918 (15%)               |                            3.00 | 17%                                | 17%                      |
|                             24 |      3605 |                     4.0 |                    12.28 |                                  -20.0 |                                  -11.72 | 475 of 3605 (13%)               |                            3.55 | 23%                                | 21%                      |

What this table says: the average months left after spotting a pocket is NEGATIVE at 6, 12, 24 months: by the time the window is long enough
to call something a pocket, the typical pocket has already ended.

Worth noticing: the fake histories with no persistence at all give a middle pocket of 2.0, 3.0, 3.5 months and put a pair in a pocket 12%,
17%, 23% of the time at 6, 12 and 24 months, against 13%, 17%, 21% on the real data. A rolling t-stat produces runs above 2 on its own,
because consecutive windows share most of their days. At 12 months the fake data makes pockets at least as long and as often as the real
data: the real pockets are no more persistent than pure streakiness.

## Table 8 - searching everything at once: the best trailing t-stat anywhere, real against fake

One row is one window length. 'Pair-months searched' counts how many trailing t-stats exist at all; 'best real t-stat' is the single highest
one found across every stock-rule pair and every month end.

The fake-history columns are the highest t-stat found inside each fake history, averaged and at the value only 5 tries in 100 beat, over 200
tries, and how often a fake history's best matched or beat the real best. The last two columns repeat the share of months above a t-stat of
2, real and fake.

| window    |   pair-months searched |   best real t-stat |   fake histories, average best t-stat |   fake histories, 95th highest best t-stat |   how often the fake beat the real | real, time in a pocket   | fake histories, time in a pocket   |
|:----------|-----------------------:|-------------------:|--------------------------------------:|-------------------------------------------:|-----------------------------------:|:-------------------------|:-----------------------------------|
| 6 months  |                 222785 |               9.40 |                                  8.44 |                                      10.44 |                              0.095 | 13%                      | 12%                                |
| 12 months |                 219037 |              11.72 |                                  9.48 |                                      10.67 |                              0.005 | 17%                      | 17%                                |
| 24 months |                 206939 |              13.30 |                                 11.21 |                                      12.30 |                              0.005 | 21%                      | 23%                                |

What this table says: searching 219,037 pair-months with a 12-month window finds a best real t-stat of 11.7, against a bar of 10.7 that pure
streakiness reaches 5 times in 100; the real best is above the bar, so at least one pair-window is more than the search would find on
nothing.

Worth noticing: the best real t-stat with a 12-month window is R3 on CHOLAFIN in the 12 months ending 2012-12; the largest single-day move
of that stock inside the window is 14.0%, so the window is not made by one outsized day.

## Diagnostics added after the first run (not part of the pre-registered grade)

Gate 1 can pass for two dull reasons. The first: a long-only rule on a stock in a long rise shows a t-stat above 2, and the next months are
also good because the rise continues. The 60-day block bootstrap breaks a multi-year rise into chunks, so the bar it sets is too low for
that case.

The second: a rule whose profit sits in a price you cannot deal at, the single-stock opening print, shows a t-stat above 2 for as long as
that print stays noisy, which is years. Four checks follow: the extra split by rule group, which rules the basket picks, R2 and R3 split by
liquidity and period, and the whole test with R2 and R3 removed.

### Table 9 - the same test split by rule group, 12-month window, next 3 months

One row is one group of rules: R1 to R5 take long and short positions and can only profit from direction repeating itself, while R6 to R8
are long or flat and also profit when the stock simply rises. The columns are as in Table 4, in percent a month, with the bar taken from the
same fake histories.

| group            |   events |   after a pocket, % a month |   usual result, % a month |   the extra, % a month |   fake histories, average extra |   fake histories, 95th highest in 100 | clears the bar   |
|:-----------------|---------:|----------------------------:|--------------------------:|-----------------------:|--------------------------------:|--------------------------------------:|:-----------------|
| long/short R1-R5 |    28047 |                      +5.525 |                    +4.636 |                 +0.889 |                          -0.051 |                                +0.002 | yes              |
| long-only R6-R8  |     7520 |                      +2.062 |                    +1.639 |                 +0.422 |                          -0.252 |                                -0.136 | yes              |

What this table says: the extra after a pocket is +0.889% a month for the long/short rules (bar +0.002) and +0.422% for the long-only rules
(bar -0.136); both groups clear their bar, so the persistence is not only the market's trend.

### Table 10 - which rules the basket picks: the rule mix of the 20 best-looking pairs

One row is one window length and one set of rules allowed in ('all rules' is the graded contest, 'without R2/R3' the diagnostic one). The R1
to R8 columns give the share of all 20 best-looking picks, over every decision month, that came from that rule, in percent. The last column
counts the picks that came from the long-only rules R6 to R8.

| window    | rules allowed   | R1   | R2   | R3   | R4   | R5   | R6   | R7   | R8   | share that are long-only rules   |
|:----------|:----------------|:-----|:-----|:-----|:-----|:-----|:-----|:-----|:-----|:---------------------------------|
| 6 months  | all rules       | 1%   | 38%  | 60%  | 0%   | 0%   | 0%   | 0%   | 0%   | 29 of 4960 (1%)                  |
| 6 months  | without R2/R3   | 27%  | 0%   | 0%   | 8%   | 8%   | 15%  | 29%  | 13%  | 2866 of 4960 (58%)               |
| 12 months | all rules       | 1%   | 32%  | 67%  | 0%   | 0%   | 0%   | 0%   | 0%   | 12 of 4860 (0%)                  |
| 12 months | without R2/R3   | 26%  | 0%   | 0%   | 5%   | 3%   | 16%  | 34%  | 15%  | 3147 of 4860 (65%)               |
| 24 months | all rules       | 1%   | 27%  | 72%  | 0%   | 0%   | 0%   | 0%   | 0%   | 10 of 4660 (0%)                  |
| 24 months | without R2/R3   | 23%  | 0%   | 0%   | 3%   | 1%   | 16%  | 42%  | 15%  | 3414 of 4660 (73%)               |

What this table says: 0% to 1% of the picks are long-only rules and 98% to 99% are R2 or R3; the basket is almost entirely the two opening-
print rules, so its return against random pairs is the size of that print's noise, not a rule that comes and goes.

Worth noticing: with R2 and R3 removed, R1 (long after an up day, short after a down day) takes 23% to 27% of the picks; R1 on a thin stock
also lives on the closing print, which in a stock that trades rarely is stale and moves in steps, so the 'without R2/R3' rows are not free
of the same problem.

### Table 11 - R2 and R3 by liquidity and period: is the opening-print profit where the thin stocks are?

One row is one liquidity third and one stretch of years. The kept stocks are ranked each year by that year's middle rupee turnover (price
times volume) and split into thirds; the last two rows are the index itself. 'Profit per day' is the rule's average daily after-cost return
over those days, in percent, and the last column counts the daily results behind each row.

| stocks          | period    |   R2 profit per day, % |   R2 t-stat |   R3 profit per day, % |   R3 t-stat |   daily results |
|:----------------|:----------|-----------------------:|------------:|-----------------------:|------------:|----------------:|
| thin third      | 2001-2010 |                 +0.090 |       +13.9 |                 +0.846 |       +72.7 |           54539 |
| thin third      | 2011-2022 |                 +0.072 |       +31.5 |                 +0.293 |       +61.5 |          142994 |
| middle third    | 2001-2010 |                 +0.154 |       +31.1 |                 +0.556 |       +52.1 |           62833 |
| middle third    | 2011-2022 |                 +0.082 |       +23.0 |                 +0.153 |       +34.5 |          145471 |
| liquid third    | 2001-2010 |                 +0.117 |       +26.0 |                 +0.312 |       +32.1 |           67651 |
| liquid third    | 2011-2022 |                 +0.060 |       +32.4 |                 +0.060 |       +14.0 |          146854 |
| NIFTY 50 itself | 2001-2010 |                 -0.019 |        -8.3 |                 +0.009 |        +2.3 |            2498 |
| NIFTY 50 itself | 2011-2022 |                 +0.049 |        +5.6 |                 +0.000 |        +0.0 |            2755 |

What this table says: R3 makes +0.846% a day after cost in the thinnest third of stock-years in 2001-2010 and +0.060% in the most liquid
third in 2011-2022, and +0.0043% a day on NIFTY over the whole period (t-stat +0.7); the profit shrinks with liquidity, with time, and
vanishes on the index, which is what a noisy first-trade print produces and not what a market-wide reversal would.

Worth noticing: the same ranking holds for R2 (overnight after an up day); a stock whose open is often marked away from the previous close
pays both rules on paper. The index's own open in data/NIFTY 50_day.csv sits only 0.07% from the previous close on average in 2001-2010
against 0.41% from 2011, so its 2001-2010 rows say little (R2 there is just the cost).

### Table 12 - the same test with R2 and R3 removed, every window and every stretch ahead

One row is one window length and one stretch ahead, exactly as Table 4 but over the R1, R4, R5, R6, R7 and R8 pairs only; the bar comes from
the same fake histories restricted to those pairs. The columns mean what they mean in Table 4, in percent a month.

| window   |   months ahead |   events |   after a pocket, % a month |   usual result, % a month |   the extra, % a month |   fake histories, 95th highest in 100 |   how often the fake beat the real | clears the bar   |
|:---------|---------------:|---------:|----------------------------:|--------------------------:|-----------------------:|--------------------------------------:|-----------------------------------:|:-----------------|
| 6 months |              3 |     6829 |                      +2.087 |                    +1.537 |                 +0.549 |                                -0.065 |                              0.000 | yes              |
| 6 months |              6 |     6592 |                      +2.095 |                    +1.530 |                 +0.564 |                                -0.114 |                              0.000 | yes              |
| 6 months |             12 |     6088 |                      +1.777 |                    +1.492 |                 +0.285 |                                -0.149 |                              0.000 | yes              |

| window    |   months ahead |   events |   after a pocket, % a month |   usual result, % a month |   the extra, % a month |   fake histories, 95th highest in 100 |   how often the fake beat the real | clears the bar   |
|:----------|---------------:|---------:|----------------------------:|--------------------------:|-----------------------:|--------------------------------------:|-----------------------------------:|:-----------------|
| 12 months |              3 |     9769 |                      +2.157 |                    +1.686 |                 +0.471 |                                -0.182 |                              0.000 | yes              |
| 12 months |              6 |     9287 |                      +2.017 |                    +1.680 |                 +0.337 |                                -0.195 |                              0.000 | yes              |
| 12 months |             12 |     8598 |                      +1.619 |                    +1.632 |                 -0.013 |                                -0.220 |                              0.000 | no               |

| window    |   months ahead |   events |   after a pocket, % a month |   usual result, % a month |   the extra, % a month |   fake histories, 95th highest in 100 |   how often the fake beat the real | clears the bar   |
|:----------|---------------:|---------:|----------------------------:|--------------------------:|-----------------------:|--------------------------------------:|-----------------------------------:|:-----------------|
| 24 months |              3 |    13214 |                      +1.736 |                    +1.746 |                 -0.010 |                                -0.241 |                              0.000 | no               |
| 24 months |              6 |    12882 |                      +1.632 |                    +1.733 |                 -0.101 |                                -0.247 |                              0.000 | no               |
| 24 months |             12 |    12536 |                      +1.531 |                    +1.699 |                 -0.168 |                                -0.262 |                              0.005 | no               |

What this table says: without the two opening-print rules the real extra clears the bar in 5 of 9 boxes and the first gate would pass at 6
months; the average extra is +0.213% a month against +0.591% with them in.

## What this is worth on the test capital

The trade priced here is the honest version of the thesis: every month, hold the 20 best-looking stock-rule pairs by trailing 12-month
t-stat, three rolling cohorts of three months each, with R2 and R3 left out because their profit sits in a price nobody could deal at. The
basket is bought for cash, so the 'margin needed' column below is simply the money put to work, one lakh at a time.

One row is a position size on the test capital. 'Risk-managed' is the most whole lakhs whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lakhs |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|--------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      10 |           1,000,000 |                +24,770 |               -137,719 |                               14 |
| all-in       |      10 |           1,000,000 |                +24,770 |               -137,719 |                               14 |

What this table says: at the risk-managed size of the test capital it makes about Rs +24,770 per month and the worst run on record would have cost
Rs 137,719; all-in at the test capital the same run costs Rs 137,719, 14% of the capital.

Read this table with the caveat above it: the only cost taken out is the 0.0568% round trip from costs.py, and no single stock's own bid-ask
spread is in it, which for the thin names is several times larger. With R2 and R3 left in, the same basket shows about Rs 102,871 a month,
and that number is a first-trade print, not money anyone could collect.

## Verdict

Window 6 months. The first gate asked whether a rule that was in a pocket kept beating its own usual result over the next 3, 6 and 12 months
by more than streaky luck explains. The extra was +1.276% a month over 3 months (bar +0.064), +1.188% a month over 6 months (bar -0.017),
+0.960% a month over 12 months (bar -0.067), so it clears the bar in 3 of 3 and the first gate passes (a soft bar, see Table 4: the events
are treated as independent).

Window 6 months, second gate: do pockets outlive the 6 months needed to see them? The middle pocket lasts 2 months, so the second gate
fails. Grade: FAIL.

Window 12 months. The first gate asked whether a rule that was in a pocket kept beating its own usual result over the next 3, 6 and 12
months by more than streaky luck explains. The extra was +0.790% a month over 3 months (bar -0.044), +0.690% a month over 6 months (bar
-0.070), +0.475% a month over 12 months (bar -0.096), so it clears the bar in 3 of 3 and the first gate passes (a soft bar, see Table 4: the
events are treated as independent).

Window 12 months, second gate: do pockets outlive the 12 months needed to see them? The middle pocket lasts 3 months, so the second gate
fails. Grade: FAIL.

Window 24 months. The first gate asked whether a rule that was in a pocket kept beating its own usual result over the next 3, 6 and 12
months by more than streaky luck explains. The extra was +0.054% a month over 3 months (bar -0.090), -0.014% a month over 6 months (bar
-0.104), -0.102% a month over 12 months (bar -0.113), so it clears the bar in 1 of 3 and the first gate fails.

Window 24 months, second gate: do pockets outlive the 24 months needed to see them? The middle pocket lasts 4 months, so the second gate
fails. Grade: FAIL.

The basket (not a gate on its own; the written pass is the two gates above): the 20 best-looking pairs beat the random-pick bar at 6 months,
12 months, 24 months, making +9.72%, +10.29%, +9.79% a month at 6, 12 and 24 months.

Searching everything at once: the best trailing 12-month t-stat across 219,037 pair-months is 11.7 on the real data against a noise bar of
10.7; above the bar. That best window belongs to R3, one of the two opening-print rules.

Diagnostics (not graded): with R2 and R3 removed the first gate would pass at 6 months (5 of 9 boxes clear the bar); the 20 best-looking
without them beat random at 6, 12, 24 months. R3 itself makes +0.85% a day after cost in thin stock-years of 2001-2010, +0.06% in liquid
ones of 2011-2022 and +0.0043% on NIFTY.

Grades: 6 months FAIL, 12 months FAIL, 24 months FAIL. In one sentence: a rule that was in a pocket did keep paying more than streaky luck
explains on paper (the first gate passes at 6, 12 months), but at every window length the typical pocket is over before the window is long
enough to see it, and the extra is carried by R2 and R3, whose profit sits in the single-stock opening print (Tables 11 and 12); 'trade what
works now' fails on timing, and what it would have found is mostly a price nobody could deal at.

Deterministic: seed 7 drives every HMM start and every bootstrap draw; the HMM RNG is seeded per stock, so the worker count does not change
the result. Runtime 3.2 minutes (HMM 2.0, bootstrap 1.0).

## The three things to take away

1. Pockets exist on paper but they are short. The middle pocket lasts 2, 3, 4 months at 6, 12 and 24 months of window, so the months left
after you could have spotted it are -4, -9, -20. A shorter window does not fix this; it only finds more and shorter pockets. This is the
finding of the file, and it is about timing rather than charges: halving the cost in this rewrite left those three figures unchanged.

2. After a pocket is spotted, the rule's next 3 to 12 months are better than the fake histories in 7 of 9 boxes (an extra +0.591% a month
against a bar averaging -0.060%). With R2 and R3 removed that drops to 5 of 9 boxes (an extra +0.213%), so most of what persists belongs to
the two opening-print rules.

3. R3's +5.9% a month is +0.85% a day in thin stocks and +0.06% in liquid ones, and nothing at all on NIFTY: a first-trade print, not an
edge. Before believing any 'it is working now' on a stock, check the block-bootstrap bar and the liquidity split, not the trailing t-stat on
its own.
