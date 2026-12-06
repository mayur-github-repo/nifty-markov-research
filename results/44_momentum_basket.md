Is it working after cost? YES, earns Rs 434,885 a year on the test capital, worst fall Rs 289,842 (registered 2022-list test, 2015-2021; on each date's own F&O list it does not pass, see the warning below).

# Step 44 - quarterly top-10 momentum basket on 180 NSE stocks at the discount broker delivery cost

Terms are explained in plain words in GLOSSARY.md (project root). Every return below is AFTER the discount broker delivery cost; NIFTY carries no cost.

## The answer in plain words

Verdict on the registered gate: PASS. Out of sample (2015-2021, 28 quarters) the top-10 basket grew +43.5% a year after cost. Owning all the
stocks equal weight grew +19.0% a year and NIFTY +11.1% a year.

Against owning all stocks, the basket was +5.34% a quarter ahead on average, with a luck-wobble of 1.46% (that is 3.65 luck-wobbles; the
gate needs more than 2). Against NIFTY it was +7.26% a quarter ahead, luck-wobble 1.74% (4.18 luck-wobbles). A luck-wobble (standard error)
is how far the average could move by chance alone.

Worst fall out of sample: basket -29.0%, NIFTY -29.3% over the same months. Gate 1 (beat all stocks by 2 luck-wobbles) passes; gate 2 (beat
NIFTY by 2 luck-wobbles) passes; gate 3 (fall no worse than NIFTY's) passes.

A check, not the registered measure: marked at every daily close instead of month ends, the worst fall out of sample is basket -37.2% and
NIFTY -38.4%. Gate 3 is decided on month ends, as declared before the first run. On daily marks the order is the same. On month ends the two
falls are only 0.4 points apart: a near-tie.

WARNING before acting. The registered data holds only the stocks that were still in the NIFTY 200 in 2022. A stock that rose, joined the
momentum basket and then collapsed out of that list is simply not in the file, so this data flatters a momentum rule more than most. In the
quarters both universes share (2019-03-29 to 2021-12-31), the same rule made +323% in total on the 2022 list but +87% on each date's own F&O
list (NIFTY +49%).

On each date's own F&O list, 2019-2026 (reported, not graded), the basket grew +18.6% a year against +13.9% for all listed stocks and +10.4%
for NIFTY. Its lead was 0.99 and 1.41 luck-wobbles, under the 2 the gate asks for. Since 2024 it grew +8.0% a year, behind all listed stocks
(+9.5%) and ahead of NIFTY (+3.8%).

This is long-only cash: you buy ten shares outright and hold them in your demat account. There is no margin and no borrowing, so the whole
The test capital is usable, Rs 1 lakh in each of the ten names.

## Pre-registered rule (roadmap row 44, verbatim)

```
| 44 | quarterly equal-weight top-10 basket (the one design in Abhishek Basumallick's ValuePickr quant thread this project has never tested; registered 2026-09-18, not built) | at each quarter end rank the clean stocks in data/stocks/ by a SINGLE pre-named score (12-month return skipping the last month, the momentum measure already used in row 42's contrast arm); hold the top 10 equal weight for the quarter; cash delivery; compare with owning all stocks equal weight and with NIFTY; also his 200-day-average regime filter on top, since row 41 tests that filter separately | `data/stocks/*.csv` (181 clean names, 2001-2022; survivorship: 2022 list) | in-sample 2001-2014 / out-of-sample 2015-2022 | The discount broker delivery cost from costs.py, after-cost only | out-of-sample return after cost above owning all stocks equal weight AND above NIFTY, with the difference more than 2 luck-wobbles, and drawdown no worse than NIFTY's | not run | PROPOSED |
```

Plain words: every three months (the last trading day of March, June, September and December) rank the stocks by how much they rose over the
past year, leaving out the latest month. This is called 12-1 momentum. Buy the ten best, the same rupees in each. Hold them three months,
then do it again. Names that stay in the top ten are simply kept.

The yardsticks: owning every ranked stock in equal rupees, rebuilt each quarter, and the NIFTY 50 index. The basket must beat both after
cost, by more than 2 luck-wobbles, and must not fall further than NIFTY did.

The regime filter is reported beside, not graded. NIFTY below its 200-day average (the mean of its last 200 daily closes) on the day before
a quarter starts = DOWN. 'His filter' then holds only half the basket and half cash; 'step-out' holds no basket at all (row 41's control).
Cash earns nothing here.

## How it was run

Data: data/stocks/, loaded by row 42's loader unchanged. 19 stocks with an unadjusted split-sized jump are out, leaving 181 names (180 after
the correction below). 82 stock-years with a median close under Rs 10 are blanked. Dates 2000-01-03 to 2022-02-11.

AMENDED AT REVIEW (forced, a data error found on the first run): data/stocks/HAL.csv is an exact copy of HINDALCO.csv. A check of every pair
of files found 1 such pair: HAL = HINDALCO on 3,488 of 3,488 shared days. Hindustan Aeronautics listed only on 2018-03-28, so the file's
series from 2008 is Hindalco's, and the basket held Hindalco twice in 3 quarters. HAL is dropped, leaving 180 names; every number in this
report is from that corrected run. As registered, with the copy in, out of sample the basket made +43.5% a year, 3.62 and 4.16 luck-wobbles
ahead of all stocks and NIFTY, worst fall -29.0% against NIFTY's -29.3%: PASS. Row 42 used the same file.

Quarters: the first basket is formed on 2001-03-30 and the last exit is 2021-12-31. The file ends 2022-02-11, part-way through a quarter, so
that part is never used. The registered out-of-sample years are 2015-2022; in practice they are 2015-2021, 28 quarters.

Ranked names per quarter: median 131 (fewest 24, most 176). Quarters skipped for fewer than 10 ranked names: 0. Basket positions with no
close on the exit day (they earn zero that quarter, row 42's rule): 0.

Cost: costs.equity_round_trip(Rs 1,00,000, delivery=True) = 0.2225% of value per round trip (a buy and a later sell). It is mostly STT, 0.1%
on each side. The basket replaces 0.48 of itself a quarter out of sample, so cost takes about 0.42% a year. The equal-weight book replaces
0.010 a quarter. Turnover is counted target against target, so drift inside a quarter is ignored; this slightly understates both books'
cost. The Rs 20 + GST depository charge per stock sold is not in costs.py's delivery function and is not charged.

Regime: 25 of 83 quarters started DOWN. AMENDED AT REVIEW (forced): his filter uses the average of Nifty, Next 50 and Nifty 500 and adds RSI
bands. The project has no Next 50 or Nifty 500 history and no recorded RSI thresholds, so NIFTY 50 alone stands in.

Survivorship: the names are the 2022 list. Stocks that were delisted or shrank out of it before 2022 are missing. That flatters both long-
only books, and a momentum basket can buy a stock that later collapsed only if it is in the file. The beside section below uses each date's
own F&O list instead.

## Table 1: each book in each half, after cost

One row is one book in one half of the history. quarters: three-month holds counted. average a quarter %: mean return per quarter. compound
a year %: the steady yearly rate that gives the same end value. worst fall %: the biggest drop from a high to a later low, marked at month
ends. quarters up: quarters that made money. Rs a year on the test capital: the compound rate in rupees.

| book                                 | years                   |   quarters |   average a quarter % |   compound a year % |   worst fall % | quarters up   |   Rs a year on the test capital |
|:-------------------------------------|:------------------------|-----------:|----------------------:|--------------------:|---------------:|:--------------|--------------------------:|
| top-10 basket                        | 2001-2014 in-sample     |         55 |                  7.86 |                28.8 |          -64.0 | 38/55 (69.1%) |                  +288,163 |
| all stocks equal weight              | 2001-2014 in-sample     |         55 |                  7.61 |                28.3 |          -54.0 | 34/55 (61.8%) |                  +282,801 |
| NIFTY 50                             | 2001-2014 in-sample     |         55 |                  4.49 |                15.5 |          -55.1 | 34/55 (61.8%) |                  +154,546 |
| basket + his filter (half when DOWN) | 2001-2014 in-sample     |         55 |                  7.23 |                27.6 |          -48.1 | 37/55 (67.3%) |                  +275,598 |
| basket + step-out (none when DOWN)   | 2001-2014 in-sample     |         55 |                  6.61 |                25.1 |          -28.1 | 26/55 (47.3%) |                  +250,598 |
| top-10 basket                        | 2015-2021 out-of-sample |         28 |                 10.39 |                43.5 |          -29.0 | 23/28 (82.1%) |                  +434,885 |
| all stocks equal weight              | 2015-2021 out-of-sample |         28 |                  5.05 |                19.0 |          -30.4 | 18/28 (64.3%) |                  +190,256 |
| NIFTY 50                             | 2015-2021 out-of-sample |         28 |                  3.13 |                11.1 |          -29.3 | 18/28 (64.3%) |                  +111,450 |
| basket + his filter (half when DOWN) | 2015-2021 out-of-sample |         28 |                  8.36 |                34.5 |          -29.0 | 23/28 (82.1%) |                  +345,214 |
| basket + step-out (none when DOWN)   | 2015-2021 out-of-sample |         28 |                  6.33 |                24.8 |          -29.1 | 17/28 (60.7%) |                  +248,218 |

What this table says: out of sample the basket compounds at +43.5% a year against +19.0% for all stocks and +11.1% for NIFTY. In-sample
(2001-2014) it compounded at +28.8% a year. His filter out of sample: +34.5% a year; step-out: +24.8%.

## The gate, out of sample

One row is one comparison, quarter by quarter, out of sample. average gap a quarter %: how far the basket was ahead on average. luck-wobble
a quarter %: the standard error of that average. gap in luck-wobbles: the average divided by its luck-wobble (the t-stat); the gate needs
more than 2. average gap a year % (x4): the quarterly gap times four. quarters basket ahead: quarters the basket did better.

| comparison                           |   quarters |   average gap a quarter % |   luck-wobble a quarter % |   gap in luck-wobbles |   average gap a year % (x4) | quarters basket ahead   |
|:-------------------------------------|-----------:|--------------------------:|--------------------------:|----------------------:|----------------------------:|:------------------------|
| basket minus all stocks equal weight |         28 |                      5.34 |                      1.46 |                  3.65 |                        21.3 | 21/28 (75.0%)           |
| basket minus NIFTY 50                |         28 |                      7.26 |                      1.74 |                  4.18 |                        29.0 | 21/28 (75.0%)           |

What this table says: the basket was ahead of all stocks by +21.3% a year on average (3.65 luck-wobbles) and ahead of NIFTY by +29.0% a year
(4.18 luck-wobbles), over 28 quarters.

The same comparison in-sample, for reference only (the in-sample half does not decide).

| comparison                           |   quarters |   average gap a quarter % |   luck-wobble a quarter % |   gap in luck-wobbles |   average gap a year % (x4) | quarters basket ahead   |
|:-------------------------------------|-----------:|--------------------------:|--------------------------:|----------------------:|----------------------------:|:------------------------|
| basket minus all stocks equal weight |         55 |                      0.25 |                      1.10 |                  0.22 |                         1.0 | 32/55 (58.2%)           |
| basket minus NIFTY 50                |         55 |                      3.37 |                      1.18 |                  2.85 |                        13.5 | 38/55 (69.1%)           |

What this table says: in-sample the basket was +1.0% a year ahead of all stocks (0.22 luck-wobbles) and +13.5% a year ahead of NIFTY (2.85
luck-wobbles), over 55 quarters. The lead over all stocks was much smaller in-sample than out of sample.

Worst falls. One row is one book. worst fall out of sample %: the biggest month-end high-to-low drop from 2014-12-31 on. from / to: the
month ends of that high and low. Rs on the test capital: the same fall in rupees. worst fall whole record %: the same measure from the first
basket.

| book                                 |   worst fall out of sample % | from (high)   | to (low)   |   Rs on the test capital |   worst fall whole record % |
|:-------------------------------------|-----------------------------:|:--------------|:-----------|-------------------:|----------------------------:|
| top-10 basket                        |                        -29.0 | 2020-01-31    | 2020-03-31 |           -289,842 |                       -64.0 |
| NIFTY 50                             |                        -29.3 | 2019-12-31    | 2020-03-31 |           -293,439 |                       -55.1 |
| all stocks equal weight              |                        -30.4 | 2020-01-31    | 2020-03-31 |           -304,075 |                       -54.0 |
| basket + his filter (half when DOWN) |                        -29.0 | 2020-01-31    | 2020-03-31 |           -289,842 |                       -48.1 |

What this table says: out of sample the basket's worst fall was -29.0% against NIFTY's -29.3%, so gate 3 passes. Over the whole record the
basket's worst fall was -64.0% against NIFTY's -55.1%.

Verdict: PASS. Gate 1 passes, gate 2 passes, gate 3 passes; the row needs all three.

## By year, after cost

One row is one calendar year, by the quarter's exit date. quarters: holds that ended that year. Each % column is that book's compounded
return for the year after cost (NIFTY without cost). his filter / step-out: the basket with the regime filter. DOWN quarters: quarters that
started with NIFTY below its 200-day average.

|   year | half   |   quarters |   basket % |   all stocks EW % |   NIFTY % |   his filter % |   step-out % |   DOWN quarters |
|-------:|:-------|-----------:|-----------:|------------------:|----------:|---------------:|-------------:|----------------:|
|   2001 | IS     |          3 |       -8.3 |              -6.1 |      -7.8 |           -3.8 |          0.0 |               3 |
|   2002 | IS     |          4 |       31.8 |              36.2 |       3.3 |           16.3 |         -1.5 |               3 |
|   2003 | IS     |          4 |      144.1 |             118.5 |      71.9 |          113.6 |         83.3 |               1 |
|   2004 | IS     |          4 |       41.1 |              32.5 |      10.7 |           32.3 |         23.5 |               1 |
|   2005 | IS     |          4 |       48.4 |              42.6 |      36.3 |           48.4 |         48.4 |               0 |
|   2006 | IS     |          4 |       28.1 |              29.1 |      39.8 |           28.1 |         28.1 |               0 |
|   2007 | IS     |          4 |       74.9 |              52.9 |      54.8 |           74.9 |         74.9 |               0 |
|   2008 | IS     |          4 |      -62.2 |             -48.7 |     -51.8 |          -46.9 |        -28.1 |               3 |
|   2009 | IS     |          4 |       63.7 |             129.7 |      75.8 |           49.9 |         36.3 |               2 |
|   2010 | IS     |          4 |       45.1 |              33.4 |      17.9 |           45.1 |         45.1 |               0 |
|   2011 | IS     |          4 |       -4.8 |             -20.6 |     -24.6 |            0.9 |          6.6 |               2 |
|   2012 | IS     |          4 |       52.2 |              40.4 |      27.7 |           39.3 |         26.4 |               1 |
|   2013 | IS     |          4 |        8.5 |               5.0 |       6.8 |           -0.1 |         -8.6 |               2 |
|   2014 | IS     |          4 |       66.7 |              60.3 |      31.4 |           66.7 |         66.7 |               0 |
|   2015 | OOS    |          4 |       38.0 |               6.1 |      -4.1 |           31.9 |         26.0 |               2 |
|   2016 | OOS    |          4 |        2.9 |              13.0 |       3.0 |            4.3 |          5.4 |               2 |
|   2017 | OOS    |          4 |       89.3 |              49.6 |      28.6 |           66.5 |         43.7 |               1 |
|   2018 | OOS    |          4 |        6.1 |              -4.1 |       3.2 |            6.1 |          6.1 |               0 |
|   2019 | OOS    |          4 |       23.7 |               8.5 |      12.0 |           23.7 |         23.7 |               0 |
|   2020 | OOS    |          4 |       86.2 |              29.2 |      14.9 |           39.1 |         -1.2 |               2 |
|   2021 | OOS    |          4 |       90.7 |              40.4 |      24.1 |           90.7 |         90.7 |               0 |

What this table says: out of sample the basket beat all stocks in 6/7 (85.7%) years and beat NIFTY in 6/7 (85.7%) years. In-sample it beat
all stocks in 9/14 (64.3%) years.

## The test capital: the two sizes

One row is one size on the test capital. Risk-managed: the most rupees whose worst fall on the whole record stays at or under 20% of capital (Rs 2
lakh), the rest left in cash earning nothing. All-in: the whole the test capital, which a cash account allows.

| size         |   Rs in the basket |   Rs in cash |   Rs a year (out of sample) |   worst fall out of sample, Rs |   worst fall whole record, Rs |
|:-------------|-------------------:|-------------:|----------------------------:|-------------------------------:|------------------------------:|
| risk-managed |            310,000 |      690,000 |                    +134,814 |                         89,851 |                       198,273 |
| all-in       |          1,000,000 |            0 |                    +434,885 |                        289,842 |                       639,589 |

What this table says: all-in, the basket earned about Rs 434,885 a year out of sample and its worst fall would have cost Rs 289,842; over
the whole record, which includes 2008, the worst fall was Rs 639,589. To keep that record fall under Rs 2 lakh you could hold only Rs
310,000 in it.

## Beside it, NOT GRADED: each date's own F&O list, 2019-2026

The same rule on a different universe: at each quarter end, the stocks on that day's NSE F&O list (the nearest earlier listed date in
data/options/fo_stock_symbols_by_date.csv, which runs 2019-02-01 to 2026-09-30). Prices from data/eod2_data/daily, adjusted for splits and
bonuses, to 2026-09-25. NIFTY from 76's load_close(). This removes most of the 2022-survivor flattery. It is reported, not graded: no gate
was registered for it.

Coverage: 30 quarter ends; median 185 names on the list, 182 with an eod2 price file. eod2 keeps no file for some names that later merged or
delisted, so they cannot be ranked: 15 symbols, 76 name-quarters in all. The most frequent: HDFC (18), MINDTREE (15), IDFC (13), EQUITAS
(6), UJJIVAN (6), TATAMTRDVR (4), HEXAWARE (3), BHARATFIN (2), DHFL (2), RELCAPITAL (2), ALBK (1), JETAIRWAYS (1). So this universe is
survivorship-light, not survivorship-free.

Renamed symbols followed through eod2's ISIN history: 19 (for example AMARAJABAT->ARE&M, CADILAHC->ZYDUSLIFE, CENTURYTEX->ABREL,
GMRINFRA->GMRAIRPORT, GUJGASLTD->GUJENERGY, IBULHSGFIN->SAMMAANCAP). Ranked names per quarter: median 182. Name-quarters not ranked because
of a one-day move beyond +100% or -50% in the look-back: 13. Basket positions with no close on the exit day: 0. The last complete quarter
ends 2026-06-30. Pairs of eod2 files with identical closes: none.

Split-sized one-day moves inside a held quarter: none.

Table B1. One row is one book over the whole beside window (2019-03-29 to 2026-06-30) or since 2024. Columns as in Table 1, all after cost.

| book                                 | years                      |   quarters |   average a quarter % |   compound a year % |   worst fall % | quarters up   |   Rs a year on the test capital |
|:-------------------------------------|:---------------------------|-----------:|----------------------:|--------------------:|---------------:|:--------------|--------------------------:|
| top-10 basket                        | 2019-2026 all              |         29 |                  5.40 |                18.6 |          -29.6 | 20/29 (69.0%) |                  +185,902 |
| all stocks equal weight              | 2019-2026 all              |         29 |                  4.11 |                13.9 |          -37.2 | 18/29 (62.1%) |                  +138,696 |
| NIFTY 50                             | 2019-2026 all              |         29 |                  3.05 |                10.4 |          -29.3 | 20/29 (69.0%) |                  +104,315 |
| basket + his filter (half when DOWN) | 2019-2026 all              |         29 |                  3.73 |                12.5 |          -29.6 | 20/29 (69.0%) |                  +124,720 |
| basket + step-out (none when DOWN)   | 2019-2026 all              |         29 |                  2.06 |                 5.7 |          -36.3 | 13/29 (44.8%) |                   +57,109 |
| top-10 basket                        | since 2024 (exits 2024 on) |         10 |                  2.80 |                 8.0 |          -29.3 | 6/10 (60.0%)  |                   +80,039 |
| all stocks equal weight              | since 2024 (exits 2024 on) |         10 |                  2.76 |                 9.5 |          -22.0 | 6/10 (60.0%)  |                   +94,691 |
| NIFTY 50                             | since 2024 (exits 2024 on) |         10 |                  1.23 |                 3.8 |          -14.8 | 6/10 (60.0%)  |                   +38,185 |
| basket + his filter (half when DOWN) | since 2024 (exits 2024 on) |         10 |                  2.18 |                 7.1 |          -17.6 | 6/10 (60.0%)  |                   +71,192 |
| basket + step-out (none when DOWN)   | since 2024 (exits 2024 on) |         10 |                  1.56 |                 5.1 |          -15.0 | 4/10 (40.0%)  |                   +50,675 |

What this table says: on each date's own list the basket compounded +18.6% a year against +13.9% for all listed stocks and +10.4% for NIFTY.
Since 2024: basket +8.0% a year, all stocks +9.5%, NIFTY +3.8%.

Table B2, the gaps over the whole beside window. One row is one comparison; columns as in the gate table. NOT GRADED.

| comparison                           |   quarters |   average gap a quarter % |   luck-wobble a quarter % |   gap in luck-wobbles |   average gap a year % (x4) | quarters basket ahead   |
|:-------------------------------------|-----------:|--------------------------:|--------------------------:|----------------------:|----------------------------:|:------------------------|
| basket minus all stocks equal weight |         29 |                      1.29 |                      1.30 |                  0.99 |                         5.1 | 17/29 (58.6%)           |
| basket minus NIFTY 50                |         29 |                      2.35 |                      1.67 |                  1.41 |                         9.4 | 18/29 (62.1%)           |

What this table says: the basket was +5.1% a year ahead of all listed stocks (0.99 luck-wobbles) and +9.4% a year ahead of NIFTY (1.41 luck-
wobbles), over 29 quarters. Worst fall on month ends: basket -29.6% (2021-09-30 to 2022-06-30), NIFTY -29.3% (2019-12-31 to 2020-03-31), all
stocks -37.2%. On daily closes: basket -41.3%, NIFTY -38.4%.

Table B3, by year. One row is one calendar year by exit date; columns as in the graded by-year table. 2019 starts with the first exit on
2019-06-28; 2026 ends at the 2026-06-30 exit.

|   year |   quarters |   basket % |   all stocks EW % |   NIFTY % |   his filter % |   step-out % |   DOWN quarters |
|-------:|-----------:|-----------:|------------------:|----------:|---------------:|-------------:|----------------:|
|   2019 |          3 |        6.2 |              -7.1 |       4.7 |            6.2 |          6.2 |               0 |
|   2020 |          4 |       25.5 |              19.4 |      14.9 |            7.3 |         -9.6 |               2 |
|   2021 |          4 |       40.4 |              34.0 |      24.1 |           40.4 |         40.4 |               0 |
|   2022 |          4 |      -13.8 |              -0.3 |       4.3 |          -21.7 |        -29.4 |               2 |
|   2023 |          4 |       76.1 |              38.1 |      20.0 |           57.5 |         39.0 |               1 |
|   2024 |          4 |       26.4 |              17.8 |       8.8 |           26.4 |         26.4 |               0 |
|   2025 |          4 |       -8.9 |               5.9 |      10.5 |           -3.9 |         -0.9 |               2 |
|   2026 |          2 |        5.3 |               0.5 |      -8.7 |           -2.2 |         -9.7 |               1 |

What this table says: the basket beat all listed stocks in 6/8 (75.0%) years and NIFTY in 6/8 (75.0%) years.

The quarter in progress, never in any total: formed 2026-06-30 (regime DOWN), marked at the 2026-09-25 close: basket -0.3% after its entry
cost, all listed stocks -1.3%, NIFTY -3.0%. Names: ADANIENSOL, ADANIPOWER, CUMMINSIND, GVT&D, HINDALCO, IDEA, LAURUSLABS, MCX, NATIONALUM,
POWERINDIA.

## A check on the survivor list: the same quarters on both universes

One row is one calendar year in which both universes have exits (2019-06-28 to 2021-12-31). Each % is that book's compounded return for the
year after cost: the basket and all-stocks book on the registered 2022 list and on each date's own F&O list. This is a check on the data,
not a new test.

|   year |   quarters |   basket, 2022 list % |   basket, own F&O list % |   all stocks, 2022 list % |   all stocks, own F&O list % |   NIFTY % |
|-------:|-----------:|----------------------:|-------------------------:|--------------------------:|-----------------------------:|----------:|
|   2019 |          3 |                  19.2 |                      6.2 |                       3.9 |                         -7.1 |       4.7 |
|   2020 |          4 |                  86.2 |                     25.5 |                      29.2 |                         19.4 |      14.9 |
|   2021 |          4 |                  90.7 |                     40.4 |                      40.4 |                         34.0 |      24.1 |

What this table says: in the same quarters the rule made +323% in total on the 2022 list and +87% on each date's own list. 71 of the 110
positions the 2022-list basket held in these quarters were in stocks NOT on that date's F&O list (matched by symbol), most often ADANIGREEN
(8), DIXON (5), DEEPAKNTR (4), NAVINFLUOR (4), LAURUSLABS (4), ATGL (4), TATAELXSI (4), NAUKRI (3). Such a stock is in the registered file
because it grew into the 2022 NIFTY 200, which nobody could know at the time. Part of the gap is also the universe itself: the F&O list
leans to larger companies, and the two all-stocks columns differ too.

## The three things to take away

1. On the registered data the quarterly top-10 momentum basket passes its gate: out of sample (2015-2021) it made +43.5% a year after cost,
+21.3% a year more than owning all stocks (3.65 luck-wobbles) and +29.0% a year more than NIFTY (4.18 luck-wobbles). Its worst fall, -29.0%,
was a near-tie with NIFTY's -29.3%.

2. That data is the 2022 survivor list, and it flatters momentum badly: in the same quarters the rule made +323% on it against +87% on each
date's own F&O list. On the F&O list 2019-2026 (not graded) the basket made +18.6% a year, +5.1% a year over all listed stocks (0.99 luck-
wobbles) and +9.4% over NIFTY (1.41): not enough to pass the same gate. Since 2024: +8.0% a year against +9.5% for all listed stocks and
+3.8% for NIFTY.

3. A basket of ten stocks falls hard: -64.0% over the whole record (2008), so the risk-managed size on the test capital is Rs 310,000. The regime
filter (not graded) gave +34.5% a year out of sample (half when DOWN) and +24.8% (step-out), against +43.5% without it.

Before any money goes in: the F&O-list version is now seen data, so the project's own rule asks for a registered re-test on data it has not
seen, which in practice means paper-trading it forward from the next quarter end.


Runtime 5.3 s. Deterministic: no random numbers used. Quarter-by-quarter books and the names held: results/44_quarters.csv.
