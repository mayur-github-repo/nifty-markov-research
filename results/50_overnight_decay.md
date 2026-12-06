Does selling options at the close and buying back next morning make money on REAL prices, after cost? NO.
The at-the-money straddle loses about Rs 248 a month on the test capital at 1 lot; worst night Rs 47,020 (5% of capital), worst run Rs 228,579
(23%, over the 20% limit even at one lot).

But the loss sits in the first minute. The next morning's first trade was 4.4% above the straddle's price a minute later on ordinary
mornings, 7.9% after weekends and 14.0% on expiry mornings. Taking that off every test night's buyback, entered at the 15:29 last trade,
leaves about Rs +922 a lot a night (t about 6.7 once the richness's own uncertainty is counted). That is a rough carry-over from one year of
minute prices, not evidence: FAIL on the registered rule, and a 09:16 buyback is the lead for the next row.

# Step 50 - sell options at the close, buy back next morning, on real NSE prices, after cost

What was tested. At each day's close, sell a NIFTY straddle (one call and one put at the same strike, so you collect both premiums and lose
if the index moves far either way) at the money (the strike nearest the index), and buy it back at the next morning's first trade. Prices
are NSE's bhavcopy (its official end-of-day file of every contract's real trades), 1,869 nights since February 2019. One lot here is 65
units.

What happened. After the discount broker's charges and the bid-ask spread on each leg each way (row 62's measured Rs 0.10 a unit at the close; the
09:15 first trade keeps a cautious Rs 0.50), the straddle made Rs -12 a lot a night on the test half (2024 on, 674 nights) at a t-stat of
-0.11 (the average over its luck-wobble; above 2 is rarely luck), and Rs -124 on the train half (t -2.14). His rule made Rs -501 a night,
the opposite leg Rs +473. Sold by day instead, open to close, the straddle made Rs +743 (t 4.06).

What it means. On the 94 ordinary test nights when the index opened within 0.1% of its 15:29 level, the straddle's first trade next morning
was a median 0.9% above its 15:29 price. On the 20 of them in the workbook it was 3.9% below by 09:16 and 2.3% below by 09:30. So the decay
he saw is real, but it shows after the first minute, not in the opening tick. The first trade is rich: 5.4% above the price a minute later,
on 187 non-expiry mornings.

## The rule, frozen in this file's header before the run

```
ROADMAP ROW 50, AS REGISTERED 2026-10-01 BEFORE ITS DATA WAS READ (printed in the report as written)
| 50 | SELL OPTIONS AT THE CLOSE, BUY BACK NEXT MORNING (the user's own observation, 2026-10-01: a profitable call
lost five times as much overnight with the index unchanged) | at day t's close sell the at-the-money straddle, the
call alone and the put alone, strike nearest the 15:29 minute close (the official 30-minute average only where no
minute data exists, flagged); buy back at t+1's traded OPEN, which is conservative for a seller because the open can
be rich. HIS RULE: if the last hour rose (15:29 vs 14:29), sell the call; if it fell, sell the put; CONTROL: the
opposite. Nights kept separate: ordinary, weekend and holiday (more than one calendar day), and the night into expiry
day. Contrast arm: the same straddle sold at t's open and bought at t's close, to test the literature's claim that
option sellers earn overnight, not intraday | NSE F&O bhavcopy for every trading day since Feb 2019 (one fetcher
only; pre-expiry days fetched first), traded contracts only; 1-minute index for the strike and the last-hour rule to
2026-05-15; the 242-day one-minute option workbook for buybacks at 09:16, 09:20 and 09:30 and to measure how rich the
open is on ordinary days | TRAIN Feb 2019 to 2023, TEST 2024 on | The discount broker charges from costs.py plus a Rs 0.50 per
leg per side half-spread | TEST profit per night after cost above zero with t above 2 for the unconditional straddle
bought back at the open, OR his rule beating its control by more than 2 luck-wobbles; AND the worst night at the
risk-managed size no worse than 20% of the test capital | not run | PROPOSED |

THE RULE (expands row 50; written before any panel data was read; this block is printed in the report as written)
    panel      every NSE trading day from 2019-02-01 to the latest published day: the days of data/NIFTY 50_day.csv,
               then those of data/NIFTY 50_yahoo_daily.csv after it ends. NSE F&O bhavcopy for each, fetched with
               file 45's own functions (url_for, download, parse: legacy file before 2024-01-02, UDiFF from
               2024-01-02, browser User-Agent, a visit to www.nseindia.com for cookies, 1.5 to 3 seconds between days,
               up to three retries with longer pauses). Kept: NIFTY index options expiring 0 to 30 calendar days after
               the trade date, strike within 8% of that day's NIFTY close, traded or not, with the columns of the
               existing chain files. Stored as data/options/nifty_daily_panel.csv.gz (pyarrow is not installed). Raw
               zips deleted. Order: first every trading day before a weekly expiry (file 36's weekly calendar,
               corrected by the expiry dates NSE itself printed in the row 45 and 48 extracts), then the other days,
               test half first. The marker data/options/_panel_preexpiry_done is written when the pre-expiry days are
               on disk.
    nights     every pair of consecutive panel days (t, t+1). Three types, never pooled in a table without a row
               for each: INTO EXPIRY (the contract sold expires on t+1, whatever the calendar gap); WEEKEND/HOLIDAY
               (more than one calendar day from t to t+1, not into expiry); ORDINARY (the rest; a night that starts
               ON an expiry day sells next week's contract and is ordinary or weekend). A night touching a short
               special session (a day whose one-minute data, the minute file or the workbook where the file has
               ended, has fewer than 300 bars or no 15:29 bar: Muhurat and Saturday test sessions) is dropped and
               counted; the nights either side of it are both lost, never joined into one longer night. Nights
               entered before NIFTY weekly options began (2019-02-11) are dropped and counted.
    contract   the nearest weekly NIFTY expiry listed on day t that is not day t itself.
    strike     K0 = the strike of that expiry listed on day t nearest the index's 15:29 one-minute close: from
               data/NIFTY 50_minute.csv where it has a 15:29 bar (to 2026-05-14), else the Spot_1min sheet of
               data/options/nifty_1y_1min.xlsx (to 2026-06-30), else NSE's official close (the underlying price
               printed in the UDiFF file), flagged. Ties go to the lower strike.
    THE TRAP   NSE prints a theoretical price for untraded strikes. A leg qualifies only if it traded on BOTH days
               (contracts > 0 on t and on t+1) and shows a close above 0 on t and an open above 0 on t+1. A strike
               qualifies only if BOTH its call and its put qualify. ONE strike per night serves all three arms (the
               straddle, the call alone, the put alone), so his rule and its control are the two legs of the same
               straddle: K0 if it qualifies, else the nearest qualifying strike within 100 points of K0 (ties to the
               strike nearer the index), recorded; else the night is dropped for every arm and counted.
    entry      SELL at day t's bhavcopy CLOSE of that contract.
    exit       PRIMARY: buy back the SAME contract (expiry, strike, type) at day t+1's bhavcopy OPEN.
               SECONDARY, never the grade: (1) day t+1's bhavcopy CLOSE; (2) on nights where the workbook holds the
               same contract (strike and expiry) on day t+1, the close of its 09:16, 09:20 and 09:30 one-minute bars,
               compared with the open exit on exactly those nights.
    last hour  UP if the 15:29 one-minute close is above the 14:29 close, DOWN if below; a tie, or no minute data,
               gives no signal and the night is left out of the rule and counted.
    HIS RULE   UP: sell the call; DOWN: sell the put. CONTROL: the other leg on the same nights. Both are graded only
               on nights where the call arm and the put arm are both priced. The edge is his rule minus the control,
               night by night; its t-stat is the number of luck-wobbles.
    CONTRAST   the intraday version: sell the straddle at day t's bhavcopy OPEN and buy it back at day t's bhavcopy
               CLOSE, same expiry rule, strike nearest the index's 09:15 one-minute open (the official open where no
               minute data exists), both legs traded on day t with open and close above 0, same 100-point fallback.
               Graded on the same days and with the same cost as the overnight straddle, split the same way.
    richness   on every workbook day, the at-the-money straddle's 09:15 first print (the 09:15 bar's open, call plus
               put, the workbook's own strike) against its 09:16, 09:20 and 09:30 bar closes, as a percent of the
               first print, for ORDINARY (non-expiry) days and for expiry days separately.
    unit       one lot = LOT_UNITS units, the current NIFTY lot size verified in the report (the project's 75 if it
               cannot be verified); every rupee figure is for that many units on every date, so years compare.
    cost       costs.option_round_trip(premium in x units, premium out x units, legs) at the discount broker on the real
               premiums, PLUS an ASSUMED half-spread per unit per leg per side: Rs 0.50 (primary, graded) and Rs 0.25
               (secondary). Both sides are trades here, so the primary spread is 2 sides x 0.50 x units per leg. One
               cost basis per table; after cost only.
    split      TRAIN = nights entered 2019-02-01 to 2023-12-31; TEST = nights entered 2024-01-01 on. TEST decides.
    PASS       (a) TEST profit per night after cost (primary spread) above zero with t above 2 (t on rupees per lot
               per night) for the unconditional straddle bought back at the open, all night types together; OR
               (b) his rule beating its control on TEST by more than 2 luck-wobbles (t of the nightly difference
               above 2); AND (c) the worst single night on the whole record, at the risk-managed size, no worse than
               20% of the test capital, for the arm that passes (a) or (b). The first line of the report is about the
               unconditional straddle bought back at the open; if only (b) passes, it is about his rule instead, sized
               on the single-option margin. If (b) passes but his rule's own TEST profit after cost is not above zero,
               the report says he beats the control without making money, and the first-line answer is NO.
    sizing     the test capital. Margin: the NRML (overnight) margin verified in the report; if it cannot be verified, 13%
               of notional (0.13 x index x units) for the straddle and for a single short option. Risk-managed = the
               most lots whose worst losing run on the whole record stays at or under 20% of capital; all-in = the
               most lots the margin allows. Worst single night in rupees and percent of capital at both sizes; the
               ten worst nights with their dates and what the index did.

KNOWN LIMITS, stated up front
    A bhavcopy close is NSE's closing price, not a fill, and the file carries no bid-ask; this file measures how far
    the close sits from the 15:29 one-minute bar on every day the two sources share. A bhavcopy open is the first
    trade of the day, which on expiry mornings has been rich (file 48); for a buyer at the open that is the
    conservative side. The 15:29 strike comes from a one-minute close, so a few nights will pick the neighbour of the
    strike a trader watching the screen at 15:29:59 would pick. The Rs 0.50 half-spread is an assumption, and a
    short option's loss has no ceiling.

ADDED AFTER THE DATA CHECK, never the grade
    The one-minute workbook showed that NSE's closing price of an option is the volume-weighted average of its last
    30 minutes, not the 15:29 price. So three checks were added before the test half's results were read: the test
    half entered at NSE's last traded price (UDiFF LastPric, the 15:29 trade); NSE's open against the 09:15 first
    trade on every workbook morning; and the day contrast sold at the 09:16, 09:20 and 09:30 closes instead of the
    first trade. None changes the grade.
    Two more were added AFTER the test half's results were seen, and are labelled rough wherever they appear: the
    file-48-style carry-over of the first-minute richness onto every test night (the headline's second paragraph),
    and the note on freak first prints under the ten worst nights.

ADDED ON REQUEST 2026-10-01, never part of the grade
    While each bhavcopy is parsed, the distinct single-stock futures symbols of that day (legacy FUTSTK, UDiFF STF)
    are appended to data/options/fo_stock_symbols_by_date.csv for a separate survivorship-free stock screen. Days
    fetched before the request (the first 282) have no rows there; no file was fetched again for it.
```

## The daily option panel: what was fetched from NSE

Source: NSE's F&O bhavcopy, fetched with file 45's code on 2026-10-01: the legacy file before 2024-01-02 and the UDiFF file from then, at
these two addresses.

- https://nsearchives.nseindia.com/content/historical/DERIVATIVES/{Y}/{MON}/fo{DD}{MON}{Y}bhav.csv.zip
- https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{YMD}_F_0000.csv.zip

Kept: data/options/nifty_daily_panel.csv.gz, 998,834 contract rows on 1,898 of the 1,899 trading days from 2019-02-01 to 2026-09-30 (18.5
MB): every NIFTY option expiring within 30 days, strikes within 8% of the close, with its open interest (contracts still open at the day's
end). 69% of rows traded that day; the rest carry NSE's theoretical price and are never used.

The fetch log: 1,898 days read in 1,902 requests between 2026-10-01 01:36:19 and 2026-10-01 03:00:54 (IST), 2 needing a retry; 1 not on disk
after every retry: 2021-03-30 (HTTP 404; jugaad BadZipFile). The marker _panel_preexpiry_done reads: 402 pre-expiry days on disk in
data/options/nifty_daily_panel.csv.gz (of 402 scheduled, 2019-02-13 to 2026-09-28), written 2026-10-01 01:53:33 IST by
50_overnight_decay.py.

## Which nights were priced

One row is one outcome for a night (a pair of back-to-back trading days); the columns split the nights by type. A night is priced only if
one strike's call and put both traded on both days.

| outcome                                                  |   ordinary |   weekend or holiday |   into expiry |   all nights |
|:---------------------------------------------------------|-----------:|---------------------:|--------------:|-------------:|
| priced at the strike nearest 15:29                       |       1049 |                  419 |           397 |         1865 |
| priced at a nearby traded strike                         |          2 |                    1 |             1 |            4 |
| dropped: no strike within 100 points traded on both days |          0 |                    1 |             0 |            1 |
| dropped: touches a short special session                 |          9 |                   10 |             1 |           20 |
| dropped: NSE's file for a day is not on disk             |          1 |                    1 |             0 |            2 |
| dropped: before NIFTY weekly options began               |          4 |                    2 |             0 |            6 |
| all nights in the calendar                               |       1065 |                  434 |           399 |         1898 |

What this table says: 1869 of 1898 (98%) nights carry real traded prices on both days, 4 of them at a strike next to the 15:29 one. The
strike came from the minute file on 1774 nights, the workbook on 33, and NSE's official close (flagged) on 62; 1 night matched a contract
NSE re-dated for a holiday.

The two minute sources agree: on the 210 days both hold, the 15:29 close is identical on 210; the workbook's index sheet runs to 2026-07-02,
two days past the date in the rule. The short special sessions dropped are the Muhurat evenings, two Saturday test sessions and the
2021-02-24 outage day.

Two regime notes. The 62 priced nights after 2026-07-02 have no minute data, so no last-hour signal; 41 of them start on or after
2026-08-03, when F&O began closing at 15:40 and NSE's close became the 15:10-15:40 average. The one-minute checks below use 2025-26 days
only; the 2019-2023 files are assumed to follow the same rules.

## What the research and the exchange say (web sources, validate before quoting)

Muravyev and Ni (Journal of Financial Economics, 2020). On US data for 2004-2013, a long S&P 500 index option hedged against small index
moves lost about 1% of its value per night and gained about 0.3% per day, so the seller earns at night and gives some back by day. Their
reading: option prices treat volatility as spread evenly over the calendar, while the index moves far more in trading hours. Selling
overnight paid only at fast traders' costs.

Source: Web - https://econpapers.repec.org/RePEc:eee:jfinec:v:136:y:2020:i:1:p:219-238 (abstract)
Source: Web - https://www.dmurav.com/MuravyevNi_WhyDoOptionReturnsChangeSign_IA.pdf (internet appendix)

Bhat, Pandey and Rao (Journal of Futures Markets 2024, 44(8), 1320-1337). 'The asymmetry in day and night option returns', on NIFTY options:
short option positions earned positive, significant returns overnight and negative ones intraday, so the variance premium is mainly a reward
for overnight risk. Only the abstract was read, so their sizes are UNVERIFIED; a blog summary says the close-to-open sale paid before costs,
not after (UNVERIFIED).

Source: Web - https://ideas.repec.org/a/wly/jfutmk/v44y2024i8p1320-1337.html (abstract)
Source: Web - https://harbourfronts.com/volatility-risk-premium-reward-bearing-overnight-risk/ (blog summary)

NSE's closing price. NSE's own wording, seen only in search-result snippets, says a contract's close is the weighted average price of its
last half hour of trades, its last trade if it traded earlier but not then, and a theoretical price if it never traded. From 3 August 2026
F&O trades to 15:40 and that window is 15:10-15:40.

Source: Web - https://anandrathi.com/blog/nse-extends-trading-hours (the 15:40 change)

Lot size. 65 units, since the January 2026 contracts (NSE circular NSE/FAOP/70616 of 3 October 2025), and 65 in the exchange's 18 September
2026 margin file. It was 75, 50, 25, then 75 again between 2015 and 2025. Every rupee figure here is for 65 units on every date; rows 45 and
48 used 75, so multiply theirs by 65/75 to compare.

Source: Web - the broker's published charges page (circular NSE/FAOP/70616)
Source: Web - https://www.angelone.in/news/market-updates/nse-revises-lot-sizes-for-index-derivatives-from-december-2025-nifty-lot-size-to-reduce-to-65
Source: Web - https://www.marketcalls.in/python/python-tutorial-on-span-margin-calculator-using-marginism.html (18-Sep-2026 margin file)

Margin (the deposit a broker blocks to carry a short option overnight): on 18 September 2026, with NIFTY at 23,346 and a lot of 65, the
exchange's SPAN-plus-exposure margin was Rs 1,97,612 for a short at-the-money weekly straddle (13.0% of the contract value) and Rs 1,66,935
for one short at-the-money call (11.0%), computed from NSE Clearing's file; a broker's NRML screen can ask more. Used: 13% and 11%. On
expiry day an extra 2% per short leg applies.

Source: Web - https://www.marketcalls.in/python/python-tutorial-on-span-margin-calculator-using-marginism.html
Source: Web - https://zerodha.com/z-connect/business-updates/sebis-new-rules-for-index-derivatives-heres-whats-changing (expiry-day margin)

## What NSE's closing price for an option really is

One row is one kind of day in the one-minute workbook's year; every contract both sources hold that traded that day is compared. Each pair
of columns sets NSE's close against one price from the minute bars: the 15:29 close, or the volume-weighted average of the 15:00-15:29 bars.
'Within 1%' is the share of contract-days that agree to 1%.

| kind of day                                |   contract-days | 15:29 close: within 1%   |   15:29 close: median gap, Rs | 15:00-15:29 average: within 1%   |   15:00-15:29 average: median gap, Rs | NSE's last trade equals the 15:29 close   |
|:-------------------------------------------|----------------:|:-------------------------|------------------------------:|:---------------------------------|--------------------------------------:|:------------------------------------------|
| a day before an ordinary night             |             225 | 16%                      |                          5    | 100%                             |                                  0.13 | 98%                                       |
| a day before a weekend or holiday          |             134 | 13%                      |                          5.73 | 100%                             |                                  0.14 | 93%                                       |
| the day before expiry                      |             144 | 8%                       |                          4.22 | 100%                             |                                  0.11 | 98%                                       |
| expiry day, the contract expiring that day |             146 | 4%                       |                          1.9  | 46%                              |                                  0.08 | 99%                                       |
| every day                                  |             649 | 11%                      |                          4.25 | 88%                              |                                  0.12 | 97%                                       |

What this table says: NSE's closing price of an option is the volume-weighted average of its last 30 minutes, not the last trade. Away from
expiry day it sits within 1% of that average on 100% of 503 contract-days but a median Rs 4.95 a unit from the 15:29 close. NSE's separate
last-traded price is the 15:29 close. On expiry day the option is worth a few rupees by then, so 1% is a few paise.

Why it matters here. On the 673 test nights the straddle's closing average sat Rs 3.36 a unit above its 15:29 last trade, about Rs 218 a lot
a night in the seller's favour. After an up last hour the call's average was Rs 1.84 below its last trade and the put's Rs 5.37 above; after
a down hour the put's Rs 0.33 above and the call's Rs 3.13 above.

So the registered entry is a price a seller gets only by selling in slices from 15:00, before the 15:29 strike and the last-hour signal are
known. The test half is therefore also shown entered at NSE's last traded price, below.

## The money, one lot, after cost: selling at the close and buying back at the next open

One row is one way of selling, on one half of the record. Every figure is after the exact the discount broker charge on that night's real premiums
plus the measured half-spread on each leg each way (about Rs 77 a night for the straddle, Rs 39 for one leg; most of it is the 09:15
buyback's Rs 0.50 a unit). The last row of each half is the contrast: the same straddle sold at the day's open and bought back at its close.
Test nights: 383 ordinary, 147 weekend or holiday, 144 into expiry; train: 668 ordinary, 273 weekend or holiday, 254 into expiry.

| arm                                                                              |   nights |   profit per night, Rs |   t-stat | nights that made money   | ordinary: Rs a night (t)   | weekend or holiday: Rs a night (t)   | into expiry: Rs a night (t)   |
|:---------------------------------------------------------------------------------|---------:|-----------------------:|---------:|:-------------------------|:---------------------------|:-------------------------------------|:------------------------------|
| TEST 2024 on: straddle                                                           |      674 |                    -12 |    -0.11 | 368 of 674 (55%)         | -126 (t -1.34)             | -92 (t -0.35)                        | +372 (t 1.02)                 |
| TEST 2024 on: call alone                                                         |      674 |                   -126 |    -0.9  | 319 of 674 (47%)         | -125 (t -0.90)             | -360 (t -1.10)                       | +109 (t 0.26)                 |
| TEST 2024 on: put alone                                                          |      674 |                   +114 |     0.86 | 364 of 674 (54%)         | -1 (t -0.01)               | +268 (t 0.64)                        | +262 (t 1.05)                 |
| TEST 2024 on: straddle sold at the open, bought at the close (day, not night)    |      674 |                   +743 |     4.06 | 458 of 674 (68%)         | +614 (t 2.28)              | +643 (t 1.91)                        | +1,188 (t 3.70)               |
| TRAIN 2019-2023: straddle                                                        |     1195 |                   -124 |    -2.14 | 604 of 1195 (51%)        | -202 (t -2.54)             | +49 (t 0.42)                         | -102 (t -0.84)                |
| TRAIN 2019-2023: call alone                                                      |     1195 |                   -269 |    -3.97 | 463 of 1195 (39%)        | -381 (t -4.49)             | -101 (t -0.59)                       | -156 (t -1.18)                |
| TRAIN 2019-2023: put alone                                                       |     1195 |                   +146 |     1.75 | 726 of 1195 (61%)        | +179 (t 1.64)              | +150 (t 0.83)                        | +54 (t 0.30)                  |
| TRAIN 2019-2023: straddle sold at the open, bought at the close (day, not night) |     1195 |                   +396 |     4.13 | 783 of 1195 (66%)        | +355 (t 2.80)              | +383 (t 1.86)                        | +518 (t 2.47)                 |

What this table says: sold at the close and bought back at the open, the straddle made Rs -12 a night on test (t -0.11) and Rs -124 on train
(t -2.14); across all 1,869 nights Rs -83 (t -1.53). Sold during the day instead it made Rs +743 on test (t 4.06).

A sensitivity, never the grade: held to the next day's closing average instead of the open, the test straddle makes Rs +481 a night (t
2.10).

## His rule against its control

One row is his rule, the opposite choice on the very same nights, or the difference between them, night by night. Only nights with a last-
hour signal count: one-minute data to 2026-07-02, and a 15:29 close different from the 14:29 one. Test nights: 346 ordinary, 135 weekend or
holiday, 131 into expiry; train: 668 ordinary, 272 weekend or holiday, 254 into expiry.

| arm                                                               |   nights |   profit per night, Rs |   t-stat | nights that made money (last row: nights the rule won)   | ordinary: Rs a night (t)   | weekend or holiday: Rs a night (t)   | into expiry: Rs a night (t)   |
|:------------------------------------------------------------------|---------:|-----------------------:|---------:|:---------------------------------------------------------|:---------------------------|:-------------------------------------|:------------------------------|
| TEST 2024 on: his rule (up hour: sell the call; down: the put)    |      612 |                   -501 |    -3.23 | 273 of 612 (45%)                                         | -482 (t -3.10)             | -758 (t -2.13)                       | -288 (t -0.61)                |
| TEST 2024 on: control (up hour: sell the put; down: the call)     |      612 |                   +473 |     3.49 | 345 of 612 (56%)                                         | +366 (t 2.74)              | +647 (t 1.45)                        | +576 (t 2.25)                 |
| TEST 2024 on: his rule minus control                              |      612 |                   -974 |    -3.68 | 263 of 612 (43%)                                         | -848 (t -3.12)             | -1,405 (t -1.86)                     | -865 (t -1.33)                |
| TRAIN 2019-2023: his rule (up hour: sell the call; down: the put) |     1194 |                   -271 |    -3.55 | 547 of 1194 (46%)                                        | -308 (t -3.11)             | -324 (t -1.91)                       | -117 (t -0.70)                |
| TRAIN 2019-2023: control (up hour: sell the put; down: the call)  |     1194 |                   +147 |     1.95 | 641 of 1194 (54%)                                        | +106 (t 1.09)              | +371 (t 2.04)                        | +15 (t 0.10)                  |
| TRAIN 2019-2023: his rule minus control                           |     1194 |                   -418 |    -2.97 | 544 of 1194 (46%)                                        | -414 (t -2.31)             | -696 (t -2.09)                       | -131 (t -0.44)                |

What this table says: on test his rule made Rs -501 a night and the control Rs +473, a gap of Rs -974 at -3.68 luck-wobbles; on train the
gap was Rs -418 at -2.97. The last hour was up on 309 of 612 (50%) test nights.

## A check on the entry price: NSE's last trade at 15:29 instead of its closing average (test half)

One row is one way of selling on the test half, entered at the last trade NSE printed for that contract (its 15:29 price) instead of the
30-minute closing average; the buyback is still the next open, with the same cost. This is a sensitivity, never the grade; 673 of 674 test
nights carry a last trade on both legs.

| arm                    |   nights |   profit per night, Rs |   t-stat | nights that made money   | ordinary: Rs a night (t)   | weekend or holiday: Rs a night (t)   | into expiry: Rs a night (t)   |
|:-----------------------|---------:|-----------------------:|---------:|:-------------------------|:---------------------------|:-------------------------------------|:------------------------------|
| straddle               |      673 |                   -231 |    -2.1  | 324 of 673 (48%)         | -258 (t -2.92)             | -418 (t -1.55)                       | +33 (t 0.09)                  |
| call alone             |      673 |                   -174 |    -1.26 | 286 of 673 (42%)         | -119 (t -0.89)             | -420 (t -1.31)                       | -67 (t -0.16)                 |
| put alone              |      673 |                    -57 |    -0.44 | 328 of 673 (49%)         | -138 (t -1.05)             | +2 (t 0.00)                          | +100 (t 0.39)                 |
| his rule               |      611 |                   -451 |    -2.92 | 256 of 611 (42%)         | -374 (t -2.47)             | -717 (t -2.03)                       | -378 (t -0.79)                |
| control                |      611 |                   +195 |     1.47 | 298 of 611 (49%)         | +118 (t 0.93)              | +274 (t 0.63)                        | +315 (t 1.21)                 |
| his rule minus control |      611 |                   -645 |    -2.47 | 285 of 611 (47%)         | -492 (t -1.87)             | -991 (t -1.34)                       | -693 (t -1.05)                |

What this table says: entered at the 15:29 last trade the test straddle makes Rs -231 a night (t -2.10) against Rs -12 at the closing
average, and his rule trails the control by Rs 645 (t -2.47) against Rs 974 (t -3.68) at the closing average.

## When to buy back: the first trade against the first minutes (one-minute workbook)

One row is one kind of morning in the workbook's year, at the workbook's at-the-money strike: how far the straddle's first trade at 09:15
sat above its price at the end of the 09:16, 09:20 and 09:30 minutes, as a percent of that first trade. Plus means the first trade was rich,
so a buyer does better by waiting.

| kind of morning            |   mornings |   first trade, Rs a lot | first trade above 09:16, %   | first trade above 09:20, %   | first trade above 09:30, %   | mornings the first trade was above 09:16   | NSE's open equals the 09:15 first trade (contract-days)   |
|:---------------------------|-----------:|------------------------:|:-----------------------------|:-----------------------------|:-----------------------------|:-------------------------------------------|:----------------------------------------------------------|
| after an ordinary night    |        131 |                  19,464 | +4.4 (t 7.5)                 | +4.1 (t 6.9)                 | +3.8 (t 5.5)                 | 100 of 131 (76%)                           | 349 of 351 (99%)                                          |
| after a weekend or holiday |         56 |                  16,830 | +7.9 (t 6.4)                 | +8.0 (t 6.1)                 | +8.3 (t 5.7)                 | 48 of 56 (86%)                             | 152 of 152 (100%)                                         |
| expiry day                 |         53 |                  10,194 | +14.0 (t 6.4)                | +13.0 (t 5.5)                | +13.5 (t 5.1)                | 43 of 53 (81%)                             | 146 of 146 (100%)                                         |

What this table says: on the 187 non-expiry mornings the first trade sat +5.4% above the 09:16 price and +5.2% above 09:30; on the 53 expiry
mornings +14.0% above 09:16 (the richness file 48 found).

One row is one buyback time for the overnight straddle, on the nights where the workbook holds the very contract sold (same strike and
expiry) on the next morning; every row uses the same nights, entry and cost. Those are mostly nights the index did not gap far, so compare
the rows with each other, not with the tables above.

| buy back                                             |   nights |   profit per night, Rs |   t-stat | nights that made money   | ordinary: Rs a night (t)   | weekend or holiday: Rs a night (t)   | into expiry: Rs a night (t)   |
|:-----------------------------------------------------|---------:|-----------------------:|---------:|:-------------------------|:---------------------------|:-------------------------------------|:------------------------------|
| at the first trade (NSE's open, the registered exit) |       62 |                   +237 |     1.89 | 32 of 62 (52%)           | -118 (t -0.91)             | +498 (t 1.84)                        | +1,049 (t 3.42)               |
| at the 09:16 close                                   |       62 |                 +1,230 |     5.85 | 57 of 62 (92%)           | +613 (t 3.94)              | +2,787 (t 3.85)                      | +1,444 (t 6.47)               |
| at the 09:20 close                                   |       62 |                 +1,268 |     5.48 | 52 of 62 (84%)           | +597 (t 3.41)              | +2,902 (t 3.65)                      | +1,568 (t 5.66)               |
| at the 09:30 close                                   |       62 |                 +1,228 |     5.28 | 50 of 62 (81%)           | +562 (t 2.91)              | +2,883 (t 3.93)                      | +1,490 (t 4.01)               |
| at the next day's closing average                    |       62 |                   +908 |     2.2  | 41 of 62 (66%)           | +861 (t 2.33)              | +1,569 (t 1.52)                      | +335 (t 0.23)                 |

What this table says: on these 62 nights (2025-07-07 to 2026-06-29) buying back at the open made Rs +237 a night, at 09:16 Rs +1,230, at
09:20 Rs +1,268 and at 09:30 Rs +1,228; the best of the four was 09:20.

The same first-trade effect flatters the day contrast, which SELLS at the open. On the 102 workbook days whose day straddle the workbook
holds, it made Rs +904 sold at the first trade, Rs -30 sold at the 09:16 close and Rs +18 at 09:30 (t 2.86, -0.11 and 0.07).

## What this is worth on the test capital

One row is a position size. Margin is the verified 13% of the contract value for the straddle and 11% for one option, about Rs 203,567 and
Rs 172,249 a lot at test-period index levels. Risk-managed is the most lots whose worst losing run since 2019 stays at or under 20% of
capital; all-in is the most the margin allows. Profit is the test-half monthly average; each size trades every night type.

| size                   |   lots |   margin needed, Rs |   profit per month, Rs |   worst single night, Rs |   worst single night, % of capital |   worst losing run, Rs |   worst losing run, % of capital |
|:-----------------------|-------:|--------------------:|-----------------------:|-------------------------:|-----------------------------------:|-----------------------:|---------------------------------:|
| straddle, risk-managed |      1 |             203,567 |                   -248 |                  -47,020 |                                4.7 |               -228,579 |                               23 |
| straddle, all-in       |      4 |             814,269 |                   -993 |                 -188,078 |                               18.8 |               -914,316 |                               91 |
| his rule, risk-managed |      1 |             172,249 |                 -9,898 |                  -53,530 |                                5.4 |               -660,284 |                               66 |
| his rule, all-in       |      5 |             861,246 |                -49,490 |                 -267,649 |                               26.8 |             -3,301,421 |                              330 |

What this table says: at 1 lot the straddle's worst single night on record costs 4.7% of capital and its worst run 23%. A losing run is a
drawdown: the largest fall from a high point of the running total to a later low. Even one lot breaks the 20% limit, so the risk-managed row
is shown at one lot.

## The ten worst nights for the straddle

One row is one of the ten worst nights on record for one lot of the straddle: the index at 15:29, where it opened next morning, the strike
sold, the premium collected, what buying back at the open cost, and the loss after cost.

| night                    | type               |   index at 15:29 |   index at the next open |   overnight move, % |   strike sold |   premium collected, Rs |   paid to buy back, Rs |   loss after cost, Rs |   at 1 lot, % of capital |
|:-------------------------|:-------------------|-----------------:|-------------------------:|--------------------:|--------------:|------------------------:|-----------------------:|----------------------:|-------------------------:|
| 2026-02-02 to 2026-02-03 | into expiry        |           25,080 |                   26,308 |                4.9  |        25,100 |                  12,256 |                 59,150 |               -47,020 |                      4.7 |
| 2025-04-04 to 2025-04-07 | weekend or holiday |           22,912 |                   21,758 |               -5.04 |        22,900 |                  15,561 |                 48,620 |               -33,189 |                      3.3 |
| 2021-10-04 to 2021-10-05 | ordinary           |           17,700 |                   17,661 |               -0.22 |        17,700 |                  12,561 |                 39,042 |               -26,601 |                      2.7 |
| 2022-02-23 to 2022-02-24 | into expiry        |           17,055 |                   16,549 |               -2.97 |        17,050 |                  10,744 |                 24,817 |               -14,179 |                      1.4 |
| 2021-09-23 to 2021-09-24 | ordinary           |           17,826 |                   17,897 |                0.4  |        17,850 |                  17,540 |                 30,856 |               -13,441 |                      1.3 |
| 2024-05-30 to 2024-05-31 | ordinary           |           22,557 |                   22,568 |                0.05 |        22,550 |                  55,932 |                 68,705 |               -12,990 |                      1.3 |
| 2021-11-29 to 2021-11-30 | ordinary           |           17,040 |                   17,051 |                0.07 |        17,050 |                  17,946 |                 30,784 |               -12,964 |                      1.3 |
| 2020-03-12 to 2020-03-13 | ordinary           |            9,631 |                    9,108 |               -5.43 |         9,600 |                  41,821 |                 54,535 |               -12,897 |                      1.3 |
| 2026-04-07 to 2026-04-08 | ordinary           |           23,130 |                   23,855 |                3.14 |        23,150 |                  43,582 |                 55,601 |               -12,206 |                      1.2 |
| 2021-03-03 to 2021-03-04 | into expiry        |           15,240 |                   15,027 |               -1.4  |        15,250 |                   7,904 |                 19,890 |               -12,085 |                      1.2 |

What this table says: the worst night lost 3.8 times the premium collected; 4 of the ten were weekend, holiday or into-expiry nights, and
the index moved a median 2.2% overnight on them.

4 of the ten came with the index almost flat, when a leg's first trade printed far above its value: on 2021-10-05 the 17,700 put first
traded at Rs 512.00 and closed that day at Rs 32.55. A buyer at 09:15:00 can be filled at such a print.

## Verdict

FAIL. Row 50 needs, on its test half, either the straddle bought back at the open to make a profit after cost with t above 2, or his rule to
beat its control by more than 2 luck-wobbles, and the worst night at the risk-managed size no worse than 20% of capital. It fails: the test
straddle makes Rs -12 a night at t -0.11, not a profit with t above 2; and his rule trails its control by 3.68 luck-wobbles, instead of
beating it by more than 2.

The registered entry flatters the seller. NSE's closing price is a 30-minute average; entered at the 15:29 last trade instead, the test
straddle makes Rs -231 a night (t -2.10) rather than Rs -12, and the control's Rs +473 shrinks to Rs +195 (t 1.47).

The lead, not a pass: on the 62 workbook nights, buying back at the 09:16 close instead of the first trade added Rs +993 a night (t 4.84 on
the difference). It rests on one year, on nights the index did not gap far, and on minute closes rather than fills; the richness was
measured at each morning's at-the-money strike, while after a gap the strike sold the evening before is off the money. It needs its own pre-
registered row.

Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been measured.

What no table here prices: the real bid-ask inside the 09:15 minute, which no quote has measured (it is charged a cautious Rs 0.50 a unit),
and the tail. A short option's loss has no ceiling, and one gap night can undo months of small gains.

## The three things to take away

1. FAIL. Sold at the close and bought back at the next morning's first trade, the at-the-money straddle made Rs -12 a lot a night on the
test half (t -0.11) and Rs -124 on the train half (t -2.14). After cost, the overnight decay he saw does not survive a buyback at the open.

2. His rule is the wrong way round: selling the option on the side the last hour moved lost to selling the other side by Rs 974 a night on
test (-3.68 luck-wobbles; train Rs -418, -2.97). The train half points the same way (t -2.97): the index tended to keep going overnight the
way the last hour went. At the last-trade entry that is about 10 index points a night, less than the 14 a futures round trip costs.

3. The money is in the first minute. The next morning's first trade sits about 5% above where the straddle trades a minute later; buying
back at 09:16 instead added Rs +993 a night on 62 nights, and the day contrast's Rs +743 is that same first trade. That is the next row to
register.
