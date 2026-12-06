Does NIFTY pin to the biggest open-interest strike on expiry day, and does that make money after cost? NO.

Selling the straddle at that strike at the expiry-day open loses about Rs 1,597 a month on the test capital at the risk-managed size of 1 lot; its worst losing run on record cost Rs 171,381 (17% of capital).

# Step 53 - does NIFTY pin to the biggest open-interest strike on expiry day?

Terms are explained in plain words where they first appear, and all of them are in GLOSSARY.md.

What was tested. On 399 weekly expiry days since February 2019 (the day a week's NIFTY options stop trading and are paid out in cash), the
strike holding the most open interest at the previous evening's close (open interest: option contracts still open) was set against where
NIFTY settled (its official closing value, which fixes the payout). Folklore says the index is pulled there, or to the 'max pain' strike,
where option buyers would collect the least.

What happened. It is not pulled there. The strike nearest the previous close, a guess that ignores open interest, was 194 points nearer the
settlement than the max-OI strike on the test half (2024 on), and 77 points nearer on the train half (2019-2023). Train is the older half;
test is the newer one, kept apart, and it decides. The registered gate is met only because its yardstick is loose: the naive guess beats it
by more.

The trade. A straddle is one call and one put at the same strike, sold together. Sold at the expiry-day open at the max-OI strike, it made
Rs -366 a lot a day after cost on test; row 48's at-the-money straddle (at the strike nearest the index) made Rs +1,737. The gap is -2.6
luck-wobbles (the t-stat: how many times bigger a result is than the amount chance alone moves it). The opening price may be unreachable,
but at the 09:16 close the max-OI straddle loses too.

## The rule, frozen in this file's header before the run

```
ROADMAP ROW 53, AS REGISTERED BEFORE ITS DATA WAS READ (printed in the report as written)
| 53 | EXPIRY-DAY PINNING TO THE BIGGEST OPEN-INTEREST STRIKE (the 'max pain' folklore; Ni, Pearson and Poteshman
2005; Golez and Jackwerth 2012) | on each weekly expiry day, take the strike with the most open interest at the
PREVIOUS day's close (end-of-day open interest on expiry day itself is look-ahead and is not used), and the max-pain
strike; measure how far the index settles from each, against a null drawn from the previous day's open-interest
distribution and against the nearest strike; tradeable arm: sell the straddle at the max-OI strike at the expiry-day
open against the at-the-money straddle, the row-48 trade | the daily option panel built by row 50, pre-expiry days
only; launched only after those days are on disk | TRAIN Feb 2019 to 2023, TEST 2024 on | The discount broker charges plus a
Rs 0.50 half-spread | on TEST the index settles closer to the max-OI strike than the null by more than 2
luck-wobbles, AND the max-OI straddle beats the at-the-money straddle after cost | not run | PROPOSED, waits for row
50's pre-expiry data |

THE RULE (expands row 53; written 2026-10-02 before any settlement was compared with any strike; printed as written)
    days       every NIFTY weekly expiry day in data/options/nifty_daily_panel.csv.gz: a date d on which the panel
               lists a NIFTY option expiring on d. The expiry dates are NSE's own (the panel's expiry column), so
               Thursdays to Aug 2025, Tuesdays from Sep 2025 and every holiday shift (2021-11-03, 2023-06-28,
               2025-10-20) come from the exchange, not from a calendar rule. Only the contract expiring on d, the
               nearest weekly. p = the NSE trading day before d (the dates of data/NIFTY 50_day.csv, then those of
               data/NIFTY 50_yahoo_daily.csv after 2026-05-19). On p the same contract is the nearest expiry on or
               after d, at most 3 calendar days after it (the June 2023 monthly was labelled 29-Jun on p and 28-Jun
               on d). Window 2019-02-14 to 2026-09-29.
    open       open interest (OI: the number of contracts still open) of that contract at p's close, at every
    interest   strike the panel holds for it (strikes within 8% of p's index close), calls and puts. Nothing from
               d's own OI is read. p's OI is in NSE's file the evening before d, so it is known before d's open.
    strikes    a "listed" strike has both a call and a put row on p. From p's OI alone:
               MAX-OI    the strike with the most call OI plus put OI (the graded strike);
               MAX CALL  the strike with the most call OI; MAX PUT  the most put OI (secondary views);
               MAX PAIN  the listed strike X that minimises what option holders would be paid if the index
                         settled at X: the sum over listed strikes K of call OI x max(X - K, 0) plus put OI x
                         max(K - X, 0);
               ties in any of these go to the strike nearest p's official close, then to the lower strike.
               NAIVE     the listed strike nearest p's official close (the same information as MAX-OI) and the
                         listed strike nearest d's official open (it also knows the overnight move); ties go lower.
    settlement S = d's official closing value of NIFTY (data/NIFTY 50_day.csv). The expiring options settle in cash
               at it, and NSE computes it as a weighted average over the last 30 minutes. After 2026-05-19, where
               that file ends, S = NSE's own settlement price of the expiring contract in the panel (UDiFF), which
               equals the official close on all 125 expiry days both hold. d's official open likewise comes from
               data/NIFTY 50_day.csv, then from data/NIFTY 50_yahoo_daily.csv, which equals the official open within
               0.01 points on all 1,796 days both hold. Distance to a strike K = |S - K|, in index points.
    THE NULL   (as registered: drawn from p's open-interest distribution) a strike drawn at random with probability
               proportional to p's OI at it: call plus put OI for MAX-OI, MAX PAIN and the naive strikes; call OI
               for MAX CALL; put OI for MAX PUT. Its expected distance on a day is N = the sum over K of w_K x
               |S - K|. Per day, gap = N - |S - K_x|: how many points closer the index settled to K_x than to the
               null's average strike. Luck-wobbles (the t-stat) = mean gap / (standard deviation of gap / square root
               of days). Check, not the grade: 20,000 made-up histories, each drawing one null strike per day; the
               share whose mean distance is at or below K_x's real mean distance.
    BENCHMARK  (as registered: against the nearest strike) per day, |S - K_naive| - |S - K_x|, positive when K_x
               was the closer: mean, luck-wobbles, and days closer, tied and farther; on all days, and on the days
               the two strikes differ. Reported, not graded. Each strike is also described by its mean and median
               distance and the share of days the index settled within 25 points of it (inside its 50-point slot).
    TRADE      on d, SELL one call and one put at MAX-OI at their traded daily OPEN (the day's first trade; both
               legs must have traded on d, contracts above 0 and open above 0, row 48's trap) and hold to settlement:
               profit = call open + put open - |S - K| per unit. AGAINST row 48's at-the-money straddle: K = the
               traded strike nearest d's official open (ties lower; dropped if more than 100 points from the listed
               strike nearest the open), same entry and payoff. A day enters the comparison only if both straddles
               are priced; dropped days are counted. Days on which the two strikes coincide are counted (the two
               trades are then the same trade).
    lot        65 units on every date (the lot since January 2026); rows 48 and 57 used 75, so multiply theirs by
               65/75 to compare.
    cost       costs.option_round_trip(premium x 65, payoff x 65, legs=2) at the discount broker, PLUS a Rs 0.50 half-spread
               per unit per leg on entry only (settlement is in cash, so there is no exit trade): Rs 65 a day.
    split      TRAIN 2019-02-14 to 2023-12-31, TEST 2024-01-01 to 2026-09-29. TEST decides.
    PASS       GATE 1: on TEST, the mean gap for MAX-OI is above zero with luck-wobbles above 2. GATE 2: on TEST, the
               max-OI straddle's mean profit per day after cost minus the at-the-money straddle's, over the same
               days, is above zero; its luck-wobbles are reported beside it. Row 53 passes only if both hold.
    sizing     the test capital; margin 13.0% of contract value (row 50's SPAN figure, Rs 1,97,612 for a lot of 65 on
               18 Sep 2026), contract value = TEST's average index open on expiry days x 65; risk-managed = the most
               lots whose worst losing run over the whole record stays at or under 20% of capital; all-in = the most
               lots the margin allows; rupees a month = TEST's total over its 33 calendar months x lots. For the
               max-OI straddle (the arm) and the at-the-money straddle beside it.
    SENSITIVITY, not graded (the one addition): row 57 found the expiry-day first trade 14-15% above the price a
               minute later, a price a real order may not reach. So both straddles are also priced at the CLOSE of the
               09:16 one-minute bar (data/options/kaggle_ayushsacri through option_chain_loader.load_chain), on the
               expiry days of 2020-01 to 2024-10, same strikes, payoff and cost. A day counts only if all four legs
               traded in that bar. Shown for 2020-2023 and for 2024 (January to October, the test part) apart.
    checks     (1) row 48 tie-out: the at-the-money straddle on row 48's own 378 days at its lot of 75 must give
               row 48's per-day figures (TEST Rs +2,076 at t 2.79, TRAIN Rs +816 at t 2.38); cost is linear in the
               lot, so at 65 units every figure is 65/75 of it and the t-stats are unchanged. (2) Kaggle alignment:
               on the sensitivity days, the 09:15 bar's open of each leg must equal the panel's daily open.

KNOWN LIMITS, stated up front
    The panel keeps only strikes within 8% of each day's index close, so OI further out (old, deep in-the-money
    strikes) is not seen. It can shift MAX PAIN only through a nearly straight-line term, and MAX-OI only if such a
    strike held the most OI. A daily open is one first trade, not a quote; on expiry mornings it sits well above the
    price a minute later (rows 48 and 57), hence the 09:16 sensitivity, which is itself a minute's last trade, not a
    fill. No bid-ask is recorded, so the Rs 0.50 half-spread is an assumption. The OI null treats the strike as a
    random draw from wherever contracts are open, so a strike near the money can beat it with no pinning at all; the
    naive strikes are scored against the same null to show how much of any win that explains.
    costs.option_round_trip charges exchange fees on the settlement leg, which is not a trade (a few rupees).
```

The registered row printed above matches the roadmap's row 53 word for word.

Changed after the first run, before this report; neither change touches the test half or the grade. (1) On 5 train days (2020-03-12,
2020-03-19, 2020-04-01, 2020-04-30, 2022-02-24) the max-OI strike was first dropped as 'not traded'. It did trade: after a crash it lay
outside the panel's 8% band on expiry day, so its opening prices come from row 48's file of the same NSE records,
data/options/nifty_expiry_day_chains.csv, which holds every strike.

(2) The block's sensitivity line credits row 57 with a 14-15% first-print premium. In the files, 14-15% is rows 48 and 50's figure from one
year of minute prices; row 57's five-year figure is 7.5% at 60 seconds.

## The data, and which expiry days it covers

Source: NSE's daily F&O records for NIFTY options (data/options/nifty_daily_panel.csv.gz, which row 50 built from NSE's bhavcopy, its
official end-of-day file): open interest, traded prices and NSE's settlement price for every strike within 8% of the index. Index:
data/NIFTY 50_day.csv, NSE's official open and close.

One row is one outcome for an expiry day: measured, traded, or dropped and why.

- outcome: what happened to the expiry day
- train half: how many expiry days had that outcome, Feb 2019 to 2023
- test half: the same, January 2024 to September 2026
- all: both halves together

| outcome                                                            |   train half |   test half |   all |
|:-------------------------------------------------------------------|-------------:|------------:|------:|
| expiry days in the panel, 2019-02-14 to 2026-09-29                 |          255 |         144 |   399 |
| measured: previous-day open interest and settlement found          |          255 |         144 |   399 |
| traded: both straddles priced at real opening trades               |          255 |         144 |   399 |
| of which the max-OI strike was the at-the-money strike (one trade) |           37 |          16 |    53 |

What this table says: 399 of 399 expiry days are measured and 399 carry real opening trades for both straddles. On 53 of those days (13%)
the max-OI strike was the very strike row 48 sells, so the two trades were one trade.

The settlement is NSE's official closing value of NIFTY on the expiry day: the expiring options settle in cash at it, and NSE computes it as
a weighted average over the last 30 minutes. After 2026-05-19, where the official file ends, it is NSE's own settlement price from the panel
(19 expiry days); on the 125 days both hold, that price equals the official close on 125.

Yahoo's daily copy, used only for the expiry-day open after 2026-05-19, matches NSE's official open within 0.01 points on all 1,796 days
both hold.

## Where the biggest open interest sits

One row is one way of picking a strike from the previous evening's records, over all 399 expiry days.

- strike picked by: the rule that names the strike
- distance from the previous close, median, points: how far the strike sat from the index's previous official close on the middle day (the median), in index points
- days it was the strike nearest the previous close: how often it named the same strike as the naive guess
- days it was the at-the-money strike sold: how often it was the strike row 48 sells at the open
- days it was a round 500-point strike: how often it was a strike such as 24,000 or 24,500

| strike picked by                             |   distance from the previous close, median, points | days it was the strike nearest the previous close   | days it was the at-the-money strike sold   | days it was a round 500-point strike   |
|:---------------------------------------------|---------------------------------------------------:|:----------------------------------------------------|:-------------------------------------------|:---------------------------------------|
| most open interest, calls plus puts (graded) |                                                 98 | 70 of 399 (18%)                                     | 53 of 399 (13%)                            | 215 of 399 (54%)                       |
| most call open interest                      |                                                210 | 13 of 399 (3%)                                      | 25 of 399 (6%)                             | 259 of 399 (65%)                       |
| most put open interest                       |                                                199 | 13 of 399 (3%)                                      | 17 of 399 (4%)                             | 275 of 399 (69%)                       |
| max pain                                     |                                                 39 | 135 of 399 (34%)                                    | 73 of 399 (18%)                            | 57 of 399 (14%)                        |
| nearest the previous close (naive)           |                                                 13 | 399 of 399 (100%)                                   | 111 of 399 (28%)                           | 29 of 399 (7%)                         |

What this table says: the max-OI strike sat a median 98 points from the previous close and was the naive strike on only 70 of 399 days
(18%), so the folklore and the naive guess usually name different strikes and can be told apart.

Worth noticing: 54% of max-OI strikes are round 500-point numbers, against 7% of naive strikes, and on 365 of 399 days (91%) the bigger side
of the max-OI pile was out of the money (calls above the index, puts below it): a wall of cheap options, not the strike where the index
stands.

## 1. Does the index settle nearer these strikes than chance allows? (the registered null)

The null (what chance alone would give, as registered): a strike drawn at random from the previous evening's open interest, a strike holding
twice the contracts being twice as likely. Its distance from the settlement is averaged over that draw. The gap is the null's distance minus
the strike's own: positive means the index settled nearer the strike.

One row is one way of picking a strike, scored on the test half, with the train half's two key numbers beside it; the last row is the null
itself.

- strike picked by: the rule that names the strike
- test: average distance, points: how far the settlement landed from the strike, averaged over the test days, in index points
- test: median distance, points: the same on the middle day
- test: days within 25 points: days the index settled inside the strike's own 50-point slot; for the null, the average chance that its random strike did
- test: nearer than the null by, points: the null's distance minus the strike's, averaged over days; positive means nearer than chance
- test: luck-wobbles: that gap's t-stat; above 2 is rarely luck
- train: nearer than the null by, points: the same gap on the train half
- train: luck-wobbles: its t-stat

| strike picked by                                          |   test: average distance, points | test: median distance, points   | test: days within 25 points   | test: nearer than the null by, points   | test: luck-wobbles   | train: nearer than the null by, points   | train: luck-wobbles   |
|:----------------------------------------------------------|---------------------------------:|:--------------------------------|:------------------------------|:----------------------------------------|:---------------------|:-----------------------------------------|:----------------------|
| most open interest, calls plus puts (graded)              |                              338 | 217                             | 11 of 144 (8%)                | +275.8                                  | 11.84                | +187.1                                   | 17.48                 |
| most call open interest                                   |                              468 | 389                             | 7 of 144 (5%)                 | +137.3                                  | 6.48                 | +113.5                                   | 13.26                 |
| most put open interest                                    |                              446 | 349                             | 4 of 144 (3%)                 | +159.5                                  | 6.21                 | +105.2                                   | 8.29                  |
| max pain                                                  |                              161 | 133                             | 15 of 144 (10%)               | +452.7                                  | 49.05                | +248.8                                   | 45.66                 |
| nearest the previous close (naive)                        |                              144 | 115                             | 16 of 144 (11%)               | +469.4                                  | 50.78                | +264.3                                   | 44.71                 |
| nearest the expiry-day open (naive)                       |                              124 | 98                              | 23 of 144 (16%)               | +489.8                                  | 46.42                | +283.0                                   | 46.04                 |
| the null: a strike drawn at random from the open interest |                              614 | -                               | 3% chance a day               | -                                       | -                    | -                                        | -                     |

What this table says: every strike beats the null, and the two naive strikes beat it most (50.8 luck-wobbles on test for the previous-close
strike, against 11.8 for the max-OI strike), so passing it shows that the index settles near the money, not near the open interest.

Worth noticing: the null's strike lands within 25 points of the settlement only about 3% of the time, because open interest is spread over
strikes up to 8% away; any strike near the money clears that bar.

A check on the same null by simulation: in 20,000 made-up test histories, each drawing one strike a day from that day's open interest, 0
came as near the settlement as the max-OI strike did (an average of 338 points against the null's 614); on train, 0 of 20,000.

## 2. The fairer test: against the strike nearest the previous close or the expiry-day open

The naive strike knows where the index stood and nothing about open interest; pinning would show as the open-interest strike finishing
nearer the settlement than it. One row is one open-interest strike in one half.

- strike, half: the strike rule and the half of the record
- days it was a different strike: days it named another strike than the one nearest the previous close
- nearer than the previous-close strike by, points: the naive strike's distance from the settlement minus this strike's, averaged over all days (zero when they coincide); minus means this one was farther
- luck-wobbles, previous-close strike: that average's t-stat
- nearer than the expiry-day-open strike by, points: the same against the strike nearest the expiry-day open, which also knows the overnight move
- luck-wobbles, expiry-day-open strike: its t-stat
- days nearer / level / farther: days this strike finished nearer than, level with, and farther than the previous-close strike

| strike, half                               | days it was a different strike   |   nearer than the previous-close strike by, points |   luck-wobbles, previous-close strike |   nearer than the expiry-day-open strike by, points |   luck-wobbles, expiry-day-open strike | days nearer / level / farther   |
|:-------------------------------------------|:---------------------------------|---------------------------------------------------:|--------------------------------------:|----------------------------------------------------:|---------------------------------------:|:--------------------------------|
| most open interest, calls plus puts, test  | 121 of 144 (84%)                 |                                             -193.5 |                                 -7.23 |                                              -214   |                                  -7.49 | 28 / 23 / 93                    |
| most call open interest, test              | 142 of 144 (99%)                 |                                             -323.8 |                                -11.41 |                                              -344.3 |                                 -11.66 | 23 / 2 / 119                    |
| most put open interest, test               | 138 of 144 (96%)                 |                                             -301.3 |                                 -8.94 |                                              -321.8 |                                  -9.24 | 31 / 6 / 107                    |
| max pain, test                             | 92 of 144 (64%)                  |                                              -16.7 |                                 -3.2  |                                               -37.2 |                                  -4.24 | 32 / 52 / 60                    |
| most open interest, calls plus puts, train | 208 of 255 (82%)                 |                                              -77.2 |                                 -6.96 |                                               -96   |                                  -7.65 | 63 / 47 / 145                   |
| most call open interest, train             | 244 of 255 (96%)                 |                                             -129.4 |                                -10.28 |                                              -148.1 |                                 -11.32 | 58 / 11 / 186                   |
| most put open interest, train              | 248 of 255 (97%)                 |                                             -170.1 |                                -10.39 |                                              -188.8 |                                 -11.28 | 58 / 7 / 190                    |
| max pain, train                            | 172 of 255 (67%)                 |                                              -15.5 |                                 -4.68 |                                               -34.2 |                                  -5.89 | 59 / 83 / 113                   |

What this table says: in both halves every open-interest strike finished farther from the settlement than the plain strike nearest the
previous close; the max-OI strike by 194 points a day on test (t -7.23) and 77 on train (t -6.96), and by 230 on the 121 test days the two
strikes differed.

Worth noticing: max pain is the nearest of the four, a median 39 points from the previous close and the naive strike itself on 135 of 399
days. It still finished 17 points farther than the naive strike on test (t -3.20) and 15 points farther on train (t -4.68).

## 3. The trade: the straddle at the max-OI strike against the at-the-money straddle, sold at the open

Each straddle is sold at its two legs' first trades of the expiry day and held to settlement, one lot of 65, after the discount broker's charges
(costs.py) and a half-spread of Rs 0.50 a unit on each leg's sale (half the gap between the best buying and selling quotes; Rs 65 a day):
row 62 measured every later minute, but no quote covers the 09:15 one, so costs.py keeps a cautious figure there. Settlement is in cash, so
there is no exit trade. The at-the-money straddle is row 48's trade.

One row is one trade in one half; the third row of each half is the max-OI straddle's profit minus the at-the-money straddle's, day by day.
Every rupee figure is for one lot.

- trade, half: which straddle, or the difference between them, and which half
- expiry days: how many days it was sold
- days that made money: days with a profit after cost; for the difference, days the max-OI straddle did better, and days the two were one trade
- premium collected per day, Rs: the call's and the put's opening prices times 65, averaged
- profit per expiry day, Rs: the average after the discount broker's charges and the spread
- luck-wobbles: its t-stat
- total, Rs: all the days added up
- worst single day, Rs: the biggest one-day loss
- worst losing run, Rs: the drawdown: the largest fall of the running total from a high point to a later low

| trade, half                      |   expiry days | days that made money    | premium collected per day, Rs   |   profit per expiry day, Rs |   luck-wobbles |   total, Rs |   worst single day, Rs |   worst losing run, Rs |
|:---------------------------------|--------------:|:------------------------|:--------------------------------|----------------------------:|---------------:|------------:|-----------------------:|-----------------------:|
| max-OI straddle, test            |           144 | 77 of 144 (53%)         | 21,721                          |                        -366 |          -0.5  |     -52,689 |                -26,966 |               -171,381 |
| at-the-money straddle, test      |           144 | 99 of 144 (69%)         | 9,883                           |                      +1,737 |           2.91 |    +250,109 |                -21,830 |                -30,594 |
| max-OI minus at-the-money, test  |           144 | 42 better, 16 one trade | -                               |                      -2,103 |          -2.62 |    -302,798 |                -29,351 |               -343,410 |
| max-OI straddle, train           |           255 | 145 of 255 (57%)        | 12,177                          |                         -12 |          -0.03 |      -2,937 |                -26,635 |               -147,272 |
| at-the-money straddle, train     |           255 | 163 of 255 (64%)        | 6,649                           |                        +711 |           2.41 |    +181,326 |                -22,094 |                -33,728 |
| max-OI minus at-the-money, train |           255 | 85 better, 37 one trade | -                               |                        -723 |          -1.64 |    -184,263 |                -22,527 |               -281,102 |

What this table says: on test the max-OI straddle made Rs -366 a day (t -0.50) and the at-the-money straddle Rs +1,737 (t 2.91), a
difference of Rs -2,103 a day at -2.62 luck-wobbles; on train the difference is Rs -723 (t -1.64).

Worth noticing: the max-OI straddle collects about 2.2 times the premium, because its strike usually sits off the money and one leg is
already in the money; it then pays out more than that extra. On the 128 test days the strikes differed it did Rs -2,366 a day versus the at-
the-money straddle (t -2.62).

Break-even spread: the max-OI straddle loses on test even with no spread at all (it would need Rs 2.31 a unit per leg paid to it), while the
at-the-money straddle breaks even at a half-spread of Rs 13.86.

Row 48 tie-out: on row 48's own 124 test and 254 train days at its lot of 75, this file's at-the-money straddle makes Rs +2,076 (t 2.79) and
Rs +816 (t 2.38) a day, against row 48's Rs +2,076 (t 2.79) and Rs +816 (t 2.38): the same to the rupee.

A limit: when the max-OI strike sits a few hundred points off the money, one of its legs is deep in the money and its opening print can be
thin, so the Rs 0.50 half-spread may be generous to the max-OI straddle there.

## 4. Sensitivity, not graded: the same trades sold at the 09:16 close

The expiry-day first trade sits well above the price a minute later: about 14% on one year of minute prices (rows 48 and 50) and 7.5% on
five years (row 57), and a real order may not reach it. So both straddles are also priced at the close of the 09:16 one-minute bar (the last
trade before 09:17), from the Kaggle one-minute chains, January 2020 to October 2024.

The graded open-price version may be unreachable. One row is one trade in one part of that window, per lot.

- trade, window: which straddle, or the difference, and which years
- expiry days: days on which all four legs traded in the 09:16 bar
- profit per day at 09:16, Rs: sold at the close of the 09:16 bar and held to settlement, after cost (that minute's measured half-spread, Rs 0.125 a unit a leg)
- luck-wobbles at 09:16: its t-stat
- same days at the open, Rs: the same days sold at the first trade, as graded
- luck-wobbles at the open: its t-stat
- premium at 09:16 below the open, %: how much cheaper the straddle was at 09:16 than at its first trade

| trade, window                                   |   expiry days |   profit per day at 09:16, Rs |   luck-wobbles at 09:16 |   same days at the open, Rs |   luck-wobbles at the open | premium at 09:16 below the open, %   |
|:------------------------------------------------|--------------:|------------------------------:|------------------------:|----------------------------:|---------------------------:|:-------------------------------------|
| max-OI straddle, 2024 (Jan-Oct, test)           |            44 |                        -1,382 |                   -1.09 |                        -934 |                      -0.67 | 2.1                                  |
| at-the-money straddle, 2024 (Jan-Oct, test)     |            44 |                          +974 |                    0.97 |                      +1,694 |                       1.61 | 8.0                                  |
| max-OI minus at-the-money, 2024 (Jan-Oct, test) |            44 |                        -2,356 |                   -1.88 |                      -2,627 |                      -2.02 | -                                    |
| max-OI straddle, 2020-2023 (train)              |           205 |                          +173 |                    0.38 |                        +205 |                       0.45 | 0.6                                  |
| at-the-money straddle, 2020-2023 (train)        |           205 |                          +413 |                    1.29 |                        +984 |                       3    | 8.8                                  |
| max-OI minus at-the-money, 2020-2023 (train)    |           205 |                          -240 |                   -0.47 |                        -778 |                      -1.53 | -                                    |

What this table says: sold at the 09:16 close on the 44 test-part days, the max-OI straddle made Rs -1,382 a day (t -1.09) and stayed Rs
2,356 a day behind the at-the-money straddle (t -1.88); 44 days is a small sample, but nothing here rescues the max-OI trade.

Worth noticing: the max-OI straddle's opening premium was only 2.1% above its 09:16 price, against 8.0% for the at-the-money straddle: the
rich first print sits mainly in the at-the-money options.

Days dropped from this check: 4 (2020-03-12, no 09:16 trade in at-the-money PE 10050; 2020-04-30, no 09:16 trade in at-the-money CE 9750;
2020-12-24, no 09:16 trade in at-the-money CE 13650; 2021-03-18, no 09:16 trade in at-the-money PE 14850). Alignment: the 09:15 bar's open
equals the panel's daily open within Rs 0.05 on 985 of 985 legs.

## What the papers say (web sources, abstracts only, unverified)

Ni, Pearson and Poteshman (Journal of Financial Economics 2005, 78(1), 49-87): on US option expiration dates the closing prices of stocks
with listed options cluster at strike prices, moving their returns by at least 16.5 basis points (0.165%) on average; they credit market
makers' hedge rebalancing and manipulation by firms' proprietary traders. Only the abstract was read, so this is UNVERIFIED.

Source: Web - https://scholars.hkbu.edu.hk/en/publications/stock-price-clustering-on-option-expiration-dates-3/ (abstract)

Golez and Jackwerth (Journal of Financial Economics 2012, 106(3), 566-585): S&P 500 futures finish near the closest strike more often on
days options on them expire than on other days, through market makers adjusting their hedges (the futures they hold against their options)
and individuals reselling in-the-money options; stronger in recent years. Abstract only: UNVERIFIED.

Source: Web - https://ideas.repec.org/p/knz/dpteco/1012.html (abstract)

Source: Web - https://econpapers.repec.org/article/eeejfinec/v_3a106_3ay_3a2012_3ai_3a3_3ap_3a566-585.htm (citation)

Both describe a pull toward strikes in general, the closest one in Golez and Jackwerth. Neither abstract singles out the strike with the
most open interest, which is the folklore this row grades, and this file does not test the nearest-strike version.

## What this is worth on the test capital

One row is a position size for one straddle. Margin (the deposit the broker blocks) is 13.0% of the contract value, the exchange figure row
50 found for a short at-the-money straddle (Rs 1,97,612 a lot of 65 on 18 Sep 2026), about Rs 203,453 a lot at test-period index levels.
Risk-managed is the most lots whose worst losing run since 2019 stays at or under 20% of capital; all-in is the most lots the margin allows.

- size: which straddle and which of the two sizes
- lots: how many lots of 65
- margin needed, Rs: the deposit at 13.0% of the contract value
- profit per month, Rs: the test half's total over its 33 months, at this size
- worst single day, Rs: the biggest one-day loss on the whole record, at this size
- worst single day, % of capital: the same as a share of the test capital
- worst losing run, Rs: the deepest drawdown on the whole record, at this size
- worst losing run, % of capital: the same as a share of the test capital

| size                                |   lots |   margin needed, Rs |   profit per month, Rs |   worst single day, Rs |   worst single day, % of capital |   worst losing run, Rs |   worst losing run, % of capital |
|:------------------------------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|-----------------------:|---------------------------------:|
| max-OI straddle, risk-managed       |      1 |             203,453 |                 -1,597 |                -26,966 |                              2.7 |               -171,381 |                               17 |
| max-OI straddle, all-in             |      4 |             813,813 |                 -6,387 |               -107,866 |                             10.8 |               -685,525 |                               69 |
| at-the-money straddle, risk-managed |      4 |             813,813 |                +30,316 |                -88,378 |                              8.8 |               -134,913 |                               13 |
| at-the-money straddle, all-in       |      4 |             813,813 |                +30,316 |                -88,378 |                              8.8 |               -134,913 |                               13 |

What this table says: at 1 lot the max-OI straddle loses about Rs 1,597 a month on test and its worst run on record is Rs 171,381 (17% of
capital); the at-the-money straddle at 4 lots earns Rs +30,316, on the opening print.

Worth noticing: row 50's report adds that on expiry day itself the exchange charges an extra 2% of contract value per short leg, so the
broker would block more than this table assumes on the very day the trade is placed.

## Verdict

Gate 1 asked whether, on the test half, the index settled nearer the max-OI strike than a strike drawn from the previous evening's open
interest, by more than 2 luck-wobbles. It settled 276 points nearer on average across 144 days, 11.8 luck-wobbles, so it passes (train
17.5).

Gate 2 asked whether the max-OI straddle made more after cost than the at-the-money straddle on the test half. It made Rs -366 a day against
Rs +1,737, a difference of Rs -2,103 at -2.62 luck-wobbles, so it fails.

FAIL. Row 53 needs both gates. Gate 1's pass is no evidence of pinning: the strike nearest the previous close, chosen without any open
interest, beats the same null by 50.8 luck-wobbles, and against that strike the max-OI strike finishes farther away at -7.2.

What no table here prices: the real bid-ask at 09:15 on an expiry morning, and the tail. A short straddle's loss has no ceiling, and one
violent afternoon can undo months of small gains.

## The three things to take away

1. No pinning to the biggest open interest. On expiry day NIFTY settled farther from the max-OI strike than from the plain strike nearest
the previous close, by 194 points a day on test (t -7.2) and 77 on train (t -7.0). The registered gate passes only because its yardstick, a
strike drawn from the open interest, is loose.

2. The trade loses. Sold at the open, the max-OI straddle made Rs -366 a lot a day on test while the at-the-money straddle made Rs +1,737;
at the 09:16 close it made Rs -1,382 on 44 test-part days. Selling at the money stays the better of the two, and its own profit still rests
on the opening print (rows 48 and 57).

3. Max pain is folklore on NIFTY too. It sits close to the money, so it often looks right, but the index settled 17 points a day farther
from it than from the naive strike on test (t -3.2) and 15 on train (t -4.7).
