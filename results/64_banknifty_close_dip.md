Does BANKNIFTY's at-the-money straddle also fall into the close enough to pay a seller after cost? YES.

On the test capital at the risk-managed size, 13 lots of 15, the 15:00-to-15:29 ordinary-day sale would have made about Rs 29,076 a month in 2020-2024 (worst losing run Rs 89,414, 9% of capital); a test of the mechanism only, since BANKNIFTY has had no weekly expiry since November 2024.

# Row 64 - the closing dip on BANKNIFTY, an independent instrument

Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. Every rupee figure is after
The discount broker's charges and BANKNIFTY's own measured bid-ask, per lot of 15 units unless it says otherwise.

What was tested. Selling BANKNIFTY's at-the-money straddle (its call plus its put at the strike nearest the index) at the 15:00 close and
buying it back at the 15:29 close, on every ordinary trading day (not a weekly expiry day) from January 2020 to October 2024, when BANKNIFTY
still had weekly expiries. NIFTY's straddle falls into the close this way (row 60); BANKNIFTY's options are a separate market no test here
had used.

What happened. On 943 ordinary days the sale made Rs +138 a lot of 15 a day after the discount broker's charges and BANKNIFTY's own half-spread (half
the gap between the best buying and selling quotes, paid on every order; Rs 0.225 a unit, measured here), 1.42% of the straddle's price. Its
t-stat, the luck-wobble (how many times bigger the result is than the amount chance alone moves it), is +7.66.

What it means. Row 64 PASSES its gate of 2. The money has NIFTY's shape: none if the straddle is bought back at 15:15, none in the same
half-hour at 10:30 or 13:00, a third of the fall in the last minute, every year. So the dip looks market-wide, not a NIFTY quirk; but it was
measured on NIFTY's own days, and no quote yet shows the last minute.

## The rule, as registered (row 64, printed as written)

```
ROADMAP ROW 64, AS REGISTERED 2026-10-02 BEFORE ANY BANKNIFTY OPTION PRICE OR QUOTE WAS READ (printed as written)
| 64 | THE CLOSING DIP ON BANKNIFTY, an independent instrument (registered 2026-10-02 before any BANKNIFTY option
price or quote was read in this project) | sell the at-the-money BANKNIFTY call and put, nearest weekly expiry, strike
nearest the index at 15:00, at the 15:00 close and buy both back at the 15:29 close; ordinary days and expiry days
apart; the ONE graded cell is ordinary days, the rest descriptive; the 15:00-to-15:15 sale and the same 29-minute sale
at 10:30 and 13:00 reported beside it | Kaggle ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024, its
BANKNIFTY options folder (2020-01 to 2024-10, when BANKNIFTY had weekly expiries); BANKNIFTY's own half-spread
measured from the BANKNIFTY files of the same gmshroff versions row 62 used | the whole 2020-01 to 2024-10 window
decides: it is NIFTY's discovery window but a different instrument nobody has read | The discount broker charges from costs.py
plus BANKNIFTY's measured median at-the-money half-spread at 15:00-15:30, with the break-even spread | ordinary days
make money after cost with t above 2 | not run | PROPOSED |

THE MEASUREMENTS AND DECISION RULES (fixed 2026-10-02 on the restart, before any BANKNIFTY trade, path, spread or
at-the-money price was computed; printed in the report as written)
    data       Kaggle ayushsacri BANKNIFTY options, 2020-01-01 to 2024-10-31, read with banknifty_chain_loader.py (the
               NIFTY loader's reader with the BANKNIFTY symbol prefix; its fill code is imported unchanged). The index:
               data/NIFTY BANK_minute.csv. A file is used only if its MD5 and size match manifest_md5.csv.
    checks     before any trade, on every file: every symbol parses as BANKNIFTY + expiry + strike + CE/PE (the reader
               stops otherwise); the strike step near the money is 100 points; the file holds one expiry, on or after
               its date and at most 8 calendar days later, and it is the earliest expiry of the whole set on or after
               that date (the nearest weekly); every expiry appears on its own expiry day; on the dates the gmshroff
               snapshots share, the file's expiry equals the snapshots' nearest expiry; the index the options imply
               (strike + call - put at the listed strike nearest the 15:00 index, every minute 14:30-15:29 in which
               both legs traded, less that day's median gap) tracks the BANKNIFTY index file most closely at the same
               stamp, not one minute either side. The lot in force each day: the largest multiple of 5 up to 100 that
               divides at least 98% of the day's traded minute volumes (volumes are in units). The gmshroff BANKNIFTY
               manifest must hold every (version, date) of data/options/gmshroff_manifest.csv.
    clock      every file stamps a bar at the START of its minute, India time: "the HH:MM close" is the last trade of
               the bar stamped HH:MM.
    strike     60_peek_close_dip.nearest_pair, imported unchanged: of the strikes within 100 points of the index close
               at the entry minute (one BANKNIFTY strike step either way; two NIFTY steps), the nearest whose call and
               put both traded in the entry minute and in the exit minute; a tie goes to the lower strike; traded
               minutes only (fill=False). A day with no such strike is dropped, counted.
    trade      SELL the call and the put at the entry close, BUY both back at the exit close, one lot of 15 units each.
               Cells, entry to exit: 15:00 to 15:29 (ordinary days: THE ONE GRADED CELL; expiry days: descriptive),
               15:00 to 15:15, 10:30 to 10:59 and 13:00 to 13:29 (descriptive; the last two are the time-of-day
               control). An expiry day is a day on which the file's contract expires; every other day is ordinary.
    lot        15 units, the lot in force when BANKNIFTY's weekly expiries ended (checked against the traded
               quantities). The discount broker's charges and the half-spread are both proportional to units, so any other lot is
               an exact multiple. Each result is also shown as a percent of that day's entry straddle value (15 x the
               call's plus the put's sale price), averaged over days.
    cost       costs.option_round_trip(15 x sale price, 15 x buy-back price) on each leg, sold to open, the discount broker
               (costs.py, the only cost source), plus BANKNIFTY's measured half-spread h on each leg on entry and on
               exit: 2 legs x 2 sides x 15 units x h = 60h a straddle. h is the measured median at-the-money half-spread
               for the cell's own half-hour and kind of day: 15:00-15:30 for the 15:00 cells (on ordinary days the
               registered figure), 10:30-11:00 and 13:00-13:30 for the two controls. costs.option_half_spread is
               NIFTY's and is not used. Break-even half-spread = the average after charges and before any spread,
               divided by 60.
    spread     the BANKNIFTY gmshroff snapshots (data/options/gmshroff_banknifty_compact.csv.gz) measured with row 62's
               own code, imported unchanged (62_real_spread.prepare: snapshot_flags drops snapshots outside
               09:15-15:30, not-live pages, out-of-order and stale snapshots; a quote with a zero bid or ask, or a bid
               at or above the ask, is not valid), with the BANKNIFTY index file as the reference index; a day with
               fewer than 300 bars in that file (a special session) is dropped. At each kept snapshot the at-the-money
               strike is the strike of the nearest expiry nearest the reference index (a tie: the lower); its call and
               its put each give half-spread = (ask - bid) / 2. Days to expiry on the index file's calendar; ordinary
               days = 1 or more. ERA: the trade is on the nearest WEEKLY expiry, and BANKNIFTY's weeklies ended in
               November 2024; a snapshot file is weekly-era if the expiries it lists include two at most 8 calendar
               days apart. Only weekly-era snapshots set h; the monthly-era ones (nearest contract a monthly) are shown
               beside, never charged. h = the median over valid call and put quotes pooled, at kept snapshots stamped in
               the half-hour (from its first second up to, not including, its end), weekly era, that kind of day.
    t          the luck-wobble: mean / (sd / sqrt(days)), one trade a day per cell.
    GATE       LINE 1 is YES if the 15:00-to-15:29 sale on ordinary days makes money after cost (charges and h) with t
               above 2 over 2020-01 to 2024-10; otherwise NO.
    calmer     descriptive: the graded cell on the calmer and the wilder half of its days, split at the median of the
               BANKNIFTY index's range so far that day (highest high minus lowest low over the 09:15 to 15:00 bars, as a
               percent of the 15:00 close: known at the moment of sale); a day at the median counts as calmer. And the
               graded cell in each calendar year.
    path       descriptive: the 15:00 straddle's value at 15:05, 15:10, 15:15, 15:20, 15:25, 15:27, 15:28 and 15:29
               minus its 15:00 value, per lot of 15 and as a percent of its 15:00 value, median over days, ordinary and
               expiry days apart, all years and each year; carried prices allowed (fill=True, each contract's last
               trade, the peek's part 2), strike from nearest_pair with a price at every mark. "The drop sits in the
               last minute": the median step 15:28 to 15:29, and the average change over three stretches (15:00-15:15,
               15:15-15:28, 15:28-15:29) as shares of the average change 15:00-15:29.
    NIFTY      the same extraction and arithmetic run on the NIFTY chains (option_chain_loader.py, data/NIFTY
               50_minute.csv, lot 75) must reproduce the peek's printed figures (NOTES.md, 2026-10-01: day counts,
               break-even half-spreads, path medians) before any BANKNIFTY figure is read; NIFTY's path is then shown
               beside BANKNIFTY's as a percent of the straddle. These are NIFTY's discovery years, in-sample for NIFTY.
    sizing     the test capital. Margin for a short at-the-money straddle: 13% of the contract value, 15 x the median 15:00
               BANKNIFTY index of the graded days; 13% is NIFTY's SPAN-plus-exposure ratio verified for 18 Sep 2026
               (row 50), borrowed, because BANKNIFTY's own was not looked up (nothing may be downloaded). All-in = the
               most lots the margin allows; risk-managed = the most lots whose worst losing run on the graded cell's
               record, 2020-01 to 2024-10 in date order, stays at or under 20% of capital. Profit per month = the total
               over the graded days / 58.0 months (2020-01-01 to 2024-10-31).

AMENDED AFTER THE FIRST FULL RUN (2026-10-02; it changes no trade, no day and no figure)
    The "earliest expiry" check flagged 5 of 1,203 files. They hold two contracts whose label changed: the June 2023
    monthly, labelled 29 June on 2023-06-23, 26 and 27 and 28 June on 2023-06-28, and a 7 September 2023 label on
    2023-09-01 that later files give as 6 September (which also made 2023-09-07 look as if it skipped an expiry). The
    check now matches a label never held on its own expiry day to the next day's label when each option's open interest
    carries over (median change under 5%, against over 20% across a real expiry, shown as a control). The trades use each
    file's own contract either way, and the expiry-day test (the file's label equals the date) classifies all 1,203
    days the same. That first run printed every result before this check was settled.

WHAT WAS SEEN BEFORE THESE RULES WERE FIXED (2026-10-02, the restart; stated so the reader can judge)
    Row 64's first run downloaded every file used here, wrote the gmshroff BANKNIFTY compact file, its manifest and
    banknifty_chain_loader.py, and was stopped on purpose; its unfinished script and report were moved out of the
    project unread, so nothing it computed was seen. This run, before fixing the rules: the MD5 check (all 1,203 files
    match); the loader's code (read in full, its docstring corrected); the gmshroff BANKNIFTY manifest's metadata (file
    names, snapshot counts and times, and the expiries each file lists: weekly through v65, 2024-10, monthly only from
    v70, 2024-11-28); the first four rows of the compact file (2023-08-11 09:15:03, calls about 1,000 points in the
    money); the first two rows of the 2024-04-01 Kaggle file (a put far out of the money at Rs 1.40-1.45); the
    BANKNIFTY index file's first and last rows and its seven days with under 300 bars. No at-the-money price,
    straddle, spread or 15:00-to-15:29 change of BANKNIFTY had been seen. NIFTY's results (rows 56, 60, 62) are known:
    they are why this row exists.

KNOWN LIMITS, stated up front
    The Kaggle chains hold last trades, not quotes: a minute close is the last deal, not a fill. The spread is
    measured on the weekly-era snapshot days, 2023-08 to 2024-10, and charged on 2020-2024, which assumes spreads were
    no wider earlier. Snapshots lag their stamps about 1.5 minutes (row 62), so no quote sees the final minute. The
    window is NIFTY's discovery window: BANKNIFTY is a different option market but the same days, so the two are not
    independent samples of days. BANKNIFTY has had no weekly expiry since November 2024: this is a test of the
    mechanism, not a trade available today. Licence of both datasets unknown: private research only.
```

## The downloads and the checks, before any trade

Kept from the first run and re-used, nothing fetched again: the BANKNIFTY options folder (data/options/kaggle_ayushsacri/banknifty_options/,
1,203 files, 3.94 GB, with its MD5 list), data/options/gmshroff_banknifty_compact.csv.gz (21.9 MB, 1,339,719 quote rows) and
data/options/gmshroff_banknifty_manifest.csv (one row per snapshot file).

One row is one check the rules set, run on BANKNIFTY's files before any trade was computed.

- check: the question asked of the files
- compared: what was set against what, and how many
- result: what the comparison found
- bar: the mark it had to reach
- passes: yes or NO

| check | compared | result | bar | passes |
|:---|---:|---:|---:|---:|
| the files are the ones downloaded | 1,203 daily files, 3,944,206,614 bytes, against manifest_md5.csv | all 1,203 MD5s (a fingerprint of a file's bytes) and sizes match; none missing, none extra | every file | yes |
| the quote files cover row 62's versions | the 99 (version, date) pairs of row 62's manifest, versions v2 to v117 | all present in the BANKNIFTY manifest (95 used, 4 dated on no trading day) | every pair | yes |
| BANKNIFTY options at BANKNIFTY's strikes | 1,203 files | every symbol is BANKNIFTY + expiry + strike + CE/PE; strike step near the money 100 points on 1,203; a median (middle day) 101 strikes a day from 81% to 115% of the index | every symbol; 100-point step | yes |
| one expiry, the nearest weekly | 1,203 files | one expiry in each, 0 to 8 days ahead in 1,203; the earliest expiry of the set in 1,198, and in all 1,203 once 2 relabelled contracts are matched: their open interest (contracts still open) carries over to the next day's label within 2.7%, against 65% or more across a real expiry | every file | yes |
| every expiry on its own day | 253 expiries to 2024-10-31 | 253 of 253 held on their own expiry day | every expiry | yes |
| the same contract as the quotes | 67 dates shared with the snapshots, 2023-08-11 to 2024-10-30 | the file's expiry is the snapshots' nearest expiry on 67 of 67 | every date | yes |
| the stamps line up | 1,195 days, each minute 14:30-15:29 | the index implied by the at-the-money pair is a median 7.6 points from the index file at the same stamp, 13.0 a minute earlier, 12.9 a minute later; closest at the same stamp on 1,107 days; it sits 0.03% above the index | closest at the same stamp | yes |
| the lot in force | 1,203 days of traded quantities | 20 units 2020-01-01 to 2020-07-23; 25 units 2020-07-24 to 2023-07-20; 15 units 2023-07-21 to 2024-10-31 | readable every day | yes |

What this table says: the files are the downloaded ones and hold BANKNIFTY's nearest weekly options at every minute the index file has,
stamped the same way; the lot was 20, then 25, then 15 units.

Worth noticing: the five files that hold an older label are 2023-06-23, 06-26 and 06-27 (the June 2023 monthly, labelled 29 June, which the
28 June file labels 28 June) and 2023-09-01 and 09-07 (a 7 September label that later files give as 6 September, the week the data's
expiries move from Thursdays to Wednesdays).

## The NIFTY tie-out: is this the discovery peek's method?

One row is one number the discovery peek (60_peek_close_dip.py) printed on the NIFTY chains, 2020-01 to 2024-10, against the same number
from this file's code on the same chains; path figures are price changes, not trades.

- figure: which number; ordinary days are days that are not a weekly expiry day
- the peek (NOTES.md): the number as NOTES.md quotes it, rounded as printed
- this file: the same number from this file's code
- same: yes if the two agree to the printed rounding

| figure | the peek (NOTES.md) | this file | same |
|:---|---:|---:|---:|
| 15:00 to 15:29, ordinary days: days | 943 | 943 | yes |
| 15:00 to 15:29, expiry days: days | 252 | 252 | yes |
| 15:00 to 15:29, ordinary days: break-even half-spread, Rs | 0.69 | 0.69 | yes |
| 15:00 to 15:15, ordinary days: break-even half-spread, Rs | 0.10 | 0.10 | yes |
| path, ordinary days: median change by 15:05, Rs a lot of 75 | -71 | -71 | yes |
| path, ordinary days: median change by 15:10, Rs a lot of 75 | -82 | -82 | yes |
| path, ordinary days: median change by 15:15, Rs a lot of 75 | -86 | -86 | yes |
| path, ordinary days: median change by 15:20, Rs a lot of 75 | -75 | -75 | yes |
| path, ordinary days: median change by 15:25, Rs a lot of 75 | -169 | -169 | yes |
| path, ordinary days: median change by 15:27, Rs a lot of 75 | -131 | -131 | yes |
| path, ordinary days: median change by 15:28, Rs a lot of 75 | -176 | -176 | yes |
| path, ordinary days: median change by 15:29, Rs a lot of 75 | -240 | -240 | yes |
| path, ordinary days: median last-minute step, 15:28 to 15:29, Rs a lot of 75 | -64 | -64 | yes |
| path, ordinary days: median straddle at 15:00, Rs a lot of 75 | 13,489 | 13,489 | yes |
| path, ordinary days: median change 15:00 to 15:29, % of the straddle | -1.9 | -1.9 | yes |
| path, ordinary days: average fall 15:00 to 15:29 in 2020, Rs a lot of 75 | 209 | 209 | yes |
| path, ordinary days: average fall 15:00 to 15:29 in 2021, Rs a lot of 75 | 165 | 165 | yes |
| path, ordinary days: average fall 15:00 to 15:29 in 2022, Rs a lot of 75 | 239 | 239 | yes |
| path, ordinary days: average fall 15:00 to 15:29 in 2023, Rs a lot of 75 | 132 | 132 | yes |
| path, ordinary days: average fall 15:00 to 15:29 in 2024, Rs a lot of 75 | 509 | 509 | yes |

What this table says: all 20 of 20 figures are reproduced exactly, so the BANKNIFTY numbers below come from the code that found NIFTY's dip,
changed only in its folder, index and lot.

## BANKNIFTY's own bid-ask, measured on NSE's quotes

The snapshots are NSE's option-chain page saved about once a minute (row 62's source), here its BANKNIFTY files: 94 trading days, 67 in the
weekly era (2023-08-11 to 2024-10-30) and 27 in the monthly era (2024-11-28 to 2025-12-05), after dropping 2025-10-21 (a Diwali evening
session). Of 33,330 snapshots, 25,532 were kept; 7,127 repeated the one before, 561 carried older data, 110 fell outside the session or were
not live.

One row is one half-hour and kind of day; each cell pools the at-the-money call and put of the nearest expiry over every kept snapshot in
it. The first six rows are weekly-era days, the ones charged.

- half-hour and kind of day: clock time on the snapshot's stamp, and ordinary (1 or more trading days before expiry) or expiry day
- days: trading days with a snapshot in that half-hour
- snapshots: kept snapshots measured
- median half-spread, Rs: the middle half-spread, (ask - bid) / 2, call and put pooled, rupees a unit
- call, Rs: the call's median half-spread, rupees a unit
- put, Rs: the put's median half-spread, rupees a unit
- 90th percentile, Rs: the half-spread only 1 quote in 10 exceeds, rupees a unit
- spread, % of mid-quote: the middle full spread as a percent of the mid-quote, the halfway price
- at-the-money option's mid-quote, Rs: the middle price of one at-the-money option, rupees a unit, for scale
- charged: whether the trades below pay it

| half-hour and kind of day | days | snapshots | median half-spread, Rs | call, Rs | put, Rs | 90th percentile, Rs | spread, % of mid-quote | at-the-money option's mid-quote, Rs | charged |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 15:00-15:30, ordinary days (the registered figure) | 55 | 1,163 | 0.225 | 0.225 | 0.225 | 0.425 | 0.18 | 252 | yes, graded cell |
| 15:00-15:30, expiry days | 12 | 237 | 0.025 | 0.025 | 0.025 | 0.075 | 0.76 | 8 | yes |
| 10:30-11:00, ordinary days | 55 | 1,304 | 0.225 | 0.250 | 0.225 | 0.425 | 0.17 | 274 | yes |
| 10:30-11:00, expiry days | 12 | 292 | 0.100 | 0.100 | 0.100 | 0.150 | 0.22 | 98 | yes |
| 13:00-13:30, ordinary days | 55 | 1,330 | 0.225 | 0.225 | 0.200 | 0.400 | 0.17 | 258 | yes |
| 13:00-13:30, expiry days | 12 | 300 | 0.075 | 0.075 | 0.075 | 0.150 | 0.23 | 70 | yes |
| beside: 15:00-15:30, ordinary days, monthly era | 24 | 506 | 0.550 | 0.675 | 0.500 | 0.950 | 0.22 | 568 | no |
| beside: 15:00-15:30, ordinary days, both eras pooled | 79 | 1,669 | 0.275 | 0.300 | 0.275 | 0.725 | 0.19 | 305 | no |

What this table says: BANKNIFTY's registered figure, at the money on ordinary days at 15:00-15:30, is Rs 0.225 a unit, more than twice
NIFTY's Rs 0.10 in rupees (row 62) and about the same share of the price (0.18% of the mid-quote, NIFTY 0.19-0.20%).

Worth noticing: the monthly-era options, after the weeklies ended, quote a median Rs 0.550, but they are monthly contracts with weeks left
to run, priced near Rs 568 a unit, not the weekly the trade sold, so they are shown and not charged.

One row is one Kaggle version of the snapshots, about a week of files, in calendar order.

- version: the Kaggle version
- dates: its first and last trading day
- era: weekly if its files list two expiries at most 8 days apart, else monthly
- days: trading days in it
- ordinary days, 15:00-15:30, Rs: median at-the-money half-spread at the close on ordinary days, rupees a unit
- expiry days: expiry days in it
- expiry days, 15:00-15:30, Rs: the same on expiry days, rupees a unit
- at-the-money option's mid-quote, Rs: middle price of one at-the-money option at the close on ordinary days, rupees a unit

| version | dates | era | days | ordinary days, 15:00-15:30, Rs | expiry days | expiry days, 15:00-15:30, Rs | at-the-money option's mid-quote, Rs |
|:---|---:|---:|---:|---:|---:|---:|---:|
| v2 | 2023-08-11 to 2023-08-28 | weekly | 11 | 0.150 | 2 | 0.050 | 195 |
| v5 | 2023-09-15 to 2023-09-18 | weekly | 2 | 0.150 | 0 | n/a | 196 |
| v10 | 2023-10-06 to 2023-10-11 | weekly | 4 | 0.125 | 1 | 0.025 | 193 |
| v15 | 2023-11-09 to 2023-11-15 | weekly | 4 | 0.150 | 1 | 0.025 | 196 |
| v20 | 2023-12-14 to 2023-12-20 | weekly | 5 | 0.175 | 1 | 0.050 | 225 |
| v25 | 2024-01-18 to 2024-01-24 | weekly | 4 | 0.325 | 0 | n/a | 361 |
| v30 | 2024-02-22 to 2024-02-28 | weekly | 5 | 0.325 | 0 | n/a | 378 |
| v35 | 2024-03-28 to 2024-04-03 | weekly | 4 | 0.200 | 1 | 0.025 | 226 |
| v40 | 2024-05-02 to 2024-05-08 | weekly | 5 | 0.275 | 1 | 0.025 | 311 |
| v45 | 2024-06-06 to 2024-06-12 | weekly | 5 | 0.337 | 1 | 0.025 | 425 |
| v50 | 2024-07-11 to 2024-07-16 | weekly | 4 | 0.225 | 1 | 0.025 | 271 |
| v55 | 2024-08-16 to 2024-08-21 | weekly | 4 | 0.200 | 1 | 0.050 | 253 |
| v60 | 2024-09-19 to 2024-09-25 | weekly | 5 | 0.225 | 1 | 0.025 | 262 |
| v65 | 2024-10-24 to 2024-10-30 | weekly | 5 | 0.325 | 1 | 0.025 | 300 |
| v70 | 2024-11-28 to 2024-12-04 | monthly | 5 | 0.750 | 0 | n/a | 768 |
| v95 | 2025-07-03 to 2025-07-09 | monthly | 5 | 0.688 | 0 | n/a | 721 |
| v100 | 2025-08-07 to 2025-08-13 | monthly | 5 | 0.575 | 0 | n/a | 541 |
| v105 | 2025-09-11 to 2025-09-17 | monthly | 2 | 0.350 | 0 | n/a | 416 |
| v110 | 2025-10-16 to 2025-10-20 | monthly | 3 | 0.500 | 0 | n/a | 431 |
| v115 | 2025-11-20 to 2025-11-26 | monthly | 5 | 0.375 | 1 | 0.050 | 264 |
| v117 | 2025-12-04 to 2025-12-05 | monthly | 2 | 0.675 | 0 | n/a | 615 |

What this table says: in the weekly era the close's half-spread stays between Rs 0.125 and Rs 0.337 in every version, wider when the option
is dearer.

Worth noticing: on expiry days at the close the option is nearly worthless and the half-spread is one tick, Rs 0.025, in most weeks.

## The days used

One row is one instrument's sample, counted for the 15:00-to-15:29 sale.

- sample: which instrument and years
- trading days: days with an option-chain file
- 15:00 straddle sales: ordinary days: days traded that are not a weekly expiry day
- 15:00 straddle sales: expiry days: days on which the contract expired
- days dropped: no bar at 15:00 or 15:29: special sessions and short days with no index or option bar at a needed minute
- days dropped: no strike with both legs traded: days with no strike within 100 points whose call and put both traded at 15:00 and 15:29
- strike was the nearest listed: share of trades whose strike was the listed strike nearest the index

| sample | trading days | 15:00 straddle sales: ordinary days | 15:00 straddle sales: expiry days | days dropped: no bar at 15:00 or 15:29 | days dropped: no strike with both legs traded | strike was the nearest listed |
|:---|---:|---:|---:|---:|---:|---:|
| BANKNIFTY, 2020-01 to 2024-10 (graded) | 1203 | 943 | 252 | 8 | 0 | 100.0% |
| NIFTY, the same years (the tie-out, in-sample) | 1203 | 943 | 252 | 7 | 1 | 99.7% |

What this table says: BANKNIFTY gives 943 ordinary and 252 expiry days, the same counts as NIFTY, and its strike is the nearest listed one
on 100.0% of trades.

Worth noticing: the 8 days dropped are 2020-06-04 (its option file, as downloaded, holds only 43 minutes, 09:15 to 09:57); 2021-02-24 (the
index file holds only 54 bars that day); 4 one-hour Diwali evening (Muhurat) sessions (2020-11-14, 2021-11-04, 2022-10-24, 2023-11-12); 2
short Saturday sessions (2024-03-02, 2024-05-18).

## The grade, and the same sale at other times

Why a lot of 15: it is the lot in force for the last stretch of weekly expiries in this data (from 2023-07-21, read from the traded
quantities). The discount broker's charges and the spread both scale with units, so the 25-unit lot of 2020-2023 would earn exactly 25/15 of every
rupee figure; the percent column needs no lot at all.

One row is one trade, a lot of 15 units of the call and of the put, after the discount broker's charges and BANKNIFTY's measured half-spread on every
leg each way; only the first row is graded.

- trade: which sale, entry and exit closes, and which days
- days: days traded
- half-spread charged, Rs a unit: BANKNIFTY's measured median for that half-hour and kind of day, paid on each leg on entry and on exit
- Rs a lot of 15 a day after cost: average profit a day after charges and the half-spread, rupees a lot of 15
- % of the straddle after cost: the same as a percent of the straddle's sale value, averaged over days
- luck-wobbles: its t-stat; the gate needs above 2 on the graded row
- days that made money: days with a profit after cost
- break-even half-spread, Rs: the break-even spread: the one half-spread, paid on every leg in and out, at which the average profit would be zero, rupees a unit
- gate: PASS or fail on the registered gate; the other rows are not graded

| trade | days | half-spread charged, Rs a unit | Rs a lot of 15 a day after cost | % of the straddle after cost | luck-wobbles | days that made money | break-even half-spread, Rs | gate |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| straddle 15:00 to 15:29, ordinary days (THE GRADED CELL) | 943 | 0.225 | +138 | +1.42% | +7.66 | 635 of 943 | 2.52 | PASS |
| straddle 15:00 to 15:29, expiry days | 252 | 0.025 | +224 | +21.29% | +4.62 | 179 of 252 | 3.75 | not graded |
| straddle 15:00 to 15:15, ordinary days | 943 | 0.225 | -3 | -0.08% | -0.24 | 472 of 943 | 0.18 | not graded |
| straddle 15:00 to 15:15, expiry days | 252 | 0.025 | +147 | +14.34% | +3.34 | 179 of 252 | 2.47 | not graded |
| straddle 10:30 to 10:59, ordinary days | 939 | 0.225 | -27 | -0.32% | -1.79 | 540 of 939 | none: loses with no spread | not graded |
| straddle 10:30 to 10:59, expiry days | 252 | 0.100 | -10 | -0.01% | -0.27 | 179 of 252 | none: loses with no spread | not graded |
| straddle 13:00 to 13:29, ordinary days | 943 | 0.225 | +3 | +0.05% | +0.32 | 592 of 943 | 0.28 | not graded |
| straddle 13:00 to 13:29, expiry days | 252 | 0.075 | +64 | +1.91% | +1.98 | 182 of 252 | 1.15 | not graded |

What this table says: the 15:00-to-15:29 sale on ordinary days clears the gate: Rs +138 a lot a day after cost (+7.66 luck-wobbles), and it
would still break even at a half-spread of Rs 2.52, against the Rs 0.225 measured.

Worth noticing: on ordinary days only the sale held to 15:29 makes money: bought back at 15:15 it makes Rs -3 (-0.24), and the same 29
minutes from 10:30 or 13:00 make Rs -27 and Rs +3, so the fall belongs to the last quarter-hour, as on NIFTY.

## Is it luck? The calmer half of days, and each year

One row is one group of the graded days (ordinary days, sold at 15:00, bought back at 15:29), after cost; the calmer half is the days whose
index range up to 15:00 was at or below the middle day's.

- group of days: which days
- days: how many days
- Rs a lot of 15 a day after cost: average profit a day, rupees a lot of 15
- % of the straddle after cost: the same as a percent of the straddle's sale value
- luck-wobbles: its t-stat
- days that made money: days with a profit after cost
- straddle at 15:00, Rs a lot: median sale value of the straddle, rupees a lot of 15
- index range to 15:00: median of the day's high minus low from 09:15 to 15:00, as a percent of the 15:00 index, known at the moment of sale
- index at 15:00: median BANKNIFTY level at 15:00, points

| group of days | days | Rs a lot of 15 a day after cost | % of the straddle after cost | luck-wobbles | days that made money | straddle at 15:00, Rs a lot | index range to 15:00 | index at 15:00 |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| all graded days | 943 | +138 | +1.42% | +7.66 | 635 of 943 | 8,339 | 1.34% | 37,975 |
| calmer half (range to 15:00 at or below the median) | 472 | +98 | +1.25% | +6.97 | 308 of 472 | 7,242 | 0.93% | 43,065 |
| wilder half (range to 15:00 above the median) | 471 | +177 | +1.59% | +5.37 | 327 of 471 | 9,986 | 2.04% | 34,853 |
| 2020 | 198 | +147 | +0.93% | +2.48 | 123 of 198 | 9,270 | 2.31% | 22,784 |
| 2021 | 194 | +137 | +1.39% | +4.20 | 131 of 194 | 8,862 | 1.60% | 35,279 |
| 2022 | 195 | +134 | +1.38% | +3.40 | 139 of 195 | 9,285 | 1.34% | 37,940 |
| 2023 | 193 | +92 | +1.45% | +3.85 | 125 of 193 | 6,548 | 0.91% | 43,879 |
| 2024 | 163 | +186 | +2.06% | +5.44 | 117 of 163 | 9,076 | 1.14% | 49,444 |

What this table says: the sale makes money after cost in both halves and in every year, more than 2 luck-wobbles in each: the weakest year
is 2020 (+2.48), the strongest 2024 (+5.44).

Worth noticing: the rupee figures grow with BANKNIFTY's level (about 22,784 in 2020, 49,444 in 2024); as a percent of the straddle the years
run from 0.93% to 2.06%, and the calmer half keeps 1.25% against the wilder half's 1.59%.

## The minute path of the 15:00 straddle (descriptive, a price path, not a trade)

One row is one minute after 15:00 (or one step between two minutes); each column is one instrument and kind of day, with the strike fixed at
15:00.

- minute: the minute whose close is compared with the 15:00 close; the step rows compare two minutes
- BANKNIFTY, ordinary days, Rs a lot of 15: median (the middle day's value) change in the straddle's value from 15:00, rupees a lot of 15; a price path, so no cost
- BANKNIFTY, ordinary days, %: the same as a percent of the 15:00 value, median
- BANKNIFTY, expiry days, %: the same on expiry days, percent
- NIFTY, ordinary days, %: NIFTY's straddle on the same years, the same code, percent
- NIFTY, expiry days, %: the same on NIFTY's expiry days, percent

| minute | BANKNIFTY, ordinary days, Rs a lot of 15 | BANKNIFTY, ordinary days, % | BANKNIFTY, expiry days, % | NIFTY, ordinary days, % | NIFTY, expiry days, % |
|:---|---:|---:|---:|---:|---:|
| 15:05 | -33 | -0.39% | -21.12% | -0.51% | -21.16% |
| 15:10 | -50 | -0.58% | -31.45% | -0.56% | -26.82% |
| 15:15 | -34 | -0.45% | -31.96% | -0.61% | -31.35% |
| 15:20 | -43 | -0.57% | -36.76% | -0.54% | -28.29% |
| 15:25 | -91 | -1.10% | -38.72% | -1.26% | -30.81% |
| 15:27 | -81 | -1.00% | -39.17% | -0.99% | -30.64% |
| 15:28 | -101 | -1.28% | -39.48% | -1.31% | -30.59% |
| 15:29 | -167 | -2.04% | -39.83% | -1.91% | -30.52% |
| step 15:20 to 15:25 | -48 | -0.62% | -3.33% | -0.81% | -2.18% |
| step 15:28 to 15:29 (the last minute) | -49 | -0.59% | -0.28% | -0.47% | -0.19% |
| days with a price at every mark | 943 | 943 | 251 | 943 | 252 |

What this table says: BANKNIFTY's straddle follows NIFTY's path: a median -2.04% by 15:29 against NIFTY's -1.91%, the same dip at 15:25 and
partial rebound at 15:27, and a last-minute step of -0.59% against -0.47%.

Worth noticing: on expiry days the straddle loses a median 40% of its value by 15:29 on BANKNIFTY and 31% on NIFTY, nearly all of it before
15:25 and almost none in the last minute.

One row is one stretch of the half-hour after 15:00 on ordinary days; the change is the straddle's, as a percent of its 15:00 value,
averaged over days, so the first three stretches add up to the last row.

- stretch: from which minute's close to which
- BANKNIFTY: average change: average change over the stretch, percent of the 15:00 straddle
- BANKNIFTY: luck-wobbles: that average's t-stat
- BANKNIFTY: share of the fall: that stretch's part of the whole 15:00-to-15:29 average change
- NIFTY: average change: the same for NIFTY, the same years and code
- NIFTY: luck-wobbles: its t-stat
- NIFTY: share of the fall: its share

| stretch | BANKNIFTY: average change | BANKNIFTY: luck-wobbles | BANKNIFTY: share of the fall | NIFTY: average change | NIFTY: luck-wobbles | NIFTY: share of the fall |
|:---|---:|---:|---:|---:|---:|---:|
| 15:00 to 15:15 | -0.33% | -2.93 | 18% | -0.34% | -2.73 | 22% |
| 15:15 to 15:28 | -0.86% | -8.03 | 47% | -0.71% | -6.62 | 47% |
| 15:28 to 15:29, the last minute | -0.65% | -13.36 | 35% | -0.48% | -11.11 | 31% |
| 15:00 to 15:29, all of it | -1.83% | -11.22 | 100% | -1.53% | -9.96 | 100% |

What this table says: the drop sits in the last minute on both: the last minute alone carries 35% of BANKNIFTY's average fall (-13.36
luck-wobbles) and 31% of NIFTY's.

Worth noticing: the first quarter-hour, half of the time, carries 18% of BANKNIFTY's fall and 22% of NIFTY's, while the last minute carries
about a third; on BANKNIFTY's expiry days the last minute holds only 1.5%.

One row is one minute after 15:00 on BANKNIFTY's ordinary days; each column is one year.

- minute: the minute whose close is compared with the 15:00 close, or the last-minute step
- 2020: 2020's median change from 15:00, percent of the straddle; then its median 15:00 straddle, rupees a lot of 15, and its days
- 2021: 2021's median change from 15:00, percent of the straddle; then its median 15:00 straddle, rupees a lot of 15, and its days
- 2022: 2022's median change from 15:00, percent of the straddle; then its median 15:00 straddle, rupees a lot of 15, and its days
- 2023: 2023's median change from 15:00, percent of the straddle; then its median 15:00 straddle, rupees a lot of 15, and its days
- 2024: 2024's median change from 15:00, percent of the straddle; then its median 15:00 straddle, rupees a lot of 15, and its days

| minute | 2020 | 2021 | 2022 | 2023 | 2024 |
|:---|---:|---:|---:|---:|---:|
| 15:05 | +0.10% | -0.17% | -0.30% | -0.68% | -0.86% |
| 15:10 | -0.17% | -0.26% | -0.53% | -0.83% | -1.14% |
| 15:15 | +0.19% | -0.04% | -0.80% | -0.78% | -0.96% |
| 15:20 | +0.30% | -0.65% | -0.92% | -0.54% | -0.79% |
| 15:25 | -0.58% | -1.70% | -1.16% | -1.06% | -0.91% |
| 15:27 | -0.57% | -1.14% | -1.15% | -0.93% | -1.33% |
| 15:28 | -0.64% | -1.53% | -1.35% | -1.28% | -1.79% |
| 15:29 | -1.60% | -2.02% | -2.59% | -2.15% | -2.27% |
| step 15:28 to 15:29 (the last minute) | -0.53% | -0.55% | -0.73% | -0.60% | -0.58% |
| straddle at 15:00, Rs a lot of 15 | 9,270 | 8,862 | 9,285 | 6,548 | 9,076 |
| days | 198 | 194 | 195 | 193 | 163 |

What this table says: in every year the median straddle ends the half-hour 1.60% to 2.59% below its 15:00 value, and every year's last
minute takes 0.53% to 0.73% off it.

Worth noticing: 2020's straddle stood above its 15:00 value as late as 15:20 and still ended the half-hour down.

## What this would have been worth on the test capital

One row is the graded trade at one position size on the test capital, in lots of 15 units. Risk-managed is the most lots whose worst losing run
stays at or under 20% of capital; all-in is the most the margin allows.

- trade and size: which trade, at which of the two sizes
- lots of 15: how many lots
- margin needed, Rs: the deposit blocked for that many lots, at 13% of the contract value
- profit per month, Rs: total profit after cost over 2020-01 to 2024-10, divided by its 58 months
- worst losing run, Rs: the drawdown: the largest fall from a high point of the running total to a later low, 2020-01 to 2024-10 in date order
- worst losing run, % of capital: the same as a share of the test capital
- worst single day, Rs: the largest one-day loss at that size

| trade and size | lots of 15 | margin needed, Rs | profit per month, Rs | worst losing run, Rs | worst losing run, % of capital | worst single day, Rs |
|:---|---:|---:|---:|---:|---:|---:|
| straddle 15:00 to 15:29, ordinary days, risk-managed | 13 | 962,661 | +29,076 | -89,414 | 8.9% | -56,430 |
| straddle 15:00 to 15:29, ordinary days, all-in | 13 | 962,661 | +29,076 | -89,414 | 8.9% | -56,430 |

What this table says: at 13 lots the sale would have made about Rs 29,076 a month over 2020-2024, with a worst losing run of Rs 89,414 (9%
of capital).

Worth noticing: the margin binds first, so the two sizes are the same number of lots.

The margin is an assumption: 13% of the contract value (15 units x the median 15:00 index, 37,975, so Rs 74,051 a lot), NIFTY's ratio for a
short at-the-money straddle on 18 September 2026 (row 50's report, Source: Web - marketcalls.in, validate before quoting). BANKNIFTY's own
margin was not looked up, and a broker can block more.

BANKNIFTY has had no weekly expiry since November 2024, so none of this can be traded today. It is a test of the mechanism behind NIFTY's
closing dip, not a trade.

## Verdict

Row 64 asked whether selling BANKNIFTY's at-the-money straddle at the 15:00 close and buying it back at the 15:29 close made money on
ordinary days after cost by more than 2 luck-wobbles. It made Rs +138 a lot of 15 a day over 943 days, +7.66 luck-wobbles, so it passes.

Is the closing dip market-wide or a NIFTY quirk? Market-wide, on this evidence: a separate option market falls by the same share of its
price, at the same minutes, every year. Two things it cannot say: the days are NIFTY's own (the two straddles' daily changes correlate 0.55,
where 1 is lockstep and 0 is unrelated), and no quote here shows the last minute.

One check NIFTY had and BANKNIFTY lacks: on the same Kaggle source, NIFTY's 15:29 close matched NSE's final trade on 55% of 2024's
contract-days and came within 1% on 79% (row 60). BANKNIFTY's could not be checked, since no NSE file may be read here, and the pass leans
on that 15:29 bar.

## The three things to take away

1. BANKNIFTY's straddle falls into the close too. Sold at 15:00 and bought back at 15:29 on ordinary days it made Rs +138 a lot of 15 a day
after cost (+7.66 luck-wobbles, 1.42% of the straddle), in every year and on calm and wild days alike.

2. It is NIFTY's dip in shape: no money if bought back at 15:15 or in the same half-hour at 10:30 or 13:00, a median -2.0% by 15:29 against
NIFTY's -1.9%, about a third of it in the last minute. That fits intraday positions closing before the bell; it does not prove it.

3. It is a test of the mechanism, not a trade: BANKNIFTY's weeklies ended in November 2024, both instruments were measured on the same days,
and the last minute's quotes are still unseen. The live 15:29 bid-ask log (results/close_spread_log.csv) remains the check for NIFTY.
