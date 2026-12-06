Is it working after cost? NO: it earns Rs 259 a week per lot of 20 over 138 weeks; TEST (2025 on) Rs +867 a week, t +2.63; TRAIN (2023-24) Rs -658; worst run Rs 60,755 a lot.

# Row 86 - sell Monday, buy back Friday: the 1.5-move strangle on SENSEX weekly options (BSE)

Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. Every rupee figure is after
The discount broker's charges at BSE's rate (costs.option_round_trip_bse) and a stated half-spread of Rs 0.20 a unit on every order, per lot of 20
units unless it says otherwise.

What was tested. Row 77's NIFTY trade, copied to SENSEX on BSE, the index that still lists weekly options. Each week, at the close of its
first trading day, sell a strangle (a put below the market and a call above it, both sold) on next week's SENSEX contract, and buy both back
at the close of the week's last trading day, so no weekend is held. The strikes sit 1.5 'moves' from the price level, where the move is what
the at-the-money straddle (the call plus the put at the strike nearest the market) says SENSEX may travel by expiry.

What happened. 138 weeks were traded from 2023-08-07 to 2026-07-31. The trade earns Rs 259 a week per lot of 20 after cost. TEST (2025-01
on, 83 weeks): Rs +867 a week, t +2.63. TRAIN (to 2024-12, 55 weeks): Rs -658 a week, t -0.60. The t-stat, the luck-wobble, is how many
times bigger the average is than chance alone moves it. The worst week lost Rs 31,561; the worst run (the largest fall from a high point of
the running total to a later low) was Rs 60,755 a lot.

What it means. Row 86 FAILS its gate (TRAIN is not above zero). TEST alone clears its bar, but the gate also asks TRAIN to be above zero,
and on SENSEX's 2023-24 weeks the sale lost money. Row 77's NIFTY original was above zero in both halves with t near 4.5
(results/77_monday_friday_strangle.md); SENSEX does not confirm it. Before 2025 next week's SENSEX contract barely traded on a Monday (see
'How busy'), so TRAIN rests on thin prices; that is a reason for caution about TRAIN, not a reason to set it aside: the gate is as
registered.

## The rule, as registered (row 86, printed as written)

```
ROADMAP ROW 86, AS REGISTERED 2026-10-15 BEFORE ANY SENSEX OPTION PRICE WAS READ FOR IT (printed as written)
| 86 | ROW 77'S RULE ON SENSEX WEEKLY OPTIONS (BSE), the replication on an index that still lists weekly expiries
today (registered 2026-10-15 at the owner's request, before any SENSEX option price was read for it; row 70 used the
same BSE files only for the 15:00 to 15:29 straddle) | row 82's rule exactly: for every calendar week, at the close of
the week's first trading day SELL the nearest listed SENSEX expiry falling after the week's calendar Friday; F = K +
call - put at the strike traded that day where call minus put is smallest in size; move m = (that strike's call + put)
/ (0.7979 x F); put at the traded strike nearest F exp(-1.5 m), call nearest F exp(+1.5 m), no distance cap; BUY BACK
both at the close of the week's last trading day (BSE close if traded, else settlement; a strike absent from the file:
Black-Scholes at the entry move scaled to the days left x 1.25, at least intrinsic); a week whose last trading day is
under 3 calendar days after its first is skipped; both legs or no trade | BSE F&O daily files on disk,
data/options/sensex/bse/ (BhavCopy_BSE_FO_..._YYYYMMDD files from 2024-01 and the older zips; read through row 70's
loaders where they fit); lot of 20, row 70's | every week the files cover; TRAIN to 2024-12, TEST 2025-01 on (the
Tuesday-expiry era of NIFTY starts 2025-09; SENSEX's own expiry weekday is whatever BSE listed) |
costs.option_round_trip_bse on each leg plus a STATED half-spread of Rs 0.20 a unit each way, break-even reported |
TEST profit per week after cost above zero with t above 2 AND TRAIN above zero; worst week, worst run, by quarter
reported; India VIX's sigma in place of the straddle move reported beside, not graded | not run | REGISTERED
(2026-10-15), running |
```

How its words were applied, fixed in the script before any result was read (none changes the rule): a week runs Monday to Sunday and its
trading days are the dates of BSE's files; a contract is 'listed' if the day's file has a row for it; 'traded' means contracts traded above
zero; prices are BSE's close; a tie between strikes goes to the lower strike. F, the parity forward, is the price level the options
themselves imply (strike + call - put). Settlement: the UDiFF files' settlement price (SttlmPric); the 2023 zips have no such column, so an
untraded contract's 'Close' there is used and counted apart. The formula for a strike absent from the exit file is row 77's bs_price,
imported unchanged (Black-Scholes, no interest, at least intrinsic value and one 0.05 tick), at the exit day's parity forward of the same
expiry, with the entry move scaled to the days left x 1.25. TRAIN or TEST is decided by the expiry date (row 77's convention); the split by
sale date is shown beside the graded table.

AMENDED AT REVIEW (2026-10-15, after the first run, before this report was written). The first run looked a buyback up by the expiry date
the sale-day file gave the contract. BSE re-dated contracts when SENSEX's expiry moved from Friday to Tuesday: the 2025-01-10 contracts sold
on 2024-12-30 appear in the 2025-01-03 file as 2025-01-07, under the same BSE instrument id (FinInstrmId; all 34 of that expiry's contracts
checked). The first run therefore found 'no strike' and priced those buybacks by the formula, although the contracts traded that day.
Amended: when no row of the sale-day expiry, type and strike exists, the exit file's row with the same instrument id is used (UDiFF files
only; the 2023 zips carry no id). The rule is unchanged; this is the registered buyback of the same contract.

Weeks changed: 1 (2024-12-30: Rs +6,164 amended against Rs +1,849 first run). First run: TRAIN Rs -658 a week (t -0.60), TEST Rs +815 (t
+2.52); amended: TRAIN Rs -658 (t -0.60), TEST Rs +867 (t +2.63). The verdict is the same either way: FAIL.

## Which weeks were traded

One row is a group of calendar weeks: all of them, those traded, and those skipped for each reason. Columns: how many weeks in all, in TRAIN
(to 2024-12) and in TEST (2025-01 on).

| weeks                                                                              |   all |   TRAIN |   TEST |
|:-----------------------------------------------------------------------------------|------:|--------:|-------:|
| every calendar week the files touch                                                |   157 |      73 |     84 |
| traded                                                                             |   138 |      55 |     83 |
| skipped: last trading day under 3 calendar days after the first                    |     3 |       2 |      1 |
| skipped: no strike with both call and put traded on the entry day                  |    15 |      15 |      0 |
| skipped: the week's first trading day has no BSE file (before the download begins) |     1 |       1 |      0 |

What this table says: 138 of 157 (88%) weeks were traded, each with both legs. The 3 short weeks skipped by the rule are holiday weeks (week
of 2024-01-22, 2024-03-25, 2025-04-14). Weeks lost for want of a traded strike: 15.

The 15 weeks with no strike whose call and put both traded on the sale day (so no F, and by the rule no trade) are all in 2023, 2024, when
next week's SENSEX contract barely traded on a Monday: week of 2023-09-11, 2023-12-25, 2024-01-29, 2024-02-26, 2024-04-01, 2024-05-27,
2024-06-03, 2024-07-01, 2024-07-08, 2024-07-22, 2024-07-29, 2024-08-05, 2024-08-12, 2024-09-02, 2024-10-07.

Weekend sessions: NSE traded on 6 weekend days with no BSE file on disk (2023-11-12, 2024-01-20, 2024-03-02, 2024-05-18, 2025-02-01,
2026-02-01; Muhurat, special and Budget-day sessions: BSE's download fetched weekdays only). Trading days are the files' dates, so those
weeks were bought back on their Friday.

## How busy next week's contract was on the sale day

One row is a calendar year of sale days. Columns: weeks, weeks traded, weeks skipped because no strike of next week's contract had both its
call and its put traded that day, and the middle week's count of strikes of that contract whose call (put) traded on the sale day, all weeks
with a contract.

|   year |   weeks |   weeks traded |   skipped, no traded call-put pair |   median traded call strikes |   median traded put strikes |
|-------:|--------:|---------------:|-----------------------------------:|-----------------------------:|----------------------------:|
|   2023 |      22 |             19 |                                  2 |                            9 |                           8 |
|   2024 |      53 |             38 |                                 13 |                           10 |                           9 |
|   2025 |      52 |             51 |                                  0 |                           60 |                          53 |
|   2026 |      30 |             30 |                                  0 |                           61 |                          54 |

What this table says: before 2025 next week's SENSEX contract traded at few strikes on a Monday, so some weeks could not be traded at all
and the closes the others were sold and bought at rest on few deals; from 2025 it traded at dozens of strikes.

## The graded result: the registered move

One row is a set of weeks. Columns: weeks traded; average profit a week per lot of 20 after cost; the luck-wobble (t, the average divided by
its standard error); share of weeks that made money; the worst week; the total; and the break-even half-spread, the Rs a unit paid on each
of the four orders a week at which the average would be zero (the stated one is Rs 0.20).

| weeks                     |   weeks traded |   Rs a week per lot of 20 |   luck-wobbles (t) | weeks that made money   |   worst week, Rs |   total, Rs | break-even half-spread, Rs a unit   |
|:--------------------------|---------------:|--------------------------:|-------------------:|:------------------------|-----------------:|------------:|:------------------------------------|
| TRAIN, to 2024-12         |             55 |                      -658 |             -0.600 | 62%                     |          -31,561 |     -36,170 | none: loses before any spread       |
| TEST, 2025-01 on (graded) |             83 |                      +867 |              2.630 | 77%                     |          -12,973 |     +71,968 | 11.04                               |
| all weeks                 |            138 |                      +259 |              0.540 | 71%                     |          -31,561 |     +35,798 | 3.44                                |
| since 2024                |            119 |                      +613 |              1.290 | 73%                     |          -31,561 |     +72,932 | 7.86                                |

What this table says: TEST does not clear the gate (above zero with t above 2, and TRAIN above zero): Rs +867 a week at t +2.63, against
TRAIN's Rs -658. Verdict: FAIL.

Split by sale date instead of expiry date (not graded): 2 weeks move (2024-12-23, 2024-12-30, sold in late December 2024 on a 2025
contract); TRAIN Rs -478 a week (t -0.45), TEST Rs +778 (t +2.36). The verdict is the same.

One row is one leg of the strangle in one half, descriptive only (the rule trades both legs or none). Columns as above, plus how far the
sold strike sat from F and how far the rule's target (1.5 moves) sat, middle week's values, in percent.

| half and leg   |   weeks |   Rs a week per lot of 20 |   luck-wobbles (t) | weeks that made money   |   worst week, Rs |   median distance from F, % |   median target (1.5 moves), % |
|:---------------|--------:|--------------------------:|-------------------:|:------------------------|-----------------:|----------------------------:|-------------------------------:|
| TRAIN, put     |      55 |                      -626 |             -0.580 | 73%                     |          -34,062 |                      -1.720 |                         -3.340 |
| TRAIN, call    |      55 |                       -31 |             -0.050 | 64%                     |          -16,348 |                       1.920 |                          3.340 |
| TEST, put      |      83 |                      +524 |              1.790 | 77%                     |          -10,766 |                      -2.990 |                         -3.030 |
| TEST, call     |      83 |                      +344 |              1.750 | 82%                     |          -13,922 |                       3.040 |                          3.030 |

What this table says: in TEST the put made Rs +524 a week and the call Rs +344; in TRAIN the put made Rs -626 and the call Rs -31. Each leg
pays its own charges and spread. In TRAIN the sold strikes sat much nearer the money than the target: the target strike had often not
traded, and the rule ('nearest traded strike, no distance cap') then sells the nearest one that did.

## Beside it, not graded: India VIX's sigma in place of the straddle's move

One row is one way of setting the distance, in one half. India VIX is NIFTY's volatility index, so its sigma (VIX/100 x the square root of
calendar days to expiry over 365) is a borrowed yardstick for SENSEX. Columns as above, plus the middle week's distance of the strikes from
F (1.5 moves) in percent.

| move and weeks                    |   weeks |   Rs a week per lot of 20 |   luck-wobbles (t) | weeks that made money   |   worst week, Rs |   median 1.5 moves, % of F |
|:----------------------------------|--------:|--------------------------:|-------------------:|:------------------------|-----------------:|---------------------------:|
| registered move (straddle), TRAIN |      55 |                      -658 |             -0.600 | 62%                     |          -31,561 |                      3.340 |
| registered move (straddle), TEST  |      83 |                      +867 |              2.630 | 77%                     |          -12,973 |                      3.030 |
| registered move (straddle), all   |     138 |                      +259 |              0.540 | 71%                     |          -31,561 |                      3.240 |
| India VIX sigma, TRAIN            |      53 |                      -919 |             -0.800 | 60%                     |          -31,561 |                      3.420 |
| India VIX sigma, TEST             |      83 |                    +1,039 |              3.540 | 80%                     |          -10,076 |                      3.210 |
| India VIX sigma, all              |     136 |                      +276 |              0.570 | 72%                     |          -31,561 |                      3.300 |

What this table says: with India VIX's sigma the TEST result is Rs +1,039 a week (t +3.54) against the registered Rs +867 (t +2.63); TRAIN
Rs -919 against Rs -658. The two picked the same two strikes in 57 of 136 (42%) common weeks. Weeks the VIX arm could not trade because
India VIX had no close that day: 2.

## By year and by quarter

One row is a calendar year of sale dates (2023 starts in August, 2026 ends in July), then two recent windows. Columns: weeks traded, average
a week, luck-wobbles, share of winning weeks, worst week and the year's total, per lot of 20.

| year       |   weeks |   Rs a week per lot of 20 |   luck-wobbles (t) | weeks that made money   |   worst week, Rs |   total, Rs |
|:-----------|--------:|--------------------------:|-------------------:|:------------------------|-----------------:|------------:|
| 2023       |      19 |                    -1,954 |             -1.070 | 58%                     |          -21,023 |     -37,134 |
| 2024       |      38 |                      +260 |              0.200 | 66%                     |          -31,561 |      +9,891 |
| 2025       |      51 |                      +878 |              2.140 | 82%                     |          -12,973 |     +44,779 |
| 2026       |      30 |                      +609 |              1.080 | 67%                     |           -9,425 |     +18,262 |
| since 2024 |     119 |                      +613 |              1.290 | 73%                     |          -31,561 |     +72,932 |
| since 2025 |      81 |                      +778 |              2.360 | 77%                     |          -12,973 |     +63,041 |

What this table says: 3 of 4 calendar years ended above zero; since 2025 the trade made +778 a week.

One row is a calendar quarter of sale dates. Columns: weeks traded, average a week, share of winning weeks, worst week, the quarter's total,
and the weekday of the contracts sold (with counts).

| quarter   |   weeks |   Rs a week per lot of 20 | weeks that made money   |   worst week, Rs |   total, Rs | expiry weekday sold   |
|:----------|--------:|--------------------------:|:------------------------|-----------------:|------------:|:----------------------|
| 2023Q3    |       7 |                      -967 | 71%                     |          -21,023 |      -6,769 | Fri 7                 |
| 2023Q4    |      12 |                    -2,530 | 50%                     |          -13,332 |     -30,365 | Fri 12                |
| 2024Q1    |       9 |                      +659 | 56%                     |           -4,887 |      +5,930 | Fri 7, Thu 2          |
| 2024Q2    |      10 |                    +2,960 | 70%                     |           -5,641 |     +29,595 | Fri 10                |
| 2024Q3    |       7 |                    -1,543 | 57%                     |          -31,561 |     -10,800 | Fri 7                 |
| 2024Q4    |      12 |                    -1,236 | 75%                     |          -18,088 |     -14,834 | Fri 10, Thu 2         |
| 2025Q1    |      12 |                      +158 | 75%                     |          -12,973 |      +1,893 | Tue 12                |
| 2025Q2    |      13 |                    +1,940 | 77%                     |           -2,895 |     +25,219 | Tue 13                |
| 2025Q3    |      13 |                      +253 | 85%                     |           -6,161 |      +3,292 | Tue 7, Thu 5, Wed 1   |
| 2025Q4    |      13 |                    +1,106 | 92%                     |           -2,482 |     +14,375 | Thu 12, Wed 1         |
| 2026Q1    |      13 |                      -724 | 54%                     |           -9,425 |      -9,414 | Thu 12, Wed 1         |
| 2026Q2    |      13 |                    +2,014 | 85%                     |              -79 |     +26,182 | Thu 12, Wed 1         |
| 2026Q3    |       4 |                      +374 | 50%                     |           -1,710 |      +1,495 | Thu 4                 |

What this table says: 8 of 13 quarters ended above zero; the worst quarter was 2023Q4 (Rs -30,365) and the best 2024Q2 (Rs +29,595).

## The worst weeks and the worst run

One row is one of the five worst weeks. Columns: the week, sale and buyback days, the contract's expiry, how far the price level F moved
from sale to buyback, the two strikes, the premium collected for the lot, the result after cost, and how each buyback was priced.

| week of    | sold       | bought back   | expiry     |   F moved, % | put / call strike   |   credit, Rs |   Rs per lot of 20 | buyback priced by                          |
|:-----------|:-----------|:--------------|:-----------|-------------:|:--------------------|-------------:|-------------------:|:-------------------------------------------|
| 2024-09-30 | 2024-09-30 | 2024-10-04    | 2024-10-11 |       -3.190 | 84,000 / 87,100     |       11,928 |            -31,561 | close (traded) / settlement (untraded)     |
| 2023-09-18 | 2023-09-18 | 2023-09-22    | 2023-09-29 |       -2.350 | 67,300 / 69,000     |        5,257 |            -21,023 | 2023 zip close (untraded) / close (traded) |
| 2024-11-11 | 2024-11-11 | 2024-11-14    | 2024-11-22 |       -2.500 | 78,700 / 80,800     |       13,299 |            -18,088 | settlement (untraded) / close (traded)     |
| 2024-12-16 | 2024-12-16 | 2024-12-20    | 2024-12-27 |       -4.580 | 78,900 / 85,000     |        3,615 |            -18,039 | close (traded) / close (traded)            |
| 2023-10-23 | 2023-10-23 | 2023-10-27    | 2023-11-03 |       -1.250 | 64,600 / 66,000     |        8,379 |            -13,332 | close (traded) / close (traded)            |

What this table says: the worst week lost Rs 31,561 a lot of 20, about what 122 average weeks earn. In all five the price level F fell
between sale and buyback, by 1.2% to 4.6%: the sold put was the losing side.

Worst run: Rs 60,755 a lot of 20, from the high point before the week sold 2023-09-04 to the low after the week bought back 2024-02-16 (20
weeks), measured at Friday closes only. Row 79 found that marking row 77 at every daily close raised its worst run by about a third, so the
mid-week worst here is likely deeper.

## How the buybacks were priced

One row is one way a buyback price was found. Columns: how many legs (two a week) were priced that way, registered move and India VIX arm.

| priced by                                                                           |   legs, registered move |   legs, India VIX arm |
|:------------------------------------------------------------------------------------|------------------------:|----------------------:|
| close (traded)                                                                      |                     265 |                   264 |
| settlement (untraded)                                                               |                       7 |                     5 |
| 2023 zip close (untraded)                                                           |                       1 |                     1 |
| formula (strike absent)                                                             |                       3 |                     2 |
| formula (row without a price)                                                       |                       0 |                     0 |
| of these, found under a re-dated expiry (same BSE instrument id; amended at review) |                       2 |                     2 |

What this table says: 265 of 276 (96%) buybacks of the registered arm used a traded close; the rest used the settlement price or the
formula. The exit day's price level came from: parity forward, same expiry 137, BSE underlying price 1.

## SENSEX's expiry weekday, as found in the files

One row is a calendar quarter of expiry dates. Columns: how many SENSEX expiries in the files fall on each weekday, then for the contracts
the rule sold the middle number of calendar days from sale to expiry and from buyback to expiry.

| quarter   |   Tue |   Wed |   Thu |   Fri | median days, sale to expiry   | median days, buyback to expiry   |
|:----------|------:|------:|------:|------:|:------------------------------|:---------------------------------|
| 2023Q3    |     0 |     0 |     0 |     9 | 11                            | 7                                |
| 2023Q4    |     0 |     0 |     0 |    13 | 11                            | 7                                |
| 2024Q1    |     0 |     0 |     3 |    10 | 11                            | 7                                |
| 2024Q2    |     0 |     0 |     0 |    13 | 11                            | 7                                |
| 2024Q3    |     0 |     0 |     0 |    13 | 11                            | 7                                |
| 2024Q4    |     0 |     0 |     2 |    12 | 11                            | 7                                |
| 2025Q1    |    12 |     0 |     0 |     6 | 8                             | 4                                |
| 2025Q2    |    13 |     0 |     0 |     0 | 8                             | 4                                |
| 2025Q3    |     9 |     0 |     4 |     0 | 8                             | 4                                |
| 2025Q4    |     0 |     2 |    11 |     0 | 10                            | 6                                |
| 2026Q1    |     0 |     2 |    12 |     0 | 10                            | 6                                |
| 2026Q2    |     0 |     1 |    12 |     0 | 10                            | 6                                |
| 2026Q3    |     0 |     0 |    12 |     0 | 10                            | 6                                |
| 2026Q4    |     0 |     0 |     1 |     0 | -                             | -                                |

What this table says: SENSEX's weekly contracts expired on Fridays until 2025-01-03, on Tuesdays from 2025-01-07 to 2025-08-26, and on
Thursdays from 2025-09-04 (counting only contracts seen in a file on their own expiry day); the Thursdays before 2025 and the Wednesdays
after are holiday shifts. The 5 later Friday dates in the table (2025-01-10, 2025-01-17, 2025-01-31, 2025-02-07, 2025-03-28) belong to
contracts listed before the switch that appear under a Friday date only in files up to 2024-12-31, after which they vanish as BSE moved its
weeklies to Tuesdays (checked by instrument id for 2025-01-10, re-dated 2025-01-07). The contracts the rule sold expired on: Friday 53,
Thursday 49, Tuesday 32, Wednesday 4 (as dated on the sale day). The rule follows each change by itself (the first expiry after the week's
Friday); the last two columns show the days each era left to the sold contract.

## Data checks

- Files: 738 trading days, 2023-08-01 to 2026-07-31: 102 BSE zips (2023) and 636 UDiFF CSVs (2024 on), read with sensex_loader's own parsers
  (SENSEX index options only: not SENSEX50, BANKEX or futures). Every weekday with no file is a day NSE was also shut. Duplicate contract
  rows dropped: 0.

- UDiFF untraded rows: BSE's close equals its settlement price (SttlmPric) on 48.8% of 47,295 rows (2024 59%, 2025 45%, 2026 51%); the
  rule's 'settlement' is SttlmPric, used as written.

- 2023 zips: no settlement column. An untraded contract's Close equals its own previous-day Close on 3.2% of 948 such rows (a carried price
  where it does).

- UDiFF underlying price: days with more than one value 0 (it is one SENSEX level a day).

- Weeks in which the sold expiry passed over an expiry seen in other files but missing from the sale day's file: 3: week of 2024-01-29 sold
  2024-02-23, passing 2024-02-09;2024-02-16; week of 2024-12-30 sold 2025-01-10, passing 2025-01-07; week of 2026-01-05 sold 2026-01-15,
  passing 2026-01-14. In 2024-01 BSE's Monday file listed only that week's and the month's contracts (that week had no traded call-put pair
  and was skipped); the 2025 and 2026 cases are contracts BSE re-dated after the sale day (Friday to Tuesday expiries; a Thursday holiday).

- Lot: BSE's files first show a 20-unit lot on 2024-12-02 (10 units before); every figure here is per 20 units, as registered (row 70's
  lot), so a 2023-2024 lot of 10 earned half of each figure.

- Prices are BSE's daily close, not quotes; no SENSEX bid or ask exists in the project, so the half-spread is stated (Rs 0.20 a unit), not
  measured. Margin is an assumption, not a SPAN calculation.

## On the test capital

Margin assumed 11% of the notional for the naked strangle (row 77's assumption): 0.11 x 20 x F, Rs 170,215 a lot on average. Profit per week
below is the all-weeks average; the worst run is on Friday closes, all weeks in date order.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots of 20 whose worst run on record stays at or under 20% of
capital; 'all-in' is the most the margin allows.

| size         |   lots of 20 |   margin needed, Rs |   profit per week, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------------:|--------------------:|----------------------:|-----------------------:|---------------------------------:|
| risk-managed |            3 |             510,646 |                  +778 |               -182,266 |                               18 |
| all-in       |            5 |             851,076 |                +1,297 |               -303,776 |                               30 |

What this table says: at the risk-managed size of 3 lots it makes about Rs +778 per week and the worst run on record would have cost Rs
182,266; all-in at 5 lots the same run costs Rs 303,776, 30% of the capital.

These sizes are arithmetic only: the trade failed its gate, so no size is recommended.

## Summary

1. Verdict: FAIL. TEST Rs +867 a week per lot of 20 after cost, t +2.63 over 83 weeks; TRAIN Rs -658, t -0.60 over 55 weeks. Break-even
half-spread over all weeks Rs 3.44 a unit (stated 0.20).

2. Worst week Rs -31,561; worst run Rs 60,755 a lot, Friday closes only.

3. India VIX's sigma instead of the straddle's move (not graded): TEST Rs +1,039 (t +3.54), TRAIN Rs -919 (t -0.80).

4. Coverage: 138 of 157 (88%) calendar weeks from 2023-08-01 to 2026-07-31 traded; the rest skipped as listed above.

Trade-by-trade records: results/86_weeks.csv (registered move) and results/86_weeks_vix.csv (India VIX arm), one row per calendar week,
skipped weeks with their reason.
