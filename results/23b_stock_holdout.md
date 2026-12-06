Do the frozen residual-gap rules (freeze C) make money on 2022-2026, data they never saw, after cost? NO: none passes, and what little they make sits on NSE's averaged close and auction open, not a personality.

0 of the five passed as registered. TATAPOWER came closest: its t-stat (how many times bigger the result is than chance alone moves it) of
3.38 clears 2.9, but one lot at its 2021-12-31 size (Rs 15 lakh of stock) had a worst losing run (the deepest fall of the running total) of
Rs 200,176, Rs 176 over 20% of capital, so it fails. On a smaller rupee position, or today's smaller lot (not read here), it would count as
1 pass of 5.

Run together at one lot each, the five make Rs 21,100 a month on the test capital (TATAPOWER carries it; the other four together lose Rs 7,059 a
month), and the worst losing run cost Rs 456,598 (46% of capital). Even one lot of each breaks the 20% limit, so the risk-managed size,
shown at one lot, is not one the test capital can carry.

Freeze B is freeze A: the re-freeze picked the same five names with identical rules (checked again here), so it is graded by the freeze-A
report, not in this file.

What was tested. Freeze C bets that a stock's own overnight move repeats: at NSE's official close it goes the way of today's residual gap
(the opening jump with beta, its share of NIFTY's jump, taken out) and exits at the next official open, in stock futures. On the holdout,
2022 to May 2026, which the five never saw, they kept +0.009% a trade after cost over 4,214 trades, a t-stat (the average in luck-wobbles
from zero) of 0.65.

Where that comes from. The same rule on all 165 F&O stocks (stocks with futures and options on NSE) makes money after cost on 79, against
about 5 if none had an edge before cost, and a random five matches the frozen five 71% of the time. The five's small profit sits on days the
session continued the gap (the averaged close is the prime suspect) and on the 5% of exits that printed at the day's best price; the 91%
whose exit open was neither the day's high nor its low made -0.001% a trade.

Hedged with NIFTY futures, TATAPOWER keeps +0.014% a trade (t-stat 0.75), mostly because the hedge pays a second futures cost of 0.054%;
NIFTY's own move was worth only +0.024% a trade. HDFCBANK, the owner's example, has no personality: a composite of 1 (one score beyond
luck's bar, too few), rank 72 of 165 under the corrected test; on this rule it made -0.052% a trade at a t-stat of -1.93.

Terms are explained in plain words in GLOSSARY.md (project root); the new ones are defined below at first use.

## Words used in this file

**holdout**: the data the rules never saw while they were chosen: here every trade from the 2021-12-31 close to the 2026-05-15 open.

**residual gap**: a stock's overnight jump (open against yesterday's close) minus beta times NIFTY's: the stock's own overnight news.

**beta**: the share of NIFTY's overnight jump a stock copies, fitted on 2010-2021 and frozen.

**official close**: NSE's closing price, the volume-weighted average of the last 30 minutes (15:00-15:30), not a price any single order
gets.

**official open**: the price set by the cash market's pre-open call auction (orders collected 09:00-09:08, matched at one price).

**luck-wobble (t-stat)**: how many times bigger the result is than the amount chance alone moves it; above 2 is rare by luck, and with many
rules tried the bar is higher.

**Bonferroni**: the stricter bar used when many rules are tried on the same data: each try gives luck another chance, so 15 tries need a
t-stat above about 2.9 instead of 2.

**placebo**: the same rule run on stocks that were not picked, to see whether the picking mattered.

**survivorship**: the flattering bias of testing only names that are still around; here a stock stops trading the day it leaves the F&O
list.

**worst losing run (drawdown)**: the deepest fall of the running total from a high point to a later low point: the worst stretch you would
have sat through.

**break-even spread**: the widest bid-ask spread (the gap between the best buy and sell quotes) a rule can pay, half going in and half
coming out, and still make money.

**NIFTY-hedged**: the version that also sells beta times the position in NIFTY futures, so the market's own overnight move cancels out; it
pays a second futures cost.

**lot**: the fixed number of shares in one futures contract; here the 2021-12-31 lot of each name.

## Hashes, checked before any data after 2021-12-31 was loaded

Freeze C, results/22c_frozen_rules.json: SHA-256 1988d790b41c5f75d590ec14848689937d5b326560ec85c657e4f2e46b41a455, frozen
2026-10-01T03:09:53+05:30. Freeze B, results/22b_frozen_rules.json: SHA-256
b94c1bfe3482b2a822c2dc76ba7969a16f542e9f21c49030f43f8aea0a2c710f, frozen 2026-10-01T03:09:53+05:30.

Both were checked with verify() from 22_freeze_rules.py, as each file's 'verify' field says, and against the hashes registered in rows 58
and 59; both match (this run started 2026-10-02T04:29:19+05:30, hashes verified 2026-10-02T04:29:19+05:30).

Freeze B's five rules, compared with freeze A's (results/22_frozen_rules.json, also verified) with rank ignored, are identical to freeze
A's: the same names and the same rule, so freeze B is freeze A.

Before the first hash check of this stage, only the last lines of the price files were looked at, to learn where they end; no holdout figure
had been computed, and no frozen rule can change, since its hash is fixed.

## The placebo: the same rule on all 165 stocks

One row is a group of stocks, each running freeze C's rule with its own TRAIN beta on the same holdout trades, after the same futures cost.

- group: which stocks: TRAIN's bar is the residual-gap trend score that 23 stocks beat in 2010-2021.
- stocks: how many stocks are in the group, a count.
- median profit per trade after cost, %: the middle stock's average trade, % of the position.
- stocks that made money after cost: stocks whose average holdout trade was above 0, of the group.
- stocks with luck-wobble above 2.9: stocks that would clear the pass bar's t-stat, of the group.
- median luck-wobble: the middle stock's t-stat.
- stocks that made money, NIFTY-hedged: the same count when beta times NIFTY is sold against each trade.

| group                                        | stocks   | median profit per trade after cost, %   | stocks that made money after cost   | stocks with luck-wobble above 2.9   | median luck-wobble   | stocks that made money, NIFTY-hedged   |
|:---------------------------------------------|:---------|:----------------------------------------|:------------------------------------|:------------------------------------|:---------------------|:---------------------------------------|
| the frozen five                              | 5        | -0.019                                  | 2 of 5 (40%)                        | 1 of 5 (20%)                        | -0.63                | 1 of 5 (20%)                           |
| the other 18 stocks above TRAIN's bar        | 18       | +0.007                                  | 11 of 18 (61%)                      | 1 of 18 (6%)                        | 0.30                 | 3 of 18 (17%)                          |
| the 142 stocks below TRAIN's bar             | 142      | -0.005                                  | 66 of 142 (46%)                     | 1 of 142 (1%)                       | -0.16                | 6 of 142 (4%)                          |
| all 165 stocks stage one kept                | 165      | -0.002                                  | 79 of 165 (48%)                     | 3 of 165 (2%)                       | -0.11                | 10 of 165 (6%)                         |
| chance: if no stock had any edge before cost | 165      | -0.057                                  | about 5 of 165                      | about 0.0 of 165                    | -2.13                | about 0 of 165                         |

What this table says: the frozen five's median profit per trade is -0.019% against -0.002% for all 165, and a random five does at least as
well as the frozen five 70.7% of the time, so the selection added nothing that luck does not explain.

Worth noticing: 79 of the 165 make money after cost against about 5 by chance: the rule has a broad edge before cost about the size of its
cost on the median stock, short of the registered 'more than half' and worth nothing after cost. Hedged, 10 make money, mostly because the
hedge pays a second futures cost (median 0.048% a trade); NIFTY's own move is worth +0.007% a trade to the median stock.

One row is one frozen name, plus HDFCBANK, placed among the 165 by its holdout profit and by the TRAIN score that chose the five.

- stock: the name.
- profit per trade after cost, %: its average holdout trade, % of the position.
- rank of 165 by profit: 1 is the most profitable of the 165 on the holdout.
- luck-wobble (t-stat): its average divided by how much luck alone moves it.
- TRAIN residual-gap score (z): how strongly its residual gap repeated in 2010-2021, in luck-wobbles.
- rank of 165 by that score: 1 is the strongest TRAIN repeat; the five were ranks 1 to 5.

| stock      | profit per trade after cost, %   | rank of 165 by profit   | luck-wobble (t-stat)   | TRAIN residual-gap score (z)   | rank of 165 by that score   |
|:-----------|:---------------------------------|:------------------------|:-----------------------|:-------------------------------|:----------------------------|
| CHOLAFIN   | -0.032                           | 141                     | -1.22                  | 8.50                           | 1                           |
| BALKRISIND | -0.019                           | 115                     | -0.63                  | 6.17                           | 2                           |
| TATAPOWER  | +0.091                           | 3                       | 3.38                   | 5.18                           | 3                           |
| JKCEMENT   | +0.039                           | 35                      | 1.57                   | 5.16                           | 4                           |
| RAIN       | -0.115                           | 165                     | -1.98                  | 5.13                           | 5                           |
| HDFCBANK   | -0.052                           | 154                     | -1.93                  | 1.24                           | 117                         |

What this table says: the names that repeated most in TRAIN sit at holdout ranks 141, 115, 3, 35, 165 of 165; across all 165 the rank
correlation between the TRAIN score and the holdout profit is -0.08 (from -1 to +1; 0 means the TRAIN score says nothing about the holdout).

## The five frozen rules on the holdout

One row is one frozen rule, unhedged as registered, on every holdout trade, after the discount broker's futures cost; a lot is the frozen 2021-12-31
lot at its 2021-12-31 contract value.

- stock: the frozen name.
- trades: holdout trades, one per night with a signal, a count.
- trades that made money after cost: trades above 0 after cost, of all trades.
- profit per trade after cost, %: the average trade, % of the position.
- profit per trade, Rs per lot: the same in rupees for one lot at the 2021-12-31 contract value.
- profit per trade, Rs per Rs 1 lakh: the same in rupees for every Rs 1 lakh of position.
- luck-wobble (t-stat): the average divided by how much luck alone moves it; the bar is 2.9.
- total, Rs per lot: every holdout trade added up, one lot.
- worst losing run, Rs per lot: the deepest fall of the running total, one lot.
- coin-toss chance of this many winners: secondary only: the chance of at least this many winners if each trade were a fair coin.
- verdict: the registered gate: profit above 0, t above 2.9, 50 trades, and fitting the 20% limit.

| stock      | trades   | trades that made money after cost   | profit per trade after cost, %   | profit per trade, Rs per lot   | profit per trade, Rs per Rs 1 lakh   | luck-wobble (t-stat)   | total, Rs per lot   | worst losing run, Rs per lot   | coin-toss chance of this many winners   | verdict                                                                                                                         |
|:-----------|:---------|:------------------------------------|:---------------------------------|:-------------------------------|:-------------------------------------|:-----------------------|:--------------------|:-------------------------------|:----------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------|
| CHOLAFIN   | 1079     | 472 of 1079 (44%)                   | -0.032                           | -205                           | -32                                  | -1.22                  | -221,168            | -327,896                       | 1.000                                   | fails: loses money after cost                                                                                                   |
| BALKRISIND | 887      | 378 of 887 (43%)                    | -0.019                           | -87                            | -19                                  | -0.63                  | -77,456             | -197,399                       | 1.000                                   | fails: loses money after cost                                                                                                   |
| TATAPOWER  | 1079     | 530 of 1079 (49%)                   | +0.091                           | +1,366                         | +91                                  | 3.38                   | +1,473,757          | -200,176                       | 0.729                                   | fails only the 20% condition (t 3.38 clears 2.9): one 2021 lot, Rs 15 lakh of stock, ran Rs 200,176 down, Rs 176 over Rs 2 lakh |
| JKCEMENT   | 802      | 347 of 802 (43%)                    | +0.039                           | +228                           | +39                                  | 1.57                   | +183,030            | -128,333                       | 1.000                                   | fails: luck-wobble 1.57, not above 2.9                                                                                          |
| RAIN       | 367      | 175 of 367 (48%)                    | -0.115                           | -692                           | -115                                 | -1.98                  | -253,852            | -314,284                       | 0.826                                   | fails: loses money after cost                                                                                                   |

What this table says: 0 of the five pass the registered bar; none sits between the looser bar of 2.81 (10 distinct rules) and the registered
2.9.

How the bar was set. Three freezes put up to fifteen rules on one holdout, so a pass needs t above 2.9, as registered (the exact two-sided
Bonferroni figure for 15 is 2.94). Because freeze B duplicates freeze A, only 10 distinct rules are on test, whose exact bar would be 2.81;
it is shown, not used.

One row is one frozen rule: what it made a trade in TRAIN, the years that chose it, against the holdout, unhedged and with NIFTY sold
against it.

- stock: the frozen name.
- TRAIN profit per trade, % (in-sample): 2010-2021 average trade after cost, from the frozen file; flattering.
- TRAIN luck-wobble: its t-stat in TRAIN.
- holdout profit per trade, %: 2022-2026 average trade after cost, % of the position.
- holdout luck-wobble: its t-stat on the holdout.
- holdout, NIFTY-hedged, %: the same trade with beta times NIFTY sold against it, after both futures costs.
- holdout, NIFTY-hedged, luck-wobble: its t-stat.
- holdout, NIFTY-hedged, total Rs per lot: every hedged trade added up, one lot.

| stock      | TRAIN profit per trade, % (in-sample)   | TRAIN luck-wobble   | holdout profit per trade, %   | holdout luck-wobble   | holdout, NIFTY-hedged, %   | holdout, NIFTY-hedged, luck-wobble   | holdout, NIFTY-hedged, total Rs per lot   |
|:-----------|:----------------------------------------|:--------------------|:------------------------------|:----------------------|:---------------------------|:-------------------------------------|:------------------------------------------|
| CHOLAFIN   | +0.177                                  | 7.07                | -0.032                        | -1.22                 | -0.076                     | -4.06                                | -530,915                                  |
| BALKRISIND | +0.074                                  | 2.97                | -0.019                        | -0.63                 | -0.072                     | -2.95                                | -296,172                                  |
| TATAPOWER  | +0.061                                  | 3.42                | +0.091                        | 3.38                  | +0.014                     | 0.75                                 | +218,825                                  |
| JKCEMENT   | +0.097                                  | 3.76                | +0.039                        | 1.57                  | -0.016                     | -0.76                                | -75,197                                   |
| RAIN       | +0.123                                  | 4.49                | -0.115                        | -1.98                 | -0.132                     | -3.22                                | -292,364                                  |

What this table says: 2 of the five kept a positive average after cost on data they never saw (TATAPOWER, JKCEMENT); TATAPOWER did better
than in TRAIN and the other four fell below their TRAIN figures. With NIFTY hedged out none comes near 2.9: the best is TATAPOWER at 0.75.

Split check: none of the five has a holdout day with a move beyond +100% or -50%, so no unadjusted split touches the grade; 3 of the 165
placebo stocks had such a day blanked.

## Did today's session continue the gap? The averaged-close check

Why it matters. The rule buys or sells at the official close, an average of 15:00-15:30. If a stock is still moving the gap's way in that
half-hour, the last trade at 15:29 sits beyond the average, and part of the next 'gap' measured from the average had already happened by
15:29. That part is profit on paper only.

One row is one frozen rule's holdout trades on one kind of day: whether that day's session, official open to official close, moved the same
way as its residual gap (continued) or the other way (went against).

- stock: the frozen name, or the five pooled.
- today's session: continued = the session moved with the gap's sign; went against = the opposite.
- trades: holdout trades on that kind of day, a count.
- profit per trade after cost, %: the average trade, % of the position.
- luck-wobble (t-stat): the average divided by how much luck alone moves it.
- total, Rs per lot: the trades added up, one lot at the 2021-12-31 contract value.

| stock             | today's session   | trades   | profit per trade after cost, %   | luck-wobble (t-stat)   | total, Rs per lot   |
|:------------------|:------------------|:---------|:---------------------------------|:-----------------------|:--------------------|
| CHOLAFIN          | continued         | 511      | +0.030                           | 0.83                   | +98,546             |
| CHOLAFIN          | went against      | 567      | -0.085                           | -2.30                  | -314,081            |
| BALKRISIND        | continued         | 410      | +0.064                           | 1.45                   | +121,700            |
| BALKRISIND        | went against      | 476      | -0.090                           | -2.26                  | -198,894            |
| TATAPOWER         | continued         | 465      | +0.150                           | 3.65                   | +1,048,045          |
| TATAPOWER         | went against      | 610      | +0.047                           | 1.30                   | +425,215            |
| JKCEMENT          | continued         | 326      | +0.036                           | 0.93                   | +69,244             |
| JKCEMENT          | went against      | 476      | +0.041                           | 1.27                   | +113,786            |
| RAIN              | continued         | 166      | -0.068                           | -0.77                  | -67,882             |
| RAIN              | went against      | 200      | -0.151                           | -1.95                  | -181,814            |
| all five together | continued         | 1878     | +0.060                           | 2.98                   | +1,269,653          |
| all five together | went against      | 2329     | -0.032                           | -1.76                  | -155,788            |

What this table says: on days the session went against the gap the five together made -0.032% a trade, on days it continued +0.060%; the
profit sits on the days the session continued the gap, so NSE's averaged close is the prime suspect.

Worth noticing: 7 trades fell on a day whose session ended exactly where it opened and are in neither row.

One row is one kind of day for the placebo, the same rule on each of the 165 stocks.

- today's session: continued, went against, or all days together.
- median profit per trade after cost across the 165, %: the middle stock's average trade on those days.
- stocks that made money after cost: stocks whose average trade on those days was above 0.
- median share of trades: the middle stock's share of its trades that fell on those days.

| today's session   | median profit per trade after cost across the 165, %   | stocks that made money after cost   | median share of trades   |
|:------------------|:-------------------------------------------------------|:------------------------------------|:-------------------------|
| continued         | +0.045                                                 | 123 of 165 (75%)                    | 45%                      |
| went against      | -0.038                                                 | 33 of 165 (20%)                     | 55%                      |
| every day         | -0.002                                                 | 79 of 165 (48%)                     | 100%                     |

What this table says: across the 165 the rule pays on days the session continued the gap and loses on days it went against: the signature of
the averaged close, shared by most F&O stocks.

## Was the exit open the next day's best price?

One row is one frozen rule's holdout trades split by where the exit price, the next official open, sat in that day's range: the day's high
for a long or low for a short is the best price the day offered.

- stock: the frozen name, or the five pooled.
- the exit open was: best = the open was exactly the day's high (long) or low (short); worst = the opposite.
- trades: holdout trades in that class, a count.
- share of trades: that class's share of the stock's trades.
- profit per trade after cost, %: the average trade in that class, % of the position.
- luck-wobble (t-stat): the average divided by how much luck alone moves it.

| stock             | the exit open was      | trades   | share of trades   | profit per trade after cost, %   | luck-wobble (t-stat)   |
|:------------------|:-----------------------|:---------|:------------------|:---------------------------------|:-----------------------|
| CHOLAFIN          | best price of the day  | 63       | 6%                | +0.277                           | 2.55                   |
| CHOLAFIN          | worst price of the day | 44       | 4%                | -0.070                           | -0.29                  |
| CHOLAFIN          | neither                | 972      | 90%               | -0.050                           | -1.95                  |
| BALKRISIND        | best price of the day  | 32       | 4%                | +0.745                           | 2.22                   |
| BALKRISIND        | worst price of the day | 39       | 4%                | -0.466                           | -3.72                  |
| BALKRISIND        | neither                | 816      | 92%               | -0.027                           | -0.97                  |
| TATAPOWER         | best price of the day  | 54       | 5%                | +0.366                           | 3.40                   |
| TATAPOWER         | worst price of the day | 25       | 2%                | -0.408                           | -1.25                  |
| TATAPOWER         | neither                | 1000     | 93%               | +0.089                           | 3.27                   |
| JKCEMENT          | best price of the day  | 57       | 7%                | +0.459                           | 4.21                   |
| JKCEMENT          | worst price of the day | 49       | 6%                | -0.353                           | -4.01                  |
| JKCEMENT          | neither                | 696      | 87%               | +0.032                           | 1.25                   |
| RAIN              | best price of the day  | 25       | 7%                | +0.265                           | 1.22                   |
| RAIN              | worst price of the day | 12       | 3%                | -0.355                           | -2.92                  |
| RAIN              | neither                | 330      | 90%               | -0.135                           | -2.18                  |
| all five together | best price of the day  | 231      | 5%                | +0.406                           | 5.77                   |
| all five together | worst price of the day | 169      | 4%                | -0.314                           | -3.53                  |
| all five together | neither                | 3814     | 91%               | -0.001                           | -0.08                  |

What this table says: on the 91% of trades whose exit open was neither the day's high nor its low the five made -0.001% a trade; almost all
of their small profit comes from the 5% whose exit open was the day's best price (+0.406% a trade), a single auction print that never traded
again that day, the pattern stage one found in freeze A's profits.

## Days that opened exactly at yesterday's close

One row is one frozen rule's holdout trades, counting the nights on which eod2's open sat exactly on the official close before it.

- stock: the frozen name, or the five pooled.
- trades whose signal day opened flat: the stock's gap was exactly 0, so the residual gap is just minus beta times NIFTY's gap and the rule bets against NIFTY's gap.
- profit per trade on those, %: the average of those trades after cost.
- trades whose exit open equalled the entry close: trades that moved nothing overnight and so lost the cost.

| stock             | trades whose signal day opened flat   | profit per trade on those, %   | trades whose exit open equalled the entry close   |
|:------------------|:--------------------------------------|:-------------------------------|:--------------------------------------------------|
| CHOLAFIN          | 76 of 1079 (7%)                       | -0.034                         | 76 of 1079 (7%)                                   |
| BALKRISIND        | 70 of 887 (8%)                        | -0.137                         | 69 of 887 (8%)                                    |
| TATAPOWER         | 127 of 1079 (12%)                     | -0.010                         | 127 of 1079 (12%)                                 |
| JKCEMENT          | 87 of 802 (11%)                       | +0.046                         | 86 of 802 (11%)                                   |
| RAIN              | 25 of 367 (7%)                        | -0.108                         | 25 of 367 (7%)                                    |
| all five together | 385 of 4214 (9%)                      | -0.031                         | 383 of 4214 (9%)                                  |

What this table says: flat opens are part of the rule as frozen; across the 165 the middle stock opened exactly at the previous close on 5%
of days in 2015-2021 and 9% in 2023-2026, so they matter more in the later years.

Worth noticing: nothing on disk can say whether the rise is NSE's auction (for example coarser price steps) or eod2's file; either way the
grade reads the prices as the rule was frozen on them.

## The placebo by liquidity

One row is a third of the 165 stocks, ranked by how much their futures traded on 2021-12-31, the measure stage one used, known before the
holdout.

- third of the 165: least traded, middle, or most traded third.
- stocks: how many stocks, a count.
- futures traded on 2021-12-31, Rs crore: the range of that day's futures turnover in the third.
- median profit per trade after cost, %: the middle stock's average holdout trade.
- stocks that made money after cost: stocks whose average trade was above 0.
- stocks with luck-wobble above 2.9: stocks that would clear the pass bar's t-stat.
- frozen names in it: which of the five fall in that third.

| third of the 165   | stocks   | futures traded on 2021-12-31, Rs crore   | median profit per trade after cost, %   | stocks that made money after cost   | stocks with luck-wobble above 2.9   | frozen names in it                   |
|:-------------------|:---------|:-----------------------------------------|:----------------------------------------|:------------------------------------|:------------------------------------|:-------------------------------------|
| least traded third | 55       | 12 to 94                                 | -0.012                                  | 22 of 55 (40%)                      | 1 of 55 (2%)                        | CHOLAFIN, BALKRISIND, JKCEMENT, RAIN |
| middle third       | 55       | 94 to 216                                | +0.008                                  | 33 of 55 (60%)                      | 0 of 55 (0%)                        | none                                 |
| most traded third  | 55       | 216 to 1,596                             | -0.004                                  | 24 of 55 (44%)                      | 2 of 55 (4%)                        | TATAPOWER                            |

What this table says: there is no slope by liquidity: the middle stock makes -0.012%, +0.008% and -0.004% a trade in the least, middle and
most traded thirds, all within a few hundredths of a percent of zero after cost.

## Sizing on the test capital

One row is a position size on the test capital for all five rules (CHOLAFIN, BALKRISIND, TATAPOWER, JKCEMENT, RAIN) run together, the same number
of lots of each, at the 2021-12-31 contract values.

- size: risk-managed keeps the worst losing run at or under 20% of capital; all-in is the most margin allows.
- lots of each rule: how many futures lots of every rule in the book.
- margin needed, Rs: 13% of the contract values held at once, an assumption, not a SPAN run.
- profit per month, Rs: the book's holdout total divided by its months.
- worst losing run, Rs: the deepest fall of the book's running total, day by day.
- worst losing run, % of capital: the same as a share of the test capital.

| size         | lots of each rule   | margin needed, Rs   | profit per month, Rs   | worst losing run, Rs   | worst losing run, % of capital   |
|:-------------|:--------------------|:--------------------|:-----------------------|:-----------------------|:---------------------------------|
| risk-managed | 1                   | 494,247             | +21,100                | -456,598               | 46                               |
| all-in       | 2                   | 988,494             | +42,200                | -913,195               | 91                               |

What this table says: at the risk-managed size of 1 lot each the book makes Rs +21,100 a month and its worst run was Rs 456,598; all-in at 2
lots the same run costs Rs 913,195. Even one lot of each breaks the 20% limit, so the risk-managed row is shown at one lot.

On margin, all five can be carried at once with one lot each. TATAPOWER's 2021 lot is worth about 2.5 times the others', so in an equal-lot
book it carries the most weight. Today's lots and 2026 contract values were not read (no download); single-stock margins are set per stock
and are likely above 13%.

## How many bets, and the Sharpe law

One row is one input or output of the Sharpe law (return over its wobble, a year, grows with the square root of the number of independent
bets), for the five rules together.

- measure: what is measured.
- TRAIN, in-sample (frozen file): 2010-2021, from the frozen file; flattering.
- holdout: 2022-2026, unhedged as registered.
- holdout, NIFTY-hedged: the same with the NIFTY hedge.

| measure                                          | TRAIN, in-sample (frozen file)   | holdout   | holdout, NIFTY-hedged   |
|:-------------------------------------------------|:---------------------------------|:----------|:------------------------|
| bets a year, all five                            | 1,236.7                          | 1,238.0   | 1,238.0                 |
| edge per bet after cost, %                       | +0.1061                          | +0.0087   | -0.0457                 |
| spread per bet, %                                | 1.3279                           | 0.8685    | 0.6482                  |
| Sharpe the law promises if bets were independent | 2.81                             | 0.35      | -2.48                   |
| realised Sharpe of the equal-weight book         | 2.67                             | 0.27      | -2.07                   |
| average correlation of two rules' daily results  | 0.027                            | 0.077     | 0.030                   |
| share of trading days with two or more bets      | 1.000                            | 1.000     | 1.000                   |

What this table says: the five produced about 1,238 bets a year, as in TRAIN, but the edge per bet fell from +0.1061% to +0.0087%, so the
law's Sharpe fell from 2.81 to 0.35 and the book realised 0.27.

## Break-even spread

One row is one frozen rule: the widest bid-ask spread its holdout profit could pay, half on the way in and half on the way out, before it
stops making money after cost.

- stock: the frozen name.
- break-even spread, % of the price: the holdout profit per trade after cost, the spread it could absorb.
- average entry price in the holdout, Rs: the average official close the rule entered at.
- break-even spread, Rs per share: the same spread in rupees per share at that price.
- TRAIN break-even spread, % (in-sample): what TRAIN promised, for comparison.

| stock      | break-even spread, % of the price   | average entry price in the holdout, Rs   | break-even spread, Rs per share   | TRAIN break-even spread, % (in-sample)   |
|:-----------|:------------------------------------|:-----------------------------------------|:----------------------------------|:-----------------------------------------|
| CHOLAFIN   | none: loses before any spread       | 1,177.15                                 | none                              | +0.177                                   |
| BALKRISIND | none: loses before any spread       | 2,437.94                                 | none                              | +0.074                                   |
| TATAPOWER  | +0.091                              | 322.61                                   | 0.29                              | +0.061                                   |
| JKCEMENT   | +0.039                              | 3,479.35                                 | 1.35                              | +0.097                                   |
| RAIN       | none: loses before any spread       | 175.83                                   | none                              | +0.123                                   |

What this table says: 2 of the five could pay some spread (TATAPOWER, JKCEMENT); the gap between the averaged close and the last trade,
which the live check file measures, eats into the same room.

## Options comparison (modelled, never the grade)

The same signal with a bought at-the-money option instead of futures: a call for a long, a put for a short, bought at the close and sold at
the next open. No single-stock option prices are on disk, so each is priced by Black-Scholes at the stock's last-20-day realised volatility,
the first monthly expiry after the exit, and an ASSUMED bid-ask spread of 3% of the premium on top of the discount broker's charges.

One row is one frozen rule traded with a bought option instead of futures, every holdout signal, after costs and the assumed spread; a lot
is the 2021-12-31 lot scaled to its 2021-12-31 contract value.

- stock: the frozen name.
- trades: holdout trades with a volatility estimate, a count.
- trades that made money after cost: trades above 0 after cost, of all.
- profit per trade after cost, % of premium: the average trade as a share of the premium paid.
- profit per trade, Rs per lot: the same in rupees for one lot at the 2021-12-31 contract value.
- luck-wobble (t-stat): the average divided by how much luck alone moves it.
- premium paid, % of the stock price: the average at-the-money premium as a share of the share price.
- break-even option spread, % of premium: the widest full spread at which the option version breaks even.

| stock      | trades   | trades that made money after cost   | profit per trade after cost, % of premium   | profit per trade, Rs per lot   | luck-wobble (t-stat)   | premium paid, % of the stock price   | break-even option spread, % of premium   |
|:-----------|:---------|:------------------------------------|:--------------------------------------------|:-------------------------------|:-----------------------|:-------------------------------------|:-----------------------------------------|
| CHOLAFIN   | 1079     | 258 of 1079 (24%)                   | -9.04                                       | -1,266                         | -14.41                 | 2.68                                 | none                                     |
| BALKRISIND | 887      | 206 of 887 (23%)                    | -7.32                                       | -702                           | -8.53                  | 2.35                                 | none                                     |
| TATAPOWER  | 1079     | 321 of 1079 (30%)                   | -5.55                                       | -1,538                         | -6.75                  | 2.39                                 | none                                     |
| JKCEMENT   | 802      | 231 of 802 (29%)                    | -6.91                                       | -780                           | -9.95                  | 2.33                                 | none                                     |
| RAIN       | 367      | 97 of 367 (26%)                     | -9.84                                       | -1,734                         | -9.73                  | 3.29                                 | none                                     |

What this table says: a bought option pays a night of time decay on every trade and captures only about half of the move, so the option
version is worse than futures; it is shown for comparison only.

## Survivorship: who left F&O during the holdout

One row is one survivorship fact about the per-date F&O symbol file and the 165 stocks.

- what was checked: the fact.
- count: how many, a count or a share.

| what was checked                                                  | count             |
|:------------------------------------------------------------------|:------------------|
| holdout trading days (NIFTY's calendar, 2022-01-03 to 2026-05-15) | 1,082             |
| of those, days with rows in the per-date F&O file                 | 952 of 1082 (88%) |
| days with no rows (pre-expiry days, 2022-01-05 to 2024-06-19)     | 130               |
| stocks of the 165 listed on the first entry day, 2021-12-31       | 165 of 165 (100%) |
| stocks that left the F&O list during the holdout and stopped      | 48 of 165 (29%)   |
| of those, listed again later (reported, not traded)               | 3                 |
| stocks whose eod2 prices end before 2026-05-15                    | 2                 |
| trades kept from a stock's last listed day to its exit            | 50                |

What this table says: three of the five left the F&O list during the holdout and took no trade after it (RAIN from 2023-06-30; JKCEMENT from
2025-03-28; BALKRISIND from 2025-08-01), which is why they have fewer trades; CHOLAFIN, TATAPOWER stayed listed throughout.

Worth noticing: the file covers 2019-02-01 to 2026-09-30 on 1,616 dates; a stock absent on a day with no rows at all is not counted as
leaving.

Of the 50 trades kept between a stock's last listed day and its exit, 48 (in 48 stocks) were entered on or after that stock's final monthly
expiry, when no next-month contract existed to hold overnight, so a futures trader could not have placed them; the literal rule keeps them.
Among the five: BALKRISIND 1, JKCEMENT 1, RAIN 1.

## The exit price: the cash auction, not the futures open

Source: Web - https://upstox.com/announcements/updates/nse-s-pre-open-session-for-futures-live-from-8-december/ and
https://www.angelone.in/news/market-updates/nse-begins-new-f-o-pre-open-trading-window-today-8-december-2025 (web-sourced, validate before
quoting; NSE's own page did not load).

They say NSE began a pre-open call auction for futures on 8 December 2025: current-month stock and index futures (next-month in the last
five trading days before expiry), orders 09:00 to a random close at 09:07-09:08, matching to 09:12; options are excluded, and so are futures
of a stock with a corporate action that day.

They cite NSE circular NSE/FAOP/71092 of 3 November 2025, under SEBI's circular of 29 May 2025. So for 2022 to early December 2025 a stock
future had no auction: its open was the first continuous trade at 09:15.

This holdout prices every exit at eod2's open, the cash market's auction price, and every entry at the cash official close: cash prices
stand in for the futures over the night. The futures open can differ from the cash auction by the basis and by the noise of the first
trades, so a futures trader's exit would not be this price.

## Live check: the close, the last trade and the next open

results/stock_close_log_c.csv is ready, header only, for CHOLAFIN, BALKRISIND, TATAPOWER, JKCEMENT and RAIN over about ten sessions;
BALKRISIND, JKCEMENT and RAIN no longer have futures, so their rows measure the cash close only.

How to fill it in. Each session, write one row per name with the date, the price at 15:25 and the last trade at about 15:29. After 15:30
your broker's quote screen shows both the last trade and NSE's official close, so copy the official close beside them. Next morning, in the
pre-open session from 09:00 to 09:08, note the indicative open near 09:07, then the official open once it is set, and put anything odd in
the note column.

## Forward ledger

25c_stock_forward.py runs freeze C's five rules on every trade entered after the holdout, from the 2026-05-15 close on, and writes one row
per trade to results/stock_forward_ledger_c.csv. It checks freeze C's hash first, never pulls eod2 or downloads anything, and says how far
the files on disk reach.

How far the files on disk reach: eod2 was last updated 2026-09-25, so the ledger's last exit is 2026-09-25. NIFTY's frozen file, data/NIFTY
50_day.csv, ends 2026-05-19; NIFTY values after that come from data/NIFTY 50_yahoo_daily.csv (first used by the trade entered 2026-05-19),
which matched the frozen file to 0.01 points on every shared day since 2022; each row names its source.

One row is one frozen name's forward trades so far, from results/stock_forward_ledger_c.csv.

- stock: the frozen name.
- trades in the ledger: forward trades recorded, a count.
- first entry: the first entry day in the ledger.
- last exit: the last exit day in the ledger.
- profit after cost so far, Rs per lot: the trades added up, one lot at the 2021-12-31 contract value.

| stock     | trades in the ledger   | first entry   | last exit   | profit after cost so far, Rs per lot   |
|:----------|:-----------------------|:--------------|:------------|:---------------------------------------|
| CHOLAFIN  | 92                     | 2026-05-15    | 2026-09-25  | +35,017                                |
| TATAPOWER | 92                     | 2026-05-15    | 2026-09-25  | +56,190                                |

What this table says: 184 forward trades are in the ledger so far, from the two names still in F&O; BALKRISIND, JKCEMENT and RAIN left the
list during the holdout and take none. It is a record to read as it grows, not yet a test.

Command, once a week, after the freeze-A agent's pull has refreshed data/eod2_data (this script never pulls): .venv/bin/python
25c_stock_forward.py --save. Running it twice changes nothing, and a recorded row is never rewritten.

## The registered rows, printed as written

Rows 23, 58 and 59 of research/roadmap.md as they stood before the holdout was read. The copies held in 23b_stock_holdout.py match the
roadmap word for word.

```
| 23 | STOCK PERSONALITY SCREEN, part 4: holdout (GATE AMENDED 2026-10-01 before any data was read) | run ONLY the frozen rules;
the script refuses to run unless results/22_frozen_rules.json's hash matches; a name stops trading on the date its futures stop,
from the per-date symbol list, with no look-ahead about which names those are | eod2_data;
data/options/fo_stock_symbols_by_date.csv for survivorship | HOLDOUT 2022-01-01 to 2026-05-15 | the rule's own instrument from
costs.py: stock futures 0.0568%, cash intraday 0.0352%; an options column with a stated spread assumption as comparison only |
net profit after cost above zero with t above 2.6, the Bonferroni bar for five rules, at least 50 trades, and positive at the
risk-managed size on the test capital; the one-sided binomial on hit rate reported as secondary. AMENDED from 'edge of 8 points',
which was borrowed from the index band tests; a realistic single-stock daily edge is 1 to 4 points and could never clear 8 | not
run | PROPOSED |

| 58 | STOCK SCREEN, FREEZE B: the corrected gap-fill null (AMENDMENT registered 2026-10-01 after TRAIN exposed the defect,
before any holdout was read) | re-run row 21 with the gap-fill null replaced by one that keeps each day's own range and
randomises only its direction; everything else unchanged; take the top five by composite and attach rules by row 22's fixed
table; hash and timestamp to results/22b_frozen_rules.json | row 20's TRAIN arrays only, hard-clipped at 2021-12-31; the agent
may not read anything row 23 writes | TRAIN only; graded by stage 2b on the same holdout as freeze A | as row 23 | as row 23,
but with THREE freezes and up to fifteen rules on one holdout the family bar for any claimed pass is t above about 2.9, not 2.6 |
9 of 165 stocks clear the corrected null's bar (DABUR, GODREJCP, GSPL, MARICO, OBEROIRLTY, PIIND, TATAMOTORS, TORNTPHARM,
TRENT); the top five are freeze A's five with identical rules, only GODREJCP and OBEROIRLTY swapping ranks 3 and 4. SHA-256
b94c1bfe3482b2a822c2dc76ba7969a16f542e9f21c49030f43f8aea0a2c710f, frozen 2026-10-01T03:09:53+05:30 (results/58_refreeze.md) |
FROZEN (2026-10-01): identical to freeze A, so its holdout is row 23's; the family for any claimed pass is 10 distinct rules |

| 59 | STOCK SCREEN, FREEZE C: the residual-gap trend (AMENDMENT registered 2026-10-01 from row 21's TRAIN results, before any
holdout was read) | the five stocks whose residual gap, their own overnight move with beta times NIFTY's removed, has the
largest positive lag-1 autocorrelation beyond its null bar on BOTH close-to-close and open-to-open definitions where applicable;
rule from row 22's fixed table: at the close go in the direction of today's residual gap, exit at the next open, stock futures,
unhedged as primary and NIFTY-hedged as a second column; hash and timestamp to results/22c_frozen_rules.json | as row 58 | as
row 58 | stock futures from costs.py | as row 58 | 23 stocks' residual gap repeats the next night beyond the bar of 3.36
(trend), none reverses; the five: CHOLAFIN (z 8.50), BALKRISIND (6.17), TATAPOWER (5.18), JKCEMENT (5.16), RAIN (beat INDHOTEL
for fifth by 0.006). TRAIN, the years that chose them: +0.061% to +0.177% a trade after cost, t 3.0 to 7.1; CHOLAFIN, BALKRISIND
and JKCEMENT earned mostly in 2010-2014. The residual gap has no open-to-open version, so the rule's entry at NSE's official
close, a 30-minute average, is exposed to the averaging artefact. SHA-256
1988d790b41c5f75d590ec14848689937d5b326560ec85c657e4f2e46b41a455, frozen 2026-10-01T03:09:53+05:30 | FROZEN (2026-10-01);
holdout running as stage 2b (results/23b_stock_holdout.md) with a placebo on all 165 stocks and a split by whether the session
continued the gap, bar t above 2.9 |
```

## What was fixed before the holdout was read

These checks were written into the header of 23b_stock_holdout.py before any holdout number existed, and each run writes them into this file
before it loads the holdout. They are printed here as written.

```
THE RULE OF THIS STEP (fixed in this header before the holdout was loaded; printed in the report as written)
    order      (1) verify freeze C and freeze B with 22_freeze_rules.verify, loaded through importlib, and stop unless
               each stored hash is the registered one (C 1988d790..., B b94c1bfe...); freeze A is verified too, for
               the B-equals-A check (the two files' rules compared with rank ignored). (2) rebuild row 20's TRAIN panel
               (20_stock_screen.build_panel, still clipped at 2021-12-31) and reproduce freeze C's TRAIN numbers with
               this script's own trade function; stop if they differ. (3) with --save, write the report's first
               version, holding this block, to results/23b_stock_holdout.md. Only then is the date clip lifted.
    holdout    a trade is labelled by the day it exits, as 22_freeze_rules.rule_trades labels TRAIN trades. The
               holdout is every trade that exits at an official open from 2022-01-03 to 2026-05-15: the first enters
               at the 2021-12-31 close (TRAIN's last trade exited at the 2021-12-31 open), the last enters at the
               2026-05-14 close. The trade entered at the 2026-05-15 close is the forward ledger's first.
    data       a second copy of 20_stock_screen.py is loaded with its clip CUT moved to 2026-05-15 and its start kept
               at 2010-01-01, and its own load_nifty and load_stock build the holdout: the same hygiene (zero-volume,
               non-positive and out-of-range days blanked; stock-years with a median close below Rs 10 blanked),
               NIFTY 50's trading days from data/NIFTY 50_day.csv as the calendar, no carry-forward. The 2010-2021
               part of every array must equal the TRAIN panel's exactly, which shows the lifted loader is the same
               loader. The unclipped build_panel is never called, no beta is re-estimated, and the 1,500-day minimum
               (a TRAIN rule) is not applied.
    split check  row 20's check (a close-to-close, open-to-open or gap move above +100% or below -50%) on the
               holdout days. For the placebo a flagged day's gap is blanked: no trade exits at that open and no
               signal is read that day. For a frozen name the grade keeps the rule as frozen (it has no such filter)
               and the report shows the result without the flagged day beside it.
    rule       freeze C exactly: signal = sign of today's residual gap ln(O_t / C_t-1) - beta x NIFTY's
               ln(O_t / C_t-1), beta the frozen 6-decimal value; at today's official close go WITH the signal; exit at
               the next official open; no trade at exactly 0 or when a price the rule needs is missing. eod2's cash
               prices stand in for the futures. Cost: costs.futures_round_trip on each trade's contract value (the
               frozen 2021-12-31 lot times the entry price; at the discount broker the charge is proportional, 0.0568%). Hedged
               second column: minus beta x NIFTY's close-to-open return over the same night, paying futures cost on
               1 + beta.
    survivorship  data/options/fo_stock_symbols_by_date.csv (date, symbol). Only dates present in the file count
               (the pre-expiry days from 2019-02-13 to 2024-06-19 have no rows, so absence there means nothing) and
               the last known status is carried forward. A stock is matched by every symbol of its ISIN's history in
               eod2's isin_symbol_map.json within 30 days of that symbol's dates, so a rename is not an exit. It takes
               no new trade from the first present date it is absent, or after its eod2 data ends, whichever is
               first, and does not come back (a later re-entry is reported, not traded). The trade entered at the
               close of its last listed date is kept, because that day the file still lists it; how many such trades
               there are is reported.
    grade      per rule: trades, trades that made money after cost, profit per trade after cost (% of the position,
               Rs per lot at the frozen 2021-12-31 contract value, Rs per Rs 1 lakh), t = mean / standard deviation x
               sqrt(trades), total, worst losing run (mclib.worst_run_rs, trade order), and, as a secondary figure
               only, the one-sided binomial chance of at least that many winners if each trade were a coin toss.
               PASS = profit per trade above 0, AND t above 2.9 (registered in rows 58 and 59 for three freezes and up
               to fifteen rules), AND at least 50 trades, AND positive at the risk-managed size on the test capital (one
               lot's worst losing run must fit within 20% of capital). With 10 distinct rules the exact Bonferroni bar
               would be 2.81 (two-sided 5%); a rule with t above 2.81 but not above 2.9 is flagged 'passes only on the
               looser count' and is not a pass.
    PLACEBO    the identical rule on all 165 stocks stage one kept, over the same holdout, each with its own beta
               fitted on TRAIN by the same code and window (20_stock_screen.gap_beta, every 2010-2021 day, rounded to
               6 decimals as frozen). Reported: each frozen name's rank of 165; how many of the 165 make money after
               cost and how many have t above 2.9, beside the counts expected if no stock had any edge before cost;
               the share of 100,000 random fives drawn from the 165 (numpy default_rng(23)) whose average profit per
               trade is at least the frozen five's. The selection added something only if fewer than 5% of random
               fives do as well. If more than half of the 165 make money after cost, the rule is a pattern of NSE's
               official close and open, not a stock personality.
    DRIFT SPLIT  every result split by today's session, the official open to the official close: 'continued' when
               ln(C_t / O_t) has the residual gap's sign, 'went against' when it has the opposite sign, 'flat' when it
               is 0. The profit sits on drift days, and the averaged close is the prime suspect, if the five together
               make money while their trades on 'went against' days make nothing after cost (average at or below 0);
               for the placebo, if the median stock makes nothing on 'went against' days while it makes money overall.
    EXIT OPEN  split by whether the exit open was the next day's best price for the position (exactly the day's
               high for a long, its low for a short, in eod2's prices), its worst (the low for a long, the high for a
               short), or neither.
    LIQUIDITY  the 165 in thirds by their futures' traded value on 2021-12-31 (data/fo_stocks_2021-12-31.csv, split
               as stage one split them): median profit per trade, how many make money, how many have t above 2.9.
    sizing     the test capital. The book = the rules that pass, or all five if none passes, run together with the same
               whole number of lots of each at the frozen 2021-12-31 contract values. Risk-managed = the most lots per
               rule whose combined daily book keeps its worst losing run at or under 20% of capital (if even one lot
               breaks it, shown at one lot and said so); all-in = the most lots per rule whose margin, 13% of contract
               value (mclib.MARGIN_PCT), fits in the test capital. Profit per month = the book's holdout total / months in
               the holdout.
    Sharpe law  58_refreeze.together on the holdout's daily after-cost returns: bets a year, edge and spread per
               bet, the law's Sharpe if the bets were independent, the equal-weight book's realised Sharpe; beside
               the frozen TRAIN figures (2.81 and 2.67, in-sample).
    break-even spread  the widest bid-ask spread, paid half on the way in and half on the way out, at which a rule
               still makes money after cost = its holdout profit per trade after cost, in % and in Rs per share at
               the holdout's average entry price; none when that profit is not above 0.
    options column (a comparison, never the grade)  a bought at-the-money option in the rule's direction (a call for
               a long, a put for a short), strike = the entry close, bought at the close and sold at the next open,
               priced by Black-Scholes (29_structures.bs): volatility = the stock's realised close-to-close volatility
               over the last 20 days (at least 15 valid), the same at entry and exit; rate 6.5%, no dividend; the
               contract = the first monthly expiry after the exit day (29_structures.monthly_expiries). Cost =
               costs.option_round_trip on the premiums PLUS an ASSUMED bid-ask spread of 3% of the premium, half paid
               on the buy and half on the sell; single-stock option spreads are unmeasured and wide.
    live check  results/stock_close_log_c.csv, header only, for the owner to fill by hand.
```

## TRAIN reproduced before the holdout was read

One row is one frozen rule on TRAIN (2010-2021, in-sample), as the frozen file holds it and as this script's own trade function computes it,
before the clip was lifted.

- stock: the frozen name.
- trades, frozen / here: trades in TRAIN, in the frozen file and here, a count.
- profit per trade after cost, %, frozen / here: the average trade after the discount broker's futures cost, % of the position.
- luck-wobble, frozen / here: the t-stat: the average divided by how much luck alone moves it.
- NIFTY-hedged profit per trade, %, frozen / here: the same with beta times NIFTY sold against it, % of the position.
- same: whether every figure matches to the frozen file's last digit.

| stock      | trades, frozen / here   | profit per trade after cost, %, frozen / here   | luck-wobble, frozen / here   | NIFTY-hedged profit per trade, %, frozen / here   | same   |
|:-----------|:------------------------|:------------------------------------------------|:-----------------------------|:--------------------------------------------------|:-------|
| CHOLAFIN   | 2850 / 2850             | +0.1775 / +0.1775                               | 7.07 / 7.07                  | +0.1200 / +0.1200                                 | yes    |
| BALKRISIND | 2966 / 2966             | +0.0743 / +0.0743                               | 2.97 / 2.97                  | +0.0279 / +0.0279                                 | yes    |
| TATAPOWER  | 2964 / 2964             | +0.0606 / +0.0606                               | 3.42 / 3.42                  | -0.0231 / -0.0231                                 | yes    |
| JKCEMENT   | 2965 / 2965             | +0.0973 / +0.0973                               | 3.76 / 3.76                  | +0.0527 / +0.0527                                 | yes    |
| RAIN       | 2967 / 2967             | +0.1233 / +0.1233                               | 4.49 / 4.49                  | +0.0528 / +0.0528                                 | yes    |

What this table says: the trade function used on the holdout gives back every frozen TRAIN figure, so the holdout is graded with the code
that made the freeze.

eod2 on disk: git commit 316b3be7872d, meta.json lastUpdate 2026-09-25T00:00:00+05:30 (read only; this step never pulls).

First full run of this script, the moment it lifted the 2021 clip: 2026-10-02T04:12:53+05:30.

## Known limits

```
KNOWN LIMITS, stated up front
    The entry is NSE's official close, the volume-weighted average of 15:00-15:30, not a price anyone trades; a live
    order near 15:29 gets the last trade. The exit is the cash market's pre-open auction price; stock futures had no
    auction of their own before 8 December 2025 (web-sourced; see the report), so the futures open can differ. eod2
    leaves dividends and demergers unadjusted, so an ex-date night moves the cash price where the futures do not.
    The 2021-12-31 lot and contract value stand in for today's, which were not read (no download).
```

## The three things to take away

1. NO. 0 of freeze C's five rules passed the registered bar on 2022-2026. TATAPOWER came closest (t 3.38) and missed only the 20% limit, by
Rs 176 on its 2021 lot; hedged, the second futures cost leaves it almost nothing. At one lot each the five make Rs 21,100 a month on Rs 10
lakh, with a worst run of Rs 456,598, more than 20% of capital.

2. The placebo answers the owner's question: the same rule makes money after cost on 79 of 165 stocks, and a random five matches the frozen
five 71% of the time, so picking by TRAIN personality added nothing. What little the five make sits on days the session continued the gap
and on exits that printed at the day's extreme: NSE's official prices, not a personality.

3. Every price here is a cash official close or auction open, not a futures fill; the live check file measures how far the official close
sits from the last trade, and the forward ledger keeps the rule honest from here: .venv/bin/python 25c_stock_forward.py --save
