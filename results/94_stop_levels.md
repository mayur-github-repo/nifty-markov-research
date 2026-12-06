Is a stop working after cost? NO. None of the 6 stop levels beat no stop on profit a year per rupee of worst run on daily marks in both
2019-2023 and 2024 on. With no stop T1 earns Rs +953 a week a lot, worst run on daily marks Rs 44,865; every level earned less a week. 1x
premium and Rs 2,500 scored higher in 2019-2023 (2.13 and 1.80 against 1.02) but lower from 2024 (0.98 and 0.98 against 1.55).

# Row 94 - does any stop level make T1 (row 77) better for the risk taken?

Terms are explained in plain words in GLOSSARY.md; new ones are explained where they first appear. Every rupee figure is after the discount broker's
charges and row 77's half-spread of Rs 0.05 a unit on every order, through row 77's own cost function, per lot of 65 units. This row is a
measurement with a bar. It is not new evidence that the strangle has an edge: every week in it was already read by rows 77, 79 and 87.

What was tested. T1 (row 77) sells a NIFTY strangle at the close of each week's first trading day: a put about 1.5 'moves' below the index
and a call 1.5 moves above it, on next week's contract, one lot of 65. It buys both back at the close of the week's last trading day. It has
no stop. This row adds one stop at a time. Each is checked at every close from Tuesday to the day before exit (usually Thursday). If the
position's loss at that close reaches the level, both legs are bought back there and the week is over. Three levels are set by the premium
collected: a loss of 1, 2 or 3 times it. Three are set by capital: a loss of Rs 2,500, 5,000 or 7,500 a lot, which is 1%, 2% or 3% of Rs 10
lakh at 4 lots. A level 'helps' only if it earns more profit a year per rupee of its worst run, measured at every daily close, than no stop,
in both 2019-2023 and 2024 on.

What happened. Depending on the level, the stop fired in 3 to 28 of 385 weeks (1x premium 28, 2x premium 6, 3x premium 3, Rs 2,500 21, Rs
5,000 8, Rs 7,500 4). Across the six levels, 16 of 70 stops ended better than holding to the week's last close. Every level earned less a
week than no stop (Rs +953): 1x premium Rs +818, 2x premium Rs +775, 3x premium Rs +866, Rs 2,500 Rs +728, Rs 5,000 Rs +695, Rs 7,500 Rs
+762. No level cleared the bar. The stops' biggest gain was the week of 2020-03-09: 1x premium and Rs 2,500 bought back at Rs -3,891 against
Rs -23,981 held to the last close (the week's worst mid-week mark was Rs -34,064). Their biggest cost was the week of 2024-06-03: 1x
premium, 2x premium, Rs 2,500, Rs 5,000 and Rs 7,500 bought back at Rs -29,298 against Rs +10,961 held.

## The bar, level by level

One row is one stop level. Each pair of columns gives that level's profit a year per rupee of worst run on daily marks, and no stop's, in
one half; 'helps' is yes only if the level is higher in both halves.

| level                          |   2019-2023, level |   2019-2023, no stop |   2024 on, level |   2024 on, no stop | helps   |
|:-------------------------------|-------------------:|---------------------:|-----------------:|-------------------:|:--------|
| 1x premium (1:1)               |               2.13 |                 1.02 |             0.98 |               1.55 | no      |
| 2x premium (row 87's level)    |               0.79 |                 1.02 |             1.07 |               1.55 | no      |
| 3x premium (1:3)               |               0.79 |                 1.02 |             1.45 |               1.55 | no      |
| 1% of capital (Rs 2,500 a lot) |               1.80 |                 1.02 |             0.98 |               1.55 | no      |
| 2% of capital (Rs 5,000 a lot) |               0.71 |                 1.02 |             0.94 |               1.55 | no      |
| 3% of capital (Rs 7,500 a lot) |               0.79 |                 1.02 |             1.01 |               1.55 | no      |

What this table says: no level clears the bar. In 2019-2023, 2 levels scored higher than no stop (1x premium and Rs 2,500); from 2024, no
level did.

## The row, as registered (printed as written)

```
| 94 | DOES ANY STOP LEVEL MAKE T1 (ROW 77) BETTER FOR THE RISK TAKEN? Six stop levels, tested one at a time (registered
2026-11-07 at the owner's request, "Yes, register 94", in the words of the draft shown to the owner on 2026-11-03,
before any figure for a stop level other than row 87's 2× was computed. What it measures: whether any stop level makes
T1 better for the risk taken. It uses weeks that rows 77, 79 and 87 already studied, so it's a risk-design check, not
new evidence that the trade works. Known beforehand: row 77's weekly results (results/77_trades_always.csv); row 79's
daily marks, its ten worst mid-week marks and the weeks marked below Rs -5,000 / -10,000 / -20,000 / -30,000 a lot (8 /
3 / 2 / 1); row 87's 2× stop in full (6 stops, the six weeks and their marks, Rs +807 / +716 a week); the forward
ledgers' weeks of 19 and 26 Oct 2026; and the main chat's early look at the forward week of 2 Nov 2026, Rs -50,420.73 a
lot at Friday's close after a +6.78% rise, which is outside this row's data) | The trade: row 77 unchanged (every week,
1.5 moves, one lot of 65), with its position valued at every daily close, built the same way as row 87. Stop levels,
tested one at a time. Each is checked at the daily closes from Tuesday to the day before exit. If hit, both legs are
bought back at that close. By premium: a loss of 1× the premium collected (1:1), 2× (row 87's level, repeated as a
check), or 3× (1:3). By capital, at 4 lots on the test capital: a loss of 1%, 2% or 3% of capital, which is Rs 2,500, 5,000 or
7,500 a lot. Known limits: stops are checked only at daily closes. A real stop can fire during the day at a worse price,
and this data has no intraday prices for these weeks. | as rows 79 and 87 (NSE's daily option panel 2019-02 to 2026-09,
India VIX, NIFTY): data/options/nifty_daily_panel.csv.gz, marked through 79_short_vol_book.py's comp_b() as
87_crash_plan.py does | 2019–2023 and 2024 on (a week by its start, as rows 79 and 87), plus by year and since 2024 |
with row 77's cost on every buyback (row 77's cost(), as rows 79 and 87) | Pass mark: a level "helps" only if its profit
per rupee of worst run beats no stop in both 2019–2023 and 2024 on, the same bar as row 87. With 6 levels tried, one
could pass by luck, so a level that helps only becomes a candidate to check on future weeks. Reported for each level,
and for no stop: profit a week; weeks stopped, and how many of those stops ended better than holding; worst week, and
worst losing run on daily marks; profit a year per rupee of worst run; each for 2019–2023 and 2024 on, plus by year and
since 2024. Also reported, as told to the owner on 2026-11-03: the two the test capital sizes (risk-managed and all-in) for
each level. | not run | REGISTERED (2026-11-07), running |
```

## How the row was read, fixed before the first run

The row leaves 10 points open. Each was settled in the script before any result was computed:

1. Which closes a stop watches. 'From Tuesday to the day before exit' is read as row 87 read it: every daily close after the entry close and
before the exit close. When Monday is a holiday the entry is Tuesday's close and the stops watch from Wednesday. A stopped week books its
mark at the stop close and stays out of the market until the next week's entry, so its running result stays flat after the stop.

2. When a level is hit. At the first such close where the position's running result after cost (what buying both legs back at that close
would book, after row 77's cost()) is at or below the level, as row 87. By premium: minus 1, 2 or 3 times the premium collected for both
legs at the entry close; 2 times is row 87's trigger exactly. By capital: minus Rs 2,500, 5,000 or 7,500 a lot, which is 1%, 2% or 3% of Rs
The test capital over 4 lots, the same rupees every week whatever the premium. The 4 lots only set these rupees; each level's own the test capital sizes
are reported apart.

3. How a close is priced, as row 79: each leg at that day's NSE close if it traded, else NSE's settlement price, else row 77's formula
(Black-Scholes at India VIX x 1.25, at least intrinsic value). A stop buys back at that close's mark, so row 77's cost() is charged on every
buyback.

4. The halves and the years. A week belongs to '2024 on' (since 2024) if it starts on or after 1 January 2024, as rows 79 and 87 split it.
'By year' also goes by the week's start.

5. Profit a year per rupee of worst run is row 87's measure: a span's total divided by its length in years (from its first entry to its last
exit), divided by its worst run on daily marks, the largest fall of the running total measured at every daily close. Higher is better.

6. 'Helps' means strictly higher than no stop in both halves. A level that never fires in a half scores the same as no stop there, so it
cannot help.

7. A stop 'ended better than holding' when what it booked at the stop close is more than row 77 booked at the week's last close.

8. Checks before anything new. Row 77's 385 weeks are rebuilt through comp_b() to the paisa. No stop must give row 79's worst run on daily
marks (44,865), worst week (-23,981) and worst mid-week mark (-34,064). The 2x level must equal row 87's stop week by week
(results/87_weeks.csv) and day by day (results/87_daily_marks.csv), and give its published figures: 6 stops, 1 better than holding, Rs +807
/ +716 a week, worst run 51,595 / 34,135, 0.79 / 1.07 a year per rupee of worst run, and its the test capital sizes. If any check fails, the
script stops.

9. The two the test capital sizes, as row 87: 'risk-managed' is the most whole lots whose worst run on daily marks over 2019-2026 stays within 20%
of the test capital, and never more than margin allows; 'all-in' is the most the margin allows. Margin is an assumption, not the exchange's SPAN:
11% of the contract value at the last week's index. A stop does not lower margin. Both sizes are set on the whole record, in-sample.

10. Weeks outside the data. The panel ends in September 2026, so the forward weeks from 19 October 2026 are not in this row. What a stop
would have done in them needs its own registered row.

Nothing was amended at review.

## Step zero: rows 77, 79 and 87 rebuilt to the paisa

One row is one check. 'result' is what this script got; 'same' must be yes before anything new is shown.

| check                                                                                                         | result                                                                                                                                                                                                                                                                                                                                         | same   |
|:--------------------------------------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-------|
| row 77 'always trade' 1.5 sigma through comp_b(); published 385 weeks, Rs +953 a lot of 65                    | 385 weeks, Rs +953; largest gap on any week Rs 0.0000                                                                                                                                                                                                                                                                                          | yes    |
| no stop and the 2x level against row 87's saved weeks (results/87_weeks.csv)                                  | 385 of 385 weeks; largest gaps Rs 0.0050 and Rs 0.0050 (the file keeps 2 decimals); stop closes the same                                                                                                                                                                                                                                       | yes    |
| no stop and the 2x level against row 87's saved daily marks (results/87_daily_marks.csv)                      | 1,837 of 1,837 day-marks; largest gaps Rs 0.0050 and Rs 0.0050                                                                                                                                                                                                                                                                                 | yes    |
| row 79's published marks: worst run on daily marks 44,865, worst week -23,981, worst mark -34,064             | 44,865; -23,981; -34,064                                                                                                                                                                                                                                                                                                                       | yes    |
| row 87's published figures (weeks / Rs a week / worst run / per rupee / stops) and 1 stop better than holding | 2019-2023 no stop: 247 / +905 / 44,865 / 1.02 / -; 2019-2023 2x premium: 247 / +807 / 51,595 / 0.79 / 2; 2024 on no stop: 138 / +1,039 / 34,113 / 1.55 / -; 2024 on 2x premium: 138 / +716 / 34,135 / 1.07 / 4; 2019-2026 no stop: 385 / +953 / 44,865 / 1.07 / -; 2019-2026 2x premium: 385 / +775 / 51,595 / 0.76 / 6; better than holding 1 | yes    |
| row 87's the test capital sizes (risk-managed lots / Rs a week / worst run / all-in lots / Rs a week / worst run %) | no stop: 4 / +3,813 / 179,459 / 5 / +4,766 / 22%; 2x premium: 3 / +2,324 / 154,785 / 5 / +3,873 / 26%                                                                                                                                                                                                                                          | yes    |

What this table says: row 77 is rebuilt exactly as published, and the 2x level reproduces row 87's stop on every week, every day and every
published figure, so the other five levels are built the same way.

## All 385 weeks, 2019-2026

One row is no stop or one stop level, on the 385 weeks of the whole record. 'Rs a week' is the average result per lot after cost. 't' is the
luck-wobble (t-stat): the average divided by how much luck alone moves it; above 2 is rarely luck. 'won' is the share of weeks that made
money. 'worst week' is the worst single week as booked. 'worst run on daily marks' is the largest fall of the running total, measured at
every daily close. 'profit a year per rupee of worst run' is the bar: higher is better. 'weeks stopped' counts weeks the level fired; 'stops
better than holding' counts those that booked more than holding to the last close.

| plan                           |   weeks |   Rs a week |    t | won   |   worst week, Rs |   worst run on daily marks, Rs |   profit a year, Rs |   profit a year per rupee of worst run | weeks stopped   | stops better than holding   |
|:-------------------------------|--------:|------------:|-----:|:------|-----------------:|-------------------------------:|--------------------:|---------------------------------------:|:----------------|:----------------------------|
| no stop                        |     385 |        +953 | 6.20 | 83%   |          -23,981 |                         44,865 |             +48,161 |                                   1.07 | -               | -                           |
| 1x premium (1:1)               |     385 |        +818 | 5.03 | 81%   |          -29,298 |                         34,725 |             +41,356 |                                   1.19 | 28              | 9                           |
| 2x premium (row 87's level)    |     385 |        +775 | 4.11 | 83%   |          -34,064 |                         51,595 |             +39,141 |                                   0.76 | 6               | 1                           |
| 3x premium (1:3)               |     385 |        +866 | 4.94 | 83%   |          -34,064 |                         51,595 |             +43,767 |                                   0.85 | 3               | 0                           |
| 1% of capital (Rs 2,500 a lot) |     385 |        +728 | 4.48 | 81%   |          -29,298 |                         34,135 |             +36,769 |                                   1.08 | 21              | 5                           |
| 2% of capital (Rs 5,000 a lot) |     385 |        +695 | 3.69 | 82%   |          -34,064 |                         51,799 |             +35,105 |                                   0.68 | 8               | 1                           |
| 3% of capital (Rs 7,500 a lot) |     385 |        +762 | 4.00 | 83%   |          -34,064 |                         51,595 |             +38,483 |                                   0.75 | 4               | 0                           |

What this table says: every level earned less a week than no stop (Rs +953). 2 levels had a smaller worst run on daily marks than no stop's
Rs 44,865 (1x premium Rs 34,725, Rs 2,500 Rs 34,135). No level had a smaller worst week than no stop's Rs -23,981. Per rupee of worst run,
no stop scored 1.07; the levels scored 1.19 (1x premium), 0.76 (2x premium), 0.85 (3x premium), 1.08 (Rs 2,500), 0.68 (Rs 5,000), 0.75 (Rs
7,500).

## 2019-2023

One row is no stop or one stop level, on the 247 weeks of 2019-2023. Columns as in the table for all weeks.

| plan                           |   weeks |   Rs a week |    t | won   |   worst week, Rs |   worst run on daily marks, Rs |   profit a year, Rs |   profit a year per rupee of worst run | weeks stopped   | stops better than holding   |
|:-------------------------------|--------:|------------:|-----:|:------|-----------------:|-------------------------------:|--------------------:|---------------------------------------:|:----------------|:----------------------------|
| no stop                        |     247 |        +905 | 4.50 | 83%   |          -23,981 |                         44,865 |             +45,836 |                                   1.02 | -               | -                           |
| 1x premium (1:1)               |     247 |        +901 | 4.73 | 82%   |          -18,888 |                         21,422 |             +45,627 |                                   2.13 | 16              | 7                           |
| 2x premium (row 87's level)    |     247 |        +807 | 3.40 | 83%   |          -34,064 |                         51,595 |             +40,867 |                                   0.79 | 2               | 0                           |
| 3x premium (1:3)               |     247 |        +807 | 3.40 | 83%   |          -34,064 |                         51,595 |             +40,867 |                                   0.79 | 2               | 0                           |
| 1% of capital (Rs 2,500 a lot) |     247 |        +767 | 4.07 | 81%   |          -18,888 |                         21,626 |             +38,838 |                                   1.80 | 11              | 3                           |
| 2% of capital (Rs 5,000 a lot) |     247 |        +729 | 3.11 | 83%   |          -34,064 |                         51,799 |             +36,903 |                                   0.71 | 3               | 0                           |
| 3% of capital (Rs 7,500 a lot) |     247 |        +807 | 3.40 | 83%   |          -34,064 |                         51,595 |             +40,867 |                                   0.79 | 2               | 0                           |

What this table says: every level earned less a week than no stop (Rs +905). 2 levels had a smaller worst run on daily marks than no stop's
Rs 44,865 (1x premium Rs 21,422, Rs 2,500 Rs 21,626). 2 levels had a smaller worst week than no stop's Rs -23,981 (1x premium Rs -18,888, Rs
2,500 Rs -18,888). Per rupee of worst run, no stop scored 1.02; the levels scored 2.13 (1x premium), 0.79 (2x premium), 0.79 (3x premium),
1.80 (Rs 2,500), 0.71 (Rs 5,000), 0.79 (Rs 7,500).

## Since 2024 (2024 on)

One row is no stop or one stop level, on the 138 weeks of 2024 on. Columns as in the table for all weeks.

| plan                           |   weeks |   Rs a week |    t | won   |   worst week, Rs |   worst run on daily marks, Rs |   profit a year, Rs |   profit a year per rupee of worst run | weeks stopped   | stops better than holding   |
|:-------------------------------|--------:|------------:|-----:|:------|-----------------:|-------------------------------:|--------------------:|---------------------------------------:|:----------------|:----------------------------|
| no stop                        |     138 |      +1,039 | 4.45 | 83%   |          -15,285 |                         34,113 |             +52,827 |                                   1.55 | -               | -                           |
| 1x premium (1:1)               |     138 |        +670 | 2.23 | 80%   |          -29,298 |                         34,725 |             +34,092 |                                   0.98 | 12              | 2                           |
| 2x premium (row 87's level)    |     138 |        +716 | 2.30 | 81%   |          -29,298 |                         34,135 |             +36,433 |                                   1.07 | 4               | 1                           |
| 3x premium (1:3)               |     138 |        +972 | 3.98 | 82%   |          -15,285 |                         34,113 |             +49,424 |                                   1.45 | 1               | 0                           |
| 1% of capital (Rs 2,500 a lot) |     138 |        +657 | 2.17 | 80%   |          -29,298 |                         34,135 |             +33,421 |                                   0.98 | 10              | 2                           |
| 2% of capital (Rs 5,000 a lot) |     138 |        +634 | 1.99 | 80%   |          -29,298 |                         34,135 |             +32,226 |                                   0.94 | 5               | 1                           |
| 3% of capital (Rs 7,500 a lot) |     138 |        +680 | 2.13 | 81%   |          -29,298 |                         34,135 |             +34,585 |                                   1.01 | 2               | 0                           |

What this table says: every level earned less a week than no stop (Rs +1,039). No level had a smaller worst run on daily marks than no
stop's Rs 34,113. No level had a smaller worst week than no stop's Rs -15,285. Per rupee of worst run, no stop scored 1.55; the levels
scored 0.98 (1x premium), 1.07 (2x premium), 1.45 (3x premium), 0.98 (Rs 2,500), 0.94 (Rs 5,000), 1.01 (Rs 7,500).

## What the stops did

One row is one stop level, on all weeks. 'booked at the stops' adds up what each stopped week booked at its stop close; 'held to the last
close' adds up what row 77 booked in the same weeks; 'the stops' effect' is the difference. 'stops on a formula-priced close' counts stops
where at least one leg had no NSE price that day and was valued by row 77's formula, the least reliable kind of mark.

| level                          |   weeks stopped |   better than holding |   worse than holding |   booked at the stops, Rs |   held to the last close, Rs |   the stops' effect, Rs |   stops on a formula-priced close |
|:-------------------------------|----------------:|----------------------:|---------------------:|--------------------------:|-----------------------------:|------------------------:|----------------------------------:|
| 1x premium (1:1)               |              28 |                     9 |                   19 |                  -123,976 |                      -72,125 |                 -51,851 |                                 5 |
| 2x premium (row 87's level)    |               6 |                     1 |                    5 |                  -100,175 |                      -31,451 |                 -68,724 |                                 3 |
| 3x premium (1:3)               |               3 |                     0 |                    3 |                   -61,767 |                      -28,289 |                 -33,479 |                                 2 |
| 1% of capital (Rs 2,500 a lot) |              21 |                     5 |                   16 |                  -128,993 |                      -42,196 |                 -86,797 |                                 8 |
| 2% of capital (Rs 5,000 a lot) |               8 |                     1 |                    7 |                  -115,792 |                      -16,312 |                 -99,480 |                                 4 |
| 3% of capital (Rs 7,500 a lot) |               4 |                     0 |                    4 |                   -91,066 |                      -17,328 |                 -73,738 |                                 3 |

What this table says: in 6 of the 6 levels the stops booked less in all than holding on to the week's last close would have; the stops'
effect ran from Rs -99,480 to Rs -33,479 a lot over the whole record. Across the six levels, 54 of the 70 stops ended worse than holding.

## Every week a stop fired

One row is one week in which at least one level fired (33 weeks). 'premium' is what the strangle collected; 'NIFTY by the last close' is the
index move from the entry close to the week's last close; 'worst mid-week mark' is the lowest daily-close valuation before the exit day; 'no
stop' is what row 77 booked. Each level's column is what it booked, or '-' if it did not fire that week.

| week of    |   premium, Rs |   NIFTY by the last close, % |   worst mid-week mark, Rs |   no stop, Rs | 1x premium   | 2x premium   | 3x premium   | Rs 2,500   | Rs 5,000   | Rs 7,500   |
|:-----------|--------------:|-----------------------------:|--------------------------:|--------------:|:-------------|:-------------|:-------------|:-----------|:-----------|:-----------|
| 2019-02-25 |         1,027 |                         -0.2 |                    -1,358 |          +495 | -1,358       | -            | -            | -          | -          | -          |
| 2019-05-06 |           458 |                         -2.8 |                      -768 |          -687 | -768         | -            | -            | -          | -          | -          |
| 2019-07-29 |         1,138 |                         -1.7 |                    -1,320 |        -1,661 | -1,320       | -            | -            | -          | -          | -          |
| 2019-08-19 |         1,667 |                         -2.0 |                    -1,802 |          -336 | -1,802       | -            | -            | -          | -          | -          |
| 2019-09-16 |         1,300 |                         +2.5 |                    -1,866 |        -2,308 | -1,317       | -            | -            | -          | -          | -          |
| 2020-03-09 |         2,424 |                         -4.7 |                   -34,064 |       -23,981 | -3,891       | -34,064      | -34,064      | -3,891     | -34,064    | -34,064    |
| 2020-03-16 |        35,422 |                         -4.9 |                    -6,730 |       +12,610 | -            | -            | -            | -6,730     | -6,730     | -          |
| 2020-04-20 |         5,814 |                         -1.2 |                    -3,500 |        +3,160 | -            | -            | -            | -3,500     | -          | -          |
| 2020-05-11 |         3,588 |                         -1.1 |                    -2,538 |          +433 | -            | -            | -            | -2,538     | -          | -          |
| 2020-07-13 |         1,164 |                         +0.9 |                    -1,850 |          +592 | -1,850       | -            | -            | -          | -          | -          |
| 2020-09-21 |         2,330 |                         -1.8 |                    -2,751 |          +950 | -2,751       | -            | -            | -2,751     | -          | -          |
| 2021-08-02 |         1,459 |                         +2.2 |                    -2,341 |          -546 | -1,522       | -            | -            | -          | -          | -          |
| 2022-01-17 |         1,609 |                         -3.8 |                    -2,771 |        -6,234 | -2,771       | -            | -            | -2,771     | -          | -          |
| 2022-02-21 |         3,575 |                         -3.2 |                   -18,888 |        -4,727 | -18,888      | -18,888      | -18,888      | -18,888    | -18,888    | -18,888    |
| 2022-03-14 |         4,768 |                         +2.5 |                    -3,154 |        +3,727 | -            | -            | -            | -3,154     | -          | -          |
| 2022-05-02 |         2,824 |                         -3.9 |                    -3,544 |        -4,931 | -3,544       | -            | -            | -3,544     | -          | -          |
| 2022-05-09 |         3,364 |                         -3.2 |                    -2,684 |        -1,216 | -            | -            | -            | -2,684     | -          | -          |
| 2023-09-18 |         1,466 |                         -2.3 |                    -1,740 |        -1,941 | -1,740       | -            | -            | -          | -          | -          |
| 2023-10-23 |         2,694 |                         -1.2 |                    -2,952 |          +950 | -2,952       | -            | -            | -2,952     | -          | -          |
| 2023-11-13 |           822 |                         +1.5 |                    -1,163 |          -909 | -1,163       | -            | -            | -          | -          | -          |
| 2023-11-28 |         1,131 |                         +1.9 |                    -1,589 |        -2,802 | -1,459       | -            | -            | -          | -          | -          |
| 2024-01-15 |         2,831 |                         -2.4 |                    -4,965 |          -446 | -4,965       | -            | -            | -4,965     | -          | -          |
| 2024-05-06 |         1,391 |                         -1.7 |                    -1,398 |           -49 | -1,398       | -            | -            | -          | -          | -          |
| 2024-06-03 |        12,249 |                         +0.1 |                   -29,298 |       +10,961 | -29,298      | -29,298      | -            | -29,298    | -29,298    | -29,298    |
| 2024-11-11 |         1,514 |                         -2.5 |                    -3,606 |        -2,510 | -3,606       | -3,606       | -            | -3,606     | -          | -          |
| 2024-12-16 |         3,221 |                         -4.4 |                    -4,612 |       -15,285 | -4,612       | -            | -            | -4,612     | -          | -          |
| 2025-03-17 |         1,869 |                         +3.7 |                    -5,503 |       -11,612 | -2,115       | -5,503       | -            | -5,503     | -5,503     | -          |
| 2025-05-05 |         3,126 |                         -1.9 |                    -3,623 |        -3,236 | -3,623       | -            | -            | -3,623     | -          | -          |
| 2025-08-25 |         1,115 |                         -2.2 |                    -1,280 |        -1,063 | -1,280       | -            | -            | -          | -          | -          |
| 2026-01-19 |         1,849 |                         -2.1 |                    -2,674 |        -1,246 | -2,674       | -            | -            | -2,674     | -          | -          |
| 2026-02-02 |         3,565 |                         +2.4 |                    -6,781 |          +544 | -6,781       | -            | -            | -6,781     | -6,781     | -          |
| 2026-03-02 |         5,106 |                         -1.7 |                    -5,712 |          -526 | -5,712       | -            | -            | -5,712     | -5,712     | -          |
| 2026-07-06 |         1,440 |                         -0.9 |                    -8,815 |          +419 | -8,815       | -8,815       | -8,815       | -8,815     | -8,815     | -8,815     |

What this table says: in 11 of these 33 weeks the strangle still ended the week with a profit when held to the last close, so every stop
that fired in them turned a winning week into a loss. A stop booked more than holding only in weeks whose loss kept growing after the stop
close. The stops' biggest gain was the week of 2020-03-09: 1x premium and Rs 2,500 bought back at Rs -3,891 against Rs -23,981 held to the
last close (the week's worst mid-week mark was Rs -34,064). Their biggest cost was the week of 2024-06-03: 1x premium, 2x premium, Rs 2,500,
Rs 5,000 and Rs 7,500 bought back at Rs -29,298 against Rs +10,961 held.

## By year

One row is one calendar year, by the week's start (2019 starts in February and 2026 ends in September). Each column is no stop or one stop
level. First, the average result a week, rupees per lot after cost.

|   year |   no stop |   1x premium |   2x premium |   3x premium |   Rs 2,500 |   Rs 5,000 |   Rs 7,500 |
|-------:|----------:|-------------:|-------------:|-------------:|-----------:|-----------:|-----------:|
|   2019 |      +622 |         +578 |         +622 |         +622 |       +622 |       +622 |       +622 |
|   2020 |    +1,459 |       +1,733 |       +1,262 |       +1,262 |     +1,213 |       +882 |     +1,262 |
|   2021 |      +952 |         +932 |         +952 |         +952 |       +952 |       +952 |       +952 |
|   2022 |    +1,021 |         +835 |         +738 |         +738 |       +668 |       +738 |       +738 |
|   2023 |      +455 |         +404 |         +455 |         +455 |       +379 |       +455 |       +455 |
|   2024 |      +722 |          -24 |         -122 |         +722 |         +3 |       -100 |       -100 |
|   2025 |    +1,029 |       +1,203 |       +1,149 |       +1,029 |     +1,141 |     +1,149 |     +1,029 |
|   2026 |    +1,460 |         +851 |       +1,217 |       +1,217 |       +851 |       +888 |     +1,217 |

What this table says: no stop made money in 8 of 8 years. Against no stop, each level's years lower / the same / higher: 1x premium 6 / 0 /
2, 2x premium 4 / 3 / 1, 3x premium 3 / 5 / 0, Rs 2,500 5 / 2 / 1, Rs 5,000 4 / 3 / 1, Rs 7,500 4 / 4 / 0.

Weeks stopped in each year, with how many of them ended better than holding in brackets.

|   year | 1x premium   | 2x premium   | 3x premium   | Rs 2,500   | Rs 5,000   | Rs 7,500   |
|-------:|:-------------|:-------------|:-------------|:-----------|:-----------|:-----------|
|   2019 | 5 (2)        | 0 (0)        | 0 (0)        | 0 (0)      | 0 (0)      | 0 (0)      |
|   2020 | 3 (1)        | 1 (0)        | 1 (0)        | 5 (1)      | 2 (0)      | 1 (0)      |
|   2021 | 1 (0)        | 0 (0)        | 0 (0)        | 0 (0)      | 0 (0)      | 0 (0)      |
|   2022 | 3 (2)        | 1 (0)        | 1 (0)        | 5 (2)      | 1 (0)      | 1 (0)      |
|   2023 | 4 (2)        | 0 (0)        | 0 (0)        | 1 (0)      | 0 (0)      | 0 (0)      |
|   2024 | 5 (1)        | 2 (0)        | 0 (0)        | 4 (1)      | 1 (0)      | 1 (0)      |
|   2025 | 3 (1)        | 1 (1)        | 0 (0)        | 2 (1)      | 1 (1)      | 0 (0)      |
|   2026 | 4 (0)        | 1 (0)        | 1 (0)        | 4 (0)      | 3 (0)      | 1 (0)      |

What this table says: the stops fired most in 2026, 2020 (14, 13 stops across the six levels). In no year did one level have more than 2
stops that ended better than holding.

The worst single week in each year, rupees per lot.

|   year |   no stop |   1x premium |   2x premium |   3x premium |   Rs 2,500 |   Rs 5,000 |   Rs 7,500 |
|-------:|----------:|-------------:|-------------:|-------------:|-----------:|-----------:|-----------:|
|   2019 |    -2,308 |       -1,802 |       -2,308 |       -2,308 |     -2,308 |     -2,308 |     -2,308 |
|   2020 |   -23,981 |      -13,335 |      -34,064 |      -34,064 |    -13,335 |    -34,064 |    -34,064 |
|   2021 |    -4,639 |       -4,639 |       -4,639 |       -4,639 |     -4,639 |     -4,639 |     -4,639 |
|   2022 |    -6,234 |      -18,888 |      -18,888 |      -18,888 |    -18,888 |    -18,888 |    -18,888 |
|   2023 |    -7,069 |       -7,069 |       -7,069 |       -7,069 |     -7,069 |     -7,069 |     -7,069 |
|   2024 |   -15,285 |      -29,298 |      -29,298 |      -15,285 |    -29,298 |    -29,298 |    -29,298 |
|   2025 |   -11,612 |       -3,623 |       -5,503 |      -11,612 |     -5,503 |     -5,503 |    -11,612 |
|   2026 |    -3,183 |       -8,815 |       -8,815 |       -8,815 |     -8,815 |     -8,815 |     -8,815 |

What this table says: a stop can only change a year's worst week when it fires in that week. A level made a year's worst week worse than no
stop in: 1x premium 2022, 2024, 2026; 2x premium 2020, 2022, 2024, 2026; 3x premium 2020, 2022, 2026; Rs 2,500 2022, 2024, 2026; Rs 5,000
2020, 2022, 2024, 2026; Rs 7,500 2020, 2022, 2024, 2026.

The worst losing run on daily marks inside each year, rupees per lot.

|   year |   no stop |   1x premium |   2x premium |   3x premium |   Rs 2,500 |   Rs 5,000 |   Rs 7,500 |
|-------:|----------:|-------------:|-------------:|-------------:|-----------:|-----------:|-----------:|
|   2019 |     3,080 |        3,080 |        3,080 |        3,080 |      3,080 |      3,080 |      3,080 |
|   2020 |    44,865 |       21,422 |       51,595 |       51,595 |     21,626 |     51,799 |     51,595 |
|   2021 |     6,302 |        6,302 |        6,302 |        6,302 |      6,302 |      6,302 |      6,302 |
|   2022 |    19,845 |       19,876 |       19,876 |       19,876 |     19,876 |     19,876 |     19,876 |
|   2023 |     7,482 |        7,482 |        7,482 |        7,482 |      7,482 |      7,482 |      7,482 |
|   2024 |    34,113 |       34,725 |       34,135 |       34,113 |     34,135 |     34,135 |     34,135 |
|   2025 |    11,632 |        3,646 |        5,522 |       11,632 |      5,522 |      5,522 |     11,632 |
|   2026 |     9,260 |       13,349 |        9,279 |        9,279 |     13,349 |     11,922 |      9,279 |

What this table says: a level had a smaller worst run than no stop in: 1x premium 2020, 2025; 2x premium 2025; 3x premium no year; Rs 2,500
2020, 2025; Rs 5,000 2025; Rs 7,500 no year. No stop's worst year was 2020 (Rs 44,865).

Profit a year per rupee of worst run inside each year (the bar's measure, year by year; higher is better).

|   year |   no stop |   1x premium |   2x premium |   3x premium |   Rs 2,500 |   Rs 5,000 |   Rs 7,500 |
|-------:|----------:|-------------:|-------------:|-------------:|-----------:|-----------:|-----------:|
|   2019 |     10.64 |         9.89 |        10.64 |        10.64 |      10.64 |      10.64 |      10.64 |
|   2020 |      1.68 |         4.17 |         1.26 |         1.26 |       2.89 |       0.88 |       1.26 |
|   2021 |      7.34 |         7.18 |         7.34 |         7.34 |       7.34 |       7.34 |       7.34 |
|   2022 |      2.65 |         2.17 |         1.91 |         1.91 |       1.73 |       1.91 |       1.91 |
|   2023 |      3.14 |         2.79 |         3.14 |         3.14 |       2.61 |       3.14 |       3.14 |
|   2024 |      1.05 |        -0.03 |        -0.18 |         1.05 |       0.00 |      -0.15 |      -0.15 |
|   2025 |      4.57 |        17.03 |        10.73 |         4.57 |      10.66 |      10.73 |       4.57 |
|   2026 |      8.32 |         3.36 |         6.92 |         6.92 |       3.36 |       3.93 |       6.92 |

What this table says: year by year, each level scored higher than no stop per rupee of worst run in this many of the 8 years: 1x premium 2,
2x premium 1, 3x premium 0, Rs 2,500 2, Rs 5,000 1, Rs 7,500 0.

## What it means on the test capital

Margin is an assumption, not the exchange's SPAN figure: 11% of the contract value, about Rs 167,412 a lot at the last week's index (NIFTY
23,414, week of 2026-09-21). A stop does not lower it. One row is no stop or one level, on all 385 weeks. 'worst run' is on daily marks,
2019-2026. 'risk-managed lots' is the most whole lots whose worst run stays within 20% of the test capital, and never more than margin allows;
'set by' says which limit binds. 'all-in lots' is the most the margin allows. Both are sized on the whole record, in-sample.

| plan                           |   worst run, one lot, Rs |   risk-managed lots | set by    |   Rs a week at risk-managed |   worst run at risk-managed, Rs |   all-in lots |   Rs a week all-in | worst run all-in, % of capital   |
|:-------------------------------|-------------------------:|--------------------:|:----------|----------------------------:|--------------------------------:|--------------:|-------------------:|:---------------------------------|
| no stop                        |                   44,865 |                   4 | worst run |                      +3,813 |                         179,459 |             5 |             +4,766 | 22%                              |
| 1x premium (1:1)               |                   34,725 |                   5 | worst run |                      +4,092 |                         173,626 |             5 |             +4,092 | 17%                              |
| 2x premium (row 87's level)    |                   51,595 |                   3 | worst run |                      +2,324 |                         154,785 |             5 |             +3,873 | 26%                              |
| 3x premium (1:3)               |                   51,595 |                   3 | worst run |                      +2,599 |                         154,785 |             5 |             +4,331 | 26%                              |
| 1% of capital (Rs 2,500 a lot) |                   34,135 |                   5 | worst run |                      +3,638 |                         170,677 |             5 |             +3,638 | 17%                              |
| 2% of capital (Rs 5,000 a lot) |                   51,799 |                   3 | worst run |                      +2,084 |                         155,397 |             5 |             +3,474 | 26%                              |
| 3% of capital (Rs 7,500 a lot) |                   51,595 |                   3 | worst run |                      +2,285 |                         154,785 |             5 |             +3,808 | 26%                              |

What this table says: with no stop T1 carries 4 lots at the risk-managed size, Rs +3,813 a week, worst run Rs 179,459. 1 level earned more a
week at its own risk-managed size (1x premium: 5 lots, Rs +4,092), because its worst run on record is smaller; that size is set in-sample,
and since 2024 1x premium earned Rs +670 a week a lot against no stop's Rs +1,039. At the all-in size, 5 lots, margin binds for every plan.

## How the marks were priced

One row is one kind of mark. The first three rows count every mid-week mark of the two sold legs (row 79's counts); the last counts the legs
at the stop closes of all six levels together.

| marks                                    |   NSE close |   settlement |   formula |
|:-----------------------------------------|------------:|-------------:|----------:|
| sold legs, every mid-week close (row 79) |        2067 |            0 |        67 |
| sold legs at the stop closes, six levels |         115 |            0 |        25 |

What this table says: 25 of the 140 leg prices at the stop closes came from row 77's formula. Row 29 found that Black-Scholes off India VIX
is biased, so those stops are the least reliable figures here. The rest are NSE's own closing prices.

One row is one stop close where at least one sold leg had no NSE price and was valued by the formula; 'level' lists the stop levels that
bought back there.

| week of    | stop close   | legs priced by the formula   |   booked at the stop, Rs |   no stop, Rs | level                                                            |
|:-----------|:-------------|:-----------------------------|-------------------------:|--------------:|:-----------------------------------------------------------------|
| 2019-05-06 | 2019-05-08   | call                         |                     -768 |          -687 | 1x premium                                                       |
| 2020-03-09 | 2020-03-12   | call                         |                  -34,064 |       -23,981 | 2x premium, 3x premium, Rs 5,000, Rs 7,500                       |
| 2020-03-16 | 2020-03-19   | call                         |                   -6,730 |       +12,610 | Rs 2,500, Rs 5,000                                               |
| 2020-04-20 | 2020-04-21   | call                         |                   -3,500 |        +3,160 | Rs 2,500                                                         |
| 2020-05-11 | 2020-05-13   | put                          |                   -2,538 |          +433 | Rs 2,500                                                         |
| 2020-07-13 | 2020-07-14   | call                         |                   -1,850 |          +592 | 1x premium                                                       |
| 2020-09-21 | 2020-09-24   | call                         |                   -2,751 |          +950 | 1x premium, Rs 2,500                                             |
| 2022-02-21 | 2022-02-24   | call                         |                  -18,888 |        -4,727 | 1x premium, 2x premium, 3x premium, Rs 2,500, Rs 5,000, Rs 7,500 |
| 2022-03-14 | 2022-03-15   | call                         |                   -3,154 |        +3,727 | Rs 2,500                                                         |
| 2022-05-09 | 2022-05-12   | call                         |                   -2,684 |        -1,216 | Rs 2,500                                                         |
| 2024-06-03 | 2024-06-04   | call                         |                  -29,298 |       +10,961 | 1x premium, 2x premium, Rs 2,500, Rs 5,000, Rs 7,500             |

What this table says: the stops' biggest gain (week of 2020-03-09) rests on NSE's own closing prices, and their biggest cost (week of
2024-06-03) rests on a formula price.

## What this measurement says

1. No stop level makes T1 better for the risk taken by the row's bar: profit a year per rupee of worst run on daily marks, higher than no
stop in both 2019-2023 and 2024 on. 1x premium and Rs 2,500 scored higher than no stop in one half only: 1x premium 2.13 against 1.02 in
2019-2023, 0.98 against 1.55 from 2024; Rs 2,500 1.80 against 1.02 in 2019-2023, 0.98 against 1.55 from 2024. The stops' biggest gain was
the week of 2020-03-09: 1x premium and Rs 2,500 bought back at Rs -3,891 against Rs -23,981 held to the last close (the week's worst mid-
week mark was Rs -34,064). Their biggest cost was the week of 2024-06-03: 1x premium, 2x premium, Rs 2,500, Rs 5,000 and Rs 7,500 bought
back at Rs -29,298 against Rs +10,961 held.

2. Stops on daily closes fire after the fall. Across the six levels 70 stops fired; 16 ended better than holding to the week's last close
and 54 worse. In most stopped weeks the position recovered some of its loss by the last close, so the stop locked in a bigger loss than
holding booked.

3. On the test capital, no stop carries 4 lots at the risk-managed size, Rs +3,813 a week. 1x premium earned more a week at its own risk-managed
size (1x premium 5 lots, Rs +4,092), but that size is set in-sample: it rests on cutting no stop's worst run, which came in 2020 (Rs 44,865
that year), and since 2024 1x premium earned Rs +670 a week a lot against no stop's Rs +1,039. Margin, not the stop, limits the all-in size.

4. The limits. Stops are checked only at daily closes. A real stop can fire during the day at a worse price, and this data has no intraday
prices for these weeks. Some crash-week marks come from row 77's formula. The forward weeks from 19 October 2026 are outside this row's
data; what a stop would have done in them needs its own registered row.

5. All of this is on paper, on weeks already read by rows 77, 79 and 87, so it is not new evidence that the strangle earns money. It is a
measurement of what the data says, not advice.
