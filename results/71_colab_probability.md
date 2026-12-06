Does trading the Colab machine's probabilities make money after option cost on 2020-2026, against random minutes? NO.

Nothing is worth trading: the best cell (0.10% at 70%) loses about Rs 520 a month on the test capital at the risk-managed size of 18 lots of 75, with a worst losing run of Rs 191,509 (19% of capital).

# Row 71 - the owner's Colab probability machine (cells 25 and 29) at every minute, on years it never saw

Terms are explained in plain words in GLOSSARY.md (project root). Each term is also explained in a few words the first time it appears
below.

The owner's machine was rebuilt exactly (cells 25 and 29 reproduce number for number) and asked at every minute 09:20-14:25 of 2020-2026,
matching only earlier days. When it said 60% or more for a 0.10% move, it bought the at-the-money option: 3,291 trades on real prices. The
target came first 47.8% of the time, not the 62.5% it claimed, and each trade lost Rs 65 after cost.

That is no better than buying at random minutes of the same days and half-hours (Rs -60). Two things sink it. The matched samples are small,
a median of 45 past trades, so a 60% reading could truly be anywhere from about 45% to 73% (its 95% range); picking the minutes where luck
ran high picks readings that do not repeat. And a bought option already loses Rs 53 to Rs 72 a lot at a random minute, so it must win
clearly more than half the trades that reach a level just to break even.

For using the tool live: its percentages run high. On TEST (2020-2026, years the matching never saw), minutes where it said 60-70% for 0.10%
came true 46.2% of the time, and 70-80% came true 53.2%. The improved cell prints each reading with its 95% range and its break-even share.
On this evidence a reading is not a reason to buy an option.

## The rule, registered before any matched probability was computed

Row 71 of research/roadmap.md as written, then this file's expansion of it, fixed in the script's header before the first match was
computed.

```
| 71 | THE OWNER'S COLAB PROBABILITY MACHINE, cells 25 and 29 of colab/notebook1_research_nifty50.txt, at every minute
(registered 2026-10-02 at the owner's request, before any matched probability was computed) | FEATURES per minute
exactly as cell 25 builds them, without look-ahead: the close, the high so far and the low so far as % of the previous
day's last close, the minutes the high and the low so far were first reached, which came first, and India VIX (cell
25's backward fill of VIX is replaced by a forward fill only). For every minute from 09:20 to 14:25 of each day, cell
29's matching with ITS DEFAULT tolerances (time +-30 minutes, current +-0.10%, high and low so far +-0.15% each, their
minutes +-60, VIX +-25%, order 'Any') against all minutes of ALL DAYS BEFORE that day (from 2015-01-09), with cell
29's one-trade-per-15-minutes selection per day; for each of three 1:1 sizes, 0.10%, 0.20% and 0.30% of the index
(target = stop), in both directions, the matched share of past trades that hit the target before the stop within 50
minutes (cell 29's live setting; a bar touching both counts as the stop; capped at 15:15). TRADE when that share is at
least a threshold with at least 30 matched past trades, on the side with the higher share: buy the at-the-money call
(up) or put (down) at that minute's close, sell at the close of the minute the index reaches the target or stop, or at
50 minutes or 15:15; at most one open trade at a time. Two thresholds, 60% and 70%: six graded cells. NULL: the same
number of trades at random minutes of the same TEST days, in the same 30-minute time-of-day buckets, same direction
and size, 1,000 draws | data/NIFTY 50_minute.csv (to 2026-05-14) for features and the index's target and stop; India
VIX minute data from the Kaggle source cell 1 used if it can be downloaded, else the previous day's India VIX close
from data/INDIA VIX_yahoo_daily.csv (stated); option prices from the Kaggle chains (2020-01 to 2024-10) and the Dhan
file (2025-01 to 2026-05-14); 2024-11 and 2024-12 graded on the index only, labelled | TRAIN 2015-01 to 2019-12 is
only the first part of the matching pool, nothing is tuned on it; TEST 2020-01-01 to 2026-05-14 decides |
costs.option_round_trip on the leg plus costs.option_half_spread at the entry and exit minutes (the measured spread),
one lot of 75 | for at least one of the six cells: at least 100 trades, profit per trade after cost above zero with a
luck-wobble above 2.64 (Bonferroni for six) computed on DAILY sums, AND average profit above the random-minute null's
95th percentile | not run | PROPOSED |

THE MEASUREMENTS (expand row 71; fixed in this header before any matched probability was computed; printed as written)
    features   cell 25 exactly, rebuilt with cumulative operations: for every bar of every day in data/NIFTY 50_minute.csv
               (cell 25 keeps them all: no time filter, no minimum day length), the close, the high so far and the low so
               far as % of the previous trading day's LAST MINUTE close in this file (the file's first day uses its own
               first close, cell 25's fallback); the minute (09:15 = 0) at which the high so far and the low so far were
               FIRST reached (a later bar that only equals the high does not move it); which came first ('same' when one
               bar holds both). Checked against cell 25's own code, run from the notebook text, on six days.
    vix        India VIX one-minute closes from the Kaggle dataset cell 1 unzips (debashis74017/nifty-50-minute-data,
               version 18, file INDIA VIX_minute.csv, downloaded 2026-10-02 to data/), joined at the same minute stamp as
               cell 25 joins it, then forward-filled only (row 71): a minute with no VIX bar carries the last earlier one.
    pool       for a TEST minute on day D: every minute of every day before D in the file, from 2015-01-09.
    tolerances cell 29's defaults with cell 29's own inequalities: minute within +-30 of the query's; current % within
               +-0.10 (|difference| <= 0.10); high so far and low so far within +-0.15 each; the minutes of the high and
               of the low within +-60 each (inclusive); VIX from 0.75 to 1.25 times the query's (inclusive); order 'Any'.
    selection  cell 29's one-trade-per-15-minutes rule: on each past day the matched minutes in time order, the first kept,
               then the first at least 15 minutes after the last kept, and so on. "Matched past trades" = the kept minutes.
    outcome    entry at the kept minute's close; levels close x (1 + size/100) and close x (1 - size/100), as cell 29
               computes them; the bars of the same day after the entry minute, up to 50 minutes on and never past the
               15:15 bar; the first bar touching a level decides; a bar touching both is the stop; no touch = neither,
               which stays in the count (cell 29's denominator).
    share      for each size and direction: target-first matched trades / all matched past trades.
    trade      at a TEST minute 09:20-14:25 with at least 30 matched past trades, when the higher of the two shares is at
               least the threshold (compared in whole numbers: 10 x target-first >= 6 x matched for 60%, 7 x for 70%),
               buy the at-the-money call (up) or put (down) at that minute's close; exit at the close of the first bar
               touching a level, else at the close of the bar 50 minutes on (the day's last bar if the session ends
               first). One open trade at a time per cell: the next entry is at the earliest the minute after the exit
               minute. Six cells: three sizes x 60% and 70%.
    prices     traded minutes only, as 60_closing_dip.py reads them: the Kaggle chains (option_chain_loader.load_chain,
               2020-01-01 to 2024-10-31) and the Dhan file (dhan_loader.load_dhan, traded bars, 2025-01-01 to
               2026-05-14), the nearest weekly expiry only; both stamp a bar at the start of its minute, as the index does.
    strike     60_closing_dip.py's rule for one leg (nearest_leg): of the strikes within 100 points of the index close at
               the entry minute, the nearest whose leg traded in the entry minute AND in the exit minute; a tie goes to the
               lower strike. A trade with no such strike is left out of the money and counted. Choosing by a trade at the
               exit minute peeks one fact ahead; near the money the option trades in about 99.7% of minutes.
    cost       one lot of 75: the bought leg's bill as 56_real_minute_options.py writes it, costs.option_round_trip(75 x exit
               price, 75 x entry price) (STT on the closing sale), plus 75 x costs.option_half_spread at the entry minute and
               75 x the same at the exit minute (the measured spread, row 62), by days to expiry.
    to expiry  trading days after the day up to and including its contract's expiry (0 on expiry day), on the calendar of
               index, Kaggle and Dhan days (weekdays), as 60_closing_dip.py counts them.
    index only 2024-11-01 to 2024-12-31 has no option prices: those trades are shown on the index (target first or not),
               labelled, and are in no rupee figure. Any other TEST day without a chain file is counted the same way.
    null       for each priced trade of a cell, one random minute of the same day in the same clock half-hour (09:20-09:29,
               09:30-09:59, ..., 14:00-14:25) with a priced trade of the same size and direction, priced the same way,
               ignoring the machine and overlaps; the cell's average over those trades is one draw; 1,000 draws, seed 71.
    wobble     the luck-wobble: the average daily total / (its standard deviation / square root of the number of days), over
               TEST days with at least one priced trade in that cell.
    gate       PASS if at least one cell has at least 100 priced trades, a positive average profit per trade after cost, a
               luck-wobble on daily sums above 2.64 (Bonferroni for six tries), and an average above the null's 95th
               percentile.
    sizing     the test capital; a bought option needs only its premium: all-in = capital / (average entry premium x 75);
               risk-managed = the most lots whose worst losing run over TEST stays at or under 20% of capital
               (mclib.size_on_capital); rupees per month = the priced total / the priced calendar months.
    probability not graded: TRAIN (2015-01-09 to 2019-12-31) and TEST minutes 09:20-14:25 grouped by clock half-hour and
    table      three plain states: the gap (the day's first open above yesterday's last close, or not), the index at or
               above the day's first open or below it, and whether the high or the low so far came first ('same' left out
               and counted); thinned by cell 29's 15-minute rule within each day, half-hour and state; per size, the side
               with the higher TRAIN share, its TRAIN share and that side's TEST share, with counts and Wilson 95% ranges.
    calibration not graded: TEST minutes with at least 30 matched past trades, banded by the machine's higher share (50-60,
               60-70, 70-80, 80% and over): the share whose target came first, with a 95% range from 1,000 re-draws of
               whole days (neighbouring minutes share one move, so minutes are not independent).
    live tool  colab/cell29_improved.py: query_pattern's inputs, matching only days before today; prints the matched count,
               the share with a Wilson 95% range, the break-even share after option cost and time decay for the chosen
               size at the measured spread, and the expected rupees per lot, from this run's TEST real-price averages.
               It never places an order.
```

## 1. Rebuilding cells 25 and 29

VIX source: India VIX one-minute closes from the same Kaggle dataset cell 1 unzips (debashis74017/nifty-50-minute-data, version 18, INDIA
VIX_minute.csv, 45.6 MB, downloaded 2026-10-02). It has a bar at the same stamp as 99.96% of the index's minutes; the rest carry the last
earlier VIX.

The registered change, backward fill replaced by forward fill, moves nothing on this file: a backward fill after a forward fill only touches
minutes before the first VIX bar, and the VIX file starts on the same minute as the index file (2015-01-09 09:15). One day, 2019-07-02, has
no VIX bar at all and carries the previous day's last VIX.

One row is one check day: cell 25's own code, run from the notebook text, against this file's cumulative rebuild of the same day.

- day: the trading day checked
- minutes: how many one-minute bars the day has
- every column equal: whether every value of every column cell 29 reads (minute, current %, high and low so far %, their minutes, which came first, VIX, close) is exactly equal
- why chosen: a day picked for a special case; '-' means an ordinary day

| day        |   minutes |   every column equal |                  why chosen |
|:-----------|----------:|---------------------:|----------------------------:|
| 2015-01-12 |       375 |                  yes |                           - |
| 2019-07-02 |       375 |                  yes |                           - |
| 2020-03-23 |       375 |                  yes |                           - |
| 2024-06-04 |       375 |                  yes |                           - |
| 2026-05-14 |       375 |                  yes |                           - |
| 2018-08-27 |       375 |                  yes | an intraday tie at the high |

What this table says: the rebuild reproduces cell 25 exactly, number for number, on every check day.

Cell 29's own trade loop (its target-and-stop walk, with the bars after 15:15 removed) was run on 600 random minutes, three sizes and both
directions: 0 disagreements with the precomputed outcomes this file looks up.

One row is one sample TEST minute and one size: cell 29's query_pattern, run from the notebook text unchanged on every minute of the earlier
days, against this file's fast matching.

- minute: the TEST minute queried, with its own features as the inputs
- size: the 1:1 target and stop, % of the index
- matched (cell 29): matched past trades after the 15-minute rule, by the owner's code
- matched (this file): the same count by this file's method
- up target first (cell 29): matched trades where the level above was touched first, owner's code
- up target first (this file): the same, this file
- down target first (cell 29): matched trades where the level below was touched first, owner's code
- down target first (this file): the same, this file
- agree: all three counts equal

| minute           |   size |   matched (cell 29) |   matched (this file) |   up target first (cell 29) |   up target first (this file) |   down target first (cell 29) |   down target first (this file) |   agree |
|:-----------------|-------:|--------------------:|----------------------:|----------------------------:|------------------------------:|------------------------------:|--------------------------------:|--------:|
| 2020-12-02 09:35 |  0.10% |                 348 |                   348 |                         155 |                           155 |                           185 |                             185 |     yes |
| 2020-12-02 09:35 |  0.20% |                 348 |                   348 |                         110 |                           110 |                           135 |                             135 |     yes |
| 2020-12-02 09:35 |  0.30% |                 348 |                   348 |                          70 |                            70 |                            70 |                              70 |     yes |
| 2021-07-26 13:05 |  0.10% |                  44 |                    44 |                          19 |                            19 |                            19 |                              19 |     yes |
| 2021-07-26 13:05 |  0.20% |                  44 |                    44 |                           7 |                             7 |                             5 |                               5 |     yes |
| 2021-07-26 13:05 |  0.30% |                  44 |                    44 |                           3 |                             3 |                             2 |                               2 |     yes |
| 2022-11-10 10:20 |  0.10% |                 236 |                   236 |                          87 |                            87 |                           127 |                             127 |     yes |
| 2022-11-10 10:20 |  0.20% |                 236 |                   236 |                          43 |                            43 |                            76 |                              76 |     yes |
| 2022-11-10 10:20 |  0.30% |                 236 |                   236 |                          18 |                            18 |                            31 |                              31 |     yes |
| 2023-04-27 11:53 |  0.10% |                  70 |                    70 |                          16 |                            16 |                            31 |                              31 |     yes |
| 2023-04-27 11:53 |  0.20% |                  70 |                    70 |                           2 |                             2 |                             8 |                               8 |     yes |
| 2023-04-27 11:53 |  0.30% |                  70 |                    70 |                           0 |                             0 |                             5 |                               5 |     yes |
| 2024-01-08 13:21 |  0.10% |                  65 |                    65 |                          32 |                            32 |                            29 |                              29 |     yes |
| 2024-01-08 13:21 |  0.20% |                  65 |                    65 |                          17 |                            17 |                            14 |                              14 |     yes |
| 2024-01-08 13:21 |  0.30% |                  65 |                    65 |                           8 |                             8 |                             4 |                               4 |     yes |
| 2025-05-05 11:43 |  0.10% |                 108 |                   108 |                          39 |                            39 |                            56 |                              56 |     yes |
| 2025-05-05 11:43 |  0.20% |                 108 |                   108 |                           8 |                             8 |                            29 |                              29 |     yes |
| 2025-05-05 11:43 |  0.30% |                 108 |                   108 |                           4 |                             4 |                            19 |                              19 |     yes |
| 2026-05-08 10:15 |  0.10% |                 145 |                   145 |                          66 |                            66 |                            70 |                              70 |     yes |
| 2026-05-08 10:15 |  0.20% |                 145 |                   145 |                          38 |                            38 |                            49 |                              49 |     yes |
| 2026-05-08 10:15 |  0.30% |                 145 |                   145 |                          20 |                            20 |                            31 |                              31 |     yes |
| 2026-03-18 14:25 |  0.10% |                  43 |                    43 |                          23 |                            23 |                            17 |                              17 |     yes |
| 2026-03-18 14:25 |  0.20% |                  43 |                    43 |                          21 |                            21 |                            12 |                              12 |     yes |
| 2026-03-18 14:25 |  0.30% |                  43 |                    43 |                          13 |                            13 |                             5 |                               5 |     yes |
| 2024-03-19 11:18 |  0.10% |                  43 |                    43 |                          15 |                            15 |                            27 |                              27 |     yes |
| 2024-03-19 11:18 |  0.20% |                  43 |                    43 |                           7 |                             7 |                            13 |                              13 |     yes |
| 2024-03-19 11:18 |  0.30% |                  43 |                    43 |                           6 |                             6 |                             4 |                               4 |     yes |
| 2020-04-27 14:18 |  0.10% |                   0 |                     0 |                           0 |                             0 |                             0 |                               0 |     yes |
| 2020-04-27 14:18 |  0.20% |                   0 |                     0 |                           0 |                             0 |                             0 |                               0 |     yes |
| 2020-04-27 14:18 |  0.30% |                   0 |                     0 |                           0 |                             0 |                             0 |                               0 |     yes |

What this table says: every count agrees exactly, so the fast version is the owner's machine, only quicker.

Option prices: 469,364 of 481,298 TEST minutes fall on a day with a chain file (Kaggle 366,201, Dhan 103,163); the months without one are
2024-11, 2024-12. On those days 99.96% of minute, size and option records are priced, and 99.96% of them use the strike nearest the index.

An independent re-pricing of 12 random records, with plain lookups on the raw day files instead of this file's price grid, agreed on the
strike and on the after-cost rupees in 12 of 12.

How the matching was computed: each minute's features are divided by their tolerances, so cell 29's filter becomes a box of half-width 1
around the query, and a search tree (scipy's cKDTree) finds every earlier minute inside a box a hair wider. Cell 29's own inequalities then
re-check each one exactly (579,950,878 box candidates, 518,270,834 exact matches), and the 15-minute rule runs on all queries at once.

## 2. The six graded cells

A 1:1 trade puts its target and its stop the same distance from the entry: 0.10%, 0.20% or 0.30% of the index, about 24, 48 and 72 points at
24,000. The matched share is the machine's own number: of the matched past trades, the share whose target came first. It buys only when that
share is at least 60% (or 70%).

The tolerance is how far a past minute may differ from now and still count as a match. Cell 29 keeps trades that hit neither level within 50
minutes in its count, so a larger target needs a larger move in the same 50 minutes, and its share falls: the bigger cells trade rarely or
never.

One row is one graded cell: a target size and a threshold, traded one position at a time over 2020-01-01 to 2026-05-14.

- cell: the 1:1 size (target = stop, % of the index) and the share the machine must show to buy
- trades on TEST: trades the machine took, one open at a time
- priced on real options: trades with a real option price at entry and at exit; only these are in the money
- index only, 2024-11 and 2024-12: trades in the two months with no option file, judged on the index only
- dropped, no price: trades whose at-the-money option did not trade at the entry or exit minute
- bought as calls: share of trades that bought a call (the machine expected a rise); the rest bought puts
- machine's average share: the matched share the machine showed when it bought, averaged over trades
- target came first: how often the index then reached the target before the stop, on the priced trades

| cell         |   trades on TEST |   priced on real options |   index only, 2024-11 and 2024-12 |   dropped, no price |   bought as calls |   machine's average share |   target came first |
|:-------------|-----------------:|-------------------------:|----------------------------------:|--------------------:|------------------:|--------------------------:|--------------------:|
| 0.10% at 60% |            3,398 |                    3,291 |                               106 |                   1 |             43.2% |                     62.5% |               47.8% |
| 0.10% at 70% |              366 |                      355 |                                11 |                   0 |             42.9% |                     72.1% |               51.0% |
| 0.20% at 60% |              149 |                      142 |                                 7 |                   0 |             34.2% |                     62.0% |               39.4% |
| 0.20% at 70% |                6 |                        6 |                                 0 |                   0 |             33.3% |                     70.6% |               16.7% |
| 0.30% at 60% |                6 |                        5 |                                 1 |                   0 |             50.0% |                     61.8% |               60.0% |
| 0.30% at 70% |                0 |                        0 |                                 0 |                   0 |               n/a |                       n/a |                 n/a |

What this table says: the machine's stated shares did not come true: at 0.10% and 60% it claimed 62.5% on average and the target came first
47.8% of the time.

Worth noticing: the larger sizes hardly trade (0.20% at 60% 149, 0.20% at 70% 6, 0.30% at 60% 6, 0.30% at 70% 0 trades), because cell 29
counts trades that reached neither level in 50 minutes, which keeps a large target's share low.

The null is what the same number of trades earns at random minutes of the same days, in the same half-hours, same size and direction: luck's
version of the machine. The luck-wobble is the average in units of how far chance alone moves it; Bonferroni raises the bar from 2 to 2.64
because six cells were tried at once.

One row is one graded cell, in rupees for one lot of 75 after the discount broker charges and the measured spread.

- cell: the 1:1 size and the threshold
- profit per trade after cost, Rs: the average priced trade, after charges and the bid-ask spread
- luck-wobbles on daily sums: the average day's total, in units of how far luck alone moves that average (days with a trade); above 2.64 is the bar
- random minutes' average, Rs: the null: the same trades at random minutes, averaged over 1,000 draws
- random minutes' 95th percentile, Rs: the null's 95th percentile; the cell's average must beat it
- random draws at or above this cell: share of the 1,000 random draws that did as well as the machine
- passes: all four parts of the registered gate hold

| cell         |   profit per trade after cost, Rs |   luck-wobbles on daily sums |   random minutes' average, Rs |   random minutes' 95th percentile, Rs |   random draws at or above this cell |   passes |
|:-------------|----------------------------------:|-----------------------------:|------------------------------:|--------------------------------------:|-------------------------------------:|---------:|
| 0.10% at 60% |                               -65 |                        -4.85 |                           -60 |                                   -42 |                                65.8% |       no |
| 0.10% at 70% |                                -6 |                        -0.15 |                           -40 |                                   +11 |                                14.0% |       no |
| 0.20% at 60% |                               -49 |                        -0.42 |                           +86 |                                  +228 |                                95.1% |       no |
| 0.20% at 70% |                              -849 |                        -1.58 |                          -533 |                                  +125 |                                78.8% |       no |
| 0.30% at 60% |                            +1,014 |                        +0.76 |                          -397 |                                  +663 |                                 0.2% |       no |
| 0.30% at 70% |                               n/a |                          n/a |                           n/a |                                   n/a |                                  n/a |       no |

What this table says: no cell passes; the main cell, 0.10% at 60%, lost Rs 65 a trade, and 65.8% of the random-minute draws did at least as
well.

Worth noticing: at 70% the 0.10% machine did beat most random draws (Rs -6 a trade against Rs -40, ahead of 86.0% of draws), but it still
lost money and the gap is within luck.

The gate asked whether a cell made money after cost by more than luck explains, and more than random minutes do. The main cell, 0.10% at
60%, lost Rs 65 a trade over 3,291 priced trades, 4.85 luck-wobbles below zero, against a bar of 2.64 above it, and the random minutes' 95th
percentile was Rs -42, so it fails on all three counts.

The other cells with at least 100 trades fail too: 0.10% at 70% lost Rs 6 a trade over 355 trades, -0.15 luck-wobbles, below the random
minutes' 95th percentile of Rs +11; 0.20% at 60% lost Rs 49 a trade over 142 trades, -0.42 luck-wobbles, below the random minutes' 95th
percentile of Rs +228.

The rest fail the first part of the gate, at least 100 trades: 0.20% at 70% made 6, 0.30% at 60% made 5, 0.30% at 70% made 0. A handful of
trades cannot show anything, whatever they made.

One row is one graded cell's priced trades, split by how they ended (cells with at least 30 priced trades).

- cell: the 1:1 size and the threshold
- target first: share of trades whose target came first
- average when target first, Rs: the average after-cost result of those trades, one lot of 75
- stop first: share whose stop came first (a bar touching both counts here)
- average when stop first, Rs: their average after-cost result
- neither: share that reached neither level and were sold at 50 minutes or 15:15
- average when neither, Rs: their average after-cost result: mostly the option's time decay and the cost
- target-first share needed to break even: the target-first share at which these averages would add to zero, the neither share held where it was

| cell         |   target first |   average when target first, Rs |   stop first |   average when stop first, Rs |   neither |   average when neither, Rs |   target-first share needed to break even |
|:-------------|---------------:|--------------------------------:|-------------:|------------------------------:|----------:|---------------------------:|------------------------------------------:|
| 0.10% at 60% |          47.8% |                            +663 |        47.8% |                          -780 |      4.5% |                       -190 |                                     52.2% |
| 0.10% at 70% |          51.0% |                            +656 |        44.5% |                          -756 |      4.5% |                        -83 |                                     51.4% |
| 0.20% at 60% |          39.4% |                          +1,381 |        36.6% |                        -1,432 |     23.9% |                       -288 |                                     41.2% |

What this table says: at 0.10% the bought option needed the target first on 52.2% of trades to break even and got 47.8%: a win made about Rs
663, a loss cost about Rs 780, because decay and cost come out of both.

One row is one graded cell in 2024-11 and 2024-12, the two months with no option prices, judged on the index only (labelled, as row 71 says;
in no rupee figure).

- cell: the 1:1 size and the threshold
- trades: trades the machine took in those two months
- target came first: how many reached the target before the stop
- a level was reached: how many reached the target or the stop within 50 minutes

| cell         |   trades |   target came first |   a level was reached |
|:-------------|---------:|--------------------:|----------------------:|
| 0.10% at 60% |      106 |            44 (42%) |                   101 |
| 0.10% at 70% |       11 |             7 (64%) |                    11 |
| 0.20% at 60% |        7 |             3 (43%) |                     6 |
| 0.20% at 70% |        0 |                   0 |                     0 |
| 0.30% at 60% |        1 |              0 (0%) |                     1 |
| 0.30% at 70% |        0 |                   0 |                     0 |

What this table says: the two months without option prices tell the same story on the index: at 0.10% and 60% the target came first on 44 of
106 trades (41.5%), against the 60% and more the machine stated.

## 3. What the best cell, 0.10% at 70%, is worth on the test capital

The drawdown, or worst losing run, is the largest fall of the running total from a high point to a later low point. Risk-managed is the most
lots whose worst run stays within 20% of capital; all-in is the most lots the premium allows.

One row is one position size for the best cell (the highest luck-wobble), on TEST's priced trades in date order.

- size: risk-managed (worst losing run at or under 20% of capital) or all-in (all the capital as premium)
- lots of 75: how many lots each trade buys
- premium paid per trade, Rs: the average premium those lots cost at entry
- profit per month, Rs: the TEST total after cost at that size, per calendar month with option prices
- worst losing run, Rs: the largest fall from a high point of the running total to a later low
- worst losing run, % of capital: the same as a share of the test capital

| size         |   lots of 75 |   premium paid per trade, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------------:|-----------------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |           18 |                      132,056 |                   -520 |               -191,509 |                              19% |
| all-in       |          136 |                      997,755 |                 -3,929 |             -1,446,958 |                             145% |

What this table says: even the best cell loses money at every size: at 18 lot(s) it loses about Rs 520 a month, so there is no size at which
this is worth trading.

## 4. Calibration on TEST: when the machine said a share, how often did the target come first?

Calibration asks whether a stated chance comes true at that rate: of all TEST minutes where the machine said 60-70%, did about 65% reach the
target first? Every TEST minute with at least 30 matched trades counts here, traded or not; the range comes from re-drawing whole days,
since neighbouring minutes share one move.

One row is one size and one band of the machine's stated share, on TEST minutes 09:20-14:25 with at least 30 matched past trades, on the
side the machine favoured.

- size: the 1:1 size, % of the index
- machine said: the band of the matched share on the favoured side
- TEST minutes: TEST minutes in that band
- TEST days: the different days those minutes fall on
- machine's average share: the matched share averaged over those minutes
- target came first: how often the favoured side's target then came first on TEST
- 95% range: where the true rate very likely lies, from 1,000 re-draws of whole days

| size   |   machine said |   TEST minutes |   TEST days |   machine's average share |   target came first |   95% range |
|:-------|---------------:|---------------:|------------:|--------------------------:|--------------------:|------------:|
| 0.10%  |         50-60% |        108,071 |       1,352 |                     53.3% |               46.5% |  45.6-47.4% |
| 0.10%  |         60-70% |         13,400 |       1,002 |                     63.0% |               46.2% |  44.1-48.4% |
| 0.10%  |         70-80% |            974 |         261 |                     72.7% |               53.2% |  46.1-59.6% |
| 0.10%  |   80% and over |             40 |          18 |                     81.3% |               50.0% |  24.0-75.7% |
| 0.20%  |         50-60% |          5,170 |         492 |                     52.9% |               38.2% |  34.0-42.2% |
| 0.20%  |         60-70% |            506 |         123 |                     62.6% |               36.4% |  26.6-47.2% |
| 0.20%  |         70-80% |             22 |           6 |                     71.6% |               68.2% |   0.0-91.8% |
| 0.20%  |   80% and over |              0 |           0 |                         - |                   - |           - |
| 0.30%  |         50-60% |            150 |          37 |                     52.7% |               32.0% |  19.0-46.3% |
| 0.30%  |         60-70% |             14 |           5 |                     61.2% |               42.9% |   0.0-80.0% |
| 0.30%  |         70-80% |              0 |           0 |                         - |                   - |           - |
| 0.30%  |   80% and over |              0 |           0 |                         - |                   - |           - |

What this table says: the machine's stated chance hardly changes what happens: at 0.10%, a stated 53% came true 46.5% of the time and a
stated 73% came true 53.2%.

Worth noticing: the realised rates sit below 50% partly because about one 0.10% trade in ten reaches neither level in 50 minutes, which
counts as a non-win, exactly as the machine counts it.

## 5. The probability table (descriptive, not graded)

This is the plain lookup the owner asked for: instead of matching on exact numbers, every minute 09:20-14:25 is put in a half-hour and three
plain states, and the table counts how often each 1:1 target came first. The side shown is the one that did better on TRAIN, 2015-2019; TEST
shows what that side did on 2020-2026.

Trades are thinned by cell 29's 15-minute rule within each day, half-hour and state (67,302 kept). Minutes where one bar holds both the high
and the low so far (6,063) are left out. The 95% range is a Wilson range on the kept trades, which still share some moves, so it is a little
too narrow.

One row is one half-hour and one combination of the three states, for the 0.10% 1:1 trade (about 24 points), the size at which the machine
trades most.

- half-hour: the clock half-hour of the minute (09:20-09:29 is the first, 14:00-14:25 the last)
- gap: up if the day opened above yesterday's last minute close, else down
- index vs open: where the index stood against the day's first open at that minute
- reached first: whether the day's high so far came before its low so far, or after
- side: the side whose target came first more often on TRAIN: up (buy a call) or down (buy a put)
- TRAIN trades: kept trades on 2015-2019 in this row
- TRAIN share (95% range): share of them whose target (on that side) came first, and its 95% range
- TEST trades: kept trades on 2020-2026 in this row
- TEST share (95% range): the same side's target-first share on 2020-2026, and its 95% range
- break-even on TEST: the target-first share a bought at-the-money option needed to make money in this row, given how many of its trades reached neither level

| half-hour   |   gap |   index vs open |   reached first |   side |   TRAIN trades |   TRAIN share (95% range) |   TEST trades |   TEST share (95% range) |   break-even on TEST |
|:------------|------:|----------------:|----------------:|-------:|---------------:|--------------------------:|--------------:|-------------------------:|---------------------:|
| 09:20-09:29 |    up |     at or above |            high |   down |            114 |             55.3% (46-64) |           126 |            59.5% (51-68) |                52.9% |
| 09:20-09:29 |    up |     at or above |             low |   down |            397 |             52.6% (48-58) |           487 |            50.7% (46-55) |                52.7% |
| 09:20-09:29 |    up |           below |            high |   down |            527 |             49.3% (45-54) |           572 |            48.8% (45-53) |                52.5% |
| 09:20-09:29 |    up |           below |             low |     up |            126 |             51.6% (43-60) |           180 |            40.6% (34-48) |                52.0% |
| 09:20-09:29 |  down |     at or above |            high |     up |             32 |             62.5% (45-77) |            94 |            51.1% (41-61) |                52.2% |
| 09:20-09:29 |  down |     at or above |             low |   down |            195 |             58.5% (51-65) |           280 |            43.9% (38-50) |                53.1% |
| 09:20-09:29 |  down |           below |            high |     up |            185 |             58.9% (52-66) |           284 |            48.6% (43-54) |                51.8% |
| 09:20-09:29 |  down |           below |             low |   down |             98 |             52.0% (42-62) |            85 |            40.0% (30-51) |                53.2% |
| 09:30-09:59 |    up |     at or above |            high |   down |            201 |             50.2% (43-57) |           244 |            49.6% (43-56) |                51.8% |
| 09:30-09:59 |    up |     at or above |             low |   down |            769 |             50.5% (47-54) |           930 |            48.1% (45-51) |                51.4% |
| 09:30-09:59 |    up |           below |            high |   down |          1,017 |             52.7% (50-56) |         1,171 |            51.2% (48-54) |                52.1% |
| 09:30-09:59 |    up |           below |             low |   down |            237 |             48.9% (43-55) |           291 |            48.5% (43-54) |                52.3% |
| 09:30-09:59 |  down |     at or above |            high |     up |             71 |             52.1% (41-63) |           160 |            48.8% (41-56) |                52.0% |
| 09:30-09:59 |  down |     at or above |             low |   down |            345 |             53.9% (49-59) |           604 |            51.2% (47-55) |                52.4% |
| 09:30-09:59 |  down |           below |            high |     up |            369 |             49.9% (45-55) |           570 |            50.2% (46-54) |                51.2% |
| 09:30-09:59 |  down |           below |             low |   down |            138 |             50.7% (42-59) |           152 |            46.1% (38-54) |                53.2% |
| 10:00-10:29 |    up |     at or above |            high |   down |            151 |             49.7% (42-58) |           194 |            41.8% (35-49) |                49.5% |
| 10:00-10:29 |    up |     at or above |             low |     up |            716 |             42.6% (39-46) |           885 |            41.5% (38-45) |                47.8% |
| 10:00-10:29 |    up |           below |            high |   down |            955 |             47.5% (44-51) |         1,070 |            46.5% (44-50) |                51.0% |
| 10:00-10:29 |    up |           below |             low |   down |            190 |             46.8% (40-54) |           224 |            48.2% (42-55) |                50.0% |
| 10:00-10:29 |  down |     at or above |            high |   down |             65 |             44.6% (33-57) |           117 |            41.9% (33-51) |                52.6% |
| 10:00-10:29 |  down |     at or above |             low |   down |            319 |             55.5% (50-61) |           570 |            45.6% (42-50) |                50.7% |
| 10:00-10:29 |  down |           below |            high |   down |            362 |             48.3% (43-53) |           531 |            50.1% (46-54) |                51.9% |
| 10:00-10:29 |  down |           below |             low |     up |             98 |             49.0% (39-59) |           120 |            51.7% (43-60) |                51.9% |
| 10:30-10:59 |    up |     at or above |            high |   down |            127 |             49.6% (41-58) |           169 |            42.6% (35-50) |                49.4% |
| 10:30-10:59 |    up |     at or above |             low |   down |            710 |             40.7% (37-44) |           879 |            42.7% (39-46) |                47.4% |
| 10:30-10:59 |    up |           below |            high |   down |            956 |             45.6% (42-49) |         1,013 |            46.6% (44-50) |                50.2% |
| 10:30-10:59 |    up |           below |             low |   down |            166 |             45.8% (38-53) |           229 |            41.9% (36-48) |                48.8% |
| 10:30-10:59 |  down |     at or above |            high |   down |             58 |             50.0% (38-62) |           108 |            48.1% (39-57) |                50.8% |
| 10:30-10:59 |  down |     at or above |             low |   down |            306 |             48.4% (43-54) |           561 |            47.2% (43-51) |                49.6% |
| 10:30-10:59 |  down |           below |            high |   down |            363 |             50.4% (45-56) |           520 |            46.5% (42-51) |                50.5% |
| 10:30-10:59 |  down |           below |             low |   down |             91 |             48.4% (38-58) |           108 |            45.4% (36-55) |                50.8% |
| 11:00-11:29 |    up |     at or above |            high |   down |            130 |             50.0% (42-58) |           156 |            41.0% (34-49) |                47.4% |
| 11:00-11:29 |    up |     at or above |             low |   down |            690 |             42.5% (39-46) |           866 |            43.5% (40-47) |                46.7% |
| 11:00-11:29 |    up |           below |            high |   down |            943 |             47.0% (44-50) |         1,019 |            44.7% (42-48) |                48.8% |
| 11:00-11:29 |    up |           below |             low |   down |            175 |             50.3% (43-58) |           205 |            43.4% (37-50) |                47.5% |
| 11:00-11:29 |  down |     at or above |            high |   down |             62 |             51.6% (39-64) |            93 |            43.0% (33-53) |                49.2% |
| 11:00-11:29 |  down |     at or above |             low |   down |            289 |             43.6% (38-49) |           555 |            49.4% (45-54) |                49.0% |
| 11:00-11:29 |  down |           below |            high |   down |            363 |             47.9% (43-53) |           518 |            47.9% (44-52) |                50.1% |
| 11:00-11:29 |  down |           below |             low |     up |             85 |             43.5% (33-54) |           101 |            40.6% (32-50) |                47.9% |
| 11:30-11:59 |    up |     at or above |            high |   down |            119 |             39.5% (31-48) |           159 |            37.7% (31-45) |                48.0% |
| 11:30-11:59 |    up |     at or above |             low |   down |            657 |             40.5% (37-44) |           834 |            40.5% (37-44) |                46.6% |
| 11:30-11:59 |    up |           below |            high |   down |            974 |             44.4% (41-47) |         1,031 |            42.6% (40-46) |                48.1% |
| 11:30-11:59 |    up |           below |             low |   down |            170 |             49.4% (42-57) |           196 |            44.9% (38-52) |                46.9% |
| 11:30-11:59 |  down |     at or above |            high |   down |             61 |             44.3% (33-57) |            96 |            50.0% (40-60) |                49.3% |
| 11:30-11:59 |  down |     at or above |             low |     up |            293 |             46.8% (41-52) |           553 |            42.9% (39-47) |                46.9% |
| 11:30-11:59 |  down |           below |            high |     up |            361 |             44.3% (39-49) |           516 |            47.1% (43-51) |                48.5% |
| 11:30-11:59 |  down |           below |             low |   down |             70 |             40.0% (29-52) |           106 |            34.9% (27-44) |                48.2% |
| 12:00-12:29 |    up |     at or above |            high |   down |            128 |             45.3% (37-54) |           169 |            47.3% (40-55) |                48.7% |
| 12:00-12:29 |    up |     at or above |             low |     up |            648 |             39.5% (36-43) |           854 |            44.3% (41-48) |                45.0% |
| 12:00-12:29 |    up |           below |            high |   down |            977 |             43.3% (40-46) |         1,017 |            44.9% (42-48) |                48.9% |
| 12:00-12:29 |    up |           below |             low |   down |            166 |             42.2% (35-50) |           177 |            39.5% (33-47) |                48.1% |
| 12:00-12:29 |  down |     at or above |            high |     up |             55 |             43.6% (31-57) |            91 |            46.2% (36-56) |                48.9% |
| 12:00-12:29 |  down |     at or above |             low |     up |            299 |             48.5% (43-54) |           539 |            47.1% (43-51) |                47.5% |
| 12:00-12:29 |  down |           below |            high |   down |            357 |             51.8% (47-57) |           523 |            44.7% (41-49) |                49.2% |
| 12:00-12:29 |  down |           below |             low |   down |             72 |             48.6% (37-60) |           108 |            45.4% (36-55) |                50.1% |
| 12:30-12:59 |    up |     at or above |            high |     up |            126 |             47.6% (39-56) |           147 |            53.1% (45-61) |                48.1% |
| 12:30-12:59 |    up |     at or above |             low |     up |            661 |             43.7% (40-48) |           874 |            42.4% (39-46) |                44.7% |
| 12:30-12:59 |    up |           below |            high |   down |            975 |             45.2% (42-48) |         1,006 |            44.1% (41-47) |                49.6% |
| 12:30-12:59 |    up |           below |             low |   down |            155 |             47.1% (39-55) |           161 |            44.1% (37-52) |                47.1% |
| 12:30-12:59 |  down |     at or above |            high |   down |             58 |             51.7% (39-64) |            90 |            50.0% (40-60) |                49.9% |
| 12:30-12:59 |  down |     at or above |             low |     up |            288 |             49.3% (44-55) |           533 |            42.8% (39-47) |                47.6% |
| 12:30-12:59 |  down |           below |            high |   down |            358 |             46.4% (41-52) |           528 |            47.7% (43-52) |                50.1% |
| 12:30-12:59 |  down |           below |             low |   down |             76 |             60.5% (49-71) |           106 |            50.9% (42-60) |                51.8% |
| 13:00-13:29 |    up |     at or above |            high |   down |            131 |             48.1% (40-57) |           154 |            42.9% (35-51) |                49.5% |
| 13:00-13:29 |    up |     at or above |             low |     up |            670 |             50.6% (47-54) |           877 |            41.2% (38-44) |                46.2% |
| 13:00-13:29 |    up |           below |            high |     up |            980 |             49.0% (46-52) |         1,002 |            44.9% (42-48) |                47.5% |
| 13:00-13:29 |    up |           below |             low |     up |            147 |             49.0% (41-57) |           161 |            43.5% (36-51) |                46.3% |
| 13:00-13:29 |  down |     at or above |            high |   down |             68 |             52.9% (41-64) |           102 |            54.9% (45-64) |                51.0% |
| 13:00-13:29 |  down |     at or above |             low |     up |            280 |             56.8% (51-62) |           536 |            42.9% (39-47) |                47.0% |
| 13:00-13:29 |  down |           below |            high |   down |            370 |             50.0% (45-55) |           529 |            48.2% (44-52) |                50.3% |
| 13:00-13:29 |  down |           below |             low |     up |             72 |             58.3% (47-69) |            95 |            50.5% (41-60) |                49.0% |
| 13:30-13:59 |    up |     at or above |            high |   down |            153 |             47.1% (39-55) |           166 |            46.4% (39-54) |                50.0% |
| 13:30-13:59 |    up |     at or above |             low |     up |            690 |             53.3% (50-57) |           880 |            46.9% (44-50) |                46.7% |
| 13:30-13:59 |    up |           below |            high |     up |            958 |             53.9% (51-57) |           994 |            46.9% (44-50) |                48.4% |
| 13:30-13:59 |    up |           below |             low |     up |            154 |             52.6% (45-60) |           165 |            44.8% (37-52) |                48.3% |
| 13:30-13:59 |  down |     at or above |            high |   down |             69 |             52.2% (41-64) |           101 |            53.5% (44-63) |                51.3% |
| 13:30-13:59 |  down |     at or above |             low |     up |            291 |             56.4% (51-62) |           537 |            46.2% (42-50) |                48.7% |
| 13:30-13:59 |  down |           below |            high |   down |            361 |             52.6% (47-58) |           528 |            49.4% (45-54) |                51.2% |
| 13:30-13:59 |  down |           below |             low |     up |             73 |             57.5% (46-68) |           101 |            40.6% (32-50) |                47.9% |
| 14:00-14:25 |    up |     at or above |            high |     up |            134 |             45.5% (37-54) |           167 |            46.7% (39-54) |                50.1% |
| 14:00-14:25 |    up |     at or above |             low |     up |            704 |             52.6% (49-56) |           882 |            46.3% (43-50) |                48.1% |
| 14:00-14:25 |    up |           below |            high |   down |            926 |             51.0% (48-54) |           985 |            48.6% (46-52) |                51.3% |
| 14:00-14:25 |    up |           below |             low |     up |            137 |             51.1% (43-59) |           152 |            40.8% (33-49) |                49.1% |
| 14:00-14:25 |  down |     at or above |            high |   down |             67 |             59.7% (48-71) |            93 |            48.4% (38-58) |                51.6% |
| 14:00-14:25 |  down |     at or above |             low |     up |            297 |             51.5% (46-57) |           545 |            44.2% (40-48) |                49.6% |
| 14:00-14:25 |  down |           below |            high |   down |            351 |             53.0% (48-58) |           536 |            53.2% (49-57) |                51.7% |
| 14:00-14:25 |  down |           below |             low |     up |             83 |             53.0% (42-63) |            98 |            41.8% (33-52) |                48.2% |

What this table says: the rows that looked best on TRAIN did not hold: the five highest TRAIN shares at 0.10% (58.5% to 62.5%) came in at
43.9% to 51.1% on TEST.

Worth noticing: 8 of the 88 rows with at least 30 trades in each period beat the break-even on both; the strongest, 09:20-09:29 after a gap
up with the index at or above the open and the high first, bought the put: 55.3% on TRAIN, 59.5% on TEST. With no memory at all, about 5
such rows would be expected by luck, so this is a lead to re-test on new days, not an edge.

One row is one 1:1 size: the whole probability table at that size in one line.

- size: the 1:1 size, % of the index
- rows: half-hour and state combinations with any trade
- TRAIN share, all rows: the TRAIN-favoured side's target-first share on TRAIN, all rows pooled
- TEST share, all rows: the same sides' share on TEST, all rows pooled
- rows above break-even on TRAIN: rows whose TRAIN share beat a bought option's break-even share
- of those, still above on TEST: how many of them beat it again on 2020-2026
- the other rows, above on TEST: for comparison: of the rows that did NOT beat it on TRAIN, how many beat it on 2020-2026

| size   |   rows |   TRAIN share, all rows |   TEST share, all rows |   rows above break-even on TRAIN |   of those, still above on TEST |   the other rows, above on TEST |
|:-------|-------:|------------------------:|-----------------------:|---------------------------------:|--------------------------------:|--------------------------------:|
| 0.10%  |     88 |                   48.4% |                  45.9% |                               42 |                       8 (19.0%) |                  2 of 46 (4.3%) |
| 0.20%  |     88 |                   28.4% |                  29.8% |                               39 |                      10 (25.6%) |                 7 of 49 (14.3%) |
| 0.30%  |     88 |                   15.4% |                  17.7% |                               39 |                      13 (33.3%) |                12 of 49 (24.5%) |

What this table says: the table remembers a little but not enough: at 0.10%, rows that beat the break-even on 2015-2019 did so again on
2020-2026 more often than the other rows (8 of 42 against 2 of 46), yet most of them fell below it, and pooled over all rows the favoured
side's TEST share, 45.9%, is under the break-even.

## 6. The improved live tool: colab/cell29_improved.py

query_pattern_live takes cell 29's inputs in cell 29's units and matches only days before today. It prints the matched count, the target-
first share with its 95% range, the share needed to break even after option cost and time decay for the chosen size at the measured spread,
and the expected rupees per lot.

It also carries build_events_df, cell 25's table rebuilt in 1.2 seconds with VIX forward-filled only. Checks run by this file: the table
equals the research table on every row (yes); the query matches this file's counts in 48 of 48 comparisons; its rupee constants equal this
run's to within Rs 0.50.

Two defaults differ from cell 29 on purpose. Its rupees are per lot of 65, today's NIFTY lot, scaled exactly from the research's lot of 75
(charges and the spread are per unit). Its walk forward defaults to 50 minutes, the owner's live setting; cell 29's own default was 10.

One row is one size and one option, averaged over every priced TEST minute 09:20-14:25: the rupee figures the live tool uses (it also splits
them by days to expiry).

- size: the 1:1 size, % of the index
- option bought: call for an up trade, put for a down trade, at the money
- average when target first, Rs: after-cost rupees per lot of 75 when the index reached the target first
- average when stop first, Rs: the same when the stop came first
- average when neither, Rs: the same when neither level was reached in 50 minutes: decay and cost
- neither, share of minutes: how often neither level was reached, over all TEST minutes
- target-first share needed: the target-first share (of all trades) at which these average to zero
- needed, of trades reaching a level: the same counted only over trades that reached a level

| size   |   option bought |   average when target first, Rs |   average when stop first, Rs |   average when neither, Rs |   neither, share of minutes |   target-first share needed |   needed, of trades reaching a level |
|:-------|----------------:|--------------------------------:|------------------------------:|---------------------------:|----------------------------:|----------------------------:|-------------------------------------:|
| 0.10%  |            call |                            +694 |                          -759 |                       -125 |                        9.7% |                       48.0% |                                53.2% |
| 0.10%  |             put |                            +682 |                          -775 |                       -226 |                        9.7% |                       49.6% |                                54.9% |
| 0.20%  |            call |                          +1,419 |                        -1,328 |                       -102 |                       44.9% |                       28.3% |                                51.4% |
| 0.20%  |             put |                          +1,401 |                        -1,390 |                       -265 |                       44.9% |                       31.7% |                                57.5% |
| 0.30%  |            call |                          +2,128 |                        -1,785 |                        -88 |                       68.9% |                       15.7% |                                50.6% |
| 0.30%  |             put |                          +2,119 |                        -1,908 |                       -248 |                       68.9% |                       19.0% |                                61.0% |

What this table says: at 0.10% the at-the-money call needs its target first on 53.2% and the put on 54.9% of the trades that reach a level;
the machine's 0.10% at 60% trades got 50.0%.

A sample printout, on a TEST minute, matching only the days before it:

```
query_pattern_live(events_df, current_pct=0.31, high_pct=0.45, high_time="11:10", low_pct=-0.16,
                   low_time="09:31", current_time="13:49", target_pct=-0.10, stop_loss_pct=0.10, india_vix=14.90,
                   today="2023-01-02", days_to_expiry=2)
==========================================================================================
Matched against days before 2023-01-02: 79 past trades (one per 15 minutes a day), 759 matching minutes before that rule
  target first 42 (53.2%), stop first 33 (41.8%), neither within 50 min / 15:15: 4 (5.1%)
  target-first share 53.2%, 95% range 42.3% to 63.8%
  break-even share for a bought at-the-money put: 51.9% (option cost, time decay and the measured spread, 2+ days)
  expected after-cost rupees per lot of 65: Rs +15
  reading: the 95% range includes the break-even: no evidence of an edge.
  remember: on 2020-2026 the 0.10% machine's 60-70% readings came true 46.2% of the time, its 70-80% readings 53.2% (row 71); readings run high.
  minutes to target: mean 14.4, 90th percentile 26
  This tool only prints. It never places an order.
==========================================================================================
```

## The three things to take away

1. The machine is now exact and fast. Cell 25's table and cell 29's counts are reproduced number for number, and a query takes a fraction of
a second instead of minutes. Nothing about the result comes from a coding slip.

2. Its probabilities do not come true on years it never saw. At 0.10% a stated 60-70% came true 46.2% of the time, and buying the option on
every 60% reading lost Rs 65 a trade, losing in 7 of the 7 years, no better than random minutes.

3. Use colab/cell29_improved.py, not cell 29, if you use it at all: it hides no future days, shows how wide each reading's range is, and
says what share a bought option needs to break even. On this evidence, no reading is a reason to place a trade.
