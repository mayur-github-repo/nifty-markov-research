Is it working after cost? NO. On TEST the six-name book loses about Rs 4 a week with Rs 1 lakh a leg (t -0.00), worst run Rs 348,461; six legs need about Rs 11.7 lakh of margin, more than the test capital.

# Step 85 - the Medallion-shaped weekly reversal in single-stock futures, concentrated to six names

Terms are explained in plain words in GLOSSARY.md (project root). Every figure here is after cost.

## The answer in plain words

The gate is not met: on TEST the average week is -0.001% after cost with t -0.00, below zero; and on TRAIN the average week is -0.070% after
cost, not above zero.

Two held legs whose one-day falls were demergers left unadjusted in the price data were corrected after the first run (see AMENDED AT REVIEW
below); the verdict is the same with or without the correction.

t is how many 'luck wobbles' the average is away from zero (the average divided by its standard error); above 2 means luck alone would
rarely produce it. Weeks won: TEST 196 of 398 (49%), TRAIN 182 of 365 (50%). Since 2024: -0.143% a week, t -0.84, 64 of 142 (45%) weeks won.

Even if it worked, the test capital cannot carry it: six stock-futures legs at the minimum contract size of about Rs 15 lakh each (web-reported,
not checked in this project's data) are about Rs 90 lakh of positions, and at this project's margin assumption of 13% of contract value that
is Rs 11.7 lakh of margin before any loss. Both sizes the owner's rules ask for, risk-managed and all-in, are zero books.

## Pre-registered rule (roadmap row 85, verbatim)

```
| 85 | THE MEDALLION-SHAPED WEEKLY REVERSAL IN SINGLE-STOCK FUTURES, concentrated to a retail size (row 38 adapted; registered 2026-10-15 at the owner's request, before any stock return was ranked for it) | every Friday close (the week's last trading day): rank the stocks that have NSE futures that day by their return over the previous 5 trading days; BUY the 3 worst and SELL the 3 best through futures, equal rupee notional, hold to the next week's last trading day close; skip a stock with fewer than 260 days of history or a split-sized move (over +100% or under -50% in a day) in the 5 days. Reported, not graded: the same with the 10 worst and best; NIFTY below its 200-day average against above (row 41's split) | data/eod2_data/daily (adjusted closes, to 2026-09-25); universe from data/options/fo_stock_symbols_by_date.csv where it has the date, else the F&O list of 2021-12-31 (row 20, survivorship-biased, labelled) | TRAIN 2012-2018 (2021-12-31 list), TEST 2019-02 to 2026-09 (per-date list) | costs.futures_round_trip on each leg plus a STATED 0.05% of notional spread per leg round trip, break-even reported | TEST weekly book return after cost above zero with t above 2 AND TRAIN above zero; the test capital feasibility (stock futures' minimum contract value against margin) reported plainly | not run | REGISTERED (2026-10-15), running |
```

Check: the copy above is the one held in 85_stock_futures_reversal.py, and it matches the roadmap's row 85 word for word.

Plain words. A future is a contract to buy or sell a share later at a price fixed now; it moves rupee for rupee with the share, so buying
one is like owning the share and selling one is like being short the share (gaining when it falls). Every Friday at the close, the stocks
that have futures are ranked by how much they moved over the last five trading days. The rule buys the three that fell most and sells the
three that rose most, the same rupees in each (equal notional; notional is the full value of the position), and closes all six a week later.
This is short-term reversal: last week's losers tend to bounce and last week's winners tend to give some back. Holding both sides at once
means a market-wide rise or fall mostly cancels out.

## Choices the row does not settle, fixed in the script before any return was ranked

- Signal day: Friday, or the last earlier weekday that traded when Friday was a holiday. The 19 weekend special sessions since 2010
(muhurat, budget day, the 2024 back-up-site sessions) count as trading days inside a look-back or a hold but are never signal days.

- Five trading days back means five rows back on NIFTY's trading calendar. A stock needs a close on both days; a missing close in between is
skipped over, and the split check looks at every move between consecutive closes.

- 260 days of history means 260 closes on or before the signal day in the stock's eod2 file.

- Ties in the ranking are broken by name. A week with fewer than 6 eligible names (20 for the 10-name book) is skipped. The five signal
weeks of January 2019 belong to neither period (TRAIN ends 2018-12-31, TEST starts 2019-02-01).

- Exit at the next signal day's close. If a held stock has no close that day, its last close inside the week is used (a contract on a stock
that stops trading settles at its last price); with no close at all, the leg is dropped. A held stock's move beyond +100% or -50% inside the
week is kept, because a collapse is a real loss, and listed.

- Every leg pays a full round trip every week, even a name that stays in the book; the registered rule rebuilds the book weekly. No roll
cost: in expiry week the book is opened in the next month's contract.

- Carry (a future sits above the share price by about the interest rate and drifts down to it) is not charged: on equal notional the long
legs lose it and the short legs gain it, so it cancels.

- Data hygiene from row 20: a day with zero volume, a non-positive price, or an open or close outside the day's range is blanked. Row 20's
Rs 10 price floor is not applied, because row 85 does not register it.

- Regime, as row 41: DOWN when NIFTY's official close on the trading day before the signal is below its 200-day average, UP otherwise; NIFTY
closes from 76_weekly_otm_selling.load_close().

## AMENDED AT REVIEW (after the first run)

The first run kept every move inside a hold, as pre-committed above, because a collapse is a real loss. Two held legs then turned out to
carry a one-day fall that is not a price move but a demerger (a company splitting off a business into a new listed company, with
shareholders receiving its shares) that eod2 did not adjust, although the registered data cell says 'adjusted closes' and the exchange
adjusts open futures for a demerger, so no futures holder lost that money:

- ADANIENT 2015-06-03: -82.8% in one day; row 20 found it unadjusted; ADANITRANS (new ISIN) lists from 2015-07-31.

- TMPV 2025-10-14: -40.2% in one day; Tata Motors' demerger; TMCV (new ISIN) lists from 2025-11-12.

Criterion: a single-day fall that is an unadjusted demerger in eod2, shown on disk by a new company under a new ISIN (the share's ID number)
listing within weeks of the ex-date, or already found unadjusted by row 20. Fix: that stock's closes before the ex-date are multiplied by
the day's close ratio, as an adjusted close would be, so the day reads as a zero move. This also removes the fake fall from the next weeks'
five-day ranking (TMPV would otherwise have been bought again on 2025-10-17) and lets ADANIENT be ranked on 2015-06-05 and 2015-06-12, which
the split check had skipped. Graded figures below use the fix.

As first computed: TRAIN -0.106% a week (t -0.77), TEST -0.019% a week (t -0.14, Rs -112 a week with Rs 1 lakh a leg). Amended: TRAIN
-0.070% (t -0.53), TEST -0.001% (t -0.00, Rs -4). The amendment changed 3 weekly books of the six-name book and 3 of the twenty-name book;
the verdict is the same under both. eod2 does not adjust demergers, so smaller ones may remain uncorrected; on a three-name book that
touches at most a few legs. The scan of large moves is in the data notes at the end.

## Cost

costs.futures_round_trip charges 0.0568% of the contract value to open and close one stock-futures leg at the discount broker (statutory charges;
brokerage is nil, so the percent is the same at any size). The row adds a stated 0.05% of notional per leg round trip for the bid-ask spread
(the gap between the best buying and selling price). Total: 0.1068% of each leg's value every week. On a Rs 1 lakh leg that is Rs 106.79; on
the six-leg book Rs 641 a week.

## Universe and data

One row is one period. The columns count signal weeks, weeks the book was traded, and the names behind each week: on the F&O list (the
stocks with futures), with prices in eod2, and finally ranked after the registered filters.

| period   |   signal weeks |   weeks traded (3+3) |   weeks traded (10+10) |   names on the list, average |   names with eod2 prices, average |   names ranked, average |   names ranked, fewest | list            |
|:---------|---------------:|---------------------:|-----------------------:|-----------------------------:|----------------------------------:|------------------------:|-----------------------:|:----------------|
| TRAIN    |            365 |                  365 |                    365 |                          197 |                               194 |                     166 |                    154 | 2021-12-31 list |
| TEST     |            399 |                  398 |                    398 |                          183 |                               180 |                     180 |                      0 | per-date list   |

What this table says: apart from 1 skipped week(s), every week had far more than the six (or twenty) names the book needs. On TEST 399 of
399 signal days had their own rows in the per-date list, so 0 weeks used the 10-day fallback to an earlier list date.

Skipped week(s), six-name book: 2020-02-07 (TEST): its look-back start, 2020-02-01, was a weekend special session that NIFTY's file has and
eod2 does not, so no stock had a close five trading days back. The twenty-name book skipped 1 week(s): 2020-02-07. eod2 also lacks the
muhurat sessions of 2019-10-27 and 2020-11-14; where such a day falls inside a look-back the five-day return simply spans it.

Names with prices but not ranked, average per week (TRAIN / TEST): no close on the signal day 23.9 / 0.0; no close five days earlier 0.1 /
0.3; under 260 days of history 4.4 / 0.0; a split-sized move in the five days 0.00 / 0.02.

Survivorship. TRAIN uses the 197 names that had futures on 2021-12-31 for every week from 2012 to 2018. That list is SURVIVORSHIP-BIASED:
names that left the F&O list or collapsed before 2021 are not in it, and some names in it had no futures yet in 2012. 3 of the 197 have no
eod2 file (HDFC, IDFC, MINDTREE). TEST uses the list for each day, which is survivorship-free, but 16 of its symbols have no eod2 file,
mostly merged or delisted names: ALBK, BHARATFIN, DHFL, EQUITAS, HDFC, HEXAWARE, IDFC, JETAIRWAYS, MINDTREE, ORIENTBANK, RELCAPITAL,
SREINFRA, SYNDIBANK, TATAMTRDVR, TV18BRDCST, UJJIVAN. They fill 1,059 name-weeks of TEST (2.7 a week on average). DHFL, JETAIRWAYS and
RELCAPITAL are among them; they were well-known collapses of 2019 (general knowledge, not checked against data on disk), so the BUY side
misses some of the worst losers it would have picked that year.

Data: 314 eod2 files; 2,232 stock-days blanked by the hygiene rule across their whole history; 615 eod2 rows fall on days NIFTY did not
trade and are ignored. Closes are adjusted for splits and bonuses, not for dividends.

## The gate: weekly book return after cost

One row is one window of signal weeks for the six-name book (3 bought, 3 sold). Columns: weeks traded; the average week after cost as a
percent of the book's gross notional; t (luck wobbles from zero); p (the chance luck alone gives a result this far from zero, either way);
weeks won k of n; the average week in rupees with Rs 1 lakh in each leg (a Rs 6 lakh book); the worst single week; and the worst run (the
largest fall from a high point of the running rupee total to a later low). The last two rows are the figures as first computed, before the
review amendment, shown for comparison; they are not graded.

| window                  |   weeks | after cost, % a week   |      t |     p | weeks won        |   Rs a week |   worst week, Rs |   worst run, Rs |
|:------------------------|--------:|:-----------------------|-------:|------:|:-----------------|------------:|-----------------:|----------------:|
| TRAIN 2012-2018         |     365 | -0.070%                | -0.530 | 0.596 | 182 of 365 (50%) |        -422 |          -60,992 |        -548,775 |
| TEST 2019-02 to 2026-09 |     398 | -0.001%                | -0.000 | 0.996 | 196 of 398 (49%) |          -4 |          -72,832 |        -348,461 |
| TEST since 2024         |     142 | -0.143%                | -0.840 | 0.404 | 64 of 142 (45%)  |        -858 |          -31,729 |        -163,436 |
| whole record            |     763 | -0.034%                | -0.360 | 0.722 | 378 of 763 (50%) |        -204 |          -72,832 |        -595,097 |
| TRAIN as first computed |     365 | -0.106%                | -0.770 | 0.442 | 182 of 365 (50%) |        -637 |          -82,352 |        -627,166 |
| TEST as first computed  |     398 | -0.019%                | -0.140 | 0.892 | 196 of 398 (49%) |        -112 |          -72,832 |        -355,747 |

What this table says: TEST -0.001% a week with t -0.00 (not above 2) and TRAIN -0.070% (not above zero), so the gate is NOT MET. In rupees
that is about Rs -4 a week on TEST for a Rs 6 lakh book, no different from zero (t between -1 and +1). The figures as first computed also
fail the gate.

## Break-even cost

Break-even is the cost per leg round trip at which the average week would be exactly zero. TEST: 0.106% of notional per leg; TRAIN: 0.036%.
This book pays 0.107% (0.057% statutory + 0.05% stated spread). On TEST the break-even is below the cost paid, by 0.001 points. For
comparison, row 37's five-day reversal on cash stocks broke even at 0.143% per round trip.

## By year (the six-name book)

One row is one calendar year of signal weeks. Columns: the period it belongs to; weeks traded; the average number of names ranked; the
average week after cost; its t; weeks won; the year's total in rupees with Rs 1 lakh in each leg; and the worst single week.

|   year | period   |   weeks |   names ranked, average | after cost, % a week   |      t | weeks won      |   Rs for the year |   worst week, Rs |
|-------:|:---------|--------:|------------------------:|:-----------------------|-------:|:---------------|------------------:|-----------------:|
|   2012 | TRAIN    |      52 |                     157 | +0.225%                |  0.550 | 30 of 52 (58%) |           +70,328 |          -60,992 |
|   2013 | TRAIN    |      52 |                     160 | -0.333%                | -0.930 | 24 of 52 (46%) |          -103,816 |          -56,250 |
|   2014 | TRAIN    |      52 |                     163 | +0.368%                |  1.130 | 30 of 52 (58%) |          +114,941 |          -47,560 |
|   2015 | TRAIN    |      52 |                     164 | -0.262%                | -0.840 | 21 of 52 (40%) |           -81,595 |          -44,918 |
|   2016 | TRAIN    |      53 |                     165 | -0.262%                | -0.760 | 23 of 53 (43%) |           -83,215 |          -49,698 |
|   2017 | TRAIN    |      52 |                     172 | -0.540%                | -1.630 | 26 of 52 (50%) |          -168,432 |          -56,038 |
|   2018 | TRAIN    |      52 |                     179 | +0.314%                |  0.850 | 28 of 52 (54%) |           +97,839 |          -24,562 |
|   2019 | TEST     |      48 |                     162 | -0.233%                | -0.440 | 25 of 48 (52%) |           -67,104 |          -52,803 |
|   2020 | TEST     |      51 |                     137 | +0.820%                |  1.450 | 30 of 51 (59%) |          +251,011 |          -72,832 |
|   2021 | TEST     |      53 |                     162 | -0.494%                | -1.440 | 24 of 53 (45%) |          -156,958 |          -47,897 |
|   2022 | TEST     |      52 |                     193 | +0.161%                |  0.540 | 28 of 52 (54%) |           +50,331 |          -26,387 |
|   2023 | TEST     |      52 |                     185 | +0.138%                |  0.420 | 25 of 52 (48%) |           +43,067 |          -29,455 |
|   2024 | TEST     |      52 |                     184 | +0.011%                |  0.030 | 25 of 52 (48%) |            +3,318 |          -31,729 |
|   2025 | TEST     |      52 |                     216 | -0.105%                | -0.410 | 24 of 52 (46%) |           -32,782 |          -24,755 |
|   2026 | TEST     |      38 |                     209 | -0.405%                | -1.220 | 15 of 38 (39%) |           -92,371 |          -20,717 |

What this table says: 7 of 15 years ended positive after cost. Since 2024 the book made -121,835 over 142 weeks (-0.143% a week, t -0.84).

## Worst week and worst run

Worst single week on TEST: Rs -72,832 with Rs 1 lakh a leg (signal 2020-05-29); on TRAIN Rs -60,992 (signal 2012-11-09). Best week on TEST
Rs +67,658. Worst run: TEST Rs 348,461, TRAIN Rs 548,775, whole record Rs 595,097, all with Rs 1 lakh a leg. At about Rs 15 lakh a leg the
TEST worst week is Rs -1,092,482 (109% of the test capital) and the TEST worst run Rs 5,226,911 (523%).

The three worst TEST weeks, with each leg's stock return over the week in percent: 2020-05-29: Rs -72,832; bought TORNTPHARM +0.22; ASHOKLEY
+14.15; BHARTIARTL +5.75; sold IDEA +60.31; ZEEL +12.34; JINDALSTEL +19.66 | 2019-04-12: Rs -52,803; bought DLF +0.69; RPOWER -13.68;
SAMMAANCAP -3.56; sold ASHOKLEY +0.21; CCAVENUE +5.93; PCJEWELLER +29.46 | 2019-02-01: Rs -51,096; bought VEDL -4.93; YESBANK -5.66; STAR
-5.81; sold DISHTV +22.34; ZEEL +12.53; JUBLFOOD -0.81.

## The 10 worst and best (reported, not graded)

One row is one window for the twenty-name book (10 bought, 10 sold), with the same columns as the gate table. Rupees are for Rs 1 lakh in
each of the 20 legs, a Rs 20 lakh book, so compare percents, not rupees, with the six-name book.

| window                  |   weeks | after cost, % a week   |      t |     p | weeks won        |   Rs a week |   worst week, Rs |   worst run, Rs |
|:------------------------|--------:|:-----------------------|-------:|------:|:-----------------|------------:|-----------------:|----------------:|
| TRAIN 2012-2018         |     365 | +0.132%                |  1.670 | 0.096 | 188 of 365 (52%) |      +2,637 |         -147,232 |        -323,162 |
| TEST 2019-02 to 2026-09 |     398 | -0.092%                | -1.100 | 0.270 | 183 of 398 (46%) |      -1,832 |         -114,789 |      -1,179,819 |
| TEST since 2024         |     142 | -0.241%                | -2.210 | 0.029 | 55 of 142 (39%)  |      -4,821 |          -87,553 |        -772,487 |
| whole record            |     763 | +0.015%                |  0.270 | 0.790 | 371 of 763 (49%) |        +306 |         -147,232 |      -1,179,819 |

What this table says: the wider book averages -0.092% a week on TEST (t -1.10) and +0.132% on TRAIN (t +1.67), against -0.001% and -0.070%
for the six-name book; since 2024 -0.241% (t -2.21). Being reported only, it cannot change the verdict.

One row is one calendar year for the twenty-name book, with the same columns as the six-name year table.

|   year | period   |   weeks |   names ranked, average | after cost, % a week   |      t | weeks won      |   Rs for the year |   worst week, Rs |
|-------:|:---------|--------:|------------------------:|:-----------------------|-------:|:---------------|------------------:|-----------------:|
|   2012 | TRAIN    |      52 |                     157 | -0.003%                | -0.010 | 19 of 52 (37%) |            -2,653 |          -65,428 |
|   2013 | TRAIN    |      52 |                     160 | +0.345%                |  1.450 | 29 of 52 (56%) |          +358,578 |          -82,528 |
|   2014 | TRAIN    |      52 |                     163 | +0.395%                |  1.490 | 34 of 52 (65%) |          +410,692 |         -147,232 |
|   2015 | TRAIN    |      52 |                     164 | +0.154%                |  1.000 | 25 of 52 (48%) |          +160,414 |          -44,919 |
|   2016 | TRAIN    |      53 |                     165 | +0.027%                |  0.130 | 30 of 53 (57%) |           +28,119 |          -71,145 |
|   2017 | TRAIN    |      52 |                     172 | -0.129%                | -0.750 | 25 of 52 (48%) |          -133,879 |          -66,579 |
|   2018 | TRAIN    |      52 |                     179 | +0.136%                |  0.730 | 26 of 52 (50%) |          +141,397 |          -57,995 |
|   2019 | TEST     |      48 |                     162 | -0.476%                | -1.590 | 24 of 48 (50%) |          -456,659 |         -114,789 |
|   2020 | TEST     |      51 |                     137 | +0.755%                |  2.290 | 29 of 51 (57%) |          +770,529 |          -51,682 |
|   2021 | TEST     |      53 |                     162 | -0.438%                | -2.240 | 22 of 53 (42%) |          -464,726 |          -80,218 |
|   2022 | TEST     |      52 |                     193 | +0.229%                |  1.110 | 27 of 52 (52%) |          +237,918 |          -44,026 |
|   2023 | TEST     |      52 |                     185 | -0.126%                | -0.680 | 26 of 52 (50%) |          -131,552 |          -73,939 |
|   2024 | TEST     |      52 |                     184 | -0.273%                | -1.520 | 18 of 52 (35%) |          -283,868 |          -40,658 |
|   2025 | TEST     |      52 |                     216 | -0.037%                | -0.220 | 24 of 52 (46%) |           -38,072 |          -48,785 |
|   2026 | TEST     |      38 |                     209 | -0.477%                | -2.100 | 13 of 38 (34%) |          -362,678 |          -87,553 |

What this table says: it shows in which years the wider book made or lost money after cost; it is reported for comparison only.

## Downtrend against uptrend (row 41's split; reported, not graded)

One row is one book in one period and one regime. DOWN means NIFTY closed below its 200-day average (the average of the last 200 closes) on
the trading day before the signal; UP means at or above it. Columns: weeks; the average week after cost; t; weeks won; the average week in
rupees with Rs 1 lakh a leg.

| book   | period   | regime   |   weeks | after cost, % a week   |      t | weeks won        |   Rs a week |
|:-------|:---------|:---------|--------:|:-----------------------|-------:|:-----------------|------------:|
| 3+3    | TRAIN    | DOWN     |      86 | +0.367%                |  1.150 | 45 of 86 (52%)   |      +2,202 |
| 3+3    | TRAIN    | UP       |     279 | -0.205%                | -1.440 | 137 of 279 (49%) |      -1,231 |
| 3+3    | TEST     | DOWN     |     102 | +0.622%                |  1.920 | 59 of 102 (58%)  |      +3,730 |
| 3+3    | TEST     | UP       |     296 | -0.215%                | -1.490 | 137 of 296 (46%) |      -1,290 |
| 10+10  | TRAIN    | DOWN     |      86 | +0.498%                |  2.670 | 51 of 86 (59%)   |      +9,953 |
| 10+10  | TRAIN    | UP       |     279 | +0.019%                |  0.230 | 137 of 279 (49%) |        +383 |
| 10+10  | TEST     | DOWN     |     102 | +0.388%                |  1.840 | 58 of 102 (57%)  |      +7,759 |
| 10+10  | TEST     | UP       |     296 | -0.257%                | -3.100 | 125 of 296 (42%) |      -5,137 |

What this table says: the downtrend weeks are positive after cost in 4 of 4 rows and the uptrend weeks are negative in 3 of 4; for the six-
name book on TEST that is +0.622% a week in a downtrend (t +1.92) against -0.215% in an uptrend.

One row is one book in one period. The gap is the DOWN average minus the UP average; its luck wobble is the ordinary two-sample standard
error (Welch, as row 41); wobbles = gap / luck wobble; p is two-sided.

| book   | period   | DOWN minus UP, % a week   | luck wobble of the gap   |   wobbles |     p |
|:-------|:---------|:--------------------------|:-------------------------|----------:|------:|
| 3+3    | TRAIN    | +0.572%                   | 0.349%                   |     1.640 | 0.101 |
| 3+3    | TEST     | +0.837%                   | 0.355%                   |     2.360 | 0.018 |
| 10+10  | TRAIN    | +0.479%                   | 0.205%                   |     2.330 | 0.020 |
| 10+10  | TEST     | +0.645%                   | 0.226%                   |     2.850 | 0.004 |

What this table says: for the six-name book the downtrend weeks differ from the uptrend weeks by +0.572% a week on TRAIN (p 0.101) and
+0.837% on TEST (p 0.018); both periods point the same way, and the downtrend weeks alone are +0.622% a week on TEST (t +1.92). Four gaps
were looked at, so one of them reaching p below 0.05 by luck is not rare. Row 41 found the cash version stronger in downtrends; a split
found here is reported only and would need its own registered row before anyone acts on it.

## Can the test capital run it? (feasibility; reported, not graded)

Minimum size. Since late 2024 a single-stock futures contract must be worth at least about Rs 15 lakh (SEBI's rule as reported on the web:
web-reported, not verified here, as no recent stock F&O bhavcopy is on disk; check it before acting). Lot sizes are fixed by the exchange
for months at a time, so real contracts are usually worth more than the minimum, and equal rupees in every leg can only be approximated with
whole lots.

One row is one book at the minimum contract size of about Rs 15 lakh a leg. Columns: legs; total position value; margin at this project's
assumption of 13% of contract value (mclib.MARGIN_PCT); that margin as a share of the test capital; and the TEST average week, worst week and
worst run at that size.

| book                  |   legs |   positions, Rs lakh |   margin at 13%, Rs lakh |   margin, % of the test capital |   TEST Rs a week |   TEST worst week, Rs |   TEST worst run, Rs |   worst run, % of the test capital |
|:----------------------|-------:|---------------------:|-------------------------:|--------------------------:|-----------------:|----------------------:|---------------------:|-----------------------------:|
| 3+3 (registered)      |      6 |                   90 |                   11.700 |                       117 |              -56 |            -1,092,482 |           -5,226,911 |                          523 |
| 10+10 (reported only) |     20 |                  300 |                   39.000 |                       390 |          -27,479 |            -1,721,830 |          -17,697,291 |                         1770 |

What this table says: the registered six-leg book needs about Rs 90 lakh of positions and Rs 11.7 lakh of margin at 13%, already more than
the whole the test capital before any loss or any buffer; the twenty-leg book needs Rs 39 lakh. So the risk-managed size (the most books whose
worst run stays within 20% of capital) and the all-in size (the most books the margin allows) are both zero books on the test capital.

Margin note. The brief for this run put the six legs at roughly Rs 18-20 lakh of margin. At the project's 13% the arithmetic at the minimum
contract size is Rs 11.7 lakh; Rs 18-20 lakh corresponds to about 20-22% of Rs 90 lakh, or to legs worth about Rs 23-26 lakh each at 13%.
Single-stock margins are set stock by stock and were not checked here. Either way the book does not fit the test capital. A smaller book (fewer
legs, or options instead of futures) would be a different rule and is not tested here.

## Data notes

Legs (six-name book): 4,578 closed at the next signal day's close, 0 at the stock's last close inside the week, 0 dropped for having no
close at all after entry.

After the amendment, no held stock in the six-name book moved beyond +100% or -50% in one day inside its week.

In the twenty-name book 1 such move(s) occurred inside a hold, kept: signal 2020-02-28, YESBANK (SELL) 2020-03-06 -56.1%.

Scan for unadjusted corporate actions (as first computed): every one-day move at or beyond -20% or +50% inside a held leg of either book, 30
in all. NAVINFLUOR 2012-06-07 -20.4% (10+10, SELL): opened far below the previous close on a day NIFTY rose; possibly an unadjusted
corporate action; left in; PFIZER 2013-12-05 -25.0% (10+10, SELL): opened far below the previous close on a day NIFTY rose; possibly an
unadjusted corporate action; left in; BSOFT 2015-04-29 -20.0% (10+10/3+3, BUY): taken as a real move; ADANIENT 2015-06-03 -82.8% (10+10/3+3,
BUY): unadjusted demerger, corrected; ADANIENT 2017-04-26 -20.9% (10+10/3+3, SELL): taken as a real move; STAR 2018-05-18 -23.1% (10+10,
BUY): taken as a real move; JISLJALEQS 2019-06-18 -21.0% (10+10, BUY): taken as a real move; JISLJALEQS 2019-06-19 -28.1% (10+10, BUY):
taken as a real move; IDEA 2019-07-29 -27.0% (10+10/3+3, BUY): taken as a real move; SAMMAANCAP 2019-09-30 -34.4% (10+10, BUY): taken as a
real move; YESBANK 2019-10-01 -22.7% (10+10/3+3, BUY): taken as a real move; IDEA 2019-11-14 -20.3% (10+10/3+3, BUY): taken as a real move;
YESBANK 2020-03-06 -56.1% (10+10, SELL): taken as a real move; RBLBANK 2020-03-16 -21.2% (10+10, BUY): taken as a real move; INDUSTOWER
2020-03-18 -22.9% (10+10/3+3, SELL): taken as a real move; IDEA 2020-03-18 -35.1% (10+10/3+3, SELL): taken as a real move; SAMMAANCAP
2020-03-19 -33.7% (10+10/3+3, BUY): taken as a real move; INDUSINDBK 2020-03-23 -23.6% (10+10/3+3, BUY): taken as a real move; SHRIRAMFIN
2020-03-23 -22.2% (10+10, BUY): taken as a real move; BANDHANBNK 2020-03-23 -25.0% (10+10, BUY): taken as a real move; VEDL 2020-10-12
-20.4% (10+10/3+3, BUY): taken as a real move; RBLBANK 2022-06-13 -22.7% (10+10/3+3, SELL): taken as a real move; ADANIENT 2023-02-01 -28.2%
(10+10, BUY): taken as a real move; ADANIENT 2023-02-02 -26.7% (10+10, BUY): taken as a real move; ZEEL 2024-01-23 -32.6% (10+10, BUY):
taken as a real move; SAIL 2024-06-04 -20.0% (10+10, BUY): taken as a real move; KEI 2025-02-27 -21.0% (10+10, SELL): taken as a real move;
INDUSINDBK 2025-03-11 -27.2% (10+10, BUY): taken as a real move; TMPV 2025-10-14 -40.2% (10+10/3+3, BUY): unadjusted demerger, corrected;
KAYNES 2026-05-14 -20.1% (10+10, SELL): taken as a real move. The moves taken as real are mostly the March 2020 crash days and company news
(for example YESBANK, IDEA, the 2023 Adani fall); this sorting was done by eye from each day's prices, volume and NIFTY's move, and was not
checked against exchange notices.

Names in this report and the CSV are eod2 file names, which carry each company's latest symbol, so a 2012 week can show TMPV for the old
TATAMOTORS or SHRIRAMFIN for the old SRTRANSFIN (eod2's ISIN history).

Limits. The official close is NSE's average of the last 30 minutes, not a price one can trade at exactly. eod2's closes are not adjusted for
dividends, while a future does not fall on the ex-dividend date, so a leg is off by the dividend in a week its stock goes ex-dividend
(small, and it roughly cancels between the bought and sold sides). Low-priced stocks (a few rupees a share) move in 5-paisa steps that add
noise to a five-day return; row 20's Rs 10 price floor was not applied because row 85 does not register it. The TRAIN list is survivorship-
biased, as labelled above.

## Files

85_stock_futures_reversal.py (this test; --check prints the counts without any return). results/85_stock_futures_reversal.md (this report).
results/85_weeks.csv (one row per signal week and book: period, regime, names listed, with prices and ranked, the filters' counts, each
leg's stock return over the week, and the book's return after cost in percent and in rupees with Rs 1 lakh a leg; the column run marks the
graded figures and the figures as first computed).
