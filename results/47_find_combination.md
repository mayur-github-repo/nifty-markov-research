Is there any target-and-stop combination that makes money after cost? NO. Best on 2015-19 (short from 10:16, target 1%, stop 0.5%): loses Rs 11,134 a month on the test capital in 2020-26, worst run Rs 960,482 (96% of capital).

# Step 47 - searching for a target and stop that makes money after cost

A warning first. Searching many combinations always finds some that look profitable by luck alone. This search tried 210; at the usual
one-in-twenty bar about 10 would look significant (too good to be luck) even if nothing works. So the best was chosen on 2015-2019 (TRAIN,
the years it may look at) and judged once on 2020 to 2026-05 (TEST, years it never saw).

What was tested. His file-39 trade: NIFTY futures, long or short, at the first minute from 10:16, 12:00 or 14:00 whose close is inside the
09:15-10:15 range; out on target, stop or 15:15. The fix: target and stop are a percent of the entry price, because the cost is 0.0568% of
contract value, 4.7 points in 2015 and 14.0 in 2026, so a fixed point target meant something different each year.

What happened, and why. Only 1 of 210 made money after cost even on TRAIN. On TEST none did and 210 lost beyond luck: the average trade ran
from Rs -1,234 to Rs -521 a lot, median (the middle one of the 210) Rs -837, against a cost of about Rs 804 a trade. From inside this range
the index has no lean to pay the round trip, and a target and stop only reshuffle wins and losses; the cost is charged on every trade.

## The rule, frozen in this file's header before the run

```
data       1-minute NIFTY spot, data/NIFTY 50_minute.csv, 09:15-15:30, days with >= 300 bars and both the 09:15
           and the 15:15 bar present (file 18's and file 39's cleaning; no VIX filter, futures need none).
           Slot 0 = the 09:15 bar, slot 60 = 10:15, slot 360 = 15:15.
range      H = highest high, L = lowest low of slots 0..60 (09:15 through the 10:15 bar).
entry      the first bar at or after the entry time whose CLOSE is strictly inside the range (L < close < H), at
           that close. Entry times: 10:16 (slot 61), 12:00 (slot 165), 14:00 (slot 285). Last entry slot 359.
           No inside close by then = no trade that day. One trade per day per combination.
direction  long, short.
target     0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0 percent of the entry price.
stop       0.5x, 1x, 2x, 3x the target, or none (exit on target or at the 15:15 close only).
exits      checked on every bar after the entry bar up to and including slot 360. Target = a resting limit
           order filled at exactly the target level. Stop filled at the stop level, or at the bar's open if the
           open is already past it (worse). Target and stop touched in the same bar = STOP. Neither = exit at
           the 15:15 close.
instrument NIFTY futures, one lot = 75 (constant across history, the project's convention). Cost = costs.py's
           the discount broker futures_round_trip on each trade's own contract value (entry price x 75).
grid       7 targets x 5 stops x 2 directions x 3 entry times = 210 combinations.
split      TRAIN 2015-01 to 2019-12, TEST 2020-01 to 2026-05.
selection  rank all 210 on TRAIN by total after-cost rupees per lot over 2015-2019. The single best is the
           chosen combination. It is run ONCE on TEST, and its TEST result is the verdict. The TEST result of
           the top five TRAIN combinations is also shown.
YES        the chosen combination's TEST average profit per trade after cost is above zero AND its t-stat is
           above 2. Nothing else changes the first line: not the other four, not the best TEST row in hindsight.
sizing     the test capital. Margin 13% of contract value, taken at the highest entry price in the period so the lot
           count fits on every day. Risk-managed size = the most whole lots whose worst run inside that same
           period stays at or under 20% of capital (mclib.size_on_capital), floored at 1 lot.
```

Data: 2,791 clean days, 2015-01-09 to 2026-05-14. Days with an entry: from 10:16 2,783 (94% of them at exactly 10:16); from 12:00 2,363 (69%
of them at exactly 12:00); from 14:00 1,860 (67% of them at exactly 14:00). TRAIN covers 60 months and TEST 76.

## Why hitting the target can still lose money

The smallest target, 0.05% of entry, is 12.3 points at NIFTY 24,600, and the cost is 14.0 points, so a trade that hits it still loses 1.7
points (Rs 125 a lot): the target was smaller than the cost.

That is why its break-even win rate, the share of winners needed just to end flat, comes out at 103% with a stop of 3x the target and 109%
with a stop of half: even winning every single trade loses money, because each win earns less than it costs. On TEST those rows hit their
target 24,205 times and made money on 0 of 39,070 trades.

## How to read the tables

t-stat: the average profit divided by its luck-wobble, how far the average would move if history were re-run with different luck. Above 2 is
hard to get by chance, -2 to 2 cannot be told from nothing, below -2 is a reliable loss. Worst losing run: the largest fall from a high
point of the running rupee total to a later low.

Lots and profit per month: the risk-managed size, the most whole lots whose worst losing run in that period stays at or under 20% of Rs 10
lakh, margin 13% of contract value. When even one lot breaks that limit the row shows 1 lot, which is not a size this capital can carry.

## The five best combinations on TRAIN, 2015-2019

One row is one combination (direction, entry time, target, stop) traded once a day on every TRAIN day, ranked by total after-cost rupees per
lot. Points are today's, at NIFTY 24,600; money is one lot of 75 after the discount broker cost.

|   TRAIN rank | combination      | target, % of entry (points today)   | stop, % of entry (points today)   |   trades | trades that made money after cost   |   profit per trade after cost, Rs per lot |   t-stat |   lots |   profit per month on the test capital, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|-------------:|:-----------------|:------------------------------------|:----------------------------------|---------:|:------------------------------------|------------------------------------------:|---------:|-------:|-------------------------------------:|-----------------------:|---------------------------------:|
|            1 | short from 10:16 | 1% (246)                            | 0.5% (123)                        |     1214 | 560 of 1214 (46%)                   |                                       +28 |     0.29 |      1 |                                 +578 |               -134,057 |                               13 |
|            2 | short from 10:16 | 0.75% (184)                         | 0.375% (92)                       |     1214 | 535 of 1214 (44%)                   |                                       -10 |    -0.11 |      1 |                                 -199 |               -165,924 |                               17 |
|            3 | short from 10:16 | 0.75% (184)                         | 0.75% (184)                       |     1214 | 588 of 1214 (48%)                   |                                       -49 |    -0.49 |      1 |                               -1,000 |               -174,410 |                               17 |
|            4 | short from 10:16 | 1% (246)                            | 1% (246)                          |     1214 | 582 of 1214 (48%)                   |                                       -62 |    -0.56 |      1 |                               -1,257 |               -195,408 |                               20 |
|            5 | short from 14:00 | 1% (246)                            | 0.5% (123)                        |      827 | 367 of 827 (44%)                    |                                      -131 |    -1.61 |      1 |                               -1,815 |               -158,313 |                               16 |

What this table says: the best the whole search found on TRAIN is short from 10:16, target 1%, stop 0.5%, at Rs +28 a trade per lot and t
0.29, which is indistinguishable from nothing; only it made money after cost at all.

## The same five combinations on TEST, 2020 to 2026-05

One row is the same combination as in the table above, run once on the TEST years it never saw, same columns; the first row is the verdict.

|   TRAIN rank | combination      | target, % of entry (points today)   | stop, % of entry (points today)   |   trades | trades that made money after cost   |   profit per trade after cost, Rs per lot |   t-stat |   lots |   profit per month on the test capital, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|-------------:|:-----------------|:------------------------------------|:----------------------------------|---------:|:------------------------------------|------------------------------------------:|---------:|-------:|-------------------------------------:|-----------------------:|---------------------------------:|
|            1 | short from 10:16 | 1% (246)                            | 0.5% (123)                        |     1569 | 663 of 1569 (42%)                   |                                      -542 |    -3.17 |      1 |                              -11,134 |               -960,482 |                               96 |
|            2 | short from 10:16 | 0.75% (184)                         | 0.375% (92)                       |     1569 | 646 of 1569 (41%)                   |                                      -532 |    -3.56 |      1 |                              -10,928 |               -902,843 |                               90 |
|            3 | short from 10:16 | 0.75% (184)                         | 0.75% (184)                       |     1569 | 719 of 1569 (46%)                   |                                      -695 |    -3.95 |      1 |                              -14,274 |             -1,145,913 |                              115 |
|            4 | short from 10:16 | 1% (246)                            | 1% (246)                          |     1569 | 708 of 1569 (45%)                   |                                      -657 |    -3.42 |      1 |                              -13,490 |             -1,096,625 |                              110 |
|            5 | short from 14:00 | 1% (246)                            | 0.5% (123)                        |     1033 | 400 of 1033 (39%)                   |                                      -738 |    -5.86 |      1 |                               -9,986 |               -792,614 |                               79 |

What this table says: 0 of the five TRAIN leaders made money on TEST and all five lost beyond luck (t from -5.86 to -3.17); the chosen one
lost Rs 542 a trade per lot.

Worth noticing: even with hindsight the least bad TEST row, short from 14:00, target 0.75%, stop 0.375%, lost Rs 677 a trade (t -5.72).
TRAIN and TEST rank the 210 rows alike (Spearman rank agreement +0.68, where +1 is the same order), but that order is set by cost: the
smallest targets lose most in both.

## The chosen combination year by year

One row is one calendar year of the chosen combination (short from 10:16, target 1%, stop 0.5%); years before 2020 are TRAIN, the rest TEST.

|   year |   trades |   profit per trade after cost, Rs per lot |   total for the year, Rs per lot | trades that made money after cost   |
|-------:|---------:|------------------------------------------:|---------------------------------:|:------------------------------------|
|   2015 |      235 |                                      +334 |                          +78,577 | 115 of 235 (49%)                    |
|   2016 |      246 |                                       -46 |                          -11,264 | 121 of 246 (49%)                    |
|   2017 |      247 |                                      -272 |                          -67,070 | 105 of 247 (43%)                    |
|   2018 |      243 |                                       +22 |                           +5,385 | 106 of 243 (44%)                    |
|   2019 |      243 |                                      +119 |                          +28,890 | 113 of 243 (47%)                    |
|   2020 |      251 |                                       -17 |                           -4,244 | 106 of 251 (42%)                    |
|   2021 |      246 |                                      +221 |                          +54,380 | 112 of 246 (46%)                    |
|   2022 |      246 |                                      -719 |                         -176,968 | 93 of 246 (38%)                     |
|   2023 |      245 |                                    -1,045 |                         -256,018 | 97 of 245 (40%)                     |
|   2024 |      244 |                                      -945 |                         -230,537 | 109 of 244 (45%)                    |
|   2025 |      248 |                                      -955 |                         -236,806 | 106 of 248 (43%)                    |
|   2026 |       89 |                                        -2 |                             -199 | 40 of 89 (45%)                      |

What this table says: its whole TRAIN profit of Rs +34,519 a lot rests on 2015's Rs +78,577; 4 of 12 years made money, 1 of 7 in TEST. In
2022-2025 it lost Rs 719 to 1,045 a trade, close to that period's cost of Rs 735 to 1,046 a trade: the cost, not the market, is the loss.

## The three things to take away

1. No combination survives: the one chosen honestly on 2015-2019 lost Rs 542 a trade per lot on 2020 to 2026-05 (t -3.17); 0 of the top five
TRAIN rows and 0 of all 210 made money on TEST.

2. Percent targets removed the year effect, not the problem. A target under 0.057% of the price, about 14 points today, loses even when hit;
bigger targets and other stops only reshuffle wins and losses around an average of about minus the cost.

3. With 210 tries about 10 could look good by luck, which is why only the TEST row counts. On NIFTY futures from this range nothing does;
the only after-cost pass in the project is file 36's weekly short straddle, an option-selling trade still awaiting row 45's check on real
traded prices.
