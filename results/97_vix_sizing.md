Is sizing T1 by India VIX working after cost? YES. The VIX book earns Rs 98,277 a year on the test capital with a worst run on daily marks of Rs
68,226; 3 lots every week earns Rs 144,483 a year with a worst run of Rs 134,594. Profit a year per rupee of worst run, 2019-2023 / 2024 on:
VIX book 1.13 / 2.03, 3 lots 1.02 / 1.55.

# Row 97 - size T1 by India VIX, or 3 lots every week?

Terms are explained in plain words in GLOSSARY.md. Every rupee figure is after the discount broker's charges and row 77's half-spread, through row
77's own cost function; a book's rupees are its lots times row 77's result for one lot of 65, at the NIFTY level of each week.

What was tested. Row 96 found that the lots T1 can carry within the 20% limit fall as India VIX rises, because the same surprise, counted in
sigmas, costs more rupees when India VIX is high. This row turns that into a weekly rule: read the lot count from a fixed table at each
Monday's India VIX (more lots when India VIX is low, fewer when it is high, none in extreme weeks), and compares it with 3 lots every week
on the 385 weeks row 77 was built on. The weeks were studied before, so this is a check of a risk design, not new evidence that the trade
works.

## The rule, registered before the run

```
 (as registered in research/roadmap.md row 97 on 2026-11-14, before any lot count was applied to any week)
    THE LOT TABLE, computed once at row 96's reference position: NIFTY 25,044.65, an 8-day expiry, the put and call 1.5 sigmas
        away on the 50-point grid (sigma = India VIX / 100 x sqrt(8 / 365)), sold at row 77's bs_price at that India VIX;
        moved up and down by row 96's S2 (the largest excursion in results/96_stress_weeks.csv, 3.06 sigmas, at full
        precision) on a Friday with 4 days left; both legs bought back at row 77's bs_price at India VIX x 1.25 after row 77's
        cost(), the worse direction counting (row 96's own functions). Lots = the most whole lots whose loss stays within
        Rs 2,00,000 (20% of the test capital), at most 5 (all-in at that NIFTY level, margin 11% of notional assumed), and 0 when
        even 1 lot breaks it (that week is not traded).
    THE VIX BOOK: each of row 77's 385 weeks (comp_b(), tied out first to the paisa and to row 79's 44,865) takes lots = the
        lot table at its entry-day India VIX, times its per-lot result and its daily marks.
    THE FIXED BOOK: 3 lots every week (row 96's size); tied out first to row 94's no-stop scores, 1.02 and 1.55.
    MEASURED for both books, in rupees on the test capital at the backtest's own NIFTY levels: profit a year (each half's total over
        its years, as row 94); worst week; worst losing run on daily marks and its share of capital; profit a year per rupee
        of worst run; each for 2019-2023, 2024 on and all weeks (a week by its start), plus by year; the weeks at each lot
        count and the weeks not traded; the lot table as India VIX bands; the weeks where the books differ most; and,
        reported only, the forward ledger's settled weeks under both books.
    BAR: the VIX book helps only if (a) its profit a year per rupee of worst run on daily marks beats the fixed book in both
        2019-2023 and 2024 on, the bar of rows 87, 94 and 95, and (b) its worst run on daily marks over all 385 weeks stays
        within 20% of the test capital. One candidate, so no Bonferroni; the weeks were studied before, so a pass makes the lot
        table only a candidate for future weeks.
```

## Checks before anything new

One row is one published figure the rebuilt record must reproduce before anything new is computed.

| check                                                                | published                      | rebuilt                                               | same   |
|:---------------------------------------------------------------------|:-------------------------------|:------------------------------------------------------|:-------|
| row 77's 385 weeks rebuilt through comp_b(), every week to the paisa | 385 weeks, Rs +953 a lot of 65 | 385 weeks, Rs +953; largest gap on any week Rs 0.0000 | yes    |
| row 79's worst losing run on daily marks, one lot                    | 44,865                         | 44,865                                                | yes    |
| row 94's no-stop score, 2019-2023 (3 lots score the same as 1)       | 1.02                           | 1.02                                                  | yes    |
| row 94's no-stop score, 2024 on (3 lots score the same as 1)         | 1.55                           | 1.55                                                  | yes    |

What this table says: the rebuilt weeks and the fixed book's scores are the ones rows 77, 79 and 94 published.

## The lot table: lots by India VIX

Worked out once at row 96's reference position: NIFTY 25,044.65, an 8-day expiry, strikes 1.5 sigmas away, and a move of 3.0566 sigmas (row
96's largest of 2008-2026) on a Friday. Lots keep that move's loss within Rs 2,00,000; at most 5 (the margin's limit, 11% of notional
assumed). One row is one band of India VIX.

|   India VIX from |     to |   lots |
|-----------------:|-------:|-------:|
|            8.000 | 10.250 |      5 |
|           10.300 | 10.300 |      4 |
|           10.350 | 10.600 |      5 |
|           10.650 | 12.800 |      4 |
|           12.850 | 12.900 |      3 |
|           12.950 | 13.200 |      4 |
|           13.250 | 17.000 |      3 |
|           17.050 | 17.250 |      2 |
|           17.300 | 17.400 |      3 |
|           17.450 | 24.850 |      2 |
|           24.900 | 25.000 |      1 |
|           25.050 | 25.250 |      2 |
|           25.300 | 46.400 |      1 |
|           46.450 | 46.550 |      0 |
|           46.600 | 46.750 |      1 |
|           46.800 | 90.000 |      0 |

What this table says: the table gives more lots when India VIX is low and fewer when it is high; at the top of the range it gives none, and
those weeks are not traded. Where a narrow band jumps back (for example 2 lots at India VIX 17.05-17.25 but 3 at 17.30-17.40), the cause is
the strikes rounding to the 50-point grid: near some levels the loss of one more lot sits right at the Rs 2,00,000 limit, and a 50-point
step in a strike tips it either way. Smoothing the bands would be a new rule and needs its own registered row.

## The two books, week by week, 2019-2026

One row is one book in one stretch of weeks, in rupees on the test capital. 'Profit a year per rupee of worst run' is the bar: higher is better,
and the VIX book must beat 3 lots in both 2019-2023 and 2024 on.

|                                    | weeks traded   |   average lots |   profit a year, Rs |   worst week, Rs |   worst run on daily marks, Rs |   worst run, % of capital |   profit a year per rupee of worst run |
|:-----------------------------------|:---------------|---------------:|--------------------:|-----------------:|-------------------------------:|--------------------------:|---------------------------------------:|
| ('2019-2023', '3 lots every week') | 247 of 247     |          3.000 |            +137,509 |          -71,943 |                       -134,594 |                    13.500 |                                  1.020 |
| ('2019-2023', 'VIX book')          | 243 of 247     |          2.580 |             +76,271 |          -40,005 |                        -67,636 |                     6.800 |                                  1.130 |
| ('2024 on', '3 lots every week')   | 138 of 138     |          3.000 |            +158,481 |          -45,854 |                       -102,339 |                    10.200 |                                  1.550 |
| ('2024 on', 'VIX book')            | 138 of 138     |          3.220 |            +138,838 |          -45,854 |                        -68,226 |                     6.800 |                                  2.030 |
| ('all weeks', '3 lots every week') | 385 of 385     |          3.000 |            +144,483 |          -71,943 |                       -134,594 |                    13.500 |                                  1.070 |
| ('all weeks', 'VIX book')          | 381 of 385     |          2.810 |             +98,277 |          -45,854 |                        -68,226 |                     6.800 |                                  1.440 |

What this table says: the VIX book scores 1.13 against 1.02 in 2019-2023 (better) and 2.03 against 1.55 from 2024 on (better); its worst run
over all weeks is 6.8% of capital (within the 20% limit), so the registered bar is MET.

One row is one lot count: how many weeks the VIX book traded at it, in each half.

|   lots |   2019-2023 |   2024 on |   all weeks |
|-------:|------------:|----------:|------------:|
|      0 |           4 |         0 |           4 |
|      1 |          19 |         3 |          22 |
|      2 |         102 |        20 |         122 |
|      3 |          75 |        65 |         140 |
|      4 |          46 |        43 |          89 |
|      5 |           1 |         7 |           8 |

What this table says: the VIX book held fewer than 3 lots in 144 weeks, more than 3 in 97, exactly 3 in 140, and none in 4 (2020-03-16,
2020-03-23, 2020-03-30, 2020-04-13); it held fewer lots in 2019-2023 and slightly more from 2024 on.

One row is one year: the fixed book's and the VIX book's total in rupees, and the VIX book's average lots.

|   year |   weeks |   VIX book average lots |   3 lots, Rs |   VIX book, Rs |   difference, Rs |
|-------:|--------:|------------------------:|-------------:|---------------:|-----------------:|
|   2019 |      47 |                   2.810 |      +87,762 |        +74,273 |          -13,489 |
|   2020 |      51 |                   1.750 |     +223,262 |        +24,355 |         -198,907 |
|   2021 |      48 |                   2.460 |     +137,103 |       +104,067 |          -33,036 |
|   2022 |      50 |                   2.160 |     +153,118 |        +89,220 |          -63,898 |
|   2023 |      51 |                   3.730 |      +69,640 |        +80,201 |          +10,561 |
|   2024 |      49 |                   3.100 |     +106,066 |        +95,962 |          -10,104 |
|   2025 |      51 |                   3.510 |     +157,445 |       +162,157 |           +4,711 |
|   2026 |      38 |                   3.000 |     +166,481 |       +118,578 |          -47,902 |

What this table says: the VIX book was behind 3 lots in 6 of 8 years and ahead in 2023, 2025; its largest shortfall was 2020, Rs -198,907.

One row is one of the five weeks where the VIX book did best against 3 lots, then the five where it did worst.

| week of    |   India VIX at entry |   VIX book lots |   one lot, Rs |   3 lots, Rs |   VIX book, Rs |   difference, Rs |
|:-----------|---------------------:|----------------:|--------------:|-------------:|---------------:|-----------------:|
| 2020-03-09 |               30.800 |               1 |       -23,981 |      -71,943 |        -23,981 |          +47,962 |
| 2022-05-02 |               20.280 |               2 |        -4,931 |      -14,793 |         -9,862 |           +4,931 |
| 2022-02-21 |               22.900 |               2 |        -4,727 |      -14,181 |         -9,454 |           +4,727 |
| 2024-05-27 |               23.190 |               2 |        -4,678 |      -14,034 |         -9,356 |           +4,678 |
| 2021-01-25 |               23.250 |               2 |        -4,639 |      -13,918 |         -9,279 |           +4,639 |
| 2020-03-30 |               71.890 |               0 |       +25,120 |      +75,359 |             +0 |          -75,359 |
| 2020-03-23 |               71.990 |               0 |       +16,668 |      +50,004 |             +0 |          -50,004 |
| 2020-03-16 |               58.880 |               0 |       +12,610 |      +37,829 |             +0 |          -37,829 |
| 2026-03-23 |               26.730 |               1 |        +8,201 |      +24,602 |         +8,201 |          -16,401 |
| 2020-04-13 |               51.460 |               0 |        +5,138 |      +15,413 |             +0 |          -15,413 |

What this table says: the VIX book's biggest gain was the week of 2020-03-09 (India VIX 30.80), where it held 1 lot through a loss of Rs
-23,981 a lot; its biggest cost was the week of 2020-03-30 (India VIX 71.89), where it held 0 lots through a gain of Rs +25,120 a lot.

## The forward weeks (reported only)

One row is one forward ledger week: the lots the table gives at its entry India VIX, and both books' results.

| week of    |   India VIX at entry |   VIX book lots |   one lot, Rs |   3 lots, Rs |   VIX book, Rs |
|:-----------|---------------------:|----------------:|--------------:|-------------:|---------------:|
| 2026-10-19 |               14.770 |               3 |          -215 |         -646 |           -646 |
| 2026-10-26 |               17.160 |               2 |        +2,409 |       +7,227 |         +4,818 |
| 2026-11-02 |               15.500 |               3 |       -50,421 |     -151,262 |       -151,262 |
| 2026-11-09 |               17.420 |               3 |        +2,422 |       +7,266 |         +7,266 |
| 2026-11-16 |               15.680 |               3 |        +1,259 |       +3,777 |         +3,777 |
| 2026-11-23 |               17.700 |               2 |        +2,094 |       +6,281 |         +4,187 |
| 2026-11-30 |               16.160 |               3 |        +1,768 |       +5,305 |         +5,305 |

What this table says: of 7 settled weeks the table gave 3 lots in 5; the week of 2026-10-26 (India VIX 17.16) got 2 lots, Rs +4,818 against
Rs +7,227; the week of 2026-11-23 (India VIX 17.70) got 2 lots, Rs +4,187 against Rs +6,281. These are forward weeks, reported only.

## What this does not cover

The table is fixed at today's NIFTY level; at a higher NIFTY each lot carries more rupee risk, so its bands would move down. In 2019-2023
NIFTY was lower than today (a median entry close of about 11,000 to 19,000 against about 24,000 to 25,000 since 2024), so both books carry
less rupee risk there than the table assumes, and part (b), the 20% check, is easier to meet on those weeks than it would be at today's
level; the comparison between the books is not affected. The stress loss is priced by formula, not real quotes. Daily closes only. Margin is
assumed at 11% of notional, not SPAN. The weeks were studied before, so even a pass is only a candidate for future weeks.
