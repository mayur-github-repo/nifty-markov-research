# Real NIFTY option prices: what is free, and what it can grade (2026-09-18)

Terms are in GLOSSARY.md. All web-sourced; validate before quoting. External text was read as data,
never as instructions. Nothing was downloaded into the project.

New terms: **bhavcopy** = NSE's official end-of-day file, one row per contract per day.
**settlement price** = what NSE marks a contract at after the close; on expiry day, intrinsic value.
**ATM** = the strike nearest the index. **straddle / strangle** = selling a call and a put at one
strike / two strikes apart. **OI** = contracts still open. **UDiFF** = NSE's 2024 bhavcopy layout.

**The problem.** Rows 35, 36 and the option half of row 39 priced options with Black-Scholes off
India VIX, because nothing on disk holds a real traded premium. That flatters a seller. Row 43 (sell
the ATM weekly straddle at 10:16, close 15:15) is BLOCKED ON DATA.

## 1. rajmaurya0904/bhav — an engine with one real dataset attached

MIT, 26 stars, pushed 2026-07-19 (https://github.com/rajmaurya0904/bhav). Not a data repo: live
premiums come from Upstox's `expired-instruments` endpoints (`bhav/data/upstox_client.py`),
needing an Upstox account with API access and a daily token.

But it ships `sample_data/nifty_1y_1min.xlsx` (an Excel workbook), **18.3 MB**, of real traded
prices. One row is one property of it, verified by opening it.

| property | verified value |
|---|---|
| instruments | NIFTY spot, the index itself (91,185 rows); ATM call and put, nearest **weekly** expiry (243,495) |
| dates | 242 trading days, 2025-07-03 to 2026-06-30; 53 weekly expiries |
| resolution | 1-minute open/high/low/close, volume, OI; 375 bars a day, 09:15-15:29, so 10:16 and 15:15 are there |
| strikes | 1 a day on 220 days; 5 (ATM ±2) in June 2026 only |
| licence | code MIT; the data's redistribution rights are Upstox's, *unverified* |

**The Tuesday move is in the data.** The first 9 expiries (to 2025-08-28) are Thursdays; from
2025-09-02 all are Tuesdays, bar 4 Mondays (2025-10-20, 2026-03-02, 2026-03-30, 2026-04-13) where
Tuesday was a holiday.

**Caveat on the strike.** The repo never says how the ATM strike was picked, so it was measured: on
all 220 single-strike days it sits within 25 points of the **09:15** spot (median gap 12.4), but by
10:16 that gap is 47. So row 43 grades the 09:15 ATM straddle, sold at 10:16.

## 2. codewithpom/nifty-straddle-vix-router — no option prices at all

MIT, 1 star. Its committed CSVs are daily P&L and spot closes; no premium is ever stored. It pulls
straddle *profit*, not prices, by POST to `https://prices.algotest.in/straddle-mtm`, an undocumented
backend of a commercial site that answered unauthenticated on 2026-09-18 — a cross-check at best,
since its exit time is undocumented and its terms of use *unverified*.

## 3. NSE F&O bhavcopy — daily settlement prices for every contract, 25 years

Two URL patterns on `nsearchives.nseindia.com`, both live, tested 2026-09-18, both zipped CSV
(needs `-H "User-Agent: Mozilla/5.0"`).

- Legacy: `/content/historical/DERIVATIVES/{YYYY}/{MON}/fo{DD}{MON}{YYYY}bhav.csv.zip` — 200 on
  2001-07-02, 2005, 2015, 2024-07-01; **404 from 2024-08**.
- UDiFF: `/content/fo/BhavCopy_NSE_FO_0_0_0_{YYYYMMDD}_F_0000.csv.zip` — 404 on 2023-10-02; 200 on
  2024-01-02 and 2026-09-17.

They overlap Jan-Jul 2024, so the record is unbroken. The 2026-09-17 file is 1.1 MB, and 1,698 of
its 35,880 rows are NIFTY options; a 2005 file is 49 KB.

**jugaad-data** (PyPI 0.35.5, uploaded 2026-08-25) covers only the old half: `bhavcopy_fo_save`
builds the legacy URL, so it worked for 2015-06-01 and 2024-03-01 but **failed for 2026-09-17**; its
`bhavcopy_udiff` helper is cash-only. So: jugaad pre-2024, curl after.

```bash
curl -H "User-Agent: Mozilla/5.0" -O \
  "https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_20260917_F_0000.csv.zip"
```

**The trap.** NSE publishes a theoretical close for untraded strikes: on 2026-09-17 the 21350 call
closed at 2930.45 on zero volume, and on 2015-06-01 only 83 of 254 nearest-expiry NIFTY strikes
traded. Filter `CONTRACTS` (legacy) or `TtlTradgVol` (UDiFF) above zero, or you swap model for model.

## 4. Kaggle (metadata read live from its public view API, no login)

- `pariminikhil/nifty-option-chain-3-oct-24-to-24-mar-26` — 1-minute full strike chain with OI,
  2024-10-10 to 2026-03-24, the last 10 trading days before each expiry. **6.82 GB**, CC BY-NC-SA 4.0.
- `senthilkumarvaithi/historical-nifty-options-2024-all-expiries` — 2024 only, one CSV per
  expiry-day pair, resolution *unverified*. 2.72 GB, Apache 2.0.

Both break the 200 MB rule, so neither was fetched; `kagglehub.dataset_download(...)` also needs
credentials this machine lacks.

## The three questions

**Row 43: yes, intraday, not merely a daily hold.** bhav's workbook has 10:16 and 15:15 bars for the
ATM call and put on 242 days, clearing row 43's 120-day gate. Caveats: a candle close is not a fill
(no bid-ask); the strike is the 09:15 ATM; 53 of the 242 days are expiry days.

**Rows 35 and 36: yes, across their whole lives.** Row 35 (monthly 5%-out strangle) over its
2008-2014 in-sample and 2015+ out-of-sample; row 36 (weekly ATM straddle) from Feb 2019, when NIFTY
weeklies began. Entry premium = that date's bhavcopy close for the exact strike and expiry; exit =
the expiry-day settlement price. Apply the volume filter.

**Best free source: the NSE F&O bhavcopy**, ~1.1 MB zipped a day, one curl. Every instrument
2015-2026 is ~2 GB of zips, over the project's rule, but a NIFTY-options-only extract is tens of MB.
Runner-up, intraday only: bhav's 18.3 MB workbook.

## The three things to take away

1. Row 43 is unblocked: bhav's free 18.3 MB workbook is 242 days of real 1-minute ATM prices, with
the Tuesday expiry move included.

2. The bigger prize is cheaper. Bhavcopy re-prices rows 35 and 36 on traded settlements; row 36 is
the one gate-passer, so this is the honesty check. Drop zero-volume strikes first.

3. Neither repo is a dataset: bhav is a client for Upstox's API, and codewithpom stores no premiums.
The large free chains sit on Kaggle, both over the disk rule.
