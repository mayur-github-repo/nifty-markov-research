Is it working after cost? NO. It earns about Rs 834 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 186,355 (19% of capital).

# Step 35 - monthly short 5% strangle on NIFTY: a pre-registered variance-premium test

What was tested. On every monthly expiry day since 2015-01-01, sell one NIFTY put 5% below the index and one call 5% above it, one lot of
75, and hold both to the next monthly expiry. If the index finishes inside that 10%-wide band the seller keeps the whole premium; outside
it, the seller pays the distance. Premiums are priced by Black-Scholes off India VIX, settlement uses NSE's official close, and the cost is
0.39% of the premium collected per round trip at the discount broker, from costs.py. The rule, the split and the five pass marks were written down and
frozen on 2026-09-14, before the first run.

What happened. Over 135 out-of-sample months the trade made money in 102 of 135 (76%) of them and averaged Rs 834 a month for one lot, but
that average sits only 0.45 luck-wobbles from zero (t-stat; above 2 is hard to get by chance), so it cannot be told apart from nothing. The
worst single month, settled 2020-03-26, lost Rs 173,426 a lot, and the worst losing run cost Rs 186,355 a lot: more than the Rs 112,591 the
whole 12 years added up to.

Why. Selling far-out-of-the-money options is insurance: a small premium most months and a large claim in the rare month the index moves more
than 5%. 2020 and the months of 2026 in the file supplied the claims. The cost is not what decides this trade; at Rs 34 a month it is the
smallest term in it. What decides it is that the payouts, once counted, eat the premium, so 1 of the five pre-registered gates pass and the
trade FAILS. Two limits stated before the run: India VIX is one at-the-money number, so the put premium is understated and the call premium
overstated (the volatility skew), and margin at 13% of the contract value is an assumption, not a SPAN run.

## Data and calendar

Index: data/NIFTY 50_day.csv, 4,551 rows 2008-01-01 to 2026-05-19, NSE's official close. Volatility: data/INDIA VIX_yahoo_daily.csv, 4,541
prints. 220 monthly expiries built from the file's own trading rows (last Thursday of the month to August 2025, last Tuesday from September
2025), giving 216 expiry-to-expiry months; 3 skipped for a missing India VIX print. Split: 81 in-sample months (2008-03-03 to 2015-01-01,
sanity only) and 135 out-of-sample months (2015-01-01 on, the verdict), of which 27 fall from 2024-01-01.

## Results by period, one lot, after cost

One row is one stretch of history; its numbers are over the monthly trades whose entry falls in that stretch, for one lot after cost.
'Middle month' is the median (half the months did better, half worse); 't-stat' is the average divided by its luck-wobble; 'worst losing
run' is the largest fall from a high point to a later low point of the running total.

| period                                          |   months |   profit per month, Rs |   middle month, Rs |   profit per month, % of margin | months that made money   |   t-stat |   worst month, Rs |   worst losing run, Rs |   total, Rs |
|:------------------------------------------------|---------:|-----------------------:|-------------------:|--------------------------------:|:-------------------------|---------:|------------------:|-----------------------:|------------:|
| 2008-03-03 to 2015-01-01 IN-SAMPLE (flattering) |       81 |                 +1,881 |             +3,400 |                           4.290 | 61 of 81 (75%)           |    1.320 |           -76,920 |                -76,920 |    +152,336 |
| 2015-01-01 on OUT-OF-SAMPLE (the verdict)       |      135 |                   +834 |             +4,305 |                           0.650 | 102 of 135 (76%)         |    0.450 |          -173,426 |               -186,355 |    +112,591 |
| 2024-01-01 on (reported only)                   |       27 |                   -610 |             +6,629 |                          -0.080 | 23 of 27 (85%)           |   -0.120 |          -126,081 |               -126,081 |     -16,478 |

What this table says: the trade collected a small profit in most months in every stretch, and its single worst month is about 208 times the
size of its average month.

## Out-of-sample year by year

One row is one calendar year of out-of-sample months, grouped by the entry date, for one lot after cost.

|   year |   months |   profit per month, Rs |   total for the year, Rs | months that made money   |   worst month, Rs |
|-------:|---------:|-----------------------:|-------------------------:|:-------------------------|------------------:|
|   2015 |       12 |                 +4,533 |                  +54,400 | 10 of 12 (83%)           |            -7,303 |
|   2016 |       12 |                   -814 |                   -9,763 | 8 of 12 (67%)            |           -22,473 |
|   2017 |       12 |                   +797 |                   +9,559 | 9 of 12 (75%)            |            -4,699 |
|   2018 |       12 |                   -484 |                   -5,808 | 7 of 12 (58%)            |           -18,716 |
|   2019 |       12 |                 +4,319 |                  +51,824 | 10 of 12 (83%)           |            -9,692 |
|   2020 |       12 |                -12,872 |                 -154,465 | 6 of 12 (50%)            |          -173,426 |
|   2021 |       12 |                 +7,009 |                  +84,102 | 9 of 12 (75%)            |           -25,728 |
|   2022 |       12 |                 +9,715 |                 +116,580 | 10 of 12 (83%)           |           -11,529 |
|   2023 |       12 |                 -1,447 |                  -17,359 | 10 of 12 (83%)           |           -43,246 |
|   2024 |       12 |                 +2,125 |                  +25,497 | 10 of 12 (83%)           |           -45,954 |
|   2025 |       12 |                 +6,324 |                  +75,885 | 11 of 12 (92%)           |            -3,829 |
|   2026 |        3 |                -39,287 |                 -117,861 | 2 of 3 (67%)             |          -126,081 |

What this table says: 7 of the 12 out-of-sample years finished positive; 2020 and the months of 2026 in the file account for the whole
shortfall, which is the shape the gates were written to catch.

## The five pre-registered gates

Gate (i) asked whether the average month made money after cost by more than luck would explain: Rs 834 a month across 135 months, 0.45 luck-
wobbles from zero, so it FAILS the bar of two. Gate (ii) asked the same a second way, re-drawing whole 12-month blocks of the real months
2,000 times: 350 of the 2,000 fake histories came out at or below zero (a share of 0.175), so it FAILS the bar of 0.05.

Gate (iii) asked whether the margin is better used here than left in cash: +7.8% a year on the deposit against the 6.5% cash earns, so it
PASSES. Gate (iv) asked how long the worst stretch takes to dig out of: Rs 186,355, which is 223.4 average months of profit against a bar of
24, so it FAILS. Gate (v) asked whether the profit is spread across years: 7 of 12 years positive (58%), so it FAILS the 60% bar.

One row is one pre-registered gate: what the out-of-sample months produced, the bar written down before the run, and the grade.

| gate                                        | measured                              | bar             | grade   |
|:--------------------------------------------|:--------------------------------------|:----------------|:--------|
| (i) average month positive, t-stat above 2  | Rs +834 a month, t-stat +0.45         | t-stat above 2  | FAIL    |
| (ii) block-bootstrap share at or below zero | 0.1750 (2,000 draws, 12-month blocks) | below 0.05      | FAIL    |
| (iii) yearly return on margin               | +7.8% a year                          | above 6.5%      | PASS    |
| (iv) worst losing run in months of profit   | Rs -186,355 = 223.4 months            | under 24 months | FAIL    |
| (v) share of years that made money          | 7 of 12 (58%)                         | at least 60%    | FAIL    |

What this table says: 1 of the five gates pass, so the trade FAILS as pre-registered, and the fail action applies as written: do not retune
the strike, the horizon or the margin.

## What this is worth on the test capital

Margin is assumed at 13% of the contract value (index x 75), about Rs 143,646 per lot at out-of-sample index levels. Earnings are the out-
of-sample average; the worst run is the worst on the whole record since 2008.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             143,646 |                   +834 |               -186,355 |                               19 |
| all-in       |      6 |             861,877 |                 +5,004 |             -1,118,133 |                              112 |

What this table says: at the risk-managed size of 1 lot it makes about Rs +834 per month and the worst run on record would have cost Rs
186,355; all-in at 6 lots the same run costs Rs 1,118,133, 112% of the capital.
