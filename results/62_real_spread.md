Is the real bid-ask on an at-the-money NIFTY option at the close smaller than the Rs 0.50 a side every option test assumed? YES.
Does the at-the-money straddle's mid-quote fall from 15:00 to the close, as its last trade does? NO.

Terms are explained in plain words in GLOSSARY.md (project root); the new ones are glossed below where they first appear.

# Step 62 - the real bid-ask, and whether the closing dip is in the quotes

What was measured. On 94 trading days from 2023-08 to 2025-12, NSE's option-chain page, saved about once a minute, gives each option's bid
(the best price a buyer offers), ask (the best price a seller takes) and last trade (the latest deal's price). The half-spread, half the gap
from bid to ask, is what an order pays against the mid-quote, the halfway price. At the money (the strike nearest the index), 15:15-15:30,
on ordinary (non-expiry) days it was a median (middle value) Rs 0.10 a unit; every option test charged Rs 0.50.

The closing dip. From 15:00 to the last snapshot before 15:30 the straddle's (call plus put) mid-quote fell Rs 150 a lot of 75 and its last
trade Rs 147: the fall is in the quotes, not in trades at the bid. Line two is still NO: on 63 ordinary days the t-stat (the luck-wobble:
how many times bigger a result is than chance alone moves it) is -1.88, short of -2, and each snapshot's prices are about 1.5 minutes old,
so the last one shows 15:28, not the close.

What it means. Sold at the bids at 15:00 and bought back at the asks, the dip kept Rs +83 a lot a day after charges (t +1.04): can a buyer
collect it? It leans that way, within luck. At the measured spread every earlier result gains Rs 59 to Rs 142 a lot a trade and no graded
verdict changes; the nearest miss is row 57 expiry straddle, now t +1.99.

## The rule, frozen in this file's header before the run

```
ROADMAP ROW 62, AS REGISTERED 2026-10-02 BEFORE ANY gmshroff SNAPSHOT WAS READ (printed in the report as written)
| 62 | THE REAL BID-ASK, AND WHETHER THE CLOSING DIP IS IN THE QUOTES (registered 2026-10-02 before any gmshroff
snapshot was read) | from NSE option-chain snapshots with bid and ask, about one a minute: (a) for the nearest-weekly
NIFTY at-the-money call and put, the quoted spread (ask minus bid, in rupees and as a percent of the mid-price) by
time of day (09:15-09:20, 09:20-10:00, each hour from 10:00 to 15:00, 15:00-15:15, 15:15-15:25, 15:25-15:30) and by
days to expiry (0, 1, 2 or more); (b) the at-the-money straddle's MID-quote (the average of bid and ask) at the
snapshots nearest 15:00, 15:15 and 15:25 and the last before 15:30, against its last-traded price at the same
snapshots, ordinary days and expiry days apart, the strike fixed at 15:00 as in row 60 | gmshroff/option-chains on
Kaggle: weekly versions chosen by date from 2022-04 to 2024-10 (the Kaggle chains' years, where the dip was found) and
from 2025-07 to 2025-12 (the workbook's months), NEVER a version covering 2025-01-01 to 2025-07-02, the months rows 60
and 61 are graded on | descriptive; every date used is listed | none, this measures a cost | no pass or fail: it
reports (a) the median at-the-money half-spread at 15:15-15:30 on ordinary days, the number every option row has
assumed at Rs 0.50, and (b) the mid-quote straddle's average fall from 15:00 to the last snapshot before 15:30 on
ordinary days, with its t-stat and the share of the last-trade fall it accounts for: if the mid falls too, a buyer can
collect the dip; if only last trades fall, it is trades printing at the bid | not run | PROPOSED |

THE MEASUREMENTS AND DECISION RULES (fixed 2026-10-02 before the build ran; printed in the report as written)
    source     Kaggle gmshroff/option-chains, one CSV per day of NSE option-chain snapshots (every expiry and
               strike: best bid and ask with their quantities, last trade, cumulative volume, open interest, the
               underlying index), fetched one file at a time with kagglehub's `path` argument. Taken, as the brief
               lists them: the NIFTY files of every fifth version from v5 to v70 (2023-09 to 2024-12) and of v95,
               v100, v105, v110, v115 and v117 (2025-07 to 2025-12). v1 (2022) holds BANKNIFTY only, so it is
               replaced by its neighbour v2 (NIFTY, Aug 2023), as the brief says for a broken version.
    forbidden  never a file dated 2025-01-01 to 2025-07-02: each file's date is read from its name before the
               download, and its snapshot dates from its datetime column alone after it; a file with any snapshot
               in that window is deleted with no other column read, and logged.
    clock      snapshot stamps are India time (+05:30 stamps converted; unstamped ones taken as India time). A
               snapshot on a date that is not a trading day of data/NIFTY 50_minute.csv is dropped and counted.
    index      the reference index at a snapshot = the close of the one-minute bar of data/NIFTY 50_minute.csv
               labelled with the snapshot's minute (labels are the start of the minute), clipped to that day's
               09:15-15:29 bars. The snapshot's own underlying value is checked against it, not used.
    kept       per day: the two nearest expiries on or after the date (on expiry day, the contract expiring that
               day and the next); strikes within 500 points of the reference index at each snapshot; columns time,
               expiry, strike, type, last trade, cumulative volume, open interest, bid, bid quantity, ask, ask
               quantity, underlying value.
    stale      AMENDED 2026-10-02 after the build and before any spread or straddle figure was looked at (the
               first wording compared each snapshot with the last kept one, so on days whose 09:15 snapshot carried
               the previous session's figures it dropped the rest of the day). Within a day: a snapshot stamped
               before 09:15:00 or at or after 15:30:00 is outside the session and dropped. OUT OF ORDER: cumulative
               volume only grows through a session, so each contract whose volume changes at least 10 times that
               day ranks the day's snapshots by its volume; a snapshot's age is the median of those ranks over the
               contracts it holds; the largest set of snapshots whose age never falls in stamp order is kept and
               the rest are dropped as older data. STALE: a remaining snapshot whose bid, ask, last trade and
               cumulative volume equal the last kept snapshot's on every contract both hold (the page served again
               unchanged) is dropped. All three are counted.
    session    ADDED with that amendment: a day with fewer than 300 one-minute bars in the minute file is a special
               session (a Diwali Muhurat evening) and is dropped, counted.
    not live   AMENDED after the first full run, which showed the at-the-money rows of two kept snapshots
               (2023-08-11 09:16:07 and 2023-08-14 09:15:03) to be the page from before the session opened: an
               underlying value of 0, no volume, and quotes up to Rs 30 from the next snapshot's. A row whose
               underlying value is 0 is dropped as not live, and a snapshot with more than 10% such rows is dropped
               whole (six snapshots, all at a session's first minute); counted. It touches only the 09:15-09:20
               bucket, which the report shows with and without them.
    bad quote  a bid or ask of zero, or a bid at or above the ask (crossed or locked), is counted and dropped.
    days to    trading days after the date up to and including the expiry, on the minute file's calendar:
    expiry     0 = expiry day; groups 0, 1, 2 or more; "ordinary days" = 1 or more.
    (a)        at every kept snapshot, the at-the-money strike = the strike of the nearest expiry nearest the
               reference index (a tie goes to the lower strike); its call and its put each give spread = ask - bid
               in rupees and as a percent of the mid-quote (bid + ask) / 2; half-spread = spread / 2. By the
               snapshot's own clock time: 09:15-09:20, 09:20-10:00, 10-11, 11-12, 12-13, 13-14, 14-15,
               15:00-15:15, 15:15-15:25, 15:25-15:30 (from the first named minute up to, not including, the
               second); by days to expiry 0, 1, 2 or more; median, average and 90th percentile over snapshots.
    (b)        each day: the strike K nearest the reference index at 15:00 (the 15:00 bar's close, row 60's
               rule) in the nearest expiry. The marks: the kept snapshot nearest 15:00:00, 15:15:00 and 15:25:00,
               each within 90 seconds, and the last kept snapshot before 15:30:00, at or after 15:27:00; a day
               missing any mark is dropped from (b) and counted. K's call and put need a valid bid and ask and a
               last trade above zero at all four marks; if not, the nearest strike within 100 points that has
               them, counted; else the day is dropped, counted. Per lot of 75: mid-quote straddle = 75 x (call mid
               + put mid); last-trade straddle = 75 x (call last + put last); the change from 15:00 at each later
               mark; average and t-stat across days, ordinary and expiry days apart; share = the mid-quote's
               average change over the last trade's, at the same mark.
    buyer      the closing-dip trade on the real quotes: SELL the call and the put at their BIDS at the 15:00
               mark, BUY both back at their ASKS at the last mark, one lot of 75, less the discount broker's charges
               (costs.option_round_trip(sale, purchase, legs=2)); the same at the mid-quotes and at the last trades
               beside it.
    LINE 1     YES if the median at-the-money half-spread over the 15:15-15:25 and 15:25-15:30 snapshots on
               ordinary days, call and put together, is below Rs 0.50; otherwise NO.
    LINE 2     YES if the mid-quote straddle's average change from the 15:00 mark to the last mark on ordinary
               days is negative with a t-stat below -2; otherwise NO.
    collect    "a buyer could collect the dip" if the bid-to-ask trade above makes money after charges on
               ordinary days with a t-stat above 2; "it leans that way, within luck" if positive with t of 2 or
               less; "no" if zero or negative.
    re-price   rows 48, 50, 56, 57 and 60: each result's average after cost moves by the change in spread paid,
               delta = the sum over the legs and sides it trades of units x (0.50 - the measured median
               half-spread of that leg's type at that side's time of day and kind of day), weighted by the row's
               own mix of expiry and ordinary days; t_new = t_old + delta / SE, SE = mean_old / t_old (NOTES.md,
               THE COST MODEL). An exit at settlement pays no spread. Where no snapshot falls in a needed time
               bucket, the nearest later bucket with snapshots stands in, flagged as a lower bound.
    extras     descriptive, not registered: the half-spread at the strikes 50 and 100 points either side of the
               money; the first five minutes (09:15-09:20) if any snapshot falls there; the half-spread by version
               (by calendar), to show whether it is stable.

WHAT WAS SEEN BEFORE THESE RULES WERE FIXED (2026-10-02, format checks; stated so the reader can judge)
    v1: four of its 50 files opened (2022-04-01, 2022-05-02, 2022-05-24, 2022-06-17): index 32,000-37,000, strikes
    25,500-46,500 at 100-point steps, that is BANKNIFTY; deleted; the other 46 were not fetched. Two NIFTY files
    were opened whole for their format: 2023-09-15 (v5) and 2025-12-04 (v117). On 2023-09-15 the first snapshot
    was 09:20:08 and the last 15:29:51, about 62 seconds apart; 38 of 339 repeated the one before; the underlying
    value changed less often than the quotes; the at-the-money call and put spread over the whole day was
    summarised once (a median of Rs 0.15 for the full spread). On 2025-12-04 the first snapshot was 10:20 and some
    carried an underlying value of 0. No straddle from 15:00 on was looked at, on any day.

KNOWN LIMITS, stated up front
    A snapshot is the exchange's option-chain page as fetched about once a minute, not the order book: it shows
    the best bid and ask at that moment and the last trade before it, so a quote inside a minute is unseen. The
    files cover about five trading days a version, so the days are a sample of weeks, not every day. Quantities
    at the best bid and ask are shown but not used: an order larger than them pays more. The measured spread
    comes from 2023-08 to 2025-12; rows 56, 57 and 60 traded 2020-2024, so applying it there assumes spreads then
    were no wider. Licence of the data unknown: private research only.
```

Two departures from the registration, both forced by the source. gmshroff holds no NIFTY file before August 2023 (version 1 is BANKNIFTY),
so the 2022-04 to 2024-10 span cannot be reached; the window measured is 2023-08 to 2024-12 and 2025-07 to 2025-12. Version 70 (2024-11-28
to 2024-12-04) lies past 2024-10 because the brief lists it.

## The data, and which days it covers

Source: Web - kaggle.com/datasets/gmshroff/option-chains, read through kagglehub one file at a time with no login; licence unknown, private
research only. Kept: data/options/gmshroff_nifty_compact.csv.gz (43 MB, 2,457,804 rows) and one row per file in
data/options/gmshroff_manifest.csv. Every raw file was deleted after extraction.

One row is one Kaggle version, about a week of files; the last row is every day together. Times are India time on the snapshot's own stamp.

- version: the Kaggle version the files came from
- trading days used: every day used, by year and month
- days: trading days with at least one kept snapshot
- expiry days: of those, days on which the nearest weekly contract expired
- snapshots a day, kept: median count of snapshots kept per day
- seconds between snapshots: the usual gap between kept snapshots, seconds
- first snapshot, earliest to latest: the range of each day's first kept snapshot, clock time
- last snapshot, earliest to latest: the range of each day's last kept snapshot, clock time
- snapshots dropped, %: share of snapshots dropped as stale, out of order, not live or outside the session, percent

| version | trading days used | days | expiry days | snapshots a day, kept | seconds between snapshots | first snapshot, earliest to latest | last snapshot, earliest to latest | snapshots dropped, % |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| v2 | 2023-08: 11 14 16 17 18 21 22 23 24 25 28 | 11 | 2 | 286 | 62 | 09:16:08 to 10:07:37 | 15:06:08 to 15:07:49 | 15 |
| v5 | 2023-09: 15 18 | 2 | 0 | 299 | 62 | 09:20:06 to 09:20:08 | 15:28:58 to 15:29:51 | 14 |
| v10 | 2023-10: 06 09 10 11 | 4 | 0 | 311 | 62 | 09:20:05 to 09:20:08 | 15:29:08 to 15:29:56 | 10 |
| v15 | 2023-11: 09 10 13 15 | 4 | 1 | 319 | 62 | 09:20:06 to 09:20:09 | 15:29:03 to 15:29:59 | 11 |
| v20 | 2023-12: 14 15 18 19 20 | 5 | 1 | 303 | 63 | 09:20:06 to 09:20:08 | 15:27:08 to 15:29:45 | 12 |
| v25 | 2024-01: 18 19 23 24 | 4 | 1 | 322 | 63 | 09:20:06 to 09:20:07 | 15:29:04 to 15:29:39 | 9 |
| v30 | 2024-02: 22 23 26 27 28 | 5 | 1 | 320 | 63 | 09:20:06 to 09:20:07 | 15:28:50 to 15:29:24 | 10 |
| v35 | 2024-03: 28; 2024-04: 01 02 03 | 4 | 1 | 326 | 62 | 09:15:57 to 09:20:07 | 15:28:29 to 15:29:53 | 17 |
| v40 | 2024-05: 02 03 06 07 08 | 5 | 1 | 322 | 63 | 09:20:05 to 09:20:07 | 15:29:13 to 15:29:58 | 10 |
| v45 | 2024-06: 06 07 10 11 12 | 5 | 1 | 318 | 62 | 09:20:05 to 09:20:07 | 15:28:06 to 15:29:43 | 9 |
| v50 | 2024-07: 11 12 15 16 | 4 | 1 | 323 | 65 | 09:20:12 to 09:20:13 | 15:27:56 to 15:29:44 | 5 |
| v55 | 2024-08: 16 19 20 21 | 4 | 0 | 325 | 62 | 09:20:05 to 09:20:06 | 15:29:13 to 15:29:58 | 8 |
| v60 | 2024-09: 19 20 23 24 25 | 5 | 1 | 307 | 66 | 09:20:12 to 09:20:15 | 15:29:27 to 15:29:45 | 9 |
| v65 | 2024-10: 24 25 28 29 30 | 5 | 1 | 244 | 65 | 09:20:09 to 10:20:11 | 15:29:02 to 15:29:55 | 14 |
| v70 | 2024-11: 28 29; 2024-12: 02 03 04 | 5 | 1 | 272 | 63 | 10:20:05 to 10:20:06 | 15:29:10 to 15:29:55 | 8 |
| v95 | 2025-07: 03 04 07 08 09 | 5 | 1 | 177 | 73 | 09:20:04 to 09:21:56 | 15:00:54 to 15:29:29 | 8 |
| v100 | 2025-08: 07 08 11 12 13 | 5 | 1 | 333 | 63 | 09:20:04 to 09:20:05 | 15:28:59 to 15:29:50 | 6 |
| v105 | 2025-09: 11 17 | 2 | 0 | 206 | 64 | 09:20:05 to 09:27:34 | 13:34:32 to 15:29:35 | 27 |
| v110 | 2025-10: 16 17 20 | 3 | 1 | 301 | 64 | 09:20:04 to 09:20:05 | 15:28:58 to 15:29:45 | 14 |
| v115 | 2025-11: 20 21 24 25 26 | 5 | 1 | 252 | 64 | 10:20:04 to 10:20:18 | 15:29:10 to 15:29:47 | 12 |
| v117 | 2025-12: 04 05 | 2 | 0 | 256 | 64 | 10:20:04 to 10:20:04 | 15:29:19 to 15:29:20 | 12 |
| all | 2023-08-11 to 2025-12-05 | 94 | 17 | 303 | 63 | 09:15:57 to 10:20:18 | 13:34:32 to 15:29:59 | 11 |

What this table says: 94 trading days from 95 files carry a snapshot about every 63 seconds; 70 of 94 reach 15:29 on the stamp, only 1 start
before 09:16 and 76 before 09:21, and 16 start at 10:00 or later.

Worth noticing: four files hold no trading day and were not used: v2 2023-08-12, v2 2023-08-13, v25 2024-01-22, v110 2025-10-22 (a weekend
and two exchange holidays); 2025-10-21, a Diwali Muhurat evening, is dropped as a special session.

The forbidden months. No file dated 2025-01-01 to 2025-07-02 was downloaded: every file's name was checked before its download and every
snapshot date after it, and none held a forbidden date. The last day used before the window is 2024-12-04 and the first after it 2025-07-03.

## Checks before measuring

One row is a one-minute bar, counted from the bar labelled with the snapshot's own minute (labels mark the start of the minute), set against
every kept snapshot: 27,327 snapshots for the index, and 40,637 at-the-money call and put prices on the 67 days the Kaggle one-minute chains
of 2020-2024 also hold.

- bar compared: which one-minute bar's close the snapshot is set against
- underlying value: median gap, points: middle gap between the snapshot's underlying value and the index bar's close, index points
- underlying value within 2 points, %: share of snapshots within 2 points of it, percent
- index level the quotes imply: median gap, points: the same gap for the strike plus the call's mid-quote minus the put's, less that day's typical gap, points
- last trade against the Kaggle bar: median gap, Rs: middle gap between the snapshot's last trade and the same option's one-minute close, rupees a unit
- last trade equal to the Kaggle bar, %: share equal to the tick, percent

| bar compared | underlying value: median gap, points | underlying value within 2 points, % | index level the quotes imply: median gap, points | last trade against the Kaggle bar: median gap, Rs | last trade equal to the Kaggle bar, % |
|:---|---:|---:|---:|---:|---:|
| 4 minutes before | 2.40 | 44 | 6.48 | 2.05 | 1.9 |
| 3 minutes before | 2.10 | 49 | 5.61 | 1.40 | 3.1 |
| 2 minutes before | 2.95 | 38 | 4.87 | 0.85 | 5.2 |
| 1 minute before | 4.40 | 26 | 5.34 | 1.30 | 3.3 |
| the snapshot's own minute | 5.45 | 21 | 6.25 | 2.00 | 1.9 |
| 1 minute after | 6.25 | 18 | 6.96 | 2.50 | 1.5 |

What this table says: all three line up best 2 to 3 bars back: a snapshot's prices are about 1.5 minutes older than its stamp (the bar
labelled two minutes earlier closes one minute before the snapshot's minute begins), at every hour of the day.

Worth noticing: so the snapshot stamped about 15:29 shows the market at about 15:28, and the one stamped 09:15-09:16 can still show the page
from before the open; the snapshot's own underlying value lags a minute more.

One row is one price in NSE's daily file (data/options/nifty_daily_panel.csv.gz) set against the last trade in each day's last kept snapshot
before 15:30, for every nearest-expiry contract within 300 points of the index that traded that day.

- compared with: which NSE daily price
- contract-days: contract and day pairs compared
- equal within Rs 0.05, %: share agreeing to one tick, percent
- within 1%, %: share agreeing within 1% of NSE's price, percent
- median gap, Rs: middle size of the gap, rupees a unit
- dates: first and last day compared

| compared with | contract-days | equal within Rs 0.05, % | within 1%, % | median gap, Rs | dates |
|:---|---:|---:|---:|---:|---:|
| NSE's last traded price | 1,632 | 12 | 44 | 1.00 | 2024-01-18 to 2025-12-05 |
| NSE's closing price (a 30-minute average) | 2,256 | 4 | 18 | 2.35 | 2023-08-11 to 2025-12-05 |

What this table says: the last snapshot's last trade agrees with NSE's final traded price to a tick on only 12% of contract-days (median gap
Rs 1.00), as expected if it shows about 15:28, not the final trade.

Worth noticing: NSE's closing price, the 30-minute average row 50 described, sits further away still.

One row is one kind of unusable quote, counted over the 2,186,178 rows of kept snapshots and over the 54,655 at-the-money call and put rows
that part (a) measures.

- kind of quote: what is wrong with it
- all kept rows: count among every kept row
- all kept rows, %: the same as a percent
- at-the-money call and put: count among the at-the-money rows
- at-the-money call and put, %: the same as a percent

| kind of quote | all kept rows | all kept rows, % | at-the-money call and put | at-the-money call and put, % |
|:---|---:|---:|---:|---:|
| zero bid | 1,734 | 0.08 | 7 | 0.01 |
| zero ask | 0 | 0.00 | 0 | 0.00 |
| bid above ask (crossed) | 0 | 0.00 | 0 | 0.00 |
| bid equal to ask (locked) | 0 | 0.00 | 0 | 0.00 |
| underlying value 0 (not live) | 21 | 0.00 | 0 | 0.00 |
| any of these, dropped | 1,755 | 0.08 | 7 | 0.01 |

What this table says: 0.01% of at-the-money quotes are unusable and dropped; no quote anywhere had its bid at or above its ask.

## (a) The at-the-money bid-ask by time of day

One row is one stretch of the trading day by the snapshot's stamp; each cell pools the at-the-money call and put of the nearest weekly
expiry over every kept snapshot in it. Ordinary days are 1 or more trading days before expiry.

- time of day: clock time on the stamp, from the first minute up to, not including, the second
- ordinary days: snapshots: snapshots measured on ordinary days, each giving a call and a put
- ordinary: median half-spread, Rs: the middle half-spread, (ask - bid) / 2, rupees a unit
- ordinary: average, Rs: the average half-spread, rupees a unit
- ordinary: 90th percentile, Rs: the half-spread only 1 quote in 10 exceeds, rupees a unit
- ordinary: spread, % of mid-quote: the middle full spread as a percent of the mid-quote
- expiry days: snapshots: the same count on expiry days
- expiry: median half-spread, Rs: as above, on expiry days, rupees a unit
- expiry: average, Rs: as above, rupees a unit
- expiry: 90th percentile, Rs: as above, rupees a unit
- expiry: spread, % of mid-quote: as above, percent

| time of day | ordinary days: snapshots | ordinary: median half-spread, Rs | ordinary: average, Rs | ordinary: 90th percentile, Rs | ordinary: spread, % of mid-quote | expiry days: snapshots | expiry: median half-spread, Rs | expiry: average, Rs | expiry: 90th percentile, Rs | expiry: spread, % of mid-quote |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 09:15-09:20 | 21 | 0.125 | 0.134 | 0.223 | 0.26 | 0 | n/a | n/a | n/a | n/a |
| 09:20-10:00 | 2,068 | 0.100 | 0.097 | 0.150 | 0.19 | 469 | 0.075 | 0.067 | 0.100 | 0.25 |
| 10:00-11:00 | 3,518 | 0.100 | 0.099 | 0.150 | 0.19 | 791 | 0.050 | 0.060 | 0.100 | 0.26 |
| 11:00-12:00 | 3,799 | 0.100 | 0.097 | 0.150 | 0.19 | 812 | 0.050 | 0.056 | 0.100 | 0.27 |
| 12:00-13:00 | 3,770 | 0.100 | 0.096 | 0.150 | 0.19 | 836 | 0.050 | 0.051 | 0.075 | 0.29 |
| 13:00-14:00 | 3,782 | 0.100 | 0.095 | 0.150 | 0.19 | 829 | 0.050 | 0.048 | 0.075 | 0.32 |
| 14:00-15:00 | 3,738 | 0.100 | 0.095 | 0.150 | 0.20 | 826 | 0.025 | 0.043 | 0.075 | 0.41 |
| 15:00-15:15 | 875 | 0.100 | 0.097 | 0.150 | 0.20 | 199 | 0.025 | 0.035 | 0.050 | 0.97 |
| 15:15-15:25 | 541 | 0.100 | 0.092 | 0.150 | 0.19 | 118 | 0.025 | 0.033 | 0.050 | 2.27 |
| 15:25-15:30 | 276 | 0.100 | 0.094 | 0.150 | 0.19 | 60 | 0.025 | 0.033 | 0.050 | 13.33 |

What this table says: on ordinary days the at-the-money half-spread is a median Rs 0.10 at 15:15-15:25 and Rs 0.10 at 15:25-15:30, and the
same through the session; 15:15-15:30 together, call and put pooled, Rs 0.10 (call Rs 0.100, put Rs 0.075, 90th percentile Rs 0.15), a fifth
of the Rs 0.50 assumed.

Worth noticing: the spread is a few ticks of Rs 0.05, and the median quantity on offer at the best bid and ask at the close was 450 and 500
units, so a lot of 75 fills at the quote. On expiry afternoons the option is cheap, so the same one tick is a large percent of its price.

One row is one stretch of the trading day; the cells split part (a) by leg and by trading days left before the weekly expiry (0 = expiry
day). Quotes: 9,873 on expiry days, 11,129 one day before, 33,646 two or more.

- time of day: clock time on the stamp, as above
- call, expiry day, Rs: median half-spread of that leg on days that many trading days before expiry, rupees a unit
- call, 1 day before, Rs: median half-spread of that leg on days that many trading days before expiry, rupees a unit
- call, 2 or more days before, Rs: median half-spread of that leg on days that many trading days before expiry, rupees a unit
- put, expiry day, Rs: median half-spread of that leg on days that many trading days before expiry, rupees a unit
- put, 1 day before, Rs: median half-spread of that leg on days that many trading days before expiry, rupees a unit
- put, 2 or more days before, Rs: median half-spread of that leg on days that many trading days before expiry, rupees a unit
- spread, % of mid-quote, expiry day: median full spread as a percent of the mid-quote, the call's and put's medians averaged
- spread, % of mid-quote, 1 day before: median full spread as a percent of the mid-quote, the call's and put's medians averaged
- spread, % of mid-quote, 2 or more days before: median full spread as a percent of the mid-quote, the call's and put's medians averaged

| time of day | call, expiry day, Rs | call, 1 day before, Rs | call, 2 or more days before, Rs | put, expiry day, Rs | put, 1 day before, Rs | put, 2 or more days before, Rs | spread, % of mid-quote, expiry day | spread, % of mid-quote, 1 day before | spread, % of mid-quote, 2 or more days before |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 09:15-09:20 | n/a | 0.062 | 0.125 | n/a | 0.087 | 0.150 | n/a | 0.22 | 0.25 |
| 09:20-10:00 | 0.075 | 0.075 | 0.100 | 0.075 | 0.075 | 0.100 | 0.25 | 0.21 | 0.18 |
| 10:00-11:00 | 0.050 | 0.075 | 0.100 | 0.050 | 0.075 | 0.100 | 0.26 | 0.21 | 0.18 |
| 11:00-12:00 | 0.050 | 0.075 | 0.100 | 0.050 | 0.075 | 0.100 | 0.27 | 0.21 | 0.18 |
| 12:00-13:00 | 0.050 | 0.075 | 0.100 | 0.050 | 0.075 | 0.100 | 0.29 | 0.21 | 0.18 |
| 13:00-14:00 | 0.050 | 0.075 | 0.100 | 0.050 | 0.075 | 0.100 | 0.32 | 0.22 | 0.18 |
| 14:00-15:00 | 0.050 | 0.075 | 0.100 | 0.025 | 0.075 | 0.100 | 0.41 | 0.22 | 0.19 |
| 15:00-15:15 | 0.025 | 0.075 | 0.100 | 0.025 | 0.075 | 0.100 | 0.96 | 0.23 | 0.19 |
| 15:15-15:25 | 0.025 | 0.075 | 0.100 | 0.025 | 0.075 | 0.100 | 5.34 | 0.22 | 0.18 |
| 15:25-15:30 | 0.025 | 0.075 | 0.100 | 0.025 | 0.075 | 0.100 | 20.22 | 0.20 | 0.19 |

What this table says: over the whole day, call and put pooled, the half-spread's median, average and 90th percentile are Rs 0.100, 0.102 and
0.150 two or more days out; Rs 0.075, 0.079 and 0.125 the day before expiry; Rs 0.050, 0.052 and 0.075 on expiry day; as a percent of the
price it rises sharply on expiry afternoons.

## (b) Does the closing dip show in the quotes?

Days in this part: 75, 63 ordinary and 12 expiry; dropped: 17 with a mark missing (no kept snapshot within 90 seconds of 15:00, 15:15 or
15:25, or none from 15:27 to 15:30) and 2 with no strike within 100 points quoted at all four marks. The strike was the one nearest the
index at 15:00 on 68 days and a neighbour within 100 points on 7. The four marks were stamped a median 14:59:52, 15:14:59, 15:25:04,
15:29:27.

One row is one kind of day and one later snapshot; each change is the at-the-money straddle (the call plus the put at the strike fixed at
15:00) at that snapshot minus at 15:00, for one lot of 75, before any cost.

- kind of day: ordinary (1 or more days to expiry) or expiry day
- from 15:00 to: the later snapshot
- days: days with all four snapshots
- straddle mid-quote at 15:00, Rs a lot: average mid-quote value of the straddle at 15:00, rupees a lot
- mid-quote change, Rs a lot: average change in the mid-quote straddle, rupees a lot; minus is a fall
- mid-quote t-stat: that average in luck-wobbles; beyond 2 either way is rarely luck
- last-trade change, Rs a lot: average change in the last-trade straddle, rupees a lot
- last-trade t-stat: that average in luck-wobbles
- mid-quote change as a share of the last-trade change, %: how much of the last trade's fall the mid-quote also shows, percent
- days the mid-quote fell: days on which the mid-quote straddle was lower than at 15:00

| kind of day | from 15:00 to | days | straddle mid-quote at 15:00, Rs a lot | mid-quote change, Rs a lot | mid-quote t-stat | last-trade change, Rs a lot | last-trade t-stat | mid-quote change as a share of the last-trade change, % | days the mid-quote fell |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ordinary days | 15:15 | 63 | 15,674 | -68 | -1.01 | -68 | -1.01 | 100 | 44 of 63 |
| ordinary days | 15:25 | 63 | 15,674 | -128 | -1.69 | -127 | -1.68 | 101 | 38 of 63 |
| ordinary days | the last snapshot before 15:30 | 63 | 15,674 | -150 | -1.88 | -147 | -1.84 | 102 | 41 of 63 |
| expiry days | 15:15 | 12 | 4,866 | -1,054 | -1.78 | -1,051 | -1.77 | 100 | 7 of 12 |
| expiry days | 15:25 | 12 | 4,866 | -1,350 | -2.30 | -1,353 | -2.30 | 100 | 8 of 12 |
| expiry days | the last snapshot before 15:30 | 12 | 4,866 | -1,447 | -2.43 | -1,446 | -2.43 | 100 | 8 of 12 |

What this table says: the mid-quote falls as far as the last trade at every mark: Rs -150 against Rs -147 a lot on ordinary days by the last
snapshot (t -1.88), and Rs -1,447 against Rs -1,446 on the 12 expiry days (t -2.43).

Worth noticing: the gap between the two averages Rs -3 a lot on ordinary days (t -1.27). With a half-spread of Rs 0.10, a last trade can sit
only about Rs 8 a lot a leg from the mid, so a fall of hundreds of rupees must be a fall in the quotes.

One row is one way of pricing the at-the-money straddle's fall from 15:00 on the 44 ordinary days that both these snapshots and the Kaggle
one-minute chains of 2020-2024 hold, at the same strike, one lot of 75, before any cost.

- prices: which prices, and from when to when
- days: days compared
- average change, Rs a lot: average change, rupees a lot; minus is a fall
- t-stat: that average in luck-wobbles

| prices | days | average change, Rs a lot | t-stat |
|:---|---:|---:|---:|
| snapshots: mid-quote, 15:00 mark to the last snapshot | 44 | -158 | -1.58 |
| snapshots: last trade, the same marks | 44 | -154 | -1.54 |
| Kaggle one-minute bars: 15:00 close to 15:27 close | 44 | -106 | -1.31 |
| Kaggle one-minute bars: 15:00 close to 15:28 close | 44 | -186 | -2.18 |
| Kaggle one-minute bars: 15:00 close to 15:29 close | 44 | -260 | -2.91 |

What this table says: the snapshots' fall (Rs -158) sits between the bars' fall to 15:27 (Rs -106) and to 15:28 (Rs -186); by the 15:29
close the bars have fallen Rs -260, a last stretch no snapshot shows.

Worth noticing: so the registered last snapshot measures the dip to about 15:28; whether the quotes also fall in the final 90 seconds, or
the spread widens there, is unmeasured. The owner's results/close_spread_log.csv, the 15:29 quotes copied by hand, is the way to see it.

One row is one way of pricing row 60's closing-dip trade on these days: sell the at-the-money call and put at the 15:00 snapshot, buy both
back at the last snapshot before 15:30, one lot of 75, after the discount broker's charges. The bid-to-ask row is what a real order gets.

- kind of day: ordinary or expiry day
- prices used: which prices the trade is filled at
- days: days priced
- profit per day after charges, Rs a lot: average profit, rupees a lot a day
- t-stat: that average in luck-wobbles
- days that made money: days with a profit
- middle day, Rs a lot: the median day, rupees a lot
- charges per day, Rs a lot: average the discount broker charges, rupees a lot a day

| kind of day | prices used | days | profit per day after charges, Rs a lot | t-stat | days that made money | middle day, Rs a lot | charges per day, Rs a lot |
|:---|---:|---:|---:|---:|---:|---:|---:|
| ordinary days | at the last trades (row 60's prices) | 63 | +109 | +1.38 | 38 of 63 | +144 | 37 |
| ordinary days | at the mid-quotes | 63 | +113 | +1.42 | 38 of 63 | +154 | 37 |
| ordinary days | sold at the bids, bought back at the asks | 63 | +83 | +1.04 | 37 of 63 | +126 | 37 |
| expiry days | at the last trades (row 60's prices) | 12 | +1,435 | +2.41 | 8 of 12 | +1,040 | 11 |
| expiry days | at the mid-quotes | 12 | +1,436 | +2.41 | 8 of 12 | +1,044 | 11 |
| expiry days | sold at the bids, bought back at the asks | 12 | +1,422 | +2.39 | 8 of 12 | +1,029 | 11 |

What this table says: crossing the spread both ways costs only about Rs 30 a lot against the mid-quotes, and the trade kept Rs +83 a day on
ordinary days (t +1.04) and Rs +1,422 on the 12 expiry days (t +2.39).

Worth noticing: on 2020-2024 minute prices row 60's peek found Rs +207 a day at no spread on ordinary days; these 2023-2025 days, read to
about 15:28, show half of that.

Could a buyer collect the dip? It leans that way, within luck: up to the last snapshot the quotes fell as far as the trades, so buying back
at the ask costs only the Rs 0.10 half-spread, but on these 63 ordinary days the bid-to-ask trade kept Rs +83 a day at t +1.04, and the last
90 seconds are unseen.

## Descriptive extras (not registered)

One row is one strike relative to the at-the-money one at each snapshot (50 points is one strike step); each cell is the median half-spread
over every kept snapshot, rupees a unit.

- strike: distance from the at-the-money strike, index points
- call, ordinary days, all day, Rs: the call's median half-spread, rupees a unit
- put, ordinary days, all day, Rs: the put's, rupees a unit
- call, ordinary days, 15:15-15:30, Rs: the call's at the close only, rupees a unit
- put, ordinary days, 15:15-15:30, Rs: the put's at the close only, rupees a unit
- call, expiry days, all day, Rs: the call's on expiry days, rupees a unit
- put, expiry days, all day, Rs: the put's on expiry days, rupees a unit

| strike | call, ordinary days, all day, Rs | put, ordinary days, all day, Rs | call, ordinary days, 15:15-15:30, Rs | put, ordinary days, 15:15-15:30, Rs | call, expiry days, all day, Rs | put, expiry days, all day, Rs |
|:---|---:|---:|---:|---:|---:|---:|
| 100 points below | 0.150 | 0.050 | 0.150 | 0.050 | 0.125 | 0.025 |
| 50 points below | 0.125 | 0.075 | 0.125 | 0.075 | 0.075 | 0.025 |
| at the money | 0.100 | 0.075 | 0.100 | 0.075 | 0.050 | 0.050 |
| 50 points above | 0.075 | 0.100 | 0.075 | 0.100 | 0.025 | 0.075 |
| 100 points above | 0.075 | 0.150 | 0.050 | 0.125 | 0.025 | 0.125 |

What this table says: one and two strikes from the money the median half-spread stays between Rs 0.025 and Rs 0.150; the dearer leg, the one
in the money, carries the wider spread.

One row is one Kaggle version, in calendar order; the cells are the median at-the-money half-spread, call and put pooled, rupees a unit.

- version: the Kaggle version
- dates: its first and last day
- days: trading days in it
- ordinary days, all day, Rs: median half-spread over the whole day, rupees a unit
- ordinary days, 15:15-15:30, Rs: the same at the close only, rupees a unit
- expiry days: expiry days in it
- expiry days, all day, Rs: median half-spread on those, rupees
- at-the-money option's mid-quote, Rs: the typical price of one at-the-money option on ordinary days, rupees a unit, for scale

| version | dates | days | ordinary days, all day, Rs | ordinary days, 15:15-15:30, Rs | expiry days | expiry days, all day, Rs | at-the-money option's mid-quote, Rs |
|:---|---:|---:|---:|---:|---:|---:|---:|
| v2 | 2023-08-11 to 2023-08-28 | 11 | 0.050 | n/a | 2 | 0.050 | 75 |
| v5 | 2023-09-15 to 2023-09-18 | 2 | 0.075 | 0.050 | 0 | n/a | 80 |
| v10 | 2023-10-06 to 2023-10-11 | 4 | 0.075 | 0.050 | 0 | n/a | 78 |
| v15 | 2023-11-09 to 2023-11-15 | 4 | 0.050 | 0.050 | 1 | 0.025 | 64 |
| v20 | 2023-12-14 to 2023-12-20 | 5 | 0.075 | 0.075 | 1 | 0.025 | 88 |
| v25 | 2024-01-18 to 2024-01-24 | 4 | 0.125 | 0.125 | 1 | 0.050 | 124 |
| v30 | 2024-02-22 to 2024-02-28 | 5 | 0.100 | 0.100 | 1 | 0.050 | 129 |
| v35 | 2024-03-28 to 2024-04-03 | 4 | 0.075 | 0.075 | 1 | 0.050 | 91 |
| v40 | 2024-05-02 to 2024-05-08 | 5 | 0.125 | 0.100 | 1 | 0.050 | 120 |
| v45 | 2024-06-06 to 2024-06-12 | 5 | 0.125 | 0.125 | 1 | 0.100 | 152 |
| v50 | 2024-07-11 to 2024-07-16 | 4 | 0.100 | 0.075 | 1 | 0.050 | 102 |
| v55 | 2024-08-16 to 2024-08-21 | 4 | 0.100 | 0.075 | 0 | n/a | 101 |
| v60 | 2024-09-19 to 2024-09-25 | 5 | 0.100 | 0.100 | 1 | 0.050 | 119 |
| v65 | 2024-10-24 to 2024-10-30 | 5 | 0.125 | 0.100 | 1 | 0.025 | 117 |
| v70 | 2024-11-28 to 2024-12-04 | 5 | 0.150 | 0.125 | 1 | 0.100 | 142 |
| v95 | 2025-07-03 to 2025-07-09 | 5 | 0.100 | 0.075 | 1 | 0.050 | 96 |
| v100 | 2025-08-07 to 2025-08-13 | 5 | 0.100 | 0.100 | 1 | 0.050 | 102 |
| v105 | 2025-09-11 to 2025-09-17 | 2 | 0.100 | 0.100 | 0 | n/a | 102 |
| v110 | 2025-10-16 to 2025-10-20 | 3 | 0.100 | 0.100 | 1 | 0.050 | 90 |
| v115 | 2025-11-20 to 2025-11-26 | 5 | 0.100 | 0.100 | 1 | 0.050 | 112 |
| v117 | 2025-12-04 to 2025-12-05 | 2 | 0.100 | 0.075 | 0 | n/a | 95 |

What this table says: the close's half-spread on ordinary days stays between Rs 0.050 and Rs 0.125 in every version from 2023 to 2025, wider
when the option is dearer.

Worth noticing: rows 56, 57 and 60 traded 2020-2024, when the at-the-money option cost about the same (row 57: a straddle of Rs 15,436 a
lot, about Rs 103 an option), so the rupee spread should carry over.

The first five minutes (rows 49 and 57). Only 7 days, all ordinary, have kept snapshots stamped 09:15-09:20: 42 at-the-money quotes, median
half-spread Rs 0.125, average Rs 0.134, 90th percentile Rs 0.22; with the not-live snapshots kept, Rs 0.125, Rs 0.188 and Rs 0.39. 2 quotes
fall in the 09:15 minute, and with prices 1.5 minutes old none shows the 09:15:00 first print.

## What the measured spread does to earlier results

One row is one earlier result, re-priced by the subtraction rule (NOTES.md, THE COST MODEL): a cost change moves the average by the cost
difference and leaves the scatter alone, so t_new = t_old + delta / SE, where SE = mean_old / t_old is the luck-wobble of the average. Each
Rs 0.10 of half-spread is Rs 15 a leg a lot of 75 a round trip; an exit at settlement pays none.

- result: the earlier trade and its window; in-sample means the years the pattern was found in, which flatter it
- trades or days: how many it rests on
- profit per trade at Rs 0.50, Rs a lot: its published average after cost with the assumed Rs 0.50
- t-stat at Rs 0.50: its published luck-wobble
- spread paid on: legs times sides that cross the spread, and the units in its lot
- measured half-spread per leg-side, Rs: the measured median for each leg-side's own time and kind of day, in the order traded, rupees a unit
- profit per trade at the measured spread, Rs a lot: the average with the measured spread instead
- t-stat at the measured spread: its luck-wobble
- the row's own gate at this spread (not a re-grade): what that row's registered pass rule would say

| result | trades or days | profit per trade at Rs 0.50, Rs a lot | t-stat at Rs 0.50 | spread paid on | measured half-spread per leg-side, Rs | profit per trade at the measured spread, Rs a lot | t-stat at the measured spread | the row's own gate at this spread (not a re-grade) |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| row 48: expiry-day straddle sold at the open, held to settlement (test, 2024 on) | 124 | +2,076 | +2.79 | 2 leg-sides x 75 units | 0.075 / 0.075 | +2,140 | +2.88 | PASS |
| row 50: straddle sold at NSE's close, bought back at the next open (test, 2024 on; lot of 65) | 674 | -65 | -0.58 | 4 leg-sides x 65 units | 0.100 / 0.075 / 0.114 / 0.134 | +37 | +0.33 | FAIL |
| row 56: put bought at the 15:00 close after a fall, out by 15:15 | 554 | -48 | -1.47 | 2 leg-sides x 75 units | 0.084 / 0.084 | +14 | +0.44 | FAIL |
| row 56: the same put bought at the 15:01 close | 554 | -114 | -3.67 | 2 leg-sides x 75 units | 0.084 / 0.084 | -52 | -1.66 | FAIL |
| row 57: call sold at the 09:16 first trade, bought back at the 09:30 close | 1,192 | -43 | -1.06 | 2 leg-sides x 75 units | 0.115 / 0.095 | +16 | +0.40 | FAIL |
| row 57: expiry-day straddle sold at the 09:16 first trade, held to settlement | 250 | +675 | +1.82 | 2 leg-sides x 75 units | 0.075 / 0.075 | +739 | +1.99 | FAIL |
| row 60 discovery cell: straddle sold at 15:00, bought back at 15:29, ordinary days (in-sample) | 943 | +57 | +2.37 | 4 leg-sides x 75 units | 0.100 / 0.100 / 0.100 / 0.075 | +179 | +7.44 | PASS |
| row 60 discovery cell, expiry days (in-sample) | 252 | +223 | +2.81 | 4 leg-sides x 75 units | 0.025 / 0.025 / 0.025 / 0.025 | +366 | +4.61 | PASS |

What this table says: every result gains Rs 59 to Rs 142 a lot a trade; row 56's 15:00 put (Rs +14) and row 57's call (Rs +16) turn barely
positive, and no graded row changes its word; row 57 expiry straddle comes closest, t +1.99 against a bar of 2.

Worth noticing: rows 48, 50 and 57 trade at the 09:15-09:16 open, which the snapshots barely cover (21 ordinary-day snapshots stamped
09:15-09:20 and none on an expiry morning, where the 09:20-10:00 figure stands in); the open's spread is likely wider, so their gains here
are upper bounds.

Figures used, each read from its own file and checked against it by the script:

- row 48: expiry-day straddle sold at the open, held to settlement (test, 2024 on): results/48_expiry_day.md, table 'The money', row 'TEST, 2024 on (decides)'.
- row 50: straddle sold at NSE's close, bought back at the next open (test, 2024 on; lot of 65): results/50_overnight_decay.md, table 'The money ... buying back at the next open', row 'TEST 2024 on: straddle' (144 of its 674 test nights run into expiry day: the night-type table).
- row 56: put bought at the 15:00 close after a fall, out by 15:15: results/56_real_minute_options.md, section (a) first table, row 'bought put at the 15:00 close after a fall (the rule)'; 121 expiry-day trades from its days-to-expiry table.
- row 56: the same put bought at the 15:01 close: results/56_real_minute_options.md, section (a) first table, row 'the same, bought at the 15:01 close (sensitivity)'.
- row 57: call sold at the 09:16 first trade, bought back at the 09:30 close: results/57_first_print.md, section 3 table (a), row 'sold at the 09:16 first trade, 2020 to 2024-10 (graded)'; 250 of 1,192 days are expiry days.
- row 57: expiry-day straddle sold at the 09:16 first trade, held to settlement: results/57_first_print.md, section 3 table (b), row 'sold at the 09:16 first trade, 2020 to 2024-10 (graded)'.
- row 60 discovery cell: straddle sold at 15:00, bought back at 15:29, ordinary days (in-sample): results/60_closing_dip.md, table 'Beside the grade', discovery columns only, row 'straddle 15:00 to 15:29, ordinary days' (943 days, Rs +57, t 2.37), which its tie-out table shows equal to the peek's figures in NOTES.md (2026-10-01, 'ROW 50 FAILS; THE CLOSING DIP').
- row 60 discovery cell, expiry days (in-sample): results/60_closing_dip.md, the same table, row 'straddle 15:00 to 15:29, expiry days' (252 days, Rs +223, t 2.81).

Gate notes. Row 48 also needs its worst day within 20% of capital at 4 lots; the spread change moves that day by a few hundred rupees, so
that half stands. Row 50 also passes if his rule beats its control by more than 2 luck-wobbles; both are single legs paying nearly the same
spread, so its -3.68 does not move.

Row 60's gate is t above 2.5 on months no test had read, graded in results/60_closing_dip.md; these are its in-sample discovery figures (the
years the dip was found in), so PASS here is not its grade. Its ordinary-day cell rises from Rs +57 (t 2.37) to Rs +179 (t +7.44) once the
spread is Rs 0.10, not Rs 0.50.

## The three things to take away

1. The real bid-ask is a fifth of what every option test charged: at the money, 15:15-15:30, ordinary days, a median half-spread of Rs 0.10 a
unit (90th percentile Rs 0.15), the same through the session, Rs 0.05 on expiry days. Charge Rs 0.10 a side from now on (Rs 0.15 to be
cautious), and keep Rs 0.50 only for the first minute after 09:15, which no snapshot shows.

2. As far as the snapshots reach, about 15:28, the closing dip is in the quotes: the mid-quote fell Rs 150 a lot against the last trade's Rs
147, so a buyer at the ask pays only the small spread. But the dip on these days is within luck (t -1.88, line two NO), bid to ask it kept
Rs +83 a day (t +1.04), and the final 90 seconds are unmeasured.

3. The measured spread changes no graded verdict: row 48 stays PASS (t +2.88), rows 50, 56 and 57 stay FAIL, the nearest being row 57 expiry
straddle at t +1.99. Row 60's in-sample cell rises to Rs +179 a day (t +7.44), but its grade is row 60's own, on the untouched months.
