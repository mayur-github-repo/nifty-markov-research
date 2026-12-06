Is it working after cost? NO. It earns about Rs 59 per night on the test capital at the risk-managed size, and the worst run on record cost Rs 298,592 (30% of capital).

# Step 4 - holding NIFTY overnight only, after cost

What was tested. Buy one NIFTY futures lot at the last price before the 15:30 close and sell it at the 09:15 open the next morning, every
night, on tradeable minute-bar prices from 2015-01-09 to 2026-05-15. The idea comes from the literature (the index's drift is earned
overnight, not during the session), so it was fixed before the data was read. Two filtered versions, holding only after an up day or after a
session-up day, were added after looking at step 2, so they are in-sample and flattering. The cost is 0.0568% of the contract value per
round trip at the discount broker, from costs.py; rupees are for one lot of 75, margin 13% of the contract value.

What happened. Over the whole file, holding every night made +0.0542% of the index a night after cost, about Rs 458 a lot, with a t-stat of
4.50 (the average is 4.5 times its luck-wobble; above 2 is hard to get by chance). But the rules were fixed on 2015-2021 data, so only
2022-01-01 onward counts as a test, and there the same trade made +0.0065% a night, Rs 59 a lot, on 1,072 nights with a t-stat of 0.36:
indistinguishable from zero. At that average and spread it would take 32,413 nights to reach a t-stat of 2, against the 1,072 the window
holds.

Why. The average night is worth a few hundredths of a percent of the index and the round trip eats most of it, so the answer turns on the
last two years, which were weak. The filtered version, holding only after an up day, shows +0.0726% a night (t-stat 3.27) since 2022-01-01,
but that filter was chosen after seeing the data and was not visible before the split, so the number is not evidence. Two things no table
here prices: the same overnight gap that pays the trade can open far against it with no chance to exit, and the bid-ask spread crossed at
15:29 and 09:15 is not in the cost. Step 27 re-runs this with the decision taken at 15:15, the last time anyone can act, and runs the
forward test.

## Every strategy, 2022-01-01 onward: the test window

One row is one strategy over 2022-01-03 to 2026-05-15, after cost, one lot. 'Profit per night' is the average over the nights held; 't-stat'
is that average divided by its luck-wobble; 'worst fall of the running total' is the largest fall from a peak of the compounded total;
'worst losing run' is the same in rupees for one lot, added up night by night. Owning the index throughout is the benchmark and pays no
cost.

| strategy                                                 | nights held   | nights that made money   |   profit per night, % of index |   profit per night, Rs (one lot) |   t-stat |   total over the window, % |   worst fall of the running total, % |   worst losing run, Rs (one lot) |
|:---------------------------------------------------------|:--------------|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------:|-------------------------------------:|---------------------------------:|
| hold every night                                         | 1,072         | 589 of 1072 (55%)        |                          0.006 |                              +59 |    0.360 |                         +5 |                                  -15 |                         -298,592 |
| hold the night after an up day (chosen in-sample)        | 550           | 340 of 550 (62%)         |                          0.073 |                           +1,110 |    3.270 |                        +48 |                                   -7 |                         -122,791 |
| hold the night after a session-up day (chosen in-sample) | 521           | 313 of 521 (60%)         |                          0.072 |                           +1,138 |    3.000 |                        +44 |                                   -5 |                          -87,496 |
| hold the session, 09:15 to 15:29 (the mirror)            | 1,075         | 493 of 1075 (46%)        |                         -0.088 |                           -1,448 |   -4.140 |                        -62 |                                  -65 |                       -1,668,320 |
| own the index throughout                                 | every day     |                          |                                |                                  |          |                        +37 |                                  -16 |                                  |

What this table says: holding every night since 2022-01-01 made Rs 59 a night at a t-stat of 0.36; the filtered rows look better but were
chosen with hindsight; holding the session instead loses steadily.

## Every strategy, whole file 2015-01-09 to 2026-05-15

Same rows and columns over the whole file. The overnight rows before 2022 are the data the rules were read off, so they flatter.

| strategy                                                 | nights held   | nights that made money   |   profit per night, % of index |   profit per night, Rs (one lot) |   t-stat |   total over the window, % |   worst fall of the running total, % |   worst losing run, Rs (one lot) |
|:---------------------------------------------------------|:--------------|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------:|-------------------------------------:|---------------------------------:|
| hold every night                                         | 2,789         | 1713 of 2789 (61%)       |                          0.054 |                             +458 |    4.500 |                       +328 |                                  -29 |                         -298,592 |
| hold the night after an up day (chosen in-sample)        | 1,475         | 964 of 1475 (65%)        |                          0.084 |                             +906 |    5.270 |                       +234 |                                  -18 |                         -133,770 |
| hold the night after a session-up day (chosen in-sample) | 1,306         | 845 of 1306 (65%)        |                          0.094 |                           +1,006 |    5.170 |                       +230 |                                  -20 |                         -151,516 |
| hold the session, 09:15 to 15:29 (the mirror)            | 2,794         | 1228 of 2794 (44%)       |                         -0.125 |                           -1,321 |   -7.870 |                        -97 |                                  -97 |                       -3,766,573 |
| own the index throughout                                 | every day     |                          |                                |                                  |          |                       +186 |                                  -38 |                                  |

What this table says: over the whole file every overnight version is positive after cost and the session version is deeply negative; the
drift of the index is earned overnight. The strength is in the early years.

## Year by year, after cost

One row is one calendar year. Each strategy column is that year's compounded result in percent; the last column counts the nights the up-day
filter actually traded.

|   year |   own the index throughout |   hold every night |   hold the night after an up day (chosen in-sample) |   hold the night after a session-up day (chosen in-sample) |   hold the session, 09:15 to 15:29 (the mirror) |   nights traded after an up day |
|-------:|---------------------------:|-------------------:|----------------------------------------------------:|-----------------------------------------------------------:|------------------------------------------------:|--------------------------------:|
|   2015 |                       -4.1 |               18.0 |                                                15.7 |                                                       13.5 |                                           -38.2 |                             115 |
|   2016 |                        3.0 |               11.4 |                                                -0.4 |                                                        2.6 |                                           -30.1 |                             123 |
|   2017 |                       28.8 |               33.2 |                                                21.8 |                                                       15.6 |                                           -27.0 |                             145 |
|   2018 |                        3.2 |               10.8 |                                                 8.8 |                                                        8.3 |                                           -29.5 |                             130 |
|   2019 |                       12.1 |               24.3 |                                                17.5 |                                                       13.9 |                                           -31.7 |                             131 |
|   2020 |                       14.7 |               26.2 |                                                 8.3 |                                                       17.9 |                                           -31.7 |                             146 |
|   2021 |                       24.3 |               33.5 |                                                16.1 |                                                       16.9 |                                           -31.2 |                             135 |
|   2022 |                        4.3 |               -5.9 |                                                 9.5 |                                                        7.0 |                                           -16.2 |                             121 |
|   2023 |                       19.9 |               17.9 |                                                16.8 |                                                       11.0 |                                           -23.0 |                             138 |
|   2024 |                        8.9 |                8.0 |                                                12.4 |                                                        9.0 |                                           -23.7 |                             129 |
|   2025 |                       10.4 |               -4.8 |                                                 4.5 |                                                        9.0 |                                           -13.1 |                             120 |
|   2026 |                       -9.3 |               -7.7 |                                                -1.5 |                                                        2.4 |                                           -11.2 |                              42 |

What this table says: the overnight profit is not spread evenly; a handful of years carry it and the recent years are the weak ones, which
is why the test window cannot tell it from zero.

## What this is worth on the test capital

One futures lot is about Rs 1,600,390 of index at test-window levels and needs about Rs 208,051 of overnight margin at 13%. Earnings are the
average since 2022-01-01; the worst run is the worst on the whole record for holding every night.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per night, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             208,051 |                    +59 |               -298,592 |                               30 |
| all-in       |      4 |             832,203 |                   +238 |             -1,194,366 |                              119 |

What this table says: at the risk-managed size of 1 lot it makes about Rs +59 per night and the worst run on record would have cost Rs
298,592; all-in at 4 lots the same run costs Rs 1,194,366, 119% of the capital. Even one lot breaks the 20% limit, so the risk-managed row
is shown at one lot and is not a size this capital can carry.
