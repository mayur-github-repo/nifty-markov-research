Does the 15:00 selling pattern make money on five years of REAL option prices, after cost? NO. Not proven (t 0.47).
It earns about Rs 875 a month on the test capital at 6 lots, the risk-managed size; worst run Rs 179,931 (18% of capital).

# Step 56 - the 15:00 pattern and the intraday straddle on five years of real one-minute option prices

What was tested. Row 51's frozen rule, traded at the market's own prices on 1,196 days from 2020-01 to 2024-10: when the 15:00 close is
below the 14:45 close, buy the at-the-money put (the option whose strike, its pay-off level, is nearest the index; it gains when the index
falls) and sell it when the index has moved 0.12% either way (about 21 points then, 30 today), or at 15:15.

What happened. The pattern held: trades that reached a level before 15:15 hit the target (the fall) before the stop (the rise) 62.2% of the
time. The money is too thin to tell from luck: after the discount broker's charges and the bid-ask spread (half the gap between the best buying and
selling quotes, paid on each order, as row 62 measured it), one lot of 75 made Rs 15 a trade over 554 trades, a t-stat of 0.47 (the average
in luck-wobbles, the amount chance alone moves it; beyond 2 is rarely luck).

What it means. FAIL on row 56's gate. The put moved half as much as the index, as row 51's model assumed, but after 15:00 an at-the-money
option sheds time value about 24 times faster than the model's even spread, and the spread takes Rs 12 a trade more. Bought at 15:01, as a
real order would be, it lost Rs 51 a trade (t -1.64). Row 43's intraday straddle, a call and a put sold together, made Rs 117 a day (t
1.12): FAIL.

## The rule, frozen in this file's header before the run

```
ROADMAP ROW 56, AS REGISTERED 2026-10-01 BEFORE THESE CHAINS WERE READ FOR ANY TEST (printed in the report as written)
| 56 | FIVE YEARS OF REAL MINUTE OPTION PRICES, part 1: the money in the 15:00 pattern and the intraday straddle
(registered 2026-10-01 before these chains were read for any test) | (a) row 51's frozen cell, unchanged: at the
close of the 15:00 bar, if it is below the 14:45 close, buy the TRUE at-the-money put at that minute, strike nearest
the index then; exit when the INDEX reaches the 0.12% target or stop, or at the 15:15 close, pricing the put at
those minutes; the same entered one minute later, at 15:01, as a sensitivity; control: the at-the-money call after
the last 15 minutes rose, which row 51 found empty. (b) row 51's five best TEST cells, as its own real-price check
did, now on five years. (c) row 43's intraday straddle, sold at 10:16 and bought at 15:15, by days to expiry. (d)
row 52's cost of time by hour and days to expiry, with the true at-the-money strike at each entry |
data/options/kaggle_ayushsacri via option_chain_loader.py: every strike, 1-minute, nearest weekly expiry, 2020-01-01
to 2024-10-31, open, high, low and close agree with NSE's daily file on 99.6% of contract-days; no bid or ask;
licence unknown, private research only | 2020-01 to 2024-10, all inside row 51's TEST; the rules are frozen, so this
is a more accurate measurement of an already-graded test, not a new search | The discount broker charges from costs.py plus a
half-spread of Rs 0.50 per leg per side, with Rs 0.25 and Rs 1.00 shown, since the data has no bid or ask | 15:00
cell: profit after option cost above zero with t above 2 on real prices; straddle: row 43's own gate | not run |
PROPOSED |

THE MEASUREMENTS (expands row 56; this block is printed in the report as written)
    window     2020-01-01 to 2024-10-31: every day that has a chain file (option_chain_loader.available_days) AND is
               a clean day of row 51's index (data/NIFTY 50_minute.csv through file 51's own to_arrays: at least 300
               bars, the 09:15 and 15:15 bars present). All of it sits inside row 51's TEST half.
    index      file 51's own functions, loaded read-only through importlib: to_arrays, conditions, passage and
               expiry_calendar, with its list of entry bars narrowed to the four used here (10:16, 10:30, 15:00,
               15:01). Each entry bar is computed on its own, so the narrowing changes nothing; checked at run time:
               the 15:00 cell must reproduce row 51's 400 TRAIN and 449 TEST resolved trades at 64.0% and 63.3%.
    clock      "the HH:MM close" = the close of the one-minute bar stamped HH:MM. Both files stamp the START of the
               minute, and index and option one-minute changes move together at the same stamp, not a minute apart.
    options    load_chain(day, fill=True), one day at a time; kept: strikes within 400 points of the day's index
               range. Each contract's close and `traded` flag are placed BY TIMESTAMP on the 375 minutes 09:15 to
               15:29; a minute missing from the day's grid has no price. In a minute where the contract did not trade,
               fill=True carries its last traded price.
    strike     the TRUE at-the-money strike: of the strikes in that day's chain, the one nearest the index close at
               the entry bar; a tie goes to the lower strike (files 48 and 51). If its leg (both legs, for a straddle)
               did not trade in the entry minute, the strike nearest the index among those within 50 points of it
               whose leg(s) did trade is used instead, and counted; if none did, the at-the-money strike's carried
               price is used, and counted; a trade with no price at all at entry or at exit is dropped, and counted.
               A trade stays in the contract it bought until its exit.
    to expiry  days to expiry = trading days from the day to its contract's expiry, counted on the chain's own day
               list (0 = the expiry day itself; an expiry label that is a holiday counts to the last trading day on
               or before it). Buckets: expiry day, 1, 2, 3, 4 or more. Checked against file 51's expiry calendar.
    (a)        THE 15:00 CELL, row 51's frozen rule, unchanged: on a day when the 15:00 close is below the 14:45
               close (a tie counts as below, file 51's convention), BUY the at-the-money put at the 15:00 close.
               Target and stop on the INDEX, 0.12% of the 15:00 close, the target below. Exit at the close of the
               minute in which the index first touches either level (a minute touching both is the stop; the exit
               price is that minute's close either way), or at the 15:15 close. One lot of 75.
    (a) 15:01  sensitivity: the same days (the signal is still read at 15:00); the put bought at the 15:01 close,
               target and stop 0.12% of the 15:01 close, scanned from the 15:02 bar; exit as above.
    (a) control the at-the-money CALL bought at the 15:00 close on days when the 15:00 close is ABOVE the 14:45 close;
               target 0.12% above, stop 0.12% below; exit as above.
    (b)        row 51's five best TEST cells, as its real-price check listed them in results/51_one_to_one.md, all
               shorts, each traded as a bought at-the-money put exactly as (a): 15:00, 0.12%, last 15 minutes down
               (this is (a)); 15:00, 0.08%, last 15 minutes down; 15:00, 0.12%, lower third of the day's range so
               far; 15:00, 0.12%, last 60 minutes down; 10:30, 0.20%, every day.
    (c)        row 43's intraday straddle: on every day, SELL the at-the-money call and put (one strike, nearest the
               index's 10:16 close) at the 10:16 close and buy both back at the 15:15 close. By days to expiry.
    (d)        the cost of time: on every day, BUY the at-the-money straddle (strike nearest the index at entry) at
               the 09:30, 10:30, 11:30, 12:30, 13:30 and 14:30 closes and sell it one hour later; the 14:30 purchase
               is sold at the 15:15 close, 45 minutes, since row 52 holds nothing past 15:15. Reported: the average
               change in value per lot, by days to expiry; the all-hours column averages each day's entries first.
    cost       the discount broker, costs.py, the ONLY cost source, on each trade's own real premiums. A BOUGHT leg:
               costs.option_round_trip(sale at exit x 75, purchase at entry x 75), file 52's buyer bill (STT on the
               closing sale). The SOLD straddle: costs.option_round_trip(sale x 75, purchase x 75, legs=2), file 43's.
               PLUS an ASSUMED half-spread per unit per leg per side: Rs 0.50 is the primary figure; Rs 0.25 and
               Rs 1.00 are shown beside it. A bought leg in and out pays 2 x 75 x h (Rs 75 at 0.50); the straddle
               2 legs x 2 sides x 75 x h (Rs 150). The half-spread that erases a result = its average before any
               spread divided by that multiple.
    PASS       (a): the 15:00 cell's average profit per trade after cost, at the primary Rs 0.50, above zero with t
               above 2. (c): row 43's gate, the average profit per day after cost above zero with t above 2 on at
               least 120 traded days, at the primary Rs 0.50. t = mean / (sd / sqrt(n)) across trades, one a day.
    sizing     (a) only: The test capital; a bought option needs its premium, not margin; all-in = capital / (average entry
               premium x 75); risk-managed = the most lots whose worst losing run over the window stays at or under
               20% of capital (mclib.size_on_capital). Rupees per month = the window's total / its months.

KNOWN LIMITS, stated up front
    No bid or ask in the data: a one-minute close is that minute's last trade, not a fill, and the half-spread is an
    assumption. The data's own lot was 75 to 2021-07-22, 50 to 2024-04-25 and 25 after; every rupee here is per lot
    of 75 at today's charges, so the five years sit on one scale. Only the nearest weekly expiry is in the data. An
    exit is at the close of the minute in which the index touched its level, not at the level itself.
```

Added after the first run and not part of any grade: the call at the 15:00 put's own strike, recorded so that the at-the-money straddle's
fall in value after 15:00 could be measured, and the split of the put's move into half the index move and the rest. The rule, the costs and
both gates were not changed.

## The data

Source: data/options/kaggle_ayushsacri, 1,203 daily files of one-minute bars for every strike of the nearest weekly expiry, read through
option_chain_loader.load_chain one day at a time. The index is data/NIFTY 50_minute.csv, cleaned by file 51's own code: 1,196 clean days in
the window, 1,196 of them with a chain file.

The 7 chain days left out are special sessions, too short to be clean index days: four Muhurat evenings (one-hour Diwali sessions),
2021-02-24 with its trading halt, and two Saturday sessions (2020-11-14, 2021-02-24, 2021-11-04, 2022-10-24, 2023-11-12, 2024-03-02,
2024-05-18). Clean index days with no chain file: 0.

Checks. Row 51's cell is reproduced by its own code first: 400 trades in 2015-2019 and 449 in 2020-2026 that reached a level, at 64.0% and
63.3%. At 10:16 the strike plus the call minus the put, the index level the options imply, sat a median +1.2 points from the index and
within 25 on 89% of days, so the minutes line up.

Days to expiry (trading days left before the weekly contract settles; 0 is expiry day) come from each file's own expiry: 253 expiry days.
They agree with file 51's calendar on 1,195 of 1,196 days; the exception is 2021-11-03, when a holiday moved the expiry a day early and the
chain has it right.

One row is one measurement: how many trades it asked for and how their option prices were found. A carried price is the contract's last
trade before that minute, used when it did not trade in the minute itself.

| measurement                                      |   trades asked for |   entry at the at-the-money strike |   entry at a strike within 50 points |   entry on a carried price |   exit minute with no trade (carried price) |   dropped: no price |
|:-------------------------------------------------|-------------------:|-----------------------------------:|-------------------------------------:|---------------------------:|--------------------------------------------:|--------------------:|
| (a) put at the 15:00 close                       |                554 |                  552 of 554 (100%) |                        1 of 554 (0%) |              1 of 554 (0%) |                               1 of 554 (0%) |       0 of 554 (0%) |
| (a) put at the 15:01 close                       |                554 |                  552 of 554 (100%) |                        1 of 554 (0%) |              1 of 554 (0%) |                               1 of 554 (0%) |       0 of 554 (0%) |
| (a) control: call at the 15:00 close             |                642 |                  642 of 642 (100%) |                        0 of 642 (0%) |              0 of 642 (0%) |                               1 of 642 (0%) |       0 of 642 (0%) |
| (b) 15:00, 0.08%, last 15 minutes down           |                554 |                  552 of 554 (100%) |                        1 of 554 (0%) |              1 of 554 (0%) |                               0 of 554 (0%) |       0 of 554 (0%) |
| (b) 15:00, 0.12%, lower third of the day's range |                382 |                  381 of 382 (100%) |                        1 of 382 (0%) |              0 of 382 (0%) |                               1 of 382 (0%) |       0 of 382 (0%) |
| (b) 15:00, 0.12%, last 60 minutes down           |                573 |                  571 of 573 (100%) |                        1 of 573 (0%) |              1 of 573 (0%) |                               2 of 573 (0%) |       0 of 573 (0%) |
| (b) 10:30, 0.20%, every day                      |               1196 |                1194 of 1196 (100%) |                       1 of 1196 (0%) |             0 of 1196 (0%) |                              0 of 1195 (0%) |      1 of 1196 (0%) |
| (c) straddle at the 10:16 close                  |               1196 |                1194 of 1196 (100%) |                       0 of 1196 (0%) |             0 of 1196 (0%) |                              3 of 1194 (0%) |      2 of 1196 (0%) |
| (d) straddle at the six hourly entries           |               7176 |                7170 of 7176 (100%) |                       1 of 7176 (0%) |             0 of 7176 (0%) |                              4 of 7171 (0%) |      5 of 7176 (0%) |

What this table says: the at-the-money put traded in the 15:00 minute on 552 of 554 (100%) trades and in its exit minute on 553 of 554
(100%); the strike bought sat a median 13 points from the index. Missing trades are too few to move any figure below.

## (a) The 15:00 cell on real prices

One row is one way of trading the pattern, one lot of 75, after the discount broker's charges and the measured half-spread (Rs 12 a round trip on
average). The control buys the call (an option that gains when the index rises) after a rise. The hit rate counts trades that reached a
level; a losing run is the largest fall of the running total.

| trade                                                 |   trades |   index hit the target first, % |   trades that made money |   profit per trade after cost, Rs |   t-stat |   total, Rs |   worst losing run, Rs |
|:------------------------------------------------------|---------:|--------------------------------:|-------------------------:|----------------------------------:|---------:|------------:|-----------------------:|
| bought put at the 15:00 close after a fall (the rule) |      554 |                            62.2 |         280 of 554 (51%) |                               +15 |    +0.47 |      +8,463 |                -29,989 |
| the same, bought at the 15:01 close (sensitivity)     |      554 |                            57.2 |         250 of 554 (45%) |                               -51 |    -1.64 |     -28,200 |                -31,087 |
| CONTROL: bought call at the 15:00 close after a rise  |      642 |                            50.4 |         279 of 642 (43%) |                               -98 |    -3.29 |     -62,955 |                -69,564 |

What this table says: the rule made Rs 15 a trade at t 0.47 although its hit rate held at 62.2%; a minute later the lean fades to 57.2% and
the loss grows to Rs 51; the control, with no lean, lost Rs 98.

Where the money goes: 222 trades hit the target and made Rs +710 each, 135 hit the stop and made Rs -839, and 197 reached neither by 15:15
and made Rs -182. A stop costs more than a target pays, and a timeout pays the spread for nothing.

Why. Fitted over the 554 trades, the put moved 0.50 points for each index point, the model's delta (an option's move per point of the
index), so a put moving exactly half the index would have made Rs +129 a trade before any cost. The real put made Rs +42.

The gap is time value, unevenly shared: beyond half the index move the put lost Rs 87 a trade and the call at the same strike lost Rs 37, so
the pair lost Rs 123 a lot in the 9 minutes the average trade lasted, and lost Rs 206 over the full 15 minutes when neither level came.

On an ordinary day that is about Rs 4.4 a minute for one option after 15:00. Row 51's model charged about Rs 0.18 a minute, one day's
measured decay (Rs 53.9 an option over 299 minutes) spread evenly, so it missed nearly all of it.

One row is one calendar year of the rule; the last column is the same trades bought a minute later, at 15:01.

| year   |   trades |   index hit the target first, % |   trades that made money |   profit per trade after cost, Rs |   t-stat |   total, Rs |   worst losing run, Rs |   bought at 15:01, Rs per trade |
|:-------|---------:|--------------------------------:|-------------------------:|----------------------------------:|---------:|------------:|-----------------------:|--------------------------------:|
| 2020   |      115 |                            56.3 |          51 of 115 (44%) |                               -97 |    -1.77 |     -11,114 |                -11,269 |                             -47 |
| 2021   |      120 |                            63.7 |          68 of 120 (57%) |                               +55 |    +0.92 |      +6,585 |                 -3,521 |                             -28 |
| 2022   |       94 |                            81.1 |           64 of 94 (68%) |                              +320 |    +3.73 |     +30,047 |                 -3,025 |                             +33 |
| 2023   |      111 |                            63.8 |          53 of 111 (48%) |                               +36 |    +0.48 |      +3,971 |                 -4,937 |                              +7 |
| 2024   |      114 |                            46.4 |          44 of 114 (39%) |                              -184 |    -2.19 |     -21,026 |                -29,989 |                            -204 |

What this table says: 3 of 5 years finished positive after cost (2022, Rs +320 a trade); the hit rate stayed above 50% in 4 of 5.

One row is the trades that sat a given number of trading days before their weekly expiry; expiry day stands apart because row 52 found time
decay about four times larger there.

| days to expiry                |   trades |   index hit the target first, % |   trades that made money |   profit per trade after cost, Rs |   t-stat |   total, Rs |   worst losing run, Rs |   bought at 15:01, Rs per trade |
|:------------------------------|---------:|--------------------------------:|-------------------------:|----------------------------------:|---------:|------------:|-----------------------:|--------------------------------:|
| expiry day                    |      121 |                            54.5 |          43 of 121 (36%) |                              -118 |    -1.75 |     -14,225 |                -14,247 |                            -119 |
| 1 trading day before          |      110 |                            67.5 |          61 of 110 (55%) |                               +70 |    +0.97 |      +7,717 |                 -6,079 |                             -31 |
| 2 trading days before         |      123 |                            68.5 |          72 of 123 (59%) |                              +132 |    +1.90 |     +16,276 |                 -5,295 |                             -47 |
| 3 trading days before         |      118 |                            67.1 |          68 of 118 (58%) |                              +115 |    +1.72 |     +13,555 |                 -5,968 |                             +25 |
| 4 or more trading days before |       82 |                            49.0 |           36 of 82 (44%) |                              -181 |    -1.99 |     -14,861 |                -18,517 |                             -91 |
| every ordinary day together   |      433 |                            64.3 |         237 of 433 (55%) |                               +52 |    +1.41 |     +22,687 |                -24,849 |                             -32 |

What this table says: on expiry day the put lost Rs 118 a trade (t -1.75, 121 trades); on ordinary days it made Rs 52 (t 1.41, 433 trades).
No group makes money with t above 2.

## (b) Row 51's five best test cells, now on five years of real prices

One row is one of the five cells row 51 checked on its one-year workbook, each a bought at-the-money put traded exactly as (a); the first
row is (a) itself. The last column is row 51's one-year result for comparison.

| entry, size, condition                                          |   trades |   index hit the target first, % |   trades that made money |   profit per trade after cost, Rs |   t-stat |   total, Rs |   worst losing run, Rs |   row 51's one-year workbook, Rs per trade (t) |
|:----------------------------------------------------------------|---------:|--------------------------------:|-------------------------:|----------------------------------:|---------:|------------:|-----------------------:|-----------------------------------------------:|
| 15:00, 0.12% (30 pts at 25,000), last 15 minutes down           |      554 |                            62.2 |         280 of 554 (51%) |                               +15 |    +0.47 |      +8,463 |                -29,989 |                                    +136 (1.37) |
| 15:00, 0.08% (20 pts at 25,000), last 15 minutes down           |      554 |                            57.9 |         291 of 554 (53%) |                               -12 |    -0.43 |      -6,434 |                -31,681 |                                    +102 (1.29) |
| 15:00, 0.12% (30 pts at 25,000), lower third of the day's range |      382 |                            60.9 |         187 of 382 (49%) |                               +17 |    +0.39 |      +6,448 |                -17,481 |                                    +188 (1.44) |
| 15:00, 0.12% (30 pts at 25,000), last 60 minutes down           |      573 |                            59.0 |         285 of 573 (50%) |                               +11 |    +0.32 |      +6,199 |                -29,399 |                                     +64 (0.65) |
| 10:30, 0.20% (50 pts at 25,000), every day                      |     1195 |                            52.3 |        604 of 1195 (51%) |                               -84 |    -1.97 |    -100,032 |               -125,397 |                                     +96 (0.73) |

What this table says: Three of the five cells made money after cost on five years; they ran from Rs -84 to Rs +17 a trade, against Rs +64 to
Rs +188 on row 51's one year. The 10:30 cell, whose hit rate here is 1.6 luck-wobbles from 50%, is held longest and loses most.

## (c) Row 43's intraday straddle: sold at 10:16, bought back at 15:15

A straddle is a call and a put at one strike; selling it collects both premiums (the options' prices) and loses if the index runs far either
way. One row is the days a given number of trading days before expiry, one lot of each leg, after charges and the measured half-spread on
both legs in and out (Rs 25 a day on average).

| days to expiry                |   days |   premium collected at 10:16, Rs a lot |   days that made money |   profit per day after cost, Rs |   t-stat |   total, Rs |   worst day, Rs |   worst losing run, Rs |
|:------------------------------|-------:|---------------------------------------:|-----------------------:|--------------------------------:|---------:|------------:|----------------:|-----------------------:|
| expiry day                    |    253 |                                  6,598 |       159 of 253 (63%) |                            +508 |    +1.59 |    +128,497 |         -21,620 |                -47,556 |
| 1 trading day before          |    252 |                                 11,867 |       177 of 252 (70%) |                             +88 |    +0.41 |     +22,054 |         -22,300 |                -72,297 |
| 2 trading days before         |    251 |                                 15,602 |       170 of 251 (68%) |                             +77 |    +0.33 |     +19,284 |         -25,515 |                -29,642 |
| 3 trading days before         |    247 |                                 18,208 |       160 of 247 (65%) |                             -16 |    -0.09 |      -3,929 |         -19,789 |                -46,206 |
| 4 or more trading days before |    191 |                                 20,410 |       113 of 191 (59%) |                            -137 |    -0.91 |     -26,146 |          -9,502 |                -31,806 |
| every ordinary day together   |    941 |                                 16,262 |       620 of 941 (66%) |                             +12 |    +0.12 |     +11,262 |         -25,515 |                -88,281 |
| every day (row 43's gate)     |   1194 |                                 14,214 |      779 of 1194 (65%) |                            +117 |    +1.12 |    +139,759 |         -25,515 |                -91,843 |

What this table says: expiry days made Rs 508 a day (t 1.59) and ordinary days made Rs 12 (t 0.12); all 1,194 days made Rs 117 at t 1.12.
Row 43's one year made Rs +352 a day and Rs +1,482 on its 53 expiry days.

## (d) The cost of time: a bought straddle held one hour

One row is the days a given number of trading days before expiry; each cell is the average change in value of a long straddle (one lot each
of the call and put at the strike nearest the index at that hour) held one hour, in rupees a lot, before any charge: the price of time
itself, not a trade. The last column adds the costs.

| days to expiry                |   days |   09:30 |   10:30 |   11:30 |   12:30 |   13:30 |   14:30 (to 15:15, 45 min) |   all six, per day |   all six, luck-wobble |   all six, all in: charges and the measured spread |
|:------------------------------|-------:|--------:|--------:|--------:|--------:|--------:|---------------------------:|-------------------:|-----------------------:|---------------------------------------------------:|
| expiry day                    |    253 |    -167 |     -71 |    -224 |    -118 |    -315 |                       -356 |               -209 |                     48 |                                               -240 |
| 1 trading day before          |    252 |     -96 |    -166 |     -40 |     -29 |     -89 |                        -66 |                -81 |                     22 |                                               -130 |
| 2 trading days before         |    251 |     -79 |     +24 |      +4 |      +2 |     -35 |                       -144 |                -38 |                     25 |                                               -104 |
| 3 trading days before         |    248 |     -65 |     -33 |     -31 |     -58 |     +24 |                        -73 |                -39 |                     21 |                                               -112 |
| 4 or more trading days before |    192 |     -53 |     +35 |      +7 |     +19 |     -28 |                       -148 |                -29 |                     22 |                                               -107 |
| every ordinary day together   |    943 |     -75 |     -39 |     -16 |     -19 |     -33 |                       -105 |                -48 |                     11 |                                               -114 |

What this table says: held an hour, the straddle lost Rs 48 a lot on an ordinary day (Rs 24 an option) and lost Rs 209 on expiry day (Rs 104
an option); row 52's one year, at a fixed strike with the index move taken out, gave Rs 24 and Rs 96 an option.

The quarter-hour after 15:00 is far dearer than any hour here: at the 15:00 cell's own strikes the pair lost Rs 123 a lot in 9 minutes,
section (a).

## Which spread would erase each result

Every result above pays the half-spread (half the gap between the best buying and selling quotes, paid on every order) that row 62 measured
on NSE's own quotes for the trade's minutes and days to expiry: Rs 0.10 a unit on an ordinary day, Rs 0.075 the day before expiry, Rs 0.025
after 14:00 on expiry day. One row is one result.

- result: the trade, as in the sections above
- trades: how many trades it rests on
- measured half-spread paid, Rs a unit per side: the average over its trades of the half-spread at the entry minute and at the exit minute
- spread paid a trade, Rs a lot: that half-spread in rupees for one lot, on every leg, in and out
- profit per trade after cost, Rs: the average after the discount broker's charges and that spread
- t-stat: the average in luck-wobbles; beyond 2 is rarely luck
- half-spread that erases it, Rs a unit: the one even half-spread, paid on every leg in and out, at which the average would be zero (the break-even spread)

| result                                           |   trades |   measured half-spread paid, Rs a unit per side |   spread paid a trade, Rs a lot |   profit per trade after cost, Rs |   t-stat |   half-spread that erases it, Rs a unit |
|:-------------------------------------------------|---------:|------------------------------------------------:|--------------------------------:|----------------------------------:|---------:|----------------------------------------:|
| (a) put at 15:00 after a fall (graded)           |      554 |                                           0.079 |                              12 |                               +15 |    +0.47 |                                    0.18 |
| (a) the same at 15:01                            |      554 |                                           0.079 |                              12 |                               -51 |    -1.64 |           none: it loses with no spread |
| (a) control: call at 15:00 after a rise          |      642 |                                           0.079 |                              12 |                               -98 |    -3.29 |           none: it loses with no spread |
| (b) 15:00, 0.08%, last 15 minutes down           |      554 |                                           0.079 |                              12 |                               -12 |    -0.43 |                              under 0.01 |
| (b) 15:00, 0.12%, lower third of the day's range |      382 |                                           0.076 |                              11 |                               +17 |    +0.39 |                                    0.19 |
| (b) 15:00, 0.12%, last 60 minutes down           |      573 |                                           0.078 |                              12 |                               +11 |    +0.32 |                                    0.15 |
| (b) 10:30, 0.20%, every day                      |     1195 |                                           0.089 |                              13 |                               -84 |    -1.97 |           none: it loses with no spread |
| (c) straddle, every day (graded)                 |     1194 |                                           0.084 |                              25 |                              +117 |    +1.12 |                                    0.47 |
| (c) straddle, expiry days                        |      253 |                                           0.050 |                              15 |                              +508 |    +1.59 |                                    1.74 |
| (c) straddle, ordinary days                      |      941 |                                           0.093 |                              28 |                               +12 |    +0.12 |                                    0.13 |

What this table says: the graded 15:00 put paid about Rs 0.08 a unit a side and would survive a half-spread up to Rs 0.18; bought at 15:01
it loses with no spread at all. The straddle paid about Rs 0.08 and would survive up to Rs 0.47; at the measured spread neither graded
result clears t 2.

## What this is worth on the test capital

One row is a position size for the 15:00 rule. A bought option needs only its premium, about Rs 6,149 a lot on average here. Risk-managed is
the most lots whose worst losing run stays at or under 20% of capital; all-in is the most the premium allows. Profit is the window's monthly
average.

| size         |   lots |   premium paid, Rs |   profit per month, Rs |   worst single trade, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|-------------------:|-----------------------:|-------------------------:|-----------------------:|---------------------------------:|
| risk-managed |      6 |             36,894 |                   +875 |                  -14,522 |               -179,931 |                               18 |
| all-in       |    162 |            996,132 |                +23,637 |                 -392,087 |             -4,858,146 |                              486 |

What this table says: at 6 lots it earns about Rs 875 a month over 58 months, and the worst run cost Rs 179,931; all-in at 162 lots the same
run would cost 486% of capital.

## Verdict

(a) FAIL. Row 56 needs the 15:00 cell's profit after option cost above zero with t above 2 on real prices. On 554 trades it made Rs 15 a
trade at t 0.47, above zero but well within luck, and it would break even at a half-spread of Rs 0.18 a unit. Row 51's pass on the hit rate
stands; the money is not proven.

Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been measured.

For row 54's live test: the signal is known only when the 15:00 minute ends, so a real order fills after the 15:00 close. Bought at the
15:01 close the put loses even with no spread; only a fill at the 15:00 close itself faces the Rs 0.18 bar.

The sensitivity and the control point the same way: bought at 15:01 it lost Rs 51 a trade (t -1.64), and the call after a rise, where row 51
found no lean, lost Rs 98 (t -3.29), about what a bought at-the-money option pays for a few minutes after 15:00 with no edge.

(b) Three of the five cells made money, from Rs -84 to Rs +17 a trade; the best t-stat is 0.47, so none is proven.

(c) FAIL. Row 43's gate needs the straddle's profit per day after cost above zero with t above 2 on at least 120 days. On 1,194 days it made
Rs 117 a day at t 1.12. Expiry days made Rs 508 (t 1.59), where row 43's one year had Rs +1,482 a day.

(d), measured, not graded: an hour of the at-the-money straddle costs Rs 48 a lot on an ordinary day and Rs 209 on expiry day before
charges, Rs 114 and Rs 240 all in.

What no table here prices: whether an order fills at a minute's last trade, and a day whose quotes sit wider than row 62's median for that
minute and kind of day.

## The three things to take away

1. The 15:00 lean is real and the money is too thin to prove. On five years of real prices the index hit the target first on 62% of trades
that reached a level, but the bought put made Rs 15 a trade after cost (t 0.47), and lost Rs 51 bought a minute later (t -1.64).

2. The reason is the last quarter-hour's time value: after 15:00 an at-the-money option sheds about Rs 4.4 a minute on an ordinary day,
about 24 times what row 51's model assumed. That decay eats nearly all of what a 62% hit rate on a 1:1 target earns; the spread, Rs 12 a
trade, is the small part.

3. Row 43's intraday straddle leans positive over five years but is not proven: it made Rs 117 a day (t 1.12), most of it on expiry days, Rs
+508 a day at t 1.59. Earlier in the day time is cheap for a buyer: about Rs 24 an option an hour on an ordinary day, as row 52 found.
