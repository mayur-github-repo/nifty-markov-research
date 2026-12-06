Does a crash plan make the Monday-to-Friday strangle safer for its cost? NO. Measured as profit a year per rupee of worst run on daily
marks, the stop at twice the premium scored lower than the unprotected strangle in both halves (0.79 against 1.02 in 2019-2023, 1.07 against
1.55 from 2024), and so did the bought wing on the 271 weeks it could be priced (0.30 against 0.89 for the unprotected strangle on the same
weeks; 1.14 against 2.21), and so did the stop plus wing (0.38; 0.88). The wing could not be priced in 114 of 385 weeks, mostly the high-VIX
ones, so what it does in a crash is not measured here.

# Row 87 - a crash plan for row 77: a stop at twice the premium, and a bought wing

Terms are explained in plain words in GLOSSARY.md; new ones are explained where they first appear. Every rupee figure is after the discount broker's
charges and row 77's half-spread of Rs 0.05 a unit on every order, through row 77's own cost function, per lot of 65 units. This row is a
measurement with a bar. It is not new evidence that the strangle has an edge: every week in it was already read by rows 77, 79, 80 and 40.

What was tested. Row 77 sells a NIFTY strangle at the close of each week's first trading day: a put about 1.5 'moves' below the index and a
call 1.5 moves above it, on next week's contract. It buys both back at the close of the week's last trading day. A 'move' (sigma) is what
India VIX says NIFTY may travel by expiry. The trade made money in most weeks, but it lost Rs 23,981 a lot in the week of 9 March 2020, and
row 79 found it stood Rs 34,064 down at one mid-week close. Two crash plans were tested on the same weeks. THE STOP: buy both legs back at
the first mid-week close where the position shows a loss of twice the premium collected, or more. THE WING: also buy a cheaper put and call
1 move further out (2.5 moves from the index), so a crash past them costs no more; they are sold back with the sold legs. A plan 'helps'
only if it earns more profit a year per rupee of its worst run, measured at every daily close, than the unprotected strangle, in both
2019-2023 and 2024 on.

What happened. The stop fired in 6 of 385 weeks and booked more than holding on in 1 of them. It earned Rs +775 a week against Rs +953
unprotected, and its worst run on daily marks was larger (51,595 against 44,865 in 2019-2023, 34,135 against 34,113 from 2024). Both wings
traded on Monday in 271 weeks. On those weeks the wing cost about 40% of the premium in 2019-2023 and 33% from 2024. It cut the profit from
Rs +610 to Rs +235 a week, and the worst run on daily marks from Rs 16,900 to Rs 16,187. In the other 114 weeks no wing could be priced:
those are mostly the high-VIX weeks, including the worst week on record, so the wing's protection in a crash is not measured here.

## The bar, plan by plan

One row is one crash plan. Each pair of columns gives that plan's profit a year per rupee of worst run on daily marks, and the unprotected
strangle's on the same weeks, in one half; 'helps' is yes only if the plan is higher in both halves.

| plan           | weeks               |   2019-2023, plan |   2019-2023, unprotected |   2024 on, plan |   2024 on, unprotected | helps   |
|:---------------|:--------------------|------------------:|-------------------------:|----------------:|-----------------------:|:--------|
| stop           | all 385             |              0.79 |                     1.02 |            1.07 |                   1.55 | no      |
| wing           | 271 with both wings |              0.30 |                     0.89 |            1.14 |                   2.21 | no      |
| stop plus wing | 271 with both wings |              0.38 |                     0.89 |            0.88 |                   2.21 | no      |

What this table says: no plan clears the bar; each is lower than the unprotected strangle in both halves.

## The row, as registered (printed as written)

```
| 87 | A CRASH PLAN FOR ROW 77: a stop at twice the premium, and a bought wing (registered 2026-10-15 at the owner's
request; a risk-design measurement on weeks already read by rows 77, 79, 80 and 40, so it is not new evidence of an
edge) | row 77 'always trade' 1.5 sigma unchanged, rebuilt through 79_short_vol_book.py's comp_b() (row 79's daily
marks). STOP: buy both legs back at the first daily close from Tuesday to the day before exit whose running result after
cost is at or below -2 x the credit collected; otherwise exit as row 77. WING: also BUY, at Monday's close, the same
contract's put at the traded strike nearest S exp(-2.5 sigma) and call nearest S exp(+2.5 sigma) (1 sigma beyond the
sold strikes), sold back with the short legs; a week whose wing strike did not trade on Monday is reported apart
(counted), never dropped silently | as row 79 (data/options/nifty_daily_panel.csv.gz; India VIX and index as row 76) |
all row 77 weeks 2019-02 to 2026-09, with 2019-2023 and 2024 on shown apart | row 77's cost() on every leg (four legs
with the wing) | measurement with a bar: for each plan, profit a week, worst week and worst run on daily marks, and
profit per rupee of worst run against row 77 unprotected; a plan 'helps' if its profit per rupee of worst run is higher
in BOTH halves | not run | REGISTERED (2026-10-15), running |
```

## How the row was read, fixed before the first run

The row leaves 7 points open. Each was settled in the script before any result was computed:

1. Which closes the stop watches. 'From Tuesday to the day before exit' is read as every daily close after the entry close and before the
exit close. When Monday is a holiday the entry is Tuesday's close and the stop watches from Wednesday. A stopped week books the mark at the
stop close and stays flat after it.

2. When a wing 'did not trade'. A wing is the strike that traded on Monday, of the same contract and type, nearest its 2.5 sigma target,
strictly further out than the sold strike and within 100 points of the target. The 100 points are row 77's registered limit; 'strictly
further out' is row 76's wing test. If either side has no such strike, the week is a WING-MISSING week. Those weeks are counted and shown
apart. The two wing plans are graded on the weeks where both wings traded, against the unprotected strangle on those SAME weeks, so a
skipped crash week cannot flatter them.

3. How the wing is valued. Each wing leg is marked like the sold legs (row 79): that day's NSE close if it traded, else NSE's settlement
price, else row 77's formula (Black-Scholes at India VIX x 1.25, at least intrinsic value). Its charges are row 77's cost() with the buy
price first, as row 76 priced its wings.

4. STOP PLUS WING is not spelled out in the row. It is read as both rules at once: the stop watches the four-leg position's running result
after cost and fires at or below -2 x its own credit collected, which is the premium received for the two sold legs minus the premium paid
for the two wings. All four legs are closed at that close.

5. The halves. A week belongs to '2024 on' if it starts on or after 1 January 2024, as row 79 split it.

6. Profit per rupee of worst run is row 80's measure: the half's profit a year (its total divided by its calendar years) divided by its
worst run on daily marks. Higher is better: more profit for each rupee of the deepest fall.

7. Margin is an assumption, not the exchange's SPAN: naked strangle 11% of the contract value (row 77); with wings, the smaller of that and
the wider of the two wing widths x 65 plus 2% of the contract value (row 76). A stop does not lower margin.

Nothing was amended at review. Row 77's own TRAIN/TEST split went by expiry date; the split here goes by the week's start, which moves 1
week (2023-12-26, expiring 2024-01-04) from row 77's TEST into 2019-2023.

## Step zero: row 77 rebuilt to the paisa

One row is one check. 'result' is what this script got; 'same' must be yes before anything new is computed.

| check                                                                                             | result                                                  | same   |
|:--------------------------------------------------------------------------------------------------|:--------------------------------------------------------|:-------|
| row 77 'always trade' 1.5 sigma through comp_b(); published 385 weeks, Rs +953 a lot of 65        | 385 weeks, Rs +953; largest gap on any week Rs 0.0000   | yes    |
| every daily mark of the two sold legs equals row 79's comp_b() mark                               | 1,837 of 1,837 day-marks matched; largest gap Rs 0.0000 | yes    |
| the stop plan rebuilt straight from comp_b()'s marks and credit                                   | 385 weeks; largest gap Rs 0.0000                        | yes    |
| row 79's published marks: worst run on daily marks 44,865, worst week -23,981, worst mark -34,064 | 44,865; -23,981; -34,064                                | yes    |

What this table says: row 77 is rebuilt exactly as published, and the loop that adds the wing values the two sold legs exactly as row 79 did
on every day, so every difference below comes from the crash plan alone.

## The stop, on all 385 weeks

One row is one plan in one span, on all 385 weeks. 'Rs a week' is the average result per lot after cost. 't' is the luck-wobble (t-stat):
the average divided by how much luck alone moves it; above 2 is rarely luck. 'won' is the share of weeks that made money. 'worst week' is
the worst single week as booked. 'worst run on daily marks' is the largest fall of the running total, measured at every daily close (row
79's measure). 'profit a year per rupee of worst run' is the bar: higher is better. 'stops hit' counts weeks the stop fired. 'margin a lot'
is the assumed average margin.

| span      | plan        |   weeks |   Rs a week |    t | won   |   worst week, Rs |   worst run on daily marks, Rs |   profit a year, Rs |   profit a year per rupee of worst run | stops hit   |   margin a lot, Rs (assumed) |
|:----------|:------------|--------:|------------:|-----:|:------|-----------------:|-------------------------------:|--------------------:|---------------------------------------:|:------------|-----------------------------:|
| 2019-2023 | unprotected |     247 |        +905 | 4.50 | 83%   |          -23,981 |                         44,865 |             +45,836 |                                   1.02 | -           |                      107,109 |
| 2019-2023 | stop        |     247 |        +807 | 3.40 | 83%   |          -34,064 |                         51,595 |             +40,867 |                                   0.79 | 2           |                      107,109 |
| 2024 on   | unprotected |     138 |      +1,039 | 4.45 | 83%   |          -15,285 |                         34,113 |             +52,827 |                                   1.55 | -           |                      172,618 |
| 2024 on   | stop        |     138 |        +716 | 2.30 | 81%   |          -29,298 |                         34,135 |             +36,433 |                                   1.07 | 4           |                      172,618 |
| 2019-2026 | unprotected |     385 |        +953 | 6.20 | 83%   |          -23,981 |                         44,865 |             +48,161 |                                   1.07 | -           |                      130,590 |
| 2019-2026 | stop        |     385 |        +775 | 4.11 | 83%   |          -34,064 |                         51,595 |             +39,141 |                                   0.76 | 6           |                      130,590 |

What this table says: the stop does not help. Per rupee of worst run it earned 0.79 a year against 1.02 in 2019-2023 and 1.07 against 1.55
from 2024. It gave up profit and its worst week, Rs -34,064, is worse than the unprotected Rs -23,981.

The weeks the stop fired. One row is one week. 'stop close' is the close where the loss first reached twice the premium; 'NIFTY by then' is
the index move from the entry close; 'booked at the stop' is what buying back there booked; 'held to the last close' is what row 77 booked;
'the stop's effect' is the difference.

| week of    | stop close   |   premium collected, Rs |   NIFTY by then, % |   booked at the stop, Rs |   held to the last close, Rs |   the stop's effect, Rs |
|:-----------|:-------------|------------------------:|-------------------:|-------------------------:|-----------------------------:|------------------------:|
| 2020-03-09 | 2020-03-12   |                   2,424 |               -8.2 |                  -34,064 |                      -23,981 |                 -10,083 |
| 2022-02-21 | 2022-02-24   |                   3,575 |               -5.6 |                  -18,888 |                       -4,727 |                 -14,161 |
| 2024-06-03 | 2024-06-04   |                  12,249 |               -5.9 |                  -29,298 |                      +10,961 |                 -40,259 |
| 2024-11-11 | 2024-11-13   |                   1,514 |               -2.4 |                   -3,606 |                       -2,510 |                  -1,096 |
| 2025-03-17 | 2025-03-20   |                   1,869 |               +3.0 |                   -5,503 |                      -11,612 |                  +6,110 |
| 2026-07-06 | 2026-07-08   |                   1,440 |               -2.2 |                   -8,815 |                         +419 |                  -9,234 |

What this table says: the stop is rare, 6 weeks in 385, and it booked more than holding on in 1 of them. Each time it bought back at the
week's worst close. The two largest: the week of 2020-03-09 at Rs -34,064 against Rs -23,981 by the last close, and the week of 2024-06-03
at Rs -29,298 against Rs +10,961. A stop on daily closes buys back after the fall, when the options are dearest, and gives up any bounce
that follows.

## The wing, on the 271 weeks where both wings traded

One row is one plan in one span, on the 271 weeks where both wing strikes traded on Monday. The unprotected and stop rows are recomputed on
these same weeks, so the four plans are compared on identical weeks. Columns as above; 'margin a lot' uses the hedged assumption for the two
wing plans. 'profit a year' still divides by the half's full calendar years, so a week with no wing counts as zero for every plan here; that
is why the unprotected strangle scores lower here than on all weeks.

| span      | plan           |   weeks |   Rs a week |    t | won   |   worst week, Rs |   worst run on daily marks, Rs |   profit a year, Rs |   profit a year per rupee of worst run | stops hit   |   margin a lot, Rs (assumed) |
|:----------|:---------------|--------:|------------:|-----:|:------|-----------------:|-------------------------------:|--------------------:|---------------------------------------:|:------------|-----------------------------:|
| 2019-2023 | unprotected    |     149 |        +431 | 2.94 | 81%   |          -13,335 |                         14,715 |             +13,168 |                                   0.89 | -           |                      114,587 |
| 2019-2023 | stop           |     149 |        +431 | 2.94 | 81%   |          -13,335 |                         14,715 |             +13,168 |                                   0.89 | 0           |                      114,587 |
| 2019-2023 | wing           |     149 |         +93 | 0.93 | 77%   |           -6,791 |                          9,533 |              +2,842 |                                   0.30 | -           |                       47,358 |
| 2019-2023 | stop plus wing |     149 |        +120 | 1.28 | 77%   |           -6,791 |                          9,533 |              +3,669 |                                   0.38 | 4           |                       47,358 |
| 2024 on   | unprotected    |     122 |        +829 | 3.72 | 83%   |          -15,285 |                         16,900 |             +37,292 |                                   2.21 | -           |                      173,387 |
| 2024 on   | stop           |     122 |        +795 | 3.60 | 82%   |          -15,285 |                         17,996 |             +35,736 |                                   1.99 | 3           |                      173,387 |
| 2024 on   | wing           |     122 |        +409 | 2.26 | 76%   |          -11,743 |                         16,187 |             +18,384 |                                   1.14 | -           |                       67,062 |
| 2024 on   | stop plus wing |     122 |        +327 | 1.80 | 75%   |          -11,743 |                         16,708 |             +14,692 |                                   0.88 | 5           |                       67,062 |
| 2019-2026 | unprotected    |     271 |        +610 | 4.73 | 82%   |          -15,285 |                         16,900 |             +21,711 |                                   1.28 | -           |                      141,058 |
| 2019-2026 | stop           |     271 |        +595 | 4.64 | 82%   |          -15,285 |                         17,996 |             +21,157 |                                   1.18 | 3           |                      141,058 |
| 2019-2026 | wing           |     271 |        +235 | 2.39 | 76%   |          -11,743 |                         16,187 |              +8,366 |                                   0.52 | -           |                       56,228 |
| 2019-2026 | stop plus wing |     271 |        +213 | 2.21 | 76%   |          -11,743 |                         16,708 |              +7,581 |                                   0.45 | 9           |                       56,228 |

What this table says: on the weeks it could be priced the wing does not help. It cost about 40% of the premium collected in 2019-2023 and
33% from 2024. Profit fell from Rs +431 to Rs +93 a week in 2019-2023 and from Rs +829 to Rs +409 from 2024; the worst run on daily marks
fell from Rs 14,715 to Rs 9,533 and from Rs 16,900 to Rs 16,187. Per rupee of worst run: 0.30 against 0.89 in 2019-2023, 1.14 against 2.21
from 2024. The stop plus wing scores 0.38 and 0.88; its stop, set at twice the smaller net premium, fired in 9 weeks. Against row 77's
figures on all 385 weeks (1.02 and 1.55) both wing plans are also lower in both halves, so the verdict does not hang on which weeks they are
compared on.

## The 114 weeks with no wing, shown apart

One row is one calendar year. 'weeks with no wing' counts weeks where at least one wing strike had no traded price on Monday within 100
points of its target; 'India VIX' is the average at the entry close in those weeks, with the other weeks' average beside it; then what the
unprotected strangle and the stop booked in those weeks.

|   year | weeks with no wing   | India VIX, those weeks   |   India VIX, other weeks | unprotected, total Rs   | unprotected, worst week Rs   | worst mid-week mark, Rs   | stop, total Rs   |
|-------:|:---------------------|:-------------------------|-------------------------:|:------------------------|:-----------------------------|:--------------------------|:-----------------|
|   2019 | 12 of 47             | 20.7                     |                     15.3 | +11,751                 | -687                         | -2,280                    | +11,751          |
|   2020 | 38 of 51             | 30.7                     |                     17.2 | +79,710                 | -23,981                      | -34,064                   | +69,626          |
|   2021 | 20 of 48             | 22.1                     |                     15.7 | +23,150                 | -4,639                       | -2,341                    | +23,150          |
|   2022 | 28 of 50             | 22.2                     |                     16.6 | +44,772                 | -4,931                       | -18,888                   | +30,611          |
|   2023 | 0 of 51              | -                        |                     12.6 | -                       | -                            | -                         | -                |
|   2024 | 6 of 49              | 20.5                     |                     14.1 | +11,512                 | -4,678                       | -29,298                   | -28,747          |
|   2025 | 4 of 51              | 19.4                     |                     13.1 | +11,044                 | -3,236                       | -3,623                    | +11,044          |
|   2026 | 6 of 38              | 23.7                     |                     14.1 | +19,594                 | -526                         | -5,712                    | +19,594          |

What this table says: the weeks with no wing are the nervous weeks (India VIX 24.7 on average against 14.3). They hold 3 of the unprotected
strangle's ten worst weeks including the worst (2020-03-09), and 5 of its ten worst mid-week marks. The strangle earned Rs +1,768 a week in
them against Rs +610 in the others. Why no wing: in 176 of the 185 missing wing sides the target strike lay outside the band of strikes the
project's NSE file stores (it keeps only strikes near the index), so whether it traded cannot be read from this file; in the other 9 the
strike was stored and nothing within 100 points traded. So the wing's effect in exactly the weeks it was bought for is not measured here.

## By year

One row is one calendar year (by the week's start; 2019 starts in February and 2026 ends in September). Each column is the sum of that
plan's weekly results, rupees per lot. The first two columns cover all weeks; the next three only the weeks where both wings traded.

|   year |   unprotected |    stop |   unprotected, wing weeks |    wing |   stop plus wing |
|-------:|--------------:|--------:|--------------------------:|--------:|-----------------:|
|   2019 |       +29,254 | +29,254 |                   +17,503 |  +4,060 |           +4,060 |
|   2020 |       +74,421 | +64,337 |                    -5,289 |  -4,084 |           -4,084 |
|   2021 |       +45,701 | +45,701 |                   +22,551 |  +7,519 |           +7,519 |
|   2022 |       +51,039 | +36,878 |                    +6,268 |      +3 |           +2,742 |
|   2023 |       +23,213 | +23,213 |                   +23,213 |  +6,370 |           +7,663 |
|   2024 |       +35,355 |  -6,000 |                   +23,843 |  +9,694 |           +6,165 |
|   2025 |       +52,482 | +58,591 |                   +41,438 | +20,428 |          +26,086 |
|   2026 |       +55,494 | +46,259 |                   +35,899 | +19,757 |           +7,612 |

What this table says: the stop earned less than the unprotected strangle in 4 of 8 years and the same in 3; the wing earned less than the
unprotected strangle on the same weeks in 7 of 8 years.

## Margin, and what it means on the test capital

Margin is an assumption, not the exchange's SPAN figure. Naked, 11% of the contract value: about Rs 167,412 a lot at the last week's index
(NIFTY 23,414, week of 2026-09-21). With the wings, the wider wing width x 65 plus 2% of the contract value: about Rs 56,439 a lot in the
last week the wings traded (week of 2026-09-21). The stop does not change margin.

One row is one plan on one set of weeks. 'worst run' is on daily marks, 2019-2026. 'risk-managed lots' is the most whole lots whose worst
run stays within 20% of the test capital, and never more than the margin above allows; 'set by' says which of the two limits it. 'all-in lots' is
the most the margin allows. Both are sized on the whole record, in-sample. The wing-week rows leave out the weeks with no wing, the riskiest
ones, which flatters every plan in them.

| weeks              | plan           |   worst run, one lot, Rs |   risk-managed lots | set by    |   Rs a week at risk-managed |   worst run at risk-managed, Rs |   all-in lots |   Rs a week all-in | worst run all-in, % of capital   |
|:-------------------|:---------------|-------------------------:|--------------------:|:----------|----------------------------:|--------------------------------:|--------------:|-------------------:|:---------------------------------|
| all 385 weeks      | unprotected    |                   44,865 |                   4 | worst run |                      +3,813 |                         179,459 |             5 |             +4,766 | 22%                              |
| all 385 weeks      | stop           |                   51,595 |                   3 | worst run |                      +2,324 |                         154,785 |             5 |             +3,873 | 26%                              |
| the 271 wing weeks | unprotected    |                   16,900 |                   5 | margin    |                      +3,052 |                          84,502 |             5 |             +3,052 | 8%                               |
| the 271 wing weeks | stop           |                   17,996 |                   5 | margin    |                      +2,974 |                          89,981 |             5 |             +2,974 | 9%                               |
| the 271 wing weeks | wing           |                   16,187 |                  12 | worst run |                      +2,823 |                         194,241 |            17 |             +3,999 | 28%                              |
| the 271 wing weeks | stop plus wing |                   16,708 |                  11 | worst run |                      +2,345 |                         183,791 |            17 |             +3,623 | 28%                              |

What this table says: on all 385 weeks the unprotected strangle carries 4 lots at the risk-managed size (Rs +3,813 a week) and the stop 3
(Rs +2,324), because the stop's worst run is deeper. On the 271 wing weeks the unprotected strangle is held to 5 lots by margin, while the
wing's lower margin lets it carry 12; at those sizes the wing earns Rs +2,823 a week against Rs +3,052, with a worst run of Rs 194,241
against Rs 84,502.

## How each daily mark was priced

One row is one kind of leg at one kind of close: 'mid-week' is every close between entry and exit, 'exit' the week's last close. The columns
count how the mark was priced: NSE's close where the option traded, NSE's settlement price where it did not, or row 77's formula where the
strike had left the band the file stores.

| leg            |   NSE close |   settlement |   formula |
|:---------------|------------:|-------------:|----------:|
| sold, mid-week |        2067 |            0 |        67 |
| sold, exit     |         734 |            0 |        36 |
| wing, mid-week |        1412 |            3 |        91 |
| wing, exit     |         478 |            1 |        63 |

What this table says: the sold legs' mid-week counts are row 79's (2,067 / 0 / 67). The wings needed the formula for 154 marks; all of them
were for a strike out of the money, which the formula valued at Rs 0.14 a unit at the median and Rs 3.68 at most. Row 29 found that Black-
Scholes off India VIX is biased, so formula marks are the least reliable ones here. Putting the 0.15% STT on the wing's closing sale instead
of its purchase would move any week by at most Rs 10.

## What this measurement says

1. The stop at twice the premium does not make the strangle safer for its cost: per rupee of worst run it is lower in both halves. It fired
in 6 weeks in 385, each time at the week's worst close, and holding to the week's last close booked more 5 times out of 6. Watching daily
closes, a stop buys back after the fall, when the options are dearest.

2. The wing, on the 271 weeks it could be priced, cost about 40% of the premium in 2019-2023 and 33% from 2024. Over 2019-2026 it cut the
profit from Rs +610 to Rs +235 a week and the worst run on daily marks from Rs 16,900 to Rs 16,187. By the row's bar it does not help (lower
in both halves), and the stop plus wing does not either (lower in both halves).

3. The wing's real test is missing. In 114 of 385 weeks, the nervous ones (India VIX 24.7 on average) that hold 3 of the ten worst weeks,
the worst among them, no wing could be priced: 176 of the 185 missing wing strikes lie outside the strikes this file stores. Measuring the
wing in a crash needs a file with the whole option chain, or a new registered row that prices the missing wings by formula and says so.

4. On the test capital the wing's lower margin lets the trader carry more lots on the weeks it could be priced (12 against 5), but at those sizes
it earned less a week (Rs +2,823 against Rs +3,052) for a deeper worst run (Rs 194,241 against Rs 84,502), and those weeks leave out the
riskiest ones.

5. All of this is on paper, on weeks already read by rows 77, 79, 80 and 40, so it is not new evidence that the strangle earns money. It is
a measurement of what the data says, not advice.
