# Step 39 - the range trade: any direction, small target, wide stop, after cost

Glossary: GLOSSARY.md at the project root explains every statistical word used here.

## The test, fixed before the data was read

```
data       1-minute NIFTY spot, data/NIFTY 50_minute.csv, 09:15-15:30, days with >= 300 bars and both the 09:15 and the
           15:15 bar present (file 18's cleaning). Slot 0 = the 09:15 bar, slot 60 = the 10:15 bar, slot 360 = the 15:15 bar.
range      H = highest high and L = lowest low of slots 0..60 (09:15 through the 10:15 bar).
entry      the first bar from slot 61 (10:16) on whose CLOSE is strictly inside the range (L < close < H), at that close.
           One trade per day. Entry must be at slot 359 or earlier. Position in the range = (close - L) / (H - L),
           reported by third: lower (< 1/3), middle, upper (> 2/3).
direction  LONG, SHORT, and COIN FLIP: one draw per traded day from numpy default_rng(--seed), after --start trimming.
targets    5, 10, 20, 30 index points (--targets). Stops: 2x, 3x, 5x, 10x the target (--stop-mults).
exits      checked on every bar after the entry bar up to and including slot 360. Target = a resting limit order,
           filled at exactly the target level. Stop filled at the stop level, or at the bar's open if the open is
           already past it (worse). Target and stop in the same bar = STOP. Neither by 15:15 = exit at the 15:15 close.
A futures  NIFTY futures, one lot = 75 (held constant across history; the project's convention). Cost = costs.py's
           the discount broker futures round trip (0.0568% of contract value) on each day's entry level, about 13 points at 23,400.
B option   SELL the at-the-money option that pays if the move happens: to bet on a rise sell the ATM put, to bet on a
           fall sell the ATM call. Strike = entry spot rounded to 50. Black-Scholes with sigma = that day's India VIX
           close / 100, r 6.5%, q 1.2%, 2 trading days to expiry; time to expiry at a bar closing at minute s+1 is
           (2 + (375 - (s+1)) / 375) / 252 (file 33's convention). Target and stop are translated into premium by
           repricing the option at entry: target premium = premium(entry spot) - premium(entry spot moved by the target),
           stop premium = premium(entry spot moved against by the stop) - premium(entry spot). The trade is then managed
           on the option's own path: target checked at the favourable extreme of each bar, stop at the adverse extreme,
           stop filled worse at the bar's open premium if that is already past it, time stop at the 15:15 close premium.
           Cost = costs.py's discount-broker option round trip (about 0.24% of premium). Both instruments use only days with a
           VIX print so their trade counts match. Caveat (file 33's): the same-day VIX close is not known at 10:16; it
           is the same number at entry and exit.
split      TRAIN = 2015-2019, TEST = 2020-01-01 to the end of the file (2026-05). Nothing is tuned on TEST.
sizing     the test capital. Futures margin 13% of contract value; short option margin 13% of notional (same number). All-in lots
           are computed per day. Risk-managed size = the largest constant lot count whose worst drawdown over the period is
           at or under 20% of capital (Rs 2 lakh), never above the smallest all-in count, floored at 1 lot. Sizing on the
           period's own drawdown flatters every row equally.
makes money "yes" = mean profit per trade after cost > 0 AND t-stat > 2 on TEST.
control    random entry: a random bar (default_rng(--seed + 1)) among the same day's post-10:15 bars whose close is inside
           the range, same exits, for the best TEST variant. Reported as the paired difference over its standard error.
```

Run with --targets 5,10,20,30 --stop-mults 2,3,5,10 --seed 7.

## Verdict

Is any version working after cost? YES, but only the sold option, and only on a model price: sell the ATM call (short side), target 30
points, stop 60 points makes Rs 16,557 per month on the test capital at the risk-managed size of 3 lot(s), worst run Rs 52,184. 0 of 48 futures
versions make money.

The best row's t-stat (the average divided by its luck-wobble, GLOSSARY) is 7.18: the average is about 7.2 times its luck-wobble, enough to
rule out luck (the bar is 2). All-in, at 3 to 13 lots as margin allowed over the period, the same row makes Rs 29,902 per month. The best
futures version (short 30/60) loses Rs 15,457 per month at 1 lot.

## What was tested

1,211 TRAIN days (2015-2019) and 1,549 TEST days (2020 to 2026-05) had a first-hour range, a later close inside it and a VIX print (8 days
never closed back inside the range, 23 had no VIX). One trade a day at the first such close: long, short or coin flip, target 5 to 30
points, stop 2 to 10 times the target, out at 15:15 otherwise; priced as NIFTY futures and as a sold at-the-money option, the discount broker charges
only.

The 1-minute file was already read by files 18, 31 and 33, so both halves are in-sample-flavoured and a fail here is the stronger evidence.

One fact about the entry first: on 94% of TEST days the 10:16 close was already inside the range, so the rule is, in practice, "trade at
10:16 every day". The range decides almost nothing about when you enter.

## What happened and why

Futures: every one of the 48 versions loses, between 10 and 17 points a trade, against a round-trip cost of 10.7 points at TEST index
levels: the trades are, on average, worth nothing and you pay the cost on every one. A 5-point target cannot win at any stop: with a
50-point stop it needs a 110% win rate to break even, above 100%, and only 11 of 1,549 such trades made money.

Why the wide stop does not help: with a 30-point target, widening the stop from 60 to 300 points raised the share of trades that hit the
target before the stop from 69% to 99%, but the share needed to break even rose too, from 79% to 94%. In a market with no memory the chance
of reaching the target first is stop/(target+stop), which is exactly the break-even rate before cost, so the average trade equals minus the
cost whatever the stop (-10.2 and -13.1 points here).

The sold option is a different trade. Between 10:16 and 15:15 a 2-day at-the-money option (premium about 136 points) loses about 18.1 points
to time decay with the index standing still; a 5-point index target is only 2.4 points of premium, so small targets are hit by decay alone.
The best row hit its target on 1,165 of 1,549 days and was stopped on 320; one stop costs about 2.3 target wins.

Where the option profit comes from: the model priced 0.98% of index movement over the hold and the index moved 0.82%. The seller is paid for
movement that did not come. That is short volatility (file 36's line), not the range.

Direction does matter, against his claim. At 30/60 the option makes Rs 16,557 a month selling calls, Rs 3,191 selling puts and Rs 11,258 on
the coin flip; short beats long by 3.5 luck-wobbles on the option and 2.2 on futures, where both sides still lose. The 10:16 to 15:15 drift
on TEST is -0.3 points (t -0.09), so it is not a falling market inside the day; and the coin flip earns 68% of the short-call row with no
direction at all.

## What to take from it

The hypothesis as stated fails: on the instrument that mirrors the index every target and every stop loses about the cost, and where in the
range the entry sits changes nothing beyond luck (table below). The sold option's profit is real in the model and unproven in the market:
Black-Scholes off a 30-day VIX, every day treated as 2 days to expiry, and a clock that runs a full trading day's decay inside a 5-hour
hold. Only real 2-day option prices can confirm it.

Worth carrying forward: one thing, and it is not a range rule. Sell the ATM straddle at 10:16, close at 15:15, no target, no stop, on a file
of real NIFTY weekly option prices; that is file 36's short-volatility line moved intraday. If that confirms after cost, the target/stop
dressing can be tested on top of it; if it does not, the option table above was the model talking.

## TEST 2020 to 2026-05, NIFTY futures: every version, best at the top

One row is one version: a direction, a target and a stop, traded once a day on every TEST day, as NIFTY futures. Makes money means the
average trade is above zero after cost and its t-stat is above 2.

- direction / target pts / stop pts: the version. Coin flip = a random side each day, seed fixed.

- trades: how many days traded. trades that made money after cost: count and share with net profit above zero.

- profit per trade after cost, Rs per lot: the average rupee result of one lot (75 units), the discount broker charges deducted.

- profit per month on the test capital, risk-managed size: total after-cost profit at the lot count in the next column, divided by the months in the period. lots: the largest constant lot count whose worst losing run stays under Rs 2 lakh (20% of capital).

- worst losing run, Rs: the drawdown, the biggest fall from a high point of the running total to a later low, at that size.

- makes money?: yes only if the average is above zero and its t-stat is above 2 (see the gloss above the table).

| direction   |   target pts |   stop pts |   trades | trades that made money after cost   |   profit per trade after cost, Rs per lot |   profit per month on the test capital, risk-managed size |   lots |   worst losing run, Rs | makes money?   |
|:------------|-------------:|-----------:|---------:|:------------------------------------|------------------------------------------:|----------------------------------------------------:|-------:|-----------------------:|:---------------|
| short       |           30 |         60 |     1549 | 1010/1549 (65%)                     |                                      -762 |                                              -15457 |      1 |                1212024 | no             |
| coin flip   |           10 |         20 |     1549 | 419/1549 (27%)                      |                                      -777 |                                              -15765 |      1 |                1204809 | no             |
| short       |           20 |         40 |     1549 | 1041/1549 (67%)                     |                                      -778 |                                              -15791 |      1 |                1223449 | no             |
| coin flip   |           10 |         30 |     1549 | 468/1549 (30%)                      |                                      -779 |                                              -15812 |      1 |                1208398 | no             |
| short       |           10 |         30 |     1549 | 468/1549 (30%)                      |                                      -795 |                                              -16138 |      1 |                1232095 | no             |
| short       |           20 |         60 |     1549 | 1148/1549 (74%)                     |                                      -796 |                                              -16153 |      1 |                1257848 | no             |
| long        |           10 |         20 |     1549 | 411/1549 (27%)                      |                                      -803 |                                              -16295 |      1 |                1244314 | no             |
| short       |           10 |         50 |     1549 | 516/1549 (33%)                      |                                      -810 |                                              -16443 |      1 |                1255345 | no             |
| coin flip   |           10 |         50 |     1549 | 518/1549 (33%)                      |                                      -814 |                                              -16521 |      1 |                1262473 | no             |
| long        |           10 |         30 |     1549 | 462/1549 (30%)                      |                                      -824 |                                              -16716 |      1 |                1276470 | no             |
| coin flip   |           20 |         40 |     1549 | 1022/1549 (66%)                     |                                      -830 |                                              -16835 |      1 |                1290185 | no             |
| short       |           10 |         20 |     1549 | 408/1549 (26%)                      |                                      -831 |                                              -16859 |      1 |                1287157 | no             |
| coin flip   |            5 |         15 |     1549 | 7/1549 (0%)                         |                                      -835 |                                              -16940 |      1 |                1293314 | no             |
| coin flip   |            5 |         10 |     1549 | 7/1549 (0%)                         |                                      -839 |                                              -17024 |      1 |                1299700 | no             |
| long        |            5 |         10 |     1549 | 8/1549 (1%)                         |                                      -850 |                                              -17247 |      1 |                1316740 | no             |
| long        |            5 |         15 |     1549 | 8/1549 (1%)                         |                                      -851 |                                              -17275 |      1 |                1318900 | no             |
| coin flip   |            5 |         25 |     1549 | 9/1549 (1%)                         |                                      -853 |                                              -17304 |      1 |                1321072 | no             |
| short       |            5 |         10 |     1549 | 6/1549 (0%)                         |                                      -857 |                                              -17389 |      1 |                1327619 | no             |
| short       |            5 |         15 |     1549 | 7/1549 (0%)                         |                                      -859 |                                              -17419 |      1 |                1329862 | no             |
| short       |            5 |         25 |     1549 | 9/1549 (1%)                         |                                      -862 |                                              -17480 |      1 |                1334515 | no             |
| long        |            5 |         25 |     1549 | 10/1549 (1%)                        |                                      -863 |                                              -17506 |      1 |                1336540 | no             |
| short       |            5 |         50 |     1549 | 9/1549 (1%)                         |                                      -871 |                                              -17673 |      1 |                1349309 | no             |
| coin flip   |            5 |         50 |     1549 | 10/1549 (1%)                        |                                      -875 |                                              -17748 |      1 |                1355002 | no             |
| coin flip   |           20 |         60 |     1549 | 1124/1549 (73%)                     |                                      -883 |                                              -17912 |      1 |                1377236 | no             |
| short       |           30 |         90 |     1549 | 1072/1549 (69%)                     |                                      -889 |                                              -18034 |      1 |                1410237 | no             |
| long        |           10 |         50 |     1549 | 516/1549 (33%)                      |                                      -892 |                                              -18102 |      1 |                1382239 | no             |
| coin flip   |           10 |        100 |     1549 | 548/1549 (35%)                      |                                      -905 |                                              -18371 |      1 |                1403765 | no             |
| long        |            5 |         50 |     1549 | 11/1549 (1%)                        |                                      -916 |                                              -18577 |      1 |                1418328 | no             |
| short       |           10 |        100 |     1549 | 554/1549 (36%)                      |                                      -919 |                                              -18648 |      1 |                1423694 | no             |
| long        |           20 |         40 |     1549 | 989/1549 (64%)                      |                                      -921 |                                              -18689 |      1 |                1431203 | no             |
| coin flip   |           30 |         60 |     1549 | 974/1549 (63%)                      |                                      -926 |                                              -18780 |      1 |                1450389 | no             |
| short       |           20 |        100 |     1549 | 1210/1549 (78%)                     |                                      -928 |                                              -18833 |      1 |                1464362 | no             |
| long        |           10 |        100 |     1549 | 548/1549 (35%)                      |                                      -948 |                                              -19240 |      1 |                1469111 | no             |
| short       |           30 |        150 |     1549 | 1110/1549 (72%)                     |                                      -950 |                                              -19274 |      1 |                1510062 | no             |
| coin flip   |           20 |        100 |     1549 | 1197/1549 (77%)                     |                                      -953 |                                              -19342 |      1 |                1486417 | no             |
| short       |           30 |        300 |     1549 | 1118/1549 (72%)                     |                                      -980 |                                              -19891 |      1 |                1557155 | no             |
| coin flip   |           30 |         90 |     1549 | 1049/1549 (68%)                     |                                      -999 |                                              -20270 |      1 |                1561992 | no             |
| long        |           20 |         60 |     1549 | 1091/1549 (70%)                     |                                     -1003 |                                              -20353 |      1 |                1558253 | no             |
| short       |           20 |        200 |     1549 | 1237/1549 (80%)                     |                                     -1010 |                                              -20482 |      1 |                1593130 | no             |
| coin flip   |           20 |        200 |     1549 | 1227/1549 (79%)                     |                                     -1057 |                                              -21454 |      1 |                1647709 | no             |
| long        |           30 |         60 |     1549 | 938/1549 (61%)                      |                                     -1076 |                                              -21840 |      1 |                1671683 | no             |
| coin flip   |           30 |        150 |     1549 | 1095/1549 (71%)                     |                                     -1082 |                                              -21957 |      1 |                1690789 | no             |
| long        |           20 |        100 |     1549 | 1176/1549 (76%)                     |                                     -1098 |                                              -22275 |      1 |                1706447 | no             |
| long        |           20 |        200 |     1549 | 1221/1549 (79%)                     |                                     -1132 |                                              -22968 |      1 |                1759303 | no             |
| coin flip   |           30 |        300 |     1549 | 1101/1549 (71%)                     |                                     -1166 |                                              -23650 |      1 |                1820104 | no             |
| long        |           30 |         90 |     1549 | 1015/1549 (66%)                     |                                     -1177 |                                              -23881 |      1 |                1827503 | no             |
| long        |           30 |        150 |     1549 | 1070/1549 (69%)                     |                                     -1262 |                                              -25606 |      1 |                1959181 | no             |
| long        |           30 |        300 |     1549 | 1086/1549 (70%)                     |                                     -1285 |                                              -26062 |      1 |                1993988 | no             |

What this table says: 0 of 48 versions make money by the rule; the best is short 30/60 at Rs -15,457 per month, the worst (long 30/300) at
Rs -26,062 per month.

Worth noticing: the 5-point rows made money on under 1% of trades. The target is smaller than the cost, so a hit target is still a loss;
only the rare time-stop exit that drifted further than the target shows a profit.

## TEST 2020 to 2026-05, sell ATM option: every version, best at the top

One row is one version: a direction, a target and a stop, traded once a day on every TEST day, as sell ATM option. Makes money means the
average trade is above zero after cost and its t-stat is above 2.

- direction / target pts / stop pts: the version. Coin flip = a random side each day, seed fixed.

- trades: how many days traded. trades that made money after cost: count and share with net profit above zero.

- profit per trade after cost, Rs per lot: the average rupee result of one lot (75 units), the discount broker charges deducted.

- profit per month on the test capital, risk-managed size: total after-cost profit at the lot count in the next column, divided by the months in the period. lots: the largest constant lot count whose worst losing run stays under Rs 2 lakh (20% of capital).

- worst losing run, Rs: the drawdown, the biggest fall from a high point of the running total to a later low, at that size.

- makes money?: yes only if the average is above zero and its t-stat is above 2 (see the gloss above the table).

| direction   |   target pts |   stop pts |   trades | trades that made money after cost   |   profit per trade after cost, Rs per lot |   profit per month on the test capital, risk-managed size |   lots |   worst losing run, Rs | makes money?   |
|:------------|-------------:|-----------:|---------:|:------------------------------------|------------------------------------------:|----------------------------------------------------:|-------:|-----------------------:|:---------------|
| short       |           30 |         60 |     1549 | 1178/1549 (76%)                     |                                       272 |                                               16557 |      3 |                  52184 | yes            |
| short       |           30 |        300 |     1549 | 1278/1549 (83%)                     |                                       255 |                                               15527 |      3 |                 115757 | yes            |
| short       |           30 |        150 |     1549 | 1268/1549 (82%)                     |                                       252 |                                               15360 |      3 |                 109768 | yes            |
| short       |           30 |         90 |     1549 | 1227/1549 (79%)                     |                                       224 |                                               13607 |      3 |                  75796 | yes            |
| coin flip   |           30 |        150 |     1549 | 1261/1549 (81%)                     |                                       191 |                                               11606 |      3 |                 102430 | yes            |
| coin flip   |           30 |         60 |     1549 | 1140/1549 (74%)                     |                                       185 |                                               11258 |      3 |                  53437 | yes            |
| coin flip   |           30 |         90 |     1549 | 1215/1549 (78%)                     |                                       181 |                                               11021 |      3 |                  72198 | yes            |
| short       |           20 |         60 |     1549 | 1268/1549 (82%)                     |                                       167 |                                               10170 |      3 |                  71827 | yes            |
| coin flip   |           30 |        300 |     1549 | 1268/1549 (82%)                     |                                       162 |                                                9883 |      3 |                 139000 | yes            |
| coin flip   |           20 |        100 |     1549 | 1333/1549 (86%)                     |                                       143 |                                                8724 |      3 |                  69736 | yes            |
| short       |           20 |         40 |     1549 | 1160/1549 (75%)                     |                                       134 |                                                8168 |      3 |                  63871 | yes            |
| coin flip   |           20 |         60 |     1549 | 1253/1549 (81%)                     |                                       134 |                                                8126 |      3 |                  47707 | yes            |
| coin flip   |           20 |        200 |     1549 | 1362/1549 (88%)                     |                                       130 |                                                7929 |      3 |                 118659 | yes            |
| short       |           20 |        100 |     1549 | 1323/1549 (85%)                     |                                       130 |                                                7910 |      3 |                 154533 | yes            |
| long        |           20 |        200 |     1549 | 1373/1549 (89%)                     |                                       111 |                                                6750 |      3 |                 110331 | yes            |
| coin flip   |           20 |         40 |     1549 | 1138/1549 (73%)                     |                                       103 |                                                6268 |      3 |                  60986 | yes            |
| long        |           30 |         90 |     1549 | 1191/1549 (77%)                     |                                        73 |                                                4446 |      3 |                  97434 | no             |
| long        |           30 |        150 |     1549 | 1252/1549 (81%)                     |                                        73 |                                                4419 |      3 |                 142350 | no             |
| short       |           20 |        200 |     1549 | 1347/1549 (87%)                     |                                       108 |                                                4378 |      2 |                 161457 | yes            |
| long        |           20 |        100 |     1549 | 1323/1549 (85%)                     |                                        70 |                                                4260 |      3 |                  95523 | no             |
| long        |           30 |         60 |     1549 | 1090/1549 (70%)                     |                                        52 |                                                3191 |      3 |                 111042 | no             |
| long        |           30 |        300 |     1549 | 1270/1549 (82%)                     |                                        78 |                                                3157 |      2 |                 154706 | no             |
| short       |           10 |         50 |     1549 | 1352/1549 (87%)                     |                                        51 |                                                3130 |      3 |                  91552 | yes            |
| short       |           10 |         30 |     1549 | 1239/1549 (80%)                     |                                        40 |                                                2411 |      3 |                  54234 | yes            |
| short       |           10 |        100 |     1549 | 1425/1549 (92%)                     |                                        39 |                                                2390 |      3 |                 148008 | no             |
| coin flip   |           10 |        100 |     1549 | 1427/1549 (92%)                     |                                        39 |                                                2372 |      3 |                  53519 | no             |
| long        |           20 |         60 |     1549 | 1212/1549 (78%)                     |                                        36 |                                                2178 |      3 |                  83706 | no             |
| coin flip   |           10 |         50 |     1549 | 1341/1549 (87%)                     |                                        35 |                                                2141 |      3 |                  35676 | no             |
| coin flip   |           10 |         30 |     1549 | 1231/1549 (79%)                     |                                        32 |                                                1929 |      3 |                  29831 | yes            |
| long        |           20 |         40 |     1549 | 1093/1549 (71%)                     |                                        30 |                                                1797 |      3 |                 108862 | no             |
| coin flip   |           10 |         20 |     1549 | 1114/1549 (72%)                     |                                        27 |                                                1626 |      3 |                  40600 | yes            |
| short       |           10 |         20 |     1549 | 1093/1549 (71%)                     |                                        10 |                                                 631 |      3 |                  75808 | no             |
| long        |           10 |         20 |     1549 | 1080/1549 (70%)                     |                                         2 |                                                 107 |      3 |                  66249 | no             |
| long        |           10 |        100 |     1549 | 1418/1549 (92%)                     |                                         1 |                                                  57 |      3 |                 149550 | no             |
| long        |           10 |         30 |     1549 | 1196/1549 (77%)                     |                                        -4 |                                                -241 |      3 |                  79171 | no             |
| long        |           10 |         50 |     1549 | 1313/1549 (85%)                     |                                       -10 |                                                -628 |      3 |                  97204 | no             |
| short       |            5 |         50 |     1549 | 1423/1549 (92%)                     |                                       -13 |                                                -805 |      3 |                 107639 | no             |
| coin flip   |            5 |         50 |     1549 | 1416/1549 (91%)                     |                                       -23 |                                               -1373 |      3 |                 127105 | no             |
| short       |            5 |         25 |     1549 | 1302/1549 (84%)                     |                                       -23 |                                               -1421 |      3 |                 120492 | no             |
| coin flip   |            5 |         15 |     1549 | 1162/1549 (75%)                     |                                       -27 |                                               -1631 |      3 |                 133783 | no             |
| long        |            5 |         50 |     1549 | 1402/1549 (91%)                     |                                       -43 |                                               -1731 |      2 |                 140089 | no             |
| coin flip   |            5 |         25 |     1549 | 1292/1549 (83%)                     |                                       -29 |                                               -1745 |      3 |                 143508 | no             |
| coin flip   |            5 |         10 |     1549 | 1015/1549 (66%)                     |                                       -32 |                                               -1964 |      3 |                 152617 | no             |
| long        |            5 |         10 |     1549 | 1004/1549 (65%)                     |                                       -35 |                                               -2115 |      3 |                 163715 | no             |
| long        |            5 |         15 |     1549 | 1141/1549 (74%)                     |                                       -36 |                                               -2171 |      3 |                 169077 | no             |
| long        |            5 |         25 |     1549 | 1277/1549 (82%)                     |                                       -38 |                                               -2338 |      3 |                 188421 | no             |
| short       |            5 |         15 |     1549 | 1144/1549 (74%)                     |                                       -39 |                                               -2349 |      3 |                 188662 | no             |
| short       |            5 |         10 |     1549 | 1002/1549 (65%)                     |                                       -40 |                                               -2454 |      3 |                 196950 | no             |

What this table says: 21 of 48 versions make money by the rule; the best is short 30/60 at Rs 16,557 per month, the worst (short 5/10) at Rs
-2,454 per month.

Worth noticing: the lot count is capped at the margin for the highest index level in the period, not by the drawdown; the risk-managed and
all-in sizes are close, so the monthly figure is near the maximum the capital allows.

## Does position inside the range matter? TEST, target 30 / stop 60, both instruments

One row is the third of the first-hour range in which the entry close sat: lower = near the low, upper = near the high.

- each money column: profit per trade after cost, Rs per lot, for that instrument and direction. trades: days entering in that third.

| position in the range at entry   |   sell ATM option, long: Rs per lot per trade |   sell ATM option, short: Rs per lot per trade |   NIFTY futures, long: Rs per lot per trade |   NIFTY futures, short: Rs per lot per trade |   trades |
|:---------------------------------|----------------------------------------------:|-----------------------------------------------:|--------------------------------------------:|---------------------------------------------:|---------:|
| lower third                      |                                            28 |                                            214 |                                       -1157 |                                         -701 |      549 |
| middle third                     |                                            29 |                                            280 |                                       -1048 |                                         -762 |      408 |
| upper third                      |                                            92 |                                            320 |                                       -1021 |                                         -819 |      592 |

What this table says: the biggest gap between two thirds, across all four columns, is 1.2 times its luck-wobble (the bar is 2), so the
differences are inside luck; on futures, the instrument that tests his claim cleanly, the gap is 0.7 wobbles and every third loses.

## Random entry inside the range

Entering at a random inside-the-range minute (median entry 86 minutes after 10:15) instead of the first one, same day, same exits: futures
short Rs -971 per trade against Rs -762 for the rule (-2.7 luck-wobbles: the first inside minute is better, but both lose); option short Rs
52 against Rs 272 (-5.6 wobbles), worse only because a later entry leaves less time decay to collect, not because of where it sat in the
range.

## The three things to take away

1. A 5-point target under a 11-point cost cannot win at any stop, and no target up to 30 points did on futures either: every futures version
lost about the cost, because a wider stop raises the win rate you get and the win rate you need together.

2. The range is not the source of anything: 94% of entries were simply 10:16, a random inside minute did no better on futures, and the
thirds of the range differ only by luck.

3. What the sold option earns is short volatility on a model price, earned by the coin flip too; test it as a plain 10:16 to 15:15 short
straddle on real option prices before believing the rupee figure.

### Appendix: TRAIN 2015-2019, NIFTY futures

Same rows and columns as the TEST table, on the 2015-2019 days; the lot count uses this period's own drawdown and margin.

| direction   |   target pts |   stop pts |   trades | trades that made money after cost   |   profit per trade after cost, Rs per lot |   profit per month on the test capital, risk-managed size |   lots |   worst losing run, Rs | makes money?   |
|:------------|-------------:|-----------:|---------:|:------------------------------------|------------------------------------------:|----------------------------------------------------:|-------:|-----------------------:|:---------------|
| short       |           20 |         40 |     1211 | 792/1211 (65%)                      |                                      -231 |                                               -4693 |      1 |                 301574 | no             |
| short       |           30 |         60 |     1211 | 705/1211 (58%)                      |                                      -255 |                                               -5181 |      1 |                 326161 | no             |
| short       |           20 |         60 |     1211 | 818/1211 (68%)                      |                                      -285 |                                               -5776 |      1 |                 370203 | no             |
| short       |           30 |         90 |     1211 | 717/1211 (59%)                      |                                      -290 |                                               -5885 |      1 |                 374515 | no             |
| short       |           10 |         30 |     1211 | 937/1211 (77%)                      |                                      -314 |                                               -6368 |      1 |                 386930 | no             |
| short       |           10 |         20 |     1211 | 856/1211 (71%)                      |                                      -317 |                                               -6432 |      1 |                 390676 | no             |
| short       |           10 |         50 |     1211 | 989/1211 (82%)                      |                                      -330 |                                               -6697 |      1 |                 407806 | no             |
| short       |           20 |        100 |     1211 | 830/1211 (69%)                      |                                      -335 |                                               -6802 |      1 |                 430165 | no             |
| short       |            5 |         25 |     1211 | 422/1211 (35%)                      |                                      -344 |                                               -6974 |      1 |                 416420 | no             |
| short       |           30 |        150 |     1211 | 720/1211 (59%)                      |                                      -350 |                                               -7108 |      1 |                 445754 | no             |
| short       |            5 |         50 |     1211 | 443/1211 (37%)                      |                                      -354 |                                               -7182 |      1 |                 428876 | no             |
| short       |           30 |        300 |     1211 | 720/1211 (59%)                      |                                      -372 |                                               -7554 |      1 |                 472405 | no             |
| short       |            5 |         15 |     1211 | 374/1211 (31%)                      |                                      -374 |                                               -7579 |      1 |                 452528 | no             |
| short       |           20 |        200 |     1211 | 832/1211 (69%)                      |                                      -381 |                                               -7739 |      1 |                 486483 | no             |
| short       |           10 |        100 |     1211 | 1007/1211 (83%)                     |                                      -392 |                                               -7944 |      1 |                 479289 | no             |
| short       |            5 |         10 |     1211 | 327/1211 (27%)                      |                                      -395 |                                               -8016 |      1 |                 478455 | no             |
| coin flip   |           10 |         20 |     1211 | 805/1211 (66%)                      |                                      -411 |                                               -8336 |      1 |                 500227 | no             |
| coin flip   |           10 |         30 |     1211 | 900/1211 (74%)                      |                                      -414 |                                               -8399 |      1 |                 503992 | no             |
| coin flip   |            5 |         15 |     1211 | 361/1211 (30%)                      |                                      -416 |                                               -8435 |      1 |                 503619 | no             |
| coin flip   |            5 |         25 |     1211 | 405/1211 (33%)                      |                                      -417 |                                               -8461 |      1 |                 505285 | no             |
| coin flip   |            5 |         10 |     1211 | 319/1211 (26%)                      |                                      -418 |                                               -8484 |      1 |                 506415 | no             |
| coin flip   |           20 |         40 |     1211 | 753/1211 (62%)                      |                                      -420 |                                               -8512 |      1 |                 525579 | no             |
| coin flip   |            5 |         50 |     1211 | 431/1211 (36%)                      |                                      -429 |                                               -8709 |      1 |                 520090 | no             |
| long        |            5 |         10 |     1211 | 319/1211 (26%)                      |                                      -439 |                                               -8900 |      1 |                 531342 | no             |
| coin flip   |           10 |         50 |     1211 | 961/1211 (79%)                      |                                      -442 |                                               -8962 |      1 |                 538126 | no             |
| long        |            5 |         15 |     1211 | 358/1211 (30%)                      |                                      -454 |                                               -9213 |      1 |                 550069 | no             |
| long        |            5 |         25 |     1211 | 401/1211 (33%)                      |                                      -477 |                                               -9678 |      1 |                 577789 | no             |
| long        |            5 |         50 |     1211 | 435/1211 (36%)                      |                                      -487 |                                               -9885 |      1 |                 590180 | no             |
| long        |           10 |         30 |     1211 | 862/1211 (71%)                      |                                      -499 |                                              -10117 |      1 |                 604497 | no             |
| long        |           10 |         20 |     1211 | 752/1211 (62%)                      |                                      -508 |                                              -10309 |      1 |                 616102 | no             |
| coin flip   |           10 |        100 |     1211 | 975/1211 (81%)                      |                                      -524 |                                              -10625 |      1 |                 636859 | no             |
| coin flip   |           20 |         60 |     1211 | 775/1211 (64%)                      |                                      -534 |                                              -10839 |      1 |                 658726 | no             |
| long        |           10 |         50 |     1211 | 927/1211 (77%)                      |                                      -535 |                                              -10864 |      1 |                 652344 | no             |
| coin flip   |           30 |         60 |     1211 | 664/1211 (55%)                      |                                      -537 |                                              -10898 |      1 |                 679325 | no             |
| coin flip   |           30 |         90 |     1211 | 675/1211 (56%)                      |                                      -573 |                                              -11620 |      1 |                 736852 | no             |
| coin flip   |           20 |        100 |     1211 | 788/1211 (65%)                      |                                      -584 |                                              -11840 |      1 |                 718632 | no             |
| long        |           20 |         40 |     1211 | 697/1211 (58%)                      |                                      -593 |                                              -12024 |      1 |                 722264 | no             |
| long        |           10 |        100 |     1211 | 948/1211 (78%)                      |                                      -616 |                                              -12493 |      1 |                 749571 | no             |
| coin flip   |           20 |        200 |     1211 | 791/1211 (65%)                      |                                      -637 |                                              -12915 |      1 |                 779813 | no             |
| coin flip   |           30 |        300 |     1211 | 680/1211 (56%)                      |                                      -640 |                                              -12991 |      1 |                 815399 | no             |
| coin flip   |           30 |        150 |     1211 | 679/1211 (56%)                      |                                      -641 |                                              -13004 |      1 |                 814518 | no             |
| long        |           20 |         60 |     1211 | 722/1211 (60%)                      |                                      -723 |                                              -14663 |      1 |                 876241 | no             |
| long        |           30 |         60 |     1211 | 616/1211 (51%)                      |                                      -749 |                                              -15198 |      1 |                 909077 | no             |
| long        |           20 |        100 |     1211 | 737/1211 (61%)                      |                                      -788 |                                              -15985 |      1 |                 959586 | no             |
| long        |           30 |         90 |     1211 | 628/1211 (52%)                      |                                      -807 |                                              -16367 |      1 |                 983899 | no             |
| long        |           20 |        200 |     1211 | 740/1211 (61%)                      |                                      -834 |                                              -16920 |      1 |                1015408 | no             |
| long        |           30 |        300 |     1211 | 634/1211 (52%)                      |                                      -866 |                                              -17579 |      1 |                1056187 | no             |
| long        |           30 |        150 |     1211 | 632/1211 (52%)                      |                                      -906 |                                              -18372 |      1 |                1103519 | no             |

What this table says: 0 of 48 versions make money by the rule on TRAIN; the TEST ranking agrees on the best direction.

### Appendix: TRAIN 2015-2019, sell ATM option

Same rows and columns as the TEST table, on the 2015-2019 days; the lot count uses this period's own drawdown and margin.

| direction   |   target pts |   stop pts |   trades | trades that made money after cost   |   profit per trade after cost, Rs per lot |   profit per month on the test capital, risk-managed size |   lots |   worst losing run, Rs | makes money?   |
|:------------|-------------:|-----------:|---------:|:------------------------------------|------------------------------------------:|----------------------------------------------------:|-------:|-----------------------:|:---------------|
| short       |           30 |         60 |     1211 | 913/1211 (75%)                      |                                       351 |                                               57039 |      8 |                  84870 | yes            |
| short       |           30 |         90 |     1211 | 926/1211 (76%)                      |                                       333 |                                               53999 |      8 |                 102954 | yes            |
| short       |           30 |        150 |     1211 | 929/1211 (77%)                      |                                       310 |                                               50258 |      8 |                 123715 | yes            |
| short       |           20 |         40 |     1211 | 961/1211 (79%)                      |                                       276 |                                               44744 |      8 |                  64915 | yes            |
| short       |           20 |         60 |     1211 | 983/1211 (81%)                      |                                       256 |                                               41538 |      8 |                  82897 | yes            |
| short       |           20 |        100 |     1211 | 996/1211 (82%)                      |                                       236 |                                               38247 |      8 |                 103786 | yes            |
| short       |           30 |        300 |     1211 | 929/1211 (77%)                      |                                       288 |                                               35006 |      6 |                 197514 | yes            |
| coin flip   |           30 |         60 |     1211 | 874/1211 (72%)                      |                                       211 |                                               34278 |      8 |                 139247 | yes            |
| coin flip   |           20 |         40 |     1211 | 915/1211 (76%)                      |                                       171 |                                               27779 |      8 |                 119112 | yes            |
| coin flip   |           30 |         90 |     1211 | 889/1211 (73%)                      |                                       196 |                                               27774 |      7 |                 188678 | yes            |
| short       |           10 |         30 |     1211 | 1049/1211 (87%)                     |                                       154 |                                               25042 |      8 |                  40563 | yes            |
| short       |           10 |         50 |     1211 | 1090/1211 (90%)                     |                                       153 |                                               24874 |      8 |                  73178 | yes            |
| coin flip   |           20 |         60 |     1211 | 947/1211 (78%)                      |                                       147 |                                               23872 |      8 |                 120342 | yes            |
| short       |           10 |        100 |     1211 | 1108/1211 (91%)                     |                                       144 |                                               23388 |      8 |                 100708 | yes            |
| short       |           20 |        200 |     1211 | 998/1211 (82%)                      |                                       201 |                                               20423 |      5 |                 173005 | yes            |
| short       |           10 |         20 |     1211 | 966/1211 (80%)                      |                                       125 |                                               20250 |      8 |                  35344 | yes            |
| coin flip   |           30 |        150 |     1211 | 894/1211 (74%)                      |                                       163 |                                               19875 |      6 |                 188813 | yes            |
| coin flip   |           20 |        100 |     1211 | 962/1211 (79%)                      |                                       139 |                                               19723 |      7 |                 197477 | yes            |
| long        |           20 |         40 |     1211 | 896/1211 (74%)                      |                                       114 |                                               18476 |      8 |                 140322 | yes            |
| coin flip   |           10 |         50 |     1211 | 1067/1211 (88%)                     |                                       104 |                                               16863 |      8 |                  93725 | yes            |
| coin flip   |           30 |        300 |     1211 | 895/1211 (74%)                      |                                       161 |                                               16379 |      5 |                 178154 | yes            |
| coin flip   |           10 |         30 |     1211 | 1011/1211 (83%)                     |                                       100 |                                               16265 |      8 |                 110944 | yes            |
| coin flip   |           10 |        100 |     1211 | 1085/1211 (90%)                     |                                        91 |                                               14786 |      8 |                 138000 | yes            |
| coin flip   |           20 |        200 |     1211 | 963/1211 (80%)                      |                                        99 |                                               14106 |      7 |                 179597 | yes            |
| coin flip   |           10 |         20 |     1211 | 910/1211 (75%)                      |                                        69 |                                               11247 |      8 |                  84654 | yes            |
| short       |            5 |         50 |     1211 | 1143/1211 (94%)                     |                                        67 |                                               10934 |      8 |                  51413 | yes            |
| short       |            5 |         25 |     1211 | 1095/1211 (90%)                     |                                        63 |                                               10170 |      8 |                  46750 | yes            |
| long        |           30 |         60 |     1211 | 842/1211 (70%)                      |                                        95 |                                                7729 |      4 |                 179886 | yes            |
| long        |           10 |         50 |     1211 | 1038/1211 (86%)                     |                                        44 |                                                7198 |      8 |                 128700 | yes            |
| long        |           20 |         60 |     1211 | 925/1211 (76%)                      |                                        67 |                                                6827 |      5 |                 175657 | yes            |
| long        |           10 |         30 |     1211 | 970/1211 (80%)                      |                                        42 |                                                6815 |      8 |                 149679 | yes            |
| short       |            5 |         15 |     1211 | 997/1211 (82%)                      |                                        40 |                                                6442 |      8 |                  51968 | yes            |
| coin flip   |            5 |         50 |     1211 | 1127/1211 (93%)                     |                                        37 |                                                5988 |      8 |                  68288 | yes            |
| long        |           10 |        100 |     1211 | 1068/1211 (88%)                     |                                        35 |                                                5720 |      8 |                 171193 | no             |
| long        |           20 |        100 |     1211 | 947/1211 (78%)                      |                                        69 |                                                5565 |      4 |                 179041 | no             |
| long        |           30 |         90 |     1211 | 865/1211 (71%)                      |                                        87 |                                                5275 |      3 |                 160645 | no             |
| coin flip   |            5 |         25 |     1211 | 1059/1211 (87%)                     |                                        26 |                                                4288 |      8 |                 106996 | yes            |
| long        |           30 |        300 |     1211 | 872/1211 (72%)                      |                                        61 |                                                3713 |      3 |                 160049 | no             |
| long        |           20 |        200 |     1211 | 950/1211 (78%)                      |                                        43 |                                                3514 |      4 |                 195218 | no             |
| coin flip   |            5 |         15 |     1211 | 966/1211 (80%)                      |                                        19 |                                                3108 |      8 |                  53759 | yes            |
| long        |           10 |         20 |     1211 | 859/1211 (71%)                      |                                        18 |                                                2997 |      8 |                 164969 | no             |
| short       |            5 |         10 |     1211 | 873/1211 (72%)                      |                                        16 |                                                2526 |      8 |                  53661 | yes            |
| long        |           30 |        150 |     1211 | 869/1211 (72%)                      |                                        37 |                                                2270 |      3 |                 187338 | no             |
| long        |            5 |         50 |     1211 | 1116/1211 (92%)                     |                                        12 |                                                2006 |      8 |                 147254 | no             |
| coin flip   |            5 |         10 |     1211 | 866/1211 (72%)                      |                                        12 |                                                1934 |      8 |                  54866 | no             |
| long        |            5 |         25 |     1211 | 1031/1211 (85%)                     |                                        -2 |                                                -373 |      8 |                 148796 | no             |
| long        |            5 |         10 |     1211 | 837/1211 (69%)                      |                                        -3 |                                                -420 |      8 |                 117177 | no             |
| long        |            5 |         15 |     1211 | 931/1211 (77%)                      |                                        -4 |                                                -719 |      8 |                 146133 | no             |

What this table says: 36 of 48 versions make money by the rule on TRAIN; the TEST ranking agrees on the best direction.
