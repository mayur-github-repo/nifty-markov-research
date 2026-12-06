Everything here was verified against the real files unless marked unverified.

# Kaggle NIFTY option chains: what the real files hold (2026-10-01)

Terms are in GLOSSARY.md. New ones: **full chain** = every strike of an expiry, not just the at-the-money (ATM) one.
**bid and ask** = the best prices buyers and sellers are quoting; the gap between them is what crossing costs.
**OI** = open interest, contracts still open. **nearest weekly expiry** = the next contract to settle.
**1-minute bar** = one minute's open, high, low, close and volume. **bhavcopy** = NSE's official end-of-day file.

Source: Web - kaggle.com, read through its public API with no login (validate before quoting). Each dataset was
checked on real bytes: one small file downloaded to the scratchpad, or, for one-file giants, byte ranges read from
the start, end and middle ("sampled" below). Nothing was fetched from NSE; the NSE check uses extracts on disk.

## The datasets

One row is one Kaggle dataset holding NIFTY or BANKNIFTY option prices, sizes unzipped, "zip" being the download.

| dataset | what it holds | dates | granularity | full chain? | bid and ask? | size | usable for intraday option tests? |
|:---|:---|:---|:---|:---|:---|:---|:---|
| **ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024** (NIFTY options part **downloaded**) | NIFTY and BANKNIFTY options, futures and index; one file per day | 2020-01-01 to 2024-10-31, all 1,203 trading days | 1-minute OHLC, volume, OI; only minutes that traded | **yes**, nearest weekly expiry only; median 90 strikes (37-156) | no | 7.04 GB (1.18 GB zip); NIFTY options 2.96 GB | **yes** - the only one passing all four bars: 1-minute, full chain, 4.8 years, under 3 GB |
| samardubey/niftybanknifty-options-data | two folders of daily feather files; columns date (+05:30), OHLC, volume, oi, expiry, strike | 2023-01-02 to 2026-04-13 (NIFTY side); BANK to 2026-02-23 | *unverified* (compressed; 8.7 MB a day fits 1-minute) | *unverified* | no | 9.91 GB (4.10 GB zip); NIFTY side 5.96 GB | **no** - NIFTY side alone is twice the 3 GB bar, and no reader is installed |
| pariminikhil/nifty-option-chain-3-oct-24-to-24-mar-26 | NIFTY, up to 10 calendar days before each weekly expiry | expiries 2024-10-03 to 2026-03-24 | 1-minute, **one price (ltp)**, volume, OI, Greeks | yes, strikes up to ~3,400-3,900 points from spot (sampled) | no | 6.82 GB, one CSV (1.71 GB zip) | **no** - 17.5 months, over 3 GB, no open/high/low |
| senthilkumarvaithi/historical-nifty-options-2024-all-expiries | NIFTY, every live expiry each day, one file per (expiry, day) | 2024-01-01 to 2024-12-31 (245 days) | 1-minute OHLC, OI, volume; every minute filled | yes, 85 strikes on the nearest | no | 2.72 GB (0.43 GB zip) | **no** - one year; bars match NSE less well |
| rahultr1/nifty-options-weekly-1min-2025-01-01-to-2026-07-25 | NIFTY from Dhan: 3 expiries, strikes ATM-10 to ATM+10 re-picked every minute | 2025-01 to 2026-07-24 | 1-minute OHLC, volume, OI, iv, spot | near-ATM only (21 per side) | no | 1.88 GB, one CSV | **downloaded 2026-10-02** to data/options/kaggle_rahultr1/ for rows 60-61 (its 2025-01 to 2025-07-02 and 2026-07 are months no test had read) |
| gmshroff/option-chains | NIFTY and BANKNIFTY NSE option-chain snapshots, all expiries | each weekly version keeps ~5 days; versions checked span 2022-04 to 2025-12 | a snapshot about every 63 seconds (sampled) | yes | **yes**, with quantities | 0.17 GB now; 0.2-0.65 GB per version | **no** for backtests (history split over 117 versions); **yes** to measure the spread |
| teddykayal/nse-nifty-options-tracked-on-16-04-2026 | NIFTY NSE option-chain snapshots, 18 expiries | one day, 2026-04-16 | snapshots, 09:14-15:30 | yes | yes | 1.51 GB | **no** - one day |
| kaalicharan9080/nse-future-and-options-data | NSE F&O contracts, stocks and indices | 13 daily files: 11 in Oct 2024, 2024-11-03, 2020-10-25 | 1-minute OHLC, volume, OI | *unverified* | no | 1.40 GB | **no** - 13 days |
| namanbatheja/nifty-options-dataset | NIFTY weekly options | first row 2024-03-01, last 2024-05-31 | 1-minute OHLC, OI, volume | *unverified* | no | 0.26 GB, one CSV | **no** - 3 months |
| rahultr1/nifty-options-chain-2024-to-2026 | a 197-column machine-learning table with trade labels | 2024-12 to 2025 in the rows read | mostly daily bars | no | no | 0.83 GB, one CSV | **no** - derived features, not a chain |
| amogharyan10 NIFTY and BANKNIFTY daily options | NSE daily records, one row per contract per day | first rows 2001-08-31 and 2005-09-09; full range *unverified* | daily | yes | no | 1.11 GB and 0.58 GB | **no** - daily only |
| small or daily sets (djjain21, himanidh, shashwatwork, shankhapatsa, atharvaanilwadkar, sahilsavliya) | one BANKNIFTY contract for Jan 2026 (a vendor sample), or daily bhavcopy rows and strangle legs | various | 1-minute for djjain21; daily for the rest | no | no | under 0.45 GB each | **no** - one contract or daily |

What this table says: one free dataset gives multi-year minute-level full chains under 3 GB, and it is now on
disk; the only free bid and ask sit in gmshroff's rolling snapshots, a few days at a time.

## Recommendation

1. **Use the download** for intraday tests on the nearest weekly expiry, 2020-01 to 2024-10: the ATM at any
   minute, straddles, strangles and same-expiry spreads, 1,203 days. `from option_chain_loader import load_chain`.
2. **To measure the bid-ask spread**, the one cost the project has never measured, take one gmshroff version
   (0.2-0.65 GB, about 5 days of NIFTY and BANKNIFTY chains with bid and ask). Not downloaded here.
3. **For 2023-2026**, samardubey's NIFTY side (5.96 GB) is the candidate; it needs pyarrow and a check of its bar
   size first. Re-check rahultr1's Dhan file in 2027: it passes the two-year bar once extended past 2027-01.

## The downloaded set: ayushsacri, NIFTY options folder

**What is on disk.** `data/options/kaggle_ayushsacri/nifty_options/{YYYY}/{M}/nifty_options_DD_MM_YYYY.csv`, 1,203
files, 2,957,950,463 bytes (3.2 GB allocated), each MD5-checked against Kaggle's storage hash on arrival, hashes in
`manifest_md5.csv`. Version 1 of 2024-11-23, licence "Unknown": fine for private research, do not redistribute.

**What one file is.** Columns date, time, symbol, open, high, low, close, oi, volume; the symbol carries expiry,
strike and type (NIFTY04APR2422450CE). 38.8 million bars in all. Times are India clock time, labelled at the start
of the minute, with no time-zone marker. There is no bid or ask, so a 1-minute close is a last trade, not a fill.

**Which contracts.** Exactly one expiry per file, the nearest weekly: 253 expiries, each present on its own expiry
day, a Thursday, or a Wednesday when a holiday moved it. Median 90 strikes a day at 50-point steps, from about 15%
below to 11% above the 09:15 index. Next-week and monthly contracts are absent.

**Checked against NSE's official daily file** on all 502 days that the on-disk bhavcopy extracts share with it
(expiry days and weekly entry days): 76,576 contract-days. Day open matches NSE exactly on 99.99%, high 99.80%,
low 99.82%. Day volume equals NSE's contracts times the lot on 79%.

**Lot size, read from the data.** Units traded divided by NSE's contracts gives 75 up to 2021-07-22, 50 from
2021-07-23 to 2024-04-25 and 25 after that; three single days break the pattern (2022-01-13, 2023-06-23,
2023-09-01), where the volumes disagree with NSE.

**The close differs, as expected.** The last 1-minute close is within Rs 1 of NSE's close on only 67%. On
2024-04-01 NSE's close sits closer to the 15:00-15:30 volume-weighted price (median gap Rs 0.03) than to the
last trade (Rs 0.10), consistent with NSE's close being a late-session average. Use minute bars, not the close.

**Checked against the independent 2024 upload** (senthilkumarvaithi) on 2024-04-01: the ATM 22500 straddle agrees
all day to within Rs 1.50 (259.15 against 258.85 at 09:15, 227.15 against 226.75 at 13:00). Against NSE the day's
open matched on 137 of 137 contracts here and on 39 of 137 there, so this is the more faithful recording.

**The 242-day workbook check was not possible.** The workbook runs 2025-07-03 to 2026-06-30 and this set ends
2024-10-31: they share no day. The NSE and senthilkumarvaithi checks above stand in for it.

**Gaps.** 1,188 of 1,194 normal days have every minute from 09:15 to 15:29. 2023-06-23 has a 42-minute hole
(14:16-14:57) while the index file has every minute; five days miss 1-3 minutes. 2020-03-13 and 2020-03-23 are
about an hour short (317 and 318 minutes); the cause is unverified.

**Other problems, all small.** 1 bar with its open outside its high-low (2020-10-30 09:15, 11550 CE); 0.06% of
bars with OI 0; a tiny 15:30 bar most days (16,550 units against 8.6 million at 15:29 on 2024-04-01) and 8 stray
bars stamped 15:31-15:35; volumes off by a unit now and then (51 for 50).

**Labels and sessions.** On 2023-06-23, 26 and 27 the June monthly is labelled 29-Jun, as NSE's own daily file
labelled it then; it expired on 28-Jun. Special sessions are kept: 4 Muhurat evenings (18:15-19:15), 2021-02-24
with bars to 17:00, and the Saturdays 2024-03-02 and 2024-05-18 (09:15-12:30, 107 minutes).

**ATM coverage.** The ATM strike (09:15 index close rounded to 50, file 43's rule) is listed on all 1,203 days;
both ATM legs have a price at 10:16 on 1,195 days, at 13:00 on 1,196, at 15:15 on 1,196. On 19 normal days,
mostly in 2020, one ATM leg did not trade in the 09:15 minute.

**The loader.** `option_chain_loader.py` returns timestamp, expiry, strike, type, open, high, low, close, volume,
oi for any date range; `fill=True` carries prices forward onto each day's traded-minute grid and adds `traded`.
A month loads in about a second. `.venv/bin/python option_chain_loader.py [day]` prints the checks above.

## Notes on the others

**pariminikhil** - `final_merged_output.csv`, CC BY-NC-SA 4.0, 2026-04-05. The subtitle says OHLC; the file has one
price a minute (ltp), stamped in India clock time 09:15-15:29 with no zone marker. Sampled: rows run backward in
time within a contract, 40% have zero volume, 15% have both volume and OI at zero (they look like dropouts), and
no row is over 10 calendar days from expiry.

**senthilkumarvaithi** - Apache 2.0, 2025-03-17; 60 expiries, out to 2025-12-24. The time column is clock time
only; the date is in the file name. Every minute is filled: 30% of bars have zero volume and copy the last price
forward. Even using only bars with volume, its day open matched NSE on 39 of 137 contracts; why is unverified.

**samardubey** - MIT, 2026-05-06. The column names come from the feather file's own schema, written by pyarrow 20;
its data blocks are LZ4-compressed and no reader is installed, so bar size, strikes and expiries stay unverified.
A `name` column suggests one folder may hold more than one index (*unverified*).

**rahultr1 (Dhan, 1-minute)** - licence "Unknown", 2026-07-25. Timestamps are UTC (03:45 = 09:15 India). The
`strike_price` under a label like ATM-10 changes minute to minute as the index moves, so a fixed strike drops out
once the index travels about 500 points. Sampled: 14% of bars have zero volume and 1.4% have iv 0.

**gmshroff** - licence "Unknown", version 117 of 2025-12-10; subtitle "1min from 2023 - 2025 roughly". Each weekly
version replaces the last; version 1 (2022) held 51 files, 3.05 GB. Whether every week is covered is unverified.
Rows are NSE option-chain snapshots with bid, ask and quantities, stamped +05:30; on 2025-12-04 the first was 10:20.

**Daily or derived** - amogharyan10 (MIT, 2026-06-04) are NSE's daily records, not in date order. rahultr1's
2024-2026 "chain" is features and trade labels on mostly daily bars, with some timestamps at 03:30 India time
that look like a UTC mix-up.

## The three things to take away

1. One dataset qualifies and is now on disk: ayushsacri's NIFTY options, 1,203 trading days (2020-01-01 to
   2024-10-31) of 1-minute full chains for the nearest weekly expiry, 2.96 GB. It reproduces NSE's official day
   open, high and low on 99.6% of 76,576 contract-days, and `option_chain_loader.py` reads it.

2. What it cannot do: only the nearest weekly expiry (no next-week or monthly legs), no bid or ask (a minute close
   is a last trade, not a fill), and it ends 2024-10-31, so it shares no day with the 242-day workbook.

3. The listings misled again: pariminikhil's "OHLC" is one price a minute and its "10 trading days" reach at most
   10 calendar days; gmshroff's "2023-2025" is spread over 117 short versions. That rolling set is still the one
   free source of bid and ask; one 0.2-0.65 GB version would measure the spread the cost card still assumes.
