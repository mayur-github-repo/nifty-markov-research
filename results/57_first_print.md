Does selling 60 seconds late, at the 09:16 bar's first trade, make money after cost? NO. The at-the-money call bought back at 09:30 makes Rs
16 a lot a day (t 0.39), earning Rs 973 a month on the test capital at 3 lots, worst run Rs 163,582; the expiry-day straddle held to settlement
makes Rs 732 a day (t 1.97), earning Rs 12,613 a month on the test capital at 4 lots, worst run Rs 192,323, but its t is below 2, so it is not
proven.

Is the first option price of the day still too high a minute later, on five years of REAL prices? ONLY ON EXPIRY DAYS. At the 09:16 bar's
first trade, about 60 seconds after the open, the at-the-money straddle stood Rs 54 a lot above its 09:30 price on ordinary days and Rs 282
a lot above on expiry days; at the first trade it had stood Rs 367 and Rs 934 above it. Its normal decay over the next 15 minutes, 09:30 to
09:45, is Rs 32 and Rs 3.

# Step 57 - the first print, minute by minute, on five years of real one-minute option prices

What was tested. On 1,192 trading days from January 2020 to October 2024 of real one-minute prices, the at-the-money straddle (a call plus a
put at the strike nearest the index) was priced at the first print, the day's first trade at 09:15:00, and at nine later moments to 09:30.
Two sales were then entered at the first trade, 60 seconds late and 2 minutes late, to see what a slower order keeps.

What happened. Sixty seconds in, the straddle stood 1.8% (Rs 313 a lot) below its first trade on ordinary days and 7.5% (Rs 652) on expiry
days. The call sold at the first trade makes Rs +335 a day at a t-stat of 5.50 (the average over its luck-wobble; above 2 is rarely luck);
sold 60 seconds late, Rs +16 (t 0.39).

The expiry-day straddle held to settlement (the index's official close, which fixes the payout) makes Rs +1,326 a day at the first trade (t
3.52) and Rs +732 sold 60 seconds late (t 1.97). The first prints are real trades, NSE's own official open for 996 of 996 calls and puts
compared. FAIL: the proven money is in the first minute, and it belongs to whoever is fastest.

## The rule, frozen in this file's header before the run

```
ROADMAP ROW 57, AS REGISTERED 2026-10-01 BEFORE THESE CHAINS WERE READ FOR ANY TEST (printed in the report as written)
| 57 | FIVE YEARS OF REAL MINUTE OPTION PRICES, part 2: the first print, minute by minute (registered 2026-10-01
before these chains were read for any test) | on every day, the at-the-money straddle at the 09:15 bar's first trade
against the 09:15 close, the 09:16 bar's first trade, and the 09:16, 09:17, 09:18, 09:20, 09:25 and 09:30 closes, by
days to expiry and by year, with checks that the first print is not a data artefact: its volume, its match with
NSE's official daily open, and whether it scales with the overnight gap. Then the two sell trades it implies, each
entered at the first trade, at the 09:16 bar's first trade (about 60 seconds late) and at the 09:17 bar's first
trade: the at-the-money call bought back at 09:30, and on expiry days row 48's straddle held to settlement at the
index's official close | data/options/kaggle_ayushsacri, as row 56 | 2020-01 to 2024-10, with 2020-2022 and
2023-2024 shown apart | The discount broker charges plus the same half-spread range | the realistic retail version, entered at
the 09:16 bar's first trade, makes money after cost with t above 2 over the five years; if only the first-trade
version does, the edge belongs to whoever is fastest and row 49 stays the only way to settle it | not run | PROPOSED |

THE MEASUREMENTS (expands row 57; fixed before the full run; this block is printed in the report as written)
    days       every file in data/options/kaggle_ayushsacri from 2020-01-01 to 2024-10-31, read one day at a time
               through option_chain_loader.load_chain (the nearest weekly expiry, every strike that traded), keeping
               strikes within 300 points of the money. Dropped, each counted: the four Diwali Muhurat evenings (no
               09:15 session); the two Saturday disaster-recovery drill sessions, 2024-03-02 and 2024-05-18 (not
               ordinary sessions); any day on which a price this file needs is not a real trade (below). 2021-02-24
               is kept: NSE halted that day at 11:40 for a technical fault, long after 09:30, and its morning is whole.
    clock      bars are labelled at the start of the minute: the bar stamped 09:15 covers 09:15:00-09:15:59. "The
               first trade" is the 09:15 bar's OPEN, the day's first print. "The 09:16 first trade" is the 09:16 bar's
               open, the first print at or after 09:16:00, about 60 seconds late; "the 09:17 first trade" likewise,
               about 2 minutes late. "The HH:MM close" is that bar's last trade, at HH:MM:59 or before.
    strike     K0 = the 50-point strike nearest the index's 09:15 open (the 09:15 bar's open in data/NIFTY
               50_minute.csv; ties to the lower strike). K = the strike nearest that open at which BOTH the call and
               the put traded in the 09:15 bar; if K is not K0 it is counted as a nearby strike; if no such strike
               lies within 100 points the day is dropped. The same K is used at every later minute and for all three
               entries, so the entry time changes the price paid and nothing else.
    real trade every price used is a bar that exists in the file, a minute in which that contract traded; no price is
               carried forward. A day missing any at-the-money call or put bar at 09:15, 09:16, 09:17, 09:18, 09:20,
               09:25 or 09:30 is dropped from everything and counted.
    days to    trading days after the date up to and including the contract's expiry, on the calendar of the chain
    expiry     files without the Muhurat evenings and the drill Saturdays; the expiry is the date in the symbol, or the
               last trading day before it when that date is a holiday (the June 2023 monthly, labelled 29-Jun, expired
               on 28-Jun). 0 = expiry day; groups 0, 1, 2, 3, 4 or more.
    1 RICHNESS the straddle (call + put at K) at the first trade against the 09:15 close, the 09:16 first trade, the
               09:16 close, the 09:17 first trade (the third entry), and the 09:17, 09:18, 09:20, 09:25 and 09:30
               closes. Fall = first trade minus the later price, in Rs a lot of 75; percent = the average fall over
               the average first trade (rows 48 and 52's definition); days it fell; t-stat across days. By days to
               expiry and by year. WHAT IS LEFT at an entry = that entry's price minus the 09:30 close, Rs a lot, and
               as a share of the first trade's own fall to the 09:30 close. THE NORMAL PACE OF DECAY, for scale: the
               fall from the 09:30 close to the 09:45 close, the next 15 minutes (a day whose 09:45 bar is not a real
               trade is left out of this one figure only).
    HEADLINE   "still too high a minute later" is YES for a kind of day (ordinary, expiry) when the straddle falls
    ANSWER     more from the 09:16 first trade to the 09:30 close than from the 09:30 close to the 09:45 close, with
               t above 2 on the per-day difference. YES if both kinds of day, NO if neither, otherwise ONLY ON EXPIRY
               DAYS or ONLY ON ORDINARY DAYS.
    2 CHECKS   (a) VOLUME: units traded in the 09:15 bar of the at-the-money call and put against the 09:16 bar, the
               median minute from 09:16 to 09:30 and the day's median minute; the first minute's share of the first
               15; and the richness on the days whose first minute was thinnest, middle and busiest against later
               minutes (thirds of the days). (b) NSE'S OPEN: on every date that the bhavcopy extracts
               nifty_expiry_day_chains.csv and nifty_weekly_entry_chains.csv share with this data (same date, expiry,
               strike and type, contracts traded), the 09:15 open of the at-the-money call and put against NSE's
               official open, equal within Rs 0.05. (c) THE GAP: gap = the index's 09:15 open over the previous
               official close (data/NIFTY 50_day.csv), minus 1; the fall to the 09:16 first trade by gap band, down
               and up apart, and the Spearman rank correlation of each day's percent fall with the gap's size; and
               each leg's own fall with half the index's move over the same 60 seconds taken out (the at-the-money
               delta), since a stale first print would show as a call too cheap after a gap up and a put too cheap
               after a gap down. (d) AWAY FROM THE MONEY: the same fall at the straddles 50, 100 and 200 points
               either side of K, and in the cheaper leg of each alone, on the days both legs traded at 09:15 and 09:16.
    3 TRADES   each entered three ways, at the first trade, the 09:16 first trade and the 09:17 first trade, at K:
               (a) SELL the at-the-money call, buy it back at the 09:30 close, every day;
               (b) expiry days only, row 48's trade: SELL the at-the-money call and put and hold to settlement;
               payoff = |the index's official close that day (data/NIFTY 50_day.csv, the settlement price) - K|.
               For each: trades, trades that made money after cost, profit per trade after cost per lot of 75,
               t-stat, total, worst single day, worst losing run; the five years, and 2020-2022 and 2023-2024 apart.
    cost       costs.option_round_trip at the discount broker on the real premiums: (a) (sale x 75, purchase x 75, legs=1);
               (b) (premium x 75, payoff x 75, legs=2), as row 48. PLUS a half-spread per unit per leg per side:
               Rs 0.50 primary, Rs 0.25 and Rs 1.00 beside it. (a) pays it on 2 sides of 1 leg, (b) on the entry
               side of 2 legs: Rs 75 a lot either way at Rs 0.50. The half-spread that takes each profit to zero is
               reported.
    PASS       per trade: the 09:16-first-trade version makes money after cost at the Rs 0.50 half-spread with t
               above 2 over the five years (t on rupees per lot per trade). Row 57 passes if either trade does. If
               only the first-trade version does, the edge belongs to whoever is fastest, and row 49, watching the
               live order book, is the only way to settle whether a retail order can reach it.
    sizing     the test capital; margin ASSUMED at 10% of notional for the single short call and 13% for the straddle
               (x the five-year average index x 75); risk-managed = the most lots whose worst losing run over the
               five years stays at or under 20% of capital; all-in = the most lots the margin allows; rupees per
               month = the five-year total over its 58 months x lots.
    check      row 48 tie-out: on the expiry days both files hold, this file's first-trade straddle against row 48's
               own price_days() on NSE's daily file (48_expiry_day.py, loaded read-only through importlib).

KNOWN LIMITS, stated up front
    A one-minute bar is not a quote: there is no bid or ask, so the half-spread is an assumption, and at 09:15 the
    spread is at its widest. The 09:16 bar's open is the first print after 09:16:00 by whoever traded then; it is not
    proof that a retail order would have filled there. The bars cannot say whether the richness is gone in 5 seconds
    or in 55. The data holds only the nearest weekly expiry. Real lot sizes were 75, then 50, then 25 in this window;
    every rupee figure is for a lot of 75, as in row 48. costs.option_round_trip charges exchange fees on the
    settlement leg of (b), which is not a trade (a few rupees).
```

## The data, and which days it covers

Source: Kaggle ayushsacri NIFTY option chains, version 1, read through option_chain_loader.py: one file a trading day, the nearest weekly
expiry, every strike that traded, one-minute bars, no bid or ask; licence unknown, so private research only. Index: data/NIFTY 50_minute.csv
for the 09:15 open, data/NIFTY 50_day.csv for the official close.

One row is one outcome for a trading day in the window: priced, or dropped and why.

| outcome                                                           | days   | share   |
|:------------------------------------------------------------------|:-------|:--------|
| priced at the strike nearest the index open                       | 1174   | 97.6%   |
| priced at a nearby strike (within 100 points)                     | 18     | 1.5%    |
| dropped: a needed at-the-money bar is not a real trade            | 4      | 0.3%    |
| dropped: no strike within 100 points had both legs trade at 09:15 | 1      | 0.1%    |
| dropped: Diwali Muhurat evening, no 09:15 session                 | 4      | 0.3%    |
| dropped: Saturday disaster-recovery drill session                 | 2      | 0.2%    |
| trading days in the window                                        | 1203   | 100%    |

What this table says: 1192 of 1203 (99%) days carry real trades for both at-the-money legs at every minute the tests need, 250 of them
expiry days. Dropped for a missing bar: 2020-03-13 (no trade at 09:25, 09:30); 2020-03-23 (no trade at 09:17, 09:18); 2021-03-18 (no trade
at 09:16); 2022-01-13 (no trade at 09:25).

The index's 09:15 open that picks the strike equals NSE's official daily open on 1191 of 1192 (100%) of these days.

## 1. How rich the first trade is, and how fast it fades

The fall is the first trade minus the later price, for one lot of 75 calls plus 75 puts, and the percent is that fall over the first trade.
The straddle cost Rs 17,218 a lot at the first trade on an average ordinary day and Rs 8,723 on an expiry day.

One row is one later moment; each cell is how far the straddle had fallen from the first trade by then, on ordinary days and on expiry days,
and on how many days it was lower.

| price at          | ordinary days: fall, Rs a lot   | ordinary days: fall, % of the first trade   | ordinary days: days it was lower   | expiry days: fall, Rs a lot   | expiry days: fall, % of the first trade   | expiry days: days it was lower   |
|:------------------|:--------------------------------|:--------------------------------------------|:-----------------------------------|:------------------------------|:------------------------------------------|:---------------------------------|
| 09:15 close       | +284                            | 1.7                                         | 550 of 942 (58%)                   | +612                          | 7.0                                       | 183 of 250 (73%)                 |
| 09:16 first trade | +313                            | 1.8                                         | 565 of 942 (60%)                   | +652                          | 7.5                                       | 185 of 250 (74%)                 |
| 09:16 close       | +318                            | 1.8                                         | 562 of 942 (60%)                   | +764                          | 8.8                                       | 193 of 250 (77%)                 |
| 09:17 first trade | +330                            | 1.9                                         | 563 of 942 (60%)                   | +785                          | 9.0                                       | 194 of 250 (78%)                 |
| 09:17 close       | +314                            | 1.8                                         | 566 of 942 (60%)                   | +800                          | 9.2                                       | 194 of 250 (78%)                 |
| 09:18 close       | +321                            | 1.9                                         | 567 of 942 (60%)                   | +843                          | 9.7                                       | 191 of 250 (76%)                 |
| 09:20 close       | +367                            | 2.1                                         | 572 of 942 (61%)                   | +852                          | 9.8                                       | 190 of 250 (76%)                 |
| 09:25 close       | +344                            | 2.0                                         | 574 of 942 (61%)                   | +931                          | 10.7                                      | 192 of 250 (77%)                 |
| 09:30 close       | +367                            | 2.1                                         | 569 of 942 (60%)                   | +934                          | 10.7                                      | 187 of 250 (75%)                 |

What this table says: 60 seconds in, at the 09:16 first trade, the straddle was Rs 313 a lot cheaper on ordinary days and Rs 652 on expiry
days (t 4.6 and 7.7).

Against row 52: on one year of 2025-2026 prices it found the straddle 5.5% lower at the 09:15 close on ordinary days and 15.2% on expiry
days; these five years give 1.7% and 7.0%. Why the later year was richer is not established here.

How fast it goes: by the last trade of the first minute the straddle had already made 78% of its fall to 09:30 on ordinary days and 65% on
expiry days, so most of the richness is gone within the first minute, by the last trade of the 09:15 bar on both kinds of day. One-minute
bars cannot say whether that takes 5 seconds or 55.

One row is a group of days, by days to expiry (trading days left before the weekly contract settles) and by year; the cells are the percent
fall from the first trade at four moments, then the rupees at the 60-seconds-late entry and what is still left there above the 09:30 price.

| days                                    | days counted   | straddle at the first trade, Rs a lot   | % lower at the 09:15 close   | % lower at the 09:16 first trade   | % lower at the 09:17 first trade   | % lower at the 09:30 close   | fall by the 09:16 first trade, Rs a lot   | days it was lower then   | left at the 09:16 first trade, above the 09:30 close, Rs a lot   |
|:----------------------------------------|:---------------|:----------------------------------------|:-----------------------------|:-----------------------------------|:-----------------------------------|:-----------------------------|:------------------------------------------|:-------------------------|:-----------------------------------------------------------------|
| every day                               | 1192           | 15,436                                  | 2.3                          | 2.5                                | 2.8                                | 3.1                          | +384                                      | 750 of 1192 (63%)        | +102                                                             |
| ordinary days, 1 or more days to expiry | 942            | 17,218                                  | 1.7                          | 1.8                                | 1.9                                | 2.1                          | +313                                      | 565 of 942 (60%)         | +54                                                              |
| expiry days, 0 days to expiry           | 250            | 8,723                                   | 7.0                          | 7.5                                | 9.0                                | 10.7                         | +652                                      | 185 of 250 (74%)         | +282                                                             |
| 1 day to expiry                         | 253            | 13,109                                  | 2.6                          | 2.8                                | 3.2                                | 4.4                          | +370                                      | 149 of 253 (59%)         | +206                                                             |
| 2 days to expiry                        | 252            | 16,506                                  | 1.8                          | 2.0                                | 2.0                                | 1.5                          | +333                                      | 158 of 252 (63%)         | -82                                                              |
| 3 days to expiry                        | 249            | 18,956                                  | 0.9                          | 1.0                                | 1.0                                | 0.9                          | +182                                      | 146 of 249 (59%)         | -14                                                              |
| 4 or more days to expiry                | 188            | 21,401                                  | 1.5                          | 1.8                                | 1.8                                | 2.4                          | +381                                      | 112 of 188 (60%)         | +123                                                             |
| 2020                                    | 248            | 15,093                                  | 3.2                          | 3.3                                | 3.9                                | 4.0                          | +502                                      | 160 of 248 (65%)         | +99                                                              |
| 2021                                    | 246            | 14,877                                  | 2.8                          | 2.9                                | 3.8                                | 4.0                          | +434                                      | 147 of 246 (60%)         | +168                                                             |
| 2022                                    | 246            | 17,512                                  | 1.8                          | 2.0                                | 1.6                                | 3.1                          | +342                                      | 161 of 246 (65%)         | +208                                                             |
| 2023                                    | 245            | 11,780                                  | 1.1                          | 1.5                                | 1.9                                | 2.5                          | +174                                      | 146 of 245 (60%)         | +116                                                             |
| 2024                                    | 207            | 18,374                                  | 2.3                          | 2.6                                | 2.6                                | 2.0                          | +480                                      | 136 of 207 (66%)         | -116                                                             |

What this table says: the first trade was above the 09:16 first trade in every group; by year the fall runs from 1.5% (2023) to 3.3% (2020).
What is left at the 09:16 first trade is Rs +54 a lot on ordinary days and Rs +282 on expiry days, against a normal 15-minute decay of Rs 32
and Rs 3 (09:30 to 09:45).

The headline test. The straddle's fall from the 09:16 first trade to 09:30, less its fall over the next 15 minutes, averages Rs +22 a lot on
ordinary days (t 0.39, 942 days) and Rs +279 on expiry days (t 3.29, 250 days), so the answer is ONLY ON EXPIRY DAYS.

## 2. Is it a quirk of the data? Four checks

(a) Volume. One row is one at-the-money leg; the cells are the median day's units traded in the first minute and in later minutes, and how
the first minute compares.

| leg                   | units in the 09:15 minute   | units in the 09:16 minute   | units in a later minute, 09:16 to 09:30   | first minute as a multiple of a later minute   | first minute's share of the first 15 minutes   | days the first minute was the busiest to 09:30   |
|:----------------------|:----------------------------|:----------------------------|:------------------------------------------|:-----------------------------------------------|:-----------------------------------------------|:-------------------------------------------------|
| the at-the-money call | 848,290                     | 694,162                     | 429,512                                   | 2.0                                            | 12%                                            | 769 of 1192 (65%)                                |
| the at-the-money put  | 689,928                     | 558,325                     | 371,962                                   | 1.9                                            | 11%                                            | 643 of 1192 (54%)                                |

What this table says: the first minute is no thin print; it trades 2.0 times a later minute's volume on the call and 1.9 times on the put,
and 4.8 and 4.5 times the day's median minute.

Split into thirds of days by how busy the first minute was against later minutes, the fall by the 09:16 first trade is 3.3% on the thinnest
third, 3.1% on the middle and 1.3% on the busiest (t 1.9), so on the busiest mornings it is smaller and within luck of zero (a follow-up
below reads this).

Within its own minute the first trade sits a median 54% of the way up the minute's range, and is the minute's high on 19% of legs, so the
price usually trades on both sides of it within those 60 seconds.

(b) NSE's official open. On the 249 expiry days and 249 weekly entry days that NSE's daily file on disk shares with this data, the first
trade of the at-the-money call and put equals NSE's official open on 996 of 996 (100%) legs; the largest gap is Rs 0.00.

(c) The overnight gap, the index's 09:15 open against the previous official close. One row is a band of gap; the leg columns take out half
the index's move over the same 60 seconds, the at-the-money delta.

| overnight gap           | days   | straddle at the first trade, Rs a lot   | fall by the 09:16 first trade, Rs a lot   | fall, % of the first trade   | days it was lower   | call, index move taken out, %   | put, index move taken out, %   |
|:------------------------|:-------|:----------------------------------------|:------------------------------------------|:-----------------------------|:--------------------|:--------------------------------|:-------------------------------|
| down 1% or more         | 47     | 21,915                                  | -333                                      | -1.5                         | 23 of 47 (49%)      | 8.0                             | -14.0                          |
| down 0.5% to 1%         | 81     | 16,418                                  | -247                                      | -1.5                         | 37 of 81 (46%)      | 6.2                             | -11.6                          |
| down 0.25% to 0.5%      | 90     | 16,093                                  | +77                                       | 0.5                          | 52 of 90 (58%)      | 9.2                             | -10.7                          |
| within 0.25% either way | 468    | 14,381                                  | +513                                      | 3.6                          | 320 of 468 (68%)    | 3.1                             | 4.1                            |
| up 0.25% to 0.5%        | 251    | 14,530                                  | +467                                      | 3.2                          | 162 of 251 (65%)    | -4.1                            | 9.5                            |
| up 0.5% to 1%           | 198    | 14,834                                  | +376                                      | 2.5                          | 118 of 198 (60%)    | -5.8                            | 9.2                            |
| up 1% or more           | 57     | 22,416                                  | +957                                      | 4.3                          | 38 of 57 (67%)      | -1.8                            | 8.8                            |

What this table says: on days that opened within 0.25% of the last close the straddle still fell 3.6% (t 8.0), so the richness does not need
a gap. The Spearman rank correlation (-1 to +1; 0 is no link) of a day's percent fall with the gap's size is -0.07, and with its direction
+0.05.

A stale first print would show as a call too cheap after a gap up, or a put too cheap after a gap down. After gaps of 0.5% or more, the
call's own fall is -4.6% on up gaps and the put's -12.7% on down gaps, so the leg the gap favoured printed too cheap at 09:15, the mark of a
stale print (a follow-up below reads this).

(d) Away from the money. One row is a strike above or below the at-the-money one; the straddle there and its cheaper, out-of-the-money leg
alone, from the first trade to the 09:16 first trade.

| strike                  | days   | straddle at the first trade, Rs a lot   | fall by the 09:16 first trade, Rs a lot   | fall, % of the first trade   | days it was lower   | the cheaper leg alone   | cheaper leg at the first trade, Rs a lot   | cheaper leg's fall, %   |
|:------------------------|:-------|:----------------------------------------|:------------------------------------------|:-----------------------------|:--------------------|:------------------------|:-------------------------------------------|:------------------------|
| 200 points below        | 1162   | 20,611                                  | -42                                       | -0.2                         | 570 of 1162 (49%)   | put                     | 3,212                                      | 3.6                     |
| 100 points below        | 1183   | 16,878                                  | +197                                      | 1.2                          | 640 of 1183 (54%)   | put                     | 5,031                                      | 3.6                     |
| 50 points below         | 1168   | 15,973                                  | +405                                      | 2.5                          | 729 of 1168 (62%)   | put                     | 6,340                                      | 3.0                     |
| the at-the-money strike | 1192   | 15,436                                  | +384                                      | 2.5                          | 750 of 1192 (63%)   | -                       | n/a                                        | n/a                     |
| 50 points above         | 1172   | 15,617                                  | +277                                      | 1.8                          | 654 of 1172 (56%)   | call                    | 5,855                                      | 5.4                     |
| 100 points above        | 1178   | 16,509                                  | +128                                      | 0.8                          | 614 of 1178 (52%)   | call                    | 4,488                                      | 6.6                     |
| 200 points above        | 1152   | 20,195                                  | +40                                       | 0.2                          | 586 of 1152 (51%)   | call                    | 2,603                                      | 9.5                     |

What this table says: the straddle was cheaper 60 seconds after the first trade at 6 of 7 strikes; 200 points below the money it rose 0.2%
instead.

Verdict of the four checks, by the rules set before the run: the first trades are NSE's own official open; the first minute trades more than
a later one; the richness is there without a gap; but on the third of mornings with the busiest first minute the richness is smaller and
within luck; after gaps of 0.5% or more the leg the gap favoured prints too cheap, the mark of a stale price; the straddle 200 points from
the money shows no fall.

### Three follow-up checks, added after the run to read the flagged ones (they change no grade)

Stale first prints. A call and a put at one strike imply an index level: the strike plus the call minus the put. On the 128 days that gapped
down 0.5% or more, the first prints implied an index a median 27 points above the index's own 09:15 open, and 8 points above it at the 09:16
first trade; on the 255 days that gapped up as far, 25 points below and 9 points below; on the 468 flat days, level with it both times.

So after a gap the first option prices sit back toward the previous close, as if set before the gap was taken in, and catch up within the
minute. This data cannot say why. The richness that needs no gap is the flat-day figure, 3.6% (t 8.0).

Busy mornings. 37% of the busiest-first-minute days opened 0.5% or more away from the last close, against 31% of the thinnest. On flat days
alone the fall is 3.7%, 3.8% and 3.1% (t 4.1) from the thinnest third to the busiest, so busy mornings are rich too once the gap is set
aside.

Away from the money, balanced. An out-of-the-money strangle, the put below and the call above at equal distance, carries almost no exposure
to the index's first-minute move, which averaged -6.6 points. Its fall to the 09:16 first trade is 4.2% at 50, 5.0% at 100, 6.1% at 200
points either side (t 9.0 to 11.7), so out-of-the-money options are rich at the first print too; a straddle 200 points out mixes one leg in
the money with one far out of it.

## 3. The two sell trades, after cost

Every figure is one lot of 75 after the discount broker's exact charges on the real premiums plus the bid-ask half-spread (half the gap between the
best buying and selling quotes) on each leg and side traded, as row 62 measured it: Rs 0.125 a unit at 09:16-09:20 and Rs 0.10 at 09:30 (Rs
0.075 near expiry); the 09:15 minute itself was never quoted and keeps a cautious Rs 0.50. A losing run (a drawdown) is the largest fall
from a high point of the running total to a later low.

(a) Sell the at-the-money call, buy it back at the 09:30 close, every day. One row is one entry time over one stretch of years.

| entry, years                                            | trades   | trades that made money   | profit per trade, Rs   | t-stat   | total, Rs   | worst single day, Rs   | worst losing run, Rs   |
|:--------------------------------------------------------|:---------|:-------------------------|:-----------------------|:---------|:------------|:-----------------------|:-----------------------|
| sold at the first trade, 2020 to 2024-10                | 1192     | 662 of 1192 (56%)        | +335                   | +5.50    | +399,208    | -9,571                 | -21,619                |
| sold at the first trade, 2020-2022                      | 740      | 394 of 740 (53%)         | +305                   | +3.83    | +225,717    | -7,693                 | -21,619                |
| sold at the first trade, 2023-2024                      | 452      | 268 of 452 (59%)         | +384                   | +4.08    | +173,491    | -9,571                 | -17,840                |
| sold at the 09:16 first trade, 2020 to 2024-10 (graded) | 1192     | 609 of 1192 (51%)        | +16                    | +0.39    | +18,815     | -10,456                | -54,527                |
| sold at the 09:16 first trade, 2020-2022                | 740      | 375 of 740 (51%)         | +23                    | +0.44    | +16,981     | -6,704                 | -54,527                |
| sold at the 09:16 first trade, 2023-2024                | 452      | 234 of 452 (52%)         | +4                     | +0.06    | +1,834      | -10,456                | -32,645                |
| sold at the 09:17 first trade, 2020 to 2024-10          | 1192     | 636 of 1192 (53%)        | +29                    | +0.76    | +34,902     | -9,004                 | -54,866                |
| sold at the 09:17 first trade, 2020-2022                | 740      | 390 of 740 (53%)         | +11                    | +0.21    | +7,893      | -6,513                 | -54,866                |
| sold at the 09:17 first trade, 2023-2024                | 452      | 246 of 452 (54%)         | +60                    | +0.98    | +27,008     | -9,004                 | -24,945                |

What this table says: sold at the first trade the call makes Rs +335 a day at t 5.50; 60 seconds late Rs +16 at t 0.39; 2 minutes late Rs
+29 at t 0.76.

(b) Expiry days only, row 48's trade: sell the at-the-money call and put and hold both to settlement. One row is one entry time over one
stretch of years.

| entry, years                                            | trades   | trades that made money   | profit per trade, Rs   | t-stat   | total, Rs   | worst single day, Rs   | worst losing run, Rs   |
|:--------------------------------------------------------|:---------|:-------------------------|:-----------------------|:---------|:------------|:-----------------------|:-----------------------|
| sold at the first trade, 2020 to 2024-10                | 250      | 167 of 250 (67%)         | +1,326                 | +3.52    | +331,417    | -25,494                | -38,917                |
| sold at the first trade, 2020-2022                      | 154      | 103 of 154 (67%)         | +1,475                 | +3.24    | +227,194    | -25,494                | -34,989                |
| sold at the first trade, 2023-2024                      | 96       | 64 of 96 (67%)           | +1,086                 | +1.65    | +104,223    | -18,394                | -38,917                |
| sold at the 09:16 first trade, 2020 to 2024-10 (graded) | 250      | 160 of 250 (64%)         | +732                   | +1.97    | +182,883    | -27,335                | -48,081                |
| sold at the 09:16 first trade, 2020-2022                | 154      | 99 of 154 (64%)          | +840                   | +1.87    | +129,333    | -27,335                | -36,444                |
| sold at the 09:16 first trade, 2023-2024                | 96       | 61 of 96 (64%)           | +558                   | +0.87    | +53,549     | -18,009                | -48,081                |
| sold at the 09:17 first trade, 2020 to 2024-10          | 250      | 154 of 250 (62%)         | +598                   | +1.63    | +149,587    | -27,784                | -51,464                |
| sold at the 09:17 first trade, 2020-2022                | 154      | 95 of 154 (62%)          | +698                   | +1.55    | +107,446    | -27,784                | -37,675                |
| sold at the 09:17 first trade, 2023-2024                | 96       | 59 of 96 (61%)           | +439                   | +0.70    | +42,141     | -17,687                | -51,464                |

What this table says: sold at the first trade the straddle makes Rs +1,326 an expiry day at t 3.52; 60 seconds late Rs +732 at t 1.97; 2
minutes late Rs +598 at t 1.63.

Tie-out with row 48: on the 249 expiry days both files hold, row 48's own code on NSE's daily file makes Rs +1,229 a day and this file's
first-trade straddle Rs +1,323. They pick the same strike on 238 of 249 (96%) days, where they make Rs +1,281 and Rs +1,281 (largest gap on
one day Rs 0); on the others row 48 took the strike nearest NSE's open among strikes that traded at any time that day.

The spread. One row is one trade and entry over the five years, at the measured spread.

- trade, entry: which sale, and when it was entered
- measured half-spread paid, Rs a unit: the average half-spread over the leg-sides that cross it (both sides of the call; the entry side of each straddle leg, since settlement is not a trade)
- spread paid a trade, Rs a lot: that half-spread in rupees for one lot of 75
- profit per trade after cost, Rs: the average after charges and that spread
- t-stat: the average in luck-wobbles; above 2 is rarely luck
- half-spread that takes it to zero, Rs a unit: the one even half-spread, on every leg-side, at which the average would be zero (the break-even spread)

| trade, entry                                                 | measured half-spread paid, Rs a unit   | spread paid a trade, Rs a lot   | profit per trade after cost, Rs   | t-stat   | half-spread that takes it to zero, Rs a unit   |
|:-------------------------------------------------------------|:---------------------------------------|:--------------------------------|:----------------------------------|:---------|:-----------------------------------------------|
| call to 09:30, sold at the first trade                       | 0.295                                  | 44                              | +335                              | +5.50    | 2.53                                           |
| call to 09:30, sold at the 09:16 first trade                 | 0.107                                  | 16                              | +16                               | +0.39    | 0.21                                           |
| call to 09:30, sold at the 09:17 first trade                 | 0.107                                  | 16                              | +29                               | +0.76    | 0.30                                           |
| expiry straddle to settlement, sold at the first trade       | 0.500                                  | 75                              | +1,326                            | +3.52    | 9.34                                           |
| expiry straddle to settlement, sold at the 09:16 first trade | 0.125                                  | 19                              | +732                              | +1.97    | 5.00                                           |
| expiry straddle to settlement, sold at the 09:17 first trade | 0.125                                  | 19                              | +598                              | +1.63    | 4.11                                           |

What this table says, for the call: sold at the first trade it breaks even at Rs 2.53 against the Rs 0.295 it pays, t +5.50; sold at the
09:16 first trade it breaks even at Rs 0.21 against the Rs 0.107 it pays, t +0.39; sold at the 09:17 first trade it breaks even at Rs 0.30
against the Rs 0.107 it pays, t +0.76.

For the expiry straddle: sold at the first trade it breaks even at Rs 9.34 against the Rs 0.500 it pays, t +3.52; sold at the 09:16 first
trade it breaks even at Rs 5.00 against the Rs 0.125 it pays, t +1.97; sold at the 09:17 first trade it breaks even at Rs 4.11 against the
Rs 0.125 it pays, t +1.63.

## What this is worth on the test capital

One row is one trade and entry. Margin is assumed at 10% of the contract value for the short call and 13% for the straddle, at the five-year
average index of 17,144 x 75: Rs 128,581 and Rs 167,155 a lot. Risk-managed is the most lots whose worst losing run stays at or under 20% of
capital; all-in is the most the margin allows.

| trade, entry                                                 | risk-managed lots   | profit per month, Rs   | profit per month in 2023-2024, Rs   | worst single day, Rs   | worst losing run, Rs   | worst losing run, % of capital   | all-in lots   | all-in profit per month, Rs   | all-in worst losing run, % of capital   |
|:-------------------------------------------------------------|:--------------------|:-----------------------|:------------------------------------|:-----------------------|:-----------------------|:---------------------------------|:--------------|:------------------------------|:----------------------------------------|
| call to 09:30, sold at the first trade                       | 7                   | +48,180                | +55,202                             | -66,998                | -151,335               | 15                               | 7             | +48,180                       | 15                                      |
| call to 09:30, sold at the 09:16 first trade                 | 3                   | +973                   | +250                                | -31,368                | -163,582               | 16                               | 7             | +2,271                        | 38                                      |
| call to 09:30, sold at the 09:17 first trade                 | 3                   | +1,805                 | +3,683                              | -27,011                | -164,598               | 16                               | 7             | +4,212                        | 38                                      |
| expiry straddle to settlement, sold at the first trade       | 5                   | +28,570                | +23,687                             | -127,468               | -194,586               | 19                               | 5             | +28,570                       | 19                                      |
| expiry straddle to settlement, sold at the 09:16 first trade | 4                   | +12,613                | +9,736                              | -109,340               | -192,323               | 19                               | 5             | +15,766                       | 24                                      |
| expiry straddle to settlement, sold at the 09:17 first trade | 3                   | +7,737                 | +5,747                              | -83,352                | -154,393               | 15                               | 5             | +12,895                       | 26                                      |

What this table says: sold 60 seconds late, the call is earning Rs 973 a month on the test capital at 3 lots, worst run Rs 163,582, and the expiry
straddle is earning Rs 12,613 a month on the test capital at 4 lots, worst run Rs 192,323. The fourteenth review's caution stands: SEBI's 2024
rules add margin on short options on expiry day, so the expiry rows overstate the lots.

## Verdict

FAIL. Row 57 needs the realistic entry, the 09:16 bar's first trade, to make money after cost with t above 2 over the five years. The call
sale sold at the 09:16 first trade: Rs +16 a trade at t 0.39, FAIL; the expiry straddle sold at the 09:16 first trade: Rs +732 a trade at t
1.97, FAIL.

Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been measured.

Only the first-trade version makes money with t above 2, so the proven edge belongs to whoever is fastest, and row 49, watching the live
order book, is the only way to settle whether a retail order can reach it.

What no table here prices: the real bid and ask inside the 09:15 minute, which no quote has measured, and where a retail order stands in the
queue at 09:15:00. A one-minute bar shows that someone traded at the first price, not that you would have.

## The three things to take away

1. The first print is rich and it is a real trade: on 1,192 days the straddle's first trade stood 2.5% above the price 60 seconds later, in
every year and at every distance from expiry, and it is NSE's official open on 996 of 996 (100%) legs. After an overnight gap part of it is
a stale first price; on flat days it is 3.6%.

2. Most of it is gone within the first minute, by the last trade of the 09:15 bar on both kinds of day. At the 09:16 first trade the
straddle stands Rs 54 a lot above its 09:30 price on ordinary days and Rs 282 a lot above on expiry days, where the first trade stood Rs 367
and Rs 934 above it.

3. FAIL: sold 60 seconds late the call makes Rs +16 a day (t 0.39) and the expiry straddle Rs +732 (t 1.97), against Rs +335 and Rs +1,326
at the first trade. The proven money belongs to whoever is fastest; sold 60 seconds late the expiry straddle misses t 2 by a hair (1.97);
row 49's live order book is the only way to settle it.
