# Step 10 - holdout test, split at 2023-01-01

TRAIN 2015-01-12 to 2022-12-29, 1,963 days.   TEST 2023-01-02 to 2026-05-14, 825 days.

The dataset ends 2026-05-15, so this is a holdout test, not a live forward test. Every probability is measured on TRAIN. The winning event for each case is also chosen on TRAIN. TEST is only scored.

## How to read the tables below

**case** the situation in plain words. **event** the outcome that was most likely in the train half; `not FLAT` means a big move in either direction, `not UP` means flat or down, `not DN` means flat or up.
**n train / n test** how many days the case occurred in each half. **P train% / P test%** how often the event happened in each half. **edge train / edge test** that probability minus the same event's unconditional rate in that same half, so a positive edge means the case beat knowing nothing.
**drift** P test minus P train, in percentage points; near zero means the case held up. **inside train CI** whether the test result landed inside the train estimate's 95% margin of error.

## Question 1 - calibration: when train said X%, what did test deliver?

Cases are grouped by their train probability. If these numbers were real, the two columns would match.

| P train%   |   cases |   mean_P_train |   mean_P_test |   mean_drift |   median_n_test |
|:-----------|--------:|---------------:|--------------:|-------------:|----------------:|
| (60, 70]   |     1.0 |           70.0 |          57.1 |        -12.9 |            28.0 |
| (70, 80]   |    15.0 |           74.2 |          68.4 |         -5.8 |            48.0 |
| (80, 90]   |    12.0 |           83.7 |          72.4 |        -11.3 |            65.5 |

## Question 2 - sign survival: did a positive train edge stay positive in test?

| group                                       |   cases |   still positive in test % |   mean edge train |   mean edge test |
|:--------------------------------------------|--------:|---------------------------:|------------------:|-----------------:|
| cases with a POSITIVE edge in train         |    24.0 |                       50.0 |               5.4 |             -0.2 |
| cases with a NEGATIVE or zero edge in train |     4.0 |                       25.0 |              -2.4 |             -4.3 |

A coin flip would keep the sign about 50% of the time. Well above 50% means something real survived; near 50% means the train edges were noise.

## Question 3 - correlation: does a bigger train edge predict a bigger test edge?

| set                       |   cases |   correlation |   p-value | verdict                |
|:--------------------------|--------:|--------------:|----------:|:-----------------------|
| all tested cases          |      28 |         0.074 |     0.706 | could easily be chance |
| cases with 50+ test days  |      13 |         0.560 |     0.046 | unlikely to be chance  |
| cases with 100+ test days |       8 |         0.552 |     0.156 | could easily be chance |

A correlation near 0 means the train edges carried no information about the future. Near 1 would mean they carried it perfectly. Anything above about 0.3 is worth pursuing.

## Did the market itself change between the two halves?

The unconditional rate of every event, measured separately in each half. If these moved, then every case moved with them, and that is a change in the market, not a failure of one particular case. This is why 'edge' is always measured against the base rate of the SAME half.

|         |   UP |   FLAT |   DN |   not UP |   not DN |   not FLAT |
|:--------|-----:|-------:|-----:|---------:|---------:|-----------:|
| G train | 53.6 |   26.5 | 19.9 |     46.4 |     80.1 |       73.5 |
| S train | 32.7 |   27.9 | 39.5 |     67.3 |     60.5 |       72.1 |
| G test  | 41.8 |   36.5 | 21.7 |     58.2 |     78.3 |       63.5 |
| S test  | 31.8 |   34.9 | 33.3 |     68.2 |     66.7 |       65.1 |

## Direction check on the big-move cases

`not FLAT` says a big move happened but not which way. These columns split it: **tr UP% / tr DN%** are the train shares of up and down; **te UP% / te DN%** the same in test. If UP and DN are close, the case is a straddle, not a directional trade.

| family   | case                                          |   n train |   tr UP% |   tr DN% |   n test |   te UP% |   te DN% |   P train% |   P test% |   drift |
|:---------|:----------------------------------------------|----------:|---------:|---------:|---------:|---------:|---------:|-----------:|----------:|--------:|
| S1       | today: gap DN, session UP; tomorrow: gap UP   |        78 |     34.6 |     55.1 |       28 |     35.7 |     28.6 |       89.7 |      64.3 |   -25.5 |
| S1       | today: gap DN, session DN; tomorrow: gap UP   |        84 |     36.9 |     47.6 |       24 |     33.3 |     20.8 |       84.5 |      54.2 |   -30.4 |
| G1       | today: gap DN, session FLAT                   |       106 |     57.5 |     24.5 |       48 |     35.4 |     12.5 |       82.1 |      47.9 |   -34.2 |
| G1       | today: gap DN, session DN                     |       146 |     57.5 |     24.0 |       67 |     35.8 |     32.8 |       81.5 |      68.7 |   -12.9 |
| S1       | today: gap UP, session DN; tomorrow: gap UP   |       190 |     44.7 |     34.2 |       43 |     25.6 |     37.2 |       78.9 |      62.8 |   -16.2 |
| S1       | today: gap FLAT, session DN; tomorrow: gap UP |       107 |     34.6 |     43.9 |       31 |     35.5 |     32.3 |       78.5 |      67.7 |   -10.8 |
| S1       | today: gap UP, session DN; tomorrow: gap DN   |       112 |     35.7 |     38.4 |       31 |     41.9 |     22.6 |       74.1 |      64.5 |    -9.6 |
| S0       | tomorrow: gap UP                              |      1052 |     33.6 |     39.6 |      345 |     27.5 |     32.5 |       73.2 |      60.0 |   -13.2 |
| S1       | today: gap UP, session DN; tomorrow: gap FLAT |       115 |     33.0 |     40.0 |       39 |     46.2 |     28.2 |       73.0 |      74.4 |     1.3 |
| S0       | tomorrow: gap DN                              |       391 |     35.5 |     37.3 |      179 |     35.8 |     37.4 |       72.9 |      73.2 |     0.3 |
| S1       | today: gap UP, session FLAT; tomorrow: gap UP |       154 |     30.5 |     39.6 |       66 |     15.2 |     36.4 |       70.1 |      51.5 |   -18.6 |

## The same test repeated at other split dates

One split could be lucky. This repeats the whole procedure at several cut points. **sign survival** is the share of positive-train-edge cases that were still positive in test; 50% is a coin flip. **mean edge train / test** show how much of the edge survived. **corr** is the correlation between a case's train edge and its test edge, with its p-value beside it.

| split      |   train days |   test days |   cases tested |   sign survival % |   mean edge train |   mean edge test |   corr |   corr p |
|:-----------|-------------:|------------:|---------------:|------------------:|------------------:|-----------------:|-------:|---------:|
| 2020-01-01 |      1221.00 |     1568.00 |          24.00 |             77.78 |              4.94 |             3.26 |   0.23 |     0.28 |
| 2021-01-01 |      1472.00 |     1317.00 |          30.00 |             69.57 |              5.20 |             3.94 |   0.30 |     0.11 |
| 2022-01-01 |      1716.00 |     1072.00 |          32.00 |             68.00 |              5.37 |             2.64 |   0.36 |     0.05 |
| 2023-01-01 |      1963.00 |      825.00 |          28.00 |             50.00 |              5.38 |            -0.19 |   0.07 |     0.71 |
| 2024-01-01 |      2209.00 |      580.00 |          25.00 |             60.00 |              6.02 |             2.17 |  -0.16 |     0.43 |

Across these splits sign survival averages 65% (a coin flip is 50%), and a mean train edge of 5.4 points shrinks to 2.4 points out of sample. 1 of 5 splits reach a correlation that is unlikely to be chance. Trying several splits is itself a form of multiple testing, so treat a single significant split with suspicion.

## The cases with the largest train edge, and what actually happened to them

| family   | case                                                       | predicts   | event    |   n train |   P train% |   edge train |   n test |   P test% |   edge test |   drift | inside train CI   |
|:---------|:-----------------------------------------------------------|:-----------|:---------|----------:|-----------:|-------------:|---------:|----------:|------------:|--------:|:------------------|
| S1       | today: gap DN, session UP; tomorrow: gap UP                | S          | not FLAT |        78 |       89.7 |         17.6 |       28 |      64.3 |        -0.8 |   -25.5 | no                |
| S1       | today: gap DN, session DN; tomorrow: gap UP                | S          | not FLAT |        84 |       84.5 |         12.4 |       24 |      54.2 |       -10.9 |   -30.4 | no                |
| S1       | today: gap FLAT, session DN; tomorrow: gap FLAT            | S          | not UP   |        64 |       78.1 |         10.8 |       32 |      59.4 |        -8.9 |   -18.8 | no                |
| G2       | yesterday: gap UP, session UP; today: gap UP, session FLAT | G          | not DN   |        80 |       88.8 |          8.7 |       23 |      87.0 |         8.7 |    -1.8 | yes               |
| G1       | today: gap DN, session FLAT                                | G          | not FLAT |       106 |       82.1 |          8.6 |       48 |      47.9 |       -15.6 |   -34.2 | no                |
| S1       | today: gap UP, session FLAT; tomorrow: gap FLAT            | S          | not UP   |        87 |       75.9 |          8.5 |       49 |      77.6 |         9.3 |     1.7 | yes               |
| G1       | today: gap DN, session DN                                  | G          | not FLAT |       146 |       81.5 |          8.0 |       67 |      68.7 |         5.1 |   -12.9 | no                |
| S1       | today: gap UP, session DN; tomorrow: gap UP                | S          | not FLAT |       190 |       78.9 |          6.8 |       43 |      62.8 |        -2.3 |   -16.2 | no                |
| S1       | today: gap FLAT, session DN; tomorrow: gap UP              | S          | not FLAT |       107 |       78.5 |          6.4 |       31 |      67.7 |         2.7 |   -10.8 | no                |
| G1       | today: gap UP, session FLAT                                | G          | not DN   |       282 |       85.5 |          5.4 |      138 |      83.3 |         5.0 |    -2.1 | yes               |
| S1       | today: gap FLAT, session UP; tomorrow: gap UP              | S          | not UP   |        84 |       72.6 |          5.3 |       45 |      75.6 |         7.3 |     2.9 | yes               |
| G1       | today: gap FLAT, session UP                                | G          | not DN   |       149 |       85.2 |          5.2 |      103 |      85.4 |         7.1 |     0.2 | yes               |
| S0       | tomorrow: gap FLAT                                         | S          | not UP   |       520 |       71.3 |          4.0 |      301 |      65.8 |        -2.5 |    -5.6 | no                |
| S1       | today: gap UP, session UP; tomorrow: gap UP                | S          | not UP   |       216 |       71.3 |          4.0 |       48 |      75.0 |         6.8 |     3.7 | yes               |
| G1       | today: gap UP, session UP                                  | G          | not DN   |       353 |       83.9 |          3.8 |       94 |      80.9 |         2.5 |    -3.0 | yes               |
| S1       | today: gap FLAT, session FLAT; tomorrow: gap UP            | S          | not UP   |        78 |       70.5 |          3.2 |       43 |      65.1 |        -3.1 |    -5.4 | yes               |
| S1       | today: gap UP, session UP; tomorrow: gap FLAT              | S          | not UP   |        80 |       70.0 |          2.7 |       28 |      57.1 |       -11.1 |   -12.9 | no                |
| G1       | today: gap DN, session UP                                  | G          | not DN   |       138 |       82.6 |          2.5 |       64 |      82.8 |         4.5 |     0.2 | yes               |
| S1       | today: gap UP, session DN; tomorrow: gap DN                | S          | not FLAT |       112 |       74.1 |          2.0 |       31 |      64.5 |        -0.6 |    -9.6 | no                |
| S0       | tomorrow: gap UP                                           | S          | not FLAT |      1052 |       73.2 |          1.1 |      345 |      60.0 |        -5.1 |   -13.2 | no                |

## Every tested case

| family   | case                                                                       | predicts   | event    |   n train |   P train% |   edge train |   n test |   P test% |   edge test |   drift | inside train CI   |
|:---------|:---------------------------------------------------------------------------|:-----------|:---------|----------:|-----------:|-------------:|---------:|----------:|------------:|--------:|:------------------|
| G0       | nothing known                                                              | G          | not DN   |      1963 |       80.1 |          0.0 |      825 |      78.3 |         0.0 |    -1.8 | no                |
| G1       | today: gap DN, session FLAT                                                | G          | not FLAT |       106 |       82.1 |          8.6 |       48 |      47.9 |       -15.6 |   -34.2 | no                |
| G1       | today: gap DN, session DN                                                  | G          | not FLAT |       146 |       81.5 |          8.0 |       67 |      68.7 |         5.1 |   -12.9 | no                |
| G1       | today: gap UP, session FLAT                                                | G          | not DN   |       282 |       85.5 |          5.4 |      138 |      83.3 |         5.0 |    -2.1 | yes               |
| G1       | today: gap FLAT, session UP                                                | G          | not DN   |       149 |       85.2 |          5.2 |      103 |      85.4 |         7.1 |     0.2 | yes               |
| G1       | today: gap UP, session UP                                                  | G          | not DN   |       353 |       83.9 |          3.8 |       94 |      80.9 |         2.5 |    -3.0 | yes               |
| G1       | today: gap DN, session UP                                                  | G          | not DN   |       138 |       82.6 |          2.5 |       64 |      82.8 |         4.5 |     0.2 | yes               |
| G1       | today: gap FLAT, session DN                                                | G          | not DN   |       212 |       80.7 |          0.6 |       96 |      65.6 |       -12.7 |   -15.0 | no                |
| G1       | today: gap FLAT, session FLAT                                              | G          | not DN   |       159 |       79.2 |         -0.8 |      102 |      80.4 |         2.1 |     1.1 | yes               |
| G1       | today: gap UP, session DN                                                  | G          | not DN   |       417 |       73.1 |         -6.9 |      113 |      72.6 |        -5.7 |    -0.6 | yes               |
| G2       | yesterday: gap UP, session UP; today: gap UP, session FLAT                 | G          | not DN   |        80 |       88.8 |          8.7 |       23 |      87.0 |         8.7 |    -1.8 | yes               |
| G2       | yesterday: gap UP, session DN; today: gap UP, session UP                   | G          | not DN   |        85 |       84.7 |          4.6 |       11 |     100.0 |        21.7 |    15.3 | no                |
| G2       | yesterday: gap UP, session UP; today: gap UP, session UP                   | G          | not DN   |        62 |       82.3 |          2.2 |       12 |      75.0 |        -3.3 |    -7.3 | yes               |
| G2       | yesterday: gap UP, session FLAT; today: gap UP, session DN                 | G          | not DN   |        61 |       80.3 |          0.2 |       24 |      70.8 |        -7.5 |    -9.5 | yes               |
| G2       | yesterday: gap UP, session UP; today: gap UP, session DN                   | G          | not FLAT |        74 |       73.0 |         -0.5 |       13 |      61.5 |        -2.0 |   -11.4 | no                |
| G2       | yesterday: gap UP, session DN; today: gap UP, session DN                   | G          | not DN   |        65 |       75.4 |         -4.7 |       16 |      68.8 |        -9.6 |    -6.6 | yes               |
| S0       | tomorrow: gap FLAT                                                         | S          | not UP   |       520 |       71.3 |          4.0 |      301 |      65.8 |        -2.5 |    -5.6 | no                |
| S0       | tomorrow: gap UP                                                           | S          | not FLAT |      1052 |       73.2 |          1.1 |      345 |      60.0 |        -5.1 |   -13.2 | no                |
| S0       | tomorrow: gap DN                                                           | S          | not FLAT |       391 |       72.9 |          0.8 |      179 |      73.2 |         8.1 |     0.3 | yes               |
| S1       | today: gap DN, session UP; tomorrow: gap UP                                | S          | not FLAT |        78 |       89.7 |         17.6 |       28 |      64.3 |        -0.8 |   -25.5 | no                |
| S1       | today: gap DN, session DN; tomorrow: gap UP                                | S          | not FLAT |        84 |       84.5 |         12.4 |       24 |      54.2 |       -10.9 |   -30.4 | no                |
| S1       | today: gap FLAT, session DN; tomorrow: gap FLAT                            | S          | not UP   |        64 |       78.1 |         10.8 |       32 |      59.4 |        -8.9 |   -18.8 | no                |
| S1       | today: gap UP, session FLAT; tomorrow: gap FLAT                            | S          | not UP   |        87 |       75.9 |          8.5 |       49 |      77.6 |         9.3 |     1.7 | yes               |
| S1       | today: gap UP, session DN; tomorrow: gap UP                                | S          | not FLAT |       190 |       78.9 |          6.8 |       43 |      62.8 |        -2.3 |   -16.2 | no                |
| S1       | today: gap UP, session UP; tomorrow: gap DN                                | S          | not FLAT |        57 |       78.9 |          6.8 |       18 |      72.2 |         7.1 |    -6.7 | yes               |
| S1       | today: gap DN, session FLAT; tomorrow: gap UP                              | S          | not FLAT |        61 |       78.7 |          6.6 |       17 |      82.4 |        17.3 |     3.7 | yes               |
| S1       | today: gap FLAT, session DN; tomorrow: gap UP                              | S          | not FLAT |       107 |       78.5 |          6.4 |       31 |      67.7 |         2.7 |   -10.8 | no                |
| S1       | today: gap FLAT, session UP; tomorrow: gap UP                              | S          | not UP   |        84 |       72.6 |          5.3 |       45 |      75.6 |         7.3 |     2.9 | yes               |
| S1       | today: gap UP, session UP; tomorrow: gap UP                                | S          | not UP   |       216 |       71.3 |          4.0 |       48 |      75.0 |         6.8 |     3.7 | yes               |
| S1       | today: gap FLAT, session FLAT; tomorrow: gap UP                            | S          | not UP   |        78 |       70.5 |          3.2 |       43 |      65.1 |        -3.1 |    -5.4 | yes               |
| S1       | today: gap UP, session UP; tomorrow: gap FLAT                              | S          | not UP   |        80 |       70.0 |          2.7 |       28 |      57.1 |       -11.1 |   -12.9 | no                |
| S1       | today: gap UP, session DN; tomorrow: gap DN                                | S          | not FLAT |       112 |       74.1 |          2.0 |       31 |      64.5 |        -0.6 |    -9.6 | no                |
| S1       | today: gap UP, session DN; tomorrow: gap FLAT                              | S          | not FLAT |       115 |       73.0 |          0.9 |       39 |      74.4 |         9.3 |     1.3 | yes               |
| S1       | today: gap UP, session FLAT; tomorrow: gap UP                              | S          | not FLAT |       154 |       70.1 |         -2.0 |       66 |      51.5 |       -13.6 |   -18.6 | no                |
| S2       | yesterday: gap UP, session DN; today: gap UP, session UP; tomorrow: gap UP | S          | not DN   |        55 |       72.7 |         12.2 |        4 |      50.0 |       -16.7 |   -22.7 | no                |
