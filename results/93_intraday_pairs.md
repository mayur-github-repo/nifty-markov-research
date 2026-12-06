Is it working after cost? NO. On the test capital at Rs 1 lakh a leg, cell 1 loses Rs 14,005 a month, worst run Rs 1,159,768; cell 2 loses Rs 6,044, worst run Rs 544,257.

# Step 93 - intraday pairs on 15-minute bars: the owner's correlation idea at its own speed

Terms are explained in plain words in GLOSSARY.md (project root). Every rupee figure is after the discount broker's charges and the stated spread. This is what the data says, not advice; nobody here is a licensed advisor.



In one paragraph: Cell 1 (the 10 pairs whose 15-minute moves matched best over the previous 40 trading days, at most 3 open at once) FAILS:
in TEST (2020-01 to 2026-03) it made Rs -105,041 a month after cost over 7,818 trades at Rs 7.5 lakh a leg (t -12.05 on 75 months), Rs
-5,838,154 in 2020-2023 and Rs -2,039,927 since 2024; it fails because it lost money in TEST; its t of -12.05 is below the bar of 3.0; it
lost Rs 5,838,154 in 2020-2023; it lost Rs 2,039,927 since 2024. Before cost its trades made a little, less than the cost (break-even
0.0083% a leg against 0.0755% charged). Cell 2 (the notebook's own ranking, the 3 pairs whose 15-minute prices matched best over the
previous 40 trading days) FAILS: in TEST (2020-01 to 2026-03) it made Rs -45,329 a month after cost over 4,902 trades at Rs 7.5 lakh a leg
(t -5.58 on 75 months), Rs -2,132,749 in 2020-2023 and Rs -1,266,901 since 2024; it fails because it lost money in TEST; its t of -5.58 is
below the bar of 3.0; it lost Rs 2,132,749 in 2020-2023; it lost Rs 1,266,901 since 2024. Before cost its trades made a little, less than
the cost (break-even 0.0292% a leg against 0.0755% charged). t is the luck-wobble count: the average divided by how much luck alone would
make it wobble; this row needs above 3.0 because it is the third registered pairs test.



## The registered rule (roadmap row 93, verbatim, read at run time)

```
| 93 | THE OWNER'S CORRELATION IDEA AT ITS OWN SPEED: INTRADAY PAIRS ON 15-MINUTE BARS, both legs cash intraday (MIS), flat every day before the discount broker's 15:00 square-off (registered 2026-10-22 at the owner's request, before any intraday stock price was read; known beforehand: rows 83 and 91 (daily pairs, both FAIL: row 83's eight same-sector pairs made money in 2020-26 but missed t 2.24 and needed far more than the test capital; row 91's correlation-picked pairs and BANKNIFTY/FINNIFTY lost after cost); the owner's Colab notebook (Yahoo 15-minute closes 2025-01-08 to 2025-03-07 for about 90 tickers, pairs ranked by the absolute correlation of price levels, no cost and no backtest); Bowen, Hutchinson and O'Sullivan 2010 (FTSE 100 hourly pairs: the profit more than halved at 15 bps cost and was gone with a one-bar wait; web-sourced, from a summary); and this data set's file names and sizes from Kaggle's API, with no price; AMENDED 2026-10-22 at the owner's request, after the download and a check of timestamps only, before any price was read: CELL 2 added, the owner's own notebook ranking (price levels, top 3 pairs)) | BARS: the set's 5-minute bars grouped by clock time into 25 fifteen-minute bars a day, 09:15-09:30 to 15:15-15:30; a 15-minute close is the close of its last 5-minute bar (missing if that bar is). The bar labels are checked first, on timestamps alone, to be bar starts (09:15 first, 15:25 last); if they are bar ends, the same clock slots are used. HYGIENE (row 85's, per 5-minute bar of a stock file): a bar with zero volume, a non-positive price, a high below the low, or an open or close outside its high-low range is blanked. CALENDAR: a day counts only if the set's NIFTY 50 file has at least 70 of the 75 bars 09:15-15:25 (this drops muhurat and other short sessions). FORMATION: at the last counted day of each month from 2019-02. UNIVERSE: the stocks on that day's F&O list (else the nearest earlier listed date within 10 days; none, no formation that month), each matched to a stock file of the set (not NIFTY 50, NIFTY BANK or INDIA VIX) through eod2's ISIN history as row 85 does (the ISIN carrying that symbol that day, else within 30 days; that ISIN's latest symbol names the file; file MM is M&M); list names with no file in the set are not replaced, and set files never matched are named; a matched stock needs at least 90% of the window's intraday returns (below) and no corporate-action mark (below) on or before the formation day. SELECTION: over the 40 counted days ending on the formation day, for every pair the correlation of intraday 15-minute log returns (ln of a 15-minute close over the previous 15-minute close of the same day, 24 a day; the overnight move is not used), on the slots both stocks have; rank highest first (ties by name); keep the first 10 pairs in which neither stock is already used. Pairs formed at a month's last counted day take entries only on the counted days of the next month. TRADE (row 83's rule on 15-minute bars): x = ln(A/B), A the name first in the alphabet; z = (x - its mean over the previous 20 pair-bars) / their sample standard deviation, a pair-bar being a 15-minute close both stocks have; the 20 bars run across days, so at the open they include the previous day's afternoon. ENTRY signals are read at the 15-minute closes from 09:30 to 14:15: z >= +2 sell A and buy B, z <= -2 buy A and sell B, equal rupees a leg. PROFIT: for 'sell A, buy B' with N rupees a leg, profit = N x (B's exit fill / B's entry fill - 1) - N x (A's exit fill / A's entry fill - 1) - cost, N fixed at the entry fill; the mirror for 'buy A, sell B'. EXIT signal: the first later 15-minute close where z has crossed 0 (a trade that sold A exits at z <= 0, one that bought A at z >= 0). FILL (graded): every entry and exit fills at the close of the next 5-minute bar both stocks have after the signal close (normally about 5 minutes later); an entry with no such bar before the flat time is not taken. FLAT TIME: a position still open is closed at the close of the 5-minute bar starting 14:45 (about 14:50), or at the pair's last common 5-minute close before it. One position per pair; no new entry in a pair at the 15-minute close where its exit signal fires. BOOK: Rs 7.5 lakh a leg, at most 3 pairs open at once; at each 15-minute close, exits first, then entries into free places, largest \|z\| first (ties by name); a signal with no free place is skipped and counted. CORPORATE ACTIONS (row 91's rule, read at the open so that no later price is used): a stock whose first 5-minute open of a counted day differs by more than 25% either way from its last close of the previous counted day, on a day NIFTY 50's first open differs by less than 5% from its previous close, is marked and dropped from that day on, for good; marks are looked for from the first day of the first formation's window, and every mark is listed. CELL 2 (added by the amendment): the same formations, trade rule, fill, flat time, cost and marks, with the notebook's own selection: the universe is the notebook's 52 stock tickers that have a file in the set (ADANIGREEN, APOLLOHOSP, ASIANPAINT, AXISBANK, BAJFINANCE, BANKBARODA, BHARTIARTL, BOSCHLTD, BPCL, BRITANNIA, CIPLA, COALINDIA, DIVISLAB, DLF, DRREDDY, EICHERMOT, GAIL, GODREJCP, HCLTECH, HDFCBANK, HDFCLIFE, HINDALCO, HINDUNILVR, ICICIBANK, INFY, IOC, ITC, JSWSTEEL, KOTAKBANK, LT, LTM (the notebook's LTIM), MARUTI, MM (M&M), NESTLEIND, NTPC, ONGC, PIDILITIND, PNB, POWERGRID, RELIANCE, SBILIFE, SBIN, SUNPHARMA, TATAPOWER, TATASTEEL, TCS, TECHM, TMPV (the notebook's TATAMOTORS), TORNTPHARM, ULTRACEMCO, VEDL, WIPRO; its indices are left out) that also pass cell 1's universe test that day; for every pair, the correlation of the 15-minute CLOSES themselves (price levels, as the notebook's d.corr() does) over the same 40 counted days, on the slots both stocks have; rank by its absolute value, highest first, as the notebook does (ties by name; in a trending window many pairs sit within a hair of 1, so which three come first is close to arbitrary, and the report says so); keep the first 3 pairs in which neither stock is already used; 3 places, so each selected pair always has one; Rs 7.5 lakh a leg. CONTEXT, reported and not graded: (C1) each cell's book filled at the signal's own 15-minute close (no wait); (C2) row 83's eight same-sector pairs (HDFCBANK/ICICIBANK, KOTAKBANK/AXISBANK, SBIN/BANKBARODA, TCS/INFY, HCLTECH/WIPRO, HINDALCO/VEDL, SUNPHARMA/CIPLA, MARUTI/M&M), all of them every month, with the graded rule, fill and book | Kaggle debashis74017/stock-market-data-nifty-100-stocks-5-min-data, version 13 (updated 2026-04-10; CC0): 103 five-minute files, 100 stocks named by today's Nifty 100 plus NIFTY 50, NIFTY BANK and INDIA VIX (the last two are not read); 249.8 MB download, about 1.02 GB unpacked; 2015-02-02 to about 2026-04-09 and split-adjusted per research/indian-stock-data-sources.md (two names checked there). SURVIVORSHIP: names that left the Nifty 100 are absent (31 of the notebook's 83 stocks, among them YESBANK, IDEA and INDUSINDBK); dating by the F&O list removes names before they were F&O but cannot restore names that left. Its direction for a pairs book is not certain (row 91), but the names that left include collapses such as YESBANK, so it more likely flatters the result. Fetched only after the owner's yes, into its own new folder; nothing before the first formation's 40-day window (about 2019-01) is used. data/options/fo_stock_symbols_by_date.csv (2019-02-01 to 2026-09-30); data/eod2_data/isin_symbol_map.json for symbol history only (no eod2 price is read) | formations from 2019-02-28, so trading starts 2019-03-01; 2019 is a warm-up, shown and not graded. GRADED (TEST): counted days 2020-01-01 to the last day of the file's last full calendar month (2026-03-31 if the file ends 2026-04-09; later days shown, not graded); each trade counts in the month it is made. Halves: 2020-01 to 2023-12, and 2024-01 to the end ('since 2024'). The data end before NSE's closing auction (2026-08-03), so the test never sees the 15:15 end of continuous trading in F&O stocks | costs.equity_round_trip(notional, delivery=False) on each leg (0.0355% of the leg's value at the discount broker) plus a STATED spread of 0.02% of the leg's value on each side, entry and exit (0.04% a leg per round trip): the median NSE impact cost of the nine names in this set that research/stock-futures-facts.md sampled on 2026-10-01 (RELIANCE and HDFCBANK 0.01; ICICIBANK, INFY, SBIN, PNB and TRENT 0.02; BAJAJHLDNG 0.03; ENRIN 0.05; web-sourced). That figure is for an unstated order size, probably Rs 1 lakh (the facts file marks this UNVERIFIED); the legs here are Rs 7.5 lakh, so the true spread may be higher; the break-even line shows the room. In all 0.0755% a leg per round trip, Rs 1,132 a pair trade at Rs 7.5 lakh a leg; break-even cost reported. Cash intraday, so no futures carry, roll, dividend or lot size; fractional shares are used (real legs round to whole shares) | TWO graded cells (cell 2 added by the amendment); each PASSES on its own when all three hold: (1) TEST profit after cost above zero with t above 3.0 on the monthly profit (every calendar month of TEST; a month with no trade counts as zero); (2) profit on trades 2020-01 to 2023-12 above zero; (3) profit on trades since 2024-01 above zero. Why 3.0 and not 2.0-2.24: this is the third registered pairs test (rows 83 and 91 failed four graded cells between them); spreading a 5% false-pass chance over these six cells (with cell 2) needs 2.64, and the rest covers this row's new free choices (15-minute bars, the 5-minute wait, the flat time), which no earlier test anchors; luck alone clears 3.0 about once in 370 tries. Reported, not graded: cell 2's three pairs at each month-end; by-year and since-2024 tables (with the 2019 warm-up); profit by pair and the months each pair was selected; skip counts; exits by reason (z crossed 0, flat time); files left out and corporate-action marks; the break-even cost; the worst day and the worst run (trade by trade, as rows 83 and 91); contexts C1 and C2; two sizes on the test capital: all-in = the registered book (3 pairs at Rs 7.5 lakh a leg, Rs 45 lakh of intraday positions; margin about Rs 9 lakh at about 20% of each leg's value under SEBI's peak-margin rules, web-sourced; the discount broker's MIS rate for each name to be checked) and risk-managed = the same trades at the largest whole-lakh notional a leg, at most Rs 7.5 lakh, whose worst run on record stays within 20% of the test capital (costs are proportional at the discount broker, so rupees scale exactly) | not run | REGISTERED (2026-10-22), running |
```



## What the test does, in plain words

Two stocks whose prices usually move together are a 'pair'. When one runs ahead of the other, the rule sells the one that ran ahead and buys
the one left behind, the same rupees on each side, and closes both when the gap is back to its recent average. Both legs are ordinary shares
bought or sold short for the day (intraday, MIS), so everything is closed before the discount broker's 15:00 square-off and nothing is held overnight.

The prices are 5-minute bars of 100 stocks named by today's Nifty 100 (Kaggle, February 2015 to 9 April 2026). Three 5-minute bars make one
15-minute bar, the speed of the owner's Colab notebook. The gap is measured as z: how far the ratio of the two prices has strayed from its
average over the last 20 fifteen-minute bars, in units of its usual wobble (standard deviation). At z of +2 or more the rule sells the first
stock and buys the second; at -2 or less, the opposite. It closes when z gets back to zero, or at about 14:50 whatever happens.

Pairs are re-chosen at every month-end from the 40 trading days before it (about two months, the notebook's window), from stocks that had
futures that day. Cell 1 ranks pairs by how closely their 15-minute MOVES matched and keeps 10, at most 3 open at once. Cell 2 is the
notebook's own ranking: how closely the 15-minute PRICES themselves matched, by size, among the notebook's own 52 tickers, keeping the top
3. Nothing is chosen with hindsight: each month's pairs come only from the two months before it.

Every order fills at the close of the next 5-minute bar after the signal, about 5 minutes later. Cost per trade: costs.equity_round_trip on
each leg (0.0355% of the leg's value) plus a spread of 0.02% of the leg's value on each side, Rs 1,132 a trade at Rs 7.5 lakh a leg.



## Choices the row left open, fixed before any price was read

- Clock grid: 5-minute bar j starts at 09:15 plus 5j minutes; the 15-minute close at 09:30 plus 15k minutes is the close of bar 3k+2. Bars
off that grid and days that do not count are not used.

- Marks: the first open of a day is the open of the stock's first unblanked bar; the last close of the previous counted day is the close of
its last unblanked bar (no close that day, no test).

- Names: each F&O list symbol is matched to a file with row 85's matcher; two symbols that land on one file count once.

- Correlations are Pearson on the slots both stocks have. Cell 1 ranks by the correlation, cell 2 by its size; ties go by the two names. A
pair is the two names in alphabetical order; this only sets which stock is called A.

- At each 15-minute close, exits first (to 14:45), then entries (to 14:15), biggest stretch first. An exit fills at the first 5-minute close
both stocks have after its signal and after its own entry fill; an entry with no such close before 14:50 is not taken. A pair that exited at
a close cannot re-enter at that close.

- Each trade counts in the month of its day. TEST ends 2026-03-31, the files' last full month; their last days, 2026-04-01 to 2026-04-09,
are shown and not graded (most files stop part-way through 9 April).



Check of the machinery: 14 synthetic checks of the fill, exit, flat-time, place, re-entry and mark rules all pass (run: python -I
93_intraday_pairs.py --selftest). A separate rewrite of cells 1 and 2, written from the registered row alone without this script (checked
2026-10-22), matched all 14,459 of their trades on pair, day, side, signal and fill times and reason, with profits equal to the paisa, chose
the same 1,118 pairs with the same correlations, and found no marks.



## AMENDED AT REVIEW

One amendment, made 2026-10-22 at the owner's request after the download and a check of timestamps only, before any price was read: cell 2
was added (the notebook's price-level ranking, top 3 pairs), graded beside cell 1 at the same bar. The row above carries the amendment word
for word. Nothing else in the rule, the data or the gate was changed.



## The data the test used

Calendar: the set's NIFTY 50 file has 1,857 days from 2018-10-01 on; 1,853 have at least 70 of the 75 regular bars and count. The 4 that do
not are short sessions such as muhurat trading: 2021-02-24, 2024-03-02, 2024-05-18, 2025-10-21.

Stock files: 100. From 2018-10-01 on they hold 13,109,641 bars; 15,342 were blanked by the hygiene rule, 137 sit off the 09:15-15:25 grid
and 17,266 fall on days that do not count; duplicates 0.



One row is one calendar year of month-end formations. Columns: how many month-ends; the average number of stocks on the F&O list; how many
of them have a file in the set; how many were eligible (90% of the intraday returns and no mark); how many of those are among the notebook's
52 tickers.



|   year |   month-ends |   F&O list, average |   matched to a file in the set |   eligible (cell 1) |   of them the notebook's (cell 2) |
|-------:|-------------:|--------------------:|-------------------------------:|--------------------:|----------------------------------:|
|   2019 |           11 |                 169 |                         74.900 |              74.900 |                            48.000 |
|   2020 |           12 |                 140 |                         74.000 |              74.000 |                            49.600 |
|   2021 |           12 |                 167 |                         77.800 |              77.800 |                            50.900 |
|   2022 |           12 |                 196 |                         80.000 |              80.000 |                            51.000 |
|   2023 |           12 |                 186 |                         80.000 |              80.000 |                            51.000 |
|   2024 |           12 |                 188 |                         81.800 |              81.800 |                            51.200 |
|   2025 |           12 |                 216 |                         93.600 |              93.600 |                            52.000 |
|   2026 |            3 |                 206 |                         95.000 |              95.000 |                            52.000 |



What this table says: 86 month-ends from 2019-02-28 to 2026-03-30 formed pairs. The set holds only today's Nifty 100 names, so most of the
F&O list has no file: names that left the Nifty 100 or never joined it cannot be chosen (survivorship). Files never matched to the F&O list:
ENRIN, HYUNDAI, TATACAP, TMCV.



Corporate-action marks: none. No stock opened more than 25% away from its previous close on a day NIFTY opened less than 5% away from its
own (the set's prices appear adjusted for most corporate actions).



Not marked: SIEMENS opened -33.1% from its previous close on 2025-04-07, a day NIFTY itself opened -5.04% (the rule needs under 5%), so the
stock stayed in (the separate rewrite found that marking it would move cell 1's TEST total by Rs -778). ABB/SIEMENS was a selected pair that
month and took 0 trades that day (its 3 signals that day found every place taken).



## The gate

One row is one graded cell. Columns: TEST trades (2020-01 to 2026-03); average profit per calendar month after cost at Rs 7.5 lakh a leg; t,
the luck-wobble count on the monthly profit; total profit in 2020-2023 and since 2024; the bar; the result. A pass needs all of: profit
above zero, t above the bar, and both halves above zero.



| cell                                           |   TEST trades |   profit per month, Rs | t (months)         |   2020-2023, Rs |   since 2024, Rs | bar         | result   |
|:-----------------------------------------------|--------------:|-----------------------:|:-------------------|----------------:|-----------------:|:------------|:---------|
| (1) 10 return-correlated pairs a month, 3 open |          7818 |               -105,041 | -12.05 (75 months) |      -5,838,154 |       -2,039,927 | t above 3.0 | FAIL     |
| (2) the notebook's top 3 by price levels       |          4902 |                -45,329 | -5.58 (75 months)  |      -2,132,749 |       -1,266,901 | t above 3.0 | FAIL     |



What this table says: cell 1 FAILS and cell 2 FAILS. The bar is 3.0 for each cell: six graded pairs cells so far (rows 83, 91 and this row)
need 2.64 to keep a 5% false-pass chance, and the rest covers this row's new free choices.



## Cell 1: 10 return-correlated pairs a month, at most 3 open

One row is one window, by the day each trade was made. Columns: trades; how many made money; average minutes held; average profit per trade
after cost; its t; average profit per calendar month; its t; the worst day (all trades of a day added up); the worst run (the largest fall
of the running total from a high to a later low, trade by trade).



| window                                |   trades | won                |   average minutes held |   profit per trade, Rs |   t (trades) |   profit per month, Rs | t (months)   |   worst day, Rs |   worst run, Rs |
|:--------------------------------------|---------:|:-------------------|-----------------------:|-----------------------:|-------------:|-----------------------:|:-------------|----------------:|----------------:|
| warm-up 2019 (not graded)             |     1062 | 563 of 1062 (53%)  |                    167 |                   -740 |       -2.750 |                -78,564 | -3.94        |         -87,948 |        -791,667 |
| TEST                                  |     7818 | 3798 of 7818 (49%) |                    175 |                 -1,008 |      -11.450 |               -105,041 | -12.05       |        -129,976 |      -8,154,261 |
| 2020-2023 (first half of TEST)        |     5006 | 2397 of 5006 (48%) |                    176 |                 -1,166 |       -9.820 |               -121,628 | -11.98       |        -129,976 |      -6,136,142 |
| since 2024 (inside TEST)              |     2812 | 1401 of 2812 (50%) |                    175 |                   -725 |       -5.890 |                -75,553 | -5.12        |         -47,981 |      -2,056,202 |
| 2026-04-01 to 2026-04-09 (not graded) |       30 | 21 of 30 (70%)     |                    162 |                   +641 |        0.390 |                +19,245 | n/a          |         -27,153 |         -38,388 |



What this table says: in TEST 4410 of 7818 trades ended because z came back to zero; the rest were closed at the flat time. TEST had 1543
trading days with at least one trade.



One row is one calendar year, by the day each trade was made. Columns: trades; how many made money; total profit; profit per trade.



|   year | window                 |   trades | won               |   profit, Rs |   profit per trade, Rs |
|-------:|:-----------------------|---------:|:------------------|-------------:|-----------------------:|
|   2019 | warm-up                |     1062 | 563 of 1062 (53%) |     -785,638 |                   -740 |
|   2020 | TEST                   |     1255 | 609 of 1255 (49%) |   -1,446,727 |                 -1,153 |
|   2021 | TEST                   |     1283 | 621 of 1283 (48%) |   -1,341,642 |                 -1,046 |
|   2022 | TEST                   |     1228 | 572 of 1228 (47%) |   -1,749,628 |                 -1,425 |
|   2023 | TEST                   |     1240 | 595 of 1240 (48%) |   -1,300,158 |                 -1,049 |
|   2024 | TEST                   |     1232 | 626 of 1232 (51%) |     -929,343 |                   -754 |
|   2025 | TEST                   |     1266 | 613 of 1266 (48%) |     -883,700 |                   -698 |
|   2026 | TEST to Mar; Apr shown |      344 | 183 of 344 (53%)  |     -207,640 |                   -604 |



What this table says: 0 of 7 TEST years made money (2026 counts January to March).



Break-even cost: TEST would break even at +0.0083% of each leg's value per round trip, against the 0.0755% charged (charges 0.0355% plus
spread 0.04%). The trades made a little before cost, less than the cost itself: the cost would have to fall to 11% of what is charged just
for TEST to break even.



One row is one pair, the 20 selected most often in cell 1 out of 82 different pairs chosen over 86 month-ends. Columns: how many month-ends
it was chosen; the first and last; its average correlation when chosen; trades it took (whole record); its profit on TEST trades and since
2024.



| pair                  |   months selected | first month   | last month   |   average correlation |   trades (all) |   TEST profit, Rs |   since 2024, Rs |
|:----------------------|------------------:|:--------------|:-------------|----------------------:|---------------:|------------------:|-----------------:|
| PFC/RECLTD            |                84 | 2019-02       | 2026-03      |                 0.728 |            878 |          -409,795 |         -182,628 |
| BAJAJFINSV/BAJFINANCE |                73 | 2019-02       | 2025-12      |                 0.653 |            726 |          -483,041 |          -64,655 |
| ADANIENT/ADANIPORTS   |                54 | 2021-02       | 2025-11      |                 0.686 |            510 |          -719,238 |         -282,024 |
| BPCL/IOC              |                51 | 2019-02       | 2026-02      |                 0.615 |            513 |           -71,512 |          -53,856 |
| JSWSTEEL/TATASTEEL    |                43 | 2019-02       | 2026-03      |                 0.678 |            441 |          -512,424 |          +20,476 |
| BANKBARODA/CANBK      |                42 | 2019-04       | 2026-02      |                 0.742 |            427 |          -388,663 |         -140,411 |
| INFY/TCS              |                37 | 2019-02       | 2026-03      |                 0.585 |            415 |          -466,290 |         -199,030 |
| BANKBARODA/PNB        |                33 | 2019-02       | 2025-11      |                 0.702 |            324 |          -416,621 |          -86,707 |
| AXISBANK/ICICIBANK    |                30 | 2019-11       | 2024-07      |                 0.627 |            308 |          -330,669 |           -5,434 |
| PNB/SBIN              |                23 | 2020-02       | 2025-02      |                 0.619 |            239 |          -458,436 |         -121,514 |
| BEL/HAL               |                22 | 2023-11       | 2025-11      |                 0.684 |            251 |          -259,459 |         -255,030 |
| HINDALCO/VEDL         |                22 | 2019-03       | 2026-03      |                 0.586 |            249 |          -199,453 |           +9,809 |
| CANBK/SBIN            |                20 | 2019-12       | 2024-08      |                 0.649 |            205 |          -160,911 |          +48,741 |
| JINDALSTEL/JSWSTEEL   |                18 | 2019-03       | 2024-07      |                 0.621 |            169 |          -209,881 |           +6,758 |
| TECHM/WIPRO           |                17 | 2020-10       | 2024-05      |                 0.582 |            171 |          -255,711 |          -59,637 |
| HDFCBANK/KOTAKBANK    |                16 | 2019-06       | 2022-10      |                 0.578 |            155 |          -295,544 |               +0 |
| ICICIBANK/SBIN        |                14 | 2019-02       | 2022-04      |                 0.581 |            163 |           -68,856 |               +0 |
| JINDALSTEL/TATASTEEL  |                14 | 2019-09       | 2026-01      |                 0.645 |            128 |           +15,925 |          +33,030 |
| ADANIENSOL/ADANIGREEN |                12 | 2024-11       | 2025-12      |                 0.688 |            124 |            +5,980 |           +5,980 |
| HCLTECH/TECHM         |                12 | 2020-08       | 2025-10      |                 0.570 |            116 |          -147,434 |          -31,722 |



What this table says: the places were filled 860 times by 82 different pairs; the most frequent pair was chosen 84 times.



One row is one pair: the 8 that made the most in TEST, then the 8 that lost the most, out of 76 pairs that traded in TEST (cell 1). Columns:
TEST trades; total TEST profit; profit per trade.



| pair                  |   TEST trades |   TEST profit, Rs |   profit per trade, Rs |
|:----------------------|--------------:|------------------:|-----------------------:|
| AMBUJACEM/ULTRACEMCO  |            54 |          +103,393 |                 +1,915 |
| COALINDIA/NTPC        |             9 |          +101,094 |                +11,233 |
| DRREDDY/ZYDUSLIFE     |            15 |           +41,574 |                 +2,772 |
| IOC/ONGC              |            31 |           +35,352 |                 +1,140 |
| NTPC/POWERGRID        |            65 |           +32,689 |                   +503 |
| ADANIENSOL/ADANIPORTS |            11 |           +32,676 |                 +2,971 |
| HAL/MAZDOCK           |            16 |           +31,438 |                 +1,965 |
| CANBK/UNIONBANK       |            62 |           +30,650 |                   +494 |
| BANKBARODA/CANBK      |           385 |          -388,663 |                 -1,010 |
| PFC/RECLTD            |           767 |          -409,795 |                   -534 |
| BANKBARODA/PNB        |           265 |          -416,621 |                 -1,572 |
| PNB/SBIN              |           239 |          -458,436 |                 -1,918 |
| INFY/TCS              |           384 |          -466,290 |                 -1,214 |
| BAJAJFINSV/BAJFINANCE |           633 |          -483,041 |                   -763 |
| JSWSTEEL/TATASTEEL    |           383 |          -512,424 |                 -1,338 |
| ADANIENT/ADANIPORTS   |           510 |          -719,238 |                 -1,410 |



What this table says: 17 of 76 pairs made money in TEST.



Signals: 39,212 entry signals arose in the selected pairs over the whole record (a pair with no open position at a z of size 2 or more,
09:30 to 14:15). 8,910 became trades; 30,239 were skipped because all 3 places were full; 63 were skipped because the pair's exit signal
fired at that same close; 0 found no 5-minute close for both stocks before the flat time. Exits: 5,043 because z crossed 0, 3,867 at the
flat time.



## Cell 2: the notebook's top 3 pairs by price levels

One row is one window, by the day each trade was made. Columns: trades; how many made money; average minutes held; average profit per trade
after cost; its t; average profit per calendar month; its t; the worst day (all trades of a day added up); the worst run (the largest fall
of the running total from a high to a later low, trade by trade).



| window                                |   trades | won                |   average minutes held |   profit per trade, Rs |   t (trades) |   profit per month, Rs | t (months)   |   worst day, Rs |   worst run, Rs |
|:--------------------------------------|---------:|:-------------------|-----------------------:|-----------------------:|-------------:|-----------------------:|:-------------|----------------:|----------------:|
| warm-up 2019 (not graded)             |      629 | 327 of 629 (52%)   |                    172 |                 -1,035 |       -2.760 |                -65,104 | -2.22        |         -71,466 |        -699,584 |
| TEST                                  |     4902 | 2576 of 4902 (53%) |                    170 |                   -694 |       -5.960 |                -45,329 | -5.58        |         -89,513 |      -3,589,433 |
| 2020-2023 (first half of TEST)        |     3143 | 1670 of 3143 (53%) |                    169 |                   -679 |       -4.260 |                -44,432 | -3.91        |         -89,513 |      -2,312,071 |
| since 2024 (inside TEST)              |     1759 | 906 of 1759 (52%)  |                    171 |                   -720 |       -4.630 |                -46,922 | -4.53        |         -47,290 |      -1,294,367 |
| 2026-04-01 to 2026-04-09 (not graded) |       18 | 9 of 18 (50%)      |                    189 |                 -1,507 |       -0.850 |                -27,125 | n/a          |         -35,417 |         -46,171 |



What this table says: in TEST 2978 of 4902 trades ended because z came back to zero; the rest were closed at the flat time. TEST had 1541
trading days with at least one trade.



One row is one calendar year, by the day each trade was made. Columns: trades; how many made money; total profit; profit per trade.



|   year | window                 |   trades | won              |   profit, Rs |   profit per trade, Rs |
|-------:|:-----------------------|---------:|:-----------------|-------------:|-----------------------:|
|   2019 | warm-up                |      629 | 327 of 629 (52%) |     -651,039 |                 -1,035 |
|   2020 | TEST                   |      796 | 449 of 796 (56%) |     -232,763 |                   -292 |
|   2021 | TEST                   |      780 | 427 of 780 (55%) |     -387,637 |                   -497 |
|   2022 | TEST                   |      775 | 391 of 775 (50%) |     -870,300 |                 -1,123 |
|   2023 | TEST                   |      792 | 403 of 792 (51%) |     -642,049 |                   -811 |
|   2024 | TEST                   |      763 | 389 of 763 (51%) |     -640,819 |                   -840 |
|   2025 | TEST                   |      812 | 414 of 812 (51%) |     -550,318 |                   -678 |
|   2026 | TEST to Mar; Apr shown |      202 | 112 of 202 (55%) |     -102,890 |                   -509 |



What this table says: 0 of 7 TEST years made money (2026 counts January to March).



Break-even cost: TEST would break even at +0.0292% of each leg's value per round trip, against the 0.0755% charged (charges 0.0355% plus
spread 0.04%). The trades made a little before cost, less than the cost itself: the cost would have to fall to 39% of what is charged just
for TEST to break even.



One row is one pair, the 20 selected most often in cell 2 out of 147 different pairs chosen over 86 month-ends. Columns: how many month-ends
it was chosen; the first and last; its average correlation when chosen; trades it took (whole record); its profit on TEST trades and since
2024.



| pair                 |   months selected | first month   | last month   |   average correlation |   trades (all) |   TEST profit, Rs |   since 2024, Rs |
|:---------------------|------------------:|:--------------|:-------------|----------------------:|---------------:|------------------:|-----------------:|
| BPCL/IOC             |                11 | 2021-05       | 2025-11      |                 0.959 |            247 |           -23,922 |          -11,002 |
| BANKBARODA/PNB       |                 8 | 2019-03       | 2025-06      |                 0.963 |            183 |          -149,154 |          -72,239 |
| INFY/TCS             |                 8 | 2021-06       | 2025-12      |                 0.963 |            173 |          -218,650 |          -92,169 |
| AXISBANK/ICICIBANK   |                 6 | 2019-05       | 2022-08      |                 0.961 |            137 |           -79,792 |               +0 |
| BANKBARODA/SBIN      |                 6 | 2019-04       | 2022-11      |                 0.969 |            128 |          -116,549 |               +0 |
| HDFCLIFE/SBILIFE     |                 6 | 2020-07       | 2024-12      |                 0.966 |            140 |          +122,770 |          -11,801 |
| HINDALCO/TATASTEEL   |                 6 | 2020-12       | 2026-01      |                 0.959 |            138 |           +33,287 |           +2,206 |
| HINDALCO/VEDL        |                 6 | 2019-05       | 2024-05      |                 0.955 |            128 |          +176,614 |          +32,905 |
| JSWSTEEL/TATASTEEL   |                 6 | 2019-11       | 2026-02      |                 0.969 |            134 |          -100,670 |           +7,769 |
| BRITANNIA/HINDUNILVR |                 5 | 2019-10       | 2024-06      |                 0.964 |            107 |           -70,134 |          +18,965 |
| HCLTECH/INFY         |                 5 | 2021-01       | 2026-03      |                 0.976 |             92 |            +5,017 |          -33,895 |
| HCLTECH/TECHM        |                 5 | 2021-06       | 2025-06      |                 0.969 |            123 |           -81,476 |          -34,677 |
| INFY/WIPRO           |                 5 | 2020-07       | 2025-08      |                 0.974 |            111 |           -74,029 |          -73,202 |
| HCLTECH/LTM          |                 4 | 2021-09       | 2025-12      |                 0.956 |             93 |            -7,743 |           -1,264 |
| LTM/WIPRO            |                 4 | 2022-02       | 2026-03      |                 0.971 |             69 |          -131,798 |               +0 |
| BOSCHLTD/TMPV        |                 3 | 2021-01       | 2025-02      |                 0.967 |             64 |           -72,697 |           -4,707 |
| HDFCBANK/ICICIBANK   |                 3 | 2020-03       | 2021-03      |                 0.953 |             57 |          -139,953 |               +0 |
| INFY/LTM             |                 3 | 2023-04       | 2024-04      |                 0.937 |             66 |           -42,731 |          -26,257 |
| INFY/TECHM           |                 3 | 2022-05       | 2024-09      |                 0.962 |             61 |           -46,911 |          -40,539 |
| LTM/TCS              |                 3 | 2025-02       | 2026-02      |                 0.955 |             64 |           +27,268 |          +27,268 |



What this table says: the places were filled 258 times by 147 different pairs; the most frequent pair was chosen 11 times.



One row is one pair: the 8 that made the most in TEST, then the 8 that lost the most, out of 127 pairs that traded in TEST (cell 2).
Columns: TEST trades; total TEST profit; profit per trade.



| pair                |   TEST trades |   TEST profit, Rs |   profit per trade, Rs |
|:--------------------|--------------:|------------------:|-----------------------:|
| HINDALCO/VEDL       |           105 |          +176,614 |                 +1,682 |
| HDFCLIFE/SBILIFE    |           140 |          +122,770 |                   +877 |
| GAIL/TATAPOWER      |            23 |           +97,260 |                 +4,229 |
| DRREDDY/SUNPHARMA   |            25 |           +58,367 |                 +2,335 |
| BAJFINANCE/DIVISLAB |            24 |           +57,235 |                 +2,385 |
| EICHERMOT/SUNPHARMA |            23 |           +50,883 |                 +2,212 |
| TATAPOWER/VEDL      |            22 |           +41,912 |                 +1,905 |
| BHARTIARTL/DLF      |            19 |           +38,957 |                 +2,050 |
| HCLTECH/TATAPOWER   |            17 |          -105,379 |                 -6,199 |
| BANKBARODA/SBIN     |           103 |          -116,549 |                 -1,132 |
| LTM/WIPRO           |            62 |          -131,798 |                 -2,126 |
| HDFCBANK/ICICIBANK  |            57 |          -139,953 |                 -2,455 |
| BANKBARODA/PNB      |           164 |          -149,154 |                   -909 |
| DLF/LTM             |            24 |          -150,086 |                 -6,254 |
| ITC/PNB             |            21 |          -160,254 |                 -7,631 |
| INFY/TCS            |           173 |          -218,650 |                 -1,264 |



What this table says: 30 of 127 pairs made money in TEST.



Signals: 5,591 entry signals arose in the selected pairs over the whole record (a pair with no open position at a z of size 2 or more, 09:30
to 14:15). 5,549 became trades; 0 were skipped because all 3 places were full; 42 were skipped because the pair's exit signal fired at that
same close; 0 found no 5-minute close for both stocks before the flat time. Exits: 3,365 because z crossed 0, 2,184 at the flat time.



One row is one month-end: the three pairs the notebook's ranking chose, with their price-level correlation over the 40 days before (they
trade the next month).



| month-end   | pairs (correlation of prices)                                                        |
|:------------|:-------------------------------------------------------------------------------------|
| 2019-02-28  | MM/SBIN +0.955; BANKBARODA/TECHM -0.943; LT/POWERGRID +0.941                         |
| 2019-03-29  | BANKBARODA/PNB +0.961; BPCL/ICICIBANK +0.960; TATASTEEL/ULTRACEMCO +0.946            |
| 2019-04-30  | BANKBARODA/SBIN +0.957; ICICIBANK/RELIANCE +0.936; HDFCBANK/KOTAKBANK +0.916         |
| 2019-05-31  | LT/SBIN +0.946; AXISBANK/ICICIBANK +0.927; HINDALCO/VEDL +0.922                      |
| 2019-06-28  | LT/SBIN +0.949; BAJFINANCE/HDFCBANK +0.936; SUNPHARMA/TMPV +0.929                    |
| 2019-07-31  | COALINDIA/ONGC +0.977; BOSCHLTD/EICHERMOT +0.963; IOC/MARUTI +0.947                  |
| 2019-08-30  | SBIN/TATASTEEL +0.985; BANKBARODA/TATAPOWER +0.974; JSWSTEEL/TMPV +0.974             |
| 2019-09-30  | BAJFINANCE/HDFCBANK +0.955; ASIANPAINT/HINDUNILVR +0.932; ICICIBANK/KOTAKBANK +0.915 |
| 2019-10-31  | BRITANNIA/HINDUNILVR +0.982; EICHERMOT/MARUTI +0.970; BAJFINANCE/KOTAKBANK +0.967    |
| 2019-11-29  | DLF/ICICIBANK +0.981; JSWSTEEL/TATASTEEL +0.968; BOSCHLTD/SUNPHARMA +0.943           |
| 2019-12-31  | ITC/LT +0.935; IOC/ONGC +0.933; ICICIBANK/KOTAKBANK +0.929                           |
| 2020-01-31  | DLF/MM +0.940; BHARTIARTL/NESTLEIND +0.928; HCLTECH/TATAPOWER +0.926                 |
| 2020-02-28  | BANKBARODA/PNB +0.978; BAJFINANCE/DIVISLAB +0.966; EICHERMOT/SUNPHARMA +0.959        |
| 2020-03-31  | HDFCBANK/ICICIBANK +0.994; HINDALCO/VEDL +0.992; TATASTEEL/TMPV +0.991               |
| 2020-04-30  | AXISBANK/ICICIBANK +0.986; HINDALCO/ULTRACEMCO +0.981; CIPLA/DRREDDY +0.980          |
| 2020-05-29  | BANKBARODA/SBIN +0.977; DRREDDY/SUNPHARMA +0.972; HINDALCO/MM +0.936                 |
| 2020-06-30  | BANKBARODA/PNB +0.974; HINDALCO/MM +0.973; EICHERMOT/WIPRO +0.966                    |
| 2020-07-31  | INFY/WIPRO +0.974; HDFCLIFE/SBILIFE +0.969; EICHERMOT/RELIANCE +0.943                |
| 2020-08-31  | JSWSTEEL/TATASTEEL +0.981; INFY/WIPRO +0.974; DIVISLAB/VEDL +0.958                   |
| 2020-09-30  | HCLTECH/WIPRO +0.966; GAIL/ONGC +0.960; AXISBANK/SBIN +0.954                         |
| 2020-10-30  | HDFCBANK/ICICIBANK +0.965; ITC/PNB +0.961; TCS/WIPRO +0.949                          |
| 2020-11-27  | AXISBANK/ICICIBANK +0.981; LT/TATASTEEL +0.971; KOTAKBANK/POWERGRID +0.971           |
| 2020-12-31  | GAIL/TATAPOWER +0.976; HINDALCO/TATASTEEL +0.972; NTPC/ONGC +0.972                   |
| 2021-01-29  | BOSCHLTD/TMPV +0.976; HCLTECH/INFY +0.971; BHARTIARTL/DLF +0.961                     |
| 2021-02-26  | HINDALCO/VEDL +0.966; ICICIBANK/ULTRACEMCO +0.963; DLF/MM +0.941                     |
| 2021-03-31  | DIVISLAB/DRREDDY +0.931; TATAPOWER/VEDL +0.916; HDFCBANK/ICICIBANK +0.902            |
| 2021-04-30  | BANKBARODA/PNB +0.971; JSWSTEEL/TATASTEEL +0.968; CIPLA/DRREDDY +0.961               |
| 2021-05-31  | TATASTEEL/VEDL +0.967; BPCL/IOC +0.960; AXISBANK/ICICIBANK +0.934                    |
| 2021-06-30  | INFY/TCS +0.972; HCLTECH/TECHM +0.964; BPCL/IOC +0.956                               |
| 2021-07-30  | GAIL/IOC +0.962; APOLLOHOSP/DIVISLAB +0.956; SBILIFE/TATASTEEL +0.925                |
| 2021-08-31  | HCLTECH/TECHM +0.976; BOSCHLTD/PNB +0.968; BRITANNIA/TCS +0.967                      |
| 2021-09-30  | BRITANNIA/HINDUNILVR +0.983; HCLTECH/LTM +0.967; ITC/KOTAKBANK +0.963                |
| 2021-10-29  | TATAPOWER/TMPV +0.979; IOC/NTPC +0.974; BANKBARODA/SBIN +0.968                       |
| 2021-11-30  | BANKBARODA/SBIN +0.961; TATAPOWER/TMPV +0.958; BRITANNIA/HINDUNILVR +0.954           |
| 2021-12-31  | BANKBARODA/SBIN +0.982; GAIL/TATASTEEL +0.951; DLF/PNB +0.949                        |
| 2022-01-31  | NTPC/ONGC +0.954; COALINDIA/GAIL +0.954; DRREDDY/TECHM +0.943                        |
| 2022-02-28  | DRREDDY/TECHM +0.972; LTM/WIPRO +0.962; HDFCLIFE/SBILIFE +0.959                      |
| 2022-03-31  | ICICIBANK/ULTRACEMCO +0.974; AXISBANK/TMPV +0.967; GODREJCP/HDFCLIFE +0.956          |
| 2022-04-29  | INFY/WIPRO +0.978; AXISBANK/ICICIBANK +0.968; BANKBARODA/DLF +0.965                  |
| 2022-05-31  | LTM/WIPRO +0.975; APOLLOHOSP/AXISBANK +0.972; INFY/TECHM +0.972                      |
| 2022-06-30  | IOC/TECHM +0.948; HINDALCO/VEDL +0.943; INFY/TCS +0.931                              |
| 2022-07-29  | BRITANNIA/HINDUNILVR +0.975; SBIN/ULTRACEMCO +0.975; ASIANPAINT/DLF +0.971           |
| 2022-08-30  | ASIANPAINT/BAJFINANCE +0.984; JSWSTEEL/TATASTEEL +0.980; AXISBANK/ICICIBANK +0.968   |
| 2022-09-30  | INFY/TCS +0.987; LTM/WIPRO +0.964; BANKBARODA/PNB +0.955                             |
| 2022-10-31  | BOSCHLTD/TMPV +0.978; HDFCLIFE/IOC +0.955; HINDALCO/TATASTEEL +0.949                 |
| 2022-11-30  | HCLTECH/INFY +0.973; BANKBARODA/SBIN +0.968; HDFCBANK/TCS +0.947                     |
| 2022-12-30  | BPCL/IOC +0.974; INFY/TCS +0.952; AXISBANK/LT +0.947                                 |
| 2023-01-31  | KOTAKBANK/PIDILITIND +0.958; DLF/TATAPOWER +0.931; APOLLOHOSP/CIPLA +0.927           |
| 2023-02-28  | PNB/SBIN +0.969; HDFCLIFE/SBILIFE +0.966; HINDALCO/TATASTEEL +0.944                  |
| 2023-03-31  | INFY/MM +0.982; TCS/WIPRO +0.978; JSWSTEEL/VEDL +0.950                               |
| 2023-04-28  | DIVISLAB/KOTAKBANK +0.956; JSWSTEEL/TMPV +0.939; INFY/LTM +0.933                     |
| 2023-05-31  | ASIANPAINT/BAJFINANCE +0.979; DLF/TMPV +0.955; MM/TATAPOWER +0.955                   |
| 2023-06-30  | CIPLA/SBILIFE +0.946; AXISBANK/TMPV +0.943; DRREDDY/LT +0.941                        |
| 2023-07-31  | DRREDDY/TORNTPHARM +0.964; ONGC/TMPV +0.955; HINDALCO/TATASTEEL +0.948               |
| 2023-08-31  | BRITANNIA/CIPLA -0.950; BPCL/VEDL +0.936; ASIANPAINT/KOTAKBANK +0.929                |
| 2023-09-29  | BOSCHLTD/DLF +0.955; MARUTI/NTPC +0.955; BANKBARODA/PNB +0.953                       |
| 2023-10-31  | HDFCBANK/RELIANCE +0.937; BPCL/IOC +0.926; ICICIBANK/WIPRO +0.926                    |
| 2023-11-30  | BPCL/IOC +0.981; ONGC/ULTRACEMCO +0.950; INFY/TCS +0.943                             |
| 2023-12-29  | LT/NTPC +0.987; INFY/TCS +0.982; DLF/LTM +0.980                                      |
| 2024-01-31  | APOLLOHOSP/BHARTIARTL +0.964; IOC/ONGC +0.955; DLF/VEDL +0.946                       |
| 2024-02-29  | BPCL/IOC +0.977; BOSCHLTD/SBIN +0.969; ITC/SUNPHARMA -0.964                          |
| 2024-03-28  | GAIL/ONGC +0.914; INFY/LTM +0.908; NTPC/POWERGRID +0.901                             |
| 2024-04-30  | INFY/LTM +0.971; JSWSTEEL/TATASTEEL +0.960; HINDALCO/VEDL +0.951                     |
| 2024-05-31  | APOLLOHOSP/HCLTECH +0.967; HINDALCO/VEDL +0.953; AXISBANK/SBIN +0.950                |
| 2024-06-28  | INFY/TECHM +0.961; AXISBANK/HDFCBANK +0.945; BRITANNIA/HINDUNILVR +0.926             |
| 2024-07-31  | HDFCLIFE/SBILIFE +0.976; INFY/TCS +0.976; LTM/TECHM +0.975                           |
| 2024-08-30  | HDFCLIFE/SBILIFE +0.972; HCLTECH/TECHM +0.971; SUNPHARMA/TORNTPHARM +0.969           |
| 2024-09-30  | BHARTIARTL/ICICIBANK +0.977; INFY/TECHM +0.954; BAJFINANCE/SUNPHARMA +0.952          |
| 2024-10-31  | RELIANCE/SBILIFE +0.939; HINDUNILVR/NESTLEIND +0.933; BPCL/IOC +0.932                |
| 2024-11-29  | COALINDIA/IOC +0.981; TATASTEEL/VEDL +0.970; BRITANNIA/NTPC +0.970                   |
| 2024-12-31  | HCLTECH/INFY +0.966; GODREJCP/HINDUNILVR +0.960; HDFCLIFE/SBILIFE +0.952             |
| 2025-01-31  | SBIN/TATAPOWER +0.979; HDFCBANK/TATASTEEL +0.970; GAIL/IOC +0.962                    |
| 2025-02-28  | LT/POWERGRID +0.963; BOSCHLTD/TMPV +0.947; LTM/TCS +0.937                            |
| 2025-03-28  | INFY/WIPRO +0.986; HINDALCO/TATASTEEL +0.965; LTM/TCS +0.960                         |
| 2025-04-30  | TATASTEEL/VEDL +0.980; BANKBARODA/PNB +0.976; GAIL/KOTAKBANK +0.968                  |
| 2025-05-30  | RELIANCE/SBILIFE +0.975; HCLTECH/TECHM +0.973; BOSCHLTD/LTM +0.959                   |
| 2025-06-30  | HCLTECH/TECHM +0.962; DRREDDY/LTM +0.948; BANKBARODA/PNB +0.935                      |
| 2025-07-31  | HCLTECH/TCS +0.969; BPCL/IOC +0.966; AXISBANK/TORNTPHARM -0.927                      |
| 2025-08-29  | BPCL/IOC +0.969; INFY/WIPRO +0.960; HCLTECH/TCS +0.959                               |
| 2025-09-30  | EICHERMOT/HINDALCO +0.948; IOC/PNB +0.930; BAJFINANCE/VEDL +0.919                    |
| 2025-10-31  | PNB/SBIN +0.963; BPCL/IOC +0.948; HCLTECH/LTM +0.938                                 |
| 2025-11-28  | HCLTECH/LTM +0.977; SBILIFE/SBIN +0.976; BPCL/IOC +0.959                             |
| 2025-12-31  | TECHM/WIPRO +0.980; INFY/TCS +0.958; HCLTECH/LTM +0.943                              |
| 2026-01-30  | HINDALCO/TATASTEEL +0.973; ADANIGREEN/CIPLA +0.968; DLF/TATAPOWER +0.966             |
| 2026-02-27  | HCLTECH/INFY +0.983; LTM/TCS +0.966; JSWSTEEL/TATASTEEL +0.956                       |
| 2026-03-30  | HCLTECH/INFY +0.987; MARUTI/ULTRACEMCO +0.987; LTM/WIPRO +0.985                      |



What this table says: price-level correlations sit close to +1 or -1 in most months, so the order of the top pairs is decided by small
differences, as the amendment warned.



## Context, not graded: the same books filled at the signal's own close (no wait)

One row is one cell with one way of filling: the graded fill at the next 5-minute close, or at the signal's own 15-minute close, a price
nobody can be sure to get. Columns: TEST trades; profit per trade; per month; t; profit since 2024; break-even cost per leg.



| cell, fill                    |   TEST trades |   profit per trade, Rs |   profit per month, Rs |   t (months) |   since 2024, Rs |   break-even, % a leg |
|:------------------------------|--------------:|-----------------------:|-----------------------:|-------------:|-----------------:|----------------------:|
| cell 1, graded: 5-minute wait |          7818 |                 -1,008 |               -105,041 |      -12.050 |       -2,039,927 |                 0.008 |
| cell 1, no wait (C1)          |          7818 |                   -784 |                -81,765 |       -8.740 |       -1,790,473 |                 0.023 |
| cell 2, graded: 5-minute wait |          4902 |                   -694 |                -45,329 |       -5.580 |       -1,266,901 |                 0.029 |
| cell 2, no wait (C1)          |          4902 |                   -598 |                -39,054 |       -4.600 |       -1,115,079 |                 0.036 |



What this table says: the difference between the two lines is what five minutes of delay costs; a book that only pays with no wait cannot be
traded by hand.



## Context, not graded: row 83's eight same-sector pairs traded the same way

One row is one window for row 83's eight pairs (HDFCBANK/ICICIBANK, KOTAKBANK/AXISBANK, SBIN/BANKBARODA, TCS/INFY, HCLTECH/WIPRO,
HINDALCO/VEDL, SUNPHARMA/CIPLA, MARUTI/M&M), every month, cell 1's book and fill. Columns as in cell 1's window table.



| window                    |   trades | won                |   average minutes held |   profit per trade, Rs |   t (trades) |   profit per month, Rs |   t (months) |   worst day, Rs |   worst run, Rs |
|:--------------------------|---------:|:-------------------|-----------------------:|-----------------------:|-------------:|-----------------------:|-------------:|----------------:|----------------:|
| warm-up 2019 (not graded) |     1007 | 514 of 1007 (51%)  |                    171 |                   -526 |       -2.040 |                -52,925 |       -2.300 |         -59,441 |        -538,740 |
| TEST                      |     7474 | 3671 of 7474 (49%) |                    177 |                   -972 |      -10.650 |                -96,877 |       -7.420 |        -114,790 |      -7,881,923 |
| 2020-2023                 |     4780 | 2359 of 4780 (49%) |                    177 |                 -1,067 |       -8.430 |               -106,213 |       -5.450 |        -114,790 |      -5,714,368 |
| since 2024                |     2694 | 1312 of 2694 (49%) |                    176 |                   -805 |       -6.870 |                -80,280 |       -7.590 |         -59,918 |      -2,167,691 |



What this table says: row 83's pairs made Rs -96,877 a month in TEST (t -7.42), break-even +0.0107% a leg. Shown for comparison only; their
daily results were known before this row.



## Sizes on the test capital

The registered book holds at most 3 pairs, 6 legs of Rs 7.5 lakh: Rs 45 lakh of intraday positions. Intraday (MIS) margin on shares is about
20% of value under SEBI's peak-margin rules (web-sourced; the discount broker's own rate per stock to be checked), so the book needs about Rs 900,000
of the test capital. Shares can be bought in any whole number, so the two legs can be matched to within one share.



One row is a size on the test capital for cell 1. 'Risk-managed' is the largest whole-lakh notional a leg whose worst losing run on record stays
within 20% of the capital (Rs 2 lakh); 'all-in' is the registered size. Profit per month is the TEST average.



| size         |   notional a leg, Rs |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|---------------------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |              100,000 |             120,000 |                -14,005 |             -1,159,768 |                              116 |
| all-in       |              750,000 |             900,000 |               -105,041 |             -8,698,257 |                              870 |



What this table says: at Rs 1 lakh a leg it makes about Rs -14,005 a month and the worst run on record would have cost Rs 1,159,768; at the
registered Rs 7.5 lakh a leg the same run costs Rs 8,698,257, 870% of the capital. Even Rs 1 lakh a leg breaks the 20% limit, so the
risk-managed row is shown at Rs 1 lakh a leg and is not a size this capital can carry.



One row is a size on the test capital for cell 2. 'Risk-managed' is the largest whole-lakh notional a leg whose worst losing run on record stays
within 20% of the capital (Rs 2 lakh); 'all-in' is the registered size. Profit per month is the TEST average.



| size         |   notional a leg, Rs |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|---------------------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |              100,000 |             120,000 |                 -6,044 |               -544,257 |                               54 |
| all-in       |              750,000 |             900,000 |                -45,329 |             -4,081,931 |                              408 |



What this table says: at Rs 1 lakh a leg it makes about Rs -6,044 a month and the worst run on record would have cost Rs 544,257; at the
registered Rs 7.5 lakh a leg the same run costs Rs 4,081,931, 408% of the capital. Even Rs 1 lakh a leg breaks the 20% limit, so the
risk-managed row is shown at Rs 1 lakh a leg and is not a size this capital can carry.



## What the test does not include

- Survivorship: the set holds today's Nifty 100 only. Names that left (YESBANK, IDEA, INDUSINDBK and others) are missing; the F&O-by-date
rule removes names before they had futures but cannot restore the ones that left. It more likely flatters the result.

- The spread: 0.02% a side is NSE's impact cost for small orders on nine of these names (research/stock-futures-facts.md, web-sourced); a Rs
7.5 lakh order may pay more. The break-even line shows the room.

- The fill: the close of a 5-minute bar is a last traded price, not a price both legs are sure to get at once.

- Whole shares, short-sale limits and the closing auction: legs are fractional here; some stocks may not allow an intraday short on a given
day; the data end on 2026-04-09, before NSE's closing auction (from 2026-08-03) moved the end of continuous trading in F&O stocks to 15:15
and the discount broker's intraday square-off to 15:00.



## Verdict

- Cell (1), 10 return-correlated pairs: FAIL. TEST Rs -105,041 a month, t -12.05 on 75 months (7,818 trades); 2020-2023 Rs -5,838,154; since
2024 Rs -2,039,927.

- Cell (2), the notebook's top 3 by price levels: FAIL. TEST Rs -45,329 a month, t -5.58 on 75 months (4,902 trades); 2020-2023 Rs
-2,132,749; since 2024 Rs -1,266,901.



### Post-mortem (three lines)

- Cell 1: TEST Rs -105,041 a month (t -12.05); break-even +0.0083% a leg against 0.0755% charged, so the 15-minute stretches did not close
by enough to pay the round trip.

- Cell 2: TEST Rs -45,329 a month (t -5.58); break-even +0.0292% a leg against 0.0755% charged, so the 15-minute stretches did not close by
enough to pay the round trip.

- Not tried and not to be tuned now: other bar lengths, windows, thresholds, flat times, numbers of pairs or hedge ratios; any of them needs
its own registered row on data this run has not spent.



## Files

93_intraday_pairs.py (this test), results/93_intraday_pairs.md (this report), results/93_trades.csv (one row per trade of every book: cell,
pair, the month-end it was chosen at, its rank and correlation then, day, side, signal and fill times, z in and out, why it ended, minutes
held, the four fill prices, profit after cost in rupees at Rs 7.5 lakh a leg), results/93_selections.csv (every month-end's pairs for both
cells), data/kaggle_nifty100_5min/ (the downloaded set). Run: .venv/bin/python -I 93_intraday_pairs.py --save
