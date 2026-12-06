Does the weekly straddle still work on REAL traded prices, after cost? NO. It earns about Rs 2,115 a week on the test capital at the risk-managed size (1 lot), t 1.33, not proven; the worst run cost Rs 160,366 (16%).

# Step 45 - file 36's weekly straddle on real traded option prices, after cost

What was tested. File 36 sells a weekly short straddle: one at-the-money NIFTY call and one put (the strike nearest the index), collecting
both premiums, and at expiry pays out how far the index finished from the strike. It passed its gate on a premium from a formula. Here the
same 376 weeks are re-priced with the premium the market actually traded at the close, from NSE's official daily file; strike, expiry payout
and lot of 75 are unchanged.

What happened. The formula had put the premium Rs 1,734 a lot a week (+9.0%) above the real price. On real prices the test half (2024 on,
124 weeks) made Rs +2,115 a lot a week after cost, t-stat 1.33 (the average divided by its luck-wobble; above 2 is hard to get by chance).
Since 2019 it made Rs +1,028 a week, t 0.93. File 36's gate is not met.

Why. The most likely reason is that the market prices a few-day option below what India VIX, a 30-day gauge, implies, so the formula handed
the seller premium never on offer (the gap is smaller on the 90 holiday-shortened weeks). File 36's profit was only about 15% of the premium
it collected, so a 9% gap takes a large share of it. The payout side was always real.

## The rule, frozen in this file's header before the run

```
THE RULE (roadmap row 45, weekly half; this block is printed in the report as written)
    weeks      exactly file 36's weekly trades, built by file 36's own functions (weekly_expiries, build_trades,
               add_costs, stats), loaded read-only through importlib: entry at the close of the first trading day
               after a weekly expiry, strike = the index close rounded to the nearest 50, one call + one put, one lot
               of 75, held to the next weekly expiry. The 3 weeks file 36 skipped for a missing India VIX print stay
               skipped. No rule of file 36 is changed.
    data       the NSE F&O bhavcopy (NSE's official end-of-day file, one row per contract) for each entry date.
               Before 2024-01-02 the legacy file, from 2024-01-02 the UDiFF file (URL patterns in the report).
               Kept: NIFTY index options only (OPTIDX / IDO), every strike, calls and puts, for the nearest expiry
               after the entry date and for file 36's own expiry if that differs. Saved to
               data/options/nifty_weekly_entry_chains.csv; the raw zips are deleted.
    contract   the NIFTY option expiring soonest after the entry date (the traded weekly). If its expiry is not
               file 36's exit date, the week is kept, file 36's payoff date is kept, and the week is counted.
    THE TRAP   NSE prints a theoretical close for strikes that did not trade. A strike counts only if BOTH its call
               and its put traded that day (legacy CONTRACTS > 0, UDiFF TtlTradgVol > 0). If file 36's strike did
               not trade, the nearest strike that did is used for BOTH the premium and the payoff (the straddle
               that could actually have been sold); ties go to the strike nearer the index. None within 100
               points: the week is dropped and counted.
    entry      the REAL premium = call CLOSE + put CLOSE at that strike, since file 36 enters at the close. The
               settlement price (NSE's end-of-day mark) is reported only as a check.
    payoff     |file 36's settlement index - strike|, unchanged (at the traded strike, if a nearby one was used).
    cost       costs.option_round_trip(real premium x 75, payoff x 75, legs=2) at the discount broker, per week: the exit
               "premium" of an option held to expiry is its settlement value. One cost, after cost only.
    PASS       file 36's own gate on its TEST half (entries from 2024-01-01): mean profit after cost > 0 with
               t > 2 (t on file 36's basis, profit as a percent of the index), AND the worst losing run under 24
               months of average profit. If it fails, file 36's PASS is withdrawn.
    sizing     the test capital; short-straddle margin 13% of notional (0.13 x index x 75, an assumption, not a SPAN run);
               risk-managed = the most lots whose worst run on the whole weekly record stays at or under 20%.
    SECONDARY, never evidence: file 36's formula premium on the same weeks at the same strike, charged the same
               cost, so the only difference between the two rows is the premium.

KNOWN LIMITS, stated up front
    A daily close is not a fill: there is no bid-ask in the bhavcopy. costs.option_round_trip is the statutory
    charge only, a little lower than file 36's 0.39% of premium, which included a half-spread; it also charges
    exchange fees on the expiry settlement, which is not a trade. Net, the cost is within a few tens of rupees a
    week of the truth, either way. The index close file 36 settles on is its own daily file's.
```

## The data, and which weeks it covers

Source: NSE F&O bhavcopy on nsearchives.nseindia.com. Before 2024-01-02 the legacy file
/content/historical/DERIVATIVES/{YYYY}/{MON}/fo{DD}{MON}{YYYY}bhav.csv.zip; from 2024-01-02 the UDiFF file
/content/fo/BhavCopy_NSE_FO_0_0_0_{YYYYMMDD}_F_0000.csv.zip. Fetched 2026-09-30.

Kept: data/options/nifty_weekly_entry_chains.csv, 71,377 rows (6.6 MB), 376 entry dates, every NIFTY strike, calls and puts, of the expiry
traded. Of those rows, 54,602 (76%) traded that day; the rest carry NSE's theoretical close and are never used as a price.

One row is one outcome for file 36's weekly trades: priced at its own strike, priced at a nearby traded strike, or dropped and why. A strike
counts as traded only if both its call and its put changed hands that day.

| outcome                                                  |   weeks | share of file 36's weeks   |
|:---------------------------------------------------------|--------:|:---------------------------|
| priced at file 36's own strike                           |     376 | 100%                       |
| priced at a nearby traded strike (50 or 100 points away) |       0 | 0%                         |
| dropped: no traded strike within 100                     |       0 | 0%                         |
| dropped: expiry not in the file                          |       0 | 0%                         |
| dropped: no file for the day                             |       0 | 0%                         |
| file 36's weekly trades in all                           |     376 | 100%                       |

What this table says: 376 of 376 weeks (100%) have a real traded price, 0 of them at a nearby strike; 0 are dropped, so no period is
missing. File 36 also skipped 3 weeks with no India VIX print; they stay out.

On 3 priced weeks the traded weekly expired on a different day from file 36's calendar: 2021-10-29 (traded contract expired 2021-11-03, file
36 settles 2021-11-04), 2023-06-23 (traded contract expired 2023-06-29, file 36 settles 2023-06-28), 2025-10-15 (traded contract expired
2025-10-20, file 36 settles 2025-10-21). File 36's payout date is kept, as the rule says.

## How far the formula was from the traded premium

One row is a group of the priced weeks. The premium is the whole straddle (call plus put) for one lot; the gap is formula minus real, so
plus means the formula promised the seller more than the market paid. The share is of the real premium.

| weeks                    |   how many |   real premium, Rs |   formula premium, Rs |   gap, Rs |   gap, % of real premium |   median week's gap, % | weeks the formula was higher   |
|:-------------------------|-----------:|-------------------:|----------------------:|----------:|-------------------------:|-----------------------:|:-------------------------------|
| all priced weeks         |        376 |             19,369 |                21,104 |    +1,734 |                      9   |                   13.3 | 305 of 376 (81%)               |
| train half, 2019-2023    |        252 |             17,417 |                19,235 |    +1,818 |                     10.4 |                   15.3 | 208 of 252 (83%)               |
| test half, 2024 on       |        124 |             23,337 |                24,901 |    +1,564 |                      6.7 |                   10.1 | 97 of 124 (78%)                |
| 2 trading days to expiry |          6 |             19,589 |                18,771 |      -818 |                     -4.2 |                   -2   | 3 of 6 (50%)                   |
| 3 trading days to expiry |         90 |             18,469 |                19,138 |      +669 |                      3.6 |                    5.9 | 59 of 90 (66%)                 |
| 4 trading days to expiry |        276 |             19,525 |                21,712 |    +2,187 |                     11.2 |                   16   | 242 of 276 (88%)               |
| 5 trading days to expiry |          4 |             28,591 |                26,846 |    -1,745 |                     -6.1 |                  -10.9 | 1 of 4 (25%)                   |

What this table says: across 376 weeks the formula was +9.0% above the traded premium (Rs 1,734 a lot), and +9.2% on the weeks 3 or more
days out, against file 43's +11.2% from one year of 1-minute prices. The middle 80% of weeks ran from -6% to +29%.

## The money, one lot, after cost

One row is one half of the record, priced one way. Only the REAL rows are evidence; the formula rows are file 36's own premium on the very
same weeks and strikes, charged the same cost, so the premium is the only thing that differs.

| half, priced how                                    |   weeks | weeks that made money   |   profit per week, Rs |   t-stat |   total, Rs |   worst week, Rs |   worst losing run, Rs |   months of profit to recover it |
|:----------------------------------------------------|--------:|:------------------------|----------------------:|---------:|------------:|-----------------:|-----------------------:|---------------------------------:|
| TEST 2024 on, REAL traded premium                   |     124 | 78 of 124 (63%)         |                +2,115 |     1.33 |    +262,219 |          -51,592 |               -105,198 |                               11 |
| TEST 2024 on, formula premium (not evidence)        |     124 | 82 of 124 (66%)         |                +3,675 |     2.35 |    +455,721 |          -50,871 |                -89,563 |                                6 |
| FULL since Feb 2019, REAL traded premium            |     376 | 237 of 376 (63%)        |                +1,028 |     0.93 |    +386,578 |          -84,008 |               -160,366 |                               36 |
| FULL since Feb 2019, formula premium (not evidence) |     376 | 256 of 376 (68%)        |                +2,759 |     2.62 |  +1,037,388 |          -88,024 |               -176,286 |                               15 |
| TRAIN 2019-2023, REAL traded premium                |     252 | 159 of 252 (63%)        |                  +493 |     0.44 |    +124,359 |          -84,008 |               -160,366 |                               76 |

What this table says: on the test half the real premium leaves Rs +2,115 a week (t 1.33) where the formula showed Rs +3,675 (t 2.35); since
2019 it is Rs +1,028 (t 0.93) against Rs +2,759.

The t-stat is on file 36's basis, each week's profit as a percent of the index; on plain rupees it is 1.31 on test and 1.23 in full. The
cost averaged Rs 46 a week, 0.24% of the real premium.

## Year by year, on real prices

One row is one calendar year of file 36's weeks, grouped by entry date: how many were priced, the formula's gap that year, and what the
real-price trade made after cost. Years before 2024 are the train half.

|   year | weeks priced   |   real premium, Rs |   formula gap, % |   profit per week, Rs |   total for the year, Rs | weeks that made money   |   worst week, Rs |
|-------:|:---------------|-------------------:|-----------------:|----------------------:|-------------------------:|:------------------------|-----------------:|
|   2019 | 45 of 45       |             11,505 |             16.8 |                +1,194 |                  +53,714 | 30 of 45 (67%)          |          -20,750 |
|   2020 | 52 of 52       |             19,540 |              6   |                  -164 |                   -8,550 | 33 of 52 (63%)          |          -84,008 |
|   2021 | 51 of 51       |             18,515 |             11.9 |                  -466 |                  -23,742 | 30 of 51 (59%)          |          -60,661 |
|   2022 | 52 of 52       |             22,311 |              6.6 |                +2,117 |                 +110,102 | 34 of 52 (65%)          |          -50,289 |
|   2023 | 52 of 52       |             14,438 |             16.1 |                  -138 |                   -7,165 | 32 of 52 (62%)          |          -37,686 |
|   2024 | 52 of 52       |             22,941 |              7.8 |                +2,203 |                 +114,567 | 32 of 52 (62%)          |          -51,592 |
|   2025 | 53 of 53       |             21,289 |             10.7 |                +2,817 |                 +149,290 | 34 of 53 (64%)          |          -44,845 |
|   2026 | 19 of 19       |             30,138 |             -3.6 |                   -86 |                   -1,638 | 12 of 19 (63%)          |          -43,496 |

What this table says: 4 of 8 years finished positive on real prices; the formula ran above the market in 7 of 8 years, from -4% (2026) to
+17% (2019).

## A check: the settlement price instead of the close

The settlement price (NSE's end-of-day mark for each contract) equals the traded close to the paisa on all 376 entry days, so in this file
the two are one number and pricing at settlement gives the identical Rs +2,115 a week (t 1.33) on test. This check cannot move the verdict.

A second check. From 2024 NSE's file also carries each contract's last traded price, -1.64% from the close on average. Priced at the last
trade, the 124 weeks since 2024 make Rs +1,733 a week (t 1.09). NSE's own index level in the file sits a median 0 points from file 36's
index close.

## What this is worth on the test capital

Margin is assumed at 13% of the contract value (index x 75), about Rs 235,294 a lot at test-period index levels. Earnings are the test-half
average on real prices; the worst run is the worst on the whole real-price record since 2019, Rs 160,366 a lot.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per week, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             235,294 |                +2,115 |               -160,366 |                               16 |
| all-in       |      4 |             941,174 |                +8,459 |               -641,465 |                               64 |

What this table says: at the risk-managed size of 1 lot it makes about Rs +2,115 per week and the worst run on record would have cost Rs
160,366; all-in at 4 lots the same run costs Rs 641,465, 64% of the capital.

## Verdict

FAIL. File 36's gate needs, on its 124 test weeks, a profit after cost with a t-stat above 2 and a worst run under 24 months of average
profit. On real traded premiums the week averages Rs +2,115 a lot at t 1.33; it fails: the t-stat is 1.33, not above 2.

File 36's PASS is withdrawn. File 36 reported Rs 3,636 a week at t 2.33 with its 0.39% cost; on these same weeks and this file's cost the
formula shows Rs +3,675, and Rs 1,560 of that (42%) was premium the market never paid.

Not covered here: row 45 also asks for file 35's monthly strangle to be re-priced. That file already failed on the formula; its strikes sit
5% out of the money, where the formula's error need not match the at-the-money one measured here, so it is left for its own run.

What no table here prices: the bid-ask spread (the cost is statutory only), and the tail. The worst real week, entered 2020-03-06, lost Rs
84,008 a lot, and a short straddle's loss has no ceiling.

## The three things to take away

1. FAIL. Re-priced on the premium the market really traded, file 36's weekly straddle makes Rs +2,115 a lot a week on its test half at t
1.33, and Rs +1,028 at t 0.93 since 2019. That does not clear its gate.

2. The formula overstated the premium a seller collects by 9% on file 36's own 376 weeks, in 7 of 8 years. File 43's one-year 11% is
confirmed in direction, and here it is about the same size (9% at 3 or more days out).

3. 376 of 376 weeks were priced from real trades (0 at a nearby strike, 0 dropped). The project has no confirmed working strategy.
