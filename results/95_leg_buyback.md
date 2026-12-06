Is closing only the threatened leg working after cost? NO. Neither version beat no exit on profit a year per rupee of worst run on daily
marks in both 2019-2023 and since 2024. With no exit T1 earns Rs +953 a week a lot, worst run on daily marks Rs 44,865; by the index it
earns Rs +587, worst run Rs 54,573; by the leg's price it earns Rs +776, worst run Rs 34,628. The average losing week: no exit Rs -2,628; by
the index Rs -2,914; by the leg's price Rs -2,008.

# Row 95 - buy back only the leg under threat (T1, row 77)

Terms are explained in plain words in GLOSSARY.md; new ones are explained where they first appear. Every rupee figure is after the discount broker's
charges and row 77's half-spread of Rs 0.05 a unit on every order, through row 77's own cost function, per lot of 65 units. This row is a
measurement with a bar. It is not new evidence that the strangle has an edge: every week in it was already read by rows 77, 79, 87 and 94.

What was tested. T1 (row 77) sells a NIFTY strangle at the close of each week's first trading day: a put about 1.5 'moves' below the index
and a call 1.5 moves above it, on next week's contract, one lot of 65. It buys both back at the close of the week's last trading day. This
row watches each leg on its own at every close from Tuesday to the day before exit. When a leg is threatened, only that leg is bought back;
the other is kept to the last close unless it is threatened later. Two versions decide 'threatened'. BY THE INDEX: NIFTY's close has moved
half the way from the entry close to that leg's strike. BY THE LEG'S PRICE: that leg's close is at least twice what it was sold for, so it
has lost its own premium. A version 'helps' only if it earns more profit a year per rupee of its worst run, measured at every daily close,
than no exit, in both 2019-2023 and since 2024.

What happened. By the index, a leg was bought back early in 63 of 385 weeks (32 puts, 32 calls); 21 of those weeks ended better than
holding, and the version earned Rs +587 a week against Rs +953. By the leg's price, a leg was bought back early in 93 of 385 weeks (41 puts,
53 calls); 29 of those weeks ended better than holding, and the version earned Rs +776 a week against Rs +953. No version cleared the bar.

## The bar, version by version

One row is one version. Each pair of columns gives that version's profit a year per rupee of worst run on daily marks, and no exit's, in one
half; 'helps' is yes only if the version is higher in both halves.

| version                                         |   2019-2023, version |   2019-2023, no exit |   since 2024, version |   since 2024, no exit | helps   |
|:------------------------------------------------|---------------------:|---------------------:|----------------------:|----------------------:|:--------|
| by the index (NIFTY half the way to the strike) |                 0.47 |                 1.02 |                  1.07 |                  1.55 | no      |
| by the leg's price (twice its sale price)       |                 1.96 |                 1.02 |                  0.89 |                  1.55 | no      |

What this table says: neither version clears the bar. In 2019-2023, by the leg's price scored higher than no exit; since 2024, neither
version did.

## The row, as registered (printed as written)

```
| 95 | BUY BACK ONLY THE LEG UNDER THREAT: does closing just the threatened leg of T1 (row 77), and keeping the other,
make it better for the risk taken? Two versions, tested one at a time (registered 2026-11-07 at the owner's request,
"Register draft A", in the words of draft A shown to the owner on 2026-11-07, with its purpose, data and cost lines from
the same draft saved in the shared notes file; registered before any leg-by-leg mid-week mark, any index path inside a
week or any buyback was computed for it. What it measures: whether closing just the leg under threat, and keeping the
other, makes T1 better for the risk taken. It uses weeks already studied by rows 77, 79, 87 and 94, so it is a
risk-design check, not new evidence that the trade works. Known beforehand: row 77's weekly results for each leg and the
index move by the week's last close (results/77_trades_always.csv); rows 79, 87 and 94 in full, including row 94's daily
marks of the whole position, its 33 stopped weeks with the index move by the last close, and two summaries worked out on
2026-11-07, row 77's losing weeks by size and the average losing week under each of row 94's stops; the forward ledgers'
weeks of 19 and 26 Oct 2026; and the main chat's early look at the forward week of 2 Nov 2026, a loss after a +6.78%
rise, which is outside this row's data) | The trade: row 77 unchanged, valued at every daily close as rows 87 and 94
did. It is checked at each close from Tuesday to the day before exit. When one leg is threatened, buy back only that leg
and keep the other to Friday. Each leg can be bought back at most once. Two versions are tested, one at a time: by the
index: NIFTY's close has moved half the way from Monday's close to that leg's strike; by the leg's price: that leg's
close is twice its sale price, meaning it has lost its own premium. Limits: only daily closes, with no prices from
during the day. After one leg is closed, the trade is one-sided for the rest of the week. | Data and cost: as rows 79,
87 and 94 (data/options/nifty_daily_panel.csv.gz 2019-02 to 2026-09, India VIX and NIFTY as row 76; each leg marked as
row 79 marks it) | 2019–2023 and since 2024 (a week by its start, as rows 79, 87 and 94), and by year | with row 77's
cost on every buyback (row 77's cost() on each leg) | Pass mark, the same bar as rows 87 and 94: a version helps only if
profit a year per rupee of worst run beats no exit in both halves. With 2 versions, a pass is only a candidate for
future weeks. Reported for each version and for no exit, for 2019–2023, since 2024 and by year: profit a week; early
buybacks, and how many of them beat holding; losing weeks and the average losing week; worst week and worst run; profit
a year per rupee of worst run; the two the test capital sizes. | not run | REGISTERED (2026-11-07), running |
```

## How the row was read, fixed before the first run

The row leaves 12 points open. Each was settled in the script before any result was computed:

1. Which closes are checked. 'Each close from Tuesday to the day before exit' is read as rows 87 and 94 read it: every daily close after the
entry close and before the exit close. When Monday is a holiday the entry is Tuesday's close and the checks start on Wednesday.

2. 'Monday's close' is the entry close, the close of the week's first trading day, the same close row 77 set the strikes from. 'Friday' is
the week's last trading day, row 77's exit close.

3. By the index. The put is threatened at the first checked close where NIFTY's close is at or below the point half way between the entry
close and the put's strike; the call at the first checked close where NIFTY's close is at or above the point half way between the entry
close and the call's strike. NIFTY's close is the official close row 77 uses (row 76's file).

4. By the leg's price. A leg is threatened at the first checked close where its mark is at least twice its sale price. The mark is row 79's:
that day's NSE close if the option traded, else NSE's settlement price, else row 77's formula (Black-Scholes at India VIX x 1.25, at least
intrinsic value).

5. Each leg is checked on its own. A threatened leg is bought back at that close's mark, with row 77's cost() on that leg, and stays closed.
The other leg is kept and checked at each later close; it is bought back early only if its own trigger fires, otherwise at the week's last
close, as row 77. If both legs are threatened at the same close (possible only by the leg's price), both are bought back there.

6. A week's running result at each close is the closed legs' booked results plus the open legs' marks after cost; at the exit close it is
the week's result. The worst run on daily marks is measured on this running result, as rows 87 and 94 measured theirs.

7. 'Early buybacks, and how many of them beat holding': a week counts once if at least one leg was bought back early; it beat holding if the
week's result is more than row 77's for that week. Leg buybacks are also counted by leg.

8. 'Losing weeks' are weeks whose result is at or below zero; the average losing week is their average.

9. The halves, the years and the bar. A week belongs to 'since 2024' if it starts on or after 1 January 2024, as rows 79, 87 and 94 split
it; 'by year' also goes by the week's start. Profit a year per rupee of worst run is row 87's measure (a span's total divided by its length
in years from its first entry to its last exit, divided by its worst run on daily marks). 'Helps' means strictly higher than no exit in both
halves.

10. Checks before anything new. Row 77's 385 weeks through row 79's comp_b() to the paisa; this script's own marks summed over the two legs
equal comp_b()'s mark on every day; each leg's last-close result equals row 77's saved put and call results on every week; the mid-week
marks are priced as row 79 counted them (2,067 NSE closes, 0 settlements, 67 by the formula); no exit gives row 79's worst run on daily
marks (44,865), worst week (-23,981) and worst mid-week mark (-34,064), and equals row 94's saved no-stop weeks and day-marks. If any check
fails, the script stops.

11. The two the test capital sizes, as rows 87 and 94: 'risk-managed' is the most whole lots whose worst run on daily marks over 2019-2026 stays
within 20% of the test capital, and never more than margin allows; 'all-in' is the most the margin allows. Margin is an assumption, not the
exchange's SPAN: 11% of the contract value at the last week's index. A buyback does not change the margin taken at entry. Both sizes are set
on the whole record, in-sample.

12. Weeks outside the data. The panel ends in September 2026, so the forward weeks from 19 October 2026 are not in this row. What a buyback
would have done in them needs its own registered row.

Nothing was amended at review.

## Step zero: rows 77, 79 and 94 rebuilt to the paisa

One row is one check. 'result' is what this script got; 'same' must be yes before anything new is shown.

| check                                                                                                   | result                                                                                       | same   |
|:--------------------------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------|:-------|
| row 77 'always trade' 1.5 sigma through comp_b(); published 385 weeks, Rs +953 a lot of 65              | 385 weeks, Rs +953; largest gap on any week Rs 0.0000                                        | yes    |
| the two legs' own marks, added up, against row 79's comp_b() mark on every day                          | 1,837 of 1,837 day-marks; largest gap Rs 0.0000                                              | yes    |
| each leg's last-close result against row 77's saved put and call results (results/77_trades_always.csv) | 385 of 385 weeks, both legs; largest gap Rs 0.0000                                           | yes    |
| mid-week leg marks by how they were priced, against row 79's counts (2,067 / 0 / 67)                    | 2,067 / 0 / 67                                                                               | yes    |
| row 79's published marks: worst run on daily marks 44,865, worst week -23,981, worst mark -34,064       | 44,865; -23,981; -34,064                                                                     | yes    |
| no exit against row 94's saved no-stop weeks and day-marks (results/94_weeks.csv, 94_daily_marks.csv)   | 385 weeks, 1,837 day-marks; largest gaps Rs 0.0050 and Rs 0.0050 (the files keep 2 decimals) | yes    |

What this table says: each leg is marked exactly as row 79 marked the pair, so no exit is row 77 as published, and every difference below
comes from the buybacks alone.

## All 385 weeks, 2019-2026

One row is no exit or one version, on the 385 weeks of the whole record. 'Rs a week' is the average result per lot after cost. 't' is the
luck-wobble (t-stat): the average divided by how much luck alone moves it; above 2 is rarely luck. 'won' is the share of weeks that made
money. 'losing weeks' counts weeks at or below zero, and 'average losing week' is their average. 'worst week' is the worst single week as
booked. 'worst run on daily marks' is the largest fall of the running total, measured at every daily close. 'profit a year per rupee of
worst run' is the bar: higher is better. 'weeks with an early buyback' counts weeks where at least one leg was bought back before the last
close; 'of them better than holding' counts those that booked more than row 77.

| plan                                            |   weeks |   Rs a week |    t | won   |   losing weeks |   average losing week, Rs |   worst week, Rs |   worst run on daily marks, Rs |   profit a year, Rs |   profit a year per rupee of worst run | weeks with an early buyback   | of them better than holding   |
|:------------------------------------------------|--------:|------------:|-----:|:------|---------------:|--------------------------:|-----------------:|-------------------------------:|--------------------:|---------------------------------------:|:------------------------------|:------------------------------|
| no exit                                         |     385 |        +953 | 6.20 | 83%   |             65 |                    -2,628 |          -23,981 |                         44,865 |             +48,161 |                                   1.07 | -                             | -                             |
| by the index (NIFTY half the way to the strike) |     385 |        +587 | 3.49 | 79%   |             79 |                    -2,914 |          -35,764 |                         54,573 |             +29,636 |                                   0.54 | 63                            | 21                            |
| by the leg's price (twice its sale price)       |     385 |        +776 | 4.98 | 77%   |             90 |                    -2,008 |          -29,156 |                         34,628 |             +39,212 |                                   1.13 | 93                            | 29                            |

What this table says: By the index, T1 earned Rs +587 a week against no exit's Rs +953, with 79 losing weeks averaging Rs -2,914 against 65
averaging Rs -2,628, a worst run of Rs 54,573 against Rs 44,865, and 0.54 per rupee of worst run against 1.07. By the leg's price, T1 earned
Rs +776 a week against no exit's Rs +953, with 90 losing weeks averaging Rs -2,008 against 65 averaging Rs -2,628, a worst run of Rs 34,628
against Rs 44,865, and 1.13 per rupee of worst run against 1.07.

## 2019-2023

One row is no exit or one version, on the 247 weeks of 2019-2023. Columns as in the table for all weeks.

| plan                                            |   weeks |   Rs a week |    t | won   |   losing weeks |   average losing week, Rs |   worst week, Rs |   worst run on daily marks, Rs |   profit a year, Rs |   profit a year per rupee of worst run | weeks with an early buyback   | of them better than holding   |
|:------------------------------------------------|--------:|------------:|-----:|:------|---------------:|--------------------------:|-----------------:|-------------------------------:|--------------------:|---------------------------------------:|:------------------------------|:------------------------------|
| no exit                                         |     247 |        +905 | 4.50 | 83%   |             41 |                    -2,588 |          -23,981 |                         44,865 |             +45,836 |                                   1.02 | -                             | -                             |
| by the index (NIFTY half the way to the strike) |     247 |        +506 | 2.40 | 81%   |             48 |                    -3,068 |          -35,764 |                         54,573 |             +25,592 |                                   0.47 | 38                            | 12                            |
| by the leg's price (twice its sale price)       |     247 |        +870 | 4.71 | 79%   |             51 |                    -1,734 |          -18,773 |                         22,435 |             +44,051 |                                   1.96 | 61                            | 20                            |

What this table says: By the index, T1 earned Rs +506 a week against no exit's Rs +905, with 48 losing weeks averaging Rs -3,068 against 41
averaging Rs -2,588, a worst run of Rs 54,573 against Rs 44,865, and 0.47 per rupee of worst run against 1.02. By the leg's price, T1 earned
Rs +870 a week against no exit's Rs +905, with 51 losing weeks averaging Rs -1,734 against 41 averaging Rs -2,588, a worst run of Rs 22,435
against Rs 44,865, and 1.96 per rupee of worst run against 1.02.

## Since 2024

One row is no exit or one version, on the 138 weeks starting on or after 1 January 2024. Columns as in the table for all weeks.

| plan                                            |   weeks |   Rs a week |    t | won   |   losing weeks |   average losing week, Rs |   worst week, Rs |   worst run on daily marks, Rs |   profit a year, Rs |   profit a year per rupee of worst run | weeks with an early buyback   | of them better than holding   |
|:------------------------------------------------|--------:|------------:|-----:|:------|---------------:|--------------------------:|-----------------:|-------------------------------:|--------------------:|---------------------------------------:|:------------------------------|:------------------------------|
| no exit                                         |     138 |      +1,039 | 4.45 | 83%   |             24 |                    -2,695 |          -15,285 |                         34,113 |             +52,827 |                                   1.55 | -                             | -                             |
| by the index (NIFTY half the way to the strike) |     138 |        +732 | 2.63 | 78%   |             31 |                    -2,676 |          -29,156 |                         34,631 |             +37,207 |                                   1.07 | 25                            | 9                             |
| by the leg's price (twice its sale price)       |     138 |        +608 | 2.15 | 72%   |             39 |                    -2,367 |          -29,156 |                         34,628 |             +30,905 |                                   0.89 | 32                            | 9                             |

What this table says: By the index, T1 earned Rs +732 a week against no exit's Rs +1,039, with 31 losing weeks averaging Rs -2,676 against
24 averaging Rs -2,695, a worst run of Rs 34,631 against Rs 34,113, and 1.07 per rupee of worst run against 1.55. By the leg's price, T1
earned Rs +608 a week against no exit's Rs +1,039, with 39 losing weeks averaging Rs -2,367 against 24 averaging Rs -2,695, a worst run of
Rs 34,628 against Rs 34,113, and 0.89 per rupee of worst run against 1.55.

## What the buybacks did

One row is one version, on all weeks. 'both legs bought back' counts weeks where the second leg was also threatened later. 'the buybacks'
effect' adds up, over the weeks with a buyback, the version's result minus row 77's. 'bought back on a formula-priced close' counts leg
buybacks whose price came from row 77's formula, the least reliable kind of mark.

| version                                         |   weeks with an early buyback |   better than holding |   worse than holding |   puts bought back |   calls bought back |   both legs bought back |   the buybacks' effect, Rs |   bought back on a formula-priced close |
|:------------------------------------------------|------------------------------:|----------------------:|---------------------:|-------------------:|--------------------:|------------------------:|---------------------------:|----------------------------------------:|
| by the index (NIFTY half the way to the strike) |                            63 |                    21 |                   42 |                 32 |                  32 |                       1 |                   -141,147 |                                       0 |
| by the leg's price (twice its sale price)       |                            93 |                    29 |                   64 |                 41 |                  53 |                       1 |                    -68,188 |                                       2 |

What this table says: By the index, 42 of the 63 weeks with a buyback ended worse than holding, and the buybacks changed the total by Rs
-141,147 a lot over the whole record. By the leg's price, 64 of the 93 weeks with a buyback ended worse than holding, and the buybacks
changed the total by Rs -68,188 a lot over the whole record.

## The weeks where buying back by the index mattered most

One row is one week: the five weeks where the buyback's effect was best and the five where it was worst. 'bought back' says which leg was
closed early and at which close; 'NIFTY by then' is the index move from the entry close to that close; 'NIFTY by the last close' is the move
to the week's last close; 'no exit' is what row 77 booked.

| week of    | bought back                     |   NIFTY by then, % |   NIFTY by the last close, % |   premium, Rs |   no exit, Rs |   this version, Rs |   effect, Rs |
|:-----------|:--------------------------------|-------------------:|-----------------------------:|--------------:|--------------:|-------------------:|-------------:|
| 2024-12-16 | put 2024-12-18                  |               -1.9 |                         -4.4 |         3,221 |       -15,285 |               -770 |      +14,515 |
| 2025-03-17 | call 2025-03-19                 |               +1.8 |                         +3.7 |         1,869 |       -11,612 |             -1,868 |       +9,745 |
| 2024-09-30 | put 2024-10-03                  |               -2.2 |                         -3.1 |         2,886 |        -8,454 |             -2,104 |       +6,350 |
| 2022-01-17 | put 2022-01-20                  |               -3.0 |                         -3.8 |         1,609 |        -6,234 |             -2,638 |       +3,596 |
| 2026-01-05 | put 2026-01-08                  |               -1.4 |                         -2.2 |         1,167 |        -3,183 |               -331 |       +2,852 |
| 2024-06-03 | put 2024-06-04                  |               -5.9 |                         +0.1 |        12,249 |       +10,961 |            -29,156 |      -40,117 |
| 2020-03-23 | put 2020-03-24, call 2020-03-25 |               +2.5 |                        +13.8 |        80,119 |       +16,668 |             -9,854 |      -26,522 |
| 2020-03-30 | call 2020-03-31                 |               +3.8 |                         -2.4 |        35,971 |       +25,120 |             +8,947 |      -16,173 |
| 2022-02-21 | put 2022-02-24                  |               -5.6 |                         -3.2 |         3,575 |        -4,727 |            -18,773 |      -14,046 |
| 2020-03-09 | put 2020-03-12                  |               -8.2 |                         -4.7 |         2,424 |       -23,981 |            -35,764 |      -11,783 |

What this table says: the biggest help was the week of 2024-12-16 (Rs -770 against Rs -15,285 held); the biggest cost was the week of
2024-06-03 (Rs -29,156 against Rs +10,961 held). 21 of the 63 weeks with a buyback came out better and 42 worse. A leg bought back after a
move that then reverses gives up that leg's recovery.

## The weeks where buying back by the leg's price mattered most

One row is one week: the five weeks where the buyback's effect was best and the five where it was worst. 'bought back' says which leg was
closed early and at which close; 'NIFTY by then' is the index move from the entry close to that close; 'NIFTY by the last close' is the move
to the week's last close; 'no exit' is what row 77 booked.

| week of    | bought back     |   NIFTY by then, % |   NIFTY by the last close, % |   premium, Rs |   no exit, Rs |   this version, Rs |   effect, Rs |
|:-----------|:----------------|-------------------:|-----------------------------:|--------------:|--------------:|-------------------:|-------------:|
| 2020-03-09 | put 2020-03-11  |               +0.1 |                         -4.7 |         2,424 |       -23,981 |             -5,353 |      +18,628 |
| 2024-12-16 | put 2024-12-18  |               -1.9 |                         -4.4 |         3,221 |       -15,285 |               -770 |      +14,515 |
| 2025-03-17 | call 2025-03-18 |               +1.4 |                         +3.7 |         1,869 |       -11,612 |               -986 |      +10,626 |
| 2024-09-30 | put 2024-10-03  |               -2.2 |                         -3.1 |         2,886 |        -8,454 |             -2,104 |       +6,350 |
| 2023-01-23 | put 2023-01-25  |               -1.3 |                         -2.8 |         1,612 |        -7,069 |               -865 |       +6,204 |
| 2024-06-03 | put 2024-06-04  |               -5.9 |                         +0.1 |        12,249 |       +10,961 |            -29,156 |      -40,117 |
| 2022-02-21 | put 2022-02-24  |               -5.6 |                         -3.2 |         3,575 |        -4,727 |            -18,773 |      -14,046 |
| 2026-07-06 | put 2026-07-08  |               -2.2 |                         -0.9 |         1,440 |          +419 |             -8,656 |       -9,075 |
| 2026-02-02 | call 2026-02-03 |               +2.5 |                         +2.4 |         3,565 |          +544 |             -6,453 |       -6,997 |
| 2026-03-02 | put 2026-03-04  |               -1.5 |                         -1.7 |         5,106 |          -526 |             -5,367 |       -4,841 |

What this table says: the biggest help was the week of 2020-03-09 (Rs -5,353 against Rs -23,981 held); the biggest cost was the week of
2024-06-03 (Rs -29,156 against Rs +10,961 held). 29 of the 93 weeks with a buyback came out better and 64 worse. A leg bought back after a
move that then reverses gives up that leg's recovery.

## By year

One row is one calendar year, by the week's start (2019 starts in February and 2026 ends in September). Each column is no exit or one
version. First, the average result a week, rupees per lot after cost.

|   year |   no exit |   by the index |   by the leg's price |
|-------:|----------:|---------------:|---------------------:|
|   2019 |      +622 |           +550 |                 +571 |
|   2020 |    +1,459 |           +165 |               +1,701 |
|   2021 |      +952 |           +860 |                 +995 |
|   2022 |    +1,021 |           +634 |                 +606 |
|   2023 |      +455 |           +347 |                 +457 |
|   2024 |      +722 |           +142 |                 +191 |
|   2025 |    +1,029 |         +1,198 |               +1,077 |
|   2026 |    +1,460 |           +865 |                 +515 |

What this table says: no exit made money in 8 of 8 years. Against no exit, each version's years lower / higher: by the index 7 / 1, by the
leg's price 4 / 4.

Weeks with an early buyback in each year, with how many of them ended better than holding in brackets.

|   year | by the index   | by the leg's price   |
|-------:|:---------------|:---------------------|
|   2019 | 6 (2)          | 9 (4)                |
|   2020 | 9 (4)          | 10 (4)               |
|   2021 | 9 (3)          | 10 (3)               |
|   2022 | 7 (1)          | 19 (4)               |
|   2023 | 7 (2)          | 13 (5)               |
|   2024 | 8 (3)          | 12 (6)               |
|   2025 | 8 (4)          | 10 (3)               |
|   2026 | 9 (2)          | 10 (0)               |

What this table says: by the index, 21 of 63 weeks with a buyback ended better than holding; by the leg's price, 29 of 93 weeks with a
buyback ended better than holding.

Losing weeks in each year and their average, rupees per lot: 'n / average'.

|   year | no exit     | by the index   | by the leg's price   |
|-------:|:------------|:---------------|:---------------------|
|   2019 | 10 / -829   | 9 / -1,346     | 10 / -1,043          |
|   2020 | 6 / -7,143  | 8 / -8,184     | 9 / -3,045           |
|   2021 | 8 / -1,289  | 9 / -1,019     | 7 / -648             |
|   2022 | 9 / -2,860  | 11 / -3,497    | 12 / -2,730          |
|   2023 | 8 / -2,365  | 11 / -2,003    | 13 / -1,022          |
|   2024 | 10 / -3,701 | 12 / -4,463    | 14 / -3,572          |
|   2025 | 9 / -2,391  | 10 / -866      | 14 / -818            |
|   2026 | 5 / -1,230  | 9 / -2,303     | 11 / -2,806          |

What this table says: by the index had more losing weeks than no exit in 7 of 8 years and fewer in 1; by the leg's price had more losing
weeks than no exit in 6 of 8 years and fewer in 1.

The worst single week in each year, rupees per lot.

|   year |   no exit |   by the index |   by the leg's price |
|-------:|----------:|---------------:|---------------------:|
|   2019 |    -2,308 |         -5,059 |               -4,471 |
|   2020 |   -23,981 |        -35,764 |              -13,335 |
|   2021 |    -4,639 |         -2,067 |               -1,882 |
|   2022 |    -6,234 |        -18,773 |              -18,773 |
|   2023 |    -7,069 |         -7,069 |               -2,832 |
|   2024 |   -15,285 |        -29,156 |              -29,156 |
|   2025 |   -11,612 |         -3,236 |               -3,594 |
|   2026 |    -3,183 |         -8,656 |               -8,656 |

What this table says: by the index made the year's worst week smaller in 2 years and bigger in 5; by the leg's price made the year's worst
week smaller in 4 years and bigger in 4.

The worst losing run on daily marks inside each year, rupees per lot.

|   year |   no exit |   by the index |   by the leg's price |
|-------:|----------:|---------------:|---------------------:|
|   2019 |     3,080 |          5,081 |                4,493 |
|   2020 |    44,865 |         54,573 |               22,435 |
|   2021 |     6,302 |          4,069 |                4,069 |
|   2022 |    19,845 |         19,845 |               19,845 |
|   2023 |     7,482 |          7,482 |                3,939 |
|   2024 |    34,113 |         34,631 |               34,628 |
|   2025 |    11,632 |          3,623 |                3,623 |
|   2026 |     9,260 |         10,547 |               11,834 |

What this table says: by the index had a smaller worst run than no exit in 2 years and a bigger one in 4; by the leg's price had a smaller
worst run than no exit in 4 years and a bigger one in 3. No exit's worst year was 2020 (Rs 44,865).

Profit a year per rupee of worst run inside each year (the bar's measure, year by year; higher is better).

|   year |   no exit |   by the index |   by the leg's price |
|-------:|----------:|---------------:|---------------------:|
|   2019 |     10.64 |           5.70 |                 6.69 |
|   2020 |      1.68 |           0.16 |                 3.91 |
|   2021 |      7.34 |          10.26 |                11.88 |
|   2022 |      2.65 |           1.65 |                 1.57 |
|   2023 |      3.14 |           2.39 |                 5.99 |
|   2024 |      1.05 |           0.20 |                 0.27 |
|   2025 |      4.57 |          17.07 |                15.33 |
|   2026 |      8.32 |           4.33 |                 2.30 |

What this table says: year by year, by the index scored higher than no exit in 2 of 8 years; by the leg's price scored higher than no exit
in 4 of 8 years.

## What it means on the test capital

Margin is an assumption, not the exchange's SPAN figure: 11% of the contract value, about Rs 167,412 a lot at the last week's index (NIFTY
23,414, week of 2026-09-21). A buyback does not change the margin taken at entry. One row is no exit or one version, on all 385 weeks.
'worst run' is on daily marks, 2019-2026. 'risk-managed lots' is the most whole lots whose worst run stays within 20% of the test capital, and
never more than margin allows; 'set by' says which limit binds. 'all-in lots' is the most the margin allows. Both are sized on the whole
record, in-sample.

| plan                                            |   worst run, one lot, Rs |   risk-managed lots | set by    |   Rs a week at risk-managed |   worst run at risk-managed, Rs |   all-in lots |   Rs a week all-in | worst run all-in, % of capital   |
|:------------------------------------------------|-------------------------:|--------------------:|:----------|----------------------------:|--------------------------------:|--------------:|-------------------:|:---------------------------------|
| no exit                                         |                   44,865 |                   4 | worst run |                      +3,813 |                         179,459 |             5 |             +4,766 | 22%                              |
| by the index (NIFTY half the way to the strike) |                   54,573 |                   3 | worst run |                      +1,760 |                         163,719 |             5 |             +2,933 | 27%                              |
| by the leg's price (twice its sale price)       |                   34,628 |                   5 | worst run |                      +3,880 |                         173,139 |             5 |             +3,880 | 17%                              |

What this table says: with no exit T1 carries 4 lots at the risk-managed size, Rs +3,813 a week, worst run Rs 179,459. By the index it
carries 3 lots, Rs +1,760 a week, worst run Rs 163,719. By the leg's price it carries 5 lots, Rs +3,880 a week, worst run Rs 173,139. These
sizes are set in-sample.

## How the marks were priced

One row is one kind of mark. The first row counts every mid-week mark of the two sold legs (row 79's counts); the others count the legs
bought back early under each version.

| marks                                    |   NSE close |   settlement |   formula |
|:-----------------------------------------|------------:|-------------:|----------:|
| both legs, every mid-week close (row 79) |        2067 |            0 |        67 |
| legs bought back, by the index           |          64 |            0 |         0 |
| legs bought back, by the leg's price     |          92 |            0 |         2 |

What this table says: by the index, 0 of 64 leg buybacks were priced by row 77's formula; by the leg's price, 2 of 94 leg buybacks were
priced by row 77's formula. Row 29 found that Black-Scholes off India VIX is biased, so formula-priced buybacks are the least reliable
figures here.

## What this measurement says

1. Neither version makes T1 better for the risk taken by the row's bar: profit a year per rupee of worst run on daily marks, higher than no
exit in both 2019-2023 and since 2024. By the index: 0.47 against 1.02 in 2019-2023, 1.07 against 1.55 since 2024; its biggest help was the
week of 2024-12-16 (Rs -770 against Rs -15,285 held), its biggest cost the week of 2024-06-03 (Rs -29,156 against Rs +10,961 held). By the
leg's price: 1.96 against 1.02 in 2019-2023, 0.89 against 1.55 since 2024; its biggest help was the week of 2020-03-09 (Rs -5,353 against Rs
-23,981 held), its biggest cost the week of 2024-06-03 (Rs -29,156 against Rs +10,961 held).

2. The owner's measure, the average losing week: no exit Rs -2,628 over 65 losing weeks; by the index Rs -2,914 over 79; by the leg's price
Rs -2,008 over 90. The money lost in all losing weeks together: no exit Rs -170,796; by the index Rs -230,200; by the leg's price Rs
-180,744. Average week: no exit Rs +953; by the index Rs +587; by the leg's price Rs +776.

3. Since 2024: no exit Rs +1,039 a week; by the index Rs +732, 1.07 per rupee of worst run against 1.55; by the leg's price Rs +608, 0.89
per rupee of worst run against 1.55.

4. The limits. The rule is checked only at daily closes; this data has no prices from during the day, and a real order would fill at a
different price. After one leg is closed the trade is one-sided for the rest of the week. Some crash-week marks come from row 77's formula.
The forward weeks from 19 October 2026 are outside this row's data; what a buyback would have done in them needs its own registered row.

5. All of this is on paper, on weeks already read by rows 77, 79, 87 and 94, so it is not new evidence that the strangle earns money. It is
a measurement of what the data says, not advice.
