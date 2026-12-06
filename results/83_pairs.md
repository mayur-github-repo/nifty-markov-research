Is it working after cost? NO (0 of 2 cells pass). Index pair loses Rs 8,739 a month on the test capital, worst run Rs 807,174; stock book (too big for the test capital) earns Rs 52,858 a month, worst run Rs 2,182,704.

# Step 83 - pairs and ratio mean reversion on NSE futures

Terms are explained in plain words in GLOSSARY.md (project root). Every rupee figure is after the discount broker's charges and the stated spread.



In one paragraph: neither cell passes. The BANKNIFTY/NIFTY ratio did not snap back in TEST; it lost Rs 9,345 a trade after cost (t -2.37, 72
trades), and would have lost money even at zero cost. The eight-pair stock book made money in TEST, Rs +52,858 a month at Rs 15 lakh a leg
per pair, but its t of +2.21 is just under the registered 2.24, its profit has shrunk from TRAIN (Rs +115,261 a month) to TEST and again
since 2024, and the whole book needs far more margin than the test capital. Index rupees are at 1 position of Rs 15 lakh a leg (the 'risk-managed'
size, which in fact breaks the 20% limit); stock-book rupees are for all eight pairs at once, also Rs 15 lakh a leg.



## The registered rule (roadmap row 83, verbatim)

```
| 83 | PAIRS AND RATIO MEAN REVERSION ON NSE FUTURES, the classic statistical-arbitrage trade (registered 2026-10-15 at the owner's request, before any spread was computed) | x = ln(price A / price B); z = (x - its mean over the previous 20 trading days) / its standard deviation over the same days; at a close where z >= +2 sell A and buy B, where z <= -2 buy A and sell B, equal rupee notional per leg; exit at the first close where z has crossed 0, or after 10 trading days, whichever first; one position per pair at a time. PAIRS, fixed here: (1) BANKNIFTY / NIFTY on the 15:29 last-minute closes of the index minute files; (2) a book of eight same-sector stock pairs on eod2's daily closes: HDFCBANK/ICICIBANK, KOTAKBANK/AXISBANK, SBIN/BANKBARODA, TCS/INFY, HCLTECH/WIPRO, HINDALCO/VEDL, SUNPHARMA/CIPLA, MARUTI/M&M (a stock day missing from eod2 skips that pair's day) | data/NIFTY 50_minute.csv and data/NIFTY BANK_minute.csv (2015-01-09 to 2026-05-15); data/eod2_data/daily (to 2026-09-25) | index pair TRAIN 2015-2019, TEST 2020 to 2026-05; stock pairs TRAIN 2010-2019, TEST 2020 to 2026-09 | costs.futures_round_trip on each leg's notional plus a STATED spread of 0.01% of notional per leg (index futures) and 0.03% (stock futures), break-even reported; the test capital feasibility from lot and margin rules reported, not graded | two graded cells, each TEST profit per trade after cost above zero with t above 2.24 (two cells) AND TRAIN above zero: (1) the index pair, t on trades; (2) the stock book, t on the book's monthly profit (trades closed that month, all pairs) | not run | REGISTERED (2026-10-15), running |
```



## What the rule does, in plain words

Two prices that usually move together are compared through their ratio. x is the natural log of price A divided by price B. Each day x is
compared with its own average over the previous 20 trading days and divided by how much it wobbled over those days (the standard deviation;
see GLOSSARY.md). That number is z. A z of +2 means A has run unusually far ahead of B.

At a close where z is +2 or more, the rule sells A and buys B, betting the gap closes. At z of -2 or less it does the opposite. Both legs
get the same rupees. The trade ends at the first close where z gets back to zero (or past it), or after 10 trading days, whichever comes
first. One position per pair at a time.

Pair (1) is BANKNIFTY against NIFTY, priced at the 15:29 one-minute close; 2,794 days from 2015-01-09 to 2026-05-14 had at least 300
one-minute bars in both files. Pair (2) is a book of eight same-sector stock pairs on eod2's daily closes (adjusted for splits and bonuses,
not for dividends). A is always the first name.

Rupees: every trade puts Rs 15 lakh on each leg, about one index futures lot at today's minimum contract value. Cost per trade:
costs.futures_round_trip on each leg (0.0568% of the leg's value) plus the stated spread (0.01% a leg for the index pair, 0.03% for stocks).
That is Rs 2,004 a trade for the index pair and Rs 2,604 for a stock pair.



## Choices the row left open, fixed before any trade was computed

- z window: the 20 pair-days before the signal day (the signal day is not in its own average); sample standard deviation. A pair-day is a
day where both prices exist; a stock day missing from eod2 skips that pair's day.

- Entry is at the signal close itself. Exit is checked from the next close on: a trade that sold A exits at the first close with z at or
below 0, one that bought A at the first close with z at or above 0, else at the 10th pair-day.

- No new entry at the close where a trade ends; the next chance is the next close. This skipped 15 index signal(s) and 145 stock signal(s)
in the whole record.

- Each trade is counted in the window of the day it CLOSED, the same rule the stock book's monthly profit uses. Trades still open when the
data end are dropped: 0 index trade, 5 stock trade(s).

- The stated spread is read literally as one charge of 0.01% (index) or 0.03% (stock) of each leg's notional per round trip.
research/stock-futures-facts.md recommends 0.03% per side for stock futures, which would be 0.03% more a leg; the break-even lines below
show whether that matters.

- Spot index closes and stock cash closes stand in for the futures. Futures carry is not charged: on equal notional the long leg pays it and
the short leg earns it, so it roughly cancels.

- Dividends are not adjusted in eod2. On an ex-dividend day the cash price drops by the dividend but the future does not, so a stock leg
held over an ex-date is mis-marked by that dividend (small for most of these names, larger for VEDL).



## AMENDED AT REVIEW

One change forced by the data, decided from a price check before any trade was computed. VEDL's eod2 close falls from 773.60 on 2026-04-29
to 271.55 on 2026-04-30 (it opened at 289.50), a 65% fall in one day, while HINDALCO moved -2.7% that day. That is a corporate action (the
size of Vedanta's demerger) that eod2 does not adjust; nobody could trade through it at those prices. So HINDALCO/VEDL pair-days from
2026-04-30 on are skipped (the pair's data now end on 2026-04-29). The other one-day moves over 15% in the sixteen files (most on known
market days such as March 2020, the 2017-10-25 bank recapitalisation and 2024-06-04 election results) do not gap the way a corporate action
does, and all are kept.

Without this exclusion the book's TEST would read Rs +41,195 a month (t +1.56 on 81 months, 701 trades) instead of Rs +52,858 (t +2.21, 697
trades).



## The gate: does either cell pass?

One row is one cell in one window. Columns: trades closed in the window; average profit per trade after cost; average profit per calendar
month; and the t the gate reads (t is the average divided by its luck wobble; above 2.24 means luck alone would rarely produce it). The
index cell's t is on its trades, the book's on its monthly profit.



| cell                    | window                   |   trades |   profit per trade, Rs |   profit per month, Rs | t used by the gate   |
|:------------------------|:-------------------------|---------:|-----------------------:|-----------------------:|:---------------------|
| (1) BANKNIFTY / NIFTY   | TRAIN 2015-01 to 2019-12 |       60 |                   +615 |                   +615 | +0.23 (trades)       |
| (1) BANKNIFTY / NIFTY   | TEST 2020-01 to 2026-05  |       72 |                 -9,345 |                 -8,739 | -2.37 (trades)       |
| (2) stock book, 8 pairs | TRAIN 2010-01 to 2019-12 |     1029 |                +13,441 |               +115,261 | +5.65 (120 months)   |
| (2) stock book, 8 pairs | TEST 2020-01 to 2026-09  |      697 |                 +6,143 |                +52,858 | +2.21 (81 months)    |



What this table says: cell (1) FAILS and cell (2) FAILS. A pass needs TEST profit above zero with t above 2.24 and TRAIN profit above zero.
The index TRAIN row shows the same figure per trade and per month only because it closed 60 trades in 60 months.



## Cell 1: BANKNIFTY / NIFTY

One row is one window; the last row is the part of TEST since 2024. Columns: trades closed; how many made money; average trading days held;
average profit per trade; its t; average profit per calendar month; the worst single trade; the worst run (the largest fall of the running
total from a high to a later low).



| window                   |   trades | won            |   average days held |   profit per trade, Rs |   t (trades) |   profit per month, Rs |   worst trade, Rs |   worst run, Rs |
|:-------------------------|---------:|:---------------|--------------------:|-----------------------:|-------------:|-----------------------:|------------------:|----------------:|
| TRAIN                    |       60 | 28 of 60 (47%) |               8.800 |                   +615 |        0.230 |                   +615 |           -49,326 |        -139,059 |
| TEST                     |       72 | 31 of 72 (43%) |               8.800 |                 -9,345 |       -2.370 |                 -8,739 |          -126,445 |        -672,876 |
| since 2024 (inside TEST) |       31 | 13 of 31 (42%) |               8.500 |                 -3,685 |       -0.940 |                 -3,940 |           -60,076 |        -210,643 |



What this table says: in TEST the pair made Rs -9,345 a trade over 72 trades (t -2.37); in TRAIN Rs +615 over 60. 25 of the 72 TEST trades
ended because z came back to zero; the rest hit the 10-day limit.



One row is one calendar year, by the day each trade closed. Columns: trades; how many made money; total profit; profit per trade.



|   year | window   |   trades | won           |   profit, Rs |   profit per trade, Rs |
|-------:|:---------|---------:|:--------------|-------------:|-----------------------:|
|   2015 | TRAIN    |       10 | 7 of 10 (70%) |     +124,116 |                +12,412 |
|   2016 | TRAIN    |       13 | 6 of 13 (46%) |      +28,615 |                 +2,201 |
|   2017 | TRAIN    |       14 | 3 of 14 (21%) |      -79,085 |                 -5,649 |
|   2018 | TRAIN    |       12 | 6 of 12 (50%) |      +27,397 |                 +2,283 |
|   2019 | TRAIN    |       11 | 6 of 11 (55%) |      -64,116 |                 -5,829 |
|   2020 | TEST     |       12 | 4 of 12 (33%) |     -372,644 |                -31,054 |
|   2021 | TEST     |       10 | 5 of 10 (50%) |     -124,930 |                -12,493 |
|   2022 | TEST     |       11 | 5 of 11 (45%) |      -76,715 |                 -6,974 |
|   2023 | TEST     |        8 | 4 of 8 (50%)  |      +15,659 |                 +1,957 |
|   2024 | TEST     |       14 | 7 of 14 (50%) |      +59,587 |                 +4,256 |
|   2025 | TEST     |       14 | 6 of 14 (43%) |      -83,834 |                 -5,988 |
|   2026 | TEST     |        3 | 0 of 3 (0%)   |      -89,999 |                -30,000 |



What this table says: 3 of 5 TRAIN years and 2 of 7 TEST years made money. The best TEST year was 2024 (Rs +59,587) and the worst 2020 (Rs
-372,644). Since 2024 the total is Rs -114,246 over 31 trades.



Break-even cost: TEST would break even at a cost of -0.2447% of each leg's value per round trip, against the 0.0668% charged here (charges
0.0568% plus spread 0.01%). A negative break-even means it loses money even with no cost at all.



## Cell 2: the stock book (eight pairs together)

One row is one window; the last row is the part of TEST since 2024. Columns as in cell 1, plus t on the monthly profit (the number the gate
reads; months with no closed trade count as zero).



| window                   |   trades | won               |   average days held |   profit per trade, Rs |   t (trades) |   profit per month, Rs |   t (months) |   worst trade, Rs |   worst run, Rs |
|:-------------------------|---------:|:------------------|--------------------:|-----------------------:|-------------:|-----------------------:|-------------:|------------------:|----------------:|
| TRAIN                    |     1029 | 650 of 1029 (63%) |               7.700 |                +13,441 |        5.720 |               +115,261 |        5.650 |          -387,449 |        -990,494 |
| TEST                     |      697 | 402 of 697 (58%)  |               8.000 |                 +6,143 |        2.280 |                +52,858 |        2.210 |          -296,448 |      -2,182,704 |
| since 2024 (inside TEST) |      284 | 163 of 284 (57%)  |               8.000 |                 +5,633 |        1.590 |                +48,475 |        1.540 |          -175,602 |        -671,661 |



What this table says: in TEST the book made Rs +52,858 a month (t +2.21 on 81 months, 0 with no closed trade) and Rs +6,143 a trade over 697
trades.



One row is one pair in one window; 'since 2024' is the part of TEST from 2024-01-01 (not graded; the gate reads the book as a whole).
Columns as above, plus the break-even cost: the cost per leg per round trip, as a percent of the leg's value, at which that pair's average
trade would make exactly zero (charged here: 0.0868%).



| pair               | window     |   trades | won             |   average days held |   profit per trade, Rs |   t (trades) |   worst trade, Rs |   worst run, Rs |   break-even cost, % a leg |
|:-------------------|:-----------|---------:|:----------------|--------------------:|-----------------------:|-------------:|------------------:|----------------:|---------------------------:|
| HDFCBANK/ICICIBANK | TRAIN      |      125 | 75 of 125 (60%) |               7.800 |                +14,868 |        2.610 |          -161,806 |        -254,581 |                      0.582 |
| HDFCBANK/ICICIBANK | TEST       |       89 | 53 of 89 (60%)  |               7.700 |                +12,130 |        2.040 |          -138,377 |        -299,179 |                      0.491 |
| HDFCBANK/ICICIBANK | since 2024 |       34 | 15 of 34 (44%)  |               8.300 |                 -1,071 |       -0.150 |          -138,377 |        -299,179 |                      0.051 |
| KOTAKBANK/AXISBANK | TRAIN      |      128 | 81 of 128 (63%) |               8.000 |                +18,005 |        2.560 |          -226,785 |        -620,698 |                      0.687 |
| KOTAKBANK/AXISBANK | TEST       |       84 | 46 of 84 (55%)  |               8.000 |                 +9,502 |        0.990 |          -201,861 |        -590,024 |                      0.404 |
| KOTAKBANK/AXISBANK | since 2024 |       35 | 18 of 35 (51%)  |               7.800 |                 +9,187 |        0.680 |          -175,602 |        -556,382 |                      0.393 |
| SBIN/BANKBARODA    | TRAIN      |      120 | 75 of 120 (62%) |               7.900 |                 +7,201 |        0.940 |          -287,604 |        -813,253 |                      0.327 |
| SBIN/BANKBARODA    | TEST       |       82 | 50 of 82 (61%)  |               8.200 |                +10,414 |        1.430 |          -167,766 |        -488,494 |                      0.434 |
| SBIN/BANKBARODA    | since 2024 |       32 | 20 of 32 (62%)  |               8.000 |                 +7,085 |        0.650 |          -167,766 |        -245,708 |                      0.323 |
| TCS/INFY           | TRAIN      |      131 | 89 of 131 (68%) |               7.400 |                +17,970 |        3.380 |          -200,133 |        -371,277 |                      0.686 |
| TCS/INFY           | TEST       |       88 | 53 of 88 (60%)  |               8.000 |                   -766 |       -0.110 |          -296,448 |        -617,160 |                      0.061 |
| TCS/INFY           | since 2024 |       40 | 26 of 40 (65%)  |               8.400 |                 +5,371 |        0.810 |           -89,859 |        -194,928 |                      0.266 |
| HCLTECH/WIPRO      | TRAIN      |      136 | 97 of 136 (71%) |               7.100 |                +23,774 |        4.160 |          -209,183 |        -246,604 |                      0.879 |
| HCLTECH/WIPRO      | TEST       |       92 | 48 of 92 (52%)  |               8.000 |                 -1,213 |       -0.180 |          -216,379 |      -1,115,474 |                      0.046 |
| HCLTECH/WIPRO      | since 2024 |       36 | 19 of 36 (53%)  |               7.800 |                 -7,953 |       -0.820 |          -161,287 |        -614,297 |                     -0.178 |
| HINDALCO/VEDL      | TRAIN      |      134 | 85 of 134 (63%) |               7.600 |                +13,225 |        1.710 |          -387,449 |      -1,051,664 |                      0.528 |
| HINDALCO/VEDL      | TEST       |       82 | 50 of 82 (61%)  |               8.200 |                 +8,785 |        0.880 |          -261,528 |        -710,273 |                      0.380 |
| HINDALCO/VEDL      | since 2024 |       28 | 18 of 28 (64%)  |               8.100 |                +12,742 |        1.090 |          -165,985 |        -208,527 |                      0.511 |
| SUNPHARMA/CIPLA    | TRAIN      |      122 | 70 of 122 (57%) |               8.000 |                 +6,235 |        0.860 |          -211,666 |        -656,887 |                      0.295 |
| SUNPHARMA/CIPLA    | TEST       |       92 | 57 of 92 (62%)  |               8.000 |                +10,905 |        1.680 |          -155,717 |        -363,724 |                      0.450 |
| SUNPHARMA/CIPLA    | since 2024 |       39 | 24 of 39 (62%)  |               7.800 |                +15,903 |        1.750 |           -77,484 |        -191,991 |                      0.617 |
| MARUTI/M&M         | TRAIN      |      133 | 78 of 133 (59%) |               8.100 |                 +5,142 |        0.790 |          -197,467 |        -444,064 |                      0.258 |
| MARUTI/M&M         | TEST       |       88 | 45 of 88 (51%)  |               8.200 |                    +58 |        0.010 |          -186,654 |        -399,517 |                      0.089 |
| MARUTI/M&M         | since 2024 |       40 | 23 of 40 (57%)  |               7.900 |                 +4,558 |        0.420 |          -166,739 |        -282,157 |                      0.239 |



What this table says: the best pair in TEST was HDFCBANK/ICICIBANK (Rs +12,130 a trade) and the worst HCLTECH/WIPRO (Rs -1,213). 6 of 8
pairs made money per trade in TEST. With 50 to 150 trades a pair, single-pair t values under 2 are what luck alone often produces.



One row is one calendar year for the whole book, by the day each trade closed. Columns as in cell 1's year table.



|   year | window   |   trades | won             |   profit, Rs |   profit per trade, Rs |
|-------:|:---------|---------:|:----------------|-------------:|-----------------------:|
|   2010 | TRAIN    |      100 | 62 of 100 (62%) |   +1,353,629 |                +13,536 |
|   2011 | TRAIN    |      108 | 72 of 108 (67%) |   +1,809,563 |                +16,755 |
|   2012 | TRAIN    |      101 | 57 of 101 (56%) |     +657,407 |                 +6,509 |
|   2013 | TRAIN    |      112 | 67 of 112 (60%) |   +1,045,232 |                 +9,332 |
|   2014 | TRAIN    |       99 | 58 of 99 (59%)  |     +816,652 |                 +8,249 |
|   2015 | TRAIN    |       95 | 72 of 95 (76%)  |   +2,367,959 |                +24,926 |
|   2016 | TRAIN    |      105 | 59 of 105 (56%) |     +231,798 |                 +2,208 |
|   2017 | TRAIN    |      107 | 74 of 107 (69%) |   +2,727,096 |                +25,487 |
|   2018 | TRAIN    |      104 | 65 of 104 (62%) |   +1,306,362 |                +12,561 |
|   2019 | TRAIN    |       98 | 64 of 98 (65%)  |   +1,515,568 |                +15,465 |
|   2020 | TEST     |      107 | 75 of 107 (70%) |   +3,196,335 |                +29,872 |
|   2021 | TEST     |      112 | 68 of 112 (61%) |   +1,139,605 |                +10,175 |
|   2022 | TEST     |       99 | 48 of 99 (48%)  |     -811,026 |                 -8,192 |
|   2023 | TEST     |       95 | 48 of 95 (51%)  |     -843,060 |                 -8,874 |
|   2024 | TEST     |      113 | 71 of 113 (63%) |   +1,585,367 |                +14,030 |
|   2025 | TEST     |       99 | 52 of 99 (53%)  |       -9,982 |                   -101 |
|   2026 | TEST     |       72 | 40 of 72 (56%)  |      +24,284 |                   +337 |



What this table says: 10 of 10 TRAIN years and 4 of 7 TEST years made money. The best TEST year was 2020 (Rs +3,196,335) and the worst 2023
(Rs -843,060). Since 2024 the total is Rs +1,599,669 over 284 trades.



One row is one calendar year; each column is one pair's total profit that year in rupees (trades closed that year).



|   year |   HDFCBANK/ICICIBANK |   KOTAKBANK/AXISBANK |   SBIN/BANKBARODA |   TCS/INFY |   HCLTECH/WIPRO |   HINDALCO/VEDL |   SUNPHARMA/CIPLA |   MARUTI/M&M |
|-------:|---------------------:|---------------------:|------------------:|-----------:|----------------:|----------------:|------------------:|-------------:|
|   2010 |             +501,303 |             -150,965 |           +69,735 |    +18,695 |        +451,860 |        +273,215 |          +360,162 |     -170,374 |
|   2011 |             +160,144 |             +417,666 |          +500,133 |    -24,116 |        -130,525 |        +489,486 |          +151,082 |     +245,693 |
|   2012 |              -73,800 |              -21,599 |          +143,624 |   -112,325 |         -21,454 |        +577,120 |           +97,760 |      +68,081 |
|   2013 |             +276,926 |             -292,914 |          +118,187 |   +536,792 |        +624,474 |        -260,950 |           +12,299 |      +30,417 |
|   2014 |              -10,497 |             +165,675 |          +328,740 |   +177,746 |        +813,161 |        -507,729 |          -334,342 |     +183,898 |
|   2015 |             +401,935 |             +412,244 |          -209,040 |   +366,061 |        +514,738 |        +342,979 |          +146,811 |     +392,231 |
|   2016 |               +4,608 |             +549,102 |          -351,192 |   +300,195 |        +298,264 |         +89,956 |          -337,817 |     -321,318 |
|   2017 |             +361,692 |             +953,218 |           -22,024 |   +565,273 |        +206,531 |        +454,590 |          +207,925 |         -110 |
|   2018 |              -58,808 |             +116,064 |           +88,800 |   +289,491 |        +135,559 |        +170,063 |          +447,755 |     +117,438 |
|   2019 |             +294,961 |             +156,207 |          +197,211 |   +236,253 |        +340,615 |        +143,395 |            +9,000 |     +137,926 |
|   2020 |             +855,119 |             +601,964 |          +171,214 |     -8,101 |        +904,433 |        +438,357 |          +353,858 |     -120,510 |
|   2021 |             +159,999 |             +342,618 |          +727,846 |   -118,337 |        -192,490 |        +270,027 |          -120,271 |      +70,212 |
|   2022 |               -4,586 |             -332,957 |          -149,967 |   -111,164 |        -308,971 |        -259,046 |          +287,890 |      +67,774 |
|   2023 |             +105,420 |             -134,974 |          -121,814 |    -44,626 |        -228,254 |         -85,727 |          -138,389 |     -194,696 |
|   2024 |              -49,297 |             +831,449 |           -29,937 |    +18,367 |        +164,542 |        +146,152 |          +231,845 |     +272,245 |
|   2025 |              +57,760 |             -364,155 |          +331,981 |    +65,087 |        -298,344 |        +182,722 |          +196,493 |     -181,525 |
|   2026 |              -44,867 |             -145,742 |           -75,335 |   +131,370 |        -152,513 |         +27,914 |          +191,866 |      +91,590 |



What this table says: 6 of 8 pairs made money over all of TEST and 6 of 8 since 2024 (SUNPHARMA/CIPLA, HINDALCO/VEDL, KOTAKBANK/AXISBANK,
SBIN/BANKBARODA, TCS/INFY, MARUTI/M&M). Most pairs swing between gains and losses of several lakh from year to year.



Break-even cost: the book's TEST would break even at +0.2916% of each leg's value per round trip, against the 0.0868% charged here (charges
0.0568% plus spread 0.03%). So the cost could be 3.4 times what is charged before TEST lost money.



## Sizes on the test capital

One position = one pair at Rs 15 lakh a leg, Rs 30 lakh of notional in all. At the project's margin assumption of 13% of notional per
futures leg (mclib.MARGIN_PCT) it ties up Rs 390,000 of margin, so the test capital carries 2 positions at once.



One row is a position size on the test capital. 'Risk-managed' is the most whole positions whose worst run on record stays at or under 20% of
capital; 'all-in' is the most the margin allows.

| size         |   positions |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|------------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |           1 |             390,000 |                 -8,739 |               -807,174 |                               81 |
| all-in       |           2 |             780,000 |                -17,477 |             -1,614,347 |                              161 |

What this table says: at the risk-managed size of 1 position it makes about Rs -8,739 per month and the worst run on record would have cost
Rs 807,174; all-in at 2 positions the same run costs Rs 1,614,347, 161% of the capital. Even one position breaks the 20% limit, so the risk-
managed row is shown at one position and is not a size this capital can carry.



The stock book cannot be carried whole on the test capital. It had up to 8 pair positions open at once (Rs 3,120,000 of margin at 13%); on 1199 of
1671 (72%) TEST days more than 2 were open, so the test capital would have had to skip signals, and which ones it skipped would change the result.
The book's figures above are for the whole book at one position per pair: Rs +52,858 a month in TEST, worst run on record Rs 2,182,704 (218%
of the test capital).



## The test capital feasibility (reported, not graded)

One row is one futures leg. Columns: the lot; the value of one lot (NIFTY at its last 15:29 close in the file, 23,713.75 on 2026-05-14;
BANKNIFTY was 54,217.70); the margin one lot ties up at the project's 13%.



| leg                                                     | lot                                                         | one lot's value, Rs   | margin at 13%, Rs               |
|:--------------------------------------------------------|:------------------------------------------------------------|:----------------------|:--------------------------------|
| NIFTY future                                            | 65 units (project files: rows 76, 77)                       | 1,541,394             | 200,381                         |
| BANKNIFTY future                                        | not established from project files; Rs 15 lakh minimum used | about 1,500,000       | 195,000                         |
| stock future, as the brief states                       | about Rs 15 lakh minimum contract (see below)               | about 1,500,000       | 195,000                         |
| stock future, as research/stock-futures-facts.md states | set to Rs 5-the test capital at each review                          | median 631,260        | 82,064 (file: 133,886 at 20.4%) |



What this table says: one index pair position (a NIFTY lot against a BANKNIFTY lot) is about Rs 30 lakh of notional and Rs 395,381 of
margin, so the test capital carries 2. A stock pair at the brief's Rs 15 lakh a leg is the same, 2 positions. At the research file's median lot of
Rs 6.3 lakh a leg it would be 6 positions at 13% (Rs 1.64 lakh a pair), but only 3 at that file's own median margin (Rs 1.34 lakh a leg, Rs
2.68 lakh a pair).



- Two sources disagree on stock-futures lot size, and this report does not settle it. The brief for this run says stock futures have had a
minimum contract value of about Rs 15 lakh since late 2024 (SEBI; web-reported). The project's own research/stock-futures-facts.md (web
research of 2026-10-04, marked there as web-sourced and to be validated) says the November 2024 increase to Rs 15-20 lakh applied to index
derivatives only, that stock lots are still set so one lot is worth Rs 5-the test capital at each review (median Rs 6.3 lakh on 2026-10-03), that
stock-futures margin is about 17.7% to 20% of value rather than 13%, and that NSE gives no margin offset between two different stocks.
Validate before acting.

- Equal rupee notional cannot be met exactly with real lots: one lot of each stock is a different rupee amount, so a real pair is unequal by
up to a lot's worth unless several lots are traded on each side.

- BANKNIFTY's lot today could not be established from the project's files: the only figure, 15 units in 64_banknifty_close_dip.py, is for
2020-2024 and would make a lot worth well under the Rs 15 lakh minimum now. The table uses the minimum contract value instead.

- research/stock-futures-facts.md lists correlated index pairs among NSE's cross-margin cases, so a NIFTY/BANKNIFTY pair may get some margin
relief; not checked or counted here.



## Verdict

- Cell (1), BANKNIFTY/NIFTY: FAIL. TEST Rs -9,345 a trade, t -2.37, 72 trades; TRAIN Rs +615, 60 trades.

- Cell (2), stock book: FAIL. TEST Rs +52,858 a month, t +2.21 on 81 months (697 trades); TRAIN Rs +115,261 a month.



The stock book misses narrowly: t +2.21 against 2.24. Three choices fixed before the run could move that t a little either way: no re-entry
at an exit close (145 stock signals skipped over the whole record), dividends not adjusted in eod2, and cash closes standing in for futures.
None was changed after the result, and none is re-run here: picking the reading that passes, after seeing the result, is exactly the tuning
the registration exists to stop. The one change made (VEDL's demerger) raised the book's TEST figure; without it t is +1.56. A narrow miss
on a shrinking profit is still a miss.



### Post-mortem (three lines)

- Index pair: TEST -9,345 a trade (t -2.37); break-even cost -0.2447% a leg against 0.0668% charged, so the ratio's 2-sigma stretches did
not reliably snap back within 10 days even before cost.

- Stock book: TEST +52,858 a month (t +2.21); break-even cost +0.2916% a leg against 0.0868% charged, so there was some profit before cost,
but too little for the cost or too noisy for the t bar.

- Not tried and not to be tuned now: other windows, thresholds, pairs or hedge ratios; any of them needs its own registered row on data this
run has not spent.



## Files

83_pairs.py (this test), results/83_pairs.md (this report), results/83_trades.csv (one row per trade: cell, pair, side, entry and exit
dates, days held, z at entry and exit, why it ended, window, profit after cost in rupees at Rs 15 lakh a leg and as a percent of one leg).
Runtime: a few seconds. Run: .venv/bin/python 83_pairs.py --save
