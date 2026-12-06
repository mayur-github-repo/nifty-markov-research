Is it working after cost? NO (TEST luck-wobble 0.89, the gate needs 2). It earns about Rs 2,397 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 150,204 (15% of capital).

# Row 84 - sell the NIFTY at-the-money straddle after an India VIX spike

What was tested. India VIX is the market's own estimate of how much NIFTY will move over the next month, read from option prices. When it
jumps, options get expensive. The idea: sell options right after the jump, because fear often fades and the options lose value fast (the
'volatility crush'). A spike day here is a day when India VIX closes at least 1.20 times its average over the previous 20 trading days. On
the first spike day (while no spike trade is already open) the rule sells one at-the-money straddle at the close: one call and one put at
the strike nearest the index, of the nearest expiry (weekly or monthly) with at least 4 trading days left. It buys both back at the close 3
trading days later. Prices are NSE's real end-of-day option prices. The control is the same trade done on every day that was NOT a spike
day, to show what selling on an ordinary day earns.

What happened. TEST half (2023 to 2026-09, the half that decides): 16 spike trades, average Rs +2,247 a lot per trade after cost, luck-
wobble (t-stat) 0.89; the control averaged Rs +463 a trade on 865 ordinary days. TRAIN half (2019-02 to 2022): 23 spike trades, average Rs
+1,065, luck-wobble 0.43; control Rs +486. Since 2024: 15 spike trades, average Rs +2,205 (control Rs +783). Worst single spike trade: Rs
-28,714 a lot, entered 2024-06-04. Worst losing run over all 39 spike trades: Rs 50,068 a lot.

The gate (all three must hold): TEST average above zero: yes; luck-wobble above 2: no (0.89); above the control's average: yes (Rs +2,247 vs
Rs +463). Result: FAIL.

What it means. The spike trade earned more than the ordinary-day trade in both halves, but its average is small next to its swings: with 16
TEST trades the luck-wobble is 0.89, well short of the 2 the row asked for. On this evidence the effect cannot be told apart from luck, and
row 84 closes as FAIL. Of the variants the row names (reported, not graded), 3 clear 2 in TEST (1.5-sigma strangle, same days and contract;
straddle, spike = ratio 1.10; straddle, spike = ratio 1.30); the variants section shows why that is not evidence for them.

How much to trust it. The TEST half has only 16 spike trades. Under about 50 trades an average is closer to an anecdote than a measurement
(GLOSSARY.md, 'n / count'): one or two big days can swing it.

Words used here, in short (full list in GLOSSARY.md): a straddle is a call and a put at the same strike; a strangle is a put below and a
call above the index; at-the-money means the strike nearest the index; the luck-wobble (t-stat) is the average divided by how much the
average would wobble from luck alone, and above 2 is hard to get by chance; the worst run is the largest fall of the running rupee total
from a high point to a later low; the half-spread is the cost of crossing half the gap between the buy and sell quotes.

## The row as registered (research/roadmap.md, printed verbatim)

```
| 84 | SELL NIFTY PREMIUM AFTER AN INDIA VIX SPIKE, the implied-volatility crush (registered 2026-10-15 at the owner's request, before any spike was lined up with an option price; row 80 had found that weeks the HMM called wild earned the most) | spike day = India VIX close at least 1.20 x its average close over the previous 20 trading days; on the first spike day while no spike trade is open, at that day's close SELL the NIFTY at-the-money straddle (call and put at the traded strike nearest the index close, both traded) of the nearest expiry with at least 4 trading days left, and BUY BACK at the close 3 trading days later (NSE close if traded, else settlement; a strike absent from the panel: Black-Scholes at India VIX x 1.25, at least intrinsic); one lot of 65. CONTROL: the identical trade entered on every non-spike day (overlapping, averaged). Reported, not graded: the 1.5 sigma strangle of the same contract (sigma from India VIX), holds of 1 and 5 days, and the spike threshold at 1.10 and 1.30 | data/options/nifty_daily_panel.csv.gz; data/INDIA VIX_yahoo_daily.csv; index as row 76 | TRAIN 2019-02 to 2022-12, TEST 2023-01 to 2026-09 | costs.option_round_trip on each leg plus Rs 0.10 a unit half-spread each way (at the money), Rs 0.05 for the strangle | TEST spike-day straddle profit per trade after cost above zero with t above 2 AND above the control's average per trade | not run | REGISTERED (2026-10-15), running |
```

## How the script reads the row

```
CONVENTIONS THE ROW LEAVES OPEN, FIXED IN 84_vix_spike.py BEFORE ANY PROFIT FIGURE WAS COMPUTED
    calendar   NSE trading days = the weekday dates of row 76's load_close() (official NIFTY closes; weekend special
               sessions are left out of every count, as row 50's trading calendar does). Plain weekdays after
               2026-09-30 are used only to count the days left to an expiry that lies past the data.
    spike      ratio = India VIX close / average of the previous 20 India VIX closes on file (today not included).
               Spike day: ratio at least 1.20. A trading day with no India VIX close on file is UNCLASSIFIED: it is
               neither a spike day nor a control day.
    contract   among the expiries the panel lists on the entry day, the nearest with at least 4 trading days left,
               where 'trading days left' = trading days after the entry day up to and including expiry day.
    strike     among the strikes of that expiry where BOTH the call and the put traded that day (contracts above 0
               and a close above 0), the one nearest the official index close; a tie goes to the lower strike. If
               there is none, the spike day is skipped and counted, and the next spike day may trade.
    entry      SELL each leg at its NSE closing price that day. One lot of 65.
    exit       the close 'hold' trading days later (hold = 3; 1 and 5 reported). Each leg is bought back at its
               NSE close if it traded that day; else at NSE's settlement price if that is above 0; a leg with no row
               in the panel that day (strike outside the stored band, or 2021-03-30, a trading day the panel lacks)
               or with a settlement printed as 0: Black-Scholes, zero interest rate, volatility = India VIX on the
               exit day (last close on file) x 1.25, time = calendar days to expiry / 365 (at least one day), and
               never below intrinsic value. On expiry day itself a leg that did not trade is worth its intrinsic
               value at the official close (NSE's final settlement) and is left to settle: no buyback spread.
    5-day hold if the exit day falls after expiry (expiry 4 trading days away), the legs are held to expiry and
               paid their intrinsic value at the official close of expiry day: no buyback, no exit spread.
    no overlap the next spike trade may open only on a spike day strictly after the previous trade's exit day.
    data end   a trade whose exit day lies after 2026-09-30 is dropped and counted.
    holiday    an expiry the file lists on a non-trading day (2023-06-29, which NSE moved to 2023-06-28 for a
               holiday) counts as expiring on the trading day before; on that day the file relabels the same
               contracts with the new date, and the buyback lookup follows them.
    control    the same trade (same structure, same hold) entered on every classified NON-spike day (ratio below
               the threshold), trades overlapping, each day weighted equally.
    strangle   sigma = India VIX / 100 x sqrt(calendar days to expiry / 365); put = the traded put strike nearest
               S exp(-1.5 sigma), call = the traded call strike nearest S exp(+1.5 sigma), each leg on its own, no
               distance cap (the distance from the target is reported); a tie goes to the lower strike. Entered on
               the straddle's spike-trade days, same contract, same hold.
    cost       each leg: costs.option_round_trip(price in x 65, price out x 65, legs=1) plus the half-spread x 65
               on the sale and again on the buyback (Rs 0.10 a unit straddle, Rs 0.05 strangle).
    split      by entry date: TRAIN 2019-02-01 to 2022-12-31, TEST 2023-01-01 to 2026-09-30.
    GATE       TEST spike straddle (threshold 1.20, hold 3): average profit per trade after cost above 0, with
               t = average / (standard deviation / sqrt(trades)) above 2, AND above the TEST control's average.
    sizing     margin 13% (mclib.MARGIN_PCT) of index close x 65 per straddle lot; mclib.size_on_capital on the
               TEST trades, worst run over all spike trades in date order; Rs a month = TEST total / 45 months.
```

## The data, and how many spike days there were

Option prices: data/options/nifty_daily_panel.csv.gz, NSE's end-of-day file, 998,834 contract rows on 1,898 days from 2019-02-01 to
2026-09-30 (it keeps strikes within 8% of each day's index). Index: official NIFTY closes (row 76's load_close). India VIX: data/INDIA
VIX_yahoo_daily.csv. Trading days from 2019-02-01: 1,890; of these 18 have no India VIX close on file and are left unclassified. Trading
days the option file lacks: 2021-03-30.

One row is a calendar year. Columns: trading days; days with no India VIX close; spike days (ratio at least 1.20); separate spikes (a spike
day whose previous day was not one); spike trades the rule took; spike days at the reported thresholds 1.10 and 1.30; control days (ordinary
days the same trade was priced on).

|   year |   trading days |   no VIX close (unclassified) |   spike days |   separate spikes (first day of a run) |   spike trades taken |   spike days at 1.10 |   spike days at 1.30 |   control days |
|-------:|---------------:|------------------------------:|-------------:|---------------------------------------:|---------------------:|---------------------:|---------------------:|---------------:|
|   2019 |            221 |                             2 |           15 |                                      5 |                    5 |                   48 |                    0 |            204 |
|   2020 |            250 |                             1 |           28 |                                      5 |                    9 |                   55 |                   21 |            221 |
|   2021 |            248 |                            10 |            7 |                                      3 |                    3 |                   29 |                    0 |            230 |
|   2022 |            248 |                             1 |           12 |                                      5 |                    6 |                   40 |                    4 |            235 |
|   2023 |            245 |                             0 |            1 |                                      1 |                    1 |                   22 |                    0 |            244 |
|   2024 |            246 |                             2 |           23 |                                      3 |                    7 |                   40 |                   17 |            221 |
|   2025 |            248 |                             1 |            4 |                                      1 |                    1 |                   24 |                    4 |            243 |
|   2026 |            184 |                             1 |           23 |                                      3 |                    7 |                   43 |                   15 |            157 |

What this table says: there were 113 spike days in all, but they bunch together, so the rule took 39 trades. Spike days not traded: a spike
trade was open 74. Busiest year: 2020 (28 spike days).

## The registered trade against its control, after cost

One row is a period. Rupees are per lot of 65 after the discount broker charges and the half-spread. 'Control' is the same trade entered on every
ordinary (non-spike) day; its trades overlap, so no luck-wobble is shown for it.

| period                         |   spike trades | won            |   premium collected a lot, Rs |   profit a trade, Rs |   luck-wobble (t) |   worst trade, Rs |   control trades |   control profit a trade, Rs |   spike minus control, Rs |
|:-------------------------------|---------------:|:---------------|------------------------------:|---------------------:|------------------:|------------------:|-----------------:|-----------------------------:|--------------------------:|
| TRAIN 2019-02 to 2022          |             23 | 13 of 23 (57%) |                        28,951 |                1,065 |              0.43 |           -21,248 |              890 |                          486 |                       580 |
| TEST 2023 to 2026-09 (decides) |             16 | 13 of 16 (81%) |                        39,336 |                2,247 |              0.89 |           -28,714 |              865 |                          463 |                     1,783 |
| since 2024                     |             15 | 12 of 15 (80%) |                        40,356 |                2,205 |              0.82 |           -28,714 |              621 |                          783 |                     1,423 |
| whole record                   |             39 | 26 of 39 (67%) |                        33,212 |                1,550 |              0.88 |           -28,714 |             1755 |                          475 |                     1,075 |

What this table says: in TEST the spike trade made Rs +2,247 a trade against Rs +463 for the control, a gap of Rs +1,783. The spike
average's own luck-wobble is about Rs 2,513, so the gap is 0.7 wobbles. It won 13 of 16 (81%) TEST trades. Break-even half-spread on TEST:
Rs 8.74 a unit (the rule pays Rs 0.10); above that, the TEST average turns negative. One trade weighs a lot here: the worst TEST trade
(2024-06-04, Rs -28,714) alone moves the TEST average by Rs 1,795 a trade.

## Year by year

One row is a calendar year of spike trades (one lot). The control columns are the same trade on that year's ordinary days.

|   year |   spike trades | won           |   profit a trade, Rs |   year total, Rs |   control trades |   control profit a trade, Rs |
|-------:|---------------:|:--------------|---------------------:|-----------------:|-----------------:|-----------------------------:|
|   2019 |              5 | 4 of 5 (80%)  |                  950 |            4,751 |              204 |                          369 |
|   2020 |              9 | 4 of 9 (44%)  |                  403 |            3,628 |              221 |                          640 |
|   2021 |              3 | 2 of 3 (67%)  |                1,013 |            3,040 |              230 |                          284 |
|   2022 |              6 | 3 of 6 (50%)  |                2,181 |           13,084 |              235 |                          640 |
|   2023 |              1 | 1 of 1 (100%) |                2,866 |            2,866 |              244 |                         -349 |
|   2024 |              7 | 4 of 7 (57%)  |               -2,012 |          -14,082 |              221 |                          709 |
|   2025 |              1 | 1 of 1 (100%) |                  435 |              435 |              243 |                          929 |
|   2026 |              7 | 7 of 7 (100%) |                6,676 |           46,730 |              157 |                          659 |

What this table says: spike trades made money in 7 of 8 years that had any. Best year 2026 (Rs +46,730), worst year 2024 (Rs -14,082). Since
2024: 15 trades, Rs +33,082 in total, Rs +2,205 a trade (control Rs +783). Inside TEST, 2026 alone made Rs +46,730 on 7 trades; the earlier
TEST years together made Rs -10,782 on 9 trades.

## The worst trades and the worst run

One row is one of the five worst spike trades (one lot): dates, India VIX and its ratio to the 20-day average on the entry day, the strike,
the index at entry and exit, the premium taken in and the result after cost.

| entry      | exit       |   India VIX |   VIX / 20-day average |   strike |   index at entry |   index at exit |   premium collected, Rs |   profit, Rs |
|:-----------|:-----------|------------:|-----------------------:|---------:|-----------------:|----------------:|------------------------:|-------------:|
| 2024-06-04 | 2024-06-07 |       26.75 |                   1.29 |    21900 |        21,884.50 |       23,290.15 |               64,125.75 |   -28,713.81 |
| 2020-02-26 | 2020-03-02 |       18.26 |                   1.22 |    11700 |        11,678.50 |       11,132.75 |               16,149.25 |   -21,247.89 |
| 2020-03-09 | 2020-03-13 |       30.80 |                   1.73 |    10500 |        10,451.45 |        9,955.20 |               30,559.75 |   -19,711.76 |
| 2022-03-07 | 2022-03-10 |       29.33 |                   1.25 |    15850 |        15,863.15 |       16,594.90 |               46,254.00 |   -10,365.37 |
| 2021-09-20 | 2021-09-23 |       17.49 |                   1.24 |    17400 |        17,396.90 |       17,822.95 |               23,533.25 |    -8,308.32 |

What this table says: the worst trade lost Rs 28,714 a lot, 0.4 times the premium it collected. The worst losing run, adding trades up in
date order, was Rs 50,068 a lot over the whole record and Rs 34,992 within TEST.

## How the buybacks were priced

One row is a variant (spike trades only, plus the registered trade's control); the columns count option legs by how their exit price was
found: NSE's closing price (the leg traded), NSE's settlement price (it did not trade), the Black-Scholes formula (the strike was not stored
that day, or its settlement was printed as 0), or intrinsic value at expiry.

| variant                                       |   legs |   NSE close |   NSE settlement price |   formula: strike not in the panel |   formula: settlement printed as 0 |   expiry day, untraded: intrinsic value |   held to expiry, paid intrinsic value |
|:----------------------------------------------|-------:|------------:|-----------------------:|-----------------------------------:|-----------------------------------:|----------------------------------------:|---------------------------------------:|
| REGISTERED: straddle, ratio 1.20, hold 3 days |     78 |          76 |                      0 |                                  2 |                                  0 |                                       0 |                                      0 |
| 1.5-sigma strangle, same days and contract    |     78 |          64 |                      0 |                                 14 |                                  0 |                                       0 |                                      0 |
| straddle, buy back after 1 day                |    126 |         124 |                      0 |                                  2 |                                  0 |                                       0 |                                      0 |
| straddle, buy back after 5 days               |     58 |          42 |                      0 |                                  2 |                                  0 |                                       0 |                                     14 |
| straddle, spike = ratio 1.10                  |    212 |         210 |                      0 |                                  2 |                                  0 |                                       0 |                                      0 |
| straddle, spike = ratio 1.30                  |     40 |          38 |                      0 |                                  2 |                                  0 |                                       0 |                                      0 |
| control of the registered trade               |   3510 |        3506 |                      0 |                                  4 |                                  0 |                                       0 |                                      0 |

What this table says: for the registered trade 76 of 78 legs were bought back at a real closing price, 0 at the settlement price and 2 by
the formula.

## What it would mean on the test capital

Margin is assumed at 13% of contract value per straddle lot (about Rs 193,366 in TEST), not a SPAN run. Profit a month = the TEST total
divided by 45 months; the worst run is over all spike trades.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      3 |             580,099 |                 +2,397 |               -150,204 |                               15 |
| all-in       |      5 |             966,831 |                 +3,994 |               -250,340 |                               25 |

What this table says: at the risk-managed size of 3 lots it makes about Rs +2,397 per month and the worst run on record would have cost Rs
150,204; all-in at 5 lots the same run costs Rs 250,340, 25% of the capital.

## Reported, not graded: the variants the row names

One row is a variant: the registered trade first, then each change the row names, one at a time. Each variant has its own control (the same
changed trade on that variant's ordinary days). These are shown for context: none of them is graded, and picking the best-looking one now
would be choosing after seeing the answer.

| variant                                       |   TRAIN trades |   TRAIN profit a trade, Rs |   TRAIN t |   TEST trades |   TEST profit a trade, Rs |   TEST t |   TEST control profit a trade, Rs |   since 2024 trades |   since 2024 profit a trade, Rs |   worst trade, Rs |   worst run, Rs |   TEST break-even half-spread, Rs a unit |
|:----------------------------------------------|---------------:|---------------------------:|----------:|--------------:|--------------------------:|---------:|----------------------------------:|--------------------:|--------------------------------:|------------------:|----------------:|-----------------------------------------:|
| REGISTERED: straddle, ratio 1.20, hold 3 days |             23 |                      1,065 |      0.43 |            16 |                     2,247 |     0.89 |                               463 |                  15 |                           2,205 |           -28,714 |          50,068 |                                     8.74 |
| 1.5-sigma strangle, same days and contract    |             23 |                        480 |      0.30 |            16 |                     1,702 |     2.02 |                               411 |                  15 |                           1,760 |           -23,981 |          40,545 |                                     6.59 |
| straddle, buy back after 1 day                |             36 |                        702 |      0.68 |            27 |                     1,098 |     1.14 |                               186 |                  26 |                           1,063 |           -28,489 |          36,947 |                                     4.32 |
| straddle, buy back after 5 days               |             17 |                     -2,108 |     -0.31 |            12 |                     6,291 |     1.24 |                               378 |                  11 |                           6,147 |           -89,376 |         141,598 |                                    29.13 |
| straddle, spike = ratio 1.10                  |             59 |                        553 |      0.45 |            47 |                     4,265 |     2.86 |                               144 |                  37 |                           4,708 |           -32,956 |          45,016 |                                    16.51 |
| straddle, spike = ratio 1.30                  |              8 |                      4,529 |      0.63 |            12 |                     6,739 |     3.10 |                               489 |                  12 |                           6,739 |           -32,956 |          45,016 |                                    26.02 |

What this table says: the variant with the highest TEST luck-wobble is 'straddle, spike = ratio 1.30' at 3.10 (Rs +6,739 a trade against Rs
+489 for its control). Read that with care. The registered trade's worst TEST day was 2024-06-04 (Rs -28,714). Variants that also sold the
straddle or strangle that day: REGISTERED: straddle, ratio 1.20, hold 3 days; 1.5-sigma strangle, same days and contract; straddle, buy back
after 1 day. Variants that did not (a trade was already open, or the day did not reach their threshold): straddle, buy back after 5 days;
straddle, spike = ratio 1.10; straddle, spike = ratio 1.30. With so few trades, whether a rule happens to sell on one bad day can decide its
luck-wobble, so a variant that looks better here is not evidence for its setting; it would need its own registered test on new data.
Strangle legs more than 100 points from their 1.5-sigma target: 7 of 78.

## Known limits

1. Few trades. Spikes are rare and come in clusters, so each half holds only a few dozen trades at most; one crash week can decide a half.
2. Prices are NSE's daily closing prices (an average of the last 30 minutes), not quotes a trader was filled at; the half-spread is the
project's measured figure for at-the-money weekly options in calm conditions, and spreads widen on exactly the days a spike happens. 3.
Margin is an assumed 13% of contract value; on spike days brokers often ask for more. 4. Buybacks of strikes the file did not store use a
formula, counted above. 5. The control's trades overlap (a new one every day), so it has no honest luck-wobble; it is a yardstick, not a
test.

Files: results/84_trades.csv (every spike trade of every variant, one row each), results/84_daily.csv (the trade priced on every day, all
holds and both structures: the controls are built from it).
