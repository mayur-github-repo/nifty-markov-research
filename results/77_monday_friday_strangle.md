# Row 77 - sell Monday, buy back Friday

## AS REGISTERED

386 weeks, 2019-02-11 to 2026-09-21. Buybacks priced at NSE's settlement price because the contract did not trade that Friday: 0. Buybacks
priced by Black-Scholes because the strike had left the stored band (added at review): 111 legs.

Rupees per lot of 65 after charges and spread. One row is one structure, distance and trade.

|                                                        |   weeks |   credit Rs |   win % |   Rs/week, all |   TRAIN Rs/week |   TRAIN t |   TEST Rs/week |   TEST t |   worst week | passes   |
|:-------------------------------------------------------|--------:|------------:|--------:|---------------:|----------------:|----------:|---------------:|---------:|-------------:|:---------|
| ('put', 1.0, 'sell Mon, buy back Fri')                 |     381 |     2,902.2 |    79.8 |          718.8 |           780.1 |       3.4 |          612.1 |      1.6 |    -29,552.0 |          |
| ('put', 1.0, 'CONTROL: sell Mon, hold to expiry')      |     381 |     2,902.2 |    89.5 |          892.8 |           553.3 |       0.8 |        1,484.0 |      3.0 |   -112,083.9 |          |
| ('put', 1.5, 'sell Mon, buy back Fri')                 |     375 |     1,577.0 |    84.5 |          584.2 |           565.4 |       4.9 |          616.1 |      3.1 |    -16,580.6 | PASS     |
| ('put', 1.5, 'CONTROL: sell Mon, hold to expiry')      |     375 |     1,577.0 |    96.0 |          995.6 |           617.0 |       1.9 |        1,638.6 |     11.1 |    -54,236.8 |          |
| ('put', 2.0, 'sell Mon, buy back Fri')                 |     364 |       893.9 |    87.4 |          389.2 |           341.5 |       4.7 |          466.3 |      3.9 |    -11,261.1 | PASS     |
| ('put', 2.0, 'CONTROL: sell Mon, hold to expiry')      |     364 |       893.9 |    98.6 |          776.6 |           589.7 |       6.3 |        1,079.2 |     13.5 |    -11,664.7 |          |
| ('call', 1.0, 'sell Mon, buy back Fri')                |     381 |     2,135.0 |    73.8 |          333.6 |            87.4 |       0.6 |          762.1 |      2.5 |    -23,732.1 | PASS     |
| ('call', 1.0, 'CONTROL: sell Mon, hold to expiry')     |     381 |     2,135.0 |    87.9 |          253.6 |          -228.9 |      -0.6 |        1,093.7 |      1.9 |    -49,193.5 |          |
| ('call', 1.5, 'sell Mon, buy back Fri')                |     376 |       782.2 |    81.4 |          264.1 |           171.8 |       3.3 |          421.6 |      3.4 |    -12,559.0 | PASS     |
| ('call', 1.5, 'CONTROL: sell Mon, hold to expiry')     |     376 |       782.2 |    95.7 |          259.5 |            62.4 |       0.3 |          595.7 |      2.4 |    -28,897.0 |          |
| ('call', 2.0, 'sell Mon, buy back Fri')                |     353 |       362.8 |    90.4 |          194.5 |           177.9 |       7.3 |          221.0 |      6.5 |     -3,359.3 | PASS     |
| ('call', 2.0, 'CONTROL: sell Mon, hold to expiry')     |     353 |       362.8 |    98.6 |          266.3 |           187.4 |       2.1 |          392.2 |     13.3 |    -16,173.3 |          |
| ('strangle', 1.0, 'sell Mon, buy back Fri')            |     380 |     5,023.7 |    74.7 |        1,049.0 |           861.5 |       3.6 |        1,374.2 |      3.2 |    -26,094.7 | PASS     |
| ('strangle', 1.0, 'CONTROL: sell Mon, hold to expiry') |     380 |     5,023.7 |    79.7 |        1,122.7 |           283.5 |       0.4 |        2,577.7 |      3.6 |   -108,373.1 |          |
| ('strangle', 1.5, 'sell Mon, buy back Fri')            |     375 |     2,357.1 |    83.2 |          850.0 |           739.5 |       6.2 |        1,037.7 |      4.5 |    -15,284.6 | PASS     |
| ('strangle', 1.5, 'CONTROL: sell Mon, hold to expiry') |     375 |     2,357.1 |    92.5 |        1,251.7 |           672.9 |       1.7 |        2,234.3 |      8.3 |    -53,017.1 |          |
| ('strangle', 2.0, 'sell Mon, buy back Fri')            |     352 |     1,237.0 |    87.5 |          557.6 |           501.0 |       6.3 |          647.6 |      5.3 |    -10,966.2 | PASS     |
| ('strangle', 2.0, 'CONTROL: sell Mon, hold to expiry') |     352 |     1,237.0 |    97.2 |        1,019.2 |           755.7 |       5.7 |        1,437.8 |     15.4 |    -15,813.2 |          |

Sell Monday, buy back Friday, strangle, rupees per lot summed by year:

|   year |    1.0 |    1.5 |    2.0 |
|-------:|-------:|-------:|-------:|
|   2019 | 46,322 | 29,254 | 22,079 |
|   2020 | 14,654 | 26,211 |  7,462 |
|   2021 | 56,331 | 45,701 | 34,219 |
|   2022 | 69,954 | 51,039 | 25,329 |
|   2023 | 21,115 | 23,213 | 19,827 |
|   2024 | 60,921 | 35,355 | 19,997 |
|   2025 | 65,730 | 52,482 | 35,271 |
|   2026 | 63,604 | 55,494 | 32,098 |

Worst five weeks, 1.5 sigma strangle, sell Monday buy back Friday:

| week_start          | exit                |   strangle_fri |   strangle_credit |   put_move_fri |
|:--------------------|:--------------------|---------------:|------------------:|---------------:|
| 2024-12-16 00:00:00 | 2024-12-20 00:00:00 |    -15,284.625 |         3,220.750 |         -0.044 |
| 2020-02-24 00:00:00 | 2020-02-28 00:00:00 |    -13,334.868 |         1,553.500 |         -0.053 |
| 2025-03-17 00:00:00 | 2025-03-21 00:00:00 |    -11,612.241 |         1,868.750 |          0.037 |
| 2024-09-30 00:00:00 | 2024-10-04 00:00:00 |     -8,454.224 |         2,886.000 |         -0.031 |
| 2023-01-23 00:00:00 | 2023-01-27 00:00:00 |     -7,069.308 |         1,612.000 |         -0.028 |

## ALWAYS TRADE (added at review)

386 weeks, 2019-02-11 to 2026-09-21. Buybacks priced at NSE's settlement price because the contract did not trade that Friday: 0. Buybacks
priced by Black-Scholes because the strike had left the stored band (added at review): 138 legs.

Rupees per lot of 65 after charges and spread. One row is one structure, distance and trade.

|                                                        |   weeks |   credit Rs |   win % |   Rs/week, all |   TRAIN Rs/week |   TRAIN t |   TEST Rs/week |   TEST t |   worst week | passes   |
|:-------------------------------------------------------|--------:|------------:|--------:|---------------:|----------------:|----------:|---------------:|---------:|-------------:|:---------|
| ('put', 1.0, 'sell Mon, buy back Fri')                 |     385 |     3,134.5 |    80.0 |          859.6 |           999.5 |       3.6 |          612.1 |      1.6 |    -29,552.0 |          |
| ('put', 1.0, 'CONTROL: sell Mon, hold to expiry')      |     385 |     3,134.5 |    89.6 |        1,145.4 |           954.1 |       1.4 |        1,484.0 |      3.0 |   -112,083.9 |          |
| ('put', 1.5, 'sell Mon, buy back Fri')                 |     385 |     1,845.4 |    84.7 |          696.1 |           741.3 |       3.3 |          616.1 |      3.1 |    -23,598.0 | PASS     |
| ('put', 1.5, 'CONTROL: sell Mon, hold to expiry')      |     385 |     1,845.4 |    95.8 |          985.2 |           616.0 |       1.0 |        1,638.6 |     11.1 |   -112,083.9 |          |
| ('put', 2.0, 'sell Mon, buy back Fri')                 |     385 |     1,232.5 |    87.3 |          544.5 |           588.7 |       2.9 |          466.3 |      3.9 |    -23,598.0 | PASS     |
| ('put', 2.0, 'CONTROL: sell Mon, hold to expiry')      |     385 |     1,232.5 |    98.2 |          690.6 |           471.1 |       0.8 |        1,079.2 |     13.5 |   -112,083.9 |          |
| ('call', 1.0, 'sell Mon, buy back Fri')                |     385 |     2,274.7 |    73.8 |          329.7 |            85.3 |       0.5 |          762.1 |      2.5 |    -23,732.1 | PASS     |
| ('call', 1.0, 'CONTROL: sell Mon, hold to expiry')     |     385 |     2,274.7 |    87.8 |          300.0 |          -148.4 |      -0.4 |        1,093.7 |      1.9 |    -49,193.5 |          |
| ('call', 1.5, 'sell Mon, buy back Fri')                |     385 |       950.7 |    81.0 |          257.0 |           164.0 |       1.4 |          421.6 |      3.4 |    -21,984.4 | PASS     |
| ('call', 1.5, 'CONTROL: sell Mon, hold to expiry')     |     385 |       950.7 |    95.6 |          327.3 |           175.7 |       0.8 |          595.7 |      2.4 |    -28,897.0 |          |
| ('call', 2.0, 'sell Mon, buy back Fri')                |     385 |       577.4 |    89.1 |          187.8 |           150.4 |       1.3 |          254.0 |      6.0 |    -21,984.4 | PASS     |
| ('call', 2.0, 'CONTROL: sell Mon, hold to expiry')     |     385 |       577.4 |    97.9 |          288.5 |           205.5 |       1.3 |          435.4 |      9.6 |    -20,966.6 |          |
| ('strangle', 1.0, 'sell Mon, buy back Fri')            |     385 |     5,409.1 |    74.8 |        1,189.3 |         1,084.8 |       4.1 |        1,374.2 |      3.2 |    -26,094.7 | PASS     |
| ('strangle', 1.0, 'CONTROL: sell Mon, hold to expiry') |     385 |     5,409.1 |    80.0 |        1,445.4 |           805.6 |       1.0 |        2,577.7 |      3.6 |   -108,373.1 |          |
| ('strangle', 1.5, 'sell Mon, buy back Fri')            |     385 |     2,796.1 |    83.1 |          953.1 |           905.4 |       4.5 |        1,037.7 |      4.5 |    -23,981.0 | PASS     |
| ('strangle', 1.5, 'CONTROL: sell Mon, hold to expiry') |     385 |     2,796.1 |    92.5 |        1,312.5 |           791.7 |       1.2 |        2,234.3 |      8.3 |   -110,513.9 |          |
| ('strangle', 2.0, 'sell Mon, buy back Fri')            |     385 |     1,809.8 |    87.5 |          732.3 |           739.1 |       4.1 |          720.3 |      5.5 |    -23,981.0 | PASS     |
| ('strangle', 2.0, 'CONTROL: sell Mon, hold to expiry') |     385 |     1,809.8 |    96.4 |          979.1 |           676.6 |       1.1 |        1,514.6 |     13.9 |   -110,513.9 |          |

Sell Monday, buy back Friday, strangle, rupees per lot summed by year:

|   year |    1.0 |    1.5 |    2.0 |
|-------:|-------:|-------:|-------:|
|   2019 | 46,025 | 29,254 | 25,292 |
|   2020 | 74,189 | 74,421 | 65,552 |
|   2021 | 56,331 | 45,701 | 35,981 |
|   2022 | 69,954 | 51,039 | 35,878 |
|   2023 | 21,115 | 23,213 | 19,827 |
|   2024 | 60,921 | 35,355 | 27,547 |
|   2025 | 65,730 | 52,482 | 37,446 |
|   2026 | 63,604 | 55,494 | 34,419 |

Worst five weeks, 1.5 sigma strangle, sell Monday buy back Friday:

| week_start          | exit                |   strangle_fri |   strangle_credit |   put_move_fri |
|:--------------------|:--------------------|---------------:|------------------:|---------------:|
| 2020-03-09 00:00:00 | 2020-03-13 00:00:00 |    -23,980.973 |         2,424.500 |         -0.047 |
| 2024-12-16 00:00:00 | 2024-12-20 00:00:00 |    -15,284.625 |         3,220.750 |         -0.044 |
| 2020-02-24 00:00:00 | 2020-02-28 00:00:00 |    -13,334.868 |         1,553.500 |         -0.053 |
| 2025-03-17 00:00:00 | 2025-03-21 00:00:00 |    -11,612.241 |         1,868.750 |          0.037 |
| 2024-09-30 00:00:00 | 2024-10-04 00:00:00 |     -8,454.224 |         2,886.000 |         -0.031 |

## ALWAYS TRADE at the last traded price, 2024 on (added at review)

386 weeks, 2019-02-11 to 2026-09-21. Buybacks priced at NSE's settlement price because the contract did not trade that Friday: 0. Buybacks
priced by Black-Scholes because the strike had left the stored band (added at review): 15 legs.

Rupees per lot of 65 after charges and spread. One row is one structure, distance and trade.

|                                                        |   weeks |   credit Rs |   win % |   Rs/week, all |   TRAIN Rs/week |   TRAIN t |   TEST Rs/week |   TEST t |   worst week | passes   |
|:-------------------------------------------------------|--------:|------------:|--------:|---------------:|----------------:|----------:|---------------:|---------:|-------------:|:---------|
| ('put', 1.0, 'sell Mon, buy back Fri')                 |     138 |     3,359.6 |    73.2 |          702.6 |             nan |       nan |          702.6 |      1.9 |    -28,430.5 |          |
| ('put', 1.0, 'CONTROL: sell Mon, hold to expiry')      |     138 |     3,359.6 |    86.2 |        1,471.1 |             nan |       nan |        1,471.1 |      3.0 |    -19,345.5 |          |
| ('put', 1.5, 'sell Mon, buy back Fri')                 |     138 |     1,826.3 |    81.2 |          658.5 |             nan |       nan |          658.5 |      3.4 |    -15,650.8 |          |
| ('put', 1.5, 'CONTROL: sell Mon, hold to expiry')      |     138 |     1,826.3 |    96.4 |        1,628.3 |             nan |       nan |        1,628.3 |     10.8 |     -7,439.2 |          |
| ('put', 2.0, 'sell Mon, buy back Fri')                 |     138 |     1,075.5 |    85.5 |          487.2 |             nan |       nan |          487.2 |      4.3 |     -8,059.9 |          |
| ('put', 2.0, 'CONTROL: sell Mon, hold to expiry')      |     138 |     1,075.5 |   100.0 |        1,070.2 |             nan |       nan |        1,070.2 |     13.6 |        337.3 |          |
| ('call', 1.0, 'sell Mon, buy back Fri')                |     138 |     2,802.9 |    80.4 |          797.3 |             nan |       nan |          797.3 |      2.6 |    -23,722.4 |          |
| ('call', 1.0, 'CONTROL: sell Mon, hold to expiry')     |     138 |     2,802.9 |    91.3 |        1,077.6 |             nan |       nan |        1,077.6 |      1.9 |    -48,217.1 |          |
| ('call', 1.5, 'sell Mon, buy back Fri')                |     138 |     1,027.0 |    84.8 |          449.2 |             nan |       nan |          449.2 |      3.5 |    -12,529.6 |          |
| ('call', 1.5, 'CONTROL: sell Mon, hold to expiry')     |     138 |     1,027.0 |    96.4 |          603.4 |             nan |       nan |          603.4 |      2.4 |    -23,540.4 |          |
| ('call', 2.0, 'sell Mon, buy back Fri')                |     138 |       473.8 |    90.6 |          277.4 |             nan |       nan |          277.4 |      5.5 |     -3,252.0 |          |
| ('call', 2.0, 'CONTROL: sell Mon, hold to expiry')     |     138 |       473.8 |    99.3 |          449.9 |             nan |       nan |          449.9 |      8.3 |     -2,504.2 |          |
| ('strangle', 1.0, 'sell Mon, buy back Fri')            |     138 |     6,162.5 |    73.2 |        1,499.9 |             nan |       nan |        1,499.9 |      3.5 |    -25,060.7 |          |
| ('strangle', 1.0, 'CONTROL: sell Mon, hold to expiry') |     138 |     6,162.5 |    79.7 |        2,548.7 |             nan |       nan |        2,548.7 |      3.5 |    -35,180.5 |          |
| ('strangle', 1.5, 'sell Mon, buy back Fri')            |     138 |     2,853.3 |    84.1 |        1,107.7 |             nan |       nan |        1,107.7 |      4.8 |    -14,442.4 |          |
| ('strangle', 1.5, 'CONTROL: sell Mon, hold to expiry') |     138 |     2,853.3 |    93.5 |        2,231.7 |             nan |       nan |        2,231.7 |      8.1 |    -20,472.3 |          |
| ('strangle', 2.0, 'sell Mon, buy back Fri')            |     138 |     1,549.4 |    90.6 |          764.6 |             nan |       nan |          764.6 |      5.9 |     -7,592.9 |          |
| ('strangle', 2.0, 'CONTROL: sell Mon, hold to expiry') |     138 |     1,549.4 |    99.3 |        1,520.1 |             nan |       nan |        1,520.1 |     13.5 |     -1,920.3 |          |

Sell Monday, buy back Friday, strangle, rupees per lot summed by year:

|   year |    1.0 |    1.5 |    2.0 |
|-------:|-------:|-------:|-------:|
|   2019 |      0 |      0 |      0 |
|   2020 |      0 |      0 |      0 |
|   2021 |      0 |      0 |      0 |
|   2022 |      0 |      0 |      0 |
|   2023 |      0 |      0 |      0 |
|   2024 | 70,302 | 40,875 | 30,976 |
|   2025 | 67,930 | 54,200 | 38,464 |
|   2026 | 68,761 | 57,789 | 36,069 |

Worst five weeks, 1.5 sigma strangle, sell Monday buy back Friday:

| week_start          | exit                |   strangle_fri |   strangle_credit |   put_move_fri |
|:--------------------|:--------------------|---------------:|------------------:|---------------:|
| 2024-12-16 00:00:00 | 2024-12-20 00:00:00 |    -14,442.390 |         3,178.500 |         -0.044 |
| 2025-03-17 00:00:00 | 2025-03-21 00:00:00 |    -11,634.777 |         1,774.500 |          0.037 |
| 2024-09-30 00:00:00 | 2024-10-04 00:00:00 |     -7,030.097 |         2,895.750 |         -0.031 |
| 2024-05-27 00:00:00 | 2024-05-31 00:00:00 |     -5,354.472 |         7,887.750 |         -0.018 |
| 2026-01-05 00:00:00 | 2026-01-09 00:00:00 |     -2,668.835 |         1,101.750 |         -0.022 |
