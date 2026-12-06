Is it working after cost? YES. It earns about Rs 11,898 per expiry day on the test capital at the risk-managed size, and the worst run on record cost Rs 157,518 (16% of capital).

# Row 89 - row 48's expiry-day straddle on SENSEX weekly options (BSE)

Per lot of 20 after cost: TEST (2025-01 on, 83 expiry days) Rs +2,975 a day, t +3.64; TRAIN (2023-08 to 2024-12, 74 days) Rs +1,332 a day, t
+1.52; worst run Rs 39,380 a lot. Row 89 PASSES its gate, on the registered rule; like row 48 it is NOT CONFIRMED as tradeable. It sells at
each leg's first traded price of the day, and on NIFTY that first print was rich and gone within a minute (see 'The open-print caveat').

## What was tested, what happened, what it means

Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. Every rupee figure is after
The discount broker's charges at BSE's rate (costs.option_round_trip_bse) and a stated half-spread of Rs 0.50 a unit on each leg at the open, per lot
of 20 units unless it says otherwise.

What was tested. Row 48 sold NIFTY's at-the-money straddle (one call and one put at the same strike, both sold) at the first trade of each
weekly expiry day and held it to that afternoon's settlement, when the options are paid out in cash at the index's closing level. You keep
both premiums and pay out how far the index finished from the strike. This row does the same on SENSEX, the BSE index that still has weekly
options, using BSE's own daily files.

What happened. 157 expiry days were traded, 2023-08-04 to 2026-07-30. TEST (2025-01 on): Rs +2,975 a lot a day, t +3.64. TRAIN (to 2024-12):
Rs +1,332, t +1.52. The t-stat is the luck-wobble count: how many times bigger the average is than the wobble luck alone gives; above 2
means luck alone rarely does it. The worst day lost Rs 21,880 a lot (2026-02-19); the worst run (the largest fall of the running total from
a high point to a later low) was Rs 39,380 a lot.

What it means. Row 89 PASSES its gate: TEST is above zero with t above 2 and TRAIN is above zero. A pass here is a pass at the first print
of the day, the same catch that left row 48 'unconfirmed as tradeable': whether a retail order can sell at that print is not in any daily
file.

## The rule, as registered (row 89, printed as written)

```
| 89 | ROW 48'S EXPIRY-DAY STRADDLE ON SENSEX WEEKLY OPTIONS (BSE), an independent replication (registered 2026-10-15,
before any SENSEX expiry-day price was read for it) | on each SENSEX weekly expiry day in the BSE files: SELL the call
and put at the traded strike nearest the day's index open at their BSE OPEN price (both legs traded that day), hold to
the expiry-day settlement (the index close in the BSE file, or row 70's SENSEX daily close); payoff = premium -
abs(settlement - strike) | data/options/sensex/bse/ through row 70's and row 86's readers | TRAIN to 2024-12, TEST
2025-01 on | costs.option_round_trip_bse on entry (settlement exit) plus a STATED half-spread of Rs 0.50 a unit at the
open (row 48's unmeasured-open figure, scaled up nothing), lot of 20; break-even reported | TEST profit per expiry day
after cost above zero with t above 2 AND TRAIN above zero; the open-print caveat of rows 48 and 57 applies and is
restated | not run | REGISTERED (2026-10-15), running |
```

## How the row's words were applied (fixed before any outcome was computed)

```
HOW THE ROW'S WORDS ARE APPLIED (fixed before any outcome was computed; printed in the report)
    data        BSE's daily F&O files in data/options/sensex/bse/, SENSEX index options only, as already parsed by
                sensex_loader's own readers (_parse_bse_old for the 2023 zips, _parse_bse_new for the UDiFF CSVs from
                2024-01) into row 70's cache data/options/sensex/cache/bse_sensex_daily.csv.gz (sensex_loader.bse_panel(),
                738 trading days, 2023-08-01 to 2026-07-31). Nothing is downloaded.
    days        every date whose BSE file lists a SENSEX option expiring that same date (every SENSEX expiry is a weekly
                one; the month's last one is also the monthly).
    traded      a contract traded that day if its contracts count is above zero and its BSE open price is above zero.
    index open  the day's first one-minute SENSEX index bar (stamped 09:15) from row 70's cache
                data/options/sensex/cache/codepyx23_SENSEX_index.csv.gz (to 2026-07-02); after that, Yahoo's daily open
                (data/SENSEX_yahoo_daily.csv, the file row 70 checked these against). Which one is used is counted.
    strike      K = the strike of the expiring contract where BOTH the call and the put traded that day, nearest the index
                open; a tie goes to the lower strike. No distance cap (the row sets none); the gap is reported.
    entry       SELL one call and one put at K at their BSE OPEN price (the day's first trade). Lot of 20 units.
    settlement  the expiry day's index close as printed in the BSE file: UDiFF files (2024 on) carry it as UndrlygPric
                (the median over the day's SENSEX rows; its spread is checked); in the 2023 zips an expiring contract's
                own-day 'Close' is the index (sensex_loader's note), so its median over that day's expiring rows is used.
                If neither exists: Yahoo's daily close, row 70's SENSEX daily close. Both are checked against Yahoo.
    payoff      premium (call open + put open) - |settlement - K|, a unit.
    cost        as row 48: costs.option_round_trip_bse(premium x 20, |settlement - K| x 20, legs=2), which also charges
                exchange fees on the settlement side (not a trade; a few rupees), PLUS a STATED half-spread of Rs 0.50 a
                unit per leg at the open, entry side only (held to settlement): 2 legs x 0.50 x 20 = Rs 20 a day.
    split       TRAIN expiry days to 2024-12-31; TEST 2025-01-01 on.
    gate        TEST profit per expiry day after cost above zero with t above 2 AND TRAIN above zero (t on rupees per
                lot a day: mean / (standard deviation / sqrt(n)), n - 1).
    break-even  the half-spread at which a period's mean is zero: mean(P&L with no spread) / (2 legs x 20), Rs a unit.
    sizing      the test capital; short-straddle margin 13% of notional (0.13 x index open x 20, row 48's assumption, not a
                SPAN run) averaged over TEST; risk-managed = the most lots whose worst run over the whole record stays
                at or under 20% of capital; all-in = the most lots the margin allows (mclib.size_on_capital).
```

## The data behind it

Expiry days in the BSE files: 157; traded: 157; dropped: none. Index open: 152 days from the 09:15 index bar, 5 days from the Yahoo open
(the minute file ends 2026-07-02; Yahoo's open was used on 2025-10-30, 2026-07-09, 2026-07-16, 2026-07-23, 2026-07-30). On the 152 days with
both, the 09:15 bar's open and Yahoo's daily open differ by a median 34.7 points (largest 289.1). Settlement: 135 days from the BSE
UndrlygPric, 22 days from the BSE 2023 zip own-day Close; against Yahoo's daily close it differs by a median 0.00 points (largest 0.00, on
157 days). Within a day the BSE figure varies by at most 0.00 points across rows.

AMENDED AT REVIEW (a coding error, fixed to the rule as written above, before this report was saved): the first run took the day's FIRST
minute bar, which in this file is a pre-open bar stamped 09:00 or 09:09, found it was not 09:15 and fell back to Yahoo's daily open on 149
of 157 days. The code now takes the bar stamped 09:15, as the rule says. Both are shown so nothing is hidden. With Yahoo's daily open on
every day (reported, not graded) the strike differs on 64 of 157 (41%) days and the result is TEST Rs +2,466 a lot a day (t +3.28), TRAIN Rs
+1,137 (t +1.28); the gate reads PASS either way.

The strike sold was on average 25 points from the index open (largest 50; SENSEX strikes are 100 points apart). On 0 of 157 (0%) days it was
not the listed strike nearest the open, because that one did not trade on both legs. Median contracts traded at the sold strike: call
10,919,078, put 10,361,810 (TRAIN median 8,426,059 and 10,374,640, TEST 11,959,315 and 10,361,810); contracts as sensex_loader counts them.

One row is a calendar year; the columns count the expiry days falling on each weekday (SENSEX's expiry day moved more than once).

|   year |   Friday |   Thursday |   Tuesday |   Wednesday |
|-------:|---------:|-----------:|----------:|------------:|
|   2023 |       22 |          0 |         0 |           0 |
|   2024 |       47 |          5 |         0 |           0 |
|   2025 |        1 |         15 |        34 |           2 |
|   2026 |        0 |         28 |         0 |           3 |

What this table says: 2023: 22 Friday; 2024: 47 Friday, 5 Thursday; 2025: 1 Friday, 15 Thursday, 34 Tuesday, 2 Wednesday; 2026: 28 Thursday,
3 Wednesday.

## TRAIN, TEST and the whole record

One row is one period. Columns: expiry days traded; the average premium collected and the average payout, Rs a lot; the result a day after
cost, Rs a lot; its t-stat; the share of days that made money; the worst single day; the worst run; the break-even half-spread (the spread,
Rs a unit a leg, at which the period's average would be zero; the cost here assumes Rs 0.50).

| period                   |   expiry days |   premium Rs a lot |   payout Rs a lot |   Rs a lot a day |    t |   days positive % |   worst day Rs |   worst run Rs |   break-even half-spread Rs |
|:-------------------------|--------------:|-------------------:|------------------:|-----------------:|-----:|------------------:|---------------:|---------------:|----------------------------:|
| TRAIN 2023-08 to 2024-12 |            74 |           9,353.24 |          7,980.12 |         1,332.18 | 1.52 |             71.62 |     -21,149.42 |      39,379.50 |                       33.80 |
| TEST 2025-01 to 2026-07  |            83 |          10,935.27 |          7,916.81 |         2,974.56 | 3.64 |             74.70 |     -21,880.12 |      28,615.03 |                       74.86 |
| whole record             |           157 |          10,189.60 |          7,946.65 |         2,200.45 | 3.67 |             73.25 |     -21,880.12 |      39,379.50 |                       55.51 |
| since 2024               |           135 |          10,853.60 |          8,578.81 |         2,230.78 | 3.25 |             70.37 |     -21,880.12 |      39,379.50 |                       56.27 |

What this table says: TEST made Rs +2,975 a lot a day (t +3.64) and TRAIN Rs +1,332 (t +1.52). The average premium collected was Rs 10,190 a
lot and the average payout Rs 7,947; the trade keeps the difference, less about Rs 42 a day of charges and spread. Break-even half-spread in
TEST: Rs 74.86 a unit, far above the Rs 0.50 assumed: the spread is not what decides this trade; whether the first print can really be sold
is.

## Year by year

One row is one calendar year. Columns as above. 2023 starts in August and 2026 ends in July.

|   period |   expiry days |   premium Rs a lot |   payout Rs a lot |   Rs a lot a day |    t |   days positive % |   worst day Rs |   worst run Rs |   break-even half-spread Rs |
|---------:|--------------:|-------------------:|------------------:|-----------------:|-----:|------------------:|---------------:|---------------:|----------------------------:|
|     2023 |            22 |           6,115.05 |          4,067.54 |         2,014.30 | 2.50 |             90.91 |      -8,309.85 |       8,309.85 |                       50.86 |
|     2024 |            52 |          10,723.25 |          9,635.45 |         1,043.60 | 0.87 |             63.46 |     -21,149.42 |      39,379.50 |                       26.59 |
|     2025 |            52 |          10,480.62 |          7,852.04 |         2,585.57 | 2.32 |             69.23 |     -18,886.52 |      28,615.03 |                       65.14 |
|     2026 |            31 |          11,697.90 |          8,025.47 |         3,627.06 | 3.15 |             83.87 |     -21,880.12 |      21,880.12 |                       91.18 |

What this table says: 4 of 4 (100%) years made money: 2023 Rs +2,014 (t +2.50, 22 days); 2024 Rs +1,044 (t +0.87, 52 days); 2025 Rs +2,586
(t +2.32, 52 days); 2026 Rs +3,627 (t +3.15, 31 days).

## The five worst days

One row is one expiry day: the index open, the strike sold, the two opening prices (Rs a unit), the settlement, and the day's result in Rs a
lot after cost.

| date       |   index open |    strike |   call sold at |   put sold at |   settlement |   Rs a lot |
|:-----------|-------------:|----------:|---------------:|--------------:|-------------:|-----------:|
| 2026-02-19 |    83,975.98 | 84,000.00 |          80.30 |        329.95 |    82,498.14 | -21,880.12 |
| 2024-11-22 |    77,446.60 | 77,400.00 |         182.60 |        480.00 |    79,117.11 | -21,149.42 |
| 2024-06-07 |    75,108.72 | 75,100.00 |         329.80 |        209.95 |    76,693.36 | -21,125.76 |
| 2025-01-21 |    77,271.07 | 77,300.00 |         219.95 |        299.95 |    75,838.36 | -18,886.52 |
| 2024-07-26 |    80,048.37 | 80,000.00 |         261.95 |        201.00 |    81,332.72 | -17,443.90 |

What this table says: the worst day, 2026-02-19, collected Rs 8,205 a lot and paid out Rs 30,037: SENSEX settled -1,502 points from the
strike. Days like this are what the premium pays for.

## On the test capital

One row is a position size on the test capital. 'Risk-managed' is the most whole lots of 20 whose worst run on record stays at or under 20% of
capital; 'all-in' is the most the margin allows.

| size         |   lots of 20 |   margin needed, Rs |   profit per expiry day, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------------:|--------------------:|----------------------------:|-----------------------:|---------------------------------:|
| risk-managed |            4 |             830,327 |                     +11,898 |               -157,518 |                               16 |
| all-in       |            4 |             830,327 |                     +11,898 |               -157,518 |                               16 |

What this table says: at the risk-managed size of 4 lots it makes about Rs +11,898 per expiry day and the worst run on record would have
cost Rs 157,518; all-in at 4 lots the same run costs Rs 157,518, 16% of the capital.

The worst single day at the risk-managed size would have cost Rs 87,520 (9% of capital); all-in Rs 87,520. Margin is row 48's 13% of
notional assumption (about Rs 207,582 a lot over TEST), not a SPAN run. There are about 50 expiry days a year, about 4 a month: at the risk-
managed size that is about Rs +49,576 a month on the TEST average.

## The open-print caveat (rows 48 and 57, restated)

This trade sells at each leg's daily OPEN, the first trade of the day. Row 48 found, on NIFTY, that on 46 expiry days with one-minute prices
the daily open equals the 09:15 first trade, and one minute later the straddle was 14.5% cheaper, lower on 36 of 46 days; carried over, row
48's TEST profit fell from Rs +2,076 to about Rs +387 a lot a day at t 0.53. Row 57, on five years of NIFTY minute prices, found the expiry-
day straddle Rs 934 a lot richer at the 09:15 first trade than at 09:30, but only Rs 282 richer at the 09:16 first trade, about 60 seconds
later; held to settlement it made Rs +1,326 a day at the first trade (t 3.52) and Rs +732 sold at 09:16 (t 1.97). The first print can be
rich and gone within a minute, and a daily file cannot say whether a retail order would have been filled there. The same is assumed of
SENSEX's first print; it was not measured here.

The Rs 0.50 half-spread is row 48's figure for the unquoted first minute (costs.py keeps it as OPTION_HALF_SPREAD_FIRST_MINUTE), not a
SENSEX measurement. The charges include about Rs 3.3 a day of exchange fees on the settlement side, which is not a trade, as in row 48.

## Limits

Daily files hold one open price per contract, not a quote, and no bid-ask. Row 86 found next week's SENSEX contract thinly traded before
2025; on its own expiry day the at-the-money contract traded heavily in both halves (the medians above). The index open picks the strike but
each option's first trade can come seconds after the index's. The lot is held at 20 throughout, the lot row 70 used; per-unit results do not
depend on it. BSE's own lot column (NewBrdLotQty, in the files from 2024-01; the 2023 zips carry none) reads 10 units through 2024-11, both
10 and 20 from 2024-12-02, and 20 only from 2025-01-29. So in 2024 the real lot was 10, and per real lot those days' rupees are half those
shown.
