Does selling the intraday straddle make money on REAL prices, after cost? NO. Not proven: it earns about Rs 28,380 a month on the test capital at the risk-managed size (4 lots); the worst run cost Rs 107,406 (11%).

# Step 43 - the intraday short straddle on real NIFTY option prices, after cost

What was tested. On 240 trading days from 2025-07-03 to 2026-06-30, sell one at-the-money NIFTY call and one put (a short straddle: you
collect both premiums, and lose if the index runs far either way) at 10:16 and buy both back at 15:15, one lot of 75. Prices are real traded
1-minute closes, not a formula. The cost is each trade's own the discount broker charge from costs.option_round_trip, about Rs 43 a trade, plus the
bid-ask spread (half the gap between the best buying and selling quotes, on each leg in and out) as row 62 measured it, about Rs 25.

What happened. One lot made Rs 352 a day after cost on average, and made money on 146 of 240 (61%) days. The t-stat (the average divided by
its luck-wobble; above 2 is hard to get by chance) is 1.47, so this fails the gate. Most of the average comes from the 53 expiry days; on
the other 187 days it is Rs +31, which is nothing.

The number that matters most. The formula overstated the premium a seller collects. At 10:16 it put the straddle Rs 2,703 a lot (15%) above
the real price, and at 15:15 Rs 655 (4%) above. So it also overstated the day's decay, and reported Rs 2,394 a day where the market paid Rs
352. Every option result in this project was priced this way, so every one is too optimistic by about this much.

What it means for file 36, the only strategy that passed. It sells about 4 trading days before expiry and holds to expiry, so only its entry
premium is formula-priced. At 3 or more trading days out the formula here was 11% too high. Taken off file 36's premium, that removes about
Rs 2,489 of its Rs 3,636 a week, and its t-stat falls from 2.33 to about 0.74.

## The rule, frozen in this file's header before the run

```
THE RULE (roadmap row 43; this block is printed in the report as written)
    data       data/options/nifty_1y_1min.xlsx (rajmaurya0904/bhav, sample_data/). Sheet ATM_Options_1min: real 1-minute
               call (CE) and put (PE) bars on the nearest weekly expiry. Sheet Spot_1min: the NIFTY index, same minutes.
    strike     the day's at-the-money strike as the workbook fixes it: the 09:15 index close rounded to 50 (this matches
               the single strike on every single-strike day; on the five-strike June 2026 days the same rule picks one).
    entry      SELL one call and one put at that strike at the CLOSE of the 10:16 bar. One lot of 75.
    exit       BUY both back at the CLOSE of the 15:15 bar. No target, no stop, no range condition. One trade a day.
    days       every day with both legs present at both bars (drops the 2025-10-21 Muhurat session, 13:45-14:44).
    cost       costs.option_round_trip(entry premium x 75, exit premium x 75, legs=2) at the discount broker, per trade. This is
               the statutory charge only; the workbook has no bid-ask spread (see secondary b).
    PASS       mean profit per day after cost > 0 with t > 2 on at least 120 traded days, real prices only.
    SECONDARY, never evidence:
      (a) formula  the same trade on the same days, at the same strike and the same index level, priced by Black-Scholes
                   with sigma = that day's India VIX close / 100, r 6.5%, q 1.2%. Two clocks: file 39's (every day is 2
                   trading days from expiry; time left at a bar closing at minute s+1 = (2 + (375 - (s+1)) / 375) / 252),
                   and the true clock (the workbook's real expiry; trading days counted on its own date list plus any
                   session in data/NIFTY 50_day.csv that the workbook lacks).
      (b) spread   an ASSUMED half-spread of Rs 0.50 per unit per leg per side: 2 legs x 2 sides x 0.50 x 75 = Rs 150 a
                   trade, taken off the real result.
    sizing     the test capital; short-straddle margin 13% of notional (0.13 x index x 75, an assumption, not a SPAN run);
               risk-managed = the most lots whose worst run on this record stays at or under 20% of capital.

KNOWN LIMITS, stated up front
    The strike is the 09:15 one, so this grades "the 09:15 at-the-money straddle sold at 10:16", which by then is
    often a little off the money. A 1-minute close is not a fill. The same-day VIX close is not known at 10:16.
    One year is a short record: the worst run here is almost surely smaller than a multi-year one.
```

## The data

README: data/options/nifty_1y_1min.xlsx, 18,263,114 bytes, sha256 0598e0d5555be999..., fetched 2026-09-30 from
https://raw.githubusercontent.com/rajmaurya0904/bhav/main/sample_data/nifty_1y_1min.xlsx. The code around it is MIT; the data's
redistribution rights sit with Upstox and are unverified.

One row is one sheet of the workbook: what one line of it is, how many lines and days it holds, and the dates it covers.

| sheet            | one line is                                                             |   lines |   trading days | first day   | last day   | other facts                                                |
|:-----------------|:------------------------------------------------------------------------|--------:|---------------:|:------------|:-----------|:-----------------------------------------------------------|
| ATM_Options_1min | one minute of one option: open, high, low, close, volume, open interest | 243,495 |            242 | 2025-07-03  | 2026-06-30 | 53 weekly expiries; 1 strike a day, 5 on 21 June 2026 days |
| Spot_1min        | one minute of the NIFTY index itself                                    |  91,185 |            244 | 2025-07-03  | 2026-07-02 | 375 bars a day, 09:15-15:29; volume is always 0            |

What this table says: 242 days of real option prices; 2 are dropped (2025-09-25, the put is missing; 2025-10-21, the Muhurat evening
session) and 0 lack a VIX print, leaving 240 traded days. No option bar has zero volume, so every price is a real trade, not an exchange's
theoretical close.

The workbook also lacks 2 session(s) that NSE held and the project's daily file has (2026-01-01, 2026-02-01; the second is the Budget
Sunday). They are counted when working out days to expiry, and cannot be traded here.

Two caveats. The strike is set from the 09:15 index, and by 10:16 the index sits a median 49 points from it, so the straddle sold is
slightly off the money. The weekly expiry moved from Thursday to Tuesday on 2025-09-02, and both are in the data.

## The money, one lot, after cost

One row is one way of pricing the identical trade on the identical days, each after the discount broker's charges and the measured spread. Only the
first row is evidence; the other two are secondary. 'Worst losing run' is the largest fall from a high point to a later low point of the
running total.

| way of pricing the same trade                         |   days | days that made money   |   profit per day, Rs |   t-stat |   total, Rs |   worst day, Rs |   worst losing run, Rs |
|:------------------------------------------------------|-------:|:-----------------------|---------------------:|---------:|------------:|----------------:|-----------------------:|
| REAL traded prices (the test)                         |    240 | 146 of 240 (61%)       |                 +352 |     1.47 |     +84,376 |         -17,876 |                -26,852 |
| formula, file 39's clock, 2 days always (secondary a) |    240 | 208 of 240 (87%)       |               +1,934 |    13.06 |    +464,155 |         -12,495 |                -12,635 |
| formula, true days to expiry (secondary a)            |    240 | 204 of 240 (85%)       |               +2,394 |    10.8  |    +574,507 |         -12,495 |                -16,375 |

What this table says: on real prices one lot made Rs +352 a day (t 1.47); the formula would have reported Rs +1,934 and Rs +2,394 for the
same days.

## How far the formula was from the real market

One row is one moment of the trade priced by one version of the formula, averaged over every traded day, in rupees for one lot of the
straddle (call plus put). The gap is formula minus real; plus means the formula overstated what a seller collects.

| moment and formula         |   real premium, Rs |   formula premium, Rs |   gap, Rs |   gap, % of real premium |   median day's gap, % | days the formula was higher   |
|:---------------------------|-------------------:|----------------------:|----------:|-------------------------:|----------------------:|:------------------------------|
| entry 10:16, file 39 clock |             17,977 |                22,060 |    +4,083 |                     22.7 |                  20.5 | 171 of 240 (71%)              |
| exit 15:15, file 39 clock  |             17,558 |                20,050 |    +2,492 |                     14.2 |                  10.7 | 150 of 240 (62%)              |
| entry 10:16, true clock    |             17,977 |                20,680 |    +2,703 |                     15   |                  21.1 | 215 of 240 (90%)              |
| exit 15:15, true clock     |             17,558 |                18,213 |      +655 |                      3.7 |                   6.2 | 169 of 240 (70%)              |

What this table says: with the true clock the formula was +15.0% off at entry and +3.7% at exit; file 39's fixed 2-day clock was +22.7% and
+14.2%. The larger entry gap is the fake profit: it is decay the market never paid.

## By days to expiry

One row is the traded days that sat a given number of trading days before their weekly expiry: the real premium at entry, the true-clock
formula's gap at entry and exit, and what the real trade made after cost.

| days before expiry            |   days |   real premium at entry, Rs |   formula gap at entry, % |   formula gap at exit, % |   real profit per day after cost, Rs |   t-stat | days that made money   |
|:------------------------------|-------:|----------------------------:|--------------------------:|-------------------------:|-------------------------------------:|---------:|:-----------------------|
| expiry day                    |     53 |                       9,253 |                      35.5 |                      4.3 |                               +1,482 |     1.83 | 33 of 53 (62%)         |
| 1 trading day before          |     52 |                      15,404 |                      17.8 |                      2.1 |                                 -114 |    -0.29 | 32 of 52 (62%)         |
| 2 trading days before         |     51 |                      19,978 |                      10.6 |                      2.6 |                                 +171 |     0.44 | 31 of 51 (61%)         |
| 3 trading days before         |     48 |                      22,849 |                      11.2 |                      4.2 |                                  +19 |     0.04 | 30 of 48 (62%)         |
| 4 or more trading days before |     36 |                      25,210 |                      11.1 |                      5.6 |                                  +60 |     0.18 | 20 of 36 (56%)         |

What this table says: expiry days made Rs +1,482 a day (t 1.83) and the other 187 days Rs +31 (t 0.16). At 3 or more trading days out, file
36's zone, the formula was +11.2% too high, Rs 2,662 a lot.

## What this is worth on the test capital

Margin is assumed at 13% of the contract value, about Rs 242,545 a lot, so margin caps the size at 4 lots. There are about 20.2 trading days
a month. The worst run comes from one year only; a longer record would likely hold a worse one.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      4 |             970,178 |                +28,380 |               -107,406 |                               11 |
| all-in       |      4 |             970,178 |                +28,380 |               -107,406 |                               11 |

What this table says: at the risk-managed size of 4 lots it makes about Rs +28,380 per month and the worst run on record would have cost Rs
107,406; all-in at 4 lots the same run costs Rs 107,406, 11% of the capital.

## Verdict

FAIL. On 240 traded days (the gate needs 120) the real-price trade averaged Rs +352 a lot a day after cost with a t-stat of 1.47; the gate
needs above zero and above 2. The formula rows are not evidence and are not used. Row 43 tests the target-and-stop version only if the plain
trade clears cost, so that version is not tested.

Graded after charges and the measured spread (row 62); the registration charged the statutory fee alone, and its secondary (b) a placeholder
Rs 0.50 half-spread, because the spread had not been measured.

For file 36: its profit is 15% of the premium it collects, and the formula's error at 3 or more trading days out is +11% of the real
premium. Applied to its test half, about Rs 1,147 a week would remain, at t 0.74, below the bar of 2. Its PASS is at risk until row 45 re-
prices it on NSE's traded settlements.

That file 36 figure is a rough carry-over: one year of 10:16 prices applied to file 36's 2024-2026 closes. It is a warning about direction
and size, not a re-test.

## The three things to take away

1. FAIL. On real traded prices the 10:16-to-15:15 short straddle averages Rs +352 a lot a day after cost over 240 days, t 1.47: not enough
to rule out luck. What there is comes from expiry days; the other days make about nothing.

2. The formula overstated the premium by 15% at entry and 4% at exit (true clock), and so reported about 7 times the real daily profit. File
39's option profit was mostly the formula talking.

3. The same 11% error at 3 or more trading days out would take about Rs 2,489 of file 36's Rs 3,636 a week and move its t-stat to about
0.74. Treat file 36's PASS as unconfirmed until row 45 re-prices it.
