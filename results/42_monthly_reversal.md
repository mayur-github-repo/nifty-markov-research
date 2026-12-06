# Step 42 - monthly reversal on 181 NSE stocks: Jegadeesh (1990) at Indian delivery cost

Terms are explained in plain words in GLOSSARY.md (project root).

## Why this file exists

Jegadeesh 1990 (Journal of Finance 45(3), 'Evidence of predictable behavior of security returns') reports that on US stocks 1934-1987 a
long-short portfolio of last month's losers against last month's winners earned about 2.49% a month before costs. That is the abstract-level
figure (ideas.repec.org, read 2026-09-17; Source: Web); the paper itself was not read, so the number is *unverified* beyond it.

Two cautions before comparing: his ten portfolios come from a forecast that uses the last twelve monthly lags together, not from the raw
past-one-month return used here; and his 2.49% is the SPREAD between the extreme deciles, long minus short per rupee of one leg, which is
twice this file's per-rupee-of-book number. The decile table below prints the spread so the comparison is like with like.

The user asked whether this survives on Indian stocks when each position is held a month, which makes every trade a DELIVERY trade
(delivery: the shares actually move into your demat account, so STT is charged on both sides; the round trip costs 0.238% here, against
0.083% for a trade closed the same day).

## Pre-registered rule (roadmap row 42, verbatim)

```
| 42 | monthly reversal, Jegadeesh 1990 (user asked 2026-09-17; the paper reports about 2.49% a month gross on US stocks 1934-1987 for a long-short of last-month losers minus winners) | on the 181 clean stocks in data/stocks/: at each month end rank by the past one-month return; long the bottom decile, short the top decile, equal weight, hold one month; also the bottom-decile long-only leg (implementable in cash delivery) and the 12-1 momentum version for contrast; DELIVERY cost 0.238% RT since the hold is a month, plus the 0.10% gate for reference | `data/stocks/*.csv` | in-sample 2001-2014 / out-of-sample 2015-2022 | 0.238% RT delivery (cash), 0.059% + spread (futures) | OOS long-short gross > 0 with t > 2 AND the long-only leg beats owning all stocks equal-weight after delivery cost | not run | PROPOSED |
```

Plain words: at each month end, rank every eligible stock by its return over the month just ended. A decile is one tenth of that ranked
list. Variant A buys the bottom decile (the biggest losers) and sells short the top decile (short: selling borrowed stock to profit from a
fall), equal weight (the same rupees in every name), holds one month, then rebuilds. Long-short means the two legs run together so the
market's own move mostly cancels.

Variant B is A's long leg alone: the only version a cash account can hold, since retail cannot carry a cash short overnight. Variant C is
12-1 momentum, the opposite bet: rank by the return from twelve months ago to one month ago (skipping the latest month), buy the top decile,
short the bottom. Variant D owns every eligible stock equal weight and is the benchmark B must beat.

Cost levels: DELIVERY 0.238% per round trip (the grade); the project's 0.10% gate for reference; and a HYPOTHETICAL single-stock-futures
column at 0.059% statutory + 0.05% assumed spread = 0.109%, hypothetical because the overlap of this universe with the F&O list on each
date, the carry and lot rounding are not checked here. A and C are not implementable in cash at any cost; B is.

## Universe and data

data/stocks/ holds 200 stocks plus NIFTY50.csv (calendar only). File 37's loader is imported unchanged: 19 stocks with an unadjusted split-
sized jump are out, leaving 181 names; 82 stock-years (19,263 stock-days) with a median close under Rs 10 are blanked. Dates 2000-01-03 to
2022-02-11. Adjusted means the Kaggle file has already rescaled old prices for splits and bonuses; the 19 excluded names are the ones where
that adjustment is missing.

Month ends: 265 complete calendar months from 2000-01-31 to 2022-01-31; the final partial month in the file (2022-02-11) is partial and
never used as a formation or exit date. Formations from 2001-01-01; the last exit is 2022-01-31. Only close-to-close returns; missing days
are not filled in, so a stock is ranked only if it has a real close on every date its signal needs, and a position with no close on its exit
date is carried at zero and counted.

Survivorship: the 200 names are the NIFTY 200 list as of 2022. Stocks that were delisted, merged or fell out before 2022 are missing, and
those are disproportionately the stocks that kept falling. That flatters anything long-only (B and D both), flatters a loser-buying rule
most of all (the losers that never recovered are not in the file), and matters less for the long-short A and C, whose two legs come from the
same list.

One row is one half of the history. months: month-long holds scored (count). median eligible: middle count of stocks that could be ranked
(count). median / min k per leg: stocks in each leg, k = eligible // 10 (count). positions w/o exit close: positions carried at zero
(count). months skipped: months with fewer than 20 eligible names (count).

| period   |   months (A) |   months (C) |   median eligible (A) |   median k per leg (A) |   min k (A) |   median k (C) |   positions w/o exit close (A) |   months skipped (<20 names) |
|:---------|-------------:|-------------:|----------------------:|-----------------------:|------------:|---------------:|-------------------------------:|-----------------------------:|
| IS       |          167 |          167 |                    76 |                      7 |           2 |              7 |                              1 |                            0 |
| OOS      |           85 |           85 |                   171 |                     17 |          14 |             16 |                              2 |                            0 |

What this table says: A holds 7 names a leg in the in-sample years and 17 out of sample, about 34 positions a month; C starts a year later
than A because it needs thirteen month-end closes.

## Results per variant and period

Sharpe ratio here: average MONTHLY return divided by its month-to-month wobble (standard deviation), times the square root of 12; above 1 is
good. t-stat: the mean divided by its luck wobble (standard error); above 2 means luck alone would rarely produce it. Drawdown: the worst
peak-to-trough fall of the compounded curve. Turnover: the share of the book bought and sold each month, in round trips.

Table 1. One row is one variant (A long-short reversal, B long-only losers, C 12-1 momentum, D own everything) in one period. n months:
month-long holds scored (count). gross mean %/mo: average monthly return per rupee of gross book before costs (%). sigma %/mo: its month-to-
month wobble (%). t-stat: mean over its luck wobble (ratio). month win rate k/n: months the book made money out of months held. gross
Sharpe: annual Sharpe before costs (ratio).

| variant   | period   |   n months |   gross mean %/mo |   sigma %/mo |   t-stat | month win rate k/n   |   gross Sharpe |
|:----------|:---------|-----------:|------------------:|-------------:|---------:|:---------------------|---------------:|
| A         | IS       |        167 |             0.355 |        4.399 |     1.04 | 86/167 (51.5%)       |           0.28 |
| A         | OOS      |         85 |             0.290 |        2.831 |     0.94 | 44/85 (51.8%)        |           0.35 |
| B         | IS       |        167 |             2.782 |       10.842 |     3.32 | 107/167 (64.1%)      |           0.89 |
| B         | OOS      |         85 |             2.097 |        8.162 |     2.37 | 55/85 (64.7%)        |           0.89 |
| C         | IS       |        167 |            -0.035 |        5.100 |    -0.09 | 91/167 (54.5%)       |          -0.02 |
| C         | OOS      |         85 |             0.712 |        3.604 |     1.82 | 54/85 (63.5%)        |           0.68 |
| D         | IS       |        167 |             2.405 |        7.864 |     3.95 | 111/167 (66.5%)      |           1.06 |
| D         | OOS      |         85 |             1.657 |        5.840 |     2.62 | 55/85 (64.7%)        |           0.98 |

What this table says: out of sample the long-short reversal A makes +0.290% a month gross with t = 0.94 (in-sample +0.355%, t 1.04); the
momentum contrast C makes +0.712% (t 1.82); the long-only B makes +2.097% against +1.657% for owning everything.

Table 2, costs. One row is one variant in one period. turnover RT/mo: round trips per rupee of book per month (ratio; 1.0 = the whole book
replaced). break-even % RT: gross mean divided by turnover, the cost per round trip that would eat all the profit (%). net delivery / gate /
futures %/mo: the average monthly return after each cost (%); futures is hypothetical. net delivery t-stat: t of the delivery-cost series
(ratio).

| variant   | period   |   turnover RT/mo |   break-even % RT |   net delivery 0.238% %/mo |   net gate 0.10% %/mo |   net futures 0.109% %/mo (hyp.) |   net delivery t-stat |
|:----------|:---------|-----------------:|------------------:|---------------------------:|----------------------:|---------------------------------:|----------------------:|
| A         | IS       |            0.880 |            0.4034 |                      0.146 |                 0.267 |                            0.259 |                  0.43 |
| A         | OOS      |            0.888 |            0.3266 |                      0.079 |                 0.201 |                            0.193 |                  0.26 |
| B         | IS       |            0.878 |            3.1694 |                      2.573 |                 2.694 |                            2.686 |                  3.07 |
| B         | OOS      |            0.881 |            2.3793 |                      1.887 |                 2.009 |                            2.001 |                  2.13 |
| C         | IS       |            0.320 |           -0.1104 |                     -0.111 |                -0.067 |                           -0.070 |                 -0.28 |
| C         | OOS      |            0.281 |            2.5353 |                      0.645 |                 0.684 |                            0.681 |                  1.65 |
| D         | IS       |            0.014 |          174.1712 |                      2.402 |                 2.404 |                            2.404 |                  3.95 |
| D         | OOS      |            0.004 |          426.5947 |                      1.656 |                 1.657 |                            1.657 |                  2.61 |

What this table says: A turns over 0.89 of its book a month out of sample and breaks even at 0.327% per round trip against a delivery cost
of 0.238%; after delivery cost it makes +0.079% a month, after the 0.10% gate +0.201%, on hypothetical futures +0.193%. B turns over 0.88 a
month and D 0.004.

Table 3, annualised and compounded. One row is one variant in one period. gross / net delivery ann % (x12): the monthly mean times 12, an
arithmetic annual rate (%). gross / net delivery Sharpe: annual Sharpe before and after delivery cost (ratio). gross / net delivery total %:
the compounded return over the whole period (%). gross / net delivery max DD %: worst peak-to-trough fall of that curve (%).

| variant   | period   |   gross ann % (x12) |   net delivery ann % (x12) |   gross Sharpe |   net delivery Sharpe |
|:----------|:---------|--------------------:|---------------------------:|---------------:|----------------------:|
| A         | IS       |                 4.3 |                        1.7 |           0.28 |                  0.11 |
| A         | OOS      |                 3.5 |                        0.9 |           0.35 |                  0.10 |
| B         | IS       |                33.4 |                       30.9 |           0.89 |                  0.82 |
| B         | OOS      |                25.2 |                       22.6 |           0.89 |                  0.80 |
| C         | IS       |                -0.4 |                       -1.3 |          -0.02 |                 -0.08 |
| C         | OOS      |                 8.5 |                        7.7 |           0.68 |                  0.62 |
| D         | IS       |                28.9 |                       28.8 |           1.06 |                  1.06 |
| D         | OOS      |                19.9 |                       19.9 |           0.98 |                  0.98 |

Table 3b, the same rows: compounded totals and drawdowns.

| variant   | period   |   gross total % |   net delivery total % |   gross max DD % |   net delivery max DD % |
|:----------|:---------|----------------:|-----------------------:|-----------------:|------------------------:|
| A         | IS       |            54.1 |                    8.7 |            -26.7 |                   -31.8 |
| A         | OOS      |            23.7 |                    3.4 |            -15.2 |                   -17.5 |
| B         | IS       |          3647.1 |                 2558.2 |            -63.1 |                   -64.0 |
| B         | OOS      |           340.6 |                  269.5 |            -40.3 |                   -40.7 |
| C         | IS       |           -25.2 |                  -34.1 |            -63.3 |                   -66.1 |
| C         | OOS      |            73.0 |                   63.5 |            -15.9 |                   -16.4 |
| D         | IS       |          3113.1 |                 3095.1 |            -56.6 |                   -56.6 |
| D         | OOS      |           249.2 |                  249.0 |            -31.1 |                   -31.1 |

What this table says: out of sample A compounds to +23.7% gross and +3.4% after delivery cost (Sharpe 0.35 / 0.10); B compounds to +269.5%
after delivery cost against +249.0% for D, with worst falls of -40.7% and -31.1%.

## Gate 2: does buying last month's losers beat owning everything, after delivery cost?

One row is one period. B gross / D gross %/mo: average monthly return of the losers-only book and of owning every eligible stock, before
costs (%). B / D net delivery %/mo: the same after each book's own turnover at delivery cost (%). B - D net %/mo: the monthly difference
(%). t of B - D net: that difference over its luck wobble (ratio). months B beat D k/n: months the losers book did better.

| period   |   n months |   B gross %/mo |   D gross %/mo |   B net delivery %/mo |   D net delivery %/mo |   B - D net %/mo |   t of B - D net | months B beat D k/n   |
|:---------|-----------:|---------------:|---------------:|----------------------:|----------------------:|-----------------:|-----------------:|:----------------------|
| IS       |        167 |          2.782 |          2.405 |                 2.573 |                 2.402 |            0.172 |             0.38 | 79/167 (47.3%)        |
| OOS      |         85 |          2.097 |          1.657 |                 1.887 |                 1.656 |            0.231 |             0.53 | 38/85 (44.7%)         |

What this table says: out of sample the losers-only book beats owning everything after delivery cost, by +0.231% a month with t = 0.53
(before costs +0.440%); in-sample the difference was +0.172% (t 0.38). Gate 2 asks only for the sign of the out-of-sample net difference.

Worth noticing: both B and D ride the same 2022 survivor list, so their difference is the cleaner number; their levels are not.

## The Sharpe-law inputs for A

The Sharpe law (research/medallion-cornell.md): annual Sharpe is about (edge per bet / spread per bet) x sqrt(bets per year), IF the bets
are independent. A bet here is one stock position held one month; edge is its average signed return, spread its standard deviation.

One row is one period. bets: single-stock month-long positions (count). bet win rate k/n: bets that made money. edge per bet %: average
signed return of one position over its month (%). spread per bet %: the standard deviation of those returns (%). edge/spread: the ratio
(Medallion's is about 0.015). bets per year: 12 x 2 x median k (count). law Sharpe: what the law promises if bets were independent. realised
Sharpe: what the monthly series gives.

| period   |   bets | bet win rate k/n   |   edge per bet % |   spread per bet % |   edge/spread |   bets per year |   law Sharpe |   realised Sharpe |
|:---------|-------:|:-------------------|-----------------:|-------------------:|--------------:|----------------:|-------------:|------------------:|
| IS       |   2907 | 1506/2907 (51.8%)  |            0.256 |              13.81 |        0.0186 |             168 |         0.24 |              0.28 |
| OOS      |   2756 | 1427/2756 (51.8%)  |            0.324 |              12.86 |        0.0252 |             408 |         0.51 |              0.35 |

What this table says: out of sample A wins 1427/2756 (51.8%) of its bets with an edge of +0.324% on a 12.86% wobble (edge/spread 0.0252) at
about 408 bets a year; the law promises a Sharpe of 0.51, the series delivers 0.35. The gap is the correlation between positions opened the
same month; 408 bets a year is a fraction of file 37's 8,500 and a rounding error against Medallion.

## The whole curve: mean next-month return by past-return decile

If last month's losers really beat last month's winners, the mean next-month return should fall as the decile number rises. Decile 1 is the
tenth of stocks with the lowest past return, decile 10 the highest. The spread D1 - D10 is Jegadeesh's own number (long minus short per
rupee of one leg, twice the A book return).

Sort by past-1-month return (reversal sort). One row is one decile. IS / OOS mean next-month %: average return over the following month of
the stocks in that decile, equal weight, in-sample and out-of-sample (%).

|   decile (1 = lowest past return) |   IS mean next-month % |   OOS mean next-month % |
|----------------------------------:|-----------------------:|------------------------:|
|                                 1 |                  2.783 |                   2.097 |
|                                 2 |                  2.426 |                   2.069 |
|                                 3 |                  2.886 |                   1.998 |
|                                 4 |                  2.509 |                   1.447 |
|                                 5 |                  2.128 |                   1.843 |
|                                 6 |                  2.191 |                   1.732 |
|                                 7 |                  2.359 |                   1.415 |
|                                 8 |                  2.689 |                   1.299 |
|                                 9 |                  1.913 |                   1.122 |
|                                10 |                  2.387 |                   1.533 |

What this table says: the D1 - D10 spread is +0.396% a month in-sample (t 0.58, n 167) and +0.565% out of sample (t 0.91, n 85); the curve
slopes the reversal way out of sample (decile 1 above decile 10).

Sort by 12-1 momentum (momentum sort). One row is one decile. IS / OOS mean next-month %: average return over the following month of the
stocks in that decile, equal weight, in-sample and out-of-sample (%).

|   decile (1 = lowest past return) |   IS mean next-month % |   OOS mean next-month % |
|----------------------------------:|-----------------------:|------------------------:|
|                                 1 |                  2.539 |                   1.234 |
|                                 2 |                  2.232 |                   1.140 |
|                                 3 |                  1.643 |                   1.241 |
|                                 4 |                  2.074 |                   1.416 |
|                                 5 |                  2.036 |                   1.339 |
|                                 6 |                  2.312 |                   1.315 |
|                                 7 |                  2.384 |                   1.663 |
|                                 8 |                  2.820 |                   2.138 |
|                                 9 |                  2.498 |                   2.058 |
|                                10 |                  2.530 |                   2.758 |

What this table says: the D10 - D1 spread is -0.009% a month in-sample (t -0.01, n 167) and +1.523% out of sample (t 1.96, n 85); the curve
slopes the momentum way out of sample (decile 10 above decile 1).

## By year: A, the long-short reversal

One row is one calendar year (by exit date). n months: holds scored (count). gross mean %/mo and t-stat as before. month win rate k/n:
winning months out of months. gross total % / net delivery total %: the year's compounded return before and after delivery cost (%). NIFTY
realised vol %: the index's annualised day-to-day wobble that year (%). vol tercile: HIGH if in the top third of years.

|   year | period   |   n months |   gross mean %/mo |   t-stat | month win rate k/n   |
|-------:|:---------|-----------:|------------------:|---------:|:---------------------|
|   2001 | IS       |         11 |             0.726 |     0.30 | 5/11 (45.5%)         |
|   2002 | IS       |         12 |             0.887 |     0.55 | 7/12 (58.3%)         |
|   2003 | IS       |         12 |             0.918 |     0.51 | 8/12 (66.7%)         |
|   2004 | IS       |         12 |             1.325 |     1.93 | 9/12 (75.0%)         |
|   2005 | IS       |         12 |            -1.828 |    -2.16 | 4/12 (33.3%)         |
|   2006 | IS       |         12 |             0.449 |     0.59 | 5/12 (41.7%)         |
|   2007 | IS       |         12 |            -0.443 |    -0.38 | 5/12 (41.7%)         |
|   2008 | IS       |         12 |             1.723 |     0.99 | 7/12 (58.3%)         |
|   2009 | IS       |         12 |             0.563 |     0.41 | 8/12 (66.7%)         |
|   2010 | IS       |         12 |            -0.375 |    -0.47 | 6/12 (50.0%)         |
|   2011 | IS       |         12 |             0.388 |     0.59 | 5/12 (41.7%)         |
|   2012 | IS       |         12 |             1.335 |     0.96 | 5/12 (41.7%)         |
|   2013 | IS       |         12 |            -1.025 |    -1.01 | 4/12 (33.3%)         |
|   2014 | IS       |         12 |             0.358 |     0.56 | 8/12 (66.7%)         |
|   2015 | OOS      |         12 |            -0.075 |    -0.09 | 6/12 (50.0%)         |
|   2016 | OOS      |         12 |            -0.624 |    -0.82 | 5/12 (41.7%)         |
|   2017 | OOS      |         12 |             0.187 |     0.28 | 5/12 (41.7%)         |
|   2018 | OOS      |         12 |             1.160 |     1.84 | 8/12 (66.7%)         |
|   2019 | OOS      |         12 |             0.735 |     0.88 | 5/12 (41.7%)         |
|   2020 | OOS      |         12 |            -0.518 |    -0.46 | 6/12 (50.0%)         |
|   2021 | OOS      |         12 |             0.691 |     0.99 | 8/12 (66.7%)         |
|   2022 | OOS      |          1 |             5.975 |   nan    | 1/1 (100.0%)         |

By-year table, part b: the same years as totals and against the index's volatility.

|   year | period   |   gross total % |   net delivery total % |   NIFTY realised vol % | vol tercile   |
|-------:|:---------|----------------:|-----------------------:|-----------------------:|:--------------|
|   2001 | IS       |             5.0 |                    2.8 |                   25.8 | HIGH          |
|   2002 | IS       |             9.2 |                    6.4 |                   16.8 | rest          |
|   2003 | IS       |             9.2 |                    6.5 |                   19.5 | rest          |
|   2004 | IS       |            16.8 |                   13.7 |                   27.9 | HIGH          |
|   2005 | IS       |           -20.3 |                  -22.1 |                   17.6 | rest          |
|   2006 | IS       |             5.1 |                    2.4 |                   26.1 | HIGH          |
|   2007 | IS       |            -6.0 |                   -8.4 |                   25.3 | HIGH          |
|   2008 | IS       |            20.4 |                   17.3 |                   44.4 | HIGH          |
|   2009 | IS       |             5.6 |                    3.0 |                   33.9 | HIGH          |
|   2010 | IS       |            -4.8 |                   -7.2 |                   16.2 | rest          |
|   2011 | IS       |             4.5 |                    1.8 |                   20.9 | HIGH          |
|   2012 | IS       |            15.8 |                   13.0 |                   15.1 | rest          |
|   2013 | IS       |           -12.2 |                  -14.3 |                   18.0 | rest          |
|   2014 | IS       |             4.1 |                    1.5 |                   12.6 | rest          |
|   2015 | OOS      |            -1.4 |                   -3.8 |                   16.3 | rest          |
|   2016 | OOS      |            -7.6 |                   -9.8 |                   15.1 | rest          |
|   2017 | OOS      |             2.0 |                   -0.6 |                    9.0 | rest          |
|   2018 | OOS      |            14.5 |                   11.7 |                   12.8 | rest          |
|   2019 | OOS      |             8.7 |                    5.9 |                   13.7 | rest          |
|   2020 | OOS      |            -6.8 |                   -9.2 |                   31.6 | HIGH          |
|   2021 | OOS      |             8.3 |                    5.6 |                   15.6 | rest          |
|   2022 | OOS      |             6.0 |                    5.8 |                   17.2 | rest          |

What this table says: out of sample A is positive gross in 5/8 (62.5%) years and positive after delivery cost in 4/8 (50.0%); 2008 made
+20.4% gross and 2020 -6.8%.

Worth noticing: 2022 is one month, the January-2022 exit, so its t-stat is blank (a t needs two months) and it is not a year.

A CORRECTION, named as the pre-registration requires. The report first saved to results/ predated this script's last edit: there the 2022
row printed blank with 0/1 wins, against +5.975% and 1/1 now, and positive out-of-sample years read 4/8 not 5/8. The +5.975% was re-derived
by hand from the two legs. The change is confined to this table: no rule, cut, cost or gate moved, and the results, decile, Sharpe-law, gate
and verdict sections are unchanged.

## Volatility split: high-volatility years versus the rest

NIFTY realised volatility per year from data/NIFTY 50_day.csv, 2001-2022 (2022 is six weeks). Top-tercile cut 20.9%; HIGH years: 2001, 2004,
2006, 2007, 2008, 2009, 2011, 2020. Reversal read as payment for liquidity (Nagel 2012) predicts more profit in wild years.

One row is one variant, one period, one group of years. years: HIGH vol years (top tercile of NIFTY realised vol) or the rest. n months:
holds scored (count). gross mean %/mo, t-stat, net delivery %/mo, month win rate k/n: as before.

| variant   | period   | years          |   n months |   gross mean %/mo |   t-stat |   net delivery %/mo | month win rate k/n   |
|:----------|:---------|:---------------|-----------:|------------------:|---------:|--------------------:|:---------------------|
| A         | IS       | HIGH vol years |         83 |             0.675 |     1.35 |               0.464 | 44/83 (53.0%)        |
| A         | IS       | rest           |         84 |             0.039 |     0.08 |              -0.169 | 42/84 (50.0%)        |
| A         | OOS      | HIGH vol years |         12 |            -0.518 |    -0.46 |              -0.729 | 6/12 (50.0%)         |
| A         | OOS      | rest           |         73 |             0.423 |     1.38 |               0.212 | 38/73 (52.1%)        |
| B         | IS       | HIGH vol years |         83 |             1.712 |     1.23 |               1.504 | 49/83 (59.0%)        |
| B         | IS       | rest           |         84 |             3.839 |     4.06 |               3.630 | 58/84 (69.0%)        |
| B         | OOS      | HIGH vol years |         12 |             2.847 |     0.64 |               2.624 | 8/12 (66.7%)         |
| B         | OOS      | rest           |         73 |             1.973 |     2.61 |               1.766 | 47/73 (64.4%)        |
| C         | IS       | HIGH vol years |         83 |            -0.298 |    -0.43 |              -0.373 | 43/83 (51.8%)        |
| C         | IS       | rest           |         84 |             0.224 |     0.57 |               0.147 | 48/84 (57.1%)        |
| C         | OOS      | HIGH vol years |         12 |             0.429 |     0.24 |               0.358 | 8/12 (66.7%)         |
| C         | OOS      | rest           |         73 |             0.758 |     2.11 |               0.692 | 46/73 (63.0%)        |
| D         | IS       | HIGH vol years |         83 |             1.246 |     1.22 |               1.241 | 52/83 (62.7%)        |
| D         | IS       | rest           |         84 |             3.550 |     5.43 |               3.549 | 59/84 (70.2%)        |
| D         | OOS      | HIGH vol years |         12 |             2.756 |     0.85 |               2.756 | 9/12 (75.0%)         |
| D         | OOS      | rest           |         73 |             1.476 |     2.80 |               1.475 | 46/73 (63.0%)        |

What this table says: A's gross mean in HIGH-vol years versus the rest is +0.675 vs +0.039% a month in-sample and -0.518 vs +0.423% out of
sample. The out-of-sample HIGH group is 2020 alone, one year, so it cannot settle the question; the in-sample split can only suggest.

## Against Jegadeesh's 2.49%

Jegadeesh's extreme-decile spread was about 2.49% a month gross on US stocks 1934-1987 (abstract, *unverified*); the same spread here, D1
minus D10 on the raw past-one-month sort, is +0.396% a month in-sample 2001-2014 and +0.565% out of sample 2015-2022 on 181 large Indian
names, so the Indian large-cap version is a fraction of his figure and of the same sign.

## Verdict against the pre-registered gate

Gate 1 asked for an out-of-sample long-short gross mean above zero with t above 2: A gives +0.290% a month with t = 0.94, so gate 1 fails.

Gate 2 asked for the long-only losers book to beat owning all stocks equal weight after delivery cost, out of sample: B minus D is +0.231% a
month (t 0.53), so gate 2 passes.

Overall: FAIL. The rule needed both; only gate 2 holds.

For the record: A after delivery cost makes +0.079% a month out of sample (t 0.26), break-even 0.327% per round trip against 0.238% payable;
and a cash account cannot run A or C at all because the short leg cannot be held overnight. C, the momentum contrast, makes +0.712% gross a
month out of sample (t 1.82).

## The three things to take away

1. Last month's losers minus last month's winners on 181 Indian large caps: +0.290% a month gross out of sample (t 0.94, 44/85 (51.8%)
months up), a D1 - D10 spread of +0.565% against Jegadeesh's 2.49%.

2. At delivery cost (0.238% a round trip) on 0.89 turnover a month, A nets +0.079% a month out of sample; break-even 0.327%. The long-only
losers book nets +1.887% against +1.656% for owning everything, a difference of +0.231% (t 0.53).

3. About 408 bets a year with edge/spread 0.0252 per bet: the Sharpe law promises 0.51, the series delivers 0.35. Monthly rebalancing is the
low-turnover end of reversal, and even there the Indian edge is thinner than the US paper's; the verdict is FAIL.


Runtime 1.2 s. Deterministic: no random numbers used.
