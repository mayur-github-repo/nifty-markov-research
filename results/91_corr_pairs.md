Is it working after cost? NO. The correlation-picked pairs book loses Rs 241 a month on the test capital (risk-managed, Rs 1 lakh a leg), worst run Rs 129,754; BANKNIFTY/FINNIFTY fails (t -1.51).

# Step 91 - the owner's correlation-matrix pairs idea, as a pre-registered test

Terms are explained in plain words in GLOSSARY.md (project root). Every rupee figure is after the discount broker's charges and the stated spread. This is what the data says, not advice; nobody here is a licensed advisor.



In one paragraph: the book FAILS. Each month it picked the 10 most closely matched F&O stock pairs from the past year's daily returns, left
out row 83's eight pairs, and traded row 83's rule on them the next month, at most 3 pairs at Rs 7.5 lakh a leg. In TEST (trades closed
2020-01 to 2026-09) it made Rs -1,808 a month after cost over 537 trades (t -0.16 on 81 months; t is the luck-wobble count, the average
divided by how much luck alone would make it wobble, and a pass needs above 2.24) and Rs -257,542 in all since 2024. It fails because it
lost money in TEST; its t of -0.16 is below the bar of 2.24; it lost Rs 257,542 on trades closed since 2024. Before cost the trades made a
little, less than the cost (break-even 0.069% a leg against 0.087% charged). With row 83's pairs kept in (context only) it made Rs -2,764 a
month (t -0.24). BANKNIFTY/FINNIFTY, the owner's own pair, made Rs -1,363 a month on trades entered from 2021-02 (t -1.51, bar 2.24) and
fails.



## The registered rule (roadmap row 91, verbatim)

```
| 91 | THE OWNER'S CORRELATION-MATRIX PAIRS IDEA AS A PROPER TEST: pairs picked each month by a fixed rule from past data only, sized for the test capital (registered 2026-10-17 at the owner's request, before any price was read for it; known beforehand: row 83's results for its eight stock pairs and BANKNIFTY/NIFTY, and the owner's Colab notebook, which correlates two months of 15-minute price levels and has no backtest) | CALENDAR: NIFTY's trading days as 76_weekly_otm_selling.load_close() reads them, cut at 2026-09-25 (the last eod2 day); eod2 rows off that calendar are dropped; row 85's data hygiene applies (a day with zero volume, a non-positive price, a high below the low, or an open or close outside the day's range is blanked). FORMATION: at the close of the last trading day of each month from 2019-02. UNIVERSE: the stocks on that day's F&O list (else the nearest earlier listed date within 10 days; none, no formation that month), each matched to its eod2 file through eod2's ISIN history as row 85 does (a symbol with no file is counted and named, not replaced), with at least 230 closes among the 252 trading days ending on the formation day and no corporate-action mark (below) on or before it. Only F&O stocks count because the short leg must be a stock future. SELECTION: for every pair, the correlation of daily log returns (ln of a close over the previous trading day's close; missing when either close is) over those 252 days, on the days both returns exist; rank by correlation, highest positive first (ties by name); keep the first 10 in which neither stock is already used. The GRADED version skips row 83's eight pairs (HDFCBANK/ICICIBANK, KOTAKBANK/AXISBANK, SBIN/BANKBARODA, TCS/INFY, HCLTECH/WIPRO, HINDALCO/VEDL, SUNPHARMA/CIPLA, MARUTI/M&M, as unordered pairs of eod2 files; their stocks may still pair with others) and fills each slot with the next pair; the version that keeps them is reported beside, not graded. TRADE: row 83's rule unchanged (83_pairs.py): x = ln(A/B), A the name first in the alphabet; z = (x - its mean over the previous 20 pair-days) / their sample standard deviation, a pair-day being a day both stocks have a close; at a close where z >= +2 sell A and buy B, where z <= -2 buy A and sell B, equal rupees a leg; exit at the first later pair-day close where z has crossed 0, or at the 10th pair-day; one position per pair; no new entry in a pair at the close where it exits. Pairs formed at a month's last trading day take new entries only on the trading days of the next month; open positions run to their own exit even if the pair is not selected again; one stock may sit in two open pairs from different months. BOOK: Rs 7.5 lakh notional a leg, at most 3 pairs open at once; at each close, exits first, then entries into free slots, largest \|z\| first (ties by name); a signal with no free slot is skipped and counted, separately from signals skipped at a pair's own exit close. CORPORATE ACTIONS (eod2 does not adjust demergers: VEDL 2026-04-30, ADANIENT, TMPV): a move of more than 25% either way between a stock's consecutive closes, on a day NIFTY's close moves less than 5% either way, marks a corporate action; marks are looked for in every close the test reads, from the first day of the first formation's 252-day window; the stock is dropped from that day on, for good; a position open in it is closed at the pair's last pair-day close before that day; every mark is listed with the day's move. A position whose stock stops trading is closed at the pair's last pair-day close; positions still open when the data end are dropped and counted. CELL 2, only if testable (see data): BANKNIFTY / FINNIFTY on the two indices' official daily closes, the same trade rule, one position, Rs 7.5 lakh a leg | data/eod2_data/daily (closes adjusted for splits and bonuses, not for dividends or demergers; to 2026-09-25); data/options/fo_stock_symbols_by_date.csv (2019-02-01 to 2026-09-30); data/eod2_data/isin_symbol_map.json; NIFTY's official closes (data/NIFTY 50_day.csv to 2026-05-19, data/NIFTY 50_yahoo_daily.csv after). Cell 2: NIFTY FINANCIAL SERVICES and NIFTY BANK official daily closes, 2019-01 to 2026-09-30, fetched from niftyindices.com or NSE only (no Yahoo, no other substitute); the cell is testable only if both have a close on all but at most 5 of NIFTY's trading days from 2021-01-01 to 2026-09-30, a check on dates alone made before any ratio is computed; otherwise it is written "not testable" | formations from the end of 2019-02, so the first entries are on 2019-03-01; trades closed 2019-03 to 2019-12 are shown as a warm-up and not graded (there is no TRAIN window); GRADED (TEST): trades closed 2020-01 to 2026-09, each counted in the month it closed; since 2024 = trades closed 2024-01 to 2026-09. Cell 2 is graded on trades entered from 2021-02-01, the first full month of FINNIFTY futures (they began trading in January 2021; row 82's FINNIFTY window starts 2021-01), closed by 2026-09; earlier trades shown, not graded | costs.futures_round_trip on each leg's notional plus a STATED spread of 0.03% of notional per leg per round trip (row 83's stock figure, read as row 83 read it); cell 2 at row 83's index figure, 0.01%; break-even cost reported. Cash and index closes stand in for futures; futures carry, dividends and roll costs are not charged, as in row 83 | ONE graded cell unless cell 2 is testable. Cell 1 (the graded book) PASSES when its TEST profit after cost is above zero with t above 2.0 on its monthly profit (every calendar month 2020-01 to 2026-09, a month with no closed trade counted as zero) AND its profit on trades closed since 2024-01 is above zero. If cell 2 is testable, each cell must meet the same conditions with t above 2.24 (cell 2's t on its months 2021-02 to 2026-09). Reported, not graded: the version with row 83's pairs; by-year and since-2024 tables; profit by pair and how many months each pair was selected; both skip counts; names with no eod2 file; the break-even cost; two sizes on the test capital: all-in = the registered book (3 pairs at Rs 7.5 lakh a leg; margin about Rs 9 lakh at about 20% of each leg's value with no offset between two stocks, per research/stock-futures-facts.md, web-sourced, instead of mclib's 13%) and risk-managed = the same trades at the largest whole-lakh notional a leg, at most Rs 7.5 lakh, whose worst run on record stays within 20% of the test capital (costs are proportional at the discount broker, so rupees scale exactly) | not run | REGISTERED (2026-10-17), running |
```



## What the test does, in plain words

Two stocks whose daily moves have tracked each other closely over the past year are a 'pair'. The owner's Colab notebook ranked pairs by how
closely their PRICE LEVELS moved over two months; two prices that both drift up look alike even if their day-to-day moves have nothing in
common, so this test uses daily RETURNS (each day's percent move) over a whole year instead. The correlation is a number from -1 to +1
saying how closely two series move together; +1 is in lockstep (see GLOSSARY.md).

At every month-end from February 2019 the test takes the stocks that had futures that day (the short leg has to be a future: an ordinary
share cannot be sold short overnight in India), measures the correlation of every pair's daily returns over the past 252 trading days, and
keeps the 10 most correlated pairs, each stock used once. Row 83's eight pairs are passed over because their 2020-2026 results were already
known; the next pair takes the slot.

During the following month those 10 pairs are traded with row 83's rule: z measures how far the ratio of the two prices has strayed from its
average of the last 20 days, in units of its usual wobble. At z of +2 or more the rule sells the stock that ran ahead and buys the one left
behind, equal rupees on each side; at -2 or less, the opposite. It closes when z gets back to zero, or after 10 trading days. At most 3
pairs are open at once, Rs 7.5 lakh a leg; when more signals come than free places, the biggest stretch goes first.

Cost per trade: costs.futures_round_trip on each leg (0.0568% of the leg's value) plus the stated spread of 0.03% a leg, Rs 1,302 a trade in
all at Rs 7.5 lakh a leg.



## Choices the row left open, fixed before any price was read

- Calendar: NIFTY's trading days (data/NIFTY 50_day.csv to 2026-05-19, the Yahoo file after). Stock closes from eod2 with row 85's cleaning
(a day with zero volume, a non-positive price, a high below the low, or an open or close outside the day's range is blanked), cut at
2026-09-25, the last eod2 day.

- The F&O list of the formation day, else the nearest earlier listed date within 10 days. Symbols are matched to eod2 files through eod2's
ISIN history on the formation day (row 85's matcher), so a renamed company keeps its file; two symbols that land on one file count once.

- The year's window holds 252 closes and so 251 daily returns. Each pair's correlation uses the days both stocks have a return. Ties would
go by name. A pair is the two eod2 names in alphabetical order; this only sets which stock is called A.

- One day, in order: first, a position in a stock that has no close on or after today is closed at the pair's last common close; second,
open positions exit on row 83's test; third, new signals fill the free places, biggest stretch first. A pair that closed a trade today
cannot re-enter today (row 83's rule).

- A formation on a month's last trading day governs entries on the trading days of the next month. Each trade counts in the month it closed.
Trades still open when the data end are dropped and counted.

- Stock closes stand in for futures. Futures carry, dividends and the monthly roll are not charged, as in row 83.



Check of the machinery: with one pair always selected and no limit on open places, this test's book engine reproduces 83_pairs.simulate
exactly on row 83's 8 stock pairs (1,726 trades, 2010-2026: same entry and exit days, sides, days held, reasons and profit). A separate
rewrite of cell 1, written from the registered row and this script's header alone (checked 2026-10-17), matched all 602 of its trades on
pair, entry and exit days, side, days held and reason, with profits equal to the paisa, and found the same 36 marks and the same 910
selected places.



## AMENDED AT REVIEW

None. Nothing in the rule, the data or the gate was changed after any price was read.



## The data the test used

One row is one calendar year of month-end formations. Columns: how many month-ends; the average number of stocks on the F&O list; how many
of them were matched to a price file; how many were eligible (at least 230 closes in the year and no corporate-action mark); how many pairs
that makes.



|   year |   month-ends |   stocks on the F&O list, average |   matched to an eod2 file |   eligible (230 closes, no mark) |   pairs compared, average |
|-------:|-------------:|----------------------------------:|--------------------------:|---------------------------------:|--------------------------:|
|   2019 |           11 |                               169 |                       159 |                              150 |                    11,266 |
|   2020 |           12 |                               140 |                       136 |                              126 |                     7,900 |
|   2021 |           12 |                               167 |                       165 |                              154 |                    11,824 |
|   2022 |           12 |                               196 |                       193 |                              180 |                    16,055 |
|   2023 |           12 |                               186 |                       185 |                              171 |                    14,509 |
|   2024 |           12 |                               188 |                       188 |                              174 |                    15,125 |
|   2025 |           12 |                               216 |                       216 |                              199 |                    19,769 |
|   2026 |            8 |                               208 |                       208 |                              194 |                    18,625 |



What this table says: 91 month-ends from 2019-02-28 to 2026-08-31 formed pairs. 16 list symbols never matched an eod2 file (merged or
delisted names: HDFC (53 months), MINDTREE (45 months), IDFC (38 months), EQUITAS (18 months), UJJIVAN (18 months), TATAMTRDVR (11 months),
HEXAWARE (10 months), DHFL (7 months), RELCAPITAL (7 months), BHARATFIN (5 months), ALBK (4 months), JETAIRWAYS (4 months), ORIENTBANK (4
months), SYNDIBANK (4 months), TV18BRDCST (4 months), SREINFRA (1 months)). They could not be chosen: a survivorship gap (names that later
merged or were delisted are missing), whose direction for a pairs book is unknown.



One row is one corporate-action mark: a move of more than 25% between a stock's consecutive closes on a day NIFTY moved less than 5%. The
stock is dropped from that day on. Columns: the stock; the day; its previous close day and price; the close that day; its move; NIFTY's
move.



| stock      | day        | previous close day   |   previous close, Rs |   close, Rs | stock's move   | NIFTY's move   |
|:-----------|:-----------|:---------------------|---------------------:|------------:|:---------------|:---------------|
| PCJEWELLER | 2018-05-04 | 2018-05-03           |                12.15 |       17.45 | +43.6%         | -0.57%         |
| RCOM       | 2018-05-17 | 2018-05-16           |                10.50 |       16.40 | +56.2%         | -0.54%         |
| YESBANK    | 2018-09-21 | 2018-09-19           |               319.20 |      226.50 | -29.0%         | -0.81%         |
| CCAVENUE   | 2018-09-28 | 2018-09-27           |                50.10 |       14.60 | -70.9%         | -0.43%         |
| ARVIND     | 2018-11-28 | 2018-11-27           |               311.05 |      108.60 | -65.1%         | +0.40%         |
| BSOFT      | 2019-01-24 | 2019-01-23           |               216.65 |      128.95 | -40.5%         | +0.17%         |
| ZEEL       | 2019-01-25 | 2019-01-24           |               433.85 |      318.40 | -26.6%         | -0.64%         |
| DISHTV     | 2019-01-25 | 2019-01-24           |                33.55 |       22.40 | -33.2%         | -0.64%         |
| RPOWER     | 2019-02-04 | 2019-02-01           |                26.40 |       17.20 | -34.8%         | +0.17%         |
| RELINFRA   | 2019-02-06 | 2019-02-05           |               227.25 |      154.30 | -32.1%         | +1.17%         |
| CGPOWER    | 2019-02-13 | 2019-02-12           |                33.70 |       23.65 | -29.8%         | -0.35%         |
| SUZLON     | 2019-02-22 | 2019-02-21           |                 4.45 |        5.75 | +29.2%         | +0.02%         |
| IDEA       | 2019-03-29 | 2019-03-28           |                29.00 |       18.25 | -37.1%         | +0.47%         |
| ADANIENT   | 2019-05-20 | 2019-05-17           |               119.30 |      151.95 | +27.4%         | +3.69%         |
| IIFL       | 2019-05-30 | 2019-05-29           |               417.45 |      199.50 | -52.2%         | +0.71%         |
| JISLJALEQS | 2019-06-19 | 2019-06-18           |                27.40 |       19.70 | -28.1%         | -0.00%         |
| TATACOMM   | 2019-09-17 | 2019-09-16           |               426.80 |      278.25 | -34.8%         | -1.69%         |
| SAMMAANCAP | 2019-09-30 | 2019-09-27           |               390.10 |      255.90 | -34.4%         | -0.33%         |
| ABREL      | 2019-10-11 | 2019-10-10           |               882.20 |      393.85 | -55.4%         | +0.63%         |
| TMPV       | 2019-10-29 | 2019-10-25           |               126.85 |      172.45 | +35.9%         | +1.37%         |
| TATACHEM   | 2020-03-04 | 2020-03-03           |               724.45 |      314.95 | -56.5%         | -0.46%         |
| ASHOKLEY   | 2020-03-19 | 2020-03-18           |                32.10 |       24.00 | -25.2%         | -2.42%         |
| BANDHANBNK | 2020-03-26 | 2020-03-25           |               154.75 |      215.60 | +39.3%         | +3.89%         |
| INDUSINDBK | 2020-03-26 | 2020-03-25           |               301.30 |      435.90 | +44.7%         | +3.89%         |
| GLENMARK   | 2020-06-22 | 2020-06-19           |               409.35 |      519.75 | +27.0%         | +0.65%         |
| M&MFIN     | 2020-07-22 | 2020-07-21           |               227.90 |      153.85 | -32.5%         | -0.27%         |
| PEL        | 2022-08-30 | 2022-08-29           |             1,926.50 |    1,063.55 | -44.8%         | +2.58%         |
| OFSS       | 2024-01-18 | 2024-01-17           |             5,086.20 |    6,545.50 | +28.7%         | -0.51%         |
| FORCEMOT   | 2024-02-14 | 2023-10-25           |             3,352.35 |    4,422.65 | +31.9%         | +0.45%         |
| RAYMOND    | 2024-07-11 | 2024-07-10           |             3,156.10 |    2,001.30 | -36.6%         | -0.03%         |
| STAR       | 2024-12-06 | 2024-12-05           |             1,485.05 |      682.55 | -54.0%         | -0.12%         |
| SIEMENS    | 2025-04-07 | 2025-04-04           |             4,928.15 |    2,812.45 | -42.9%         | -3.24%         |
| ABFRL      | 2025-05-22 | 2025-05-21           |               268.95 |       89.85 | -66.6%         | -0.82%         |
| IEX        | 2025-07-24 | 2025-07-23           |               187.89 |      132.32 | -29.6%         | -0.63%         |
| VEDL       | 2026-04-30 | 2026-04-29           |               773.60 |      271.55 | -64.9%         | -0.74%         |
| POLICYBZR  | 2026-09-24 | 2026-09-23           |             1,886.30 |    1,207.20 | -36.0%         | -1.64%         |



What this table says: 36 stocks were marked and dropped. The rule cannot tell a demerger (a fake fall that eod2 did not adjust) from a real
crash, so both kinds are dropped alike; smaller unadjusted demergers stay in the data. Of the names in the row: VEDL is marked on its
demerger day, 2026-04-30 (-64.9%). TMPV (Tata Motors) is marked on 2019-10-29 (+35.9%), so it was already out before its 2025-10-14 demerger
(row 85). ADANIENT is marked on 2019-05-20 (+27.4%); its 2015-06-03 demerger (row 85) is before the data this test reads.





## The gate

One row is one cell. Columns: graded trades (closed 2020-01 to 2026-09; cell 2 counts only trades entered from 2021-02); average profit per
calendar month after cost at Rs 7.5 lakh a leg; t, the luck-wobble count (the monthly average divided by how much that average would wobble
by luck alone; months with no closed trade count as zero); total profit on trades closed since 2024; the bar; the result. A pass needs all
three: profit above zero, t above the bar, and profit since 2024 above zero.



| cell                                                 |   graded trades |   profit per month, Rs | t (months)        |   profit since 2024, Rs | bar          | result   |
|:-----------------------------------------------------|----------------:|-----------------------:|:------------------|------------------------:|:-------------|:---------|
| (1) correlation-picked book, row 83's pairs left out |             537 |                 -1,808 | -0.16 (81 months) |                -257,542 | t above 2.24 | FAIL     |
| (2) BANKNIFTY / FINNIFTY                             |              66 |                 -1,363 | -1.51 (68 months) |                 -24,270 | t above 2.24 | FAIL     |



What this table says: the book FAILS and BANKNIFTY/FINNIFTY FAILS. With 2 cells the bar is t 2.24.



## Cell 1: the correlation-picked book

One row is one window, by the day each trade closed. Columns: trades; how many made money; average trading days held; average profit per
trade after cost; its t; average profit per calendar month; its t; the worst single trade; the worst run (the largest fall of the running
total from a high to a later low).



| window                    |   trades | won              |   average days held |   profit per trade, Rs |   t (trades) |   profit per month, Rs |   t (months) |   worst trade, Rs |   worst run, Rs |
|:--------------------------|---------:|:-----------------|--------------------:|-----------------------:|-------------:|-----------------------:|-------------:|------------------:|----------------:|
| warm-up 2019 (not graded) |       65 | 35 of 65 (54%)   |               8.200 |                 +2,901 |        0.630 |                +18,858 |        0.650 |          -149,836 |        -320,239 |
| TEST                      |      537 | 280 of 537 (52%) |               8.400 |                   -273 |       -0.180 |                 -1,808 |       -0.160 |          -214,035 |        -973,152 |
| since 2024 (inside TEST)  |      213 | 112 of 213 (53%) |               8.600 |                 -1,209 |       -0.610 |                 -7,804 |       -0.520 |          -143,269 |        -446,340 |



What this table says: 207 of the 537 TEST trades ended because z came back to zero; the rest hit the 10-day limit, were closed by a
corporate action or because a stock stopped trading.



One row is one calendar year, by the day each trade closed. Columns: trades; how many made money; total profit; profit per trade.



|   year | window   |   trades | won            |   profit, Rs |   profit per trade, Rs |
|-------:|:---------|---------:|:---------------|-------------:|-----------------------:|
|   2019 | warm-up  |       65 | 35 of 65 (54%) |     +188,582 |                 +2,901 |
|   2020 | TEST     |       84 | 43 of 84 (51%) |     +539,326 |                 +6,421 |
|   2021 | TEST     |       79 | 40 of 79 (51%) |     -360,404 |                 -4,562 |
|   2022 | TEST     |       82 | 42 of 82 (51%) |     -198,026 |                 -2,415 |
|   2023 | TEST     |       79 | 43 of 79 (54%) |     +130,171 |                 +1,648 |
|   2024 | TEST     |       76 | 38 of 76 (50%) |     -247,901 |                 -3,262 |
|   2025 | TEST     |       78 | 41 of 78 (53%) |      -30,514 |                   -391 |
|   2026 | TEST     |       59 | 33 of 59 (56%) |      +20,873 |                   +354 |



What this table says: 3 of 7 TEST years made money. The best was 2020 (Rs +539,326) and the worst 2021 (Rs -360,404).



Break-even cost: TEST would break even at +0.0686% of each leg's value per round trip, against the 0.0868% charged (charges 0.0568% plus
spread 0.03%). The trades made a little before cost, less than the cost itself: the cost would have to fall to 79% of what is charged just
for TEST to break even.



One row is one pair, the 20 selected most often out of 74 different pairs chosen over 91 month-ends. Columns: how many month-ends it was
among the 10; the first and last; its average correlation when chosen; trades it took (whole record); its profit on TEST trades and since
2024.



| pair                  |   months selected | first month   | last month   |   average correlation |   trades (all) |   TEST profit, Rs |   since 2024, Rs |
|:----------------------|------------------:|:--------------|:-------------|----------------------:|---------------:|------------------:|-----------------:|
| PFC/RECLTD            |                81 | 2019-02       | 2026-08      |                 0.840 |             57 |            -6,925 |          -79,048 |
| BAJAJFINSV/BAJFINANCE |                80 | 2019-02       | 2026-08      |                 0.800 |             46 |           -84,189 |          +43,000 |
| ACC/AMBUJACEM         |                78 | 2019-02       | 2025-07      |                 0.830 |             54 |          -239,480 |           +2,360 |
| BPCL/HINDPETRO        |                64 | 2019-02       | 2026-07      |                 0.810 |             48 |          +255,981 |          +15,254 |
| BANKBARODA/CANBK      |                37 | 2020-03       | 2025-10      |                 0.810 |             27 |           -60,338 |          -66,550 |
| JINDALSTEL/TATASTEEL  |                33 | 2019-04       | 2026-07      |                 0.810 |             24 |          -270,037 |          +26,730 |
| SAIL/TATASTEEL        |                29 | 2020-01       | 2026-01      |                 0.780 |             20 |          +303,328 |           +2,925 |
| CANBK/PNB             |                28 | 2019-12       | 2026-08      |                 0.790 |             21 |           -16,104 |          +89,983 |
| DLF/GODREJPROP        |                25 | 2022-04       | 2026-08      |                 0.770 |             14 |            +8,253 |          +16,735 |
| HINDALCO/NATIONALUM   |                25 | 2021-10       | 2023-10      |                 0.770 |             19 |           +54,349 |               +0 |
| ADANIENSOL/ADANIGREEN |                22 | 2024-11       | 2026-08      |                 0.810 |             14 |           -15,532 |          -15,532 |
| AXISBANK/ICICIBANK    |                22 | 2020-04       | 2022-01      |                 0.780 |             13 |          +261,476 |               +0 |
| JSWSTEEL/TATASTEEL    |                21 | 2019-02       | 2026-06      |                 0.760 |             17 |          -141,130 |         -120,929 |
| SHREECEM/ULTRACEMCO   |                21 | 2019-10       | 2022-08      |                 0.720 |             15 |          -117,325 |               +0 |
| BEL/HAL               |                19 | 2024-06       | 2025-12      |                 0.810 |              7 |          -160,943 |         -160,943 |
| IGL/MGL               |                18 | 2021-06       | 2025-01      |                 0.720 |             11 |          +171,572 |          +84,771 |
| IRFC/RVNL             |                16 | 2025-05       | 2026-08      |                 0.830 |             12 |           -11,750 |          -11,750 |
| BANKBARODA/PNB        |                16 | 2019-11       | 2026-04      |                 0.790 |              9 |           +55,964 |          +24,981 |
| JSWSTEEL/SAIL         |                16 | 2021-10       | 2023-01      |                 0.760 |             10 |           +39,465 |               +0 |
| DLF/OBEROIRLTY        |                15 | 2022-09       | 2024-04      |                 0.710 |              8 |          -257,824 |         -179,812 |



What this table says: the 10 places were filled 910 times by 74 different pairs; the most frequent pair was chosen 81 times. A pair is often
chosen month after month, so the book's trades come from a fairly small set of names.



One row is one pair: the 8 that made the most in TEST, then the 8 that lost the most, out of 57 pairs that traded in TEST. Columns: TEST
trades; total TEST profit; profit per trade.



| pair                  |   TEST trades |   TEST profit, Rs |   profit per trade, Rs |
|:----------------------|--------------:|------------------:|-----------------------:|
| SAIL/TATASTEEL        |            20 |          +303,328 |                +15,166 |
| AXISBANK/ICICIBANK    |            13 |          +261,476 |                +20,114 |
| BPCL/HINDPETRO        |            42 |          +255,981 |                 +6,095 |
| CHOLAFIN/M&MFIN       |             4 |          +199,000 |                +49,750 |
| IGL/MGL               |            11 |          +171,572 |                +15,597 |
| JINDALSTEL/JSWSTEEL   |             6 |          +142,746 |                +23,791 |
| HDFCBANK/KOTAKBANK    |             5 |          +142,612 |                +28,522 |
| HCLTECH/INFY          |             7 |           +82,779 |                +11,826 |
| HINDALCO/JSWSTEEL     |             6 |          -360,111 |                -60,019 |
| JINDALSTEL/TATASTEEL  |            20 |          -270,037 |                -13,502 |
| DLF/OBEROIRLTY        |             8 |          -257,824 |                -32,228 |
| ACC/AMBUJACEM         |            49 |          -239,480 |                 -4,887 |
| BEL/HAL               |             7 |          -160,943 |                -22,992 |
| JSWSTEEL/TATASTEEL    |            16 |          -141,130 |                 -8,821 |
| ASIANPAINT/BERGEPAINT |             5 |          -133,966 |                -26,793 |
| SHREECEM/ULTRACEMCO   |            15 |          -117,325 |                 -7,822 |



What this table says: 32 of 57 pairs made money in TEST; the five best together made Rs +1,191,356 against the book's Rs -146,475.



Signals: 2,045 signals arose in the selected pairs over the whole record (a pair with no open position at a z of size 2 or more). 602 became
trades; 1,408 were skipped because all 3 places were full (1,267 of them in TEST); 32 were skipped because the pair had closed a trade at
that same close (row 83's re-entry rule). 3 trade(s) still open at the end of the data were dropped. Exits: 10 days 368, z crossed 0 233,
corporate action 1.

Forced closes: CHOLAFIN/M&MFIN closed 2020-07-21 (corporate action, Rs -4,984).

Places in use: on 1440 of 1876 (77%) trading days all 3 places were full, on 13 of 1876 (1%) none was.



## Context, not graded: the same book with row 83's pairs kept in

One row is one window, as in cell 1's table, for the version that keeps row 83's eight pairs.



| window                    |   trades | won              |   average days held |   profit per trade, Rs |   t (trades) |   profit per month, Rs |   t (months) |   worst trade, Rs |   worst run, Rs |
|:--------------------------|---------:|:-----------------|--------------------:|-----------------------:|-------------:|-----------------------:|-------------:|------------------:|----------------:|
| warm-up 2019 (not graded) |       66 | 34 of 66 (52%)   |               8.300 |                 +3,236 |        0.680 |                +21,360 |        0.520 |          -149,836 |        -323,012 |
| TEST                      |      538 | 280 of 538 (52%) |               8.300 |                   -416 |       -0.280 |                 -2,764 |       -0.240 |          -214,035 |      -1,012,232 |
| since 2024 (inside TEST)  |      216 | 113 of 216 (52%) |               8.400 |                 -1,030 |       -0.530 |                 -6,742 |       -0.460 |          -122,679 |        -516,659 |



What this table says: row 83's pairs took 54 of the 910 places, in 45 of the 91 months. Kept in, the book made Rs -2,764 a month in TEST (t
-0.24) and Rs -222,496 since 2024. This is shown for comparison only: row 83 had already reported on these eight pairs over the same years.



## Cell 2: BANKNIFTY / FINNIFTY (the owner's own pair)

One row is one index's daily official closes from niftyindices.com. Columns: rows fetched; first and last day; how many of NIFTY's trading
days from 2021-01-01 to 2026-09-30 have no close (the row allows at most 5); days in the file that NIFTY's calendar does not have. This
check was made on dates alone, before any ratio was computed.



| index                               |   rows | first day   | last day   | NIFTY days missing   | days not on NIFTY's calendar   |
|:------------------------------------|-------:|:------------|:-----------|:---------------------|:-------------------------------|
| BANKNIFTY (NIFTY BANK)              |   1922 | 2019-01-01  | 2026-09-30 | 0 of 1425            | none                           |
| FINNIFTY (NIFTY FINANCIAL SERVICES) |   1922 | 2019-01-01  | 2026-09-30 | 0 of 1425            | none                           |



What this table says: both series are complete, so the cell is testable and the bar is t 2.24 for each cell.



One row is one window. 'Before FINNIFTY futures' holds trades entered before 2021-02-01, on index values nobody could trade as a futures
pair; TEST holds trades entered from 2021-02-01 and closed by 2026-09-30. Columns as in cell 1's table.



| window                               |   trades | won            |   average days held |   profit per trade, Rs |   t (trades) |   profit per month, Rs |   t (months) |   worst trade, Rs |   worst run, Rs |
|:-------------------------------------|---------:|:---------------|--------------------:|-----------------------:|-------------:|-----------------------:|-------------:|------------------:|----------------:|
| before FINNIFTY futures (not graded) |       26 | 13 of 26 (50%) |               8.400 |                   +795 |        0.450 |                   +861 |        0.410 |           -20,355 |         -30,676 |
| TEST, entered from 2021-02           |       66 | 34 of 66 (52%) |               8.200 |                 -1,404 |       -1.620 |                 -1,363 |       -1.510 |           -22,981 |        -107,392 |
| since 2024 (inside TEST)             |       34 | 18 of 34 (53%) |               7.800 |                   -714 |       -0.650 |                   -735 |       -0.580 |           -19,183 |         -45,487 |



What this table says: 31 of the 66 TEST trades ended because z came back to zero. 11 signal(s) were skipped at an exit close; no trade was
still open at the end.



One row is one calendar year, by the day each trade closed. Columns as in cell 1's year table.



|   year | window         |   trades | won           |   profit, Rs |   profit per trade, Rs |
|-------:|:---------------|---------:|:--------------|-------------:|-----------------------:|
|   2019 | before futures |       11 | 4 of 11 (36%) |       +7,142 |                   +649 |
|   2020 | before futures |       12 | 7 of 12 (58%) |      +12,560 |                 +1,047 |
|   2021 | TEST           |       13 | 5 of 13 (38%) |      -41,791 |                 -3,215 |
|   2022 | TEST           |       12 | 7 of 12 (58%) |      -25,711 |                 -2,143 |
|   2023 | TEST           |       10 | 6 of 10 (60%) |          +41 |                     +4 |
|   2024 | TEST           |       12 | 6 of 12 (50%) |       -7,367 |                   -614 |
|   2025 | TEST           |       14 | 8 of 14 (57%) |       -8,976 |                   -641 |
|   2026 | TEST           |        8 | 4 of 8 (50%)  |       -7,927 |                   -991 |



What this table says: the year table counts every trade by its exit year; the 2021 row includes the few trades entered in January 2021,
which the gate leaves out.



Break-even cost: TEST would break even at -0.0268% of each leg's value per round trip, against the 0.0668% charged (charges 0.0568% plus
spread 0.01%). A negative break-even means it loses money even with no cost at all.



## Sizes on the test capital

The registered book holds at most 3 pairs, 6 legs of Rs 7.5 lakh each. research/stock-futures-facts.md (web research, to be validated) puts
stock-futures margin at about 17.7% to 20% of a leg's value, with no offset between two different stocks, so a pair needs about Rs 300,000
and three pairs about Rs 900,000 of the test capital. Peak use in the record: 3 pairs open at once.



One row is a size on the test capital for the correlation-picked book. 'Risk-managed' is the largest whole-lakh notional a leg whose worst losing
run on record stays within 20% of the capital (Rs 2 lakh); 'all-in' is the registered size. Profit per month is the TEST average.



| size         |   notional a leg, Rs |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|---------------------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |              100,000 |             120,000 |                   -241 |               -129,754 |                               13 |
| all-in       |              750,000 |             900,000 |                 -1,808 |               -973,152 |                               97 |



What this table says: at Rs 1 lakh a leg it makes about Rs -241 a month and the worst run on record would have cost Rs 129,754; at the
registered Rs 7.5 lakh a leg the same run costs Rs 973,152, 97% of the capital.



A leg of Rs 1 lakh is smaller than one stock-futures lot (about Rs 5 to the test capital, median Rs 6.3 lakh, per research/stock-futures-facts.md),
so the risk-managed size cannot be built from real lots; it is shown to scale the risk, not as a size that can be traded.



One row is a size on the test capital for BANKNIFTY/FINNIFTY (one position; margin at the project's 13% for index futures). 'Risk-managed' is the
largest whole-lakh notional a leg whose worst losing run on record stays within 20% of the capital (Rs 2 lakh); 'all-in' is the registered
size. Profit per month is the TEST average.



| size         |   notional a leg, Rs |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|---------------------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |              750,000 |             195,000 |                 -1,363 |               -117,629 |                               12 |
| all-in       |              750,000 |             195,000 |                 -1,363 |               -117,629 |                               12 |



What this table says: at Rs 7.5 lakh a leg it makes about Rs -1,363 a month and the worst run on record would have cost Rs 117,629; at the
registered Rs 7.5 lakh a leg the same run costs Rs 117,629, 12% of the capital.



One BANKNIFTY or FINNIFTY futures lot is worth about Rs 15 lakh or more since SEBI raised the index-derivative contract size in November
2024 (research/stock-futures-facts.md, web-sourced), so a real index pair is at least twice the Rs 7.5 lakh a leg used here, with twice the
rupee swings.



## What the test does not include

- Real lots: stock-futures lots are set at Rs 5 to the test capital at each review, so equal rupees on both legs can only be approximated with whole
lots.

- The ban period: a stock in NSE's F&O ban (open interest above 95% of its limit) takes no new positions; not modelled.

- Rolls and physical settlement: a position held into expiry week has to be rolled to the next month (The discount broker does not allow delivery); no
roll cost is charged.

- Dividends: eod2 closes are not adjusted for dividends, while a future does not drop on the ex-date; a leg held over an ex-date is
mis-marked by the dividend.

- The close: eod2's close is NSE's official close (a closing auction from 2026-08-03), not a price one can always trade at exactly.



## Verdict

- Cell (1), correlation-picked book: FAIL. TEST Rs -1,808 a month, t -0.16 on 81 months (537 trades); since 2024 Rs -257,542.

- Cell (2), BANKNIFTY/FINNIFTY: FAIL. TEST Rs -1,363 a month, t -1.51 on 68 months (66 trades); since 2024 Rs -24,270.



### Post-mortem (three lines)

- Book: TEST Rs -1,808 a month (t -0.16); break-even cost +0.0686% a leg against 0.0868% charged, so the most correlated pairs' stretches
closed a little, by less than the round-trip cost (row 83's eight hand-picked pairs: +0.2916%).

- BANKNIFTY/FINNIFTY: TEST Rs -1,363 a month (t -1.51); break-even -0.0268% a leg against 0.0668% charged, so the owner's own pair drifted
apart more often than it snapped back, losing even before cost.

- Not tried and not to be tuned now: other windows, thresholds, numbers of pairs, look-backs or hedge ratios; any of them needs its own
registered row on data this run has not spent.



## Files

91_corr_pairs.py (this test), results/91_corr_pairs.md (this report), results/91_trades.csv (one row per trade: cell, pair, the month-end it
was chosen at, its rank and correlation then, side, entry and exit days, days held, z at entry and exit, why it ended, window, profit after
cost in rupees at Rs 7.5 lakh a leg and as a percent of one leg), data/row91_indices/ (the two index series for cell 2 and the raw answers
from niftyindices.com). Run: .venv/bin/python 91_corr_pairs.py --save
