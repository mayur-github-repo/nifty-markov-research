How much can the three short-volatility trades carry together on the test capital, on paper? 2 lots of each, set by margin, not risk: about Rs
23,773 a month on the common window, worst run on daily marks Rs 113,166 (11% of capital). Week to week they are mostly separate risks
(correlations 0.11 to 0.27), but they lost together in the week of 2020-03-09, Rs 46,022 for one lot of each.

# Row 79 - the short-volatility book, pooled, with row 77's mid-week marks

Terms are explained in plain words in GLOSSARY.md. Every rupee figure is after the discount broker's charges and each component's own bid-ask spread,
per lot of 65 units unless it says otherwise. This row is a measurement: it has no pass mark.

What was measured. The three option-selling trades that passed on paper all sell NIFTY options and all lose on a sudden big move: the
closing dip (row 60), the Monday-to-Friday strangle (row 77) and the expiry-day straddle (row 48). Each was rebuilt exactly as published,
added up day by day on the months all three can be measured, and row 77's position was marked at every daily close of its week, which its
own report never did.

## The row, as registered (printed as written)

```
| 79 | THE SHORT-VOLATILITY BOOK, POOLED, WITH ROW 77'S MID-WEEK MARKS (registered 2026-10-15 at the owner's request,
before any pooled, day-aligned or mid-week figure was computed; the three components' published results, row 77's five
worst weeks and its yearly totals were already known) | three frozen components, one lot of 65 each, each rebuilt
through its own script's functions and tied out to its published headline before anything new is computed: (A) row 60,
the at-the-money straddle sold at the 15:00 close and bought back at the 15:29 close on ordinary (non-expiry) days at
the measured half-spread, per-day result scaled from its lot of 75 to 65 (The discount broker charges and the spread are
proportional to units); (B) row 77 as published, 'always trade', the 1.5 sigma strangle sold at the week's first close
and bought back at its last close; (C) row 48 as registered, the at-the-money straddle sold at the expiry-day open and
held to settlement, scaled from 75 to 65. MID-WEEK MARKS for (B): on every trading day from entry to exit each leg is
marked at that day's NSE close if it traded, else its settlement price, else row 77's own fallback (Black-Scholes at
India VIX x 1.25, at least intrinsic), counted; the week's running result is what buying back at that close would have
booked after row 77's cost function, so the exit day's mark equals the published result. DAILY BOOK: (A) on its day, (C)
on its expiry day, (B) as the day-to-day change of its running mark. Reported: each component alone and the book, per
day and per week, worst day, worst week, worst run on daily marks, share of months positive, by year and since 2024;
(B)'s worst mid-week mark against its exit result, the share of weeks whose worst mark fell below Rs -5,000, -10,000 and
-20,000 a lot, and its worst run on daily marks against exit days only; correlation of the components' weekly results
and how many of each one's ten worst weeks are among another's ten worst; on the test capital, the most equal lots whose book
worst run on daily marks stays within 20% of capital, and the book's margin on its busiest day (straddles 13% of
contract value, row 50's SPAN figure; strangle 11%, row 77's assumption; plus 2% of contract value per short leg on
expiry day) against the capital, beside each component alone | data/options/nifty_daily_panel.csv.gz for (B) and its
marks; row 60's caches (data/options/kaggle_rahultr1/cache,
data/options/kaggle_rahultr1/cache/kaggle_ayushsacri_close_panel.csv.gz) through 60_closing_dip.py;
data/options/nifty_expiry_day_chains.csv through 48_expiry_day.py; index and India VIX as row 76 | the book on the
COMMON WINDOW, the intersection of the three components' data: 2020-01-01 to 2024-10-31 and 2025-01-01 to 2026-05-19 (no
minute options for Nov-Dec 2024; row 48's file ends 2026-05-19); (B)'s weeks only if wholly inside; each component alone
also on its full span | each component's own published cost; nothing re-priced | none: a measurement. It sets how many
lots the short-volatility bucket can carry and whether rows 60, 48 and 77 may be counted as separate risks | not run |
REGISTERED (2026-10-15), running |
```

## Step zero: each component reproduces its published figures

One row is one component and sample. 'published' is the figure in that row's own report; 'rebuilt' is what this script got through that
row's own functions; 'same' must be yes before anything new is computed.

| component              | published                               | rebuilt                                               | same   |
|:-----------------------|:----------------------------------------|:------------------------------------------------------|:-------|
| A, row 60, discovery   | 943 days, Rs +179 a lot of 75, t 7.45   | 943 days, Rs +179, t 7.45                             | yes    |
| A, row 60, partly seen | 190 days, Rs +208 a lot of 75, t 3.20   | 190 days, Rs +208, t 3.20                             | yes    |
| A, row 60, graded      | 114 days, Rs +209 a lot of 75, t 3.34   | 114 days, Rs +209, t 3.34                             | yes    |
| B, row 77, every week  | 385 weeks, Rs +953 a lot of 65          | 385 weeks, Rs +953; largest gap on any week Rs 0.0000 | yes    |
| C, row 48, test        | 124 days, Rs +2,076 a lot of 75, t 2.79 | 124 days, Rs +2,076, t 2.79                           | yes    |
| C, row 48, train       | 254 days, Rs +816 a lot of 75, t 2.38   | 254 days, Rs +816, t 2.38                             | yes    |

What this table says: all three rebuilds match their reports, so every figure below is about the same trades the earlier rows graded.

## Each trade alone

One row is one component on one span. 'trades' counts days (A, C) or weeks (B); 'Rs a trade' is the average after cost per lot of 65; 't' is
the luck-wobble; 'won' is the share of trades that made money; 'worst run' is the largest fall of the running total (for B on its exit days
here; the daily-mark version is further down); 'Rs a month' divides the span's total by its months.

|                                                                    |   trades |   Rs a trade |     t | won   |   worst trade, Rs |   worst run, Rs |   Rs a month |
|:-------------------------------------------------------------------|---------:|-------------:|------:|:------|------------------:|----------------:|-------------:|
| ('closing dip (row 60)', '2020-01-01 to 2026-07-24')               |    1,247 |         +161 | 8.680 | 63%   |            -5,736 |          -5,736 |       +2,619 |
| ('closing dip (row 60)', 'common window')                          |    1,210 |         +159 | 8.440 | 63%   |            -5,736 |          -5,736 |       +2,579 |
| ('closing dip (row 60)', 'since 2024')                             |      467 |         +250 | 7.390 | 67%   |            -4,551 |          -4,551 |       +4,073 |
| ('Monday-to-Friday strangle (row 77)', '2019-02-11 to 2026-09-25') |      385 |         +953 | 6.200 | 83%   |           -23,981 |         -33,829 |       +4,013 |
| ('Monday-to-Friday strangle (row 77)', 'common window')            |      309 |       +1,041 | 5.770 | 84%   |           -23,981 |         -33,829 |       +4,313 |
| ('Monday-to-Friday strangle (row 77)', 'since 2024')               |      138 |       +1,039 | 4.450 | 83%   |           -15,285 |         -15,285 |       +4,371 |
| ('expiry-day straddle (row 48)', '2019-02-14 to 2026-05-19')       |      378 |       +1,065 | 3.660 | 66%   |           -22,094 |         -33,728 |       +4,624 |
| ('expiry-day straddle (row 48)', 'common window')                  |      324 |       +1,149 | 3.540 | 66%   |           -22,094 |         -33,728 |       +4,994 |
| ('expiry-day straddle (row 48)', 'since 2024')                     |      124 |       +1,800 | 2.790 | 69%   |           -19,867 |         -30,594 |       +7,816 |

What this table says: alone, each trade is positive on every span shown. The deepest single losses are the strangle's worst week (Rs
-23,981, week of 2020-03-09) and the expiry-day straddle's worst day (Rs -22,094 on 2022-06-16); the closing dip's worst day is Rs -5,736.

## Row 77's mid-week marks: what the position showed between Monday and Friday

Row 77's report saw only each week's entry and exit. Here its two legs were valued at every daily close in between: 2,067 leg-marks at a
traded close, 0 at NSE's settlement price because the option did not trade that day, and 67 by row 77's own formula because the strike had
left the band of strikes NSE's file carries (mostly crash weeks, where the formula is least reliable). A mark is what buying both legs back
at that close would have booked, after cost.

One row is one threshold. 'weeks below it' counts weeks whose worst mid-week mark fell below it; 'ended positive' counts how many of those
weeks still closed Friday with a profit.

|   worst mid-week mark below, Rs a lot | weeks below it   | ended positive   |   their average Friday result, Rs |
|--------------------------------------:|:-----------------|:-----------------|----------------------------------:|
|                                -5,000 | 8 of 385 (2%)    | 4 of 8 (50%)     |                            -2,039 |
|                               -10,000 | 3 of 385 (1%)    | 1 of 3 (33%)     |                            -5,916 |
|                               -20,000 | 2 of 385 (1%)    | 1 of 2 (50%)     |                            -6,510 |
|                               -30,000 | 1 of 385 (0%)    | 0 of 1 (0%)      |                           -23,981 |

The ten weeks with the worst mid-week marks. One row is one week; 'worst mark' is the lowest daily-close valuation between entry and exit,
'on' its date; 'NIFTY by then' is the index move from the entry close to that close; 'Friday result' is what the week finally booked.

| week of    |   worst mark, Rs | on         |   NIFTY by then, % |   Friday result, Rs |   premium collected, Rs |
|:-----------|-----------------:|:-----------|-------------------:|--------------------:|------------------------:|
| 2020-03-09 |          -34,064 | 2020-03-12 |             -8.200 |             -23,981 |                   2,424 |
| 2024-06-03 |          -29,298 | 2024-06-04 |             -5.900 |             +10,961 |                  12,249 |
| 2022-02-21 |          -18,888 | 2022-02-24 |             -5.600 |              -4,727 |                   3,575 |
| 2026-07-06 |           -8,815 | 2026-07-08 |             -2.200 |                +419 |                   1,440 |
| 2026-02-02 |           -6,781 | 2026-02-03 |              2.500 |                +544 |                   3,565 |
| 2020-03-16 |           -6,730 | 2020-03-19 |            -10.200 |             +12,610 |                  35,422 |
| 2026-03-02 |           -5,712 | 2026-03-04 |             -1.500 |                -526 |                   5,106 |
| 2025-03-17 |           -5,503 | 2025-03-20 |              3.000 |             -11,612 |                   1,869 |
| 2024-01-15 |           -4,965 | 2024-01-17 |             -2.400 |                -446 |                   2,831 |
| 2024-12-16 |           -4,612 | 2024-12-19 |             -2.900 |             -15,285 |                   3,221 |

What this table says: the worst mid-week mark on record was Rs -34,064 a lot (week of 2020-03-09), against a worst Friday result of Rs
-23,981. Measured at every daily close, row 77's worst losing run is Rs 44,865 a lot, against Rs 33,829 measured on Fridays only.

## The three together, day by day, on the common window

The common window is 2020-01-01 to 2024-10-31 and 2025-01-01 to 2026-05-19, 74.6 months, the days all three can be measured. One row is one
component or the book of one lot of each. 'worst day' and 'worst week' are the largest one-day and one-calendar-week losses; 'worst run' is
on daily marks; 'months positive' counts months with any trade.

|                                    |   Rs a month |   worst day, Rs | worst day on   |   worst week, Rs |   worst run, Rs |   months positive, % |
|:-----------------------------------|-------------:|----------------:|:---------------|-----------------:|----------------:|---------------------:|
| closing dip (row 60)               |       +2,579 |          -5,736 | 2022-04-19     |           -4,557 |          -5,736 |                   80 |
| Monday-to-Friday strangle (row 77) |       +4,313 |         -30,173 | 2020-03-12     |          -23,981 |         -44,865 |                   84 |
| expiry-day straddle (row 48)       |       +4,994 |         -22,094 | 2022-06-16     |          -22,094 |         -33,728 |                   67 |
| the book, one lot of each          |      +11,886 |         -50,142 | 2020-03-12     |          -46,022 |         -56,583 |                   79 |

What this table says: one lot of each makes about Rs +11,886 a month together, and its worst run on daily marks is Rs 56,583, against Rs
84,329 if the three separate worst runs simply added up.

## Do the three lose together?

One row and one column per component: the correlation of their weekly results over the common window, from -1 (always opposite) through 0
(unrelated) to +1 (always together).

|                                    |   closing dip (row 60) |   Monday-to-Friday strangle (row 77) |   expiry-day straddle (row 48) |
|:-----------------------------------|-----------------------:|-------------------------------------:|-------------------------------:|
| closing dip (row 60)               |                   1.00 |                                 0.14 |                           0.11 |
| Monday-to-Friday strangle (row 77) |                   0.14 |                                 1.00 |                           0.27 |
| expiry-day straddle (row 48)       |                   0.11 |                                 0.27 |                           1.00 |

Ten worst weeks each: closing dip and Monday-to-Friday strangle share 1 of their ten worst weeks; closing dip and expiry-day straddle share
2 of their ten worst weeks; Monday-to-Friday strangle and expiry-day straddle share 1 of their ten worst weeks.

The book's ten worst calendar weeks, one lot of each. One row is one week; each column is that component's result in it, rupees.

| week of    |   closing dip |   Monday-to-Friday strangle |   expiry-day straddle |    book |
|:-----------|--------------:|----------------------------:|----------------------:|--------:|
| 2020-03-09 |        -2,072 |                     -23,981 |               -19,968 | -46,022 |
| 2022-06-13 |        -2,948 |                      -1,382 |               -22,094 | -26,424 |
| 2025-04-14 |          -469 |                           0 |               -19,867 | -20,335 |
| 2026-01-19 |           285 |                      -1,246 |               -17,774 | -18,736 |
| 2023-01-23 |           516 |                      -7,069 |                -8,369 | -14,922 |
| 2024-05-20 |           869 |                         158 |               -15,942 | -14,916 |
| 2021-10-25 |           731 |                        -367 |               -14,569 | -14,205 |
| 2020-10-12 |           633 |                         990 |               -14,235 | -12,611 |
| 2025-03-17 |           277 |                     -11,612 |                -1,105 | -12,441 |
| 2024-12-30 |           392 |                           0 |               -12,039 | -11,647 |

What this table says: the weekly correlations are low, 0.14, 0.11, 0.27, so on most weeks the three behave like separate bets; the book's
worst week, 2020-03-09 (Rs -46,022), is the one where the strangle and the expiry-day straddle lost together, and most other bad weeks
belong to one component alone.

## By year, one lot of each

One row is one calendar year inside the common window; each column is the sum of that component's results, rupees per lot of 65. 2024 stops
at October and 2026 at 19 May.

|   date |   closing dip |   Monday-to-Friday strangle |   expiry-day straddle |    book |
|-------:|--------------:|----------------------------:|----------------------:|--------:|
|   2020 |        25,057 |                      74,118 |                53,546 | 152,721 |
|   2021 |        17,374 |                      46,003 |                31,218 |  94,596 |
|   2022 |        28,786 |                      51,039 |                64,789 | 144,614 |
|   2023 |        12,869 |                      23,213 |                15,805 |  51,887 |
|   2024 |        62,061 |                      41,285 |                74,522 | 177,868 |
|   2025 |        27,303 |                      52,427 |                70,082 | 149,811 |
|   2026 |        18,927 |                      33,585 |                62,472 | 114,983 |

What this table says: the book was positive in 7 of 7 years.

## What the book can carry on the test capital

Margin assumed: 13% of contract value for each short straddle (row 50's exchange figure), 11% for the strangle (row 77's assumption, not the
exchange's), plus 2% of contract value per short leg on expiry day. On the busiest day, 2024-09-26 (NIFTY 26,216), one lot of each needed Rs
477,132; at the window's last level, NIFTY 23,618, the same mix needs about Rs 429,848.

One row is one way to size. 'risk-managed' is the most whole lots whose worst run on record stays within 20% of capital; 'all-in' is the
most the margin allows on the busiest day; the book uses equal lots of each.

| position                                  | risk-managed lots   | all-in lots   |   profit a month at risk-managed, Rs |   worst run at risk-managed, Rs |
|:------------------------------------------|:--------------------|:--------------|-------------------------------------:|--------------------------------:|
| closing dip (row 60), alone               | 4                   | 4             |                               10,318 |                         -22,944 |
| Monday-to-Friday strangle (row 77), alone | 4                   | 5             |                               17,253 |                        -179,459 |
| expiry-day straddle (row 48), alone       | 3                   | 3             |                               14,981 |                        -101,185 |
| all three at their own risk-managed lots  | as above            | -             |                               42,552 |                        -210,864 |
| the book, equal lots of each              | 2                   | 2             |                               23,773 |                        -113,166 |

What this table says: the three trades cannot each be sized as if the others did not exist. At their own risk-managed sizes together they
would have lost Rs 210,864, 21% of capital, and needed far more margin than the test capital; the book carries 2 lots of each.

## What this measurement says

1. Mostly separate risks, with one shared tail. Week to week the three move only a little together (correlations 0.11 to 0.27) and share at
most 2 of their ten worst weeks, so the book's worst run at one lot each, Rs 56,583, is 67% of their separate worst runs added up. But in
the week of 2020-03-09 the strangle and the expiry-day straddle lost together, Rs 46,022 for one lot of each: the shared risk is the crash
week, not the ordinary one. This corrects the status note of the same morning, which called the three one bet before this was measured.

2. Margin, not risk, limits running all three. One lot of each needs about Rs 429,848 at NIFTY 23,618 on the busiest kind of day, so Rs 10
lakh carries 2 lots of each: about Rs 23,773 a month on the common window (Rs 33,309 a month since 2024), worst run on daily marks Rs
113,166 (11% of capital).

3. Row 77 hides part of its risk at the weekly close. Marked daily, its worst losing run is Rs 44,865 a lot against Rs 33,829 on Fridays
only, so on its own it carries 4 lots on the test capital within the 20% limit rather than the 5 its report gave. Only 8 of 385 weeks showed a
mark below Rs -5,000, but the week of 3 June 2024 stood Rs 29,298 down at Tuesday's close and booked Rs +10,961 on Friday. A stop loss or a
margin call acts on the daily marks.

4. Every figure is on paper: the closing dip is untested since NSE's closing auction of 3 August 2026, the expiry-day straddle is graded at
the 09:15 first trade, and row 77 was found on weeks already read. This row sizes the bucket; it does not make any of the three tradeable.
