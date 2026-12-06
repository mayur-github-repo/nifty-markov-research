# Step 10 - forward test on unseen data

## What this test is and what data it uses

Training period: 2015-01-05 to 2026-05-15, 2,796 days. Every probability in steps 1-9 was measured on data ending 2026-05-15.

Forward period: 2026-05-18 to 2026-09-09, 81 days. No earlier step in this project has ever seen these days.

Both periods use the same source, Yahoo Finance daily bars for ^NSEI, so the comparison is apples to apples. Bands: gap FLAT within +/-0.15%, session and day FLAT within +/-0.25%.

Data-source reference: on the 2,786 overlapping days the Kaggle minute-bar prices used in steps 1-9 and these Yahoo prices correlate 0.981 on the gap and 0.994 on the session, with the same means, but they assign a different gap band on about 11% of days. That is why the training numbers here differ slightly from the ones in step 9, and why both periods had to be recomputed from one source.

SAMPLE SIZE WARNING, read this before any table below: the forward period is 81 days. A case that occurs on 4% of days appears about 3 times in it. That is enough to test the base rates and the table as a whole, and not enough to test any individual case. Nothing below can confirm a single case; the most it can do is refute one.

## Test 1 - did the plain base rates hold up?

Each row is one measurement. 'train %' is the share of days in that band from 2015 to the split date. 'forward %' is the same share over the forward days. 'p-value' asks how surprising the forward count would be if the training probability were still the true one: below 0.05 means the forward data really does disagree. 'forward +/-' is how wide the forward estimate itself is, given only 82 days.

| measurement     |   train % |   forward % |   forward days |   forward count |   change pts |   forward +/- |   p-value | verdict    |
|:----------------|----------:|------------:|---------------:|----------------:|-------------:|--------------:|----------:|:-----------|
| gap is UP       |     49.61 |       34.57 |             81 |              28 |       -15.04 |         10.36 |      0.01 | DIFFERENT  |
| gap is FLAT     |     29.18 |       37.04 |             81 |              30 |         7.85 |         10.52 |      0.14 | consistent |
| gap is DN       |     21.21 |       28.40 |             81 |              23 |         7.19 |          9.82 |      0.13 | consistent |
| session is UP   |     32.33 |       25.93 |             81 |              21 |        -6.41 |          9.54 |      0.24 | consistent |
| session is FLAT |     30.11 |       41.98 |             81 |              34 |        11.86 |         10.75 |      0.03 | DIFFERENT  |
| session is DN   |     37.55 |       32.10 |             81 |              26 |        -5.45 |         10.17 |      0.36 | consistent |
| day is UP       |     40.02 |       32.10 |             81 |              26 |        -7.92 |         10.17 |      0.17 | consistent |
| day is FLAT     |     26.93 |       33.33 |             81 |              27 |         6.40 |         10.27 |      0.21 | consistent |
| day is DN       |     33.05 |       34.57 |             81 |              28 |         1.52 |         10.36 |      0.81 | consistent |


The p-values above assume the training probability is a fixed constant and every day is independent. Neither is true of a market. The fairer question is whether the forward value is unusual compared with every other 81-day stretch in history. 'percentile' is where the forward value falls among those stretches: 50 is dead typical, below 5 or above 95 is genuinely unusual.

| measurement     |   forward % |   lowest in 2716 windows |   5th pct |   median |   95th pct |   highest |   percentile | verdict          |
|:----------------|------------:|-------------------------:|----------:|---------:|-----------:|----------:|-------------:|:-----------------|
| gap is UP       |        34.6 |                     24.7 |      32.1 |     50.6 |       64.2 |      71.6 |          5.7 | normal variation |
| gap is FLAT     |        37.0 |                      4.9 |      11.1 |     29.6 |       44.4 |      56.8 |         79.1 | normal variation |
| gap is DN       |        28.4 |                      8.6 |      11.1 |     19.8 |       35.8 |      44.4 |         81.7 | normal variation |
| session is UP   |        25.9 |                     17.3 |      22.2 |     32.1 |       40.7 |      46.9 |         10.5 | normal variation |
| session is FLAT |        42.0 |                      4.9 |      18.5 |     29.6 |       43.2 |      54.3 |         89.9 | normal variation |
| session is DN   |        32.1 |                     18.5 |      27.2 |     37.0 |       48.1 |      58.0 |         14.5 | normal variation |
| day is UP       |        32.1 |                     28.4 |      32.1 |     39.5 |       50.6 |      61.7 |          4.1 | unusual          |
| day is FLAT     |        33.3 |                      8.6 |      14.8 |     27.2 |       42.0 |      48.1 |         78.5 | normal variation |
| day is DN       |        34.6 |                     16.0 |      21.0 |     33.3 |       45.7 |      54.3 |         54.7 | normal variation |

Where the two tables disagree, believe this one. A measure that has ranged from 24.7% to 71.6% across history has not 'broken' because one 81-day stretch came in at 34.6%.

Mean moves, train vs forward: gap +0.113% vs +0.026%, session -0.070% vs -0.034%, day +0.042% vs -0.009%.

## Test 2 - does the case table beat just using the base rate?

This is the only test that uses all forward days at once, so it is the one with real power. For every forward day we look up what the training data predicted for that day's condition, then score how surprised the prediction was by what actually happened. 'log loss' and 'Brier' are both error scores: LOWER IS BETTER. The base-rate row is the benchmark that ignores all conditions. A model only has forward-looking value if its score is BELOW the base-rate row.

| family   | predicts   |   forward days |   conditions seen in training |   log loss |   base-rate log loss |   Brier |   base-rate Brier | beats base rate   |
|:---------|:-----------|---------------:|------------------------------:|-----------:|---------------------:|--------:|------------------:|:------------------|
| G0       | G          |             81 |                            81 |     1.1388 |               1.1388 |  0.6967 |            0.6967 | no                |
| G1       | G          |             81 |                            81 |     1.1186 |               1.1389 |  0.6842 |            0.6967 | YES               |
| G2       | G          |             81 |                            81 |     1.1243 |               1.1390 |  0.6838 |            0.6968 | YES               |
| G3       | G          |             81 |                            78 |     1.2140 |               1.1391 |  0.7287 |            0.6969 | no                |
| S0       | S          |             81 |                            81 |     1.1092 |               1.1109 |  0.6734 |            0.6747 | YES               |
| S1       | S          |             81 |                            81 |     1.1355 |               1.1108 |  0.6915 |            0.6747 | no                |
| S2       | S          |             81 |                            81 |     1.1187 |               1.1108 |  0.6781 |            0.6746 | no                |
| S3       | S          |             81 |                            57 |     1.1745 |               1.1109 |  0.7156 |            0.6747 | no                |

3 of 8 families beat the base rate on forward data. For reference, a model that knows nothing scores exactly the base-rate column, and a coin flip over three equally likely bands would score log loss 1.0986.

## Test 3 - every case, one at a time

One row per case that occurred at least once in the forward period. 'train P%' is what the case predicted for its best event, measured before the split. 'forward P%' is what actually happened after the split. 'fwd n' is how many times the case occurred in the forward period, and it is the column that decides whether the row means anything. 'p-value' below 0.05 means the forward result really disagrees with training. A verdict of 'too thin' means the forward sample is too small to tell either way, which is the honest answer for most rows.


291 cases occurred in the forward period. 17 of them occurred at least 5 times. Only those 17 are shown; the rest are listed in the counts below.

| case                                              | predicts   | event    |   train n |   train P% |   fwd n |   forward P% |   change pts |   edge vs base |   p-value | verdict   |
|:--------------------------------------------------|:-----------|:---------|----------:|-----------:|--------:|-------------:|-------------:|---------------:|----------:|:----------|
| nothing known                                     | G          | not DN   |      2796 |       78.8 |      81 |         71.6 |         -7.2 |            0.0 |       0.1 | HELD      |
| tomorrow: gap UP                                  | S          | not FLAT |      1387 |       69.8 |      28 |         67.9 |         -1.9 |           -0.1 |       0.8 | HELD      |
| tomorrow: gap FLAT                                | S          | not UP   |       816 |       69.4 |      30 |         83.3 |         14.0 |            1.7 |       0.1 | HELD      |
| tomorrow: gap DN                                  | S          | not FLAT |       593 |       73.5 |      23 |         56.5 |        -17.0 |            3.6 |       0.1 | HELD      |
| today: gap UP, session DN                         | G          | not DN   |       522 |       72.6 |      11 |         72.7 |          0.1 |           -6.2 |       1.0 | HELD      |
| today: gap UP, session UP                         | G          | not DN   |       445 |       81.8 |       9 |         66.7 |        -15.1 |            3.0 |       0.2 | HELD      |
| today: gap UP, session FLAT                       | G          | not DN   |       419 |       84.0 |       9 |        100.0 |         16.0 |            5.2 |       0.4 | HELD      |
| today: gap FLAT, session DN                       | G          | not DN   |       300 |       75.7 |      10 |         70.0 |         -5.7 |           -3.1 |       0.7 | HELD      |
| today: gap FLAT, session FLAT                     | G          | not DN   |       266 |       78.2 |      15 |         53.3 |        -24.9 |           -0.6 |       0.0 | BROKE     |
| today: gap FLAT, session UP                       | G          | not DN   |       250 |       83.6 |       5 |         80.0 |         -3.6 |            4.8 |       0.6 | HELD      |
| today: gap DN, session DN                         | G          | not FLAT |       227 |       77.5 |       5 |         80.0 |          2.5 |            6.7 |       1.0 | HELD      |
| today: gap DN, session UP                         | G          | not DN   |       209 |       81.3 |       7 |         71.4 |         -9.9 |            2.5 |       0.6 | HELD      |
| today: gap DN, session FLAT                       | G          | not DN   |       157 |       79.6 |      10 |         80.0 |          0.4 |            0.8 |       1.0 | HELD      |
| today: gap UP, session DN; tomorrow: gap FLAT     | S          | not FLAT |       156 |       76.3 |       5 |         60.0 |        -16.3 |            6.4 |       0.3 | HELD      |
| today: gap UP, session FLAT; tomorrow: gap FLAT   | S          | not UP   |       138 |       71.0 |       6 |         83.3 |         12.3 |            3.3 |       0.7 | HELD      |
| today: gap FLAT, session FLAT; tomorrow: gap FLAT | S          | not DN   |        92 |       69.6 |       5 |         60.0 |         -9.6 |            7.1 |       0.6 | HELD      |
| today: gap FLAT, session FLAT; tomorrow: gap DN   | S          | not UP   |        58 |       70.7 |       7 |         85.7 |         15.0 |            3.0 |       0.7 | HELD      |


How many cases fell in each verdict, by family:

| family   |   BROKE |   HELD |   too thin |
|:---------|--------:|-------:|-----------:|
| G0       |       0 |      1 |          0 |
| G1       |       1 |      8 |          0 |
| G2       |       0 |      0 |         51 |
| G3       |       0 |      0 |         75 |
| S0       |       0 |      3 |          0 |
| S1       |       0 |      4 |         22 |
| S2       |       0 |      0 |         69 |
| S3       |       0 |      0 |         57 |


Of the 17 testable cases: 16 held, 1 broke. Note carefully: 'held' with a forward count in single digits is not a pass, it only means the test had no power to detect a failure.

## Test 4 - when the move is big, which way does it go?

A 'not FLAT' result only says the move was big; it does not say up or down. Buying a straddle needs both sides to be roughly equally likely. This table splits the big moves. 'P(UP given big)%' is, out of the times the move was big, how often it was up. 50% means symmetric and a straddle is the right shape. A number far from 50% means the case is really a directional signal and a straddle wastes premium. 'skew p-value' below 0.05 means the split is genuinely lopsided rather than chance.

| case                                                         | predicts   |   train n |   P(big move)% |   big moves |   P(UP given big)% |   P(DN given big)% |   +/- |   skew p-value | shape                     | lean   |   fwd big moves |   fwd P(UP given big)% |   fwd P(big move)% |
|:-------------------------------------------------------------|:-----------|----------:|---------------:|------------:|-------------------:|-------------------:|------:|---------------:|:--------------------------|:-------|----------------:|-----------------------:|-------------------:|
| today: gap DN, session UP; tomorrow: gap UP                  | S          |       111 |           87.4 |          97 |               43.3 |               56.7 |   9.9 |            0.2 | symmetric, straddle shape | DN     |               3 |                   33.3 |              100.0 |
| today: gap DN, session DN; tomorrow: gap UP                  | S          |       117 |           83.8 |          98 |               45.9 |               54.1 |   9.9 |            0.5 | symmetric, straddle shape | DN     |               0 |                  nan   |                0.0 |
| yesterday: gap UP, session UP; today: gap UP, session UP     | G          |        72 |           81.9 |          59 |               71.2 |               28.8 |  11.6 |            0.0 | skewed UP, buy calls      | UP     |               0 |                  nan   |              nan   |
| today: gap UP, session UP; tomorrow: gap DN                  | S          |        81 |           80.2 |          65 |               40.0 |               60.0 |  11.9 |            0.1 | symmetric, straddle shape | DN     |               2 |                   50.0 |               66.7 |
| yesterday: gap UP, session DN; today: gap UP, session UP     | G          |        90 |           77.8 |          70 |               82.9 |               17.1 |   8.8 |            0.0 | skewed UP, buy calls      | UP     |               2 |                   50.0 |              100.0 |
| today: gap DN, session DN                                    | G          |       227 |           77.5 |         176 |               66.5 |               33.5 |   7.0 |            0.0 | skewed UP, buy calls      | UP     |               4 |                   50.0 |               80.0 |
| today: gap UP, session UP                                    | G          |       445 |           76.9 |         342 |               76.3 |               23.7 |   4.5 |            0.0 | skewed UP, buy calls      | UP     |               6 |                   50.0 |               66.7 |
| today: gap DN, session FLAT; tomorrow: gap UP                | S          |        76 |           76.3 |          58 |               34.5 |               65.5 |  12.2 |            0.0 | skewed DN, buy puts       | DN     |               2 |                   50.0 |               50.0 |
| today: gap UP, session DN; tomorrow: gap FLAT                | S          |       156 |           76.3 |         119 |               50.4 |               49.6 |   9.0 |            1.0 | symmetric, straddle shape | UP     |               3 |                   66.7 |               60.0 |
| today: gap UP, session DN; tomorrow: gap DN                  | S          |       143 |           74.1 |         106 |               55.7 |               44.3 |   9.5 |            0.3 | symmetric, straddle shape | UP     |               2 |                  100.0 |               66.7 |
| today: gap FLAT, session DN; tomorrow: gap UP                | S          |       133 |           73.7 |          98 |               49.0 |               51.0 |   9.9 |            0.9 | symmetric, straddle shape | DN     |               3 |                    0.0 |               75.0 |
| tomorrow: gap DN                                             | S          |       593 |           73.5 |         436 |               47.9 |               52.1 |   4.7 |            0.4 | symmetric, straddle shape | DN     |              13 |                   53.8 |               56.5 |
| today: gap UP, session DN; tomorrow: gap UP                  | S          |       223 |           73.1 |         163 |               55.2 |               44.8 |   7.6 |            0.2 | symmetric, straddle shape | UP     |               2 |                  100.0 |               66.7 |
| today: gap DN, session UP                                    | G          |       209 |           71.8 |         150 |               74.0 |               26.0 |   7.0 |            0.0 | skewed UP, buy calls      | UP     |               5 |                   60.0 |               71.4 |
| today: gap FLAT, session UP                                  | G          |       250 |           70.8 |         177 |               76.8 |               23.2 |   6.2 |            0.0 | skewed UP, buy calls      | UP     |               4 |                   75.0 |               80.0 |
| today: gap UP, session DN                                    | G          |       522 |           70.1 |         366 |               60.9 |               39.1 |   5.0 |            0.0 | skewed UP, buy calls      | UP     |               6 |                   50.0 |               54.5 |
| yesterday: gap UP, session DN; today: gap FLAT, session UP   | G          |        60 |           70.0 |          42 |               66.7 |               33.3 |  14.3 |            0.0 | skewed UP, buy calls      | UP     |               1 |                  100.0 |               50.0 |
| yesterday: gap UP, session DN; today: gap UP, session DN     | G          |        73 |           69.9 |          51 |               52.9 |               47.1 |  13.7 |            0.8 | symmetric, straddle shape | UP     |               0 |                  nan   |              nan   |
| tomorrow: gap UP                                             | S          |      1387 |           69.8 |         968 |               46.0 |               54.0 |   3.1 |            0.0 | skewed DN, buy puts       | DN     |              19 |                   47.4 |               67.9 |
| today: gap DN, session FLAT                                  | G          |       157 |           68.8 |         108 |               70.4 |               29.6 |   8.6 |            0.0 | skewed UP, buy calls      | UP     |               6 |                   66.7 |               60.0 |
| today: gap FLAT, session DN                                  | G          |       300 |           68.7 |         206 |               64.6 |               35.4 |   6.5 |            0.0 | skewed UP, buy calls      | UP     |               7 |                   57.1 |               70.0 |
| today: gap FLAT, session DN; tomorrow: gap DN                | S          |        73 |           68.5 |          50 |               46.0 |               54.0 |  13.8 |            0.7 | symmetric, straddle shape | DN     |               3 |                   33.3 |              100.0 |
| today: gap FLAT, session UP; tomorrow: gap FLAT              | S          |        73 |           68.5 |          50 |               44.0 |               56.0 |  13.8 |            0.5 | symmetric, straddle shape | DN     |               1 |                    0.0 |              100.0 |
| yesterday: gap UP, session DN; today: gap UP, session FLAT   | G          |        60 |           68.3 |          41 |               82.9 |               17.1 |  11.5 |            0.0 | skewed UP, buy calls      | UP     |               0 |                  nan   |                0.0 |
| today: gap FLAT, session DN; tomorrow: gap FLAT              | S          |        94 |           68.1 |          64 |               35.9 |               64.1 |  11.8 |            0.0 | skewed DN, buy puts       | DN     |               1 |                  100.0 |               33.3 |
| tomorrow: gap FLAT                                           | S          |       816 |           67.4 |         550 |               45.5 |               54.5 |   4.2 |            0.0 | skewed DN, buy puts       | DN     |              15 |                   33.3 |               50.0 |
| today: gap UP, session FLAT                                  | G          |       419 |           67.1 |         281 |               76.2 |               23.8 |   5.0 |            0.0 | skewed UP, buy calls      | UP     |               3 |                  100.0 |               33.3 |
| yesterday: gap UP, session UP; today: gap UP, session DN     | G          |        91 |           67.0 |          61 |               59.0 |               41.0 |  12.3 |            0.2 | symmetric, straddle shape | UP     |               2 |                   50.0 |               66.7 |
| yesterday: gap UP, session FLAT; today: gap UP, session UP   | G          |        60 |           66.7 |          40 |               77.5 |               22.5 |  12.9 |            0.0 | skewed UP, buy calls      | UP     |               2 |                    0.0 |              100.0 |
| today: gap UP, session FLAT; tomorrow: gap DN                | S          |        67 |           65.7 |          44 |               56.8 |               43.2 |  14.6 |            0.5 | symmetric, straddle shape | UP     |               0 |                  nan   |              nan   |
| today: gap FLAT, session FLAT                                | G          |       266 |           65.4 |         174 |               66.7 |               33.3 |   7.0 |            0.0 | skewed UP, buy calls      | UP     |              10 |                   30.0 |               66.7 |
| yesterday: gap UP, session FLAT; today: gap UP, session DN   | G          |        77 |           64.9 |          50 |               64.0 |               36.0 |  13.3 |            0.1 | symmetric, straddle shape | UP     |               0 |                  nan   |              nan   |
| today: gap FLAT, session FLAT; tomorrow: gap FLAT            | S          |        92 |           64.1 |          59 |               52.5 |               47.5 |  12.7 |            0.8 | symmetric, straddle shape | UP     |               2 |                    0.0 |               40.0 |
| today: gap UP, session FLAT; tomorrow: gap UP                | S          |       214 |           64.0 |         137 |               43.8 |               56.2 |   8.3 |            0.2 | symmetric, straddle shape | DN     |               2 |                  100.0 |               66.7 |
| today: gap FLAT, session UP; tomorrow: gap UP                | S          |       136 |           63.2 |          86 |               40.7 |               59.3 |  10.4 |            0.1 | symmetric, straddle shape | DN     |               2 |                   50.0 |               66.7 |
| today: gap UP, session UP; tomorrow: gap UP                  | S          |       261 |           62.8 |         164 |               43.9 |               56.1 |   7.6 |            0.1 | symmetric, straddle shape | DN     |               2 |                    0.0 |               66.7 |
| yesterday: gap UP, session FLAT; today: gap UP, session FLAT | G          |        77 |           62.3 |          48 |               70.8 |               29.2 |  12.9 |            0.0 | skewed UP, buy calls      | UP     |               0 |                  nan   |                0.0 |
| today: gap UP, session FLAT; tomorrow: gap FLAT              | S          |       138 |           60.9 |          84 |               47.6 |               52.4 |  10.7 |            0.7 | symmetric, straddle shape | DN     |               4 |                   25.0 |               66.7 |
| today: gap FLAT, session FLAT; tomorrow: gap UP              | S          |       116 |           57.8 |          67 |               49.3 |               50.7 |  12.0 |            1.0 | symmetric, straddle shape | DN     |               3 |                   66.7 |              100.0 |
| yesterday: gap UP, session UP; today: gap UP, session FLAT   | G          |        97 |           57.7 |          56 |               76.8 |               23.2 |  11.1 |            0.0 | skewed UP, buy calls      | UP     |               0 |                  nan   |                0.0 |
| today: gap UP, session UP; tomorrow: gap FLAT                | S          |       103 |           55.3 |          57 |               56.1 |               43.9 |  12.9 |            0.4 | symmetric, straddle shape | UP     |               2 |                   50.0 |               66.7 |
