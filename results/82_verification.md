# Row 82 check: 5 BANKNIFTY weeks recomputed from NSE's own files

All 5 weeks match. The strikes, the prices and the after-cost result are the same as the stored rows, to the paisa.

Checked 2026-10-15 by a separate agent that had not read `82_other_weekly_options.py` or `82_fetch.py` before computing its own numbers. No project file was changed apart from creating this one.

## How the 5 weeks were picked

- Pool: the BANKNIFTY rows of `results/82_weeks.csv` that traded (empty `skip`), 429 of 443 rows.
- Draw: `numpy.random.default_rng(82).choice(429, 5, replace=False)`. If a draw lacked a week entered before 2021 or one entered from 2021 on, the same generator drew again. The first draw failed that test. The second gave positions 96, 173, 234, 356 and 400 (counting from 0 among the traded weeks, in file order).

## How they were recomputed

- **Files.** The entry-day and exit-day F&O bhavcopies (10 files) were downloaded with `url_for()` and `download()` from `45_real_price_check.py`. The session used that file's UA and the Referer `https://www.nseindia.com/`, with a 1.5 s pause between files, and `download()` deleted each zip. All 10 files downloaded. A test request for 2019-10-28 returned HTTP 404, so NSE has no file for that day (a holiday). That confirms Tuesday 2019-10-29 was the first trading day of that week.
- **Parsing.** BANKNIFTY index options were read from the raw columns: the legacy layout for 2018 to 2023, UDiFF for 2024. "Traded" means the contracts or volume count is above 0.
- **Rule, as worded in roadmap row 82:**
  - Expiry: the first listed expiry after the week's calendar Friday.
  - Parity strike: among strikes where both the call and the put traded, the one where |call - put| is smallest.
  - Forward and move: F = K + call - put, and m = (call + put) / (0.7979 F).
  - Put: the traded put strike nearest F exp(-1.5 m). Call: the traded call strike nearest F exp(+1.5 m). No week had a tie.
  - Prices: both legs are sold at the entry close and bought back at the exit close. All 10 exit legs traded, so no settlement price or formula price was needed.
- **Cost per unit, per leg:** `costs.option_round_trip(in, out)` plus Rs 0.20 twice (in and out). For the two legs that adds Rs 0.80.
- **Sizes:** per lot = 15 units. Per Rs 1 lakh = per unit x 100,000 / F.

## Stored and recomputed values

The recomputed value is the same as the stored one in every cell below. Where the two differ at all, the gap is under Rs 0.0001.

| Week (entry to exit, expiry) | F | Put: strike, sold, bought back | Call: strike, sold, bought back | Per unit, after cost | Per lot of 15 | Per Rs 1 lakh | Match |
|---|---|---|---|---|---|---|---|
| 2018-05-07 to 05-11, exp 05-17 (TRAIN) | 25,830.80 | 24,800: 36.55, 9.10 | 27,000: 15.15, 40.30 | +1.38 | +20.67 | +5.33 | yes |
| 2019-10-29 (Tue) to 11-01, exp 11-07 (TRAIN) | 29,937.65 | 28,300: 62.05, 9.75 | 31,500: 47.55, 14.20 | +84.63 | +1,269.42 | +282.68 | yes |
| 2021-01-18 to 01-22, exp 01-28 (TEST) | 31,791.10 | 29,600: 65.10, 56.55 | 34,100: 50.00, 15.45 | +42.05 | +630.68 | +132.26 | yes |
| 2023-06-05 to 06-09, exp 06-15 (TEST) | 44,223.00 | 42,900: 50.15, 21.65 | 45,500: 26.25, 8.25 | +45.54 | +683.09 | +102.98 | yes |
| 2024-04-22 to 04-26, exp 04-30 (TEST) | 48,038.90 | 46,400: 74.25, 11.80 | 49,700: 25.55, 12.00 | +75.00 | +1,124.95 | +156.12 | yes |

The parity strike, the straddle price, the move m and the lot credit also match in all 5 weeks.

## Is the check sensitive?

Yes. The words "traded that day" change which strike is chosen:

- **Nearest listed strike, traded or not:** the call strike would have differed in 4 of the 5 weeks. It would have been 26,900 instead of 27,000, 31,700 instead of 31,500, 34,200 instead of 34,100, and 45,600 instead of 45,500.
- **Only strikes where both the call and the put traded:** the result would also have differed in 4 of the 5 weeks.

The stored rows follow the reading that each leg uses its own traded strikes, which is what row 82 says.

## After computing: reading `82_other_weekly_options.py`

There was no difference to explain. The script's docstring and its `traded()` and `nearest_traded()` functions use the same definitions as above. The script has three extra conditions, and none of them affected these 5 weeks:

- "Traded" also needs a close above 0.
- A tie between two strikes goes to the lower one.
- A week is skipped if the first expiry after its Friday is more than 7 days later.

## What this check does not cover

- Only 5 of the 429 traded BANKNIFTY weeks were checked.
- None of the 5 needed a settlement price or a formula price, so BANKNIFTY's one leg bought back at settlement and the 14 skipped weeks were not tested.
- The entry and exit dates were taken from the stored rows. They were checked only by those days' files existing, plus the 2019-10-28 holiday probe.
- FINNIFTY, MIDCPNIFTY, the NIFTY comparison and the summary figures (averages, t, by year) were not recomputed.
