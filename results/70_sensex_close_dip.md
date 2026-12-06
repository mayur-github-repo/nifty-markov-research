Does SENSEX's at-the-money straddle also fall into the close enough to pay a seller after cost? NO.

Nothing: the graded sale fails its gate, so no monthly figure is claimed.

# Row 70 - the closing dip on SENSEX weekly options

Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. Every rupee figure is after
The discount broker's charges at BSE's rate and a stated half-spread of 0.10% of each leg's price, per lot of 20 units unless it says otherwise.

What was tested. Selling SENSEX's at-the-money straddle (its call plus its put at the strike nearest the index) at the 15:00 close and
buying it back at the 15:29 close, on every ordinary trading day (not a weekly expiry day) from 2024-10-01 to 2026-07-01, the 21 months of
the one source that passed its checks. NIFTY's and BANKNIFTY's straddles fall into the close this way (rows 60 and 64); SENSEX, on BSE,
still has weekly options.

What happened. On 329 ordinary days the sale made Rs +77 a lot of 20 a day after the discount broker's charges at BSE's rate and a stated half-spread
(half the gap between the best buying and selling quotes, paid on every order) of 0.10% of each leg's price: +0.64% of the straddle. Its
t-stat, the luck-wobble (how many times bigger the result is than chance alone moves it), is +1.78.

What it means. Row 70 FAILS its gate of 2. SENSEX's straddle does fall into the close, a median (the middle day's) 0.83% by 15:29 with 49%
of the average fall in the last minute, but after cost that leaves too little: Rs +77 a lot a day, where Rs +87 was needed to clear 2
luck-wobbles. So SENSEX is not yet a proven second market for the trade.

## The rule, as registered (row 70, printed as written)

```
ROADMAP ROW 70, AS REGISTERED 2026-10-02 BEFORE ANY SENSEX OPTION PRICE WAS READ (printed as written)
| 70 | THE CLOSING DIP ON SENSEX WEEKLY OPTIONS, a third instrument and one that still has weekly expiries (registered
2026-10-02 at the owner's request, before any SENSEX option price was read) | sell the at-the-money SENSEX call and
put (BSE, nearest weekly expiry, strike nearest the index at 15:00) at the 15:00 close and buy both back at the 15:29
close; ordinary days and expiry days apart; the ONE graded cell is ordinary days; descriptive beside it: expiry days,
the 15:00-to-15:15 sale, the same 29-minute sale at 10:30 and at 13:00, the median path of the 15:00 straddle minute
by minute to 15:29, and each year | the first SENSEX weekly-option one-minute source found and validated, chosen on
coverage and validation ONLY, before any price stamped 15:00 to 15:29 is read (search order: the Dhan file's expiry
codes 2 and 3, which row 60 found hold another index; then Kaggle datasets); validated against BSE's daily option
records for open, high, low and close; the index from the same source's spot or a SENSEX minute file | the whole
window the source covers decides (SENSEX weekly options relaunched in May 2023) | The discount broker charges at BSE's own
exchange rate (a new costs.option_round_trip_bse, sourced) plus a STATED half-spread of 0.10% of each leg's price per
side, NIFTY's measured share of price (row 62), since no SENSEX quote data exists in the project; the break-even
half-spread reported | ordinary days make money after cost with t above 2 | not run | PROPOSED |

THE MEASUREMENTS AND DECISION RULES (fixed 2026-10-02 after the downloads, before any bar of either candidate source was
read; printed in the report as written)
    search     in the registered order: the Dhan file's expiry codes 2 and 3 (no SENSEX: NIFTY's later weeklies and
               stray BANKNIFTY-level rows); Kaggle (no SENSEX option minute data); then other free sources: two Hugging
               Face datasets hold SENSEX weekly options at one minute, codepyx23/india-index-options-1m (CANDIDATE C:
               one file per expiry, 2023-08-11 to 2026-07-30, with its own SENSEX index file) and
               rissin/nse-options-intraday (CANDIDATE R: Upstox's expired-contract candles from 2024-10, no index file).
               Both downloaded whole for SENSEX; every file matches the SHA-256 and size Hugging Face lists for it
               (data/options/sensex/manifest.csv). BSE's daily records: bseindia.com's equity-derivatives bhavcopy, every
               weekday 2023-08-01 to 2026-07-31 (data/options/sensex/bse/bse_manifest.csv).
    nearest    a day's contract is the earliest SENSEX expiry on or after the day in BSE's daily record for that day; a
               source day is used only if the source's own nearest expiry that day is that one (else dropped, counted).
               An expiry day is a day on which that contract expires; every other day is ordinary.
    stage A    THE CHOICE, before any bar stamped 15:00 or later is read (every check reads only bars stamped 09:15 to
               14:59; BSE's daily record is used for its open, its list of expiries and its lot only). For each
               candidate:
               (a) coverage: the days used under "nearest"; and the ordinary days on which the strike nearest the 14:59
                   index has a traded call and put in the 14:59 bar;
               (b) open: each contract-day's first traded bar's open against BSE's open, every contract of the day's
                   nearest expiry traded that day in both: the share equal to the paisa, and within 1%;
               (c) spot: the index the candidate would use (C's index file; R has none and would use C's) against an
                   independent SENSEX minute file (Kaggle sandeepkapri/sensex-minute-data-08-mar-2018-to-22-mar-2024) on
                   the minutes both hold before 15:00, at the same stamp and one minute either side; and the 09:15 open
                   against Yahoo's daily open (data/SENSEX_yahoo_daily.csv);
               (d) stamps: the first bar of each day is stamped 09:15; the index the options imply (strike + call - put
                   at the listed strike nearest the 14:00 index, every minute 14:00-14:59 in which both traded, less that
                   day's median gap) tracks the index file most closely at the same stamp, not one minute either side;
               (e) zero-volume bars: their share, and whether they copy an earlier price;
               (f) provenance, reported only: each candidate's NIFTY bars (its sampled NIFTY expiries) against the
                   project's validated NIFTY minute files (the Kaggle chains to 2024-10-31, the Dhan file from
                   2025-01-01), each minute's close before 15:00: the share equal to the paisa.
    CHOICE     a candidate QUALIFIES if its open equals BSE's to the paisa on at least 90% of the contract-days compared
               (b) and the index it would use is within 1 point of the independent file at the same stamp on at least 90%
               of the shared minutes (c). Of those that qualify, the one with more ordinary days with an at-the-money
               pair at 14:59 (a) is chosen; a tie goes to C (the longer calendar). If none qualifies, the row STOPS:
               there is no validated SENSEX minute source.
    stage B    after the choice and before any trade: the chosen source's day high, low and close per contract-day
               against BSE's (the close against BSE's close and, from 2024, its last traded price), the share equal to
               the paisa and within 1%. The source is VALIDATED if its high and its low each equal BSE's to the paisa on
               at least 90% of contract-days; if not, the other qualifying candidate goes through stage B; if none is
               validated, the row STOPS. The close is reported, not graded (row 60: a minute file's 15:29 close equals
               the exchange's last trade about half the time).
    clock      bars stamped at the START of their minute, India time (checked in stage A): "the HH:MM close" is the last
               trade of the bar stamped HH:MM.
    strike     60_peek_close_dip.nearest_pair, imported unchanged: of the strikes within 100 points of the index close
               at the entry minute (one SENSEX strike step either way), the nearest whose call and put both traded in the
               entry minute and in the exit minute; a tie goes to the lower strike; traded bars only (volume above 0). A
               day with no such strike is dropped, counted.
    trade      SELL the call and the put at the entry close, BUY both back at the exit close, one lot of 20 units each.
               Cells, entry to exit: 15:00 to 15:29 (ordinary days: THE ONE GRADED CELL; expiry days: descriptive),
               15:00 to 15:15, 10:30 to 10:59 and 13:00 to 13:29 (descriptive; the last two are the time-of-day control).
    lot        20 units on every day: SENSEX's lot from the first weekly expiry after 3 January 2025 to today (10 units
               before). Charges and the half-spread are proportional to units, so the 10-unit lot of 2023-2024 earns
               exactly half of every rupee figure; each result is also shown as a percent of that day's entry straddle
               value (20 x the call's plus the put's sale price), averaged over days.
    cost       costs.option_round_trip_bse(20 x sale price, 20 x buy-back price) on each leg, sold to open (The discount broker, at
               BSE's own exchange charge), plus the STATED half-spread: 0.10% of each leg's price on entry and on exit,
               20 x 0.001 x (call in + put in + call out + put out) a straddle. Break-even half-spread = the average after
               charges and before any spread, divided by the average of 20 x (call in + put in + call out + put out): the
               one share of each leg's price at which the average profit is zero; also in rupees a unit (the average
               divided by 4 x 20), for comparison with rows 60-64.
    t          the luck-wobble: mean / (sd / sqrt(days)), one trade a day per cell.
    GATE       LINE 1 is YES if the 15:00-to-15:29 sale on ordinary days makes money after cost with t above 2 over the
               whole window the chosen source covers; otherwise NO.
    calmer     descriptive: the graded cell on the calmer and the wilder half of its days, split at the median of the
               index's range so far that day (highest high minus lowest low over the 09:15 to 15:00 bars, as a percent of
               the 15:00 close: known at the moment of sale); a day at the median counts as calmer. And each calendar year.
    path       descriptive: the 15:00 straddle's value at every minute 15:01 to 15:29 minus its 15:00 value, per lot of 20
               and as a percent of its 15:00 value, median over days, ordinary and expiry days apart, all years and each
               year; carried prices allowed (each contract's last trade, the peek's part 2), strike from nearest_pair with
               a price at every minute. "The drop sits in the last minute": the median step 15:28 to 15:29, and the
               average change over 15:00-15:15, 15:15-15:28 and 15:28-15:29 as shares of the average change 15:00-15:29.
    NIFTY      the same extraction and arithmetic run on the NIFTY chains (option_chain_loader.py, data/NIFTY
               50_minute.csv, lot 75) must reproduce the peek's 20 printed figures (row 64's tie-out list) before any
               SENSEX trade is computed.
    sizing     the test capital. Margin for a short at-the-money straddle: SENSEX's own if a page read gives it; otherwise 13% of
               the contract value (20 x the median 15:00 index of the graded days), NIFTY's SPAN-plus-exposure ratio
               verified for 18 Sep 2026 (row 50), borrowed and said so. All-in = the most lots the margin allows;
               risk-managed = the most lots whose worst losing run on the graded record, in date order, stays at or under
               20% of capital. Profit per month = the total over the graded days / the months from the first to the last
               graded day.

WHAT WAS SEEN BEFORE THESE RULES WERE FIXED (2026-10-02; stated so the reader can judge)
    The Dhan file's codes 2 and 3: spot and strike levels only, every bar stamped 15:00-15:29 dropped before looking.
    Dataset listings, READMEs, file names, sizes and schemas (column names and types, row counts) of the two Hugging Face
    datasets, a GitHub repository's file names, and the schemas of four parquet files: no row of any of them. While
    finding BSE's file formats, the first rows of BSE's daily records for two days: 2025-08-05 (one SENSEX call far out of
    the money, 84900 for 12 August, at Rs 4-8) and 2023-10-16 (five SENSEX options of the 20 October expiry near the
    money, their day open, high, low and close). These are whole-day prices from BSE, not one-minute bars; no 15:00 or
    15:29 price, and no change between them, of any SENSEX option had been seen. NIFTY's and BANKNIFTY's results (rows
    56, 60, 62, 64) are known: they are why this row exists.

AFTER THE RULES WERE FIXED AND BEFORE THE CHOICE (2026-10-02; nothing stamped 15:00 or later was read)
    Stage A was first run on candidate C with the BSE days downloaded by then (to 2025-04, then to 2025-09). C's open fell
    short of its bar, so the open was examined further, on day opens and bars before 15:00 only: C equals BSE's open on
    every contract-day of every month from 2023-10 to 2024-12 and on about half from 2025-01 on, worst on the busiest
    contracts; R equals BSE's open on 94-100% in every quarter from 2024-10; C and R agree on 92% of bars in 2024-Q4 and
    on 73-78% of bar opens from 2025; C's raw files hold no duplicate bars, so the change is in C, not in the conversion.
    (These were scratch checks, not reproduced by this file; the by-month open match it does compute is in the table.)
    The rule was then applied as written, on all of BSE's days, and chose R. The NIFTY tie-out ran before any SENSEX
    trade was computed.

KNOWN LIMITS, stated up front
    The sources hold last trades, not quotes: a minute close is the last deal, not a fill. No SENSEX bid or ask exists in
    the project, so the half-spread is a stated 0.10% of price (NIFTY's measured share, row 62), not measured. Neither
    source names its upstream feed for certain (C powers a backtester; R says Upstox's expired-contract service). R has
    no index file, so the index comes from C's SENSEX minute file, checked in stages A and B; it ends 2026-07-02. The
    window shares its days with NIFTY's graded and partly-seen months (rows 60-62), so SENSEX is a second market on the
    same days, not an independent sample of days. SENSEX's weekly expiry moved from Friday to Tuesday (January 2025) and
    to Thursday (September 2025). Licences: C is CC BY-NC 4.0, R "other": private research only, never republish.
```

## Step 1: finding a SENSEX one-minute option source

One row is one place searched, in the registered order, with what it holds for SENSEX weekly options.

- place searched: the file, dataset or repository
- what it holds: what its bytes or listing show
- SENSEX weekly options, one-minute?: yes or no
- coverage: the dates it would give

| place searched | what it holds | SENSEX weekly options, one-minute? | coverage |
|:---|---:|---:|---:|
| Dhan file (rahultr1), expiry codes 2 and 3 | NIFTY's second and third weekly expiries on all 387 days, matched to NSE's NIFTY records; 1,572 stray code-2 rows and 36,272 stray code-3 rows at BANKNIFTY's level (spot 47,988 to 68,102) or near 12,000; no row with a spot or strike from 70,000 to 90,000 | no | none |
| Kaggle, 25 searches (sensex options, sensex minute, bse options, bankex, sensex intraday and others) | SENSEX index minute files (sandeepkapri, 2018-03 to 2024-03), daily index files, one BANKNIFTY vendor sample | no | none |
| GitHub AbhishekKoshta/download-free-data | Upstox pulls of SENSEX at-the-money strikes on expiry days only | yes, 3 expiry days | 2026-09-17, 09-24, 10-01 |
| Hugging Face codepyx23/india-index-options-1m (C) | one file per SENSEX expiry: 1-minute OHLC, volume, open interest; a SENSEX index minute file; CC BY-NC 4.0 | yes | 148 expiries, 2023-08-11 to 2026-07-30 |
| Hugging Face rissin/nse-options-intraday (R) | Upstox expired-contract 1-minute candles, one file per year; no index file; licence "other" | yes | from October 2024 |

What this table says: the Dhan file holds no SENSEX, and Kaggle has none, but two free Hugging Face datasets hold SENSEX weekly options at
one minute, so the row can be run.

Worth noticing: both Hugging Face datasets were found by a web search, not by Kaggle's: they were made public in September 2026.

Sources: Web - huggingface.co/datasets/codepyx23/india-index-options-1m; Web - huggingface.co/datasets/rissin/nse-options-intraday; Web -
github.com/AbhishekKoshta/download-free-data; Web - kaggle.com public dataset listing. Validate before quoting.

## Steps 1 and 2: choosing and validating the source against BSE's own records

BSE's daily records: 738 trading days, 2023-08-01 to 2026-07-31, read from bseindia.com's equity-derivatives bhavcopy (the day's official
file of every contract's open, high, low and close) at one request every 1.2 seconds. Stage A ran first and read no bar stamped 15:00 or
later; stage B ran on the chosen source only.

One row is one check of the registered rules, run on each candidate before any trade was computed.

- check: the question asked of the source
- C (codepyx23): the result for candidate C, Hugging Face codepyx23/india-index-options-1m
- R (rissin, Upstox): the result for candidate R, Hugging Face rissin/nse-options-intraday
- bar: the mark it had to reach, or reported if it only describes

| check | C (codepyx23) | R (rissin, Upstox) | bar |
|:---|---:|---:|---:|
| days whose contract is BSE's nearest expiry | 674 (2023-08-07 to 2026-05-21) | 434 (2024-10-01 to 2026-07-16) | reported |
| ordinary days with an at-the-money pair traded at 14:59 | 525 of 530 | 329 of 341 | the more wins, of those that qualify |
| day open equal to BSE's, to the paisa | 66.4% of 116,858 contract-days | 98.8% of 95,944 contract-days | at least 90% |
| day open within 1% of BSE's | 71.9% | 100.0% | reported |
| the index file within 1 point of the independent minute file, same stamp | 99.8% of 54,855 minutes on 159 days | uses C's index file | at least 90% |
| the same, one minute earlier / later | 6.2% / 6.1% | uses C's index file | below the same stamp |
| 09:15 index open within 10 points of Yahoo's daily open | 19.8% of 712 days (median gap 33.7 points) | uses C's index file | reported |
| first bar of the day stamped 09:15 | 672 of 673 days | 432 of 433 days | every day |
| option-implied index closest to the index file at the same stamp | 579 of 672 days; median gap 10.0 points (a minute off: 15.1, 13.4) | 361 of 418 days; median gap 10.1 points (a minute off: 15.7, 13.7) | same stamp closest |
| zero-volume bars (before 15:00) | 0.00% of bars | 34.40% of bars | reported |
| NIFTY bars equal to the project's NIFTY files, to the paisa | 90.6% of 3,396,359 minutes on 125 days | 72.4% of 911,429 minutes on 22 days | reported |
| QUALIFIES (open and index bars) | no | yes | both bars |
| CHOSEN | no | yes | the rule |
| stage B: day high equal to BSE's, to the paisa | not run (not chosen) | 98.5% of 96,728 | at least 90% |
| stage B: day low equal to BSE's, to the paisa | not run (not chosen) | 98.5% of 96,728 | at least 90% |
| stage B: last bar's close equal to BSE's last trade (2024 on) / within 1% | not run (not chosen) | 95.8% / 97.8% of 96,728 | reported |
| stage B: last bar's close equal to BSE's close / within 1% | not run (not chosen) | 8.4% / 14.8% of 96,728 | reported |
| stage B: VALIDATED | n/a | yes | high and low |

What this table says: R (rissin, Upstox) is chosen and validated: its day open, high and low equal BSE's own records on 98.8%, 98.5% and
98.5% of contract-days, and its bars are stamped the way every other file here is.

Worth noticing: C (codepyx23) fails the open bar: its open equals BSE's on 100.0% of contract-days from October 2023 to December 2024 (no
month below 100.0%) but on 50.2% from January 2025 (months 44.4% to 54.6%), so its longer calendar could not be used.

## Step 3: the cost

BSE charges SENSEX options Rs 3,250 a crore of premium turnover, 0.0325% (BSE notice 20240927-37 of 27 September 2024, effective 1 October
2024); the discount broker's charge page, read 2026-10-02, shows "BSE: 0.0325% (on premium)" beside NSE's 0.03553%. costs.option_round_trip_bse is
new; nothing else in costs.py changed.

Sources: Web - the broker's published charges page; Web - zerodha.com/charges; Web -
nsearchives.nseindia.com/corporate/BSE_27092024184037_NSEintimation.pdf (BSE's notice as filed). Validate before quoting.

One row is one item of what a SENSEX straddle round trip costs: one lot of 20 units of the call and of the put, sold at 15:00 and bought
back at 15:29, at the graded days' median prices.

- item: the charge
- rate: how it is set
- Rs a straddle lot of 20: rupees on one straddle round trip at the median prices
- % of the straddle's sale value: the same as a percent of the straddle's 15:00 sale value

| item | rate | Rs a straddle lot of 20 | % of the straddle's sale value |
|:---|---:|---:|---:|
| BSE exchange charge | 0.0325% of premium, both sides | 9.95 | 0.065% |
| STT | 0.15% of the sell premium | 22.94 | 0.150% |
| stamp duty | 0.003% of the buy premium | 0.46 | 0.003% |
| SEBI fee | Rs 10 a crore, both sides | 0.03 | 0.000% |
| GST | 18% of exchange charge and SEBI fee | 1.80 | 0.012% |
| all charges, costs.option_round_trip_bse | the sum, as charged in every table | 35.18 | 0.230% |
| the stated half-spread | 0.10% of each leg's price, on entry and on exit | 30.61 | 0.200% |
| everything charged | charges plus the half-spread | 65.79 | 0.430% |
| beside: the same at NSE's rates (costs.option_round_trip) | not charged | 36.45 | 0.238% |

What this table says: charges take 0.230% of the straddle and the stated half-spread 0.200%, Rs 66 a round trip in all on a Rs 15,294
straddle.

Worth noticing: BSE's lower exchange charge saves only Rs 1.28 a straddle against NSE's rates; the stated spread, which no SENSEX quote here
measures, is 47% of everything charged.

## The NIFTY tie-out and the days used

Before any SENSEX trade was computed, this file's extraction and arithmetic were run on the NIFTY chains of the discovery peek
(60_peek_close_dip.py, 2020-01 to 2024-10). They reproduced 20 of the peek's 20 printed figures exactly (day counts, break-even
half-spreads, path medians, yearly falls), so the SENSEX numbers below come from the code that found NIFTY's dip.

SENSEX days: 434 trading days in the chosen source, giving 329 ordinary and 90 expiry days traded at 15:00 and 15:29; 0 dropped for want of
a strike within 100 points with both legs traded; the strike was the listed one nearest the index on 99.3% of trades.

15 days are dropped: 2 Diwali (Muhurat) sessions held after 13:00 (2024-11-01, 2025-10-21) and 13 days on which the index file has no 15:00
or 15:29 bar (2025-09-26, 2025-10-10, 2025-10-30, and 2026-07-03 to 2026-07-16 after the file ends). Before that, 7 of BSE's days in R's
window were not used because R's nearest contract differs: 5 days, 2024-10-21 to 2024-10-25 (BSE's nearest contract 2024-10-25, R's
2024-10-31); 2 days, 2026-01-09 to 2026-01-12 (BSE's nearest contract 2026-01-15, R's 2026-01-14).

## Step 4: the grade, and the same sale at other times

Why a lot of 20: it is SENSEX's lot from the first weekly expiry after 3 January 2025 to today (10 units before), the lot the owner would
trade. BSE's daily records give 10 units 2024-10-01 to 2025-01-03; 20 units 2025-01-06 to 2025-01-21; 10 units 2025-01-22 to 2025-01-28; 20
units 2025-01-29 to 2026-07-16. Charges and the spread scale with units, so a 10-unit day earns exactly half of every rupee figure.

Source: Web - zerodha.com/z-connect/updates/revision-in-lot-size-for-bse-index-fo-contracts; Web -
sahi.com/blogs/nifty-lot-size-2026-bank-nifty-sensex ("remains 20 in 2026"). Validate before quoting.

One row is one trade, a lot of 20 units of the call and of the put, after the discount broker's charges at BSE's rate and the stated half-spread of
0.10% of each leg's price on every leg each way; only the first row is graded.

- trade: which sale, entry and exit closes, and which days
- days: days traded
- Rs a lot of 20 a day after cost: average profit a day after charges and the half-spread, rupees a lot of 20
- % of the straddle after cost: the same as a percent of the straddle's sale value, averaged over days
- luck-wobbles: its t-stat; the gate needs above 2 on the graded row
- days that made money: days with a profit after cost
- break-even half-spread, % of each leg's price: the break-even spread: the one half-spread, as a share of each leg's price and paid on every leg in and out, at which the average profit would be zero; the charged figure is 0.10%
- break-even half-spread, Rs a unit: the same as one flat rupee figure a unit, as rows 60-64 gave it
- gate: PASS or fail on the registered gate; the other rows are not graded

| trade | days | Rs a lot of 20 a day after cost | % of the straddle after cost | luck-wobbles | days that made money | break-even half-spread, % of each leg's price | break-even half-spread, Rs a unit | gate |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| straddle 15:00 to 15:29, ordinary days (THE GRADED CELL) | 329 | +77 | +0.64% | +1.78 | 181 of 329 | 0.33% | 1.38 | fail |
| straddle 15:00 to 15:29, expiry days | 90 | +202 | +9.87% | +2.12 | 58 of 90 | 7.51% | 2.56 | not graded |
| straddle 15:00 to 15:15, ordinary days | 329 | -95 | -0.54% | -3.39 | 134 of 329 | none: loses with no spread | none | not graded |
| straddle 15:00 to 15:15, expiry days | 90 | +51 | +2.07% | +0.52 | 54 of 90 | 1.87% | 0.67 | not graded |
| straddle 10:30 to 10:59, ordinary days | 329 | -47 | -0.33% | -1.06 | 199 of 329 | none: loses with no spread | none | not graded |
| straddle 10:30 to 10:59, expiry days | 90 | +60 | +1.15% | +0.42 | 56 of 90 | 0.54% | 0.93 | not graded |
| straddle 13:00 to 13:29, ordinary days | 330 | -30 | -0.12% | -1.05 | 191 of 330 | 0.01% | 0.05 | not graded |
| straddle 13:00 to 13:29, expiry days | 90 | +303 | +4.49% | +2.38 | 62 of 90 | 3.30% | 3.91 | not graded |

What this table says: the 15:00-to-15:29 sale on ordinary days misses the gate: Rs +77 a lot a day after cost (+1.78 luck-wobbles).

Worth noticing: only the hold to 15:29 gains on ordinary days: bought back at 15:15 the sale makes Rs -95 (-3.39 luck-wobbles), and the same
29 minutes from 10:30 or 13:00 make Rs -47 and Rs -30; on expiry days, not graded, the 15:00-to-15:29 sale makes Rs +202 (+2.12).

## Is it luck? The calmer half of days, and each year

One row is one group of the graded days (ordinary days, sold at 15:00, bought back at 15:29), after cost; the calmer half is the days whose
index range up to 15:00 was at or below the middle day's.

- group of days: which days
- days: how many days
- Rs a lot of 20 a day after cost: average profit a day, rupees a lot of 20
- % of the straddle after cost: the same as a percent of the straddle's sale value
- luck-wobbles: its t-stat
- days that made money: days with a profit after cost
- straddle at 15:00, Rs a lot: median sale value of the straddle, rupees a lot of 20
- index range to 15:00: median of the day's high minus low from 09:15 to 15:00, as a percent of the 15:00 index, known at the moment of sale
- index at 15:00: median SENSEX level at 15:00, points

| group of days | days | Rs a lot of 20 a day after cost | % of the straddle after cost | luck-wobbles | days that made money | straddle at 15:00, Rs a lot | index range to 15:00 | index at 15:00 |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| all graded days | 329 | +77 | +0.64% | +1.78 | 181 of 329 | 15,525 | 0.83% | 80,642 |
| calmer half (range to 15:00 at or below the median) | 165 | -26 | +0.09% | -0.52 | 85 of 165 | 13,788 | 0.60% | 81,659 |
| wilder half (range to 15:00 above the median) | 164 | +181 | +1.19% | +2.55 | 96 of 164 | 17,594 | 1.14% | 79,002 |
| 2024 | 44 | +137 | +0.84% | +1.42 | 23 of 44 | 16,240 | 1.03% | 80,256 |
| 2025 | 193 | +31 | +0.48% | +0.64 | 103 of 193 | 14,460 | 0.75% | 81,367 |
| 2026 | 92 | +145 | +0.89% | +1.36 | 55 of 92 | 17,856 | 0.97% | 77,152 |

What this table says: the sale gains after cost in every year, but by more than 2 luck-wobbles in none (the best is 2024, +1.42); all of the
gain comes from the wilder half of days.

Worth noticing: the wilder half makes Rs +181 (+2.55) and the calmer half Rs -26 (-0.52). That split was looked at after the grade, so it
would need its own registered test before anyone traded on it; 2024 and 2026 are part-years.

## The minute path of the 15:00 straddle (descriptive, a price path, not a trade)

One row is one minute after 15:00 (or the step between the last two minutes); the strike is fixed at 15:00, and each figure is the middle
day's change in the straddle's value since 15:00.

- minute: the minute whose close is compared with the 15:00 close
- ordinary days, Rs a lot of 20: median (the middle day's value) change since 15:00, rupees a lot of 20; a price path, so no cost
- ordinary days, %: the same as a percent of the 15:00 value
- expiry days, Rs a lot of 20: the same on expiry days, rupees a lot of 20
- expiry days, %: the same on expiry days, percent

| minute | ordinary days, Rs a lot of 20 | ordinary days, % | expiry days, Rs a lot of 20 | expiry days, % |
|:---|---:|---:|---:|---:|
| 15:01 | -14 | -0.09% | -69 | -4.76% |
| 15:02 | -31 | -0.24% | -104 | -9.50% |
| 15:03 | -44 | -0.32% | -171 | -14.45% |
| 15:04 | -56 | -0.35% | -152 | -14.59% |
| 15:05 | -37 | -0.26% | -113 | -11.21% |
| 15:06 | -35 | -0.26% | -170 | -14.74% |
| 15:07 | -64 | -0.43% | -224 | -19.93% |
| 15:08 | -74 | -0.61% | -196 | -22.33% |
| 15:09 | -53 | -0.38% | -250 | -19.09% |
| 15:10 | -16 | -0.13% | -262 | -23.64% |
| 15:11 | -12 | -0.08% | -267 | -27.30% |
| 15:12 | -11 | -0.06% | -259 | -22.67% |
| 15:13 | -13 | -0.08% | -241 | -22.41% |
| 15:14 | -3 | -0.02% | -254 | -22.01% |
| 15:15 | +5 | +0.03% | -286 | -26.45% |
| 15:16 | -8 | -0.06% | -335 | -25.82% |
| 15:17 | -18 | -0.16% | -294 | -24.28% |
| 15:18 | -62 | -0.38% | -260 | -24.83% |
| 15:19 | -30 | -0.22% | -290 | -33.53% |
| 15:20 | +30 | +0.19% | -316 | -32.45% |
| 15:21 | +32 | +0.16% | -329 | -25.33% |
| 15:22 | -54 | -0.30% | -338 | -24.38% |
| 15:23 | -58 | -0.37% | -300 | -22.47% |
| 15:24 | -24 | -0.18% | -310 | -25.52% |
| 15:25 | +2 | +0.01% | -274 | -22.90% |
| 15:26 | -62 | -0.47% | -270 | -22.89% |
| 15:27 | -46 | -0.29% | -259 | -23.18% |
| 15:28 | -79 | -0.61% | -250 | -23.40% |
| 15:29 | -131 | -0.83% | -242 | -22.34% |
| step 15:28 to 15:29 (the last minute) | -65 | -0.42% | -3 | -0.24% |
| straddle at 15:00, Rs a lot of 20 (median) | 15,525 |  | 1,398 |  |
| days with a price at every minute | 329 | 329 | 90 | 90 |

What this table says: on ordinary days the median straddle is -0.83% from its 15:00 value by 15:29 (NIFTY in 2020-24: -1.91%), and the last
minute's median step is -0.42%.

Worth noticing: the path is saw-toothed: after 15:00 the straddle's median one-minute change is +0.16% into each five-minute mark (15:05,
15:10 and so on) and -0.07% in the other minutes; before 15:00 it is +0.024% against -0.023% (330 ordinary days, 13:00 strike); whether the
rhythm is the market's or the feed's bar-building is not tested here. A 15:15 buy-back lands on a bump, while the 15:00 close sits a median
0.23% below 14:59's.

One row is one stretch of the half-hour after 15:00; the change is the straddle's, as a percent of its 15:00 value, averaged over days, so
the first three stretches add up to the last row.

- stretch: from which minute's close to which
- SENSEX ordinary days: average change: average change over the stretch, percent of the 15:00 straddle
- SENSEX ordinary days: luck-wobbles: that average's t-stat
- SENSEX ordinary days: share of the fall: that stretch's part of the whole 15:00-to-15:29 change
- SENSEX expiry days: average change: the same on expiry days
- SENSEX expiry days: share of the fall: its share
- NIFTY ordinary days 2020-24: average change: NIFTY's straddle in the tie-out run, the same code
- NIFTY ordinary days 2020-24: share of the fall: its share

| stretch | SENSEX ordinary days: average change | SENSEX ordinary days: luck-wobbles | SENSEX ordinary days: share of the fall | SENSEX expiry days: average change | SENSEX expiry days: share of the fall | NIFTY ordinary days 2020-24: average change | NIFTY ordinary days 2020-24: share of the fall |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 15:00 to 15:15 | +0.11% | +0.66 | -10% | -2.50% | 24% | -0.34% | 22% |
| 15:15 to 15:28 | -0.66% | -4.18 | 62% | -8.13% | 79% | -0.71% | 47% |
| 15:28 to 15:29, the last minute | -0.52% | -6.28 | 49% | +0.33% | -3% | -0.48% | 31% |
| 15:00 to 15:29, all of it | -1.07% | -4.08 | 100% | -10.29% | 100% | -1.53% | 100% |

What this table says: on SENSEX's ordinary days the last minute alone carries 49% of the average fall (-6.28 luck-wobbles); NIFTY's last
minute carries 31%.

Worth noticing: SENSEX's straddle rises 0.11% on average in the first quarter-hour, where NIFTY's fell 0.34%; on expiry days it falls 10.29%
on average, nearly all before 15:28.

One row is one minute after 15:00 on SENSEX's ordinary days; each column is one year.

- minute: the minute whose close is compared with the 15:00 close, or the last-minute step
- 2024: 2024's median change from 15:00, percent of the straddle; then its median 15:00 straddle, rupees a lot of 20, and its days
- 2025: 2025's median change from 15:00, percent of the straddle; then its median 15:00 straddle, rupees a lot of 20, and its days
- 2026: 2026's median change from 15:00, percent of the straddle; then its median 15:00 straddle, rupees a lot of 20, and its days

| minute | 2024 | 2025 | 2026 |
|:---|---:|---:|---:|
| 15:05 | -1.01% | -0.19% | -0.10% |
| 15:10 | -1.47% | +0.08% | -0.02% |
| 15:15 | -1.32% | +0.46% | -0.17% |
| 15:20 | -0.50% | +0.36% | +0.19% |
| 15:25 | +0.06% | +0.32% | -0.53% |
| 15:27 | -0.26% | -0.04% | -1.11% |
| 15:28 | -0.63% | -0.49% | -0.93% |
| 15:29 | -0.60% | -0.70% | -1.29% |
| step 15:28 to 15:29 (the last minute) | -0.57% | -0.37% | -0.55% |
| straddle at 15:00, Rs a lot of 20 | 16,240 | 14,460 | 17,856 |
| days | 44 | 193 | 92 |

What this table says: in every year the median straddle ends the half-hour 0.60% to 1.29% below its 15:00 value, and every year's last
minute takes 0.37% to 0.57% off it.

## What this would have been worth on the test capital

One row is the graded trade at one position size on the test capital, in lots of 20 units. Risk-managed is the most lots whose worst losing run
stays at or under 20% of capital; all-in is the most the margin allows.

- trade and size: which trade, at which of the two sizes
- lots of 20: how many lots
- margin needed, Rs: the deposit blocked for that many lots, at 13% of the contract value
- profit per month, Rs: total profit after cost over 2024-10-01 to 2026-07-01, divided by its 21.0 months
- worst losing run, Rs: the drawdown: the largest fall from a high point of the running total to a later low, 2024-10-01 to 2026-07-01 in date order
- worst losing run, % of capital: the same as a share of the test capital
- worst single day, Rs: the largest one-day loss at that size

| trade and size | lots of 20 | margin needed, Rs | profit per month, Rs | worst losing run, Rs | worst losing run, % of capital | worst single day, Rs |
|:---|---:|---:|---:|---:|---:|---:|
| straddle 15:00 to 15:29, ordinary days, risk-managed | 4 | 838,678 | +4,841 | -46,493 | 4.6% | -13,037 |
| straddle 15:00 to 15:29, ordinary days, all-in | 4 | 838,678 | +4,841 | -46,493 | 4.6% | -13,037 |

What this table says: the trade fails its gate; the sizes are shown only to complete the record.

Worth noticing: the margin binds first, so the two sizes are the same number of lots.

The margin is an assumption: 13% of the contract value (20 units x the median 15:00 index, 80,642, so Rs 209,670 a lot), NIFTY's ratio for a
short at-the-money straddle on 18 September 2026 (row 50's report, Source: Web - marketcalls.in, validate before quoting). No page read gave
SENSEX's own short-straddle margin (broker calculators need a form or a login; BSE's clearing house serves its risk files only through a
form), so it is borrowed, and a broker can block more.

## Verdict

Row 70 asked whether selling SENSEX's at-the-money straddle at the 15:00 close and buying it back at the 15:29 close made money on ordinary
days after cost by more than 2 luck-wobbles. It made Rs +77 a lot of 20 a day over 329 days, +1.78 luck-wobbles, so it fails.

Does SENSEX give the owner a second market for the closing dip? Not yet. The dip is there, smaller than NIFTY's, and its gain of Rs +77 a
lot a day after cost is 1.78 luck-wobbles from zero, short of 2 on 329 days. It breaks even at a half-spread of 0.33% of price, so it gains
at the stated 0.10%, but not by enough to rule out luck; a measured SENSEX spread, which the project does not have, could move the grade
either way.

## The three things to take away

1. SENSEX's straddle falls into the close, but not by enough. Sold at 15:00 and bought back at 15:29 on ordinary days it made Rs +77 a lot
of 20 a day after cost (+1.78 luck-wobbles, +0.64% of the straddle) over 329 days, 2024-10-01 to 2026-07-01, short of the gate of 2.

2. The shape is NIFTY's, smaller: the median straddle is -0.83% by 15:29 (NIFTY -1.91% in 2020-24), the last minute carries 49% of the
average fall, and bought back at 15:15 the sale loses (Rs -95 a lot).

3. The limits: the only validated source covers 21 months (R, from October 2024), SENSEX trades on NIFTY's days, and the half-spread is a
stated 0.10% of price. A measured SENSEX bid-ask, or more months, could turn this either way; a one-lot SENSEX trial is not justified by
this record.
