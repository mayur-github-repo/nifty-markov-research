Is it working after cost? NOT GRADED (a measurement). Pooled over five indices the strangle made Rs +85.1 a week per Rs 1 lakh (t +4.91), worst run Rs 5,008 per lakh; 25 of 27 index-years positive.

# Row 88 - the Monday-to-Friday strangle across five indices, pooled

Row 77's NIFTY trade, sell a 1.5-move strangle at the close of the week's first trading day and buy it back at the close of its last, was
copied to BANKNIFTY, FINNIFTY, MIDCPNIFTY (row 82) and SENSEX (row 86). This row adds up those five saved weekly records, nothing new is
traded. An equal mix of whichever indices traded each week made Rs +85.1 a week per Rs 1 lakh of index notional over 528 weeks (2016-06-13
to 2026-09-21), t +4.91; since 2024 Rs +69.0 a week, t +4.00.

## What was measured, what it shows

Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. Every rupee figure is after
cost, each index at the cost its own row used (costs.py charges plus that row's stated half-spread), per Rs 1 lakh of index notional a week.
Index notional is the index value the position stands for: one NIFTY lot of 65 at 25,000 is Rs 16.25 lakh of notional.

What was measured. Rows 77, 82 and 86 each sold the same weekly strangle (a put below the market and a call above it, both sold) on one
index. Their results were in different units: per lot of 65 for NIFTY, per lot of 20 for SENSEX, per Rs 1 lakh for the other three. Here all
five are put on one scale, Rs 1 lakh of index notional, so they can be compared and averaged. Nothing was re-priced and no rule was changed.

What it shows. All five indices made money on average: from Rs +15.9 (SENSEX) to Rs +141.9 (MIDCPNIFTY) a week per Rs 1 lakh. The strongest
record by t-stat is MIDCPNIFTY (t +6.86). The t-stat is the luck-wobble count: how many times bigger the average is than the wobble luck
alone would give; above 2 means luck alone rarely does it. 25 of 27 index-years were positive. The weekly results move together a lot: the
correlation (+1 = always move together, 0 = unrelated) between pairs runs from +0.31 to +0.75, highest for NIFTY and MIDCPNIFTY.

What it means. The pooled book earned Rs +85.1 a week per Rs 1 lakh with t +4.91. Because the indices tend to lose in the same weeks,
pooling them smooths the record less than five unrelated trades would: NIFTY alone made Rs +97.4 with t +4.65. This row has no gate: it says
how general the pattern is, not whether to trade it. Only NIFTY and SENSEX list weekly options today; BANKNIFTY, FINNIFTY and MIDCPNIFTY
lost theirs in November 2024, so from December 2024 the pooled book is NIFTY and SENSEX alone.

## The row, as registered (row 88, printed as written)

```
| 88 | THE MONDAY-TO-FRIDAY STRANGLE ACROSS FIVE INDICES, pooled (registered 2026-10-15; a measurement on results
already graded by rows 77, 82 and 86, no new trade) | from the saved weekly results only (results/77_trades_always.csv
z = 1.5 for NIFTY; results/82_weeks.csv for BANKNIFTY, FINNIFTY and MIDCPNIFTY; results/86_weeks.csv for SENSEX), each
week's after-cost result per Rs 1 lakh of index notional; report per index and year, the correlation of weekly results
between indices on common weeks, the equal-weight pooled book of whichever indices traded that week with its t and
worst run, and how many index-years were positive | as stated | each index's own span, 2016-06 to 2026-09 | each row's
own | none: a measurement of how general the pattern is | not run | REGISTERED (2026-10-15), running |
```

## How the row's words were applied (fixed before any pooled number was computed)

```
HOW THE ROW'S WORDS ARE APPLIED (fixed before any pooled number was computed; printed in the report)
    NIFTY       results/77_trades_always.csv, rows with z == 1.5, column strangle_fri: rupees per lot of 65 after cost
                (row 77's own half-spread, Rs 0.05 a unit each way). Per Rs 1 lakh of index notional = strangle_fri x
                100,000 / (65 x the index close on week_start), the close from 76_weekly_otm_selling.load_close() (loaded
                with importlib.util.spec_from_file_location); week_start is the week's first trading day, the entry day.
                A week whose strangle_fri is blank (a leg missing) is not a traded week.
    BANKNIFTY,  results/82_weeks.csv, symbol BANKNIFTY / FINNIFTY / MIDCPNIFTY (its NIFTY rows are row 82's own parity-
    FINNIFTY,   move version and are not used), column pnl_lakh: rupees per Rs 1 lakh of index notional at entry, after
    MIDCPNIFTY  cost (row 82's half-spread, Rs 0.20 a unit BANKNIFTY, Rs 0.10 the other two). A blank pnl_lakh is a skipped
                week (its 'skip' column says why).
    SENSEX      results/86_weeks.csv, status 'traded', column pnl_rs: rupees per lot of 20 after cost (row 86's half-spread
                Rs 0.20 a unit). Per Rs 1 lakh = pnl_rs x 100,000 / (20 x F_entry), F_entry being the entry day's parity
                forward, the same base row 82 used (u = 100,000 / F).
    scaling     a per-lot result is scaled to Rs 1 lakh in proportion; costs are nearly all proportional to premium, so
                this moves a fixed per-order fee in proportion too (under a rupee a week per lakh).
    week        the calendar week, Monday to Sunday, of the entry day; "common weeks" = weeks both indices traded.
    year        the calendar year of the entry day.
    t           mean / (standard deviation / sqrt(n)), standard deviation with n - 1.
    worst run   the largest fall of the running total from a high point to a later low (mclib.worst_run_rs).
    pooled      each week, the plain average of the per-lakh results of the indices that traded that week: Rs 1 lakh of
                total notional split equally among them. A week with one index is that index alone.
    The test capital  an illustration only, in slices of Rs 1 lakh of pooled notional: margin 11% of notional (row 76's naked
                strangle assumption, not a SPAN run), sized with mclib.size_on_capital on the whole pooled record.
```

Weeks not traded and left out: NIFTY 1 (a leg missing in row 77's file), BANKNIFTY 14, FINNIFTY 94, MIDCPNIFTY 40 (row 82's skips: no weekly
options listed, short week, no strike with both legs traded, and so on), SENSEX 19 (row 86's skips). The five rows used different half-
spreads (NIFTY Rs 0.05 a unit, BANKNIFTY and SENSEX Rs 0.20, FINNIFTY and MIDCPNIFTY Rs 0.10); each is kept as its row set it.

## Each index on its own

One row is one index over its whole record. Columns: weeks traded; the average result a week per Rs 1 lakh; its t-stat; the share of weeks
that made money; the worst single week; the worst run (the largest fall of the running total from a high point to a later low); the same
average and t since January 2024.

| what       | first week   | last week   |   weeks |   Rs per lakh a week |    t |   weeks positive % |   worst week Rs |   worst run Rs |   since 2024 weeks |   since 2024 Rs a week |   since 2024 t |
|:-----------|:-------------|:------------|--------:|---------------------:|-----:|-------------------:|----------------:|---------------:|-------------------:|-----------------------:|---------------:|
| NIFTY      | 2019-02-11   | 2026-09-21  |     385 |                97.41 | 4.65 |              83.12 |       -3,530.02 |       4,777.52 |                138 |                  67.68 |           4.47 |
| BANKNIFTY  | 2016-06-13   | 2024-11-04  |     429 |                71.00 | 3.84 |              80.89 |       -3,219.00 |       6,776.02 |                 43 |                  74.75 |           2.15 |
| FINNIFTY   | 2021-01-18   | 2024-11-18  |     110 |                64.87 | 1.61 |              81.82 |       -2,181.00 |       2,181.00 |                 44 |                  87.47 |           1.94 |
| MIDCPNIFTY | 2023-07-17   | 2024-11-18  |      60 |               141.90 | 6.86 |              85.00 |         -414.27 |         414.27 |                 42 |                 152.45 |           6.19 |
| SENSEX     | 2023-08-07   | 2026-07-27  |     138 |                15.92 | 0.50 |              71.01 |       -1,865.44 |       4,483.76 |                119 |                  41.27 |           1.39 |

What this table says: every index made money on average after its own costs. NIFTY Rs +97.4 (t +4.65); BANKNIFTY Rs +71.0 (t +3.84);
FINNIFTY Rs +64.9 (t +1.61); MIDCPNIFTY Rs +141.9 (t +6.86); SENSEX Rs +15.9 (t +0.50). Since 2024: NIFTY Rs +67.7 (t +4.47, 138 wk);
BANKNIFTY Rs +74.7 (t +2.15, 43 wk); FINNIFTY Rs +87.5 (t +1.94, 44 wk); MIDCPNIFTY Rs +152.4 (t +6.19, 42 wk); SENSEX Rs +41.3 (t +1.39,
119 wk). The worst single week was NIFTY's, Rs -3,530 per lakh.

## Year by year

One row is one calendar year (of the entry day). Each cell is that index's average result a week per Rs 1 lakh, its t-stat and the number of
weeks traded; '-' means the index had no weekly options in the file that year. First and last years are part years.

|   year | NIFTY                | BANKNIFTY            | FINNIFTY            | MIDCPNIFTY           | SENSEX               |
|-------:|:---------------------|:---------------------|:--------------------|:---------------------|:---------------------|
|   2016 | -                    | +79 (t +1.0, 27 wk)  | -                   | -                    | -                    |
|   2017 | -                    | +31 (t +0.7, 52 wk)  | -                   | -                    | -                    |
|   2018 | -                    | +33 (t +0.9, 52 wk)  | -                   | -                    | -                    |
|   2019 | +83 (t +3.3, 47 wk)  | +81 (t +1.4, 52 wk)  | -                   | -                    | -                    |
|   2020 | +258 (t +1.8, 51 wk) | +73 (t +0.7, 49 wk)  | -                   | -                    | -                    |
|   2021 | +93 (t +4.7, 48 wk)  | +111 (t +2.4, 51 wk) | +951 (t +1.7, 2 wk) | -                    | -                    |
|   2022 | +94 (t +3.2, 50 wk)  | +127 (t +3.7, 51 wk) | -42 (t -0.2, 12 wk) | -                    | -                    |
|   2023 | +38 (t +2.1, 51 wk)  | +35 (t +0.7, 52 wk)  | +36 (t +0.7, 52 wk) | +117 (t +3.0, 18 wk) | -143 (t -1.0, 19 wk) |
|   2024 | +49 (t +1.5, 49 wk)  | +75 (t +2.1, 43 wk)  | +87 (t +1.9, 44 wk) | +152 (t +6.2, 42 wk) | +23 (t +0.3, 38 wk)  |
|   2025 | +65 (t +2.8, 51 wk)  | -                    | -                   | -                    | +54 (t +2.0, 51 wk)  |
|   2026 | +95 (t +5.0, 38 wk)  | -                    | -                   | -                    | +43 (t +1.2, 30 wk)  |

What this table says: 25 of 27 (93%) index-years were positive. The losing ones: FINNIFTY 2022 (Rs -42.4, 12 wk); SENSEX 2023 (Rs -142.9, 19
wk). A single year is 50 weeks or fewer, so a year's t-stat is small even when the year is good.

## Do the indices win and lose in the same weeks?

One row and one column per index. Each cell is the correlation of the two indices' weekly results on the weeks both traded (+1 = they always
move together, 0 = unrelated, -1 = opposite), with the number of common weeks.

|            | NIFTY          | BANKNIFTY      | FINNIFTY       | MIDCPNIFTY    | SENSEX         |
|:-----------|:---------------|:---------------|:---------------|:--------------|:---------------|
| NIFTY      | 1              | +0.59 (286 wk) | +0.66 (105 wk) | +0.75 (58 wk) | +0.68 (136 wk) |
| BANKNIFTY  | +0.59 (286 wk) | 1              | +0.70 (108 wk) | +0.31 (58 wk) | +0.54 (49 wk)  |
| FINNIFTY   | +0.66 (105 wk) | +0.70 (108 wk) | 1              | +0.39 (59 wk) | +0.64 (51 wk)  |
| MIDCPNIFTY | +0.75 (58 wk)  | +0.31 (58 wk)  | +0.39 (59 wk)  | 1             | +0.44 (44 wk)  |
| SENSEX     | +0.68 (136 wk) | +0.54 (49 wk)  | +0.64 (51 wk)  | +0.44 (44 wk) | 1              |

What this table says: the correlations run from +0.31 to +0.75, average +0.57 over 10 pairs. The same market move (a sharp fall or rise in
Indian shares) hurts all five strangles in the same week, so a second index adds less safety than a second, unrelated trade would. Pairs
with SENSEX share only its weeks from 2023-08, and with FINNIFTY or MIDCPNIFTY only to 2024-11, so those cells rest on fewer weeks.

## The pooled book

Each week the pooled book holds Rs 1 lakh of notional split equally among the indices that traded that week (1 index in 148 weeks, 2 indices
in 272 weeks, 3 indices in 42 weeks, 4 indices in 26 weeks, 5 indices in 40 weeks). One row is a period. Columns as in the first table, plus
how many indices the book held in an average week; the worst run is within the period.

| what         |   weeks |   indices a week (average) |   Rs per lakh a week |    t |   weeks positive % |   worst week Rs |   worst run Rs |
|:-------------|--------:|---------------------------:|---------------------:|-----:|-------------------:|----------------:|---------------:|
| whole record |     528 |                       2.12 |                85.14 | 4.91 |              80.11 |       -3,374.51 |       5,008.45 |
| 2016         |      27 |                       1.00 |                79.48 | 0.96 |              70.37 |       -1,731.06 |       1,731.06 |
| 2017         |      52 |                       1.00 |                30.61 | 0.73 |              76.92 |       -1,304.46 |       1,304.46 |
| 2018         |      52 |                       1.00 |                32.95 | 0.88 |              82.69 |       -1,297.97 |       1,511.95 |
| 2019         |      52 |                       1.90 |                84.29 | 2.18 |              80.77 |         -896.89 |         956.19 |
| 2020         |      51 |                       1.96 |               242.99 | 1.75 |              84.31 |       -3,374.51 |       5,008.45 |
| 2021         |      51 |                       1.98 |               118.77 | 3.60 |              82.35 |         -798.71 |       1,026.45 |
| 2022         |      51 |                       2.22 |               105.78 | 3.21 |              80.39 |         -712.54 |         712.54 |
| 2023         |      52 |                       3.69 |                31.14 | 0.79 |              75.00 |       -1,616.53 |       1,616.53 |
| 2024         |      51 |                       4.24 |                76.75 | 2.04 |              82.35 |       -1,026.54 |       1,171.99 |
| 2025         |      51 |                       2.00 |                59.35 | 2.43 |              82.35 |         -833.20 |         833.20 |
| 2026         |      38 |                       1.79 |                71.43 | 3.27 |              78.95 |         -270.93 |         517.65 |
| since 2024   |     140 |                       2.76 |                68.97 | 4.00 |              81.43 |       -1,026.54 |       1,171.99 |

What this table says: over 528 weeks the pooled book made Rs +85.1 a week per Rs 1 lakh, t +4.91, with a worst run of Rs 5,008 per lakh; 11
of 11 (100%) calendar years were positive. Since 2024 it made Rs +69.0 a week, t +4.00. Before 2019-02 the book is BANKNIFTY alone (NIFTY's
record in row 77 starts in 2019-02), and from 2024-12 it is NIFTY and SENSEX alone.

## On the test capital (an illustration, not a graded size)

One row is a position size on the test capital. 'Risk-managed' is the most whole Rs 1 lakh slices of notional whose worst run on record stays at
or under 20% of capital; 'all-in' is the most the margin allows.

| size         |   Rs 1 lakh slices of notional |   margin needed, Rs |   profit per week, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------------------------------:|--------------------:|----------------------:|-----------------------:|---------------------------------:|
| risk-managed |                             39 |             429,000 |                +3,320 |               -195,329 |                               20 |
| all-in       |                             90 |             990,000 |                +7,662 |               -450,760 |                               45 |

What this table says: at the risk-managed size of 39 Rs 1 lakh slices it makes about Rs +3,320 per week and the worst run on record would
have cost Rs 195,329; all-in at 90 Rs 1 lakh slices the same run costs Rs 450,760, 45% of the capital.

Real lots are large: at the last week in these files one NIFTY lot of 65 was Rs 15.2 lakh of notional and one SENSEX lot of 20 Rs 15.4 lakh.
So the risk-managed 39 slices (Rs 39 lakh of notional) is about 1.3 pairs of one NIFTY lot and one SENSEX lot, and today the pool can only
be NIFTY plus SENSEX. Margin here is row 76's 11% of notional assumption, not a SPAN run.

## Limits

These are the saved results of rows 77, 82 and 86, each with its own prices, buyback rules and half-spread; their limits carry over (row
82's and row 86's untraded buybacks priced by formula, row 86's thin SENSEX prices before 2025, row 77's VIX-set strikes for NIFTY against
the straddle-set strikes of the others). Converting a per-lot result to Rs 1 lakh scales the per-order fee with it (under a rupee a week per
lakh). No new data was read and the result grades nothing.
