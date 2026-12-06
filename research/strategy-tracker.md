Is anything here proven with real money? NO: no live trade or live fill has been recorded. On paper, after cost, 6 strategies you can still trade made money; each waits on one real-market check (section 2).

# Strategy tracker

Updated 2026-12-06. Built 2026-10-20 from six read-only agents that read every row in research/roadmap.md and every results file; 1,689 extracted numbers were each found word for word on the line they cite. Terms are explained in plain words in GLOSSARY.md (project root).

## How this document works

- Every number here is copied from the project's own files: the results reports, research/roadmap.md and NOTES.md. research/strategy_tracker.json keeps, for each one, the file, the line and the exact text. tracker.py rebuilds this page and refuses to write it if any text is not in its file word for word.
- Check: `.venv/bin/python tracker.py`. Check and rewrite this page: `.venv/bin/python tracker.py --save`.
- To put a strategy on the real-market list, add it to section 1 with the date and the reason, re-run the check, and log the change in section 9.
- Every row's full extraction (all numbers, each with its file, line and exact text) is in research/strategy_tracker_extracts.json, which is kept out of this public copy; `tracker.py --all` checks it when present.
- "t" is the luck-wobble: how many times larger the average is than the swing luck alone would give. Above about 2 is rarely luck. "After cost" means after the discount broker's charges and the measured bid-ask spread.
- This page shows what the project's data says. Which strategy to trade, and how much, is your decision; it is not advice from a licensed advisor.

## 1. Your real-market list

Nothing chosen yet. Strategies from sections 2-5 are added here only by an explicit decision.

## 2. Paper passes you can still trade

One row is one strategy that met its own pre-written pass mark on paper, after cost, on an instrument that still trades. Rupees are per lot unless a size is named.

| # | strategy (rows) | paper result after cost | worst on record | the one check before real money | on your list? |
|---|---|---|---|---|---|
| T1 | Sell Monday, buy back Friday: the NIFTY weekly strangle (77, 78 (C7), 81 (one cell)) | Rs 953.1 a week per lot over 385 weeks, 83.1% of weeks won; since 2024 Rs +1,039 (t 4.450); Tuesday-expiry weeks Rs 1,197.9 (t 5.6) | worst week Rs -23,981.0; worst run on daily marks Rs 44,865 a lot; forward ledger, week of 2 Nov 2026: Rs -50420.73 a lot (forward paper ledger, not in this repo), a move of 3.060 sigmas, the largest since March 2008; at the week of 9 Nov's position that move would lose Rs 65,946 a lot | Forward paper weeks, read against the backtest (the ledger itself is not in this repo). As of 6 Dec 2026: 7 weeks settled, Rs -5,812 a week on average, BELOW the backtest's lower band of Rs -1,326. The week of 2 Nov 2026, the first written on time, lost Rs -50420.73 a lot when NIFTY rallied through the sold call; the backtest's worst week was Rs -23,981.0. The four weeks since then each made money. Too early to judge either way; it is checked every week. | not chosen yet |
| T2 | Other NIFTY weekly windows: hold to expiry, or sell 2-3 trading days before it (78 (C4, C6, C10), 81) | sell Mon, hold to expiry Rs 1,248.5 a week (t 3.9); sell Tue, hold to next expiry Rs 1,181.8 (t 5.7); sell Fri, hold to expiry Rs 930.2 (t 3.4); row 81: 7 of 55 windows pass | worst weeks Rs -22,281.3 / -13,903.8 / -21,440.2 (2023-26); held to expiry, row 77's sale lost Rs -110,513.9 in its worst week (2020) | Forward weeks: no ledger records these windows yet. Row 92 reconciled rows 78 and 81 (see D1). Where both place the same trade, they agree to the rupee. Their figures differ only in weeks near a holiday, a weekend session or a Monday expiry, which their day rules place differently. Holding to expiry brings back the expiry-day crash risk that T1 avoids. | not chosen yet |
| T3 | The closing dip: sell the NIFTY straddle at 15:00, buy it back at 15:29 (60) | Rs +209 a day per lot of 75 on months no test had used (t +3.34); since 2024 Rs +250 a day per lot of 65 (t 7.390); losing years 0 of 7 | worst day Rs -5,736 a lot; worst run Rs 28,680 at 5 lots | A re-test under NSE's closing auction: since 3 Aug 2026 F&O trades to 15:40 and the option close is the 15:10-15:40 average. Row 73 needs about 60 ordinary days of live data from the broker quote collector, which has not been switched on. Also, on real bid/ask quotes up to about 15:28 the sale kept only Rs +83 a day (t 1.04); the last minute has no quotes. | not chosen yet |
| T4 | The expiry-day straddle at the open (NIFTY) (48, 90) | Rs +2,076 per expiry day per lot of 75 (2024-26, t 2.79); years positive 8 of 8 | at 4 lots: worst day Rs 101,974, worst run Rs 155,669 | Can a real order get the 09:15 first price? Sold about 60 seconds later it kept Rs +387 a day; at the 09:16 close Rs -72; row 90, sold at 09:16 in 2025-26: Rs +1,275 (t 1.60). Row 49: note the best bid at 09:15:00, :10, :30 and 09:16 on about 12 expiry mornings, with no order placed. | not chosen yet |
| T5 | The expiry-day straddle at the open (SENSEX) (89, 90) | Rs +2,975 per expiry day per lot of 20 (2025-26, t +3.64); years positive 4 of 4 | at 4 lots: worst day Rs 87,520, worst run Rs 157,518 | Same first-print question as T4: sold at 09:16, row 90 found Rs +425 per expiry day (t 0.53). No live check is registered for SENSEX yet (row 49 covers NIFTY only). | not chosen yet |
| T6 | The stock opening-auction fade (MARICO, DABUR, OBEROIRLTY, GODREJCP, TRENT) (23, 25, 63) | about Rs 18,622 a month at Rs 2 lakh a stock (2022-26 holdout); 5 of 5 holdout years positive | worst run Rs 56,925 in the holdout; the forward ledger's worst run to 4 Dec 2026 is Rs -85,542 | About 10 mornings checking whether a real order fills near the auction price (row 24, not done), and an exit the discount broker allows: it squares off intraday positions at 15:00, before the official close. Fading: after the holdout Rs +260 a trade (t 1.75, backfilled); with the ledger brought to 4 Dec 2026, Rs -63 a trade (t -0.44) over 311 trades, 93 of them dated after the 1 Oct freeze; all 165 stocks in 2026: Rs -65 a trade. | not chosen yet |

What this table says: 6 strategies made money after cost on paper and can still be placed today. None has a live trade yet; each is waiting on the check in its fifth column.

### T1. Sell Monday, buy back Friday: the NIFTY weekly strangle

- What you do: At Monday's close, sell next week's NIFTY put and call, each about 1.5 expected moves away (the move comes from India VIX). Buy both back at Friday's close. The position never holds a weekend or an expiry day.
- Instrument: NIFTY weekly options, lot of 65. Still listed; the rule needed no change when expiry moved to Tuesday.
- Status: PASS on paper (row 77, 15 Oct 2026). Found on weeks already studied, so only weeks after 19 Oct 2026 are clean.
- Size on the test capital: 3 lots (row 96, 14 Nov 2026): about Rs 12,391 a month in the backtest; the worst case it is sized for, the largest move since March 2008 at the week of 9 Nov's position, Rs 197,837. Sizing by India VIX instead (row 97: 0-5 lots from a table, fewer when India VIX is high) scored better in both halves (1.13 / 2.03 against 1.02 / 1.55) and cut the worst run to Rs 68,226 from Rs 134,594, but earned Rs 98,277 a year against Rs 144,483; studied weeks, so only a candidate for future weeks
- The one check before real money: Forward paper weeks, read against the backtest (the ledger itself is not in this repo). As of 6 Dec 2026: 7 weeks settled, Rs -5,812 a week on average, BELOW the backtest's lower band of Rs -1,326. The week of 2 Nov 2026, the first written on time, lost Rs -50420.73 a lot when NIFTY rallied through the sold call; the backtest's worst week was Rs -23,981.0. The four weeks since then each made money. Too early to judge either way; it is checked every week.
- Numbers and their sources:
  - Profit per week, all 385 weeks (Feb 2019 to Sep 2026): **953.1** Rs per lot of 65 ([results/77_monday_friday_strangle.md:77](../results/77_monday_friday_strangle.md))
  - Weeks that made money: **83.1** % ([results/77_monday_friday_strangle.md:77](../results/77_monday_friday_strangle.md))
  - Since 2024 (138 weeks): profit per week: **+1,039** Rs per lot of 65 ([results/79_short_vol_book.md:77](../results/79_short_vol_book.md))
  - Since 2024: luck-wobble (t): **4.450** ([results/79_short_vol_book.md:77](../results/79_short_vol_book.md))
  - Tuesday-expiry weeks (Sep 2025 on): profit per week: **1,197.9** Rs per lot of 65 ([results/78_day_combinations.md:29](../results/78_day_combinations.md))
  - Tuesday-expiry weeks: luck-wobble (t): **5.6** ([results/78_day_combinations.md:29](../results/78_day_combinations.md))
  - Calendar years 2019-2026: **every calendar year positive** ([research/roadmap.md:106](roadmap.md))
  - Worst week (week of 9 March 2020): **-23,981.0** Rs per lot ([results/77_monday_friday_strangle.md:77](../results/77_monday_friday_strangle.md))
  - Worst losing run, marked at every daily close: **44,865** Rs per lot ([research/roadmap.md:106](roadmap.md))
  - Row 79's earlier size, superseded by row 96 on 14 Nov 2026: 4 lots, profit per month: **17,253** Rs ([results/79_short_vol_book.md:199](../results/79_short_vol_book.md))
  - Same earlier size (superseded): worst losing run on daily marks: **-179,459** Rs ([results/79_short_vol_book.md:199](../results/79_short_vol_book.md))
  - Six stop levels tried on these weeks (row 94: 1x-3x the premium, Rs 2,500-7,500 a lot): levels that beat no stop in both halves: **None of the 6** ([results/94_stop_levels.md:1](../results/94_stop_levels.md))
  - Closing only the threatened leg tried on these weeks (row 95: when NIFTY is half way to the strike, or when the leg's price doubles): versions that beat no exit in both halves: **Neither version** ([results/95_leg_buyback.md:1](../results/95_leg_buyback.md))
  - Row 96 (14 Nov 2026): T1's risk-managed size on the test capital: **3** lots ([results/96_sizing_stress.md:1](../results/96_sizing_stress.md))
  - At that size: backtest profit per month: **12,391** Rs ([results/96_sizing_stress.md:1](../results/96_sizing_stress.md))
  - At that size: the worst case it is sized for (the largest move of 2008-2026 at the week of 9 Nov's position): **197,837** Rs ([results/96_sizing_stress.md:2](../results/96_sizing_stress.md))
  - The largest move of 2008-2026, at the week of 9 Nov 2026's position: loss after cost: **65,946** Rs per lot of 65 ([results/96_sizing_stress.md:162](../results/96_sizing_stress.md))
  - Week of 2 Nov 2026: move in T1's sigmas, the largest of 968 weeks since March 2008: **3.060** sigmas ([results/96_sizing_stress.md:102](../results/96_sizing_stress.md))
  - Worst losing run on daily marks, backtest and forward weeks joined: **-50,421** Rs per lot of 65 ([results/96_sizing_stress.md:76](../results/96_sizing_stress.md))
  - Row 97: sized by India VIX (lot table), profit a year on the test capital, all 385 weeks: **98,277** Rs ([results/97_vix_sizing.md:1](../results/97_vix_sizing.md))
  - Row 97: sized by India VIX, worst losing run on daily marks: **68,226** Rs ([results/97_vix_sizing.md:2](../results/97_vix_sizing.md))
  - Row 97: 3 lots every week, profit a year on the test capital: **144,483** Rs ([results/97_vix_sizing.md:2](../results/97_vix_sizing.md))
  - Row 97: 3 lots every week, worst losing run on daily marks: **134,594** Rs ([results/97_vix_sizing.md:2](../results/97_vix_sizing.md))
  - Row 97: profit a year per rupee of worst run, 2019-2023 / 2024 on, sized by India VIX: **1.13 / 2.03** ([results/97_vix_sizing.md:3](../results/97_vix_sizing.md))
  - Row 97: same score, 3 lots every week: **1.02 / 1.55** ([results/97_vix_sizing.md:3](../results/97_vix_sizing.md))

### T2. Other NIFTY weekly windows: hold to expiry, or sell 2-3 trading days before it

- What you do: Variations of T1 that passed on Oct 2023 to Sep 2026: sell Monday and hold to expiry (C6); sell Tuesday and hold to the next Tuesday's expiry (C10); sell Friday and hold to Tuesday's expiry (C4). Row 81's strongest family sells 2 or 3 trading days before expiry and exits a day before it or holds.
- Instrument: NIFTY weekly options, lot of 65. Still listed.
- Status: PASS on each row's registered bar: 4 of 10 windows (row 78) and 7 of 55 (row 81). One three-year window, no train/test split.
- Size on the test capital: not sized by rows 78 or 81
- The one check before real money: Forward weeks: no ledger records these windows yet. Row 92 reconciled rows 78 and 81 (see D1). Where both place the same trade, they agree to the rupee. Their figures differ only in weeks near a holiday, a weekend session or a Monday expiry, which their day rules place differently. Holding to expiry brings back the expiry-day crash risk that T1 avoids.
- Numbers and their sources:
  - C6 sell Monday, hold to expiry: profit per week: **1,248.5** Rs per lot of 65 ([results/78_day_combinations.md:26](../results/78_day_combinations.md))
  - C6: luck-wobble (t), bar 3.25: **3.9** ([results/78_day_combinations.md:26](../results/78_day_combinations.md))
  - C6: worst week: **-22,281.3** Rs per lot ([results/78_day_combinations.md:26](../results/78_day_combinations.md))
  - C10 sell Tuesday, hold to next expiry: profit per week: **1,181.8** Rs per lot of 65 ([results/78_day_combinations.md:38](../results/78_day_combinations.md))
  - C10: luck-wobble (t), bar 3.25: **5.7** ([results/78_day_combinations.md:38](../results/78_day_combinations.md))
  - C10: worst week: **-13,903.8** Rs per lot ([results/78_day_combinations.md:38](../results/78_day_combinations.md))
  - C4 sell Friday, hold to expiry: profit per week: **930.2** Rs per lot of 65 ([results/78_day_combinations.md:20](../results/78_day_combinations.md))
  - C4: luck-wobble (t), bar 3.25: **3.4** ([results/78_day_combinations.md:20](../results/78_day_combinations.md))
  - C4: worst week: **-21,440.2** Rs per lot ([results/78_day_combinations.md:20](../results/78_day_combinations.md))
  - Row 81: windows that pass: **7 of 55** ([results/81_tminus_grid.md:101](../results/81_tminus_grid.md))
  - Row 81: sell 2 trading days before a Tuesday expiry, hold to expiry: profit per week: **992.3** Rs per lot of 65 ([results/81_tminus_grid.md:107](../results/81_tminus_grid.md))
  - Same: luck-wobble (t): **3.5** ([results/81_tminus_grid.md:107](../results/81_tminus_grid.md))
  - Row 81: sell 2 days before a Thursday expiry, buy back 1 day before: profit per week: **502.1** Rs per lot of 65 ([results/81_tminus_grid.md:105](../results/81_tminus_grid.md))
  - Same: luck-wobble (t), bar 3.32: **8.2** ([results/81_tminus_grid.md:105](../results/81_tminus_grid.md))
  - Row 77's sale held to expiry instead: worst week on record: **-110,513.9** Rs per lot ([results/77_monday_friday_strangle.md:78](../results/77_monday_friday_strangle.md))

### T3. The closing dip: sell the NIFTY straddle at 15:00, buy it back at 15:29

- What you do: On ordinary (non-expiry) days, sell the at-the-money NIFTY call and put at 15:00 and buy both back at 15:29.
- Instrument: NIFTY weekly options. Still listed, but NSE changed how the close works on 3 Aug 2026.
- Status: PASS on paper (row 60, 2 Oct 2026). Every figure is from the old 15:30 close.
- Size on the test capital: 5 lots: about Rs 15,193 a month
- The one check before real money: A re-test under NSE's closing auction: since 3 Aug 2026 F&O trades to 15:40 and the option close is the 15:10-15:40 average. Row 73 needs about 60 ordinary days of live data from the broker quote collector, which has not been switched on. Also, on real bid/ask quotes up to about 15:28 the sale kept only Rs +83 a day (t 1.04); the last minute has no quotes.
- Numbers and their sources:
  - Profit per day on months no test had used (Jan-Jul 2025, Jul 2026): **+209** Rs per lot of 75 ([results/60_closing_dip.md:20](../results/60_closing_dip.md))
  - Same: luck-wobble (t), bar 2.5: **+3.34** ([results/60_closing_dip.md:22](../results/60_closing_dip.md))
  - Since 2024 (467 days): profit per day: **+250** Rs per lot of 65 ([results/79_short_vol_book.md:74](../results/79_short_vol_book.md))
  - Since 2024: luck-wobble (t): **7.390** ([results/79_short_vol_book.md:74](../results/79_short_vol_book.md))
  - Losing calendar years: **0 of 7** ([results/75_recent_performance.md:191](../results/75_recent_performance.md))
  - Worst day (19 Apr 2022): **-5,736** Rs per lot of 65 ([results/79_short_vol_book.md:83](../results/79_short_vol_book.md))
  - The test capital at 5 lots: profit per month: **15,193** Rs ([results/60_closing_dip.md:5](../results/60_closing_dip.md))
  - Same size: worst losing run (2020-2026): **28,680** Rs ([results/60_closing_dip.md:5](../results/60_closing_dip.md))
  - On real bid/ask quotes to about 15:28 (63 days): profit per day: **+83** Rs per lot ([results/60_closing_dip.md:476](../results/60_closing_dip.md))
  - Same: luck-wobble (t): **1.04** ([results/60_closing_dip.md:476](../results/60_closing_dip.md))

### T4. The expiry-day straddle at the open (NIFTY)

- What you do: On expiry day, sell the at-the-money NIFTY call and put at their first traded prices at 09:15 and hold both to settlement.
- Instrument: NIFTY weekly options. Still listed (expiry day is Tuesday since Sep 2025).
- Status: PASS on the registered rule (row 48), not confirmed as tradeable: the profit sits in the first minute.
- Size on the test capital: 4 lots: about Rs 35,514 a month (SEBI's extra expiry-day margin not counted)
- The one check before real money: Can a real order get the 09:15 first price? Sold about 60 seconds later it kept Rs +387 a day; at the 09:16 close Rs -72; row 90, sold at 09:16 in 2025-26: Rs +1,275 (t 1.60). Row 49: note the best bid at 09:15:00, :10, :30 and 09:16 on about 12 expiry mornings, with no order placed.
- Numbers and their sources:
  - 2024-26 (124 expiry days): profit per expiry day: **+2,076** Rs per lot of 75 ([results/48_expiry_day.md:14](../results/48_expiry_day.md))
  - Same: luck-wobble (t), bar 2: **2.79** ([results/48_expiry_day.md:15](../results/48_expiry_day.md))
  - Calendar years positive, 2019-2026: **8 of 8** ([results/48_expiry_day.md:140](../results/48_expiry_day.md))
  - The test capital at 4 lots: profit per month: **35,514** Rs ([results/48_expiry_day.md:1](../results/48_expiry_day.md))
  - Same size: worst single day: **101,974** Rs ([results/48_expiry_day.md:1](../results/48_expiry_day.md))
  - Same size: worst losing run: **155,669** Rs ([results/48_expiry_day.md:1](../results/48_expiry_day.md))
  - Sold about 60 seconds after the first print: profit per expiry day: **+387** Rs per lot of 75 ([results/48_expiry_day.md:4](../results/48_expiry_day.md))
  - Sold at the 09:16 close: profit per expiry day: **-72** Rs per lot of 75 ([research/roadmap.md:77](roadmap.md))
  - Row 90, sold at 09:16 (2025-26): profit per expiry day: **+1,275** Rs per lot of 65 ([results/90_expiry_0916.md:1](../results/90_expiry_0916.md))
  - Same: luck-wobble (t), bar 2.24: **1.60** ([results/90_expiry_0916.md:1](../results/90_expiry_0916.md))

### T5. The expiry-day straddle at the open (SENSEX)

- What you do: On SENSEX's weekly expiry day, sell the at-the-money call and put at their first traded prices and hold both to settlement.
- Instrument: SENSEX weekly options on BSE, lot of 20. Still listed; the expiry weekday has moved more than once.
- Status: PASS on the registered rule (row 89), not confirmed as tradeable: same first-print question as T4.
- Size on the test capital: 4 lots: about Rs 11,898 per expiry day
- The one check before real money: Same first-print question as T4: sold at 09:16, row 90 found Rs +425 per expiry day (t 0.53). No live check is registered for SENSEX yet (row 49 covers NIFTY only).
- Numbers and their sources:
  - 2025-26 (83 expiry days): profit per expiry day: **+2,975** Rs per lot of 20 ([results/89_sensex_expiry_straddle.md:20](../results/89_sensex_expiry_straddle.md))
  - Same: luck-wobble (t), bar 2: **+3.64** ([results/89_sensex_expiry_straddle.md:20](../results/89_sensex_expiry_straddle.md))
  - Calendar years positive, 2023-2026: **4 of 4** ([results/89_sensex_expiry_straddle.md:136](../results/89_sensex_expiry_straddle.md))
  - The test capital at 4 lots: profit per expiry day: **11,898** Rs ([results/89_sensex_expiry_straddle.md:1](../results/89_sensex_expiry_straddle.md))
  - Same size: worst single day: **87,520** Rs ([results/89_sensex_expiry_straddle.md:168](../results/89_sensex_expiry_straddle.md))
  - Same size: worst losing run: **157,518** Rs ([results/89_sensex_expiry_straddle.md:1](../results/89_sensex_expiry_straddle.md))
  - Row 90, sold at 09:16: profit per expiry day: **+425** Rs per lot of 20 ([results/90_expiry_0916.md:1](../results/90_expiry_0916.md))
  - Same: luck-wobble (t), bar 2.24: **0.53** ([results/90_expiry_0916.md:1](../results/90_expiry_0916.md))

### T6. The stock opening-auction fade (MARICO, DABUR, OBEROIRLTY, GODREJCP, TRENT)

- What you do: Each morning in these five stocks, trade against the opening gap at the official open (the auction price), betting the price moves back toward yesterday's close; exit at the official close.
- Instrument: NSE cash stocks, Rs 2 lakh a stock, intraday.
- Status: PASS on the 2022-26 holdout (row 23), weakening since; the after-holdout trades were backfilled, not live.
- Size on the test capital: the five stocks at Rs 2 lakh each, no leverage
- The one check before real money: About 10 mornings checking whether a real order fills near the auction price (row 24, not done), and an exit the discount broker allows: it squares off intraday positions at 15:00, before the official close. Fading: after the holdout Rs +260 a trade (t 1.75, backfilled); with the ledger brought to 4 Dec 2026, Rs -63 a trade (t -0.44) over 311 trades, 93 of them dated after the 1 Oct freeze; all 165 stocks in 2026: Rs -65 a trade.
- Numbers and their sources:
  - The test capital book (five stocks at Rs 2 lakh): profit per month: **18,622** Rs ([results/23_stock_holdout.md:2](../results/23_stock_holdout.md))
  - Worst losing run of the book: **56,925** Rs ([results/23_stock_holdout.md:2](../results/23_stock_holdout.md))
  - Holdout years positive: **5 of 5** ([results/23_stock_holdout.md:276](../results/23_stock_holdout.md))
  - After the holdout (May-Sep 2026, backfilled): profit per trade: **+260** Rs per Rs 2 lakh trade ([research/roadmap.md:53](roadmap.md))
  - Same: luck-wobble (t), bar 2.6: **1.75** ([research/roadmap.md:53](roadmap.md))
  - 2026 to 15 May, all 165 stocks: profit per trade: **-65** Rs ([results/23_stock_holdout.md:279](../results/23_stock_holdout.md))
  - Row 63's re-read of the same five months: profit per trade: **+81** Rs ([research/roadmap.md:92](roadmap.md))
  - Forward ledger brought to 2026-12-04 (6 Dec 2026): trades: **311** trades ([results/23_stock_holdout.md:440](../results/23_stock_holdout.md))
  - Same ledger: profit per trade, all five: **-63** Rs per Rs 2 lakh trade ([results/23_stock_holdout.md:458](../results/23_stock_holdout.md))
  - Same: luck-wobble (t), bar 2.6: **-0.44** ([results/23_stock_holdout.md:458](../results/23_stock_holdout.md))
  - Same ledger: worst losing run, all five: **-85,542** Rs ([results/23_stock_holdout.md:458](../results/23_stock_holdout.md))
  - Of them, dated on or after the 1 Oct 2026 freeze: **93** trades ([results/23_stock_holdout.md:440](../results/23_stock_holdout.md))

## 3. Real effect, but the instrument or slot is gone

One row is a strategy that passed, or was measured, on an instrument or time slot that can no longer be traded. It is evidence for a live strategy, not a trade.

| # | strategy (rows) | what it showed | why it cannot be traded | supports |
|---|---|---|---|---|
| E1 | The closing dip on BANKNIFTY (64) | Rs +138 a day per lot of 15 (t +7.66), 2020-24; at 13 lots about Rs 29,076 a month, worst run Rs 89,414 | BANKNIFTY weekly options ended in November 2024. | T3 (the same dip on a second index) |
| E2 | Monday-to-Friday strangle on BANKNIFTY, FINNIFTY and MIDCPNIFTY (82) | BANKNIFTY Rs 87.25 per Rs 1 lakh of index a week (t 4.17); MIDCPNIFTY Rs 141.90 (t 6.86) | Their weekly options ended in November 2024. | T1 (the same premium on other indices) |
| E3 | Far out-of-the-money weekly strangle two days before a Thursday expiry (76) | Rs 1,059.7 a week per lot of 65 (t 4.8) in 2024-26 | The slot (two trading days before a Thursday expiry) disappeared when NIFTY expiry moved to Tuesday in Sep 2025. | T1 and T2 (weekly premium without the weekend) |
| E4 | Monday-to-Friday strangle pooled across five indices (a measurement) (88) | Rs 85.14 per Rs 1 lakh of index a week (t 4.91); calendar years positive: 100% | Only NIFTY and SENSEX still list weekly options; the indices tend to lose in the same weeks. | T1 |

What this table says: the premium behind T1 and T3 also showed up on other indices before their weekly options ended.

E1 numbers:
- Profit per day, 2020-24 ordinary days: **+138** Rs per lot of 15 ([results/64_banknifty_close_dip.md:15](../results/64_banknifty_close_dip.md))
- Luck-wobble (t), bar 2: **+7.66** ([results/64_banknifty_close_dip.md:17](../results/64_banknifty_close_dip.md))
- The test capital at 13 lots: profit per month: **29,076** Rs ([results/64_banknifty_close_dip.md:3](../results/64_banknifty_close_dip.md))
- Same size: worst losing run: **89,414** Rs ([results/64_banknifty_close_dip.md:3](../results/64_banknifty_close_dip.md))

E2 numbers:
- BANKNIFTY 2021-24: profit per week: **87.25** Rs per Rs 1 lakh of index ([results/82_other_weekly_options.md:165](../results/82_other_weekly_options.md))
- Same: luck-wobble (t): **4.17** ([results/82_other_weekly_options.md:165](../results/82_other_weekly_options.md))
- MIDCPNIFTY 2023-24: profit per week: **141.90** Rs per Rs 1 lakh of index ([results/82_other_weekly_options.md:170](../results/82_other_weekly_options.md))
- Same: luck-wobble (t): **6.86** ([results/82_other_weekly_options.md:170](../results/82_other_weekly_options.md))

E3 numbers:
- 2024-26: profit per week: **1,059.7** Rs per lot of 65 ([results/76_weekly_otm_selling.md:160](../results/76_weekly_otm_selling.md))
- Same: luck-wobble (t): **4.8** ([results/76_weekly_otm_selling.md:160](../results/76_weekly_otm_selling.md))

E4 numbers:
- Pooled, 2016-2026: profit per week: **85.14** Rs per Rs 1 lakh of index ([results/88_pooled_strangle.md:140](../results/88_pooled_strangle.md))
- Same: luck-wobble (t): **4.91** ([results/88_pooled_strangle.md:140](../results/88_pooled_strangle.md))
- Calendar years positive: **100%** ([results/88_pooled_strangle.md:155](../results/88_pooled_strangle.md))

## 4. Watch list: weaker, fading or biased

One row is a strategy with a real result that is too weak, too recent or too biased to act on.

| # | strategy (rows) | what it showed | why it is only on the watch list |
|---|---|---|---|
| W1 | Turn-of-month long (NIFTY) (17) | +0.399% per month-end out of sample (t +2.11); years positive 7/12 (8 of 12 needed); since 2024 -0.259% per month-end; 2024, 2025 and 2026 negative (3/3) | Passed 3 of 4 gates; has not worked since 2024. |
| W2 | Overnight long decided at 15:15 (NIFTY) (27) | Rs 1,016 a night per lot in 2022-26, on the data it was found on; since 2024 t 1.43; 2026 Rs -328 a night; forward nights on file: 5 of 250 | Strong before 2024, weak since; its registered forward test needs about 250 live nights. |
| W3 | Quarterly top-10 momentum basket (stocks) (44) | Rs +434,885 a year all-in on the registered stock list; on each date's own F&O list its lead over all stocks was 0.99 luck-wobbles, under the 2 the gate asks for | Passes only on a stock list that leaves out companies which dropped out; needs a forward record. |
| W4 | Monday-to-Friday strangle on SENSEX (86) | 2025-26 Rs +867 a week per lot of 20 (t +2.63) but 2023-24 Rs -658; since 2024 Rs +613 (t 1.290) | Failed its test because 2023-24 lost money in a thin market. Its forward paper ledger (not in this repo) started 19 Oct 2026: as of 6 Dec 2026, Rs -6,733 a week over 7 settled weeks, below the backtest's band; the week of 2 Nov, the first written on time, lost Rs -58373.99 a lot of 20 when SENSEX rallied through the sold call. |

What this table says: each of these needs fresh data, not a re-run of old data, before it can move up.

W1 numbers:
- Out of sample 2015-2026: profit per month-end: **+0.399** % of the index ([results/17_turn_of_month.md:93](../results/17_turn_of_month.md))
- Same: luck-wobble (t), bar 2: **+2.11** ([results/17_turn_of_month.md:94](../results/17_turn_of_month.md))
- Years positive (8 of 12 needed): **7/12** ([results/17_turn_of_month.md:268](../results/17_turn_of_month.md))
- Since 2024 (28 month-ends): profit per event: **-0.259** % ([results/17_turn_of_month.md:451](../results/17_turn_of_month.md))
- 2024, 2025, 2026 negative: **3/3** ([results/17_turn_of_month.md:262](../results/17_turn_of_month.md))

W2 numbers:
- 2022-26: profit per night: **1,016** Rs per lot ([results/27_overnight_1515.md:1](../results/27_overnight_1515.md))
- Since 2024: luck-wobble (t): **1.43** ([results/27_overnight_1515.md:16](../results/27_overnight_1515.md))
- 2026 to May: profit per night: **-328** Rs per lot ([results/27_overnight_1515.md:77](../results/27_overnight_1515.md))
- Forward nights on file (250 needed): **5 of 250** ([results/27_overnight_1515.md:103](../results/27_overnight_1515.md))

W3 numbers:
- All-in on the test capital, 2015-2021: profit per year: **+434,885** Rs ([results/44_momentum_basket.md:184](../results/44_momentum_basket.md))
- On each date's own F&O list: lead over all stocks (2 needed): **0.99** ([results/44_momentum_basket.md:29](../results/44_momentum_basket.md))

W4 numbers:
- 2025-26: profit per week: **+867** Rs per lot of 20 ([results/86_sensex_weekly.md:1](../results/86_sensex_weekly.md))
- Same: luck-wobble (t): **+2.63** ([results/86_sensex_weekly.md:1](../results/86_sensex_weekly.md))
- 2023-24: profit per week: **-658** Rs per lot of 20 ([results/86_sensex_weekly.md:1](../results/86_sensex_weekly.md))
- Since 2024: profit per week: **+613** Rs per lot of 20 ([results/86_sensex_weekly.md:117](../results/86_sensex_weekly.md))
- Since 2024: luck-wobble (t): **1.290** ([results/86_sensex_weekly.md:117](../results/86_sensex_weekly.md))

## 5. Passed once, later killed

One row is a strategy that passed a test and was then overturned by a stricter one. Kept here so it is not rediscovered.

| # | strategy (rows) | what happened | why it was killed |
|---|---|---|---|
| K1 | 1:1 target and stop at 15:00 (bought put after a fall) (51, 54, 56) | on modelled option prices Rs +101 a trade (t 3.95); on five years of real prices Rs 15 (t 0.47); bought at 15:01, the fill a real order gets, Rs -51 | Killed by row 56 on real option prices (1 Oct 2026). The 15:00 selling pattern is real; the closing dip (T3) is the version that pays. |
| K2 | Weekly short straddle held to expiry (36, 45) | on formula prices Rs 3,636 a week (t 2.33); on real traded prices Rs +2,115 (t 1.33) | Withdrawn by row 45 (30 Sep 2026): the formula paid sellers premium the market never paid. |
| K3 | Trade the 5-day stock reversal only in falling markets (41) | the reversal earned Rs +476 more a trade in falling markets (t 4.51) | A filter, not a trade, and its short leg is an overnight stock short that Indian retail cannot hold. |

K1 numbers:
- Model prices: profit per trade: **+101** Rs ([results/51_one_to_one.md:6](../results/51_one_to_one.md))
- Model prices: luck-wobble (t): **3.95** ([results/51_one_to_one.md:6](../results/51_one_to_one.md))
- Five years of real prices: profit per trade: **15** Rs ([results/56_real_minute_options.md:12](../results/56_real_minute_options.md))
- Same: luck-wobble (t): **0.47** ([results/56_real_minute_options.md:12](../results/56_real_minute_options.md))
- Bought at 15:01: profit per trade: **-51** Rs ([results/56_real_minute_options.md:152](../results/56_real_minute_options.md))

K2 numbers:
- Formula prices, 2024 on: profit per week: **3,636** Rs per lot ([results/36_short_vol_rescore.md:117](../results/36_short_vol_rescore.md))
- Same: luck-wobble (t): **2.33** ([results/36_short_vol_rescore.md:117](../results/36_short_vol_rescore.md))
- Real traded prices, 2024 on: profit per week: **+2,115** Rs per lot ([research/roadmap.md:65](roadmap.md))
- Same: luck-wobble (t): **1.33** ([research/roadmap.md:65](roadmap.md))

K3 numbers:
- Falling minus rising markets: profit per trade: **+476** Rs ([results/41_regime_split.md:85](../results/41_regime_split.md))
- Same: luck-wobble (t): **4.51** ([results/41_regime_split.md:17](../results/41_regime_split.md))

## 6. Disagreements between tests

### D1. The Friday-to-Monday sale under Tuesday expiry: rows 78 and 81, reconciled by row 92

Row 78's C5 (sell Friday, buy back Monday, Tuesday-expiry weeks) made Rs 283.0 a week (t 1.7); row 81's T-2 to T-1 cell made Rs 397.6 (t 3.1). Row 92 (20 Oct 2026) rebuilt both week by week. Both figures are right by their own rules, and neither script has a coding error. In 50 weeks the two rows make the same trade, to the rupee. The other 6 weeks of each are holiday weeks, when the week's contract expired on a Monday or Monday was shut. There row 78 held the next week's contract and made Rs -6,273 in all; row 81 traded Thursday to Friday instead and made Rs +148. Those weeks of row 78 explain Rs 112.0 of the Rs 114.7 a week gap. On the 50 weeks both rows place the same Friday-to-Monday trade it made Rs +442.4 a week (t 3.2): Rs 301.4 a week on 2025 expiries and Rs 515.0 on 2026 expiries; worst week Rs -3,937.8. That figure is reported, not graded: both rows had already read those weeks. Six holiday weeks are too few to say which way of handling them is better.

- Row 78 C5, Tuesday-expiry weeks: profit per week: **283.0** Rs per lot of 65 ([results/78_day_combinations.md:23](../results/78_day_combinations.md))
- Same: luck-wobble (t): **1.7** ([results/78_day_combinations.md:23](../results/78_day_combinations.md))
- Row 81 T-2 to T-1, Tuesday-expiry weeks: profit per week: **397.6** Rs per lot of 65 ([results/81_tminus_grid.md:105](../results/81_tminus_grid.md))
- Same: luck-wobble (t): **3.1** ([results/81_tminus_grid.md:105](../results/81_tminus_grid.md))
- Holiday weeks in which the two rules trade differently: **6** weeks of each row's 56 ([results/92_reconcile_78_81.md:1](../results/92_reconcile_78_81.md))
- Weeks both rows trade the same way (same days, contract, strikes and prices): **50** weeks ([results/92_reconcile_78_81.md:1](../results/92_reconcile_78_81.md))
- Row 78 in those holiday weeks (next week's contract, 11 days out): result in all: **-6,273** Rs per lot of 65 ([results/92_reconcile_78_81.md:1](../results/92_reconcile_78_81.md))
- Row 81 in those holiday weeks (Thursday to Friday, no weekend): result in all: **+148** Rs per lot of 65 ([results/92_reconcile_78_81.md:5](../results/92_reconcile_78_81.md))
- The gap, row 81's average minus row 78's: **114.7** Rs a week ([results/92_reconcile_78_81.md:117](../results/92_reconcile_78_81.md))
- Part of the gap from row 78's six holiday weeks: **112.0** Rs a week ([results/92_reconcile_78_81.md:116](../results/92_reconcile_78_81.md))
- The 50 matched weeks, reconciled (reported, not graded): profit per week: **+442.4** Rs per lot of 65 after cost ([results/92_reconcile_78_81.md:1](../results/92_reconcile_78_81.md))
- Same: luck-wobble (t): **3.2** ([results/92_reconcile_78_81.md:1](../results/92_reconcile_78_81.md))
- Matched weeks with a 2025 expiry (17 weeks): profit per week: **301.4** Rs per lot of 65 ([results/92_reconcile_78_81.md:127](../results/92_reconcile_78_81.md))
- Matched weeks with a 2026 expiry (33 weeks): profit per week: **515.0** Rs per lot of 65 ([results/92_reconcile_78_81.md:128](../results/92_reconcile_78_81.md))
- Matched weeks: worst week: **-3,937.8** Rs per lot of 65 ([results/92_reconcile_78_81.md:129](../results/92_reconcile_78_81.md))

## 7. Every other row, one line each

One row is a test not placed in sections 2-5, with the first line of its results file or its first extracted number. Rows in sections 2-5: 17, 23, 25, 27, 36, 41, 44, 45, 48, 51, 54, 56, 60, 63, 64, 76, 77, 78, 81, 82, 86, 88, 89, 90.

| row | test | verdict | headline from its file | source |
|---|---|---|---|---|
| 01 | Two-state daily chain (today UP/DOWN -> tomorrow UP/DOWN) | FAIL | P(tomorrow UP \| today UP), official close, full history: 57% percent of days (probability); no cost charged | [NOTES.md:14](../NOTES.md) |
| 04 | Overnight hold, every night (registry row 03-04) | FAIL | Is it working after cost? NO. It earns about Rs 59 per night on the test capital at the risk-managed size, and the worst run on record cost Rs 298,592 (30% of capital). | [results/04_overnight_backtest.md:1](../results/04_overnight_backtest.md) |
| 06 | Gap-size bands -> session | FAIL | Sessions up after a BIG_DN gap, full sample: 54.6% percent of days (base 46.9%) | [NOTES.md:48](../NOTES.md) |
| 07 | Joint gap/session state lookup | FAIL | Usable rows at k=1 (states with at least 50 days): 14/81 rows | [research/roadmap.md:37](roadmap.md) |
| 09 | Conditional session at 09:15 (history and today's gap -> session) | FAIL | Direction-only test p-value (state -> session direction): p=0.13 p-value | [NOTES.md:80](../NOTES.md) |
| 10 | All-cases enumeration (3,280 gap/session cases ranked by Wilson lower bound) | FAIL | Registry result: best edge found: 13.1 percentage points over base rate (bar 17.4 iid / 24.3 block) | [research/roadmap.md:39](roadmap.md) |
| 11 | Forward test and holdout test (the straddle case, and every case) | FAIL | Straddle case, holdout split 2023-01-01: probability on TRAIN then on TEST: 89.7 percent of days (TRAIN); 28 TEST days | [results/11_holdout_test.md:59](../results/11_holdout_test.md) |
| 13 | Kill test: the straddle case on seven other indices plus a mirror-image control | FAIL | Instruments (of 7 outside NIFTY 50) where the case passes, and where the mirror control passes: 2 of 7 instruments each | [results/13_kill_test.md:5](../results/13_kill_test.md) |
| 16 | 15-minute bar memory and time-of-day rules | FAIL | Is it working after cost? NO. It loses about Rs 11,678 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 344,229 (34% of capital). | [results/16_intraday_15min.md:1](../results/16_intraday_15min.md) |
| 18 | Opening range: midpoint, retest and breakout (ORB), first hour to rest of day | FAIL | Is it working after cost? NO. It loses about Rs 12,329 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 757,437 (76% of capital). | [results/18_opening_range.md:1](../results/18_opening_range.md) |
| 19a | Consolidation (box) breakout | FAIL | Is it working after cost? NO. It loses about Rs 15,829 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 1,012,695 (101% of capital). | [results/19_intraday_patterns.md:1](../results/19_intraday_patterns.md) |
| 19b | Failed breakout (PO3, power of three) | FAIL | 15-minute bars, TEST profit per trade (205 trades): -919 Rs per trade, one lot of 75, after cost, TEST 2024-01-01 onward (-0.050% of index) | [results/19_intraday_patterns.md:31](../results/19_intraday_patterns.md) |
| 19c | Fair value gap (FVG) re-entry | FAIL | 15-minute bars, TEST profit per trade (583 trades): -904 Rs per trade, one lot of 75, after cost, TEST 2024-01-01 onward (-0.050% of index) | [results/19_intraday_patterns.md:32](../results/19_intraday_patterns.md) |
| 19d | Inverse fair value gap | FAIL | 15-minute bars, TEST profit per trade (63 trades): the best pattern in the file: -18 Rs per trade, one lot of 75, after cost, TEST 2024-01-01 onward (-0.002% of index; t -0.050) | [results/19_intraday_patterns.md:30](../results/19_intraday_patterns.md) |
| 30 | Volatility forecast for premium selling | FAIL | TEST log-loss, full model (2024-01-02 to 2026-05-18): 1.0501 log-loss (lower is better); base rate 1.0986 | [results/30_vol_forecast.md:190](../results/30_vol_forecast.md) |
| 32 | HMM regimes on daily returns | FAIL | 2015+ move-size band log-loss, HMM K=3 (base rate 1.0986): 1.0164 log-loss (lower is better) | [results/32_hmm_regimes.md:286](../results/32_hmm_regimes.md) |
| 33 | First-candle option scalp (the owner's video rule) | FAIL | Is it working after cost? NO. It loses about Rs 85 per trade on the test capital at the risk-managed size, and the worst run on record cost Rs 154,514 (15% of capital). | [results/33_first_candle.md:1](../results/33_first_candle.md) |
| 34 | Pockets of predictability across 181 NSE stocks | FAIL | Is it working after cost? NO, and the profit below is on paper only. It earns about Rs 24,770 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 137,719 (14% of capital). | [results/34_pockets.md:1](../results/34_pockets.md) |
| 35 | Monthly short 5% out-of-the-money strangle | FAIL | Is it working after cost? NO. It earns about Rs 834 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 186,355 (19% of capital). | [results/35_monthly_strangle.md:1](../results/35_monthly_strangle.md) |
| 37 | Cross-sectional short-term reversal on 181 stocks (Medallion-shaped test) | FAIL | Best out-of-sample variant (5-day sort, 5-day hold), gross annual Sharpe 2015-2022 (bar is above 1): 0.87 annual Sharpe, gross | [results/37_cross_sectional_reversal.md:128](../results/37_cross_sectional_reversal.md) |
| 39 | Any trade inside the first-hour range (small target, wide stop) | FAIL | Futures, best of 48 (short, target 30, stop 60): TEST profit per trade: -762 Rs per trade, one NIFTY lot of 75, after cost, 1,549 TEST days 2020 to 2026-05 | [results/39_range_trade.md:119](../results/39_range_trade.md) |
| 40 | HMM with intraday realised volatility, as forecaster and as the sigma for row 77's strikes | FAIL | Is it working after cost? NO. As a forecaster of tomorrow's move size the two-input HMM beats base rate, RV20, intraday RV in both periods, | [results/40_hmm_rv_sigma.md:1](../results/40_hmm_rv_sigma.md) |
| 42 | Monthly reversal (Jegadeesh 1990) on 181 NSE stocks | FAIL | Long-short reversal, out of sample 2015-2022: gross profit per month: 0.290 % a month, gross | [results/42_monthly_reversal.md:81](../results/42_monthly_reversal.md) |
| 43 | Intraday short straddle on real option prices (10:16 to 15:15) | FAIL | Does selling the intraday straddle make money on REAL prices, after cost? NO. Not proven: it earns about Rs 28,380 a month on the test capital at the risk-managed size (4 lots); the worst run cost Rs 107,406 (11%). | [results/43_real_straddle.md:1](../results/43_real_straddle.md) |
| 46 | Chart-structure matching (similar past mornings -> the afternoon) | FAIL | Does matching today's chart structure to history work, after cost? NO. It loses about Rs 6,646 per month on the test capital at the risk-managed size (1 lot), and the worst run on record cost Rs 636,242 (64% of capital). | [results/46_chart_match.md:1](../results/46_chart_match.md) |
| 47 | Search for any profitable target and stop in NIFTY futures | FAIL | Is there any target-and-stop combination that makes money after cost? NO. Best on 2015-19 (short from 10:16, target 1%, stop 0.5%): loses Rs 11,134 a month on the test capital in 2020-26, worst run Rs 960,482 (96% of ... | [results/47_find_combination.md:1](../results/47_find_combination.md) |
| 50 | Sell options at the close, buy back next morning | FAIL | Does selling options at the close and buying back next morning make money on REAL prices, after cost? NO. | [results/50_overnight_decay.md:1](../results/50_overnight_decay.md) |
| 53 | Expiry-day pinning to the biggest open-interest strike (max pain) | FAIL | Does NIFTY pin to the biggest open-interest strike on expiry day, and does that make money after cost? NO. | [results/53_pinning.md:1](../results/53_pinning.md) |
| 55 | Does late-day selling reverse overnight? | FAIL | Does late-day selling reverse overnight, and does buying it make money after cost? NO. | [results/55_late_selling_overnight.md:1](../results/55_late_selling_overnight.md) |
| 57 | First print minute by minute, and the 09:16 expiry-day straddle (NIFTY) | FAIL | Does selling 60 seconds late, at the 09:16 bar's first trade, make money after cost? NO. The at-the-money call bought back at 09:30 makes Rs | [results/57_first_print.md:1](../results/57_first_print.md) |
| 59 | Stock screen freeze C: residual-gap trend, overnight in stock futures | FAIL | Do the frozen residual-gap rules (freeze C) make money on 2022-2026, data they never saw, after cost? NO: none passes, and what little they make sits on NSE's averaged close and auction open, not a personality. | [results/23b_stock_holdout.md:1](../results/23b_stock_holdout.md) |
| 61 | The 15:00 pattern as a sold call | FAIL | Does selling the call on the 15:00 selling signal? NO. | [results/60_closing_dip.md:3](../results/60_closing_dip.md) |
| 65 | NIFTY weekly skew as a forecast of the week's realised volatility | FAIL | Does NIFTY's skew help forecast the week's volatility beyond the at-the-money price? NO. | [results/65_vol_skew.md:1](../results/65_vol_skew.md) |
| 66 | Put premium against call premium at matched distance (25-delta skew trade) | FAIL | Once the direction is hedged out, is the out-of-the-money put dearer than the call after cost? NO. | [results/65_vol_skew.md:3](../results/65_vol_skew.md) |
| 67 | Giordano RAAM and AAM after publication | FAIL | Does Giordano's ranked model beat its benchmark after cost on the months after it was published? NO. | [results/67_giordano.md:1](../results/67_giordano.md) |
| 68 | Giordano's ranking engine on Indian ETFs | FAIL | Sharpe ratio after cost over the Nifty 1D Rate, TEST Jan 2019 to Aug 2026: 0.49 Sharpe ratio | [results/67_giordano.md:73](../results/67_giordano.md) |
| 69 | Does NIFTY's skew predict next week's return? (clean re-test, 2009-2019) | FAIL | Does NIFTY's skew predict next week's return on 2009-2018, years never used for this question? NO. | [results/69_skew_return.md:1](../results/69_skew_return.md) |
| 70 | Closing dip on SENSEX weekly options | FAIL | Does SENSEX's at-the-money straddle also fall into the close enough to pay a seller after cost? NO. | [results/70_sensex_close_dip.md:1](../results/70_sensex_close_dip.md) |
| 71 | The owner's Colab probability machine (cells 25 and 29) at every minute | FAIL | Does trading the Colab machine's probabilities make money after option cost on 2020-2026, against random minutes? NO. | [results/71_colab_probability.md:1](../results/71_colab_probability.md) |
| 72 | 09:20 gap-up put (retest on BANKNIFTY) | FAIL | Is it working? NO. On BANKNIFTY, data never read for this state, the 09:20 gap-up short hit its target first on 53.9% of 191 trades, +0.26 luck-wobbles from the 53% it needed; more than +2 were needed. | [results/72_gapup_put.md:1](../results/72_gapup_put.md) |
| 75 | Does recent performance predict the next month? (timing rule on the project's own strategies) | FAIL | Does a strategy's last few months tell you whether to trade it next month? NO. On months it never saw, the rule 'trade it next month only if | [results/75_recent_performance.md:1](../results/75_recent_performance.md) |
| 80 | HMM calm/wild switch on the short-volatility trades | FAIL | Does an HMM calm/wild switch make the short-volatility trades better after cost, beyond a plain India VIX rule? NO. It made them worse: the | [results/80_hmm_switch.md:1](../results/80_hmm_switch.md) |
| 83 | Pairs and ratio mean reversion on NSE futures | FAIL | Is it working after cost? NO (0 of 2 cells pass). Index pair loses Rs 8,739 a month on the test capital, worst run Rs 807,174; stock book (too big for the test capital) earns Rs 52,858 a month, worst run Rs 2,182,704. | [results/83_pairs.md:1](../results/83_pairs.md) |
| 84 | Sell NIFTY premium after an India VIX spike | FAIL | Is it working after cost? NO (TEST luck-wobble 0.89, the gate needs 2). It earns about Rs 2,397 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 150,204 (15% of capital). | [results/84_vix_spike.md:1](../results/84_vix_spike.md) |
| 85 | Weekly reversal in single-stock futures, 3 best and 3 worst (Medallion-shaped, retail size) | FAIL | Is it working after cost? NO. On TEST the six-name book loses about Rs 4 a week with Rs 1 lakh a leg (t -0.00), worst run Rs 348,461; six legs need about Rs 11.7 lakh of margin, more than the test capital. | [results/85_stock_futures_reversal.md:1](../results/85_stock_futures_reversal.md) |
| 87 | A crash plan for row 77: a stop at twice the premium and a bought wing | FAIL | Does a crash plan make the Monday-to-Friday strangle safer for its cost? NO. Measured as profit a year per rupee of worst run on daily | [results/87_crash_plan.md:1](../results/87_crash_plan.md) |
| 91 | Owner's correlation-matrix pairs idea as a registered test | FAIL | Is it working after cost? NO. The correlation-picked pairs book loses Rs 241 a month on the test capital (risk-managed, Rs 1 lakh a leg), worst run Rs 129,754; BANKNIFTY/FINNIFTY fails (t -1.51). | [results/91_corr_pairs.md:1](../results/91_corr_pairs.md) |
| 93 | Intraday pairs on 15-minute bars (the owner's correlation idea at its own speed) | FAIL | Is it working after cost? NO. On the test capital at Rs 1 lakh a leg, cell 1 loses Rs 14,005 a month, worst run Rs 1,159,768; cell 2 loses Rs 6,044, worst run Rs 544,257. | [results/93_intraday_pairs.md:1](../results/93_intraday_pairs.md) |
| 94 | Six stop levels for T1 (row 77): 1x-3x the premium, Rs 2,500-7,500 a lot | FAIL | Is a stop working after cost? NO. None of the 6 stop levels beat no stop on profit a year per rupee of worst run on daily marks in both | [results/94_stop_levels.md:1](../results/94_stop_levels.md) |
| 95 | Buy back only T1's threatened leg (row 77): by the index or by the leg's price | FAIL | Is closing only the threatened leg working after cost? NO. Neither version beat no exit on profit a year per rupee of worst run on daily | [results/95_leg_buyback.md:1](../results/95_leg_buyback.md) |
| 03 | Overnight (gap) vs session legs of the day | MEASUREMENT | Share of days NIFTY gaps UP (tradeable prices, 2015-2026): 67% percent of days | [NOTES.md:19](../NOTES.md) |
| 05 | Markov chain order selection (how many past days matter) | MEASUREMENT | Out-of-sample log-loss, daily direction 2015+ (all orders): 0.692 log-loss (coin flip ln2 = 0.693) | [NOTES.md:42](../NOTES.md) |
| 08 | Rolling 250-day window of the key probabilities | MEASUREMENT | Gap-up share, windows ending 2016-2021: 65-77% percent of days per 250-day window | [NOTES.md:73](../NOTES.md) |
| 20 | Stock personality screen, part 1: universe and metrics | MEASUREMENT | Does any F&O stock show a personality that beats luck in 2010-2021? YES. 13 of 165 stocks clear the null bar. Frozen: MARICO, DABUR, OBEROIRLTY, GODREJCP, TRENT, all with the gap-fill fade at the open, cash intraday. | [results/20_stock_screen.md:1](../results/20_stock_screen.md) |
| 21 | Stock personality screen, part 2: the luck test (nulls) | MEASUREMENT | Stocks whose composite beat the registered null's bar: 13 of 165 stocks | [research/roadmap.md:49](roadmap.md) |
| 22 | Stock personality screen, part 3: freeze five rules (freeze A) | MEASUREMENT | TRAIN profit per trade after cost, the five (in-sample, flattering): +0.35% to +0.69% % a trade after cost, TRAIN 2010-2021 | [research/roadmap.md:50](roadmap.md) |
| 52 | What intraday options cost a buyer; the first print; three buyer signals re-scored | MEASUREMENT | What does it really cost to buy an at-the-money NIFTY option for an hour, after the gamma pays some of it back? About Rs 24 a lot on an | [results/52_option_economics.md:1](../results/52_option_economics.md) |
| 58 | Stock screen freeze B: corrected gap-fill null | MEASUREMENT | Under the corrected gap-fill test, which F&O stocks show a personality in 2010-2021? 9 of 165 clear luck's bar. Freeze B: MARICO, DABUR, GODREJCP, OBEROIRLTY, TRENT, all with the gap-fill fade at the open, cash intraday. | [results/58_refreeze.md:1](../results/58_refreeze.md) |
| 62 | Real bid-ask spread, and whether the closing dip shows in the quotes | MEASUREMENT | Is the real bid-ask on an at-the-money NIFTY option at the close smaller than the Rs 0.50 a side every option test assumed? YES. | [results/62_real_spread.md:1](../results/62_real_spread.md) |
| 79 | The short-volatility book: closing-dip straddle, Monday-to-Friday strangle and expiry-day straddle, pooled | MEASUREMENT | How much can the three short-volatility trades carry together on the test capital, on paper? 2 lots of each, set by margin, not risk: about Rs | [results/79_short_vol_book.md:1](../results/79_short_vol_book.md) |
| 96 | How many lots of T1 (row 77) survive a week like 2 Nov 2026: sizing for weeks worse than the backtest | MEASUREMENT | Is T1 safe at the 4 lots the tracker carried? NO. The risk-managed size is 3 lots on the test capital: in the backtest that earned about Rs 12,391 | [results/96_sizing_stress.md:1](../results/96_sizing_stress.md) |
| 24 | Stock personality screen, part 5: the spread (live auction-fill check) | NOT-RUN | Break-even spread, MARICO (Rs 2.27 a share at the 15 May 2026 close of 841.15): 0.270 % of the price Waits on: Owner fills results/stock_spread_log.csv, one row per stock per day (results/23_stock_holdout.md lines 414-417); roadmap line 400 lists row 24 among the live op | [results/23_stock_holdout.md:405](../results/23_stock_holdout.md) |
| 26 | Walk-forward logistic regression (ML) | NOT-RUN |  Waits on: None scheduled; roadmap long-term step 7 asks for the feature list and pass criteria in NOTES.md first (line 171). |  |
| 28 | Volatility-scaled bands | NOT-RUN |  Waits on: NOTES.md line 542 (early step log): the idea 'is now the highest-value next step'; no later file schedules it. |  |
| 38 | Cross-sectional reversal in single-stock futures (decile version) | NOT-RUN | Registered spread assumptions for the futures version: 0.05% and 0.10% % per round trip Waits on: None registered; the idea was adapted as row 85, which failed | [research/roadmap.md:67](roadmap.md) |
| 49 | Live fill check at the expiry-day open (no order placed) | NOT-RUN | Registered bar: average 10-second best bid within this of NSE's official open: 0.75 Rs per leg Waits on: Log best bid at 09:15:10, 09:15:30 and 09:16:00 each morning and compare with NSE's official open that evening (research/roadmap.md row 49); results/57_first_pr | [research/roadmap.md:78](roadmap.md) |
| 73 | Closing dip re-test under NSE's closing auction (from 2026-08-03) | NOT-RUN | Registered bar: t-stat either cell must beat (two cells): 2.24 t (luck-wobble) Waits on: Grade once at least 60 ordinary days are on file, and again at 120 (research/roadmap.md row 73) | [research/roadmap.md:102](roadmap.md) |
| 74 | What NSE's closing auction changes for the other strategies | NOT-RUN | NSE's F&O segment now trades to this time (fact row 74 would check against NSE's own circulars; web-sourced, validate): 15:40 India clock time Waits on: (5) propose what each affected strategy's rule should become, as proposed registry rows, not graded (research/roadmap.md row 74) | [research/roadmap.md:103](roadmap.md) |
| 02 | Close-definition check (official 30-minute-average close vs tradeable last-minute close) | NOT-A-STRATEGY | Row spread P(UP\|UP) - P(UP\|DOWN) on the official 30-minute-average close: 7.9 percentage points | [NOTES.md:16](../NOTES.md) |
| 12 | Null benchmark: what pure noise produces from the same search | NOT-A-STRATEGY | Largest edge found on the REAL data: 13.1 percentage points over base rate | [results/12_null_benchmark.md:9](../results/12_null_benchmark.md) |
| 14 | Simple report: every case in one plain table | NOT-A-STRATEGY | Trading days in the table: 2,789 days (2015-01-12 to 2026-05-14) | [results/14_simple_report.md:3](../results/14_simple_report.md) |
| 15 | Today lookup: current gap/session state and next-day odds | NOT-A-STRATEGY | Days the odds are counted from (frozen at 2026-05-15): 2,797 days (2,795 usable day-pairs) | [results/15_today.md:7](../results/15_today.md) |
| 29 | Option structures vs futures for the turn-of-month rule (instrument choice) | NOT-A-STRATEGY | Futures: mean profit per event after cost, out of sample 2015+ (133 common events): +2,390 Rs per lot of 75 per turn-of-month event | [results/29_structures.md:387](../results/29_structures.md) |
| 31 | Rolling-window pattern persistence | NOT-A-STRATEGY | Is it working after cost? NO. It loses about Rs 6,024 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 853,628 (85% of capital). | [results/31_rolling_persistence.md:1](../results/31_rolling_persistence.md) |
| 97 | Size T1 (row 77) by India VIX: a 0-5 lot table read each Monday, against 3 lots every week | PASS-CAVEATED | Is sizing T1 by India VIX working after cost? YES. The VIX book earns Rs 98,277 a year on the test capital with a worst run on daily marks of Rs Waits on: forward weeks: 97_vix_sizing.py reports both books on every settled ledger week | [results/97_vix_sizing.md:1](../results/97_vix_sizing.md) |

What this table says: 50 FAIL, 11 MEASUREMENT, 7 NOT-RUN, 6 NOT-A-STRATEGY, 1 PASS-CAVEATED.

## 8. Every row at a glance

One row is one test in research/roadmap.md, with the verdict its own grading gave and where it sits on this page (T, E, W and K entries are in sections 2-5).

| row | test | verdict | on this page |
|---|---|---|---|
| 01 | Two-state daily chain (today UP/DOWN -> tomorrow UP/DOWN) | FAIL | section 7 |
| 02 | Close-definition check (official 30-minute-average close vs tradeable last-minute close) | NOT-A-STRATEGY | section 7 |
| 03 | Overnight (gap) vs session legs of the day | MEASUREMENT | section 7 |
| 04 | Overnight hold, every night (registry row 03-04) | FAIL | section 7 |
| 05 | Markov chain order selection (how many past days matter) | MEASUREMENT | section 7 |
| 06 | Gap-size bands -> session | FAIL | section 7 |
| 07 | Joint gap/session state lookup | FAIL | section 7 |
| 08 | Rolling 250-day window of the key probabilities | MEASUREMENT | section 7 |
| 09 | Conditional session at 09:15 (history and today's gap -> session) | FAIL | section 7 |
| 10 | All-cases enumeration (3,280 gap/session cases ranked by Wilson lower bound) | FAIL | section 7 |
| 11 | Forward test and holdout test (the straddle case, and every case) | FAIL | section 7 |
| 12 | Null benchmark: what pure noise produces from the same search | NOT-A-STRATEGY | section 7 |
| 13 | Kill test: the straddle case on seven other indices plus a mirror-image control | FAIL | section 7 |
| 14 | Simple report: every case in one plain table | NOT-A-STRATEGY | section 7 |
| 15 | Today lookup: current gap/session state and next-day odds | NOT-A-STRATEGY | section 7 |
| 16 | 15-minute bar memory and time-of-day rules | FAIL | section 7 |
| 17 | Turn-of-month long | PARTIAL | W1 |
| 18 | Opening range: midpoint, retest and breakout (ORB), first hour to rest of day | FAIL | section 7 |
| 19a | Consolidation (box) breakout | FAIL | section 7 |
| 19b | Failed breakout (PO3, power of three) | FAIL | section 7 |
| 19c | Fair value gap (FVG) re-entry | FAIL | section 7 |
| 19d | Inverse fair value gap | FAIL | section 7 |
| 20 | Stock personality screen, part 1: universe and metrics | MEASUREMENT | section 7 |
| 21 | Stock personality screen, part 2: the luck test (nulls) | MEASUREMENT | section 7 |
| 22 | Stock personality screen, part 3: freeze five rules (freeze A) | MEASUREMENT | section 7 |
| 23 | Stock opening-auction fade, five stocks: holdout 2022-2026 (freeze A) | PASS-CAVEATED | T6 |
| 24 | Stock personality screen, part 5: the spread (live auction-fill check) | NOT-RUN | section 7 |
| 25 | Stock personality screen, part 6: forward ledger of the five frozen fades | MEASUREMENT | T6 |
| 26 | Walk-forward logistic regression (ML) | NOT-RUN | section 7 |
| 27 | Conditional overnight at 15:15 (long after an up-so-far day) | NOT-RUN | W2 |
| 28 | Volatility-scaled bands | NOT-RUN | section 7 |
| 29 | Option structures vs futures for the turn-of-month rule (instrument choice) | NOT-A-STRATEGY | section 7 |
| 30 | Volatility forecast for premium selling | FAIL | section 7 |
| 31 | Rolling-window pattern persistence | NOT-A-STRATEGY | section 7 |
| 32 | HMM regimes on daily returns | FAIL | section 7 |
| 33 | First-candle option scalp (the owner's video rule) | FAIL | section 7 |
| 34 | Pockets of predictability across 181 NSE stocks | FAIL | section 7 |
| 35 | Monthly short 5% out-of-the-money strangle | FAIL | section 7 |
| 36 | Weekly short ATM straddle held to expiry (withdrawn) | WITHDRAWN | K2 |
| 37 | Cross-sectional short-term reversal on 181 stocks (Medallion-shaped test) | FAIL | section 7 |
| 38 | Cross-sectional reversal in single-stock futures (decile version) | NOT-RUN | section 7 |
| 39 | Any trade inside the first-hour range (small target, wide stop) | FAIL | section 7 |
| 40 | HMM with intraday realised volatility, as forecaster and as the sigma for row 77's strikes | FAIL | section 7 |
| 41 | Do our signals work better in a falling market? (regime filter) | PASS-CAVEATED | K3 |
| 42 | Monthly reversal (Jegadeesh 1990) on 181 NSE stocks | FAIL | section 7 |
| 43 | Intraday short straddle on real option prices (10:16 to 15:15) | FAIL | section 7 |
| 44 | Quarterly equal-weight top-10 momentum basket | PASS-CAVEATED | W3 |
| 45 | Check of rows 35 and 36 model premiums against real traded prices | FAIL | K2 |
| 46 | Chart-structure matching (similar past mornings -> the afternoon) | FAIL | section 7 |
| 47 | Search for any profitable target and stop in NIFTY futures | FAIL | section 7 |
| 48 | Expiry-day straddle sold at the open (NIFTY) | PASS-CAVEATED | T4 |
| 49 | Live fill check at the expiry-day open (no order placed) | NOT-RUN | section 7 |
| 50 | Sell options at the close, buy back next morning | FAIL | section 7 |
| 51 | 1:1 target and stop at any time of day (the 15:00 put after a fall) | PASS-CAVEATED | K1 |
| 52 | What intraday options cost a buyer; the first print; three buyer signals re-scored | MEASUREMENT | section 7 |
| 53 | Expiry-day pinning to the biggest open-interest strike (max pain) | FAIL | section 7 |
| 54 | The 15:00 selling pattern, forward and live (bought put) | WITHDRAWN | K1 |
| 55 | Does late-day selling reverse overnight? | FAIL | section 7 |
| 56 | 15:00 pattern and intraday straddle on five years of real minute option prices | FAIL | K1 |
| 57 | First print minute by minute, and the 09:16 expiry-day straddle (NIFTY) | FAIL | section 7 |
| 58 | Stock screen freeze B: corrected gap-fill null | MEASUREMENT | section 7 |
| 59 | Stock screen freeze C: residual-gap trend, overnight in stock futures | FAIL | section 7 |
| 60 | Closing dip: sell the 15:00 straddle, buy it back at 15:29 (NIFTY) | PASS-CAVEATED | T3 |
| 61 | The 15:00 pattern as a sold call | FAIL | section 7 |
| 62 | Real bid-ask spread, and whether the closing dip shows in the quotes | MEASUREMENT | section 7 |
| 63 | The open-fade basket: strongest TRAIN faders, graded on forward months | FAIL | T6 |
| 64 | Closing dip on BANKNIFTY weekly options | PASS-CAVEATED | E1 |
| 65 | NIFTY weekly skew as a forecast of the week's realised volatility | FAIL | section 7 |
| 66 | Put premium against call premium at matched distance (25-delta skew trade) | FAIL | section 7 |
| 67 | Giordano RAAM and AAM after publication | FAIL | section 7 |
| 68 | Giordano's ranking engine on Indian ETFs | FAIL | section 7 |
| 69 | Does NIFTY's skew predict next week's return? (clean re-test, 2009-2019) | FAIL | section 7 |
| 70 | Closing dip on SENSEX weekly options | FAIL | section 7 |
| 71 | The owner's Colab probability machine (cells 25 and 29) at every minute | FAIL | section 7 |
| 72 | 09:20 gap-up put (retest on BANKNIFTY) | FAIL | section 7 |
| 73 | Closing dip re-test under NSE's closing auction (from 2026-08-03) | NOT-RUN | section 7 |
| 74 | What NSE's closing auction changes for the other strategies | NOT-RUN | section 7 |
| 75 | Does recent performance predict the next month? (timing rule on the project's own strategies) | FAIL | section 7 |
| 76 | Selling far out-of-the-money weekly NIFTY options at a sigma distance | PARTIAL | E3 |
| 77 | Sell Monday, buy back Friday (NIFTY weekly strangle) | PASS-CAVEATED | T1 |
| 78 | Ten entry/exit weekday combinations for selling NIFTY weeklies (last three years) | PARTIAL | T1 |
| 79 | The short-volatility book: closing-dip straddle, Monday-to-Friday strangle and expiry-day straddle, pooled | MEASUREMENT | section 7 |
| 80 | HMM calm/wild switch on the short-volatility trades | FAIL | section 7 |
| 81 | T-minus-x grid for selling NIFTY weeklies (Thursday and Tuesday expiry calendars) | PARTIAL | T1 |
| 82 | Row 77's Monday-to-Friday strangle on BANKNIFTY, FINNIFTY and MIDCPNIFTY weeklies | PASS-CAVEATED | E2 |
| 83 | Pairs and ratio mean reversion on NSE futures | FAIL | section 7 |
| 84 | Sell NIFTY premium after an India VIX spike | FAIL | section 7 |
| 85 | Weekly reversal in single-stock futures, 3 best and 3 worst (Medallion-shaped, retail size) | FAIL | section 7 |
| 86 | Row 77's rule on SENSEX weekly options (BSE) | FAIL | W4 |
| 87 | A crash plan for row 77: a stop at twice the premium and a bought wing | FAIL | section 7 |
| 88 | The Monday-to-Friday strangle across five indices, pooled | MEASUREMENT | E4 |
| 89 | Expiry-day straddle sold at the open on SENSEX weekly options | PASS-CAVEATED | T5 |
| 90 | Expiry-day straddle sold at 09:16 (SENSEX and NIFTY 2025-2026) | FAIL | T4 |
| 91 | Owner's correlation-matrix pairs idea as a registered test | FAIL | section 7 |
| 92 | Audit: why rows 78 and 81 give two results for the Friday-to-Monday strangle under Tuesday expiry | NOT-A-STRATEGY | D1 |
| 93 | Intraday pairs on 15-minute bars (the owner's correlation idea at its own speed) | FAIL | section 7 |
| 94 | Six stop levels for T1 (row 77): 1x-3x the premium, Rs 2,500-7,500 a lot | FAIL | section 7 |
| 95 | Buy back only T1's threatened leg (row 77): by the index or by the leg's price | FAIL | section 7 |
| 96 | How many lots of T1 (row 77) survive a week like 2 Nov 2026: sizing for weeks worse than the backtest | MEASUREMENT | section 7 |
| 97 | Size T1 (row 77) by India VIX: a 0-5 lot table read each Monday, against 3 lots every week | PASS-CAVEATED | section 7 |

What this table says: 100 rows: 55 FAIL, 13 MEASUREMENT, 11 PASS-CAVEATED, 8 NOT-RUN, 7 NOT-A-STRATEGY, 4 PARTIAL, 2 WITHDRAWN.

## 9. Change log

| date | change | your words |
|---|---|---|
| 2026-10-20 | Tracker created: every row of the roadmap placed in a section; nothing on the owner's list yet. | make a document where I will ask you to add the strategies which I think which I can do in the real market, and you know, so that we can keep track of successful strategies. And its data. |
| 2026-10-20 | D1 updated with row 92's reconciliation (results/92_reconcile_78_81.md): rows 78 and 81 differ only in 6 holiday weeks; the 50 weeks both trade the same way give Rs +442.4 a week (t 3.2). Row 92 added to the row index (section 8). No other entry changed. |  |
| 2026-10-22 | Row 93 added to section 7 and the row index: intraday pairs on 15-minute bars FAIL in both cells (results/93_intraday_pairs.md). No other entry changed. |  |
| 2026-10-24 | The owner closed the pairs line after three registered tests failed (rows 83, 91, 93; all in section 7). No entry changed. | Close the pairs line. Nothing more on pairs for now. |
| 2026-11-03 | First runs of both forward paper ledgers: weeks of 19 and 26 Oct written late (backfilled). NIFTY Rs +1,097 and SENSEX Rs +1,178 a lot a week on average; added to T1 and W4. | Yes, run them |
| 2026-11-07 | Stock-fade forward ledger (row 25) brought up to date: eod2_data pulled to 2026-10-23 (GitHub's newest), 40 new trades; all five now Rs +151 a trade (t 1.07) over 251 trades, 33 dated after the 1 Oct freeze. Added to T6; row 25's extracts re-quoted to the rewritten report. | Yes, update it |
| 2026-11-07 | Row 94 added to sections 7 and 8 (FAIL): none of six stop levels on T1 (1x-3x the premium, Rs 2,500-7,500 a lot) beat no stop on profit a year per rupee of worst run in both halves, and every level earned less a week. A line under T1's numbers points to it; row 94 is in the extracts. No other entry changed. | Yes, register 94 |
| 2026-11-07 | Row 95 added to sections 7 and 8 (FAIL): closing only T1's threatened leg, by the index or by the leg's price, did not beat no exit in both halves; the price version cut the average losing week (-2,008 against -2,628) by adding losing weeks (90 against 65). A line under T1's numbers points to it; row 95 is in the extracts. No other entry changed. | Register draft A |
| 2026-11-14 | Both forward ledgers run (Sat 14 Nov, 01:17 IST). The week of 2 Nov settled: NIFTY Rs -50,420.73 a lot of 65 and SENSEX Rs -58,373.99 a lot of 20, after both indices rallied through the sold call; both ledgers now read BELOW what their backtests expect over 3 weeks. The week of 9 Nov was sold (entries on time) and waits for Friday 13 Nov's close. T1's check and worst-on-record and W4's text re-quoted to the rewritten reports and the new ledger lines. No other entry changed. | update |
| 2026-11-14 | T2's check no longer says to reconcile rows 78 and 81 first: row 92 did that on 20 Oct (see D1). Section 6 is renamed from 'Open disagreements between tests' to 'Disagreements between tests', since D1 is settled. No number changed. | Yes, fix them |
| 2026-11-14 | Row 96 added to sections 7 and 8 (MEASUREMENT) and to the extracts: how many lots of T1 survive a week like 2 Nov 2026. T1's size is now 3 lots on the test capital (was 4, row 79): the joined real-price worst run is Rs 50,421 a lot and the week of 2 Nov's move, the largest since March 2008 (3.06 sigmas), would lose Rs 65,946 a lot at the week of 9 Nov's position; both allow 3 lots. T1's size and worst-on-record now quote results/96_sizing_stress.md; row 79's 4-lot figures are kept, relabelled as superseded. No other entry changed. | yes, register the sizing test as row 96 |
| 2026-11-14 | Row 97 added to sections 7 and 8 (PASS-CAVEATED) and to the extracts: sizing T1 by India VIX (a 0-5 lot table from row 96's stress move) beat 3 lots every week on profit a year per rupee of worst run in both halves (1.13 / 2.03 against 1.02 / 1.55) and halved the worst run (68,226 against 134,594), but earned about a third less (98,277 against 144,483 a year); studied weeks, so only a candidate for future weeks. T1's size stays 3 lots; its size line now mentions row 97. No other entry changed. | yes, register the VIX sizing test as row 97 |
| 2026-11-16 | Weekly ledger run (Monday 16 Nov 2026). The week of 9 Nov settled on time: NIFTY +2,422 a lot of 65, SENSEX +2,837 a lot of 20. T1 'fwd' and 'fwdband' and W4 'fwd' re-quoted from line 1-2 of results/77_ledger.md and results/86_ledger.md: 4 settled weeks, NIFTY Rs -11,451 a week against a lower band of Rs -2,062 (still BELOW), SENSEX Rs -13,295 against Rs -2,135 (still BELOW). No new week lost more than the week of 2 Nov, so no new key; 'fwdwk' unchanged. No other entry changed. | run the ledgers on Monday evening |
| 2026-12-06 | Ledger run (Sunday 6 Dec 2026), the first since the scheduled run of 16 Nov. Three weeks settled: 16 Nov (on time) NIFTY +1,259 a lot of 65, SENSEX -895 a lot of 20; 23 Nov (written late, marked backfilled) NIFTY +2,094, SENSEX +4,418; 30 Nov (on time, written on the Sunday after its week) NIFTY +1,768, SENSEX +2,529. T1 'fwd' and 'fwdband' and W4 'fwd' re-quoted from lines 1-2 of results/77_ledger.md and results/86_ledger.md: 7 settled weeks, NIFTY Rs -5,812 a week against a lower band of Rs -1,326 (still BELOW), SENSEX Rs -6,733 against Rs -1,402 (still BELOW). T1 'check' and W4 'why' now dated 6 Dec. No new week lost more than the week of 2 Nov, so 'fwdwk' is unchanged. 97_vix_sizing.py re-run: lines 1-3 unchanged; its forward table now has 7 weeks. T6's stock ledger brought to 2026-12-04 (25_stock_forward.py --pull --save; eod2_data 04c645452f to 747177e52e): 60 new trades, 311 in all, Rs -63 a trade (t -0.44), 93 of them on or after the 1 Oct freeze; T6 'fwdn', 'fwd2', 'fwd2t' and 'post' re-quoted from lines 440 and 458 of results/23_stock_holdout.md, and a new key 'fwdrun' (the ledger's worst losing run, Rs -85,542, deeper than the holdout's Rs 56,925) added to T6's worst-on-record text. The pull deleted 7 and renamed 22 eod2 files; none is in row 20's 2021-12-31 F&O list. No other entry changed. | today is 6 dec, lets check resut of untersted last few weeks |
