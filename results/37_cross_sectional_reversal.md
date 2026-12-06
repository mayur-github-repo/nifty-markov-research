# Step 37 - cross-sectional short-term reversal on 181 NSE stocks: the Medallion-shaped test

Terms are explained in plain words in GLOSSARY.md (project root).

## Why this file exists

The user's hypothesis, in his words: Medallion "traded the vibration: the market goes up-down-up-down, they took tiny targets in whichever
direction, 100,000 trades a day, winning 50.75%". The documented record (research/medallion-cornell.md) is about 8,000 instruments and a
median hold near two days, so roughly 12 trades per instrument per day: continuous rebalancing of a very broad book.

The strategy class that fits is cross-sectional short-term reversal (Lehmann 1990; Lo and MacKinlay 1990; Nagel 2012). Cross-sectional means
stocks are compared with each other on the same day, not with their own past. Reversal means yesterday's losers are bought and yesterday's
winners are sold. The literature reads the profit as payment for providing liquidity: standing ready to take the other side of whoever is in
a hurry.

This file runs that class on the 181 clean stocks already on disk and asks two questions: is the gross edge there, and on which side of the
bid-ask spread (the gap between the best buying and best selling price) does it survive.

## Pre-registered rule (roadmap row 37, verbatim)

```
| 37 | cross-sectional short-term reversal on the stock universe (the Medallion-shaped test; user's 'vibration' thesis, 2026-09-15) | each day rank the clean stocks in data/stocks/ by trailing 1-day return and separately by trailing 5-day return; go long the bottom decile and short the top decile, equal weight, hold 1 day (rebalanced daily) and hold 5 days (overlapping portfolios); daily long-short return series per variant; also the long-only and short-only legs. Report gross mean per bet and per day, win rate k/n (expect low 50s), the Sharpe-law inputs (edge per bet, spread per bet, bets per year), annual Sharpe, and the BREAK-EVEN COST PER ROUND TRIP; then price the same series at (a) statutory cash-equity cost as verified on the NSE/Zerodha pages, (b) 0.10% RT, and (c) a market maker's cost of minus half the spread, to show the sign flip; by-year table and a 2008 / 2020 / high-VIX-year split | `data/stocks/*.csv` (181 clean names, 2001-2022; survivorship: 2022 list) + `NIFTY 50_day.csv` | in-sample 2001-2014, out-of-sample 2015-2022 | three cost levels as stated | gross Sharpe > 1 out of sample AND break-even cost per round trip above the verified statutory cash cost; report honestly if only the market maker's side is positive | not run | PROPOSED |
```

Plain words: each day, rank every eligible stock by its return over the last 1 day (sort A) or last 5 days (sort B). Buy the lowest tenth
(the bottom decile; a decile is one tenth of a ranked list), sell short the highest tenth (short means selling borrowed stock to profit from
a fall). Equal weight: the same rupees in every name. Hold 1 day or 5 days. Long-short means the two legs run together so the market's own
move mostly cancels.

Bug found after the first run and fixed, named here as the header requires: the hold-5 book was marked 'on' only when the summed absolute
weights reached 1.0, which fails whenever a stock is long in one cohort and short in another (they cancel), so A5 and B5 were scored on 3
and 60 days. The check is now 'all five cohorts formed'. No rule, cut, cost or gate changed.

## Universe and data

data/stocks/ holds 200 stocks plus NIFTY50.csv (calendar only). File 34's exclusions are applied unchanged: 19 stocks with an unadjusted
split-sized jump are out, leaving 181 names. 82 stock-years (19,263 stock-days) with a median adjusted close under Rs 10 are blanked,
because prices rounded to Rs 0.01 create a fake reversal. Dates 2000-01-03 to 2022-02-11; returns from 2001-01-01.

Only close-to-close returns are used. File 34 found that the single-stock OPEN is a thin first print whose 'reversal' was noise in the least
liquid years, so the open is never touched here. Missing days are not filled in: a stock is ranked only if it has a real close on the day
and on the look-back day, and a bet is kept only if its exit close exists. The Kaggle close is the official NSE close, an average of the
last 30 minutes, so it is less prone to bid-ask bounce than a last print but is also not a price one can transact at exactly.

Survivorship: the 200 names are the NIFTY 200 list as of 2022. Stocks that were delisted or fell out earlier are missing. That flatters
anything long-only (the survivors rose) and matters less for a long-short book, where both legs come from the same list.

Bets without an exit close (the stock has no real close on its exit day): 1,052 of 473,352 positions across the four variants, dropped from
the per-bet figures and carried at zero in the daily book.

One row is one half of the history. median eligible names: the middle count of stocks that could be ranked on a day (count). median / min
names per leg k: how many stocks each leg (long or short) held, k = eligible // 10 (count).

| period        |   median eligible names (sort A) |   median eligible names (sort B) |   median names per leg k |   min names per leg k |
|:--------------|---------------------------------:|---------------------------------:|-------------------------:|----------------------:|
| in-sample     |                               76 |                               76 |                        7 |                     2 |
| out-of-sample |                              172 |                              172 |                       17 |                    14 |

What this table says: the in-sample years start thin (about 2 names a leg in the early 2000s) and the out-of-sample years run 17 a leg from
172 names; Medallion's 8,000-instrument breadth is not available here.

## The cost levels

Level (a), statutory cash-equity intraday charges as read from https://zerodha.com/charges/ on 2026-09-15 (Source: Web, validate before
forwarding), on one Rs 100,000 position bought and sold: brokerage min(0.03%, Rs 20) per order; STT 0.025% on the sell; NSE transaction
0.00307% per side (the page shows 0.00307%, the spec note said 0.00297%; the page is used); SEBI Rs 10 per crore per side; stamp 0.003% on
the buy; GST 18% on brokerage + NSE + SEBI.

One row is one charge on a Rs 100,000 round trip. Rs: rupees paid. % of position: the same as a share of the position (%).

| item                      |    Rs |   % of position |
|:--------------------------|------:|----------------:|
| brokerage (2 orders)      | 40.00 |          0.0400 |
| STT (sell)                | 25.00 |          0.0250 |
| NSE transaction (2 sides) |  6.14 |          0.0061 |
| SEBI (2 sides)            |  0.20 |          0.0002 |
| stamp (buy)               |  3.00 |          0.0030 |
| GST                       |  8.34 |          0.0083 |
| TOTAL round trip          | 82.68 |          0.0827 |

What this table says: the verified round trip is 0.0827% with brokerage, 0.0355% on statutory charges alone; the grade uses 0.0827%.

Worth noticing: a close-to-close hold is legally a DELIVERY trade (STT 0.1% each side plus a Rs 15.34 DP charge, 0.238% round trip here),
and a retail cash short cannot be carried overnight at all; the intraday schedule is the most favourable legal cash cost, close to what a
single-stock future costs.

Level (b) is the project gate, 0.10% per round trip. Level (c) is the market maker's side: the maker EARNS one full spread per round trip,
assumed 0.05% for the 50 most traded names each year and 0.20% for the rest (an assumption, and a ceiling: a maker is filled only when
someone crosses).

## Results per variant and period

Sharpe ratio: average daily return divided by its day-to-day wobble (standard deviation), times the square root of 250 trading days; above 1
is good, Medallion's is above 2. Turnover: the share of the book bought and sold each day, in round trips. Break-even cost: the cost per
round trip that would eat exactly all the gross profit. Drawdown: the worst peak-to-trough fall of the running total.

Table 1. One row is one variant (A = 1-day sort, B = 5-day sort; 1 / 5 = holding days) in one period. n days: trading days with a full book
(count). gross mean %/day: average daily long-short return per rupee of gross book before costs (%). sigma %/day: its day-to-day wobble (%).
day win rate k/n: days the book made money out of days traded. gross Sharpe: annual Sharpe before costs (ratio).

Table 1b columns: turnover RT/day: round trips per rupee of book per day (ratio). break-even cost % RT: gross mean divided by turnover, the
cost that would zero the profit (% per round trip).

| variant   | period   |   n days |   gross mean %/day |   sigma %/day | day win rate k/n   |   gross Sharpe |
|:----------|:---------|---------:|-------------------:|--------------:|:-------------------|---------------:|
| A1        | IS       |     3483 |            -0.0208 |         1.046 | 1728/3483 (49.6%)  |          -0.31 |
| A1        | OOS      |     1761 |            -0.0079 |         0.597 | 880/1761 (50.0%)   |          -0.21 |
| A5        | IS       |     3475 |             0.0427 |         0.449 | 1903/3475 (54.8%)  |           1.50 |
| A5        | OOS      |     1757 |             0.0134 |         0.262 | 926/1757 (52.7%)   |           0.81 |
| B1        | IS       |     3483 |             0.1075 |         1.069 | 1909/3483 (54.8%)  |           1.59 |
| B1        | OOS      |     1761 |             0.0233 |         0.600 | 919/1761 (52.2%)   |           0.61 |
| B5        | IS       |     3467 |             0.1002 |         0.783 | 1932/3467 (55.7%)  |           2.02 |
| B5        | OOS      |     1753 |             0.0252 |         0.461 | 908/1753 (51.8%)   |           0.87 |

Table 1b, the same rows: turnover and break-even.

| variant   | period   |   gross mean %/day |   turnover RT/day |   break-even cost % RT |
|:----------|:---------|-------------------:|------------------:|-----------------------:|
| A1        | IS       |            -0.0208 |             0.869 |                -0.0239 |
| A1        | OOS      |            -0.0079 |             0.863 |                -0.0092 |
| A5        | IS       |             0.0427 |             0.178 |                 0.2397 |
| A5        | OOS      |             0.0134 |             0.176 |                 0.0762 |
| B1        | IS       |             0.1075 |             0.446 |                 0.2411 |
| B1        | OOS      |             0.0233 |             0.421 |                 0.0554 |
| B5        | IS       |             0.1002 |             0.180 |                 0.5550 |
| B5        | OOS      |             0.0252 |             0.176 |                 0.1430 |

What this table says: the best out-of-sample variant is B5 with a gross Sharpe of 0.87 and a break-even cost of 0.1430% per round trip,
against a verified statutory cost of 0.0827%.

Note on selection: 'B5' is the best of four variants judged on the out-of-sample half itself, so the by-year and volatility tables below,
which are conditioned on that choice, carry a small flattering bias; the grade uses the four numbers above, not a fifth.

Worth noticing: the daily rebalance (A1) turns over 0.86 of the book every day, so its break-even is essentially its gross mean per day:
-0.0092% out of sample.

Table 2, the Sharpe-law inputs. One row is one variant in one period. bets: single stock positions taken (count). bet win rate k/n: bets
that made money. edge per bet %: average signed return of one position over its hold (%). spread per bet %: the standard deviation of those
returns (%). edge/spread: the ratio, Medallion's is about 0.015.

Table 2b columns: bets per year: 2 x median names per leg x 250 (count, nominal). law Sharpe: edge/spread x sqrt(bets per year), what the
Sharpe law promises IF bets were independent. realised Sharpe: what the daily series actually gives.

| variant   | period   |   bets | bet win rate k/n    |   edge per bet % |   spread per bet % |   edge/spread |
|:----------|:---------|-------:|:--------------------|-----------------:|-------------------:|--------------:|
| A1        | IS       |  60864 | 31226/60864 (51.3%) |          -0.0154 |              3.087 |       -0.0050 |
| A1        | OOS      |  57351 | 29609/57351 (51.6%) |          -0.0117 |              2.824 |       -0.0041 |
| A5        | IS       |  60843 | 31667/60843 (52.0%) |           0.2123 |              6.627 |        0.0320 |
| A5        | OOS      |  57208 | 29388/57208 (51.4%) |           0.0578 |              6.101 |        0.0095 |
| B1        | IS       |  60770 | 31926/60770 (52.5%) |           0.1115 |              3.033 |        0.0368 |
| B1        | OOS      |  57327 | 29325/57327 (51.2%) |           0.0193 |              2.793 |        0.0069 |
| B5        | IS       |  60760 | 32731/60760 (53.9%) |           0.5052 |              6.657 |        0.0759 |
| B5        | OOS      |  57177 | 29475/57177 (51.6%) |           0.1103 |              6.110 |        0.0180 |

Table 2b, the same rows: from edge per bet to annual Sharpe.

| variant   | period   |   edge/spread |   bets per year |   law Sharpe |   realised Sharpe |
|:----------|:---------|--------------:|----------------:|-------------:|------------------:|
| A1        | IS       |       -0.0050 |            3500 |        -0.30 |             -0.31 |
| A1        | OOS      |       -0.0041 |            8500 |        -0.38 |             -0.21 |
| A5        | IS       |        0.0320 |            3500 |         1.90 |              1.50 |
| A5        | OOS      |        0.0095 |            8500 |         0.87 |              0.81 |
| B1        | IS       |        0.0368 |            3500 |         2.18 |              1.59 |
| B1        | OOS      |        0.0069 |            8500 |         0.64 |              0.61 |
| B5        | IS       |        0.0759 |            3500 |         4.49 |              2.02 |
| B5        | OOS      |        0.0180 |            8500 |         1.66 |              0.87 |

What this table says: out of sample B5 wins 29475/57177 (51.6%) of its bets, edge/spread 0.0180 per bet on 8,500 bets a year; the law
promises a Sharpe of 1.66, the series delivers 0.87.

Worth noticing: the gap between the law and the realised number is the correlation between bets placed on the same day (and, for the 5-day
holds, on overlapping days). Bets that move together are fewer independent bets than they look.

Table 3, net of costs. One row is one variant in one period. gross Sharpe: before costs. net Sharpe (a) / (b) / (c): after the statutory
cost, the 0.10% gate, and the market maker's earned spread, charged on each day's turnover (ratio). net mean (a) / (b) / (c): the average
daily return after each cost (%/day).

| variant   | period   |   gross Sharpe |   net Sharpe (a) 0.083% |   net Sharpe (b) 0.10% |   net Sharpe (c) maker |
|:----------|:---------|---------------:|------------------------:|-----------------------:|-----------------------:|
| A1        | IS       |          -0.31 |                   -1.40 |                  -1.63 |                   1.14 |
| A1        | OOS      |          -0.21 |                   -2.10 |                  -2.50 |                   3.39 |
| A5        | IS       |           1.50 |                    0.98 |                   0.88 |                   2.20 |
| A5        | OOS      |           0.81 |                   -0.07 |                  -0.25 |                   2.48 |
| B1        | IS       |           1.59 |                    1.04 |                   0.93 |                   2.31 |
| B1        | OOS      |           0.61 |                   -0.30 |                  -0.50 |                   2.35 |
| B5        | IS       |           2.02 |                    1.72 |                   1.66 |                   2.43 |
| B5        | OOS      |           0.87 |                    0.37 |                   0.26 |                   1.82 |

Table 3b, the same rows as daily means after each cost.

| variant   | period   |   net mean (a) %/day |   net mean (b) %/day |   net mean (c) %/day |
|:----------|:---------|---------------------:|---------------------:|---------------------:|
| A1        | IS       |              -0.0927 |              -0.1077 |               0.0756 |
| A1        | OOS      |              -0.0793 |              -0.0943 |               0.1277 |
| A5        | IS       |               0.0280 |               0.0249 |               0.0625 |
| A5        | OOS      |              -0.0011 |              -0.0042 |               0.0412 |
| B1        | IS       |               0.0706 |               0.0629 |               0.1565 |
| B1        | OOS      |              -0.0115 |              -0.0188 |               0.0893 |
| B5        | IS       |               0.0852 |               0.0821 |               0.1202 |
| B5        | OOS      |               0.0106 |               0.0076 |               0.0529 |

What this table says: out of sample, 1 of 4 variants stay positive at the statutory cost (B5) and 4 of 4 on the market maker's side (A1, A5,
B1, B5).

Table 4, total return and drawdown. One row is one variant in one period. gross total %: compounded return of the book before costs over the
period (%). gross max DD %: the worst peak-to-trough fall of that curve (%). net (a) / net (c): the same after the statutory cost and on the
maker's side (%).

| variant   | period   |   gross total % |   gross max DD % |   net (a) total % |   net (a) max DD % |   net (c) total % |   net (c) max DD % |
|:----------|:---------|----------------:|-----------------:|------------------:|-------------------:|------------------:|-------------------:|
| A1        | IS       |           -60.0 |            -64.1 |             -96.7 |              -96.9 |            1050.6 |              -32.7 |
| A1        | OOS      |           -15.7 |            -47.5 |             -76.0 |              -78.4 |             817.5 |               -7.5 |
| A5        | IS       |           325.7 |            -10.8 |             155.2 |              -14.0 |             746.5 |               -9.7 |
| A5        | OOS      |            25.8 |            -10.9 |              -2.6 |              -18.0 |             104.9 |               -6.0 |
| B1        | IS       |          3358.1 |            -30.9 |             858.8 |              -32.0 |           18953.7 |              -30.3 |
| B1        | OOS      |            46.0 |            -27.0 |             -20.9 |              -44.2 |             366.5 |              -15.2 |
| B5        | IS       |          2794.6 |            -27.0 |            1626.2 |              -28.7 |            5698.7 |              -26.2 |
| B5        | OOS      |            52.7 |            -17.7 |              18.3 |              -20.5 |             148.2 |              -12.1 |

What this table says: out of sample B5 compounds to +52.7% gross with a worst fall of -17.7%, and to +18.3% after the statutory cost.

Table 5, the two legs on their own. One row is one leg of one variant in one period. The long leg is the bottom decile held long, so the
long-only version the user can actually run; the short leg is the top decile sold short (return sign flipped so profit is positive). Columns
as in Table 1; total %: compounded gross return of that leg alone (%). One line on shorting: retail can short a cash stock only within the
day, so the short leg as tested needs single-stock futures, which exist for roughly the 180 F&O names only.

| variant   | period   | leg       |   n days |   gross mean %/day |   sigma %/day |   gross Sharpe | day win rate k/n   |   total % |
|:----------|:---------|:----------|---------:|-------------------:|--------------:|---------------:|:-------------------|----------:|
| A1        | IS       | long leg  |     3483 |             0.1169 |         2.148 |           0.86 | 1904/3483 (54.7%)  |    2507.6 |
| A1        | IS       | short leg |     3483 |            -0.1585 |         1.983 |          -1.26 | 1632/3483 (46.9%)  |     -99.8 |
| A1        | OOS      | long leg  |     1761 |             0.0684 |         1.462 |           0.74 | 984/1761 (55.9%)   |     175.7 |
| A1        | OOS      | short leg |     1761 |            -0.0842 |         1.413 |          -0.94 | 805/1761 (45.7%)   |     -81.0 |
| A5        | IS       | long leg  |     3475 |             0.1153 |         1.229 |           1.48 | 2001/3475 (57.6%)  |    4115.1 |
| A5        | IS       | short leg |     3475 |            -0.0299 |         1.108 |          -0.43 | 1603/3475 (46.1%)  |     -71.4 |
| A5        | OOS      | long leg  |     1757 |             0.0689 |         0.925 |           1.18 | 1010/1757 (57.5%)  |     211.0 |
| A5        | OOS      | short leg |     1757 |            -0.0421 |         0.794 |          -0.84 | 757/1757 (43.1%)   |     -54.8 |
| B1        | IS       | long leg  |     3483 |             0.1923 |         2.209 |           1.38 | 1921/3483 (55.2%)  |   34473.4 |
| B1        | IS       | short leg |     3483 |             0.0226 |         1.948 |           0.18 | 1707/3483 (49.0%)  |      13.4 |
| B1        | OOS      | long leg  |     1761 |             0.1080 |         1.538 |           1.11 | 991/1761 (56.3%)   |     442.2 |
| B1        | OOS      | short leg |     1761 |            -0.0614 |         1.333 |          -0.73 | 785/1761 (44.6%)   |     -71.0 |
| B5        | IS       | long leg  |     3467 |             0.1900 |         1.869 |           1.61 | 1996/3467 (57.6%)  |   39402.2 |
| B5        | IS       | short leg |     3467 |             0.0103 |         1.653 |           0.10 | 1648/3467 (47.5%)  |     -10.7 |
| B5        | OOS      | long leg  |     1753 |             0.0966 |         1.378 |           1.11 | 1010/1753 (57.6%)  |     359.9 |
| B5        | OOS      | short leg |     1753 |            -0.0462 |         1.180 |          -0.62 | 789/1753 (45.0%)   |     -60.6 |

What this table says: for B5 out of sample the long leg makes +0.0966%/day and the short leg -0.0462%/day before costs; the long leg carries
the market's own drift, the short leg pays it.

Table 6, the long-only version the user could run in cash. One row is one variant in one period, bottom decile held long, no short leg.
gross mean %/day: the leg's average daily return before costs (%). leg turnover RT/day: round trips per rupee of the leg per day (ratio).
net (a) / net delivery %/day: after the intraday schedule and after the delivery schedule (0.238% RT, the true cost of holding a cash stock
overnight) (%).

| variant   | period   |   gross mean %/day |   leg turnover RT/day |   net (a) %/day |   net delivery %/day |
|:----------|:---------|-------------------:|----------------------:|----------------:|---------------------:|
| A1        | IS       |             0.1169 |                 0.875 |          0.0445 |              -0.0913 |
| A1        | OOS      |             0.0684 |                 0.868 |         -0.0033 |              -0.1379 |
| A5        | IS       |             0.1153 |                 0.178 |          0.1006 |               0.0730 |
| A5        | OOS      |             0.0689 |                 0.176 |          0.0543 |               0.0270 |
| B1        | IS       |             0.1923 |                 0.464 |          0.1540 |               0.0821 |
| B1        | OOS      |             0.1080 |                 0.440 |          0.0716 |               0.0033 |
| B5        | IS       |             0.1900 |                 0.181 |          0.1751 |               0.1470 |
| B5        | OOS      |             0.0966 |                 0.178 |          0.0819 |               0.0543 |

Table 6b, the same rows against a benchmark. universe EW %/day: the average next-day return of every eligible stock, equal weight, i.e.
'just own everything' (%). excess over universe %/day: gross minus that benchmark (%). net delivery Sharpe: annual Sharpe of the delivery-
cost series (ratio).

| variant   | period   |   gross mean %/day |   universe EW %/day |   excess over universe %/day |   net delivery Sharpe |
|:----------|:---------|-------------------:|--------------------:|-----------------------------:|----------------------:|
| A1        | IS       |             0.1169 |              0.1163 |                       0.0006 |                 -0.67 |
| A1        | OOS      |             0.0684 |              0.0784 |                      -0.0100 |                 -1.49 |
| A5        | IS       |             0.1153 |              0.1146 |                       0.0007 |                  0.94 |
| A5        | OOS      |             0.0689 |              0.0773 |                      -0.0084 |                  0.46 |
| B1        | IS       |             0.1923 |              0.1148 |                       0.0776 |                  0.59 |
| B1        | OOS      |             0.1080 |              0.0785 |                       0.0295 |                  0.03 |
| B5        | IS       |             0.1900 |              0.1126 |                       0.0774 |                  1.24 |
| B5        | OOS      |             0.0966 |              0.0759 |                       0.0208 |                  0.62 |

What this table says: the long-only B5 makes +0.0966%/day out of sample against +0.0759%/day for simply owning every eligible stock, an
excess of +0.0208%/day before costs and -0.0216%/day after the delivery cost; most of the long leg's Sharpe is the market, and the market
here is a 2022 survivor list.

## By year: B5

One row is one calendar year. n days: days traded (count). gross mean %/day and gross Sharpe as before. day win rate k/n: winning days out
of days. gross total % / net (a) total %: the year's compounded return before cost and after the statutory cost (%). NIFTY realised vol %:
the index's annualised day-to-day wobble that year (%). vol tercile: HIGH if the year is in the top third of years by that wobble.

|   year | period   |   n days |   gross mean %/day |   gross Sharpe | day win rate k/n   |
|-------:|:---------|---------:|-------------------:|---------------:|:-------------------|
|   2001 | IS       |      247 |             0.2331 |           2.16 | 126/247 (51.0%)    |
|   2002 | IS       |      251 |            -0.0178 |          -0.25 | 128/251 (51.0%)    |
|   2003 | IS       |      232 |             0.0742 |           1.37 | 125/232 (53.9%)    |
|   2004 | IS       |      254 |             0.1050 |           2.54 | 144/254 (56.7%)    |
|   2005 | IS       |      251 |             0.1023 |           3.10 | 147/251 (58.6%)    |
|   2006 | IS       |      250 |             0.0937 |           2.42 | 132/250 (52.8%)    |
|   2007 | IS       |      249 |             0.0831 |           2.26 | 142/249 (57.0%)    |
|   2008 | IS       |      246 |             0.1880 |           3.61 | 151/246 (61.4%)    |
|   2009 | IS       |      243 |             0.1744 |           4.16 | 152/243 (62.6%)    |
|   2010 | IS       |      252 |             0.0830 |           3.25 | 145/252 (57.5%)    |
|   2011 | IS       |      247 |             0.1268 |           4.28 | 146/247 (59.1%)    |
|   2012 | IS       |      251 |             0.0418 |           1.55 | 129/251 (51.4%)    |
|   2013 | IS       |      250 |             0.0733 |           2.05 | 136/250 (54.4%)    |
|   2014 | IS       |      244 |             0.0446 |           1.28 | 129/244 (52.9%)    |
|   2015 | OOS      |      248 |             0.0709 |           2.83 | 138/248 (55.6%)    |
|   2016 | OOS      |      247 |             0.0260 |           0.94 | 126/247 (51.0%)    |
|   2017 | OOS      |      248 |             0.0084 |           0.37 | 131/248 (52.8%)    |
|   2018 | OOS      |      246 |             0.0530 |           2.03 | 138/246 (56.1%)    |
|   2019 | OOS      |      245 |             0.0310 |           1.18 | 124/245 (50.6%)    |
|   2020 | OOS      |      242 |             0.0407 |           0.95 | 129/242 (53.3%)    |
|   2021 | OOS      |      248 |            -0.0410 |          -1.43 | 108/248 (43.5%)    |
|   2022 | OOS      |       29 |            -0.0749 |          -2.29 | 14/29 (48.3%)      |

By-year table, part b: the same years as totals and against the index's volatility.

|   year | period   |   gross total % |   net (a) total % |   NIFTY realised vol % | vol tercile   |
|-------:|:---------|----------------:|------------------:|-----------------------:|:--------------|
|   2001 | IS       |            71.5 |              65.4 |                   25.8 | HIGH          |
|   2002 | IS       |            -5.8 |              -9.2 |                   16.8 | rest          |
|   2003 | IS       |            17.8 |              13.7 |                   19.5 | rest          |
|   2004 | IS       |            29.8 |              25.0 |                   27.9 | HIGH          |
|   2005 | IS       |            28.8 |              24.1 |                   17.6 | rest          |
|   2006 | IS       |            25.8 |              21.2 |                   26.1 | HIGH          |
|   2007 | IS       |            22.5 |              18.0 |                   25.3 | HIGH          |
|   2008 | IS       |            57.4 |              51.7 |                   44.4 | HIGH          |
|   2009 | IS       |            51.9 |              46.4 |                   33.9 | HIGH          |
|   2010 | IS       |            23.0 |              18.4 |                   16.2 | rest          |
|   2011 | IS       |            36.4 |              31.4 |                   20.9 | HIGH          |
|   2012 | IS       |            10.8 |               6.7 |                   15.1 | rest          |
|   2013 | IS       |            19.6 |              15.3 |                   18.0 | rest          |
|   2014 | IS       |            11.1 |               7.1 |                   12.6 | rest          |
|   2015 | OOS      |            19.0 |              14.7 |                   16.3 | rest          |
|   2016 | OOS      |             6.4 |               2.6 |                   15.1 | rest          |
|   2017 | OOS      |             1.9 |              -1.7 |                    9.0 | rest          |
|   2018 | OOS      |            13.7 |               9.7 |                   12.8 | rest          |
|   2019 | OOS      |             7.7 |               3.9 |                   13.7 | rest          |
|   2020 | OOS      |             9.8 |               5.9 |                   31.6 | HIGH          |
|   2021 | OOS      |            -9.9 |             -13.1 |                   15.6 | rest          |
|   2022 | OOS      |            -2.2 |              -2.6 |                   17.2 | rest          |

What this table says: out of sample B5 is positive gross in 6/8 (75.0%) years and positive after the statutory cost in 5/8 (62.5%).

Worth noticing: the best year is 2011 (gross Sharpe 4.28, NIFTY vol 21%), and 2008 / 2020 show gross Sharpes of 3.61 / 0.95.

## Volatility split: high-volatility years versus the rest

NIFTY realised volatility per year (std of daily log returns x sqrt(250)) from data/NIFTY 50_day.csv, 2001-2022 (2022 is six weeks). Top-
tercile cut 20.9%; HIGH years: 2001, 2004, 2006, 2007, 2008, 2009, 2011, 2020. The liquidity-provision reading (Nagel 2012) predicts
reversal profits rise when volatility is high, because that is when the hurried need a counterparty most.

One row is one variant, one period, one group of years. years: HIGH vol years (top tercile of NIFTY realised vol) or the rest. n days: days
traded (count). gross mean %/day, gross Sharpe, net (a) mean %/day, day win rate k/n: as before.

| variant   | period   | years          |   n days |   gross mean %/day |   gross Sharpe |   net (a) mean %/day | day win rate k/n   |
|:----------|:---------|:---------------|---------:|-------------------:|---------------:|---------------------:|:-------------------|
| A1        | IS       | HIGH vol years |     1736 |            -0.0323 |          -0.43 |              -0.1043 | 841/1736 (48.4%)   |
| A1        | IS       | rest           |     1747 |            -0.0094 |          -0.17 |              -0.0811 | 887/1747 (50.8%)   |
| A1        | OOS      | HIGH vol years |      250 |            -0.0784 |          -1.65 |              -0.1491 | 114/250 (45.6%)    |
| A1        | OOS      | rest           |     1511 |             0.0038 |           0.10 |              -0.0677 | 766/1511 (50.7%)   |
| A5        | IS       | HIGH vol years |     1736 |             0.0515 |           1.59 |               0.0367 | 948/1736 (54.6%)   |
| A5        | IS       | rest           |     1739 |             0.0339 |           1.43 |               0.0193 | 955/1739 (54.9%)   |
| A5        | OOS      | HIGH vol years |      246 |            -0.0007 |          -0.03 |              -0.0153 | 122/246 (49.6%)    |
| A5        | OOS      | rest           |     1511 |             0.0157 |           1.03 |               0.0012 | 804/1511 (53.2%)   |
| B1        | IS       | HIGH vol years |     1736 |             0.1287 |           1.65 |               0.0916 | 944/1736 (54.4%)   |
| B1        | IS       | rest           |     1747 |             0.0864 |           1.56 |               0.0497 | 965/1747 (55.2%)   |
| B1        | OOS      | HIGH vol years |      250 |             0.0037 |           0.07 |              -0.0312 | 132/250 (52.8%)    |
| B1        | OOS      | rest           |     1511 |             0.0265 |           0.75 |              -0.0082 | 787/1511 (52.1%)   |
| B5        | IS       | HIGH vol years |     1736 |             0.1430 |           2.58 |               0.1280 | 993/1736 (57.2%)   |
| B5        | IS       | rest           |     1731 |             0.0572 |           1.34 |               0.0424 | 939/1731 (54.2%)   |
| B5        | OOS      | HIGH vol years |      242 |             0.0407 |           0.95 |               0.0261 | 129/242 (53.3%)    |
| B5        | OOS      | rest           |     1511 |             0.0227 |           0.86 |               0.0082 | 779/1511 (51.6%)   |

What this table says: for B5 the gross mean per day in HIGH-vol years versus the rest is +0.1430 vs +0.0572 in-sample and +0.0407 vs +0.0227
out of sample.

Worth noticing: the out-of-sample HIGH group is 2020 alone, one year, so it cannot settle the question; the in-sample half can, and there B5
runs a gross Sharpe of 2.58 in high-volatility years against 1.34 in the rest, with 2008 at 3.61 and 2020 at 0.95. Not every variant earns
more in the high-volatility year out of sample. A liquidity provider is paid for volatility, not for guessing direction; that is the reading
of Medallion's 2008 this file supports.

## The whole reversal curve: mean forward return by past-return decile

Table for sort A (1-day past return). One row is one decile of the daily ranking; decile 1 holds the tenth of stocks that fell most over the
last 1 day(s), decile 10 the tenth that rose most. IS / OOS next-day %: the average return of those stocks over the next day, in-sample and
out-of-sample (%). IS / OOS 5-day fwd %: the same over the next 5 days (%). Last row: decile 1 minus decile 10, the raw long-short spread
before halving.

| decile (1 = biggest past loser)   |   IS next-day % |   OOS next-day % |   IS 5-day fwd % |   OOS 5-day fwd % |
|:----------------------------------|----------------:|-----------------:|-----------------:|------------------:|
| 1                                 |          0.0919 |           0.0645 |           0.6580 |            0.4440 |
| 2                                 |          0.0793 |           0.0875 |           0.6785 |            0.4763 |
| 3                                 |          0.0827 |           0.1078 |           0.5761 |            0.4658 |
| 4                                 |          0.1129 |           0.1027 |           0.6069 |            0.4352 |
| 5                                 |          0.0977 |           0.0902 |           0.5531 |            0.4488 |
| 6                                 |          0.0867 |           0.0733 |           0.5383 |            0.3817 |
| 7                                 |          0.1031 |           0.0617 |           0.4659 |            0.3556 |
| 8                                 |          0.1154 |           0.0552 |           0.4448 |            0.3328 |
| 9                                 |          0.0983 |           0.0502 |           0.2755 |            0.3052 |
| 10                                |          0.1289 |           0.0835 |           0.2595 |            0.3270 |
| D1 - D10                          |         -0.0370 |          -0.0189 |           0.3984 |            0.1170 |

What this table says: out of sample the next-day return is not a clean staircase from decile 1 (+0.0645%) to decile 10 (+0.0835%), a spread
of -0.0189% per day before costs.

Worth noticing: the same 1-day losers are -0.0189% against the winners on day 1 but +0.1170% over days 1-5: yesterday's losers keep falling
for a day and revert over the next four. That is why A1 loses and A5 gains on the same sort.

Table for sort B (5-day past return). One row is one decile of the daily ranking; decile 1 holds the tenth of stocks that fell most over the
last 5 day(s), decile 10 the tenth that rose most. IS / OOS next-day %: the average return of those stocks over the next day, in-sample and
out-of-sample (%). IS / OOS 5-day fwd %: the same over the next 5 days (%). Last row: decile 1 minus decile 10, the raw long-short spread
before halving.

| decile (1 = biggest past loser)   |   IS next-day % |   OOS next-day % |   IS 5-day fwd % |   OOS 5-day fwd % |
|:----------------------------------|----------------:|-----------------:|-----------------:|------------------:|
| 1                                 |          0.1780 |           0.1062 |           0.9410 |            0.5345 |
| 2                                 |          0.1658 |           0.1153 |           0.7861 |            0.4651 |
| 3                                 |          0.1322 |           0.1028 |           0.6447 |            0.4774 |
| 4                                 |          0.1389 |           0.0987 |           0.6796 |            0.4764 |
| 5                                 |          0.1002 |           0.1012 |           0.5419 |            0.4244 |
| 6                                 |          0.1187 |           0.0520 |           0.5236 |            0.3646 |
| 7                                 |          0.0862 |           0.0639 |           0.4295 |            0.3885 |
| 8                                 |          0.0679 |           0.0319 |           0.3135 |            0.2969 |
| 9                                 |          0.0592 |           0.0435 |           0.2780 |            0.2426 |
| 10                                |         -0.0392 |           0.0648 |          -0.0314 |            0.2989 |
| D1 - D10                          |          0.2172 |           0.0414 |           0.9724 |            0.2356 |

What this table says: out of sample the next-day return is not a clean staircase from decile 1 (+0.1062%) to decile 10 (+0.0648%), a spread
of +0.0414% per day before costs.

## Diagnostic (declared before the run): bets with sort-day |return| > 20% removed

A move beyond 20% in a day is almost always an unadjusted bonus or split in this file (the daily circuit band for non-F&O stocks is 20%). If
the profit rests on those, it is a data artefact. Per-bet figures only; not part of the grade.

One row is one variant in one period. bets dropped: positions whose sort-day move exceeded the cut (count). edge per bet % (all / kept): the
average signed return per position with and without them (%). bet win rate (kept) k/n: winning bets out of kept bets.

| variant   | period   |   bets dropped |   edge per bet % (all) |   edge per bet % (kept) | bet win rate (kept) k/n   |
|:----------|:---------|---------------:|-----------------------:|------------------------:|:--------------------------|
| A1        | IS       |            103 |                -0.0154 |                 -0.0139 | 31179/60761 (51.3%)       |
| A1        | OOS      |             89 |                -0.0117 |                 -0.0159 | 29556/57262 (51.6%)       |
| A5        | IS       |            103 |                 0.2123 |                  0.2103 | 31613/60740 (52.0%)       |
| A5        | OOS      |             89 |                 0.0578 |                  0.0475 | 29331/57119 (51.4%)       |
| B1        | IS       |           2715 |                 0.1115 |                  0.1047 | 30435/58055 (52.4%)       |
| B1        | OOS      |           1786 |                 0.0193 |                  0.0211 | 28414/55541 (51.2%)       |
| B5        | IS       |           2717 |                 0.5052 |                  0.4669 | 31144/58043 (53.7%)       |
| B5        | OOS      |           1783 |                 0.1103 |                  0.1262 | 28537/55394 (51.5%)       |

What this table says: for B5 out of sample, dropping 1783 bets moves the edge per bet from +0.1103% to +0.1262%, so the result does not rest
on corporate-action artefacts.

## Verdict against the pre-registered gate

The gate asked two things of the best out-of-sample variant, B5. First, a gross annual Sharpe above 1: it is 0.87, so that part fails.
Second, a break-even cost per round trip above the verified statutory cost of 0.0827%: it is 0.1430%, so that part passes. Overall: FAIL.

Net Sharpe out of sample for B5: 0.37 at the statutory cost, 0.26 at the 0.10% gate, 1.82 on the market maker's side. The best variant keeps
its sign on both sides of the spread; the sign flip shows up in the faster variants (Table 3).

On the user's hypothesis: the day-to-day up-down-up-down is NOT there in the cross-section out of sample (sort A, decile 1 minus decile 10
next day: -0.0189%, A1 gross Sharpe -0.21); the reversal that exists is the slower 5-day one (sort B: +0.0414% next day), traded with a
5-day hold. Bets win 29475/57177 (51.6%), the Medallion shape, but at 8,500 bets a year, not 25 million, and edge/spread 0.0180 per bet.

## The three things to take away

1. Yesterday's losers do not beat yesterday's winners the next day out of sample (-0.0189% per day, sort A); last week's losers do beat last
week's winners (+0.0414% per day, sort B). The vibration is weekly, not daily.

2. The best variant, B5, has an edge per position of +0.1103% on a 6.11% wobble, turns over 0.18 of the book a day, and breaks even at
0.1430% per round trip against a statutory 0.0827%; net Sharpe 0.37 at that cost, 0.26 at the gate.

3. The daily version, A1, is the one that flips sign with the side of the spread (net Sharpe -2.10 paying it, 3.39 earning it): the fast
trade is a liquidity business, and which side of the spread you sit on decides everything.


Runtime 1.9 s. Deterministic: no random numbers used.
