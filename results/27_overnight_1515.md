Is it working after cost? NO, not proven yet. It earns about Rs 1,016 per night on the test capital at the risk-managed size, and the worst run on record cost Rs 154,574 (15% of capital).

# Step 27 - hold overnight when the day is up at 15:15, after cost (roadmap row 27)

The pass is forward-only and the forward file holds 5 scoreable nights of the 250 it asks for, so the grade is NOT YET TESTABLE. The rupee
figure above is what the rule made on past data it had already been read off, not a test result.

What was tested. At 15:15, the last moment anyone can act before the close, check whether NIFTY is above yesterday's close. If it is, buy
one futures lot at the 15:15 price and sell it at the 09:15 open the next morning; otherwise stay out. Three controls: the same rule read
and entered at 15:29 (what step 4 did), the down days, and every night unconditionally. Tradeable minute-bar prices 2015-01-09 to
2026-05-15, 2,784 tradeable nights. The cost is 0.0568% of the contract value per round trip at the discount broker, from costs.py; rupees are for one
lot of 75.

What happened. Over 2015-01-12 to 2021-12-31 the rule made +0.0957% of the index a night, Rs 839 a lot, t-stat 4.28 (the average is 4.3
times its luck-wobble; above 2 is hard to get by chance). Over 2022-01-03 to 2026-05-13 it made +0.0680% a night, Rs 1,016 a lot, t-stat
3.06, on 560 nights. Since 2024, the stretch closest to what the forward test will meet, it made Rs 775 a night at t-stat 1.43, which luck
alone could produce. Deciding at 15:15 instead of 15:29 changes the label on 115 of 2784 (4%) of nights and costs +0.0047 points a night in
the second period.

Why it is not proven. Both periods are in-sample: step 4 had already read the 2022+ data for the overnight rule, so these numbers estimate
the size of the prize, they do not test it. The registry's pass mark is written on forward nights only: forward mean gap per night > 0.10%
at p<0.05, 250-night stopping rule (research/evidence-audit.md sec 5 item 5). At the second period's average and spread a t-stat of 2 needs
240 nights (within the 250-night stopping rule); at the since-2024 figures it needs 573 nights (beyond the 250-night stopping rule). What no
table here prices: the overnight gap that pays the rule can also open far against it with no chance to exit, and a bid-ask spread crossed at
15:15 and 09:15 is not in the cost.

## Every strategy, 2022-01-03 to 2026-05-13, in-sample

One row is one strategy over the period, after cost, one lot. 'Profit per night' is the average over the nights held; 't-stat' is that
average divided by its luck-wobble; 'worst losing run' is the largest fall from a high point to a later low point of the running rupee
total.

| strategy                                    |   nights held | nights that made money   |   profit per night, % of index |   profit per night, Rs (one lot) |   t-stat |   total over the period, % |   worst losing run, Rs (one lot) |
|:--------------------------------------------|--------------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------:|---------------------------------:|
| up at 15:15, buy at 15:15                   |           560 | 331 of 560 (59%)         |                          0.068 |                           +1,016 |    3.060 |                        +45 |                         -116,669 |
| up at 15:29, buy at 15:29 (what step 4 did) |           549 | 339 of 549 (62%)         |                          0.073 |                           +1,111 |    3.260 |                        +48 |                         -122,791 |
| down at 15:15, buy at 15:15 (control)       |           508 | 246 of 508 (48%)         |                         -0.062 |                           -1,006 |   -2.170 |                        -28 |                         -572,221 |
| every night, buy at 15:15 (control)         |         1,068 | 577 of 1068 (54%)        |                          0.006 |                              +54 |    0.330 |                         +5 |                         -291,777 |

What this table says: the rule made Rs 1,016 a night against Rs 54 for holding every night, so the up-at-15:15 condition is doing work in
this period; the t-stat of 3.06 is on data the rule was read off.

## Every strategy, 2015-01-12 to 2021-12-31, in-sample

One row is one strategy over the period, after cost, one lot. 'Profit per night' is the average over the nights held; 't-stat' is that
average divided by its luck-wobble; 'worst losing run' is the largest fall from a high point to a later low point of the running rupee
total.

| strategy                                    |   nights held | nights that made money   |   profit per night, % of index |   profit per night, Rs (one lot) |   t-stat |   total over the period, % |   worst losing run, Rs (one lot) |
|:--------------------------------------------|--------------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------:|---------------------------------:|
| up at 15:15, buy at 15:15                   |           928 | 633 of 928 (68%)         |                          0.096 |                             +839 |    4.280 |                       +138 |                         -154,574 |
| up at 15:29, buy at 15:29 (what step 4 did) |           926 | 625 of 926 (67%)         |                          0.090 |                             +784 |    4.190 |                       +126 |                         -133,770 |
| down at 15:15, buy at 15:15 (control)       |           788 | 494 of 788 (63%)         |                          0.094 |                             +730 |    3.980 |                       +106 |                          -75,807 |
| every night, buy at 15:15 (control)         |         1,716 | 1127 of 1716 (66%)       |                          0.095 |                             +789 |    5.850 |                       +390 |                         -217,280 |

What this table says: the rule made Rs 839 a night against Rs 789 for holding every night, so the up-at-15:15 condition is doing work in
this period; the t-stat of 4.28 is on data the rule was read off.

## Year by year, the rule against every night, after cost

One row is one calendar year. The rule's nights, how many made money, its profit per night and the year's total, then the profit per night
of holding every night instead.

|   year |   nights the rule held | nights that made money   |   profit per night, Rs (one lot) |   total for the year, % |   every night instead, Rs per night |
|-------:|-----------------------:|:-------------------------|---------------------------------:|------------------------:|------------------------------------:|
|   2015 |                    114 | 78 of 114 (68%)          |                             +859 |                  16.600 |                                +493 |
|   2016 |                    127 | 83 of 127 (65%)          |                              +41 |                   1.000 |                                +318 |
|   2017 |                    140 | 97 of 140 (69%)          |                             +949 |                  20.600 |                                +812 |
|   2018 |                    135 | 90 of 135 (67%)          |                             +626 |                  10.700 |                                +374 |
|   2019 |                    127 | 85 of 127 (67%)          |                           +1,130 |                  17.900 |                                +849 |
|   2020 |                    145 | 97 of 145 (67%)          |                             +635 |                   6.800 |                              +1,134 |
|   2021 |                    140 | 103 of 140 (74%)         |                           +1,588 |                  20.000 |                              +1,531 |
|   2022 |                    127 | 78 of 127 (61%)          |                             +947 |                   9.900 |                                -409 |
|   2023 |                    140 | 89 of 140 (64%)          |                           +1,584 |                  16.500 |                                +894 |
|   2024 |                    130 | 81 of 130 (62%)          |                           +1,339 |                  10.600 |                                +709 |
|   2025 |                    120 | 64 of 120 (53%)          |                             +560 |                   3.900 |                                -395 |
|   2026 |                     43 | 19 of 43 (44%)           |                             -328 |                  -1.300 |                              -1,530 |

What this table says: the good years are 2015, 2017, 2019, 2021 and 2023; 2025 and the part of 2026 in the file are negative.

## What this is worth on the test capital

One futures lot needs about Rs 207,970 of overnight margin at 13% of the contract value at 2022+ index levels. Earnings are the 2022-01-03
to 2026-05-13 average; the worst run is the worst on the whole record.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per night, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             207,970 |                 +1,016 |               -154,574 |                               15 |
| all-in       |      4 |             831,881 |                 +4,065 |               -618,295 |                               62 |

What this table says: at the risk-managed size of 1 lot it makes about Rs +1,016 per night and the worst run on record would have cost Rs
154,574; all-in at 4 lots the same run costs Rs 618,295, 62% of the capital.

## The forward test

Roadmap row 27, verbatim: "one state, fixed here: D(t) > 0 as read at 15:15 (price at 15:15 above yesterday's close); long 15:15 -> 09:15
open on those days only. Control: every night, and D(t) <= 0 nights". Pass criterion, verbatim: "forward mean gap per night > 0.10% at
p<0.05, 250-night stopping rule (research/evidence-audit.md sec 5 item 5)". The forward series is collected by 27_collect_1515.py into
data/NIFTY 50_1515.csv from Yahoo 1-minute bars (run once a day after 16:00 IST; Yahoo keeps about 7 days) and is scored on that file alone.
Scoreable nights so far: 5 of 250. Nothing passes or fails until then; stop early if the running average sits at the since-2024 level or
below.
