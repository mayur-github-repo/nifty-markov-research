Does a strategy's last few months tell you whether to trade it next month? NO. On months it never saw, the rule 'trade it next month only if
its last few months made money' did worse than always trading, by Rs 1,526 a strategy-month across 7 strategies (luck-wobble Rs 645); the
pass mark was 2 luck-wobbles better.

# Row 75 - does a strategy's recent record predict its next month?

Terms are explained in plain words in GLOSSARY.md (project root); the new ones are glossed where they first appear. Every rupee figure is
after cost, per lot of 75 for the NIFTY trades unless it says otherwise.

What was asked. You believe a pattern works for a while and then stops, maybe in cycles, so a strategy should be judged on its recent
months. This row tests that on the project's own strategies. Each one's after-cost profit was added up month by month. Then one simple rule
was tried: trade the strategy next month only if its last L months, together, made money. L was picked from 2, 3, 6 or 12 months on the
first half of each strategy's months and then frozen.

What happened. On the later half of the months, which the choice of L never saw, the rule did worse than always trading by Rs 1,526 a
strategy-month on average. A 'strategy-month' is one strategy in one month. The luck-wobble (how much that average would move if history
were re-run with different luck) is Rs 645, so the result is -2.4 wobbles. The pass mark was more than +2, so the gate fails.

Why skipping can cost money. These strategies make money on average. If one month tells you nothing about the next, every month you sit out
gives up an average month. So a timing rule only pays if the months it skips are losers. Here they were not: the 76 skipped strategy-months
averaged Rs +9,033, against Rs +7,378 for the 374 months the rule traded. A losing run did not warn of a losing month.

Earlier tests agree. Rows 31 and 34 asked the same question of intraday rules and of stock rules ('does what worked lately keep working next
month?') and both answered no.

Data limits. Every pooled series ends on or before 2026-07-24. NSE's closing auction, from 2026-08-03, changed the last half-hour (row 73),
and nothing pooled here covers it. Row 77, shown beside, runs to 2026-09-25 on daily closes.

## The row, as registered (printed as written)

```
| 75 | DOES RECENT PERFORMANCE PREDICT THE NEXT MONTH? The owner's thesis that patterns work for a while and then change, tested
on the project's own strategies (registered 2026-10-04 at the owner's request, before any rolling statistic was computed) | for
each strategy listed in the data column, its after-cost profit per month at today's costs (costs.py with the measured spread),
rebuilt from its own script. DESCRIPTIVE for each: rolling 3-, 6- and 12-month profit with luck-wobbles, the best and worst
6-month stretches, profit by year and half-year, and a cycle check (autocorrelation of monthly profit at lags 1 to 12, and a runs
test of good and bad months). THE TEST: the timing rule 'trade the strategy next month only if its after-cost profit over the last
L months was above zero', L in {2, 3, 6, 12} months, L chosen on each strategy's first half of months by the highest Sharpe ratio
and frozen, then graded on its second half against always trading it | strategies: the closing dip on NIFTY (row 60, 2020 to
2026-07, before the closing auction), BANKNIFTY (row 64, 2020-2024) and SENSEX (row 70); the expiry-day straddle at the open (row
48) and at 09:16 (row 57); the opening-auction stock fade (row 23's five, and row 63's 160 stocks); turn-of-month (row 17); the
overnight long (rows 4 and 27); the 15:00 put (row 56); the weekly straddle on real prices (row 45) | each strategy's first half
of months chooses L, its second half grades | after cost as each row is now priced | pooled over the strategies' second halves:
the timing rule's monthly profit minus always-on's above zero by more than 2 luck-wobbles (block bootstrap by calendar month,
keeping strategies' same months together); reported per strategy | not run | PROPOSED |
```

## Choices the registered row left open, fixed in the script before the test was run

- Unit: rupees after cost per lot of 75 for every NIFTY trade; the futures trades (rows 17, 4, 27) are one futures lot of 75 at the index
level on entry. Row 23's stock fade is its book of five names at Rs 2 lakh a trade, as published. Row 77 is per lot of 65, as published, and
is shown beside the others, never pooled.

- Month: a trade belongs to the month in which it is closed. Each strategy's trades follow one another and never overlap, so the rule only
ever uses results it could have known.

- Gaps: a month inside a strategy's span with no trade at all is missing data, not a zero month; it is dropped.

- Halves: each strategy's months are split in two by count. The first half picks L; the second half grades it.

- Picking L: all four choices are scored on the same first-half months, from the 13th month on, by the Sharpe ratio: the average monthly
profit divided by how much monthly profit swings (higher means steadier). A month sat out counts as zero. Ties go to the shorter L.

- The gate: the average, over every strategy-month in the second halves, of the rule's profit minus always-on's. Its luck-wobble comes from
a bootstrap: 10,000 made-up histories, each re-drawing whole calendar months at random (with repeats) and keeping every strategy's result
for that month together. Pass if above zero by more than 2 wobbles. Each strategy's own luck-wobble re-draws its own months the same way.

## Step zero: each strategy reproduces its own published figures

One row is one published figure. A strategy is used only if every one of its rows says 'yes'.

- strategy: the trade and the row that tested it
- check: which part of its record, and the unit
- published: the figure in that row's own report
- rebuilt: what this script got through that row's own code
- same: yes if they agree to the rounding the report printed

| strategy                                 | check                                | published                              | rebuilt                                | same   |
|:-----------------------------------------|:-------------------------------------|:---------------------------------------|:---------------------------------------|:-------|
| closing dip, NIFTY (row 60)              | discovery, Rs a day, lot of 75       | 943 days, Rs +179, t 7.45              | 943 days, Rs +179, t 7.45              | yes    |
| closing dip, NIFTY (row 60)              | partly seen, Rs a day, lot of 75     | 190 days, Rs +208, t 3.20              | 190 days, Rs +208, t 3.20              | yes    |
| closing dip, NIFTY (row 60)              | graded, Rs a day, lot of 75          | 114 days, Rs +209, t 3.34              | 114 days, Rs +209, t 3.34              | yes    |
| expiry-day straddle at the open (row 48) | train, Rs a day, lot of 75           | 254 days, Rs +816, t 2.38              | 254 days, Rs +816, t 2.38              | yes    |
| expiry-day straddle at the open (row 48) | test, Rs a day, lot of 75            | 124 days, Rs +2,076, t 2.79            | 124 days, Rs +2,076, t 2.79            | yes    |
| Mon-Fri strangle (row 77), beside only   | every week, Rs a week, lot of 65     | 385 weeks, Rs +953                     | 385 weeks, Rs +953                     | yes    |
| turn-of-month long (row 17)              | 2015 on, % an event after 0.10%      | 136 events, +0.399%, t 2.11            | 136 events, +0.399%, t 2.11            | yes    |
| overnight long, every night (row 4)      | whole file, a night                  | +0.0542%, Rs +458, t 4.50              | +0.0542%, Rs +458, t 4.50              | yes    |
| overnight long, every night (row 4)      | 2022 on, a night                     | 1,072 nights, Rs +59, t 0.36           | 1,072 nights, Rs +59, t 0.36           | yes    |
| overnight long, up at 15:15 (row 27)     | 2015-2021, a night                   | Rs +839, t 4.28                        | Rs +839, t 4.28                        | yes    |
| overnight long, up at 15:15 (row 27)     | 2022 on, a night                     | 560 nights, Rs +1,016, t 3.06          | 560 nights, Rs +1,016, t 3.06          | yes    |
| weekly straddle, real prices (row 45)    | test 2024 on, a week                 | 124 weeks, Rs +2,115, t 1.33           | 124 weeks, Rs +2,115, t 1.33           | yes    |
| weekly straddle, real prices (row 45)    | every week since 2019, a week        | 376 weeks, Rs +1,028, t 0.93           | 376 weeks, Rs +1,028, t 0.93           | yes    |
| five-stock opening fade (row 23)         | MARICO, Rs a trade per Rs 1 lakh     | 505 trades, Rs +270, t 6.65            | 505 trades, Rs +270, t 6.65            | yes    |
| five-stock opening fade (row 23)         | DABUR, Rs a trade per Rs 1 lakh      | 499 trades, Rs +140, t 3.36            | 499 trades, Rs +140, t 3.36            | yes    |
| five-stock opening fade (row 23)         | OBEROIRLTY, Rs a trade per Rs 1 lakh | 556 trades, Rs +157, t 2.75            | 556 trades, Rs +157, t 2.75            | yes    |
| five-stock opening fade (row 23)         | GODREJCP, Rs a trade per Rs 1 lakh   | 539 trades, Rs +170, t 3.65            | 539 trades, Rs +170, t 3.65            | yes    |
| five-stock opening fade (row 23)         | TRENT, Rs a trade per Rs 1 lakh      | 537 trades, Rs +192, t 3.41            | 537 trades, Rs +192, t 3.41            | yes    |
| five-stock opening fade (row 23)         | the book, Rs 2 lakh a name           | Rs 18,622 a month, worst run Rs 56,925 | Rs 18,622 a month, worst run Rs 56,925 | yes    |

What this table says: all rebuilds match their reports, so every figure below is about the same trades those rows graded.

Worth noticing: row 17 was graded at 0.10% an event. Here it is re-priced at today's futures cost from costs.py, 0.0568% of contract value.
Futures carry is not subtracted, as in the row's graded column.

Row 23 was frozen and published when costs.py charged NSE's equity fee at 0.00297% a side. Since 2026-10-02 it is 0.00307%, and row 23's own
hard check now stops its script. So it was run at the published fee, which reproduces it exactly (above), and every trade was then re-priced
at today's fee: the round trip goes from 0.0352% to 0.0355% of the trade's value, Rs 0.47 on a Rs 2 lakh trade. Its rupees here are the book
of five names at Rs 2 lakh a trade, the test capital in all, as row 23's headline.

Row 45 was published with statutory charges only. Here the measured half-spread is added on both legs at the entry close (costs.py), about
Rs 15 a lot a week. It is held to settlement, so no exit spread.

## Each strategy over its whole record, and since 2024

One row is one strategy over all the months it has data.

- months: first and last calendar month with a closed trade
- months with trades: how many months the series has (a count)
- missing months: months inside the span with no data at all, dropped (a count)
- trades: how many trades in total (a count)
- Rs a month: the average month's profit after cost, rupees, one lot (row 23: its five-name book at Rs 2 lakh a trade)
- luck-wobble, Rs: how far that average could move by luck alone: the standard deviation of a month divided by the square root of the months
  (rupees)
- t: the average divided by its luck-wobble; above 2 is hard to get by chance (no unit)
- months that made money: share of months with profit above zero
- since 2024, Rs a month / t: the same two figures from January 2024 on

| strategy                                 | months             | months with trades   | missing months   | trades   | Rs a month   | luck-wobble, Rs   | t    | months that made money   | since 2024, Rs a month   | since 2024, t   |
|:-----------------------------------------|:-------------------|:---------------------|:-----------------|:---------|:-------------|:------------------|:-----|:-------------------------|:-------------------------|:----------------|
| closing dip, NIFTY (row 60)              | 2020-01 to 2026-07 | 77                   | 2                | 1,247    | +3,013       | 394               | 7.64 | 81%                      | +4,653                   | 6.67            |
| expiry-day straddle at the open (row 48) | 2019-02 to 2026-05 | 88                   | 0                | 378      | +5,280       | 1,431             | 3.69 | 65%                      | +8,878                   | 2.67            |
| turn-of-month long (row 17)              | 2000-02 to 2026-05 | 316                  | 0                | 316      | +3,254       | 971               | 3.35 | 62%                      | -4,769                   | -0.85           |
| overnight long, every night (row 4)      | 2015-01 to 2026-05 | 137                  | 0                | 2,789    | +9,316       | 3,065             | 3.04 | 72%                      | -3,281                   | -0.35           |
| overnight long, up at 15:15 (row 27)     | 2015-01 to 2026-05 | 137                  | 0                | 1,488    | +9,836       | 2,133             | 4.61 | 74%                      | +7,832                   | 1.38            |
| weekly straddle, real prices (row 45)    | 2019-02 to 2026-05 | 88                   | 0                | 376      | +4,329       | 3,010             | 1.44 | 57%                      | +9,445                   | 1.57            |
| five-stock opening fade (row 23)         | 2022-01 to 2026-05 | 53                   | 0                | 2,636    | +18,388      | 2,135             | 8.61 | 89%                      | +19,748                  | 6.93            |
| Mon-Fri strangle (row 77), beside only   | 2019-02 to 2026-09 | 92                   | 0                | 385      | +3,989       | 575               | 6.94 | 86%                      | +4,343                   | 4.42            |

What this table says: since 2024, closing dip, NIFTY (row 60), expiry-day straddle at the open (row 48), five-stock opening fade (row 23),
Mon-Fri strangle (row 77), beside only made money by more than 2 luck-wobbles; turn-of-month long (row 17), overnight long, every night (row
4) lost money. The rupee columns are not comparable across rows: each strategy is in its own unit (one lot, one futures lot, or row 23's Rs
The test capital book), so compare a strategy with itself over time, and use the t column across strategies.

Worth noticing: missing months, dropped rather than counted as zero: closing dip, NIFTY (row 60): 2024-11, 2024-12.

## When each strategy made its money: by year

One row is one calendar year; one column is one strategy. A cell is that year's average month, Rs after cost, one lot (row 23: its five-name
book at Rs 2 lakh a trade); blank means no data that year. Compare a column with itself down the years, not across columns.

- year: the calendar year of the trade's exit
- dip 60: closing dip, NIFTY (row 60)
- expiry 48: expiry-day straddle at the open (row 48)
- month-end 17: turn-of-month long (row 17)
- night 4: overnight long, every night (row 4)
- night 27: overnight long, up at 15:15 (row 27)
- weekly 45: weekly straddle, real prices (row 45)
- stock fade 23: five-stock opening fade (row 23)
- strangle 77 (beside): Mon-Fri strangle (row 77), beside only

| year   | dip 60   | expiry 48   | month-end 17   | night 4   | night 27   | weekly 45   | stock fade 23   | strangle 77 (beside)   |
|:-------|:---------|:------------|:---------------|:----------|:-----------|:------------|:----------------|:-----------------------|
| 2000   |          |             | +132           |           |            |             |                 |                        |
| 2001   |          |             | -369           |           |            |             |                 |                        |
| 2002   |          |             | +694           |           |            |             |                 |                        |
| 2003   |          |             | +2,530         |           |            |             |                 |                        |
| 2004   |          |             | +2,470         |           |            |             |                 |                        |
| 2005   |          |             | +3,268         |           |            |             |                 |                        |
| 2006   |          |             | +4,283         |           |            |             |                 |                        |
| 2007   |          |             | +1,770         |           |            |             |                 |                        |
| 2008   |          |             | -2,533         |           |            |             |                 |                        |
| 2009   |          |             | +5,217         |           |            |             |                 |                        |
| 2010   |          |             | +6,163         |           |            |             |                 |                        |
| 2011   |          |             | +2,608         |           |            |             |                 |                        |
| 2012   |          |             | +4,095         |           |            |             |                 |                        |
| 2013   |          |             | +2,174         |           |            |             |                 |                        |
| 2014   |          |             | +3,820         |           |            |             |                 |                        |
| 2015   |          |             | +2,700         | +8,792    | +8,248     |             |                 |                        |
| 2016   |          |             | +2,311         | +5,318    | +220       |             |                 |                        |
| 2017   |          |             | +4,196         | +17,079   | +11,247    |             |                 |                        |
| 2018   |          |             | -7,009         | +7,155    | +6,911     |             |                 |                        |
| 2019   |          | +1,492      | -2,041         | +15,636   | +12,039    | +4,353      |                 | +2,644                 |
| 2020   | +2,409   | +5,149      | +6,734         | +18,180   | +7,650     | -348        |                 | +6,095                 |
| 2021   | +1,671   | +3,002      | +16,109        | +28,898   | +18,406    | -1,096      |                 | +3,929                 |
| 2022   | +2,768   | +6,230      | +20,577        | -6,272    | +10,167    | +7,438      | +14,846         | +4,253                 |
| 2023   | +1,237   | +1,520      | +17,313        | +19,505   | +18,479    | -1,065      | +18,646         | +1,934                 |
| 2024   | +7,161   | +8,711      | -7,290         | +10,954   | +14,505    | +11,237     | +18,653         | +2,873                 |
| 2025   | +2,625   | +6,739      | -3,628         | -7,003    | +5,432     | +10,663     | +22,119         | +4,424                 |
| 2026   | +4,548   | +14,417     | -1,455         | -28,509   | -2,427     | +2,222      | +16,683         | +6,196                 |

What this table says: losing years per strategy: dip 60 0 of 7; expiry 48 0 of 8; month-end 17 7 of 27; night 4 3 of 12; night 27 1 of 12;
weekly 45 3 of 8; stock fade 23 0 of 5; strangle 77 (beside) 0 of 8.

## By half-year, 2015 on

One row is one half-year (H1 = January to June, H2 = July to December); a cell is that half-year's average month, Rs after cost, one lot
(row 23: its the test capital book); blank means no data. Columns are named as in the year table.

- half-year: the half-year of the trade's exit

| half-year   | dip 60   | expiry 48   | month-end 17   | night 4   | night 27   | weekly 45   | stock fade 23   | strangle 77 (beside)   |
|:------------|:---------|:------------|:---------------|:----------|:-----------|:------------|:----------------|:-----------------------|
| 2015 H1     |          |             | +1,028         | +14,457   | +11,627    |             |                 |                        |
| 2015 H2     |          |             | +4,372         | +3,127    | +4,868     |             |                 |                        |
| 2016 H1     |          |             | +695           | +4,383    | +227       |             |                 |                        |
| 2016 H2     |          |             | +3,927         | +6,253    | +213       |             |                 |                        |
| 2017 H1     |          |             | +4,741         | +16,469   | +10,073    |             |                 |                        |
| 2017 H2     |          |             | +3,651         | +17,688   | +12,421    |             |                 |                        |
| 2018 H1     |          |             | -11,535        | +2,930    | +5,095     |             |                 |                        |
| 2018 H2     |          |             | -2,483         | +11,379   | +8,727     |             |                 |                        |
| 2019 H1     |          | -188        | +6,152         | +16,655   | +13,548    | +11,216     |                 | +2,960                 |
| 2019 H2     |          | +2,892      | -10,234        | +14,617   | +10,530    | -1,365      |                 | +2,380                 |
| 2020 H1     | +3,120   | +2,353      | +1,700         | -8,181    | -18,220    | -1,874      |                 | +7,628                 |
| 2020 H2     | +1,699   | +7,945      | +11,768        | +44,541   | +33,520    | +1,178      |                 | +4,562                 |
| 2021 H1     | +2,311   | +5,489      | +19,815        | +26,659   | +17,551    | +1,578      |                 | +4,570                 |
| 2021 H2     | +1,030   | +514        | +12,402        | +31,136   | +19,261    | -3,771      |                 | +3,289                 |
| 2022 H1     | +3,760   | +3,574      | +20,122        | -23,185   | +11,564    | +4,290      | +4,981          | +4,771                 |
| 2022 H2     | +1,775   | +8,885      | +21,032        | +10,640   | +8,770     | +10,585     | +24,711         | +3,735                 |
| 2023 H1     | +2,342   | +4,464      | +16,538        | +19,823   | +10,812    | +11,476     | +19,062         | +1,883                 |
| 2023 H2     | +133     | -1,425      | +18,088        | +19,187   | +26,147    | -13,607     | +18,230         | +1,986                 |
| 2024 H1     | +8,009   | +11,156     | +4,962         | +21,679   | +19,941    | +18,026     | +22,820         | +4,733                 |
| 2024 H2     | +5,888   | +6,265      | -19,542        | +228      | +9,070     | +4,448      | +14,487         | +1,014                 |
| 2025 H1     | +3,207   | +6,318      | +1,983         | -5,798    | +13,661    | +8,492      | +27,989         | +5,126                 |
| 2025 H2     | +2,044   | +7,159      | -9,239         | -8,209    | -2,797     | +12,834     | +16,249         | +3,722                 |
| 2026 H1     | +4,738   | +14,417     | -1,455         | -28,509   | -2,427     | +2,222      | +16,683         | +7,255                 |
| 2026 H2     | +3,408   |             |                |           |            |             |                 | +4,077                 |

What this table says: in the last four half-years on the table, the number of losing half-years per strategy was dip 60 0 of 4; expiry 48 0
of 3; month-end 17 2 of 3; night 4 3 of 3; night 27 2 of 3; weekly 45 0 of 3; stock fade 23 0 of 3; strangle 77 (beside) 0 of 4.

## Rolling 3-, 6- and 12-month profit, and the best and worst 6-month stretches

A rolling window is the last few months added up, recomputed every month as the window slides forward. Its luck-wobble here is the
strategy's monthly standard deviation times the square root of the window length: the size of swing luck alone gives a window that long.

One row is one strategy, Rs after cost, one lot (row 23: its the test capital book).

- last 3 / 6 / 12 months, Rs: the profit of the strategy's last 3, 6 and 12 months of data added up, with the luck-wobble of a window that
  long in brackets
- 6-month windows that made money: share of all 6-month stretches in the record whose total was above zero
- best / worst 6 months, Rs: the best and worst 6-month total in the record, with the months it covered

| strategy                                 | last 3 months, Rs        | last 6 months, Rs        | last 12 months, Rs        | 6-month windows that made money   | best 6 months, Rs             | worst 6 months, Rs            |
|:-----------------------------------------|:-------------------------|:-------------------------|:--------------------------|:----------------------------------|:------------------------------|:------------------------------|
| closing dip, NIFTY (row 60)              | +16,315 (wobble 5,989)   | +29,743 (wobble 8,470)   | +42,066 (wobble 11,978)   | 99%                               | +48,057 (2024-01 to 2024-06)  | -727 (2023-06 to 2023-11)     |
| expiry-day straddle at the open (row 48) | +90,498 (wobble 23,254)  | +100,562 (wobble 32,886) | +109,630 (wobble 46,507)  | 90%                               | +100,562 (2025-12 to 2026-05) | -32,719 (2023-05 to 2023-10)  |
| turn-of-month long (row 17)              | -57,066 (wobble 29,887)  | -24,839 (wobble 42,266)  | -73,683 (wobble 59,774)   | 79%                               | +164,813 (2020-10 to 2021-03) | -137,952 (2024-06 to 2024-11) |
| overnight long, every night (row 4)      | -196,551 (wobble 62,147) | -163,549 (wobble 87,889) | -186,836 (wobble 124,293) | 79%                               | +278,754 (2020-10 to 2021-03) | -180,123 (2025-10 to 2026-03) |
| overnight long, up at 15:15 (row 27)     | -105,224 (wobble 43,237) | -19,357 (wobble 61,146)  | -10,213 (wobble 86,474)   | 91%                               | +212,929 (2020-10 to 2021-03) | -133,060 (2019-12 to 2020-05) |
| weekly straddle, real prices (row 45)    | -3,764 (wobble 48,900)   | +22,733 (wobble 69,155)  | +145,172 (wobble 97,801)  | 72%                               | +142,660 (2022-09 to 2023-02) | -100,711 (2021-09 to 2022-02) |
| five-stock opening fade (row 23)         | +39,624 (wobble 26,922)  | +106,350 (wobble 38,073) | +217,214 (wobble 53,843)  | 100%                              | +167,936 (2025-01 to 2025-06) | +29,886 (2022-01 to 2022-06)  |
| Mon-Fri strangle (row 77), beside only   | +12,232 (wobble 9,548)   | +40,034 (wobble 13,503)  | +68,536 (wobble 19,096)   | 98%                               | +66,691 (2020-03 to 2020-08)  | -4,972 (2024-10 to 2025-03)   |

What this table says: 7 of 8 strategies have had at least one 6-month stretch that lost money, including the ones that made money over the
whole record, so a bad half-year on its own does not separate a strategy that has stopped working from an ordinary bad patch. The month-by-
month rolling figures are in results/75_monthly.csv.

## Is there a cycle? Autocorrelation and runs

Autocorrelation at lag k asks whether a good month tends to be followed, k months later, by another good one: +1 always, 0 not at all, -1
the reverse. On pure luck it lands within about +-2/sqrt(months) of zero 19 times in 20, so with 12 lags one or two can poke out by chance.
The Ljung-Box check scores all 12 lags at once and is the verdict here: 'cycle found' if luck would produce a pattern that strong less than
1 time in 20 (p below 0.05).

One row is one strategy's monthly profit series.

- band +-: how far from zero luck alone usually leaves an autocorrelation for this many months
- lag 1 ... lag 12: the autocorrelation between a month and the month 1 to 12 months later; * marks one outside the band
- lags outside band: how many of the 12 poke out (about 0.6 expected by chance)
- Ljung-Box p: the chance luck alone gives a pattern this strong across all 12 lags at once (0 to 1)
- verdict: 'cycle found' if that chance is below 0.05

| strategy                                 | band +-   | lag 1   | lag 2   | lag 3   | lag 4   | lag 5   | lag 6   | lag 7   | lag 8   | lag 9   | lag 10   | lag 11   | lag 12   | lags outside band   | Ljung-Box p   | verdict     |
|:-----------------------------------------|:----------|:--------|:--------|:--------|:--------|:--------|:--------|:--------|:--------|:--------|:---------|:---------|:---------|:--------------------|:--------------|:------------|
| closing dip, NIFTY (row 60)              | 0.23      | +0.14   | +0.14   | +0.22   | +0.01   | -0.08   | +0.03   | -0.11   | -0.12   | +0.12   | +0.04    | -0.15    | +0.03    | 0                   | 0.322         | no cycle    |
| expiry-day straddle at the open (row 48) | 0.21      | -0.10   | -0.05   | -0.10   | +0.04   | -0.09   | +0.07   | +0.02   | -0.04   | -0.05   | -0.03    | -0.04    | +0.01    | 0                   | 0.977         | no cycle    |
| turn-of-month long (row 17)              | 0.11      | +0.01   | +0.05   | +0.02   | +0.10   | +0.07   | +0.00   | +0.20*  | +0.11*  | +0.03   | +0.00    | +0.00    | +0.12*   | 3                   | 0.004         | cycle found |
| overnight long, every night (row 4)      | 0.17      | -0.15   | +0.16   | +0.06   | +0.01   | +0.03   | +0.03   | +0.12   | -0.03   | +0.01   | -0.05    | +0.04    | -0.10    | 0                   | 0.490         | no cycle    |
| overnight long, up at 15:15 (row 27)     | 0.17      | -0.12   | +0.11   | -0.03   | +0.01   | +0.11   | -0.02   | -0.00   | -0.08   | -0.09   | +0.05    | -0.00    | -0.17    | 0                   | 0.395         | no cycle    |
| weekly straddle, real prices (row 45)    | 0.21      | +0.08   | -0.29*  | -0.24*  | -0.05   | +0.18   | +0.08   | +0.04   | -0.12   | -0.19   | -0.01    | +0.19    | +0.20    | 2                   | 0.002         | cycle found |
| five-stock opening fade (row 23)         | 0.27      | +0.00   | -0.09   | +0.04   | -0.03   | -0.07   | -0.02   | -0.07   | -0.14   | -0.03   | -0.14    | +0.07    | -0.03    | 0                   | 0.981         | no cycle    |
| Mon-Fri strangle (row 77), beside only   | 0.21      | +0.13   | -0.17   | -0.01   | -0.11   | +0.01   | -0.11   | -0.03   | +0.00   | -0.14   | +0.04    | +0.23*   | +0.13    | 1                   | 0.154         | no cycle    |

What this table says: 2 of 8 strategies show a cycle on the all-lags-at-once check: turn-of-month long (row 17), weekly straddle, real
prices (row 45). With 8 strategies checked at 1 in 20, about 0.4 would be flagged by luck alone.

Worth noticing: in turn-of-month long (row 17), good months tend to be followed by good ones 7, 8, 12 months later. These links are small
(each explains under 4% of a month's swing), and the timing test below is what says whether they can be traded.

Worth noticing: in weekly straddle, real prices (row 45), good months tend to be followed by bad ones 2, 3 months later. These links are
small (each explains under 8% of a month's swing), and the timing test below is what says whether they can be traded.

A runs test counts streaks. A run is an unbroken stretch of good months (profit above zero) or of bad ones. If good months bunch together
there are fewer, longer runs than luck would give; if they alternate there are more.

One row is one strategy's monthly series.

- good / bad months: months with profit above zero / at or below zero (counts)
- runs seen: how many unbroken stretches of good or bad months the record has
- runs expected by luck: how many there would be on average if the same good and bad months came in random order
- p: the chance luck alone gives a count this far from the expected one (0 to 1)
- reading: what the count says, in words

| strategy                                 | good months   | bad months   | runs seen   | runs expected by luck   | p     | reading                    |
|:-----------------------------------------|:--------------|:-------------|:------------|:------------------------|:------|:---------------------------|
| closing dip, NIFTY (row 60)              | 62            | 15           | 22          | 25.2                    | 0.245 | as luck would arrange them |
| expiry-day straddle at the open (row 48) | 57            | 31           | 39          | 41.2                    | 0.612 | as luck would arrange them |
| turn-of-month long (row 17)              | 197           | 119          | 150         | 149.4                   | 0.940 | as luck would arrange them |
| overnight long, every night (row 4)      | 99            | 38           | 50          | 55.9                    | 0.205 | as luck would arrange them |
| overnight long, up at 15:15 (row 27)     | 102           | 35           | 54          | 53.1                    | 0.842 | as luck would arrange them |
| weekly straddle, real prices (row 45)    | 50            | 38           | 36          | 44.2                    | 0.074 | as luck would arrange them |
| five-stock opening fade (row 23)         | 47            | 6            | 11          | 11.6                    | 0.648 | as luck would arrange them |
| Mon-Fri strangle (row 77), beside only   | 79            | 13           | 23          | 23.3                    | 0.887 | as luck would arrange them |

What this table says: in 8 of 8 strategies good and bad months come in the order luck would give them.

## The test: picking L on the first half

One row is one strategy's first half of months, where L is chosen.

- first half: the months that choose L
- months scored: the months every L is scored on (from the 13th month, so all four L have a full look-back)
- Sharpe, L = 2 / 3 / 6 / 12: the Sharpe ratio of the timing rule with that look-back: average monthly profit divided by its standard
  deviation, a sat-out month counting as zero (no unit; higher is steadier)
- Sharpe, always on: the same for simply trading every month, for comparison; not one of the choices
- chosen L, months: the look-back with the highest Sharpe, frozen for the second half

| strategy                                 | first half         | months scored      | Sharpe, L = 2   | Sharpe, L = 3   | Sharpe, L = 6   | Sharpe, L = 12   | Sharpe, always on   | chosen L, months   |
|:-----------------------------------------|:-------------------|:-------------------|:----------------|:----------------|:----------------|:-----------------|:--------------------|:-------------------|
| closing dip, NIFTY (row 60)              | 2020-01 to 2023-02 | 2021-01 to 2023-02 | 0.599           | 0.707           | 0.707           | 0.707            | 0.707               | 6                  |
| expiry-day straddle at the open (row 48) | 2019-02 to 2022-09 | 2020-02 to 2022-09 | 0.219           | 0.275           | 0.454           | 0.454            | 0.454               | 6                  |
| turn-of-month long (row 17)              | 2000-02 to 2013-03 | 2001-02 to 2013-03 | 0.214           | 0.249           | 0.275           | 0.185            | 0.260               | 6                  |
| overnight long, every night (row 4)      | 2015-01 to 2020-08 | 2016-01 to 2020-08 | 0.260           | 0.206           | 0.223           | 0.296            | 0.329               | 12                 |
| overnight long, up at 15:15 (row 27)     | 2015-01 to 2020-08 | 2016-01 to 2020-08 | 0.406           | 0.125           | 0.173           | 0.139            | 0.225               | 2                  |
| weekly straddle, real prices (row 45)    | 2019-02 to 2022-09 | 2020-02 to 2022-09 | -0.130          | -0.151          | -0.105          | -0.087           | 0.028               | 12                 |
| five-stock opening fade (row 23)         | 2022-01 to 2024-02 | 2023-01 to 2024-02 | 1.854           | 1.854           | 1.854           | 1.854            | 1.854               | 2                  |
| Mon-Fri strangle (row 77), beside only   | 2019-02 to 2022-11 | 2020-02 to 2022-11 | 0.861           | 0.861           | 0.729           | 0.771            | 0.771               | 2                  |

What this table says: on its own first half, the best timing rule beat always-on's Sharpe in 3 of 8 strategies. That is in-sample: L was
picked on these very months, so the comparison flatters the rule.

## The test: the second half, the timing rule against always trading

One row is one strategy's second half of months, which the choice of L never saw.

- pooled in the gate: whether the strategy counts toward the pass mark; row 77 is not on row 75's list, so it is shown beside
- second half / months: the graded months, and how many
- chosen L: the look-back frozen from the first half, in months
- months traded: how many second-half months the rule said to trade
- always on, Rs a month: the average month if the strategy is traded every month, after cost, one lot
- timing rule, Rs a month: the average month under the rule; a skipped month counts as zero
- difference, Rs a month: timing rule minus always on; above zero means the rule helped
- luck-wobble, Rs: how far that difference could move by luck, from re-drawing the strategy's months 10,000 times
- difference in wobbles: the difference divided by its luck-wobble; above +2 would be hard to get by chance

| strategy                                 | pooled in the gate   | second half        | months   | chosen L   | months traded   | always on, Rs a month   | timing rule, Rs a month   | difference, Rs a month   | luck-wobble, Rs   | difference in wobbles   |
|:-----------------------------------------|:---------------------|:-------------------|:---------|:-----------|:----------------|:------------------------|:--------------------------|:-------------------------|:------------------|:------------------------|
| closing dip, NIFTY (row 60)              | yes                  | 2023-03 to 2026-07 | 39       | 6          | 38 of 39        | +3,730                  | +3,611                    | -119                     | 118               | -1.01                   |
| expiry-day straddle at the open (row 48) | yes                  | 2022-10 to 2026-05 | 44       | 6          | 39 of 44        | +6,618                  | +6,142                    | -476                     | 546               | -0.87                   |
| turn-of-month long (row 17)              | yes                  | 2013-04 to 2026-05 | 158      | 6          | 118 of 158      | +4,176                  | +3,929                    | -247                     | 878               | -0.28                   |
| overnight long, every night (row 4)      | yes                  | 2020-09 to 2026-05 | 69       | 12         | 55 of 69        | +8,526                  | +6,987                    | -1,539                   | 1,833             | -0.84                   |
| overnight long, up at 15:15 (row 27)     | yes                  | 2020-09 to 2026-05 | 69       | 2          | 57 of 69        | +13,509                 | +8,385                    | -5,123                   | 2,009             | -2.55                   |
| weekly straddle, real prices (row 45)    | yes                  | 2022-10 to 2026-05 | 44       | 12         | 41 of 44        | +6,847                  | +3,683                    | -3,165                   | 1,942             | -1.63                   |
| five-stock opening fade (row 23)         | yes                  | 2024-03 to 2026-05 | 27       | 2          | 26 of 27        | +19,548                 | +18,699                   | -849                     | 824               | -1.03                   |
| Mon-Fri strangle (row 77), beside only   | no (beside)          | 2022-12 to 2026-09 | 46       | 2          | 39 of 46        | +3,546                  | +2,804                    | -742                     | 451               | -1.65                   |

What this table says: the rule beat always-on in 0 of 7 pooled strategies' second halves, none by more than 2 luck-wobbles. It did worse by
more than 2 luck-wobbles in overnight long, up at 15:15 (row 27).

Worth noticing: in closing dip, NIFTY (row 60), expiry-day straddle at the open (row 48), five-stock opening fade (row 23) the chosen look-
back never sat out a first-half month, so on the first half it was the same as always trading; it was picked because the shorter look-backs
did worse.

## The gate

The gate asked whether, pooled over the 7 strategies' second halves, the timing rule's monthly profit beat always trading by more than 2
luck-wobbles. Over 450 strategy-months it did worse than always trading by Rs 1,526 a strategy-month, with a luck-wobble of Rs 645, so it is
-2.36 wobbles from zero and fails.

The pool adds rupees, so the trades with the largest rupee swings carry the most weight: the futures trades (rows 17, 4 and 27, a whole
futures lot) and the expiry-day straddle. Row 17 also has the most months. Rows 4 and 27 are mostly the same nights, entered at 15:29 and at
15:15, so the overnight long has two seats in the pool; the bootstrap keeps their months together, so this does not shrink the luck-wobble.
Three checks, not graded, look at the weighting, at streaks and at your own 6-month suggestion:

One row is one ungraded variation of the pooled figure.

- difference: timing rule minus always on, averaged over strategy-months
- luck-wobble: its bootstrap luck-wobble
- in wobbles: the difference divided by the wobble

| version (not graded)                                                             | difference    | luck-wobble   | in wobbles   |
|:---------------------------------------------------------------------------------|:--------------|:--------------|:-------------|
| each strategy in units of its own first-half monthly swing, so all count equally | -0.074 swings | 0.040         | -1.84        |
| re-drawing 6 consecutive months at a time, so streaks stay together              | Rs -1,526     | Rs 501        | -3.04        |
| L fixed at 6 months for every strategy (your suggestion)                         | Rs -583       | Rs 648        | -0.90        |

What this table says: none of the variations is 2 luck-wobbles better than always trading either.

## L fixed at 6 months, per strategy (not graded)

One row is one strategy's second half, with the look-back fixed at 6 months instead of chosen.

- months / months traded: graded months, and how many of them the 6-month rule said to trade
- always on / timing rule, Rs a month: the average month each way, after cost, one lot
- difference, Rs a month: timing minus always on
- luck-wobble, Rs: how far that difference could move by luck

| strategy                                 | months   | months traded   | always on, Rs a month   | timing rule, Rs a month   | difference, Rs a month   | luck-wobble, Rs   |
|:-----------------------------------------|:---------|:----------------|:------------------------|:--------------------------|:-------------------------|:------------------|
| closing dip, NIFTY (row 60)              | 39       | 38 of 39        | +3,730                  | +3,611                    | -119                     | 118               |
| expiry-day straddle at the open (row 48) | 44       | 39 of 44        | +6,618                  | +6,142                    | -476                     | 546               |
| turn-of-month long (row 17)              | 158      | 118 of 158      | +4,176                  | +3,929                    | -247                     | 878               |
| overnight long, every night (row 4)      | 69       | 47 of 69        | +8,526                  | +8,903                    | +377                     | 2,386             |
| overnight long, up at 15:15 (row 27)     | 69       | 64 of 69        | +13,509                 | +12,523                   | -986                     | 1,490             |
| weekly straddle, real prices (row 45)    | 44       | 36 of 44        | +6,847                  | +3,308                    | -3,539                   | 2,640             |
| five-stock opening fade (row 23)         | 27       | 27 of 27        | +19,548                 | +19,548                   | +0                       | 0                 |
| Mon-Fri strangle (row 77), beside only   | 46       | 45 of 46        | +3,546                  | +3,285                    | -261                     | 257               |

What this table says: with your 6-month look-back the rule beat always-on in 1 of 8 strategies (overnight long, every night (row 4)), none
of them by more than 2 luck-wobbles.

## Strategies on row 75's list that are not in this run

- the closing dip on BANKNIFTY (row 64): its per-day results exist only inside a several-minute, all-processor rebuild from the one-minute
BANKNIFTY option chains, with no saved per-day file on disk; this run was set to skip such rebuilds unless already available.

- the closing dip on SENSEX (row 70): the same: a one-minute SENSEX option rebuild with no saved per-day file on disk.

- the expiry-day straddle at 09:16 (row 57): the same: a one-minute NIFTY option rebuild with no saved per-day file on disk.

- the 15:00 put (row 56): the same: a one-minute NIFTY option rebuild with no saved per-day file on disk.

- the 160-stock open-fade basket (row 63): its graded forward record is only 2026-05-18 to 2026-09-25, about four months, which cannot be
split into a first half that chooses L and a second half that grades it.

## The three things to take away

1. No: on months the rule never saw, sitting out after a losing stretch did not beat simply trading every month, pooled over 7 strategies
(-2.36 luck-wobbles; the pass mark was +2).

2. Cycles: 2 of 8 strategies show a repeating pattern in their monthly profit on the all-lags check. Every strategy has had losing 6-month
stretches inside a profitable record.

3. Use the year and half-year tables to see when each strategy made its money, but do not switch a strategy off only because its last few
months were bad: on this evidence that does not predict the next month.
