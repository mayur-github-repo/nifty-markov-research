Which Friday-to-Monday figure is right? Both, by their own rules: they part only in 6 holiday weeks, where row 78 held next week's contract (Rs -6,273). The other 50 weeks agree: Rs +442.4 a week after cost (t 3.2).

In those 6 weeks the week's contract expired on a Monday, or Monday was shut, so the trade both rows name (sell at Friday's close, buy back
at Monday's close, the contract expiring on Tuesday) did not exist. Row 78 then held the next week's contract and lost Rs 6,273 in all,
which is why it averages +283.0; row 81 held a Thursday-to-Friday trade there instead (Rs +148 in all) and averages +397.6. On the other 50
weeks both rows make the same trade, with the same strikes and prices, and agree to the rupee: Rs +442.4 a week per lot of 65 after cost (t
3.2). Neither script has a coding error.

# Row 92 - why rows 78 and 81 give two results for the Friday-to-Monday strangle under Tuesday expiry (an audit)

Terms are explained in plain words in GLOSSARY.md (project root). t is the luck-wobble: how many times bigger the average is than the wobble
luck alone would give it; above about 2 is rarely luck. Every rupee figure is after the discount broker's charges (costs.py) and the Rs 0.05 a unit
half-spread both rows charge on every sale and buyback, per lot of 65 units. This is an audit: no new trade, no pass mark, nothing tuned.
Neither row's rule, result or grade changes. It shows what the data says; it is not advice, and nobody here is a licensed advisor.

## The answer in plain words

What was compared. Row 78's C5 sells a 1.5-move NIFTY strangle (a put below the index and a call above it, each 1.5 'moves' away, the move
taken from India VIX) at the close of the week's last trading day and buys it back at the close of the next week's first trading day. On
weeks with a Tuesday expiry (September 2025 on) it made Rs +283.0 a week (t 1.7). Row 81's T-2 to T-1 cell sells the same strangle at the
close two trading days before expiry and buys it back one trading day before expiry. On the same calendar it made Rs +397.6 a week (t 3.1).
Each has 56 weeks.

Both rebuild exactly. Each script was run unchanged on today's files. Each reproduces its published average, t and week count, and every row
of its saved trade file to the paisa (section 1).

The weeks line up except in holiday weeks. 50 weeks are the same trade in both rows: the same sale day, buyback day and contract, the same
strikes, the same prices and the same result to the rupee (largest difference Rs 0.00). The other 6 weeks of each row are different trades.
In 4 of them the week's contract expired on a Monday; in 2 Monday was shut. Every Monday or Tuesday market closure in the period falls in
one of these weeks (section 3).

Why the two rules split there. Row 78 counts days inside the calendar week: 'Mon' is the first trading day of the next week, and the
contract is the first expiry strictly after the buyback day (78_day_combinations.py lines 53-57 and 88-94). Row 81 counts trading days back
from each expiry (81_tminus_grid.py lines 114-121 and 154). In an ordinary week both give the same trade: sell at Friday's close, buy back
at Monday's close, the contract expiring on Tuesday. When the contract expires on a Monday instead (NSE moved it there when Tuesday was a
holiday), row 78 buys back on that expiry day, so it must hold the contract after it, which has 11 days to run at the sale. Row 81 sells two
trading days before the Monday expiry and buys back one day before it, usually Thursday to Friday, and holds no weekend. When Monday is
shut, row 78's 'Monday' is Tuesday, the expiry day, so again it holds the next contract; row 81 again trades Thursday to Friday.

Where the gap comes from. The gap is Rs 114.7 a week. Matched weeks add Rs 0.0. Row 81's 6 Thursday-to-Friday weeks add Rs 2.6: they made Rs
+148 in all. Row 78's 6 next-contract weeks add Rs 112.0: they lost Rs 6,273 in all, Rs -1,046 a week (section 4). So nearly all of the gap
is row 78's 6 holiday weeks.

Which figure is right. Every input in every week follows each row's own registered words, so neither script has a coding error. By row 92's
verdict rule, fixed before the rebuild, each figure is right for its own rule. Neither is the pure trade both rows name. In the 6 holiday
weeks that trade, Friday to Monday on a contract expiring on Tuesday, does not exist: the contract expired on Monday, or Monday was shut.
The 50 weeks both rows trade the same way are that trade: Rs +442.4 a week (t 3.2), 92% of weeks won, worst week Rs -3,937.8 (section 5).
This is a reported figure, not a grade: all 50 weeks were already read by rows 78 and 81. Six holiday weeks are too few to say which way of
handling them is better.

## The registered row (research/roadmap.md, read at run time)

```
| 92 | AUDIT: WHY ROWS 78 AND 81 GIVE TWO RESULTS FOR THE FRIDAY-TO-MONDAY STRANGLE UNDER TUESDAY EXPIRY, a reconciliation for the strategy tracker's open disagreement D1; no new trade (registered 2026-10-20 at the coordinating session's request, before either cell was rebuilt week by week and before either row's saved trade file was opened; known beforehand: both published cells, row 78's C5 at 1.5 sigma on Tuesday-expiry weeks Rs +283.0 a week per lot of 65, t 1.7, 56 weeks, and row 81's T-2 to T-1 at 1.5 sigma on Tuesday-expiry weeks Rs +397.6, t 3.1, 56 weeks; both rows' other published cells; both scripts' code; and that row 78 ran at 02:38 IST on 2026-10-15 and row 81 at 03:15 IST, the second inside the 12 minutes when the daily NIFTY and India VIX files also held rows refreshed for 30 Sep to 13 Oct) | script 92_reconcile_78_81.py. REBUILD each cell through its own script's functions, unchanged, on today's data files: row 78 through 78_day_combinations.run() at the Rs 0.05 half-spread (combination 'C5 sell Fri, buy back next Mon', z = 1.5, calendar 'Tuesday expiry'); row 81 through 81_tminus_grid.grid_b() (x = 2, exit 'T-1 close', z = 1.5, era 'Tuesday expiry'). TIE-OUT FIRST: each rebuilt cell must reproduce, week by week, the same cell in that row's saved trade file (results/78_trades.csv, results/81_close_trades.csv) and give the published average, t and week count at the published rounding, before anything else is read; a cell that does not tie is reported as not tied, with which target it missed, and no cause is named from it. LINE-UP: the two week lists matched on (sale day, buyback day, expiry); for every week, each row's sale day, buyback day, expiry, calendar days to expiry at sale, sigma, put and call strikes, entry premiums, buyback prices and how each was priced (traded close, NSE settlement, Black-Scholes at India VIX x 1.25), cost and after-cost result. CAUSE: every week in one list and not the other, and every matched week whose results differ by more than Rs 1, with the input that differs, from this list: the contract or expiry chosen, the sale or buyback day, the strike-selection rule, sigma's days to expiry, the buyback price source and its Black-Scholes fallback, cost or spread, which weeks are included. ARITHMETIC: gap = row 81's average - row 78's average = (sum of row 81's matched weeks + sum of its unmatched weeks) / its week count - (the same for row 78) / its week count; with equal week counts n, gap = [sum over matched weeks of (row 81 - row 78) + sum of row 81's unmatched weeks - sum of row 78's unmatched weeks] / n; the parts must add to the gap to the rupee. THE RECONCILED FIGURE: the average and t of the matched weeks, on which both rows sold and bought back on the same two days on the same contract, also by calendar year of expiry; it is the named trade on the weeks both rules place it; reported, not graded. VERDICT RULE, fixed now: a difference caused by a coding error (an input that departs from that row's own registered rule) makes the other row's figure the right one; a difference caused by the two registered rules themselves (they name different days or contracts in some weeks) leaves each figure right for its own rule, and the verdict names the reconciled figure as the measure of 'sell at Friday's close, buy back at Monday's close, the contract expiring on Tuesday'; if the matched weeks do not agree to the rupee, the input that differs is named and no figure is called right. CONTEXT, not graded and not used for the verdict: the same matching for C5 at z = 1.0 and 2.0, and for the other nine row-78 combinations whose ordinary Tuesday-expiry week is a row-81 cell (C1 = T-4 to settlement, C2 = T-4 to T-2, C3 = T-3 to T-2, C4 = T-2 to settlement, C6 = T-1 to settlement, C7 = T-6 to T-2, C8 = T-4 to T-1, C9 = T-5 to T-2, C10 = T-5 to settlement) at z = 1.5: weeks matched, weeks unmatched, whether matched weeks agree to the rupee, and the gap split into the same parts. Nothing is re-priced beyond what the two scripts already do; nothing tuned | as rows 78 and 81: data/options/nifty_daily_panel.csv.gz; NIFTY closes and India VIX through 76_weekly_otm_selling.load_close() and load_vix() | Tuesday-expiry weeks only (expiry on or after 2025-09-01), as both rows define them; all of them are since 2024; no train/test | each row's own cost function (costs.option_round_trip per leg plus Rs 0.05 a unit half-spread on every sale and buyback; lot of 65); no sizing, an audit is not a strategy | NONE: an audit with no pass mark. It says which published figure measures the trade both rows name and why the other differs. Neither row's rule, result or grade changes; findings go in this row and in results/92_reconcile_78_81.md, not over rows 78 or 81 | not run | REGISTERED (2026-10-20), running |
```

## 1. Tie-out: both cells rebuilt exactly

One row is one row's cell, rebuilt by its own script unchanged. 'Saved trade file' compares the whole rebuilt trade table with the file the
published run saved (results/78_trades.csv, results/81_close_trades.csv), row by row.

|   row | cell                           |   weeks |   Rs/week rebuilt |   t rebuilt | published (file:line)                                      |   saved trade file: rows compared |   rows in one file only | largest difference   | this cell's weeks match the file   | tied   |
|------:|:-------------------------------|--------:|------------------:|------------:|:-----------------------------------------------------------|----------------------------------:|------------------------:|:---------------------|:-----------------------------------|:-------|
|    78 | C5 sell Fri, buy back next Mon |      56 |             283.0 |         1.7 | 283.0, t 1.7, 56 weeks (results/78_day_combinations.md:23) |                             4,446 |                       0 | under Rs 0.01        | yes                                | yes    |
|    81 | T-2 to T-1 close               |      56 |             397.6 |         3.1 | 397.6, t 3.1, 56 weeks (results/81_tminus_grid.md:105)     |                            64,431 |                       0 | under Rs 0.01        | yes                                | yes    |

What this table says: both published cells, and both saved trade files in full, come back exactly from today's data. Row 78 ran at 02:38 IST
on 2026-10-15, before that night's refresh of the daily NIFTY and India VIX files; row 81 ran at 03:15, while those files briefly held a
corrected 30 Sep row and extra October rows. Neither state touched any trade in either table. Row 78 priced 45 buyback legs by Black-Scholes
and 0 at NSE's settlement in its whole table, as published.

## 2. The two week lists, matched on sale day, buyback day and contract

One row is one group of weeks. 'Same inputs' compares each leg's strike, sale price, buyback price and how the buyback was priced, rebuilt
by copies of each script's own lookups and checked against each script's result to Rs 0.01.

| weeks                  |   count | same inputs in both   | largest result difference   |
|:-----------------------|--------:|:----------------------|:----------------------------|
| in both rows (matched) |      50 | yes                   | Rs 0.00                     |
| only in row 78         |       6 | -                     | -                           |
| only in row 81         |       6 | -                     | -                           |

What this table says: 50 of 56 weeks are one and the same trade in both rows. The matched weeks follow these day patterns: Fri to Mon, Tue
expiry 47; Thu to Mon, Tue expiry 3. A Thursday sale means Friday was a holiday: both rules then sell on Thursday. How the matched weeks'
buybacks were priced, the same in both rows: at the traded close 100 legs.

## 3. The six holiday weeks

One row is one holiday week, named by the expiry of the contract row 81 trades. Row 78's trade starts on the day row 81's trade ends. Days
are counted to the contract's expiry at the sale. Results are per lot of 65 after cost.

| week               | why the two rules part                                                                                                      | row 78 trade                                                  |   row 78 Rs | row 81 trade                                                 |   row 81 Rs |   row 81 - row 78 Rs |   Rs a week of the gap |
|:-------------------|:----------------------------------------------------------------------------------------------------------------------------|:--------------------------------------------------------------|------------:|:-------------------------------------------------------------|------------:|---------------------:|-----------------------:|
| 20 Oct 2025 expiry | the contract expired on Mon 20 Oct 2025; Tue 21 Oct 2025 is in the daily file but traded only 60 minutes, 13:45 to 14:44    | Fri 17 Oct 2025 to Mon 20 Oct 2025, 28 Oct contract (11 days) |       892.7 | Thu 16 Oct 2025 to Fri 17 Oct 2025, 20 Oct contract (4 days) |       277.2 |               -615.5 |                  -11.0 |
| 27 Jan 2026 expiry | Mon 26 Jan 2026 was shut                                                                                                    | Fri 23 Jan 2026 to Tue 27 Jan 2026, 03 Feb contract (11 days) |     1,226.6 | Thu 22 Jan 2026 to Fri 23 Jan 2026, 27 Jan contract (5 days) |      -307.9 |             -1,534.5 |                  -27.4 |
| 02 Mar 2026 expiry | the contract expired on Mon 2 Mar 2026 because Tue 3 Mar 2026 was shut                                                      | Fri 27 Feb 2026 to Mon 2 Mar 2026, 10 Mar contract (11 days)  |    -4,708.5 | Thu 26 Feb 2026 to Fri 27 Feb 2026, 02 Mar contract (4 days) |    -1,343.7 |              3,364.8 |                   60.1 |
| 30 Mar 2026 expiry | the contract expired on Mon 30 Mar 2026 because Tue 31 Mar 2026 was shut; also shut: Thu 26 Mar 2026, so row 81 sold on Wed | Fri 27 Mar 2026 to Mon 30 Mar 2026, 07 Apr contract (11 days) |    -2,658.7 | Wed 25 Mar 2026 to Fri 27 Mar 2026, 30 Mar contract (5 days) |       604.1 |              3,262.7 |                   58.3 |
| 13 Apr 2026 expiry | the contract expired on Mon 13 Apr 2026 because Tue 14 Apr 2026 was shut                                                    | Fri 10 Apr 2026 to Mon 13 Apr 2026, 21 Apr contract (11 days) |      -902.3 | Thu 9 Apr 2026 to Fri 10 Apr 2026, 13 Apr contract (4 days)  |       823.8 |              1,726.1 |                   30.8 |
| 15 Sep 2026 expiry | Mon 14 Sep 2026 was shut                                                                                                    | Fri 11 Sep 2026 to Tue 15 Sep 2026, 22 Sep contract (11 days) |      -123.2 | Thu 10 Sep 2026 to Fri 11 Sep 2026, 15 Sep contract (5 days) |        94.6 |                217.8 |                    3.9 |

What this table says: every difference between the two rows sits in these 6 weeks. Weekdays the market was shut in the period: Wed 27 Aug
2025, Thu 2 Oct 2025, Wed 22 Oct 2025, Wed 5 Nov 2025, Thu 25 Dec 2025, Thu 15 Jan 2026, Mon 26 Jan 2026, Tue 3 Mar 2026, Thu 26 Mar 2026,
Tue 31 Mar 2026, Fri 3 Apr 2026, Tue 14 Apr 2026, Fri 1 May 2026, Thu 28 May 2026, Fri 26 Jun 2026, Mon 14 Sep 2026. Every Monday or Tuesday
among them is in one of these weeks: yes. Row 78 held a contract with 11 days to run in each; it lost in 4 of the 6 and Rs 6,273 in all. Row
81's trades ran Thu to Fri (5), Wed to Fri (1), with no weekend held, and made Rs +148 in all.

## 4. Where the gap comes from

One row is one part of the gap between row 81's average and row 78's. Each part is a sum of weeks divided by the row's 56 weeks, so the
parts add up to the gap exactly.

| part                                                              |   weeks |   Rs a week |
|:------------------------------------------------------------------|--------:|------------:|
| weeks in both rows                                                |      50 |         0.0 |
| row 81's own weeks (Thursday to Friday)                           |       6 |         2.6 |
| row 78's own weeks (next week's contract), with the sign reversed |       6 |       112.0 |
| gap: row 81's Rs +397.6 minus row 78's Rs +283.0                  |      56 |       114.7 |

What this table says: the matched weeks add nothing; 98% of the gap is the loss on row 78's 6 next-contract weeks.

## 5. The reconciled figure: the 50 weeks both rows trade the same way

One row is one calendar year of expiry; 'all' is every matched week. All of them are since 2024. Reported, not graded.

| expiry year   |   weeks |   won % |   Rs/week |   t |   worst week |
|:--------------|--------:|--------:|----------:|----:|-------------:|
| 2025          |      17 |    94.1 |     301.4 | 5.0 |       -180.0 |
| 2026          |      33 |    90.9 |     515.0 | 2.5 |     -3,937.8 |
| all           |      50 |    92.0 |     442.4 | 3.2 |     -3,937.8 |

What this table says: selling the 1.5-move strangle at Friday's close and buying it back at Monday's close, on the contract expiring
Tuesday, made Rs +442.4 a week per lot after cost (t 3.2) on the 50 weeks it could be placed. The worst week lost Rs 3,937.8. This is the
trade both rows name, on the weeks both rules place it the same way. It is not new evidence: the same weeks are in both rows already.

## 6. Each candidate input, checked

One row is one input the two rows could disagree on.

| input                                        | same in the matched weeks   | where it differs                                                                                                                                                                                                                                                                                |
|:---------------------------------------------|:----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| contract and expiry                          | yes                         | the 6 holiday weeks: row 78 holds the next week's contract (11 days), row 81 the one expiring that week                                                                                                                                                                                         |
| sale and buyback day                         | yes                         | the same weeks: row 78 Friday to the next trading day; row 81 Thu to Fri (5), Wed to Fri (1)                                                                                                                                                                                                    |
| strike rule                                  | yes                         | nowhere: both take the traded strike nearest S x exp(-/+ z sigma), the first in the file on a tie                                                                                                                                                                                               |
| sigma's days to expiry                       | yes                         | nowhere in the rule (India VIX x sqrt(calendar days to the chosen expiry / 365)); the days differ only because the contract differs                                                                                                                                                             |
| buyback price and its Black-Scholes fallback | yes                         | nowhere in these cells: both use the traded close, else NSE settlement, else Black-Scholes at India VIX x 1.25 (77_monday_friday_strangle.bs_price)                                                                                                                                             |
| cost and spread                              | yes                         | nowhere: costs.option_round_trip per leg plus Rs 0.05 a unit on the sale and on the buyback                                                                                                                                                                                                     |
| which weeks are included                     | yes                         | nowhere: both rows have 56 weeks for the 57 Tuesday-era contracts; 6 of each are the holiday-week trades above, and both leave out the 03 Feb 2026 contract, whose sale day two sessions before expiry was Sun 1 Feb 2026 (a full 375-minute session); the India VIX file has no close that day |
| entry and exit time                          | yes                         | nowhere: both at NSE's daily close                                                                                                                                                                                                                                                              |

What this table says: only the day and contract rule differs, and only in holiday weeks.

## 7. Week-level detail: the trades that differ

One row is one trade only one of the rows makes. Strikes and prices are in index points (rupees a unit); 'priced by' says where the buyback
price came from; cost and result are rupees per lot of 65 after cost.

|   row | sale           | exit           | expiry         |   days |   sigma % |   NIFTY sale |   NIFTY exit |   VIX sale |   VIX exit |   put strike |   put sold |   put bought back | put priced by   |   call strike |   call sold |   call bought back | call priced by   |   cost |    result |
|------:|:---------------|:---------------|:---------------|-------:|----------:|-------------:|-------------:|-----------:|-----------:|-------------:|-----------:|------------------:|:----------------|--------------:|------------:|-------------------:|:-----------------|-------:|----------:|
|    81 | Thu 2025-10-16 | Fri 2025-10-17 | Mon 2025-10-20 |      4 |      1.14 |    25,585.30 |    25,709.85 |      10.87 |      11.63 |        25150 |      12.05 |              5.90 | close           |         26050 |        3.80 |               5.45 | close            |  15.32 |    277.18 |
|    78 | Fri 2025-10-17 | Mon 2025-10-20 | Tue 2025-10-28 |     11 |      2.02 |    25,709.85 |    25,843.15 |      11.63 |      11.36 |        24950 |      23.25 |              7.90 | close           |         26500 |        7.50 |               8.85 | close            |  17.35 |    892.65 |
|    81 | Thu 2026-01-22 | Fri 2026-01-23 | Tue 2026-01-27 |      5 |      1.56 |    25,289.90 |    25,048.65 |      13.35 |      14.19 |        24700 |       7.85 |             15.05 | close           |         25900 |        7.00 |               4.30 | close            |  15.43 |   -307.93 |
|    78 | Fri 2026-01-23 | Tue 2026-01-27 | Tue 2026-02-03 |     11 |      2.46 |    25,048.65 |    25,175.40 |      14.19 |      14.45 |        24150 |      42.00 |             22.80 | close           |         26000 |       37.20 |              37.15 | close            |  24.69 |  1,226.56 |
|    81 | Thu 2026-02-26 | Fri 2026-02-27 | Mon 2026-03-02 |      4 |      1.37 |    25,496.55 |    25,178.65 |      13.06 |      13.70 |        25000 |      16.55 |             41.50 | close           |         26000 |        9.75 |               5.20 | close            |  17.68 | -1,343.68 |
|    78 | Fri 2026-02-27 | Mon 2026-03-02 | Tue 2026-03-10 |     11 |      2.38 |    25,178.65 |    24,865.70 |      13.70 |      17.13 |        24300 |      28.55 |            109.20 | close           |         26100 |       15.60 |               7.05 | close            |  21.98 | -4,708.48 |
|    81 | Wed 2026-03-25 | Fri 2026-03-27 | Mon 2026-03-30 |      5 |      2.88 |    23,306.45 |    22,819.60 |      24.64 |      26.80 |        22300 |      51.50 |             53.90 | close           |         24350 |       16.05 |               4.00 | close            |  23.18 |    604.07 |
|    78 | Fri 2026-03-27 | Mon 2026-03-30 | Tue 2026-04-07 |     11 |      4.65 |    22,819.60 |    22,331.40 |      26.80 |      27.89 |        21200 |      20.10 |             73.75 | close           |         24450 |       32.30 |              19.21 | Black-Scholes    |  22.32 | -2,658.65 |
|    81 | Thu 2026-04-09 | Fri 2026-04-10 | Mon 2026-04-13 |      4 |      2.14 |    23,775.10 |    24,050.60 |      20.43 |      18.85 |        23000 |      20.10 |              6.10 | close           |         24550 |       14.20 |              15.25 | close            |  17.93 |    823.82 |
|    78 | Fri 2026-04-10 | Mon 2026-04-13 | Tue 2026-04-21 |     11 |      3.27 |    24,050.60 |    23,842.65 |      18.85 |      20.50 |        22900 |      39.60 |             62.65 | close           |         25250 |       12.75 |               3.25 | close            |  21.51 |   -902.26 |
|    81 | Thu 2026-09-10 | Fri 2026-09-11 | Tue 2026-09-15 |      5 |      1.38 |    23,477.80 |    23,398.10 |      11.80 |      12.29 |        23000 |      11.90 |             13.25 | close           |         23950 |        7.10 |               4.05 | close            |  15.89 |     94.61 |
|    78 | Fri 2026-09-11 | Tue 2026-09-15 | Tue 2026-09-22 |     11 |      2.13 |    23,398.10 |    23,118.60 |      12.29 |      13.43 |        22650 |      27.00 |             36.20 | close           |         24150 |       12.70 |               5.10 | close            |  19.20 |   -123.20 |

What this table says: row 78's strikes sit further apart than row 81's in 6 of the 6 weeks, because sigma runs over 11 days, and it
collected more premium in 5 of them. It also carries the weekend move on a contract with more time left. Its two worst such weeks, sold on
Fri 27 Feb 2026 and Fri 27 Mar 2026, lost Rs 4,708 and Rs 2,659.

## 8. Week-level detail: the 50 matched weeks

One row is one week both rows trade the same way. Inputs and result are identical in both rows; the last column shows the difference, row 81
minus row 78.

| sale           | exit           | expiry         |   days |   sigma % |   NIFTY sale |   NIFTY exit |   VIX sale |   VIX exit |   put strike |   put sold |   put bought back | put priced by   |   call strike |   call sold |   call bought back | call priced by   |   cost |    result |   row 81 - row 78 Rs |
|:---------------|:---------------|:---------------|-------:|----------:|-------------:|-------------:|-----------:|-----------:|-------------:|-----------:|------------------:|:----------------|--------------:|------------:|-------------------:|:-----------------|-------:|----------:|---------------------:|
| Fri 2025-08-29 | Mon 2025-09-01 | Tue 2025-09-02 |      4 |      1.23 |    24,426.85 |    24,625.05 |      11.75 |      11.29 |        24000 |       6.05 |              2.15 | close           |         24900 |        5.80 |               3.10 | close            |  14.64 |    414.36 |                 0.00 |
| Fri 2025-09-05 | Mon 2025-09-08 | Tue 2025-09-09 |      4 |      1.13 |    24,741.00 |    24,773.15 |      10.78 |      10.84 |        24350 |       7.25 |              3.15 | close           |         25150 |        5.65 |               2.80 | close            |  14.79 |    436.96 |                 0.00 |
| Fri 2025-09-12 | Mon 2025-09-15 | Tue 2025-09-16 |      4 |      1.06 |    25,114.00 |    25,069.20 |      10.12 |      10.40 |        24700 |       6.65 |              3.35 | close           |         25500 |        3.35 |               1.80 | close            |  14.40 |    300.85 |                 0.00 |
| Fri 2025-09-19 | Mon 2025-09-22 | Tue 2025-09-23 |      4 |      1.04 |    25,327.05 |    25,202.35 |       9.97 |      10.56 |        24950 |       5.25 |              5.40 | close           |         25750 |        3.45 |               2.30 | close            |  14.32 |     50.68 |                 0.00 |
| Fri 2025-09-26 | Mon 2025-09-29 | Tue 2025-09-30 |      4 |      1.20 |    24,654.70 |    24,634.90 |      11.43 |      11.37 |        24200 |       7.25 |              2.90 | close           |         25100 |        9.80 |               4.05 | close            |  15.34 |    641.16 |                 0.00 |
| Fri 2025-10-03 | Mon 2025-10-06 | Tue 2025-10-07 |      4 |      1.05 |    24,894.25 |    25,077.65 |      10.06 |      10.19 |        24500 |       7.25 |              2.95 | close           |         25300 |        2.25 |               3.90 | close            |  14.39 |    157.86 |                 0.00 |
| Fri 2025-10-10 | Mon 2025-10-13 | Tue 2025-10-14 |      4 |      1.06 |    25,285.35 |    25,227.35 |      10.10 |      11.01 |        24900 |       6.65 |              5.75 | close           |         25700 |        2.65 |               1.60 | close            |  14.38 |    112.37 |                 0.00 |
| Fri 2025-10-24 | Mon 2025-10-27 | Tue 2025-10-28 |      4 |      1.21 |    25,795.15 |    25,966.05 |      11.59 |      11.86 |        25350 |       7.35 |              4.10 | close           |         26250 |       10.20 |               9.90 | close            |  15.61 |    215.14 |                 0.00 |
| Fri 2025-10-31 | Mon 2025-11-03 | Tue 2025-11-04 |      4 |      1.27 |    25,722.10 |    25,763.35 |      12.15 |      12.67 |        25250 |       4.70 |              2.45 | close           |         26200 |       14.35 |               3.90 | close            |  15.57 |    809.93 |                 0.00 |
| Fri 2025-11-07 | Mon 2025-11-10 | Tue 2025-11-11 |      4 |      1.31 |    25,492.30 |    25,574.35 |      12.56 |      12.30 |        25000 |       5.35 |              2.25 | close           |         26000 |        3.90 |               2.10 | close            |  14.29 |    304.21 |                 0.00 |
| Fri 2025-11-14 | Mon 2025-11-17 | Tue 2025-11-18 |      4 |      1.25 |    25,910.05 |    26,013.45 |      11.94 |      11.79 |        25450 |       9.50 |              2.95 | close           |         26400 |        6.75 |               1.95 | close            |  15.18 |    722.57 |                 0.00 |
| Fri 2025-11-21 | Mon 2025-11-24 | Tue 2025-11-25 |      4 |      1.43 |    26,068.15 |    25,959.50 |      13.63 |      13.24 |        25500 |       5.70 |              2.20 | close           |         26650 |        3.05 |               1.80 | close            |  14.21 |    294.54 |                 0.00 |
| Fri 2025-11-28 | Mon 2025-12-01 | Tue 2025-12-02 |      4 |      1.22 |    26,202.95 |    26,175.75 |      11.62 |      11.63 |        25750 |       5.25 |              2.55 | close           |         26700 |        3.10 |               1.65 | close            |  14.17 |    255.58 |                 0.00 |
| Fri 2025-12-05 | Mon 2025-12-08 | Tue 2025-12-09 |      4 |      1.08 |    26,186.45 |    25,960.55 |      10.32 |      11.13 |        25750 |       5.05 |              8.05 | close           |         26600 |        2.85 |               2.40 | close            |  14.30 |   -180.05 |                 0.00 |
| Fri 2025-12-12 | Mon 2025-12-15 | Tue 2025-12-16 |      4 |      1.06 |    26,046.95 |    26,027.30 |      10.11 |      10.25 |        25650 |       6.70 |              3.75 | close           |         26450 |        3.60 |               1.45 | close            |  14.44 |    317.06 |                 0.00 |
| Fri 2025-12-19 | Mon 2025-12-22 | Tue 2025-12-23 |      4 |      1.00 |    25,966.40 |    26,172.40 |       9.52 |       9.68 |        25600 |       6.60 |              2.95 | close           |         26350 |        3.60 |               5.50 | close            |  14.53 |     99.22 |                 0.00 |
| Fri 2025-12-26 | Mon 2025-12-29 | Tue 2025-12-30 |      4 |      0.96 |    26,042.30 |    25,942.10 |       9.15 |       9.72 |        25650 |       3.05 |              2.25 | close           |         26400 |        4.20 |               2.15 | close            |  14.04 |    171.21 |                 0.00 |
| Fri 2026-01-02 | Mon 2026-01-05 | Tue 2026-01-06 |      4 |      0.99 |    26,328.55 |    26,250.30 |       9.45 |      10.02 |        25950 |       5.85 |              4.15 | close           |         26700 |        2.05 |               1.30 | close            |  14.15 |    145.10 |                 0.00 |
| Fri 2026-01-09 | Mon 2026-01-12 | Tue 2026-01-13 |      4 |      1.14 |    25,683.30 |    25,790.25 |      10.93 |      11.37 |        25250 |      10.20 |              4.00 | close           |         26150 |       11.10 |               5.10 | close            |  15.94 |    777.06 |                 0.00 |
| Fri 2026-01-16 | Mon 2026-01-19 | Tue 2026-01-20 |      4 |      1.19 |    25,694.35 |    25,585.50 |      11.37 |      11.83 |        25250 |       7.95 |              4.55 | close           |         26150 |        7.20 |               1.75 | close            |  15.08 |    560.17 |                 0.00 |
| Fri 2026-02-06 | Mon 2026-02-09 | Tue 2026-02-10 |      4 |      1.25 |    25,693.70 |    25,867.30 |      11.94 |      12.19 |        25200 |      15.70 |              8.20 | close           |         26200 |       10.60 |               8.95 | close            |  16.80 |    577.95 |                 0.00 |
| Fri 2026-02-13 | Mon 2026-02-16 | Tue 2026-02-17 |      4 |      1.39 |    25,471.10 |    25,682.75 |      13.29 |      13.33 |        24950 |      14.15 |              8.45 | close           |         26000 |       16.05 |              12.85 | close            |  17.41 |    561.09 |                 0.00 |
| Fri 2026-02-20 | Mon 2026-02-23 | Tue 2026-02-24 |      4 |      1.50 |    25,571.25 |    25,713.00 |      14.36 |      14.17 |        25000 |      24.70 |              8.25 | close           |         26150 |        8.60 |               4.60 | close            |  17.55 |  1,311.70 |                 0.00 |
| Fri 2026-03-06 | Mon 2026-03-09 | Tue 2026-03-10 |      4 |      2.08 |    24,450.45 |    24,028.05 |      19.88 |      23.36 |        23700 |      48.60 |             82.40 | close           |         25250 |       16.65 |               3.65 | close            |  23.72 | -1,375.72 |                 0.00 |
| Fri 2026-03-13 | Mon 2026-03-16 | Tue 2026-03-17 |      4 |      2.37 |    23,151.10 |    23,408.80 |      22.65 |      21.60 |        22350 |      43.85 |              8.85 | close           |         24000 |       27.05 |              11.45 | close            |  22.48 |  3,266.52 |                 0.00 |
| Fri 2026-03-20 | Mon 2026-03-23 | Tue 2026-03-24 |      4 |      2.39 |    23,114.50 |    22,512.65 |      22.81 |      26.73 |        22300 |      41.20 |            121.45 | close           |         23950 |       23.70 |               3.65 | close            |  24.84 | -3,937.84 |                 0.00 |
| Thu 2026-04-02 | Mon 2026-04-06 | Tue 2026-04-07 |      5 |      2.99 |    22,713.10 |    22,968.25 |      25.52 |      25.47 |        21700 |      43.15 |              7.70 | close           |         23750 |       14.40 |               9.10 | close            |  20.70 |  2,628.05 |                 0.00 |
| Fri 2026-04-17 | Mon 2026-04-20 | Tue 2026-04-21 |      4 |      1.80 |    24,353.55 |    24,364.85 |      17.21 |      18.79 |        23700 |      19.05 |              9.70 | close           |         25000 |        7.70 |               4.90 | close            |  16.78 |    772.97 |                 0.00 |
| Fri 2026-04-24 | Mon 2026-04-27 | Tue 2026-04-28 |      4 |      2.06 |    23,897.95 |    24,092.70 |      19.71 |      18.38 |        23150 |      11.15 |              1.85 | close           |         24650 |       16.25 |               5.10 | close            |  16.64 |  1,312.61 |                 0.00 |
| Thu 2026-04-30 | Mon 2026-05-04 | Tue 2026-05-05 |      5 |      2.16 |    23,997.55 |    24,119.30 |      18.46 |      18.30 |        23250 |      15.55 |              1.05 | close           |         24800 |       13.25 |               4.20 | close            |  16.76 |  1,513.99 |                 0.00 |
| Fri 2026-05-08 | Mon 2026-05-11 | Tue 2026-05-12 |      4 |      1.76 |    24,176.15 |    23,815.85 |      16.84 |      18.55 |        23550 |       8.05 |             14.70 | close           |         24800 |       13.05 |               2.30 | close            |  16.15 |    250.35 |                 0.00 |
| Fri 2026-05-15 | Mon 2026-05-18 | Tue 2026-05-19 |      4 |      1.97 |    23,643.50 |    23,649.95 |      18.79 |      19.63 |        22950 |      14.10 |              6.35 | close           |         24350 |        9.10 |               2.60 | close            |  16.17 |    910.08 |                 0.00 |
| Fri 2026-05-22 | Mon 2026-05-25 | Tue 2026-05-26 |      4 |      1.87 |    23,719.30 |    24,031.70 |      17.91 |      16.70 |        23050 |       7.75 |              2.45 | close           |         24400 |        8.95 |               9.15 | close            |  15.44 |    316.06 |                 0.00 |
| Fri 2026-05-29 | Mon 2026-06-01 | Tue 2026-06-02 |      4 |      1.69 |    23,547.75 |    23,382.60 |      16.19 |      16.54 |        22950 |       4.85 |              3.45 | close           |         24150 |       26.70 |               4.10 | close            |  17.17 |  1,542.83 |                 0.00 |
| Fri 2026-06-05 | Mon 2026-06-08 | Tue 2026-06-09 |      4 |      1.65 |    23,366.70 |    23,123.00 |      15.79 |      17.03 |        22800 |       6.85 |             13.45 | close           |         23950 |       17.90 |               2.35 | close            |  16.57 |    565.18 |                 0.00 |
| Fri 2026-06-12 | Mon 2026-06-15 | Tue 2026-06-16 |      4 |      1.54 |    23,622.90 |    23,853.90 |      14.72 |      14.35 |        23100 |      17.30 |              2.65 | close           |         24200 |       12.95 |              11.35 | close            |  17.20 |  1,039.05 |                 0.00 |
| Fri 2026-06-19 | Mon 2026-06-22 | Tue 2026-06-23 |      4 |      1.36 |    24,013.10 |    24,102.90 |      12.97 |      12.84 |        23550 |       7.25 |              2.00 | close           |         24500 |        7.90 |               3.20 | close            |  15.05 |    631.70 |                 0.00 |
| Thu 2026-06-25 | Mon 2026-06-29 | Tue 2026-06-30 |      5 |      1.53 |    24,056.00 |    23,946.25 |      13.05 |      13.61 |        23500 |       6.55 |              3.30 | close           |         24600 |        5.90 |               2.25 | close            |  14.72 |    433.78 |                 0.00 |
| Fri 2026-07-03 | Mon 2026-07-06 | Tue 2026-07-07 |      4 |      1.24 |    24,270.85 |    24,430.35 |      11.80 |      11.82 |        23850 |       8.05 |              2.85 | close           |         24700 |        4.60 |               2.95 | close            |  14.76 |    430.49 |                 0.00 |
| Fri 2026-07-10 | Mon 2026-07-13 | Tue 2026-07-14 |      4 |      1.28 |    24,206.90 |    24,211.00 |      12.25 |      13.28 |        23750 |      11.50 |              8.80 | close           |         24700 |        4.00 |               1.70 | close            |  15.25 |    309.75 |                 0.00 |
| Fri 2026-07-17 | Mon 2026-07-20 | Tue 2026-07-21 |      4 |      1.38 |    24,334.30 |    24,238.50 |      13.15 |      12.98 |        23850 |      19.15 |              5.75 | close           |         24850 |        4.10 |               1.00 | close            |  16.11 |  1,056.39 |                 0.00 |
| Fri 2026-07-24 | Mon 2026-07-27 | Tue 2026-07-28 |      4 |      1.47 |    23,767.45 |    23,995.95 |      14.03 |      12.66 |        23250 |       9.55 |              2.15 | close           |         24300 |        8.25 |               4.80 | close            |  15.43 |    689.82 |                 0.00 |
| Fri 2026-07-31 | Mon 2026-08-03 | Tue 2026-08-04 |      4 |      1.23 |    24,383.60 |    24,774.30 |      11.76 |      11.93 |        23950 |       8.95 |              3.10 | close           |         24850 |        2.35 |               4.65 | close            |  14.64 |    216.11 |                 0.00 |
| Fri 2026-08-07 | Mon 2026-08-10 | Tue 2026-08-11 |      4 |      1.27 |    24,570.65 |    24,583.80 |      12.16 |      12.25 |        24100 |       5.65 |              2.15 | close           |         25050 |        8.25 |               1.95 | close            |  14.86 |    622.14 |                 0.00 |
| Fri 2026-08-14 | Mon 2026-08-17 | Tue 2026-08-18 |      4 |      1.18 |    24,366.00 |    24,287.65 |      11.31 |      11.33 |        23950 |       4.50 |              2.65 | close           |         24800 |        5.05 |               1.50 | close            |  14.32 |    336.68 |                 0.00 |
| Fri 2026-08-21 | Mon 2026-08-24 | Tue 2026-08-25 |      4 |      1.17 |    24,252.00 |    24,219.05 |      11.20 |      11.53 |        23850 |       5.20 |              2.95 | close           |         24700 |        3.15 |               2.10 | close            |  14.20 |    200.30 |                 0.00 |
| Fri 2026-08-28 | Mon 2026-08-31 | Tue 2026-09-01 |      4 |      1.12 |    24,175.65 |    24,080.40 |      10.68 |      11.19 |        23750 |       4.80 |              4.15 | close           |         24600 |        6.25 |               2.00 | close            |  14.57 |    303.93 |                 0.00 |
| Fri 2026-09-04 | Mon 2026-09-07 | Tue 2026-09-08 |      4 |      1.12 |    23,897.70 |    23,779.15 |      10.68 |      11.16 |        23500 |       4.70 |              4.05 | close           |         24300 |        6.65 |               2.75 | close            |  14.62 |    281.13 |                 0.00 |
| Fri 2026-09-18 | Mon 2026-09-21 | Tue 2026-09-22 |      4 |      1.19 |    23,346.40 |    23,414.30 |      11.39 |      11.25 |        22950 |       9.60 |              4.55 | close           |         23750 |        3.80 |               2.10 | close            |  14.88 |    423.87 |                 0.00 |
| Fri 2026-09-25 | Mon 2026-09-28 | Tue 2026-09-29 |      4 |      1.27 |    23,140.50 |    22,780.25 |      12.16 |      13.64 |        22700 |       7.45 |             36.55 | close           |         23600 |        6.80 |               3.25 | close            |  15.96 | -1,676.71 |                 0.00 |

What this table says: every matched week gives the same result to the paisa in both rows.

## 9. Context, not graded: the same matching on the other cells

One row is one of row 78's combinations on Tuesday-expiry weeks beside the row-81 cell that is the same trade in an ordinary week. Not used
for the verdict.

| pair                                                       |   row 78 weeks |   row 78 Rs/week |   row 78 t |   row 81 weeks |   row 81 Rs/week |   row 81 t |   matched weeks | matched agree to the rupee   |   only in 78 |   only in 81 | unmatched weeks with a holiday, weekend session or Monday expiry within a week   |   gap Rs/week |   from matched |   from 81's own weeks |   from 78's own weeks |   matched weeks Rs/week |   matched weeks t |
|:-----------------------------------------------------------|---------------:|-----------------:|-----------:|---------------:|-----------------:|-----------:|----------------:|:-----------------------------|-------------:|-------------:|:---------------------------------------------------------------------------------|--------------:|---------------:|----------------------:|----------------------:|------------------------:|------------------:|
| C5 sell Fri, buy back next Mon / row 81 T-2 to T-1, z 1.0  |             56 |            653.9 |        2.4 |             56 |            630.3 |        2.6 |              50 | True                         |            6 |            6 | 12 of 12                                                                         |         -23.6 |            0.0 |                 -50.1 |                  26.5 |                   762.0 |               3.0 |
| C5 sell Fri, buy back next Mon / row 81 T-2 to T-1, z 2.0  |             56 |            215.8 |        2.3 |             56 |            245.3 |        3.6 |              50 | True                         |            6 |            6 | 12 of 12                                                                         |          29.6 |            0.0 |                  18.9 |                  10.6 |                   253.6 |               3.5 |
| C1 sell Wed, hold to expiry / row 81 T-4 to settle, z 1.5  |             54 |          1,176.5 |        2.6 |             57 |          1,303.8 |        2.7 |              40 | True                         |           14 |           17 | 31 of 31                                                                         |         127.2 |          -37.3 |                 632.8 |                -468.3 |                   956.1 |               1.6 |
| C2 sell Wed, buy back Fri / row 81 T-4 to T-2, z 1.5       |             54 |            168.6 |        0.6 |             57 |            310.1 |        1.1 |              40 | True                         |           14 |           17 | 31 of 31                                                                         |         141.5 |           -6.9 |                 185.4 |                 -37.0 |                   177.7 |               0.5 |
| C3 sell Thu, buy back Fri / row 81 T-3 to T-2, z 1.5       |             48 |           -177.5 |       -0.8 |             56 |             17.8 |        0.1 |              42 | True                         |            6 |           14 | 20 of 20                                                                         |         195.3 |            1.9 |                  29.0 |                 164.4 |                   -14.9 |              -0.1 |
| C4 sell Fri, hold to expiry / row 81 T-2 to settle, z 1.5  |             56 |          1,104.9 |        4.7 |             56 |            992.3 |        3.5 |              50 | True                         |            6 |            6 | 12 of 12                                                                         |        -112.6 |            0.0 |                  49.4 |                -162.0 |                 1,056.1 |               4.0 |
| C6 sell Mon, hold to expiry / row 81 T-1 to settle, z 1.5  |             57 |          1,367.1 |        2.7 |             57 |          1,103.1 |        2.3 |              51 | True                         |            6 |            6 | 12 of 12                                                                         |        -264.0 |            0.0 |                 159.1 |                -423.1 |                 1,055.0 |               1.9 |
| C7 sell Mon, buy back Fri / row 81 T-6 to T-2, z 1.5       |             57 |          1,197.9 |        5.6 |             57 |          1,119.0 |        4.7 |              38 | True                         |           19 |           19 | 38 of 38                                                                         |         -78.8 |            0.0 |                 367.5 |                -446.3 |                 1,127.3 |               5.5 |
| C8 sell Wed, buy back next Mon / row 81 T-4 to T-1, z 1.5  |             54 |            -24.0 |       -0.0 |             57 |            462.9 |        0.8 |              40 | True                         |           14 |           17 | 31 of 31                                                                         |         486.9 |           -2.4 |                 420.0 |                  69.3 |                    61.2 |               0.1 |
| C9 sell Tue, buy back Fri / row 81 T-5 to T-2, z 1.5       |             54 |            100.4 |        0.2 |             57 |            225.6 |        0.6 |              38 | True                         |           16 |           19 | 35 of 35                                                                         |         125.2 |            6.5 |                 341.9 |                -223.2 |                  -174.5 |              -0.3 |
| C10 sell Tue, hold to expiry / row 81 T-5 to settle, z 1.5 |             53 |          1,612.5 |        6.0 |             57 |          1,745.6 |        7.2 |              38 | True                         |           15 |           19 | 34 of 34                                                                         |         133.2 |          -78.2 |                 709.1 |                -497.7 |                 1,554.8 |               7.7 |

What this table says: in every pair the matched weeks agree to the rupee, so the gaps between the two rows' other Tuesday-expiry figures
also come only from weeks the two day rules place differently. Cells that sell earlier in the week part more often: row 81 counts trading
days back from the expiry, so any weekday holiday inside the holding window moves its sale day one session earlier, while row 78 keeps the
named weekday. 'From matched' is not zero only where the two rows have different week counts, because each row divides by its own count.

## What this changes, and what it does not

Rows 78 and 81 keep their rules, results and grades. The strategy tracker's disagreement D1 now states this cause. Any forward ledger of the
Friday-to-Monday sale has to say what it does when the week's contract expires on a Monday or Monday is shut: the two rows chose
differently, and that choice decided 6 of 56 weeks here.
