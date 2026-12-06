# Step 9 - every case in one table (min days = 50)

2,789 trading days, 2015-01-12 to 2026-05-14.

G = open vs previous close, FLAT within +/-0.15%.  S = close vs same day's open, FLAT within +/-0.25%.  D = close vs previous close, FLAT within +/-0.25%.  X = GAP/SESSION.

**READ THIS BEFORE BELIEVING ANY ROW BELOW.** This script searches thousands of cases and reports the best ones, so it finds something even in data with no memory at all. Step 11 (12_null_benchmark.py) measures exactly what this same search produces from pure noise: on memoryless data with the same band shares it finds ~52 reliable cases and a largest edge of about 13 points, and on noise that also keeps the real volatility clustering it finds a largest edge of about 19 points. The largest edge in the real NIFTY data is 13.1 points. In other words the headline finding of this document is indistinguishable from noise, and the bar an edge must clear to mean anything is roughly 17 to 24 points, not 10. Treat every row here as a hypothesis to be tested on other data, never as a measured probability.

At today's close the next unknown event is tomorrow's gap. At 09:15 tomorrow it is tomorrow's session. Nothing here predicts past the next unknown event.

## What your FLAT thresholds did

The half-widths are a choice. This table shows the share of days each band captured, next to the typical size of that leg. Change them with --gap-flat / --sess-flat / --day-flat and re-run.

|           |   FLAT half-width % |    UP |   FLAT |    DN |   median |move| % |   std % |
|:----------|--------------------:|------:|-------:|------:|------------------:|--------:|
| G gap     |                0.15 | 50.13 |  29.44 | 20.44 |              0.27 |    0.64 |
| S session |                0.25 | 32.38 |  29.94 | 37.68 |              0.43 |    0.84 |
| D day     |                0.25 | 40.48 |  26.25 | 33.27 |              0.53 |    1.02 |

## Base rates - the same six events over all days, with no condition at all

Every 'edge vs base' below is measured against this table. Beating it is the only thing that counts.

| target   |   UP |   FLAT |   DN |   not UP |   not DN |   not FLAT |
|:---------|-----:|-------:|-----:|---------:|---------:|-----------:|
| G        | 50.1 |   29.4 | 20.4 |     49.9 |     79.6 |       70.6 |
| S        | 32.4 |   29.9 | 37.7 |     67.6 |     62.3 |       70.1 |
| D        | 40.5 |   26.2 | 33.3 |     59.5 |     66.7 |       73.8 |

## How many cases exist

| family   | asked at       | what is known                                  | predicts       |   cases possible |   cases that occurred |   cases with >= 50 days |
|:---------|:---------------|:-----------------------------------------------|:---------------|-----------------:|----------------------:|------------------------:|
| G0       | today's close  | nothing                                        | G(t+1) gap     |                1 |                     1 |                       1 |
| G1       | today's close  | today                                          | G(t+1) gap     |                9 |                     9 |                       9 |
| G2       | today's close  | yesterday + today                              | G(t+1) gap     |               81 |                    81 |                      16 |
| G3       | today's close  | 3 days: t-2, yesterday, today                  | G(t+1) gap     |              729 |                   647 |                       0 |
| S0       | 09:15 tomorrow | nothing + tomorrow's gap                       | S(t+1) session |                3 |                     3 |                       3 |
| S1       | 09:15 tomorrow | today + tomorrow's gap                         | S(t+1) session |               27 |                    27 |                      22 |
| S2       | 09:15 tomorrow | yesterday + today + tomorrow's gap             | S(t+1) session |              243 |                   241 |                       2 |
| S3       | 09:15 tomorrow | 3 days: t-2, yesterday, today + tomorrow's gap | S(t+1) session |             2187 |                  1316 |                       0 |

## What every column means

Read this once and every table below becomes readable. One ROW is one case: a set of things you already know. One COLUMN is one fact measured over the days that matched that case.

| column          | what it means                                                                                                                                                                                                                                                 |
|:----------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| condition       | What you know, in symbols. X(t) is today's label written GAP/SESSION; X(t-1) is yesterday's; G(t+1) is tomorrow's gap once you can see it.                                                                                                                    |
| in words        | The same thing in plain English.                                                                                                                                                                                                                              |
| n               | How many days in history matched this case. Every percentage in the row comes from these n days and nothing else, so this column decides how much the row is worth.                                                                                           |
| UP%, FLAT%, DN% | Of those n days, the share that ended in each band. The three always add up to 100%.                                                                                                                                                                          |
| not UP%         | FLAT% plus DN%: the move was anything except up. The number a call seller cares about.                                                                                                                                                                        |
| not DN%         | UP% plus FLAT%: anything except down. The number a put seller cares about.                                                                                                                                                                                    |
| not FLAT%       | UP% plus DN%: a big move, either direction. The number a straddle buyer cares about.                                                                                                                                                                          |
| best event      | Which of those six events came out strongest for this row, after allowing for how few days it was measured on.                                                                                                                                                |
| its P%          | The raw percentage of that best event. Never read this column on its own.                                                                                                                                                                                     |
| 95% low         | The cautious version of it, explained in the next section. Rank rows by this.                                                                                                                                                                                 |
| +/-             | How far the raw percentage could be off in either direction, from sample size alone.                                                                                                                                                                          |
| edge vs base    | The raw percentage minus the same event's rate across all days with no condition at all. This is the only column that says whether knowing the condition helped. Zero means it told you nothing, and a negative number means you would do better ignoring it. |

## What the '95% low' column means

A probability here is only a count: the case happened N times, and the event happened on some of them.
When N is small that fraction is unreliable. Toss a fair coin 3 times and getting 3 heads is common, but the raw number reads 100%.

**95% low** is the fix. It is the lowest true probability that could still comfortably have produced what we saw, at 95% confidence. Its textbook name is the Wilson score lower bound. Examples:

| seen | event happened | raw % | 95% low |
|---|---|---|---|
| 3 | 3 | 100.0 | 29.8 |
| 17 | 12 | 70.6 | 47.0 |
| 50 | 40 | 80.0 | 67.0 |
| 250 | 180 | 72.0 | 66.1 |
| 600 | 390 | 65.0 | 61.1 |

Read it as *the evidence supports at least this much*. Rank by this column, never by the raw percentage. It also makes any arbitrary minimum-days rule unnecessary, because a thin case is penalised automatically.

## Master table - 53 rows, every case seen on at least 50 day(s)

| family   | condition                             | in words                                                                     | predicting                                          |    n |   UP% |   FLAT% |   DN% |   not UP% |   not DN% |   not FLAT% | best event   |   its P% |   95% low |   +/- |   edge vs base |
|:---------|:--------------------------------------|:-----------------------------------------------------------------------------|:----------------------------------------------------|-----:|------:|--------:|------:|----------:|----------:|------------:|:-------------|---------:|----------:|------:|---------------:|
| G0       | (none)                                | nothing known                                                                | G(t+1) tomorrow's gap: open vs today's close        | 2789 |  50.1 |    29.4 |  20.4 |      49.9 |      79.6 |        70.6 | not DN       |     79.6 |      78.0 |   1.5 |            0.0 |
| G1       | X(t)=DN/DN                            | today: gap DN, session DN                                                    | G(t+1) tomorrow's gap: open vs today's close        |  213 |  50.7 |    22.5 |  26.8 |      49.3 |      73.2 |        77.5 | not FLAT     |     77.5 |      71.4 |   5.6 |            6.9 |
| G1       | X(t)=DN/FLAT                          | today: gap DN, session FLAT                                                  | G(t+1) tomorrow's gap: open vs today's close        |  154 |  50.6 |    28.6 |  20.8 |      49.4 |      79.2 |        71.4 | not DN       |     79.2 |      72.1 |   6.4 |           -0.3 |
| G1       | X(t)=DN/UP                            | today: gap DN, session UP                                                    | G(t+1) tomorrow's gap: open vs today's close        |  203 |  52.7 |    30.0 |  17.2 |      47.3 |      82.8 |        70.0 | not DN       |     82.8 |      77.0 |   5.2 |            3.2 |
| G1       | X(t)=FLAT/DN                          | today: gap FLAT, session DN                                                  | G(t+1) tomorrow's gap: open vs today's close        |  308 |  44.8 |    31.2 |  24.0 |      55.2 |      76.0 |        68.8 | not DN       |     76.0 |      70.9 |   4.8 |           -3.6 |
| G1       | X(t)=FLAT/FLAT                        | today: gap FLAT, session FLAT                                                | G(t+1) tomorrow's gap: open vs today's close        |  261 |  46.4 |    33.3 |  20.3 |      53.6 |      79.7 |        66.7 | not DN       |     79.7 |      74.4 |   4.9 |            0.1 |
| G1       | X(t)=FLAT/UP                          | today: gap FLAT, session UP                                                  | G(t+1) tomorrow's gap: open vs today's close        |  252 |  51.2 |    34.1 |  14.7 |      48.8 |      85.3 |        65.9 | not DN       |     85.3 |      80.4 |   4.4 |            5.8 |
| G1       | X(t)=UP/DN                            | today: gap UP, session DN                                                    | G(t+1) tomorrow's gap: open vs today's close        |  530 |  44.0 |    29.1 |  27.0 |      56.0 |      73.0 |        70.9 | not DN       |     73.0 |      69.1 |   3.8 |           -6.5 |
| G1       | X(t)=UP/FLAT                          | today: gap UP, session FLAT                                                  | G(t+1) tomorrow's gap: open vs today's close        |  420 |  52.4 |    32.4 |  15.2 |      47.6 |      84.8 |        67.6 | not DN       |     84.8 |      81.0 |   3.4 |            5.2 |
| G1       | X(t)=UP/UP                            | today: gap UP, session UP                                                    | G(t+1) tomorrow's gap: open vs today's close        |  447 |  59.1 |    24.2 |  16.8 |      40.9 |      83.2 |        75.8 | not DN       |     83.2 |      79.5 |   3.5 |            3.7 |
| G2       | X(t-1)=DN/UP, X(t)=UP/DN              | yesterday: gap DN, session UP; today: gap UP, session DN                     | G(t+1) tomorrow's gap: open vs today's close        |   52 |  51.9 |    25.0 |  23.1 |      48.1 |      76.9 |        75.0 | not DN       |     76.9 |      63.9 |  11.5 |           -2.6 |
| G2       | X(t-1)=FLAT/DN, X(t)=UP/DN            | yesterday: gap FLAT, session DN; today: gap UP, session DN                   | G(t+1) tomorrow's gap: open vs today's close        |   57 |  43.9 |    21.1 |  35.1 |      56.1 |      64.9 |        78.9 | not FLAT     |     78.9 |      66.7 |  10.6 |            8.4 |
| G2       | X(t-1)=UP/DN, X(t)=DN/DN              | yesterday: gap UP, session DN; today: gap DN, session DN                     | G(t+1) tomorrow's gap: open vs today's close        |   50 |  54.0 |    26.0 |  20.0 |      46.0 |      80.0 |        74.0 | not DN       |     80.0 |      67.0 |  11.1 |            0.4 |
| G2       | X(t-1)=UP/DN, X(t)=DN/UP              | yesterday: gap UP, session DN; today: gap DN, session UP                     | G(t+1) tomorrow's gap: open vs today's close        |   53 |  54.7 |    32.1 |  13.2 |      45.3 |      86.8 |        67.9 | not DN       |     86.8 |      75.2 |   9.1 |            7.2 |
| G2       | X(t-1)=UP/DN, X(t)=FLAT/DN            | yesterday: gap UP, session DN; today: gap FLAT, session DN                   | G(t+1) tomorrow's gap: open vs today's close        |   57 |  50.9 |    31.6 |  17.5 |      49.1 |      82.5 |        68.4 | not DN       |     82.5 |      70.6 |   9.9 |            2.9 |
| G2       | X(t-1)=UP/DN, X(t)=FLAT/UP            | yesterday: gap UP, session DN; today: gap FLAT, session UP                   | G(t+1) tomorrow's gap: open vs today's close        |   56 |  42.9 |    35.7 |  21.4 |      57.1 |      78.6 |        64.3 | not DN       |     78.6 |      66.2 |  10.7 |           -1.0 |
| G2       | X(t-1)=UP/DN, X(t)=UP/DN              | yesterday: gap UP, session DN; today: gap UP, session DN                     | G(t+1) tomorrow's gap: open vs today's close        |   81 |  34.6 |    39.5 |  25.9 |      65.4 |      74.1 |        60.5 | not DN       |     74.1 |      63.6 |   9.5 |           -5.5 |
| G2       | X(t-1)=UP/DN, X(t)=UP/FLAT            | yesterday: gap UP, session DN; today: gap UP, session FLAT                   | G(t+1) tomorrow's gap: open vs today's close        |   56 |  51.8 |    30.4 |  17.9 |      48.2 |      82.1 |        69.6 | not DN       |     82.1 |      70.2 |  10.0 |            2.6 |
| G2       | X(t-1)=UP/DN, X(t)=UP/UP              | yesterday: gap UP, session DN; today: gap UP, session UP                     | G(t+1) tomorrow's gap: open vs today's close        |   96 |  61.5 |    25.0 |  13.5 |      38.5 |      86.5 |        75.0 | not DN       |     86.5 |      78.2 |   6.8 |            6.9 |
| G2       | X(t-1)=UP/FLAT, X(t)=FLAT/FLAT        | yesterday: gap UP, session FLAT; today: gap FLAT, session FLAT               | G(t+1) tomorrow's gap: open vs today's close        |   57 |  49.1 |    28.1 |  22.8 |      50.9 |      77.2 |        71.9 | not DN       |     77.2 |      64.8 |  10.9 |           -2.4 |
| G2       | X(t-1)=UP/FLAT, X(t)=UP/DN            | yesterday: gap UP, session FLAT; today: gap UP, session DN                   | G(t+1) tomorrow's gap: open vs today's close        |   85 |  48.2 |    29.4 |  22.4 |      51.8 |      77.6 |        70.6 | not DN       |     77.6 |      67.7 |   8.9 |           -1.9 |
| G2       | X(t-1)=UP/FLAT, X(t)=UP/FLAT          | yesterday: gap UP, session FLAT; today: gap UP, session FLAT                 | G(t+1) tomorrow's gap: open vs today's close        |   78 |  44.9 |    41.0 |  14.1 |      55.1 |      85.9 |        59.0 | not DN       |     85.9 |      76.5 |   7.7 |            6.3 |
| G2       | X(t-1)=UP/FLAT, X(t)=UP/UP            | yesterday: gap UP, session FLAT; today: gap UP, session UP                   | G(t+1) tomorrow's gap: open vs today's close        |   57 |  59.6 |    29.8 |  10.5 |      40.4 |      89.5 |        70.2 | not DN       |     89.5 |      78.9 |   8.0 |            9.9 |
| G2       | X(t-1)=UP/UP, X(t)=UP/DN              | yesterday: gap UP, session UP; today: gap UP, session DN                     | G(t+1) tomorrow's gap: open vs today's close        |   87 |  44.8 |    28.7 |  26.4 |      55.2 |      73.6 |        71.3 | not DN       |     73.6 |      63.4 |   9.3 |           -6.0 |
| G2       | X(t-1)=UP/UP, X(t)=UP/FLAT            | yesterday: gap UP, session UP; today: gap UP, session FLAT                   | G(t+1) tomorrow's gap: open vs today's close        |  103 |  48.5 |    39.8 |  11.7 |      51.5 |      88.3 |        60.2 | not DN       |     88.3 |      80.7 |   6.2 |            8.8 |
| G2       | X(t-1)=UP/UP, X(t)=UP/UP              | yesterday: gap UP, session UP; today: gap UP, session UP                     | G(t+1) tomorrow's gap: open vs today's close        |   74 |  58.1 |    23.0 |  18.9 |      41.9 |      81.1 |        77.0 | not DN       |     81.1 |      70.7 |   8.9 |            1.5 |
| S0       | G(t+1)=DN                             | tomorrow: gap DN                                                             | S(t+1) tomorrow's session: close vs tomorrow's open |  570 |  35.6 |    27.0 |  37.4 |      64.4 |      62.6 |        73.0 | not FLAT     |     73.0 |      69.2 |   3.6 |            2.9 |
| S0       | G(t+1)=FLAT                           | tomorrow: gap FLAT                                                           | S(t+1) tomorrow's session: close vs tomorrow's open |  821 |  30.7 |    31.8 |  37.5 |      69.3 |      62.5 |        68.2 | not UP       |     69.3 |      66.1 |   3.2 |            1.7 |
| S0       | G(t+1)=UP                             | tomorrow: gap UP                                                             | S(t+1) tomorrow's session: close vs tomorrow's open | 1398 |  32.0 |    30.0 |  37.9 |      68.0 |      62.1 |        70.0 | not FLAT     |     70.0 |      67.5 |   2.4 |           -0.1 |
| S1       | X(t)=DN/DN, G(t+1)=DN                 | today: gap DN, session DN; tomorrow: gap DN                                  | S(t+1) tomorrow's session: close vs tomorrow's open |   57 |  38.6 |    22.8 |  38.6 |      61.4 |      61.4 |        77.2 | not FLAT     |     77.2 |      64.8 |  10.9 |            7.1 |
| S1       | X(t)=DN/DN, G(t+1)=UP                 | today: gap DN, session DN; tomorrow: gap UP                                  | S(t+1) tomorrow's session: close vs tomorrow's open |  108 |  36.1 |    22.2 |  41.7 |      63.9 |      58.3 |        77.8 | not FLAT     |     77.8 |      69.1 |   7.8 |            7.7 |
| S1       | X(t)=DN/FLAT, G(t+1)=UP               | today: gap DN, session FLAT; tomorrow: gap UP                                | S(t+1) tomorrow's session: close vs tomorrow's open |   78 |  32.1 |    20.5 |  47.4 |      67.9 |      52.6 |        79.5 | not FLAT     |     79.5 |      69.2 |   9.0 |            9.4 |
| S1       | X(t)=DN/UP, G(t+1)=FLAT               | today: gap DN, session UP; tomorrow: gap FLAT                                | S(t+1) tomorrow's session: close vs tomorrow's open |   61 |  31.1 |    18.0 |  50.8 |      68.9 |      49.2 |        82.0 | not FLAT     |     82.0 |      70.5 |   9.6 |           11.9 |
| S1       | X(t)=DN/UP, G(t+1)=UP                 | today: gap DN, session UP; tomorrow: gap UP                                  | S(t+1) tomorrow's session: close vs tomorrow's open |  107 |  34.6 |    16.8 |  48.6 |      65.4 |      51.4 |        83.2 | not FLAT     |     83.2 |      75.0 |   7.1 |           13.1 |
| S1       | X(t)=FLAT/DN, G(t+1)=DN               | today: gap FLAT, session DN; tomorrow: gap DN                                | S(t+1) tomorrow's session: close vs tomorrow's open |   74 |  31.1 |    32.4 |  36.5 |      68.9 |      63.5 |        67.6 | not UP       |     68.9 |      57.7 |  10.5 |            1.3 |
| S1       | X(t)=FLAT/DN, G(t+1)=FLAT             | today: gap FLAT, session DN; tomorrow: gap FLAT                              | S(t+1) tomorrow's session: close vs tomorrow's open |   96 |  28.1 |    30.2 |  41.7 |      71.9 |      58.3 |        69.8 | not UP       |     71.9 |      62.2 |   9.0 |            4.3 |
| S1       | X(t)=FLAT/DN, G(t+1)=UP               | today: gap FLAT, session DN; tomorrow: gap UP                                | S(t+1) tomorrow's session: close vs tomorrow's open |  138 |  34.8 |    23.9 |  41.3 |      65.2 |      58.7 |        76.1 | not FLAT     |     76.1 |      68.3 |   7.1 |            6.0 |
| S1       | X(t)=FLAT/FLAT, G(t+1)=DN             | today: gap FLAT, session FLAT; tomorrow: gap DN                              | S(t+1) tomorrow's session: close vs tomorrow's open |   53 |  37.7 |    26.4 |  35.8 |      62.3 |      64.2 |        73.6 | not FLAT     |     73.6 |      60.4 |  11.9 |            3.5 |
| S1       | X(t)=FLAT/FLAT, G(t+1)=FLAT           | today: gap FLAT, session FLAT; tomorrow: gap FLAT                            | S(t+1) tomorrow's session: close vs tomorrow's open |   87 |  36.8 |    35.6 |  27.6 |      63.2 |      72.4 |        64.4 | not DN       |     72.4 |      62.2 |   9.4 |           10.1 |
| S1       | X(t)=FLAT/FLAT, G(t+1)=UP             | today: gap FLAT, session FLAT; tomorrow: gap UP                              | S(t+1) tomorrow's session: close vs tomorrow's open |  121 |  31.4 |    37.2 |  31.4 |      68.6 |      68.6 |        62.8 | not UP       |     68.6 |      59.9 |   8.3 |            1.0 |
| S1       | X(t)=FLAT/UP, G(t+1)=FLAT             | today: gap FLAT, session UP; tomorrow: gap FLAT                              | S(t+1) tomorrow's session: close vs tomorrow's open |   86 |  26.7 |    32.6 |  40.7 |      73.3 |      59.3 |        67.4 | not UP       |     73.3 |      63.1 |   9.4 |            5.6 |
| S1       | X(t)=FLAT/UP, G(t+1)=UP               | today: gap FLAT, session UP; tomorrow: gap UP                                | S(t+1) tomorrow's session: close vs tomorrow's open |  129 |  26.4 |    36.4 |  37.2 |      73.6 |      62.8 |        63.6 | not UP       |     73.6 |      65.4 |   7.6 |            6.0 |
| S1       | X(t)=UP/DN, G(t+1)=DN                 | today: gap UP, session DN; tomorrow: gap DN                                  | S(t+1) tomorrow's session: close vs tomorrow's open |  143 |  37.1 |    28.0 |  35.0 |      62.9 |      65.0 |        72.0 | not FLAT     |     72.0 |      64.2 |   7.4 |            2.0 |
| S1       | X(t)=UP/DN, G(t+1)=FLAT               | today: gap UP, session DN; tomorrow: gap FLAT                                | S(t+1) tomorrow's session: close vs tomorrow's open |  154 |  36.4 |    26.6 |  37.0 |      63.6 |      63.0 |        73.4 | not FLAT     |     73.4 |      65.9 |   7.0 |            3.3 |
| S1       | X(t)=UP/DN, G(t+1)=UP                 | today: gap UP, session DN; tomorrow: gap UP                                  | S(t+1) tomorrow's session: close vs tomorrow's open |  233 |  41.2 |    24.0 |  34.8 |      58.8 |      65.2 |        76.0 | not FLAT     |     76.0 |      70.1 |   5.5 |            5.9 |
| S1       | X(t)=UP/FLAT, G(t+1)=DN               | today: gap UP, session FLAT; tomorrow: gap DN                                | S(t+1) tomorrow's session: close vs tomorrow's open |   64 |  40.6 |    28.1 |  31.2 |      59.4 |      68.8 |        71.9 | not FLAT     |     71.9 |      59.9 |  11.0 |            1.8 |
| S1       | X(t)=UP/FLAT, G(t+1)=FLAT             | today: gap UP, session FLAT; tomorrow: gap FLAT                              | S(t+1) tomorrow's session: close vs tomorrow's open |  136 |  23.5 |    41.9 |  34.6 |      76.5 |      65.4 |        58.1 | not UP       |     76.5 |      68.7 |   7.1 |            8.8 |
| S1       | X(t)=UP/FLAT, G(t+1)=UP               | today: gap UP, session FLAT; tomorrow: gap UP                                | S(t+1) tomorrow's session: close vs tomorrow's open |  220 |  25.9 |    35.5 |  38.6 |      74.1 |      61.4 |        64.5 | not UP       |     74.1 |      67.9 |   5.8 |            6.5 |
| S1       | X(t)=UP/UP, G(t+1)=DN                 | today: gap UP, session UP; tomorrow: gap DN                                  | S(t+1) tomorrow's session: close vs tomorrow's open |   75 |  34.7 |    22.7 |  42.7 |      65.3 |      57.3 |        77.3 | not FLAT     |     77.3 |      66.7 |   9.5 |            7.3 |
| S1       | X(t)=UP/UP, G(t+1)=FLAT               | today: gap UP, session UP; tomorrow: gap FLAT                                | S(t+1) tomorrow's session: close vs tomorrow's open |  108 |  33.3 |    38.0 |  28.7 |      66.7 |      71.3 |        62.0 | not DN       |     71.3 |      62.1 |   8.5 |            9.0 |
| S1       | X(t)=UP/UP, G(t+1)=UP                 | today: gap UP, session UP; tomorrow: gap UP                                  | S(t+1) tomorrow's session: close vs tomorrow's open |  264 |  28.0 |    39.0 |  33.0 |      72.0 |      67.0 |        61.0 | not UP       |     72.0 |      66.3 |   5.4 |            4.3 |
| S2       | X(t-1)=UP/DN, X(t)=UP/UP, G(t+1)=UP   | yesterday: gap UP, session DN; today: gap UP, session UP; tomorrow: gap UP   | S(t+1) tomorrow's session: close vs tomorrow's open |   59 |  32.2 |    39.0 |  28.8 |      67.8 |      71.2 |        61.0 | not DN       |     71.2 |      58.6 |  11.6 |            8.9 |
| S2       | X(t-1)=UP/UP, X(t)=UP/FLAT, G(t+1)=UP | yesterday: gap UP, session UP; today: gap UP, session FLAT; tomorrow: gap UP | S(t+1) tomorrow's session: close vs tomorrow's open |   50 |  22.0 |    32.0 |  46.0 |      78.0 |      54.0 |        68.0 | not UP       |     78.0 |      64.8 |  11.5 |           10.4 |

## Ranked by 95% low (Wilson lower bound) - the trustworthy ranking, compound events included

| in words                                                     | predicting                                          |    n | best event   |   its P% |   95% low |   edge vs base |
|:-------------------------------------------------------------|:----------------------------------------------------|-----:|:-------------|---------:|----------:|---------------:|
| today: gap UP, session FLAT                                  | G(t+1) tomorrow's gap: open vs today's close        |  420 | not DN       |     84.8 |      81.0 |            5.2 |
| yesterday: gap UP, session UP; today: gap UP, session FLAT   | G(t+1) tomorrow's gap: open vs today's close        |  103 | not DN       |     88.3 |      80.7 |            8.8 |
| today: gap FLAT, session UP                                  | G(t+1) tomorrow's gap: open vs today's close        |  252 | not DN       |     85.3 |      80.4 |            5.8 |
| today: gap UP, session UP                                    | G(t+1) tomorrow's gap: open vs today's close        |  447 | not DN       |     83.2 |      79.5 |            3.7 |
| yesterday: gap UP, session FLAT; today: gap UP, session UP   | G(t+1) tomorrow's gap: open vs today's close        |   57 | not DN       |     89.5 |      78.9 |            9.9 |
| yesterday: gap UP, session DN; today: gap UP, session UP     | G(t+1) tomorrow's gap: open vs today's close        |   96 | not DN       |     86.5 |      78.2 |            6.9 |
| nothing known                                                | G(t+1) tomorrow's gap: open vs today's close        | 2789 | not DN       |     79.6 |      78.0 |            0.0 |
| today: gap DN, session UP                                    | G(t+1) tomorrow's gap: open vs today's close        |  203 | not DN       |     82.8 |      77.0 |            3.2 |
| yesterday: gap UP, session FLAT; today: gap UP, session FLAT | G(t+1) tomorrow's gap: open vs today's close        |   78 | not DN       |     85.9 |      76.5 |            6.3 |
| yesterday: gap UP, session DN; today: gap DN, session UP     | G(t+1) tomorrow's gap: open vs today's close        |   53 | not DN       |     86.8 |      75.2 |            7.2 |
| today: gap DN, session UP; tomorrow: gap UP                  | S(t+1) tomorrow's session: close vs tomorrow's open |  107 | not FLAT     |     83.2 |      75.0 |           13.1 |
| today: gap FLAT, session FLAT                                | G(t+1) tomorrow's gap: open vs today's close        |  261 | not DN       |     79.7 |      74.4 |            0.1 |
| today: gap DN, session FLAT                                  | G(t+1) tomorrow's gap: open vs today's close        |  154 | not DN       |     79.2 |      72.1 |           -0.3 |
| today: gap DN, session DN                                    | G(t+1) tomorrow's gap: open vs today's close        |  213 | not FLAT     |     77.5 |      71.4 |            6.9 |
| today: gap FLAT, session DN                                  | G(t+1) tomorrow's gap: open vs today's close        |  308 | not DN       |     76.0 |      70.9 |           -3.6 |
| yesterday: gap UP, session UP; today: gap UP, session UP     | G(t+1) tomorrow's gap: open vs today's close        |   74 | not DN       |     81.1 |      70.7 |            1.5 |
| yesterday: gap UP, session DN; today: gap FLAT, session DN   | G(t+1) tomorrow's gap: open vs today's close        |   57 | not DN       |     82.5 |      70.6 |            2.9 |
| today: gap DN, session UP; tomorrow: gap FLAT                | S(t+1) tomorrow's session: close vs tomorrow's open |   61 | not FLAT     |     82.0 |      70.5 |           11.9 |
| yesterday: gap UP, session DN; today: gap UP, session FLAT   | G(t+1) tomorrow's gap: open vs today's close        |   56 | not DN       |     82.1 |      70.2 |            2.6 |
| today: gap UP, session DN; tomorrow: gap UP                  | S(t+1) tomorrow's session: close vs tomorrow's open |  233 | not FLAT     |     76.0 |      70.1 |            5.9 |

## Ranked by edge vs base - the cases that actually beat doing nothing

| in words                                                                     | predicting                                          |   n | best event   |   its P% |   95% low |   edge vs base |
|:-----------------------------------------------------------------------------|:----------------------------------------------------|----:|:-------------|---------:|----------:|---------------:|
| today: gap DN, session UP; tomorrow: gap UP                                  | S(t+1) tomorrow's session: close vs tomorrow's open | 107 | not FLAT     |     83.2 |      75.0 |           13.1 |
| today: gap DN, session UP; tomorrow: gap FLAT                                | S(t+1) tomorrow's session: close vs tomorrow's open |  61 | not FLAT     |     82.0 |      70.5 |           11.9 |
| yesterday: gap UP, session UP; today: gap UP, session FLAT; tomorrow: gap UP | S(t+1) tomorrow's session: close vs tomorrow's open |  50 | not UP       |     78.0 |      64.8 |           10.4 |
| today: gap FLAT, session FLAT; tomorrow: gap FLAT                            | S(t+1) tomorrow's session: close vs tomorrow's open |  87 | not DN       |     72.4 |      62.2 |           10.1 |
| yesterday: gap UP, session FLAT; today: gap UP, session UP                   | G(t+1) tomorrow's gap: open vs today's close        |  57 | not DN       |     89.5 |      78.9 |            9.9 |
| today: gap DN, session FLAT; tomorrow: gap UP                                | S(t+1) tomorrow's session: close vs tomorrow's open |  78 | not FLAT     |     79.5 |      69.2 |            9.4 |
| today: gap UP, session UP; tomorrow: gap FLAT                                | S(t+1) tomorrow's session: close vs tomorrow's open | 108 | not DN       |     71.3 |      62.1 |            9.0 |
| yesterday: gap UP, session DN; today: gap UP, session UP; tomorrow: gap UP   | S(t+1) tomorrow's session: close vs tomorrow's open |  59 | not DN       |     71.2 |      58.6 |            8.9 |
| today: gap UP, session FLAT; tomorrow: gap FLAT                              | S(t+1) tomorrow's session: close vs tomorrow's open | 136 | not UP       |     76.5 |      68.7 |            8.8 |
| yesterday: gap UP, session UP; today: gap UP, session FLAT                   | G(t+1) tomorrow's gap: open vs today's close        | 103 | not DN       |     88.3 |      80.7 |            8.8 |
| yesterday: gap FLAT, session DN; today: gap UP, session DN                   | G(t+1) tomorrow's gap: open vs today's close        |  57 | not FLAT     |     78.9 |      66.7 |            8.4 |
| today: gap DN, session DN; tomorrow: gap UP                                  | S(t+1) tomorrow's session: close vs tomorrow's open | 108 | not FLAT     |     77.8 |      69.1 |            7.7 |
| today: gap UP, session UP; tomorrow: gap DN                                  | S(t+1) tomorrow's session: close vs tomorrow's open |  75 | not FLAT     |     77.3 |      66.7 |            7.3 |
| yesterday: gap UP, session DN; today: gap DN, session UP                     | G(t+1) tomorrow's gap: open vs today's close        |  53 | not DN       |     86.8 |      75.2 |            7.2 |
| today: gap DN, session DN; tomorrow: gap DN                                  | S(t+1) tomorrow's session: close vs tomorrow's open |  57 | not FLAT     |     77.2 |      64.8 |            7.1 |
| today: gap DN, session DN                                                    | G(t+1) tomorrow's gap: open vs today's close        | 213 | not FLAT     |     77.5 |      71.4 |            6.9 |
| yesterday: gap UP, session DN; today: gap UP, session UP                     | G(t+1) tomorrow's gap: open vs today's close        |  96 | not DN       |     86.5 |      78.2 |            6.9 |
| today: gap UP, session FLAT; tomorrow: gap UP                                | S(t+1) tomorrow's session: close vs tomorrow's open | 220 | not UP       |     74.1 |      67.9 |            6.5 |
| yesterday: gap UP, session FLAT; today: gap UP, session FLAT                 | G(t+1) tomorrow's gap: open vs today's close        |  78 | not DN       |     85.9 |      76.5 |            6.3 |
| today: gap FLAT, session DN; tomorrow: gap UP                                | S(t+1) tomorrow's session: close vs tomorrow's open | 138 | not FLAT     |     76.1 |      68.3 |            6.0 |

## Ranked by raw probability - what a naive scan would pick, shown for comparison

Read the n and 95% low columns beside each raw percentage before believing any of it.

| in words                                                     | predicting                                          |    n | best event   |   its P% |   95% low |   edge vs base |
|:-------------------------------------------------------------|:----------------------------------------------------|-----:|:-------------|---------:|----------:|---------------:|
| yesterday: gap UP, session FLAT; today: gap UP, session UP   | G(t+1) tomorrow's gap: open vs today's close        |   57 | not DN       |     89.5 |      78.9 |            9.9 |
| yesterday: gap UP, session UP; today: gap UP, session FLAT   | G(t+1) tomorrow's gap: open vs today's close        |  103 | not DN       |     88.3 |      80.7 |            8.8 |
| yesterday: gap UP, session DN; today: gap DN, session UP     | G(t+1) tomorrow's gap: open vs today's close        |   53 | not DN       |     86.8 |      75.2 |            7.2 |
| yesterday: gap UP, session DN; today: gap UP, session UP     | G(t+1) tomorrow's gap: open vs today's close        |   96 | not DN       |     86.5 |      78.2 |            6.9 |
| yesterday: gap UP, session FLAT; today: gap UP, session FLAT | G(t+1) tomorrow's gap: open vs today's close        |   78 | not DN       |     85.9 |      76.5 |            6.3 |
| today: gap FLAT, session UP                                  | G(t+1) tomorrow's gap: open vs today's close        |  252 | not DN       |     85.3 |      80.4 |            5.8 |
| today: gap UP, session FLAT                                  | G(t+1) tomorrow's gap: open vs today's close        |  420 | not DN       |     84.8 |      81.0 |            5.2 |
| today: gap UP, session UP                                    | G(t+1) tomorrow's gap: open vs today's close        |  447 | not DN       |     83.2 |      79.5 |            3.7 |
| today: gap DN, session UP; tomorrow: gap UP                  | S(t+1) tomorrow's session: close vs tomorrow's open |  107 | not FLAT     |     83.2 |      75.0 |           13.1 |
| today: gap DN, session UP                                    | G(t+1) tomorrow's gap: open vs today's close        |  203 | not DN       |     82.8 |      77.0 |            3.2 |
| yesterday: gap UP, session DN; today: gap FLAT, session DN   | G(t+1) tomorrow's gap: open vs today's close        |   57 | not DN       |     82.5 |      70.6 |            2.9 |
| yesterday: gap UP, session DN; today: gap UP, session FLAT   | G(t+1) tomorrow's gap: open vs today's close        |   56 | not DN       |     82.1 |      70.2 |            2.6 |
| today: gap DN, session UP; tomorrow: gap FLAT                | S(t+1) tomorrow's session: close vs tomorrow's open |   61 | not FLAT     |     82.0 |      70.5 |           11.9 |
| yesterday: gap UP, session UP; today: gap UP, session UP     | G(t+1) tomorrow's gap: open vs today's close        |   74 | not DN       |     81.1 |      70.7 |            1.5 |
| yesterday: gap UP, session DN; today: gap DN, session DN     | G(t+1) tomorrow's gap: open vs today's close        |   50 | not DN       |     80.0 |      67.0 |            0.4 |
| today: gap FLAT, session FLAT                                | G(t+1) tomorrow's gap: open vs today's close        |  261 | not DN       |     79.7 |      74.4 |            0.1 |
| nothing known                                                | G(t+1) tomorrow's gap: open vs today's close        | 2789 | not DN       |     79.6 |      78.0 |            0.0 |
| today: gap DN, session FLAT; tomorrow: gap UP                | S(t+1) tomorrow's session: close vs tomorrow's open |   78 | not FLAT     |     79.5 |      69.2 |            9.4 |
| today: gap DN, session FLAT                                  | G(t+1) tomorrow's gap: open vs today's close        |  154 | not DN       |     79.2 |      72.1 |           -0.3 |
| yesterday: gap FLAT, session DN; today: gap UP, session DN   | G(t+1) tomorrow's gap: open vs today's close        |   57 | not FLAT     |     78.9 |      66.7 |            8.4 |
