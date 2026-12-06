Is it working after cost? YES. It earns about Rs 3,636 per week on the test capital at the risk-managed size, and the worst run on record cost Rs 176,464 (18% of capital).

# Step 36 - the weekly short straddle on NIFTY, after cost

The caveat in one sentence: the worst week on record, entered 2020-03-13 and settled 2020-03-19, lost about Rs 88,043 per lot in 6 days, and
a short straddle's loss has no ceiling.

What was tested. Every week since 2019-02-15, sell one at-the-money NIFTY straddle (one call and one put at the strike nearest the index) at
the close of the day after the weekly expiry and hold it to the next expiry, one lot of 75. The seller collects both premiums up front and
at expiry pays out the distance the index finished from the strike. The same trade is also run month to month. Premiums are priced by Black-
Scholes off that day's India VIX; settlement uses NSE's official close. The cost is 0.39% of the premium collected per round trip at
The discount broker, from costs.py.

What happened. On the 124 test weeks from 2024-01-01 on, the weeks the rule never saw while being written, one lot kept about Rs 3,636 a
week after cost and made money in 82 of 124 (66%) of them, with a t-stat of 2.33 (the average is 2.3 times its luck-wobble; above 2 is hard
to get by chance). The worst losing run inside the test half was Rs 89,692 a lot. The monthly version over 27 test months made Rs 3,557 a
month at t 0.44, which is indistinguishable from nothing, so only the weekly trade passes.

Why. Options are priced for slightly more movement than then happens; selling them collects that difference most weeks and pays it back,
several weeks' worth at once, in the rare week the index jumps. A week is short enough that the index rarely runs far; over a month it runs
further than the premium allows for, which is where the monthly edge leaks away. The weekly result is real on the test data and it lives
with a tail: 5 of 376 weeks on record paid out more than three times the premium, the worst of them in March 2020. Margin at 13% of the
contract value is an assumption, not an exchange SPAN figure, and the same-day India VIX prices a shorter option than it describes.

## The rule, frozen in this file's header before the run

```
THE RULE (expands research/roadmap.md row 36; this block is printed in the report as written)
    Sell one ATM straddle (strike = spot rounded to the nearest 50, one call + one put, one lot of 75) at the
    close of the entry day, hold to settlement at expiry, P&L = premium collected minus |settlement - strike|,
    priced by Black-Scholes off that day's India VIX with r 6.5%, q 1.2%, time = trading days to expiry / 252.
    (A) WEEKLY: enter at the close of the first trading day AFTER the weekly expiry, hold to the next weekly
        expiry. NIFTY weekly options began on 2019-02-11 (first expiry 2019-02-14), so the weekly series
        starts there. Weekly expiry day: Thursday until Aug 2025, Tuesday from 1 Sep 2025 (NSE circular
        NSE/FAOP/68747; the Monday plan was never implemented). If the expiry day is not a trading row, the
        previous trading row is used. An expiry that falls past the end of the daily file is dropped (the
        calendar guard from file 35).
    (B) MONTHLY: enter at the close of the monthly expiry day, hold to the next monthly expiry (last Thursday
        of the month until Aug 2025, last Tuesday from Sep 2025), same guard.
    COSTS: costs.OPTION_RT_PCT_OF_PREMIUM percent of the total premium collected, per round trip, at the discount broker.
    MARGIN: 13% of notional (0.13 x spot x 75), an ASSUMPTION carried from file 35, not a SPAN run.
    SPLIT: TRAIN before 2024-01-01, TEST from 2024-01-01. TEST decides.
    PASS (roadmap row 36): on TEST, mean net > 0 with t > 2, AND the worst drawdown under 24 months of
    average profit. Each tenor is graded separately.
```

Data: data/NIFTY 50_day.csv, 4,551 rows 2008-01-01 to 2026-05-19; India VIX from data/INDIA VIX_yahoo_daily.csv, 4,541 prints. 380 weekly
and 220 monthly expiries built from the file's own trading rows; 376 weekly and 216 monthly trades priced, 6 skipped for a missing India VIX
print. Weekly: 252 train weeks before 2024-01-01 and 124 test weeks from it; the test half decides.

## The money, one lot, after cost

One row is one straddle (weekly or monthly) in one half of the data: TRAIN is the half the rule was written on, TEST is the half that
decides. Every rupee figure is for one lot after cost. 't-stat' is the average divided by its luck-wobble (above 2 is hard to get by
chance); 'worst losing run' is the largest fall from a high point to a later low point of the running total.

| straddle, half   |   trades | trades that made money   |   profit per trade, Rs |   t-stat |   total, Rs |   worst trade, Rs |   worst losing run, Rs |   trades of profit to recover it |   trades | trades that made money   |   profit per trade, Rs |   worst trade, Rs |
|:-----------------|---------:|:-------------------------|-----------------------:|---------:|------------:|------------------:|-----------------------:|---------------------------------:|---------:|:-------------------------|-----------------------:|------------------:|
| weekly, TRAIN    |  252.000 | 174 of 252 (69%)         |               2278.000 |    1.850 |    +574,042 |        -88043.000 |               -176,464 |                               18 |  nan     | nan                      |                nan     |           nan     |
| weekly, TEST     |  124.000 | 82 of 124 (66%)          |               3636.000 |    2.330 |    +450,824 |        -50879.000 |                -89,692 |                                6 |  nan     | nan                      |                nan     |           nan     |
| monthly, TRAIN   |  nan     | nan                      |                nan     |    0.500 |     +55,790 |           nan     |               -279,011 |                              950 |  189.000 | 115 of 189 (61%)         |                295.000 |       -191837.000 |
| monthly, TEST    |  nan     | nan                      |                nan     |    0.440 |     +96,039 |           nan     |               -190,849 |                               54 |   27.000 | 18 of 27 (67%)           |               3557.000 |       -166466.000 |

What this table says: the weekly straddle made Rs 3,636 a week on the test half (t 2.33) and Rs 2,278 a week on the train half; the monthly
one made Rs 3,557 a month on test at t 0.44, which luck alone could produce.

## The weekly straddle year by year

One row is one calendar year of weekly trades, grouped by entry date; years before 2024 are the train half.

|   year |   weeks |   profit per week, Rs |   total for the year, Rs | weeks that made money   |   worst week, Rs |
|-------:|--------:|----------------------:|-------------------------:|:------------------------|-----------------:|
|   2019 |      45 |                +3,106 |                 +139,769 | 32 of 45 (71%)          |          -17,857 |
|   2020 |      52 |                  +974 |                  +50,641 | 37 of 52 (71%)          |          -88,043 |
|   2021 |      51 |                +1,694 |                  +86,418 | 36 of 51 (71%)          |          -67,478 |
|   2022 |      52 |                +3,553 |                 +184,780 | 36 of 52 (69%)          |          -50,133 |
|   2023 |      52 |                +2,162 |                 +112,434 | 33 of 52 (63%)          |          -38,205 |
|   2024 |      52 |                +3,951 |                 +205,475 | 33 of 52 (63%)          |          -50,879 |
|   2025 |      53 |                +5,061 |                 +268,215 | 37 of 53 (70%)          |          -45,263 |
|   2026 |      19 |                -1,203 |                  -22,865 | 12 of 19 (63%)          |          -42,313 |

What this table says: 7 of 8 calendar years finished positive; the best year was 2025 and the worst 2026, the year of the March 2020 crash.

## The three worst weeks on record

One row is one of the three worst weekly trades in the whole file: when it was entered, where the index stood, how far it moved by expiry,
and what one lot lost after cost.

| entered on   | settled on   |   index at entry |   index at expiry |   index move, % |   premium collected, Rs | payout as a multiple of premium   |   loss after cost, Rs |
|:-------------|:-------------|-----------------:|------------------:|----------------:|------------------------:|:----------------------------------|----------------------:|
| 2020-03-13   | 2020-03-19   |             9955 |              8263 |         -17.000 |                  38,599 | 3.3x                              |               -88,043 |
| 2020-03-06   | 2020-03-12   |            10989 |              9590 |         -12.700 |                  18,398 | 5.7x                              |               -87,412 |
| 2021-01-29   | 2021-02-04   |            13635 |             14896 |           9.200 |                  26,047 | 3.6x                              |               -67,478 |

What this table says: entered 2020-03-13 at 9955, the index fell 17.0% to 8263 by 2020-03-19, paying out 3.3 times the premium; entered
2020-03-06 at 10989, the index fell 12.7% to 9590 by 2020-03-12, paying out 5.7 times the premium; entered 2021-01-29 at 13635, the index
rose 9.2% to 14896 by 2021-02-04, paying out 3.6 times the premium.

## What this is worth on the test capital

Margin is assumed at 13% of the contract value (index x 75), about Rs 235,294 per lot at test-period index levels. Earnings are the test-
half average; the worst run is the worst on the whole weekly record since 2019.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per week, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             235,294 |                +3,636 |               -176,464 |                               18 |
| all-in       |      4 |             941,174 |               +14,543 |               -705,855 |                               71 |

What this table says: at the risk-managed size of 1 lot it makes about Rs +3,636 per week and the worst run on record would have cost Rs
176,464; all-in at 4 lots the same run costs Rs 705,855, 71% of the capital.

## Verdict

Weekly: PASS. On 124 test weeks the average week made Rs 3,636 a lot after cost, 2.33 luck-wobbles from zero, and the worst run inside the
test half was 6 months of average profit against a bar of 24.

Monthly: FAIL. On 27 test months the average month made Rs 3,557 a lot at t 0.44, so the premium that pays week to week does not survive a
month-long hold. This half was already seen by file 35's reported-only straddle.

What no table here prices: an overnight gap that jumps past the premium collected, and a real option chain's bid-ask spread beyond the half-
spread built into the cost. The forward ledger in 36_ledger.py records the weekly trade week by week from here on.
