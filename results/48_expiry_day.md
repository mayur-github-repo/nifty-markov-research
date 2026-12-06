Does selling the straddle on expiry day make money on REAL prices, after cost? YES. It earns about Rs 35,514 a month on the test capital at 4 lots; worst day Rs 101,974 (10%), worst run Rs 155,669 (16%).

But that is at each day's first traded print. On the 46 expiry days with one-minute prices the straddle was 14.5% cheaper one minute later;
carried over, the test half would keep about Rs +387 a lot a day at t 0.53, which is not proof. PASS on the registered rule, NOT CONFIRMED
as a tradeable edge.

# Step 48 - the expiry-day short straddle on real traded option prices, after cost

What was tested. On 378 weekly expiry days since February 2019 (the day that week's options stop trading and are paid out in cash), sell one
at-the-money NIFTY call and one put (the strike nearest the index) at the first price each traded that morning, and hold both to settlement
(NSE's official closing level of the index that afternoon, which fixes the payout). This pair is a short straddle: you keep both premiums
and pay out how far the index finished from the strike. Prices are NSE's real traded prices, not a formula.

What happened. After the discount broker's charges and Rs 75 a day of bid-ask spread, the test half (2024 on, 124 days) made Rs +2,076 a lot per
expiry day, positive on 86 of 124 (69%), at a t-stat of 2.79 (the average divided by its luck-wobble; above 2 is hard to get by chance). The
train half (2019-2023, 254 days) made Rs +816 at t 2.38. The gate is met.

What it means. The seller collected about Rs 11,669 a lot of premium on a test expiry morning and kept 18% of it after cost on average. The
worst day on record, 2022-06-16, lost Rs 25,494 a lot, 2.3 times the premium collected that morning.

The catch. The entry price is each option's first trade of the day. On the 46 expiry days where one-minute prices exist, that first trade
was 14.5% above where the straddle stood one minute later, lower on 36 of 46 days. If that holds across the record, most of the profit is
the first sixty seconds, which a retail order may not catch.

## The rule, frozen in this file's header before the run

```
ROADMAP ROW 48, AS REGISTERED 2026-09-30 BEFORE ITS DATA WAS READ (printed in the report as written)
| 48 | expiry-day short straddle on REAL traded prices (the one lead from row 43, registered 2026-09-30 before its data
was read) | on each weekly expiry day, sell the at-the-money call and put at that day's traded OPEN and hold to that
day's settlement; strike = the traded strike nearest the index open; payoff = premium collected minus \|settlement
minus strike\| | NSE F&O bhavcopy for every weekly expiry day since Feb 2019, about 370 days; the same fetch code as
row 45; ONLY contracts with traded volume | TRAIN Feb 2019 to 2023, TEST 2024 on | The discount broker option cost from
costs.py plus an explicit half-spread assumption | TEST profit per expiry day after cost above zero with t above 2,
AND the worst single day no worse than 20% of capital at the risk-managed size | not run | PROPOSED |

THE RULE (expands row 48; this block is printed in the report as written)
    days       every weekly NIFTY expiry day from file 36's calendar (weekly_expiries, loaded read-only through
               importlib): Thursdays from 2019-02-14 to Aug 2025, Tuesdays from 1 Sep 2025, stepped back to the
               previous trading day on a holiday, up to the last day of data/NIFTY 50_day.csv. A day is kept only
               if NSE's file for that date holds a NIFTY option EXPIRING THAT DATE; otherwise it is dropped and
               counted as "no NIFTY contract expiring that day", so a calendar error cannot hide as illiquidity.
    data       NSE F&O bhavcopy for that date, fetched with file 45's own functions (url_for, download, parse:
               legacy file before 2024-01-02, UDiFF from 2024-01-02, browser User-Agent, cookie step, pauses and
               retries). Kept: every NIFTY option row, traded or not, of the contract expiring that day, appended to
               data/options/nifty_expiry_day_chains.csv. Raw zips are deleted. Resumable: dates in the extract are
               skipped.
    THE TRAP   NSE prints a theoretical price for strikes that did not trade. A strike counts only if BOTH its
               call and its put traded (legacy CONTRACTS > 0, UDiFF TtlTradgVol > 0) and both show an open above 0.
    strike     K0 = the listed strike nearest that day's NIFTY open (data/NIFTY 50_day.csv). K = the traded strike
               nearest the open; ties go to the lower strike. If K is not K0 it is recorded as a nearby strike; if
               no traded strike lies within 100 points of K0 the day is dropped and counted.
    entry      SELL one call and one put at K at their traded daily OPEN (the first trade of the day). One lot of 75.
    payoff     |NIFTY settlement - K|, where settlement = that day's official close in data/NIFTY 50_day.csv (the
               index's final settlement price for expiring options). From 2024 it is checked against NSE's own
               settlement figure in the UDiFF file.
    cost       costs.option_round_trip(premium x 75, payoff x 75, legs=2) at the discount broker, PLUS an ASSUMED half-spread
               of Rs 0.50 per unit per leg per side. Held to settlement, only the entry side is a trade, so the
               spread is 2 legs x 1 side x 0.50 x 75 = Rs 75 a day. Graded WITH the spread; reported without it.
    split      TRAIN 2019-02-14 to 2023-12-31, TEST 2024-01-01 on. TEST decides.
    PASS       TEST profit per expiry day after cost (with the spread) above zero with t above 2 (t on rupees per
               lot per day), AND the worst single day no worse than 20% of capital at the risk-managed size.
    sizing     the test capital; short-straddle margin 13% of notional (0.13 x index open x 75, an assumption, not a SPAN
               run); risk-managed = the most lots whose worst losing run on the whole record stays at or under 20%
               of capital; all-in = the most lots the margin allows. Worst single day in Rs and % at both sizes.
    SENSITIVITY, never the result: the same trade entered at the average of each leg's daily open and close.

KNOWN LIMITS, stated up front
    A daily open is a single first trade, not a quote: on an expiry day it can print far from fair value in the
    first minute, which is why the open-close sensitivity is shown. The bhavcopy holds no bid-ask, so the Rs 0.50
    half-spread is an assumption. The index open that picks the strike is the official open, which can differ from
    where the index stood when each option first traded. costs.option_round_trip charges exchange fees on the
    settlement leg, which is not a trade (a few rupees). For 2019-2023 the legacy file prints 0 as the settlement
    of an expiring option, so there is no in-file check of the settlement index before 2024.
```

## The data, and which expiry days it covers

Source: NSE F&O bhavcopy (NSE's official end-of-day file, one row per contract) on nsearchives.nseindia.com, the legacy file before
2024-01-02 and the UDiFF file after, fetched with file 45's own code on 2026-09-30.

Kept: data/options/nifty_expiry_day_chains.csv, 73,101 contract rows (7.1 MB) of the NIFTY options expiring on each date. Of those rows,
58,436 of 73,101 (80%) traded that day; the rest carry NSE's theoretical price and are never used.

One row is one outcome for a scheduled weekly expiry day: priced at the strike nearest the index open, priced at a nearby traded strike, or
dropped and why.

| outcome                                              |   expiry days | share   |
|:-----------------------------------------------------|--------------:|:--------|
| priced at the strike nearest the index open          |           378 | 99%     |
| priced at a nearby traded strike (within 100 points) |             0 | 0%      |
| dropped: no traded strike within 100 points          |             0 | 0%      |
| dropped: no NIFTY contract expiring that day         |             2 | 1%      |
| dropped: NSE's file for the day could not be fetched |             0 | 0%      |
| scheduled weekly expiry days in all                  |           380 | 100%    |

What this table says: 378 of 380 (99%) expiry days carry a real traded price for both legs; the 2 dropped are 2021-11-04 (no NIFTY contract
expiring that day), 2025-10-21 (no NIFTY contract expiring that day).

Settlement check: on the 124 days since 2024, NSE's own settlement figure matches the daily file's official close on 124 of 124 (100%).

How clean are the open prints? The call and put opens together imply an index level (strike plus call minus put). It sat a median 19 points
from the official index open, and more than 25 points away on 140 of 378 (37%) days, so on those mornings the two legs did not first trade
at the same moment.

## The money, one lot, after the discount broker's charges and the spread

One row is one half of the record, or all of it. Every figure is after the exact the discount broker charge on that day's real premium plus Rs 75 a
day of spread. A losing run (a drawdown) is the largest fall from a high point of the running total to a later low.

| which days                |   expiry days | days that made money   |   profit per expiry day, Rs |   t-stat |   total, Rs |   worst single day, Rs |   worst losing run, Rs |
|:--------------------------|--------------:|:-----------------------|----------------------------:|---------:|------------:|-----------------------:|-----------------------:|
| TEST, 2024 on (decides)   |           124 | 86 of 124 (69%)        |                      +2,076 |     2.79 |    +257,473 |                -22,923 |                -35,301 |
| TRAIN, Feb 2019 to 2023   |           254 | 162 of 254 (64%)       |                        +816 |     2.38 |    +207,208 |                -25,494 |                -38,917 |
| everything since Feb 2019 |           378 | 248 of 378 (66%)       |                      +1,229 |     3.66 |    +464,681 |                -25,494 |                -38,917 |

What this table says: the test half averages Rs +2,076 a day at t 2.79 and the train half Rs +816 at t 2.38, so the two halves point the
same way; all 378 days together give Rs +1,229 at t 3.66.

The spread. The Rs 75 a day is the bid-ask half-spread (half the gap between the best buying and selling quotes) of Rs 0.50 a unit on each
leg in the 09:15 minute: row 62 measured every later minute from NSE's quotes, but no quote covers this one, so costs.py keeps a cautious
figure there. Settlement is not a trade and pays none.

## Year by year

One row is one calendar year of expiry days: the average premium collected at the open, what the trade kept after cost, and its worst day.
Years before 2024 are the train half.

|   year |   expiry days |   premium collected per day, Rs |   profit per expiry day, Rs |   total for the year, Rs | days that made money   |   worst single day, Rs |
|-------:|--------------:|--------------------------------:|----------------------------:|-------------------------:|:-----------------------|-----------------------:|
|   2019 |            46 |                           5,527 |                        +357 |                  +16,410 | 29 of 46 (63%)         |                -10,397 |
|   2020 |            53 |                           7,873 |                      +1,166 |                  +61,784 | 38 of 53 (72%)         |                -23,041 |
|   2021 |            51 |                           7,778 |                        +706 |                  +36,021 | 30 of 51 (59%)         |                -16,810 |
|   2022 |            52 |                           9,792 |                      +1,438 |                  +74,757 | 32 of 52 (62%)         |                -25,494 |
|   2023 |            52 |                           7,076 |                        +351 |                  +18,236 | 33 of 52 (63%)         |                -10,393 |
|   2024 |            52 |                          11,428 |                      +2,010 |                 +104,527 | 37 of 52 (71%)         |                -18,394 |
|   2025 |            52 |                          10,105 |                      +1,555 |                  +80,864 | 35 of 52 (67%)         |                -22,923 |
|   2026 |            20 |                          16,366 |                      +3,604 |                  +72,083 | 14 of 20 (70%)         |                -20,509 |

What this table says: 8 of 8 years finished positive after cost; the best was 2024 (Rs +104,527) and the worst 2019 (Rs +16,410).

## The worst expiry days

One row is one of the five worst days on record for one lot: where the index opened and settled, the premium collected at the open, and the
loss after cost.

| expiry day   |   index open |   settlement |   strike sold |   premium collected, Rs |   paid out at settlement, Rs |   loss after cost, Rs |   loss, in multiples of the premium |
|:-------------|-------------:|-------------:|--------------:|------------------------:|-----------------------------:|----------------------:|------------------------------------:|
| 2022-06-16   |       15,832 |       15,361 |        15,850 |                  11,325 |                       36,705 |               -25,494 |                                 2.3 |
| 2020-03-12   |       10,040 |        9,590 |        10,050 |                  11,561 |                       34,489 |               -23,041 |                                 2   |
| 2025-04-17   |       23,402 |       23,852 |        23,400 |                  11,062 |                       33,874 |               -22,923 |                                 2.1 |
| 2026-01-20   |       25,580 |       25,232 |        25,600 |                   7,155 |                       27,562 |               -20,509 |                                 2.9 |
| 2024-05-23   |       22,614 |       22,968 |        22,600 |                   9,285 |                       27,574 |               -18,394 |                                 2   |

What this table says: the worst day paid out 2.3 times what it collected; 3 of the five fall in the test half.

## A sensitivity, not the result: entering at the average of the open and the close

A contract's daily open is its first trade, which on an expiry morning can be thin and away from fair value. Entered instead at the average
of each leg's open and close (paying the average of those two minutes' half-spreads), the test half makes Rs +1,019 a day at t 2.71 (train
Rs +316, t 1.78), against Rs +2,076 at t 2.79 at the open.

This is close to mechanical on an expiry day, not an independent check: by the close the out-of-the-money leg is near zero and the other
near its payout (the closing straddle sat within a median Rs 351 a lot of the payout), so the average roughly halves each day's result
without testing the open print itself. Here the test average is 0.49 times the open-entry figure.

## An independent check of the open print, from one year of minute prices (added after the run)

This check was not in the registered rule; it was added once the result was seen, and it does not change the grade. File 43's workbook holds
real one-minute bars for the at-the-money strike, and 46 expiry days from 2025-07-03 to 2026-05-19 overlap this file, compared at the
workbook's own strike.

One row is one entry price for the same straddle on those days: NSE's daily open, and where the one-minute bars stood one and two minutes
into the session. The gap is the daily open minus that price.

| entry price                        |   days |   gap to the daily open, points |   gap, % of premium | days the daily open was higher   |   test half, Rs a lot a day |   test half, t-stat |
|:-----------------------------------|-------:|--------------------------------:|--------------------:|:---------------------------------|----------------------------:|--------------------:|
| NSE daily open (this file's entry) |     46 |                             0   |                 0   | -                                |                      +2,076 |                2.79 |
| close of the 09:15 minute          |     46 |                            22.9 |                14.5 | 36 of 46 (78%)                   |                        +387 |                0.53 |
| close of the 09:16 minute          |     46 |                            29.9 |                18.9 | 37 of 46 (80%)                   |                         -72 |               -0.1  |

What this table says: NSE's daily open equals the 09:15 bar's first trade on 46 of 46 (100%) days, so it is the opening tick. One minute
later the straddle was 14.5% cheaper (t 4.33 on the gap). Taking that percentage off each test day's premium leaves Rs +387 a day at t 0.53.

How to read it. The carry-over is rough: 46 days from one year applied to 124 test days, not evidence. The opening tick is not a freak
print: that minute trades a median 5.6 million units per leg, and the open sits a median 65% of the way up the minute's range (it is the
minute's high on 17% of legs). So a sell order resting at 09:15:00 may fill near it; one sent seconds late does not.

## What this is worth on the test capital

One row is a position size. Margin is assumed at 13% of the contract value (index x 75), about Rs 234,850 a lot at test-period levels. Risk-
managed is the most lots whose worst losing run since 2019 stays at or under 20% of capital; all-in is the most the margin allows. Profit is
the test-half monthly average.

| size         |   lots |   margin needed, Rs |   profit per month, Rs |   worst single day, Rs |   worst single day, % of capital |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|-----------------------:|---------------------------------:|
| risk-managed |      4 |             939,399 |                +35,514 |               -101,974 |                             10.2 |               -155,669 |                               16 |
| all-in       |      4 |             939,399 |                +35,514 |               -101,974 |                             10.2 |               -155,669 |                               16 |

What this table says: at 4 lots the worst single day on record costs 10.2% of capital and the worst run 16%; all-in at 4 lots the same day
costs 10% and the run 16%. The margin, not the loss limit, caps the size here, so the two rows are the same.

## Verdict

PASS. Row 48 needs, on its 124 test expiry days, a profit after cost and spread with a t-stat above 2, and a worst single day no worse than
20% of capital at the risk-managed size. The test day averages Rs +2,076 a lot at t 2.79, and the worst day is 10.2% of capital at 4 lots;
both parts hold.

NOT CONFIRMED as a tradeable edge. The entry is the day's opening tick, and the only independent minute-level check says the straddle was
14.5% cheaper one minute later, which carried over leaves Rs +387 a day at t 0.53. The honest status is the one row 36 carried: UNCONFIRMED.

What no table here prices: the real spread inside the 09:15 minute on an expiry morning, which no quote has measured (it is charged at a
cautious Rs 0.50 a unit), and the tail. A short straddle's loss has no ceiling, and one violent afternoon can undo months of small wins.

## The three things to take away

1. PASS. Sold at the open and held to settlement on 378 real expiry days, the straddle made Rs +2,076 a lot a day after cost on the test
half at t 2.79, and Rs +1,229 at t 3.66 since 2019, positive in 8 of 8 years.

2. The halves agree in direction: train Rs +816 (t 2.38), test Rs +2,076 (t 2.79). Entering at the open-close average gives Rs +1,019 on
test, a mechanical halving, not a second opinion.

3. The tail is the price of the premium: the worst day lost Rs 25,494 a lot, 2.3 times its premium, and the worst run Rs 38,917. And the
price is the opening tick: one minute later the straddle was 14.5% cheaper, so the rule passes its gate on a price not yet shown to be
fillable. The next test is the first-minute fill.
