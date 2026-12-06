What does it really cost to buy an at-the-money NIFTY option for an hour, after the gamma pays some of it back? About Rs 24 a lot on an
ordinary day and Rs 96 on expiry day, or Rs 62 and Rs 116 once the discount broker's charges and the bid-ask spread row 62 measured are paid each way.

Does any of the three re-scored buyer tests now make money on real prices? NO. After cost, file 33's first candle lost Rs 285 a trade (t
-1.65), file 16's bought put lost Rs 100 (t -0.94) and file 46's matched days lost Rs 890 (t -2.10), all indicative on one year.

# Step 52 - what an at-the-money NIFTY option really costs a buyer, on real prices

What was measured. An at-the-money option has the strike nearest the index; its delta, the rupees it moves per rupee of index move, is about
0.5. Its theta is what it loses each minute the index stands still, its gamma what it wins back when the index moves far either way. A
straddle, a call and a put at one strike, has almost no delta, so its change while held is theta net of gamma, taken here by days to expiry
(trading days left before the weekly expiry; 0 is expiry day, every other day is ordinary).

What happened. On 240 days of real one-minute prices the average at-the-money option held an hour lost Rs 24 a lot on an ordinary day and Rs
96 on expiry day, index move taken out. The dearest minute is the first: the straddle at the first print, the day's first trade at 09:15,
stood 5.5% above its price a minute later on ordinary days and 15.2% on expiry days. No buyer test clears its gate; the best t-stat (the
average over its luck-wobble; above 2 is rarely luck) is -0.94.

Two corrections. An at-the-money option held 10:16 to 15:15 was said to lose about Rs 1,300 a lot to decay; on real prices it lost Rs 11 on
an ordinary day (Rs 54 by the straddle, wobble Rs 95) and Rs 627 on expiry day, as the buyer's gamma paid most of it back. Direction ideas
were graded at the futures round trip, Rs 1,060 a lot, yet two option lots with the same exposure cost Rs 125 for an hour on an ordinary day
and Rs 231 on expiry day, all costs included.

## The rule, frozen in this file's header before the run

```
ROADMAP ROW 52, AS REGISTERED 2026-10-01 BEFORE ITS DATA WAS READ (printed in the report as written)
| 52 | WHAT INTRADAY OPTIONS REALLY COST A BUYER, and the buyer tests the formula penalised (2026-10-01; corrects
the earlier claim that holding an option from 10:16 to 15:15 costs about Rs 1,300 in decay) | on 242 days of real
one-minute option prices, measure the net cost of holding a long at-the-money straddle for 5, 15, 30, 60, 120
minutes and to 15:15 from each time of day, by days to expiry, which is what a buyer pays for time after the gamma
he owns pays some of it back; measure how rich the 09:15 first print is against 09:16, 09:20 and 09:30 on ordinary
days and on expiry days; then re-run on real prices file 33's first-candle rule, file 16's 'short the first 15
minutes' as a bought put at 09:16 and as a sold call at 09:15 and at 09:16, and file 46's chart-matching signal on
the days inside the window | the 242-day one-minute option workbook; it holds only the 09:15 at-the-money strike
each day, so any later entry trades an option that has drifted in or out of the money, stated in every table | the
window only; 242 days is short, so re-scores are indicative | The discount broker charges from costs.py plus a stated
half-spread | measurement row; each re-score re-reads its own original gate on real prices, labelled indicative |
not run | PROPOSED |

THE MEASUREMENTS (expands row 52; this block is printed in the report as written)
    data       data/options/nifty_1y_1min.xlsx, file 43's workbook: real one-minute call and put bars at ONE strike a
               day, the 09:15 at-the-money strike, on the nearest weekly expiry, and the index on its Spot_1min sheet,
               same minutes. Days, strike and days to expiry are file 43's own (build_days, loaded read-only through
               importlib): 240 days, strike = the 09:15 index close rounded to 50, days to expiry counted in trading
               days on file 43's calendar (0 = the expiry day itself).
    clock      "the HH:MM close" is the close of the one-minute bar stamped HH:MM, which prints one minute later (file
               43's convention: entry at the 10:16 close, exit at the 15:15 close). "The first print" is the 09:15
               bar's OPEN, the day's first trade (file 48: NSE's official open equals it on 46 of 46 expiry days). A
               hold of h minutes runs from the entry bar's close to the close of the bar h minutes later. Nothing is
               held past the 15:15 close.
    A          LONG straddle, one lot of 75 calls plus one lot of 75 puts at the day's strike, bought at the close of
               every bar from 09:16 to 14:45 and held 5, 15, 30, 60 or 120 minutes (only when the exit is at or before
               15:15) or to the 15:15 close. Reported: the average change in value per lot, by days to expiry (0, 1,
               2, 3, 4 or more) and, for the one-hour hold, by the time of day of the purchase (09:16-09:59,
               10:00-11:29, 11:30-12:59, 13:00-14:15). Each day's entries are averaged first; every luck-wobble and
               t-stat is taken across DAYS, never across the overlapping entries of one day.
               ONE OPTION ALONE: the same holds for the call and for the put with the part explained by the index
               move taken out: change - delta at entry x index change. The delta comes from the real prices: the
               slope of the leg's one-minute change on the index's one-minute change over the 30 minutes up to and
               including the entry bar (at least 10; before 09:25 it is set to +0.5 and -0.5, since the strike is at
               the money at 09:15 by construction). Both legs are then scaled so that the call delta minus the put
               delta is exactly 1, which put-call parity requires; one-minute index closes lag the options, which
               pulls every raw slope toward zero. THE ANSWER per option is the average of the call and the put.
    B          the straddle at the first print (call open + put open of the 09:15 bar) against the 09:15, 09:16,
               09:20 and 09:30 closes: the fall in rupees per lot, the fall as a percent of the first print (average
               fall over average first print, file 48's definition), and the days it fell, ordinary and expiry apart.
    C1         file 33's first-candle rule: its own signals() run unchanged on the workbook's index minutes, traded
               on REAL option prices. Entry at the entry bar's close; stop at the close of the first bar whose index
               low (call) or high (put) reaches the candle's 50% level; target +20% of the entry premium checked at
               each minute close and filled at exactly +20%; time stop 30 minutes; stop beats target on the same bar.
               Only the strike differs: file 33 rounds the index at entry to 50, the workbook has the 09:15 strike;
               the days they differ are counted. File 33 skipped days without a VIX print only because it priced by
               formula; VIX plays no part here.
               GATE (row 33): win rate above the break-even rate the stop and target imply in premium terms, AND mean
               profit after cost > 0 with t > 2. The window sits inside file 33's 2020-26 half. Indicative.
    C2         file 16's best signal, short the 09:15 fifteen-minute bar, every day, three ways: (a) BUY the put at
               the 09:16 close, sell at the 09:30 close; (b) SELL the call at the first print, buy back at the 09:30
               close; (c) SELL the call at the 09:16 close, buy back at the 09:30 close. File 16's own bar ended at
               09:30:00, the 09:29 close; that version is reported in a sentence. (b) needs a fill at the first
               print, row 49's unanswered question.
               GATE (row 16): the average trade makes money after cost (its registry line: mean gross above the round
               trip); the t-stat is shown beside it. File 16 chose this signal on its pre-2024 TRAIN, so the window is
               out of sample. Indicative.
    C3         file 46's chart-matching signal: its own build(), neighbour_order() and trade_rs() run unchanged. At
               10:15 the 25 most similar EARLIER days (25 was file 46's TRAIN choice) on file 46's features,
               standardised on its 2015-2019 TRAIN; a trade only where file 46 would have traded (forecast larger
               than that day's futures round trip). Expressed by BUYING the call (forecast up) or the put (down) at
               the 10:16 close and selling at the 15:15 close. History: data/NIFTY 50_minute.csv to 2026-05-14, then
               the workbook's index, because that file stops part-way through 2026-05-15.
               GATE (row 46): mean profit after cost > 0 with t > 2, AND the most similar days beat 25 RANDOM earlier
               days by more than 2 luck-wobbles (file 46's control, re-run on the option trade: --reps 200,
               --seed 7). Indicative.
    D          one hour of the same directional exposure: one NIFTY futures lot against at-the-money options of the
               same delta (two lots, since by parity the average call and put delta is 0.5), on ordinary days and on
               expiry day, for one hour and for 10:16 to 15:15. Futures: costs.futures_round_trip at the window's
               average index at 10:16. Options: The discount broker charges, plus the spread, plus the time cost from A (the
               average option, index move taken out).
    cost       the discount broker, from costs.py. A SOLD leg: costs.option_round_trip(sale, purchase), as the function is
               written. A BOUGHT leg: costs.option_round_trip(sale at exit, purchase at entry), the same function with
               the sale first, so the 0.15% STT falls on the closing sale and stamp duty on the opening purchase,
               which is exactly a buyer's bill. PLUS an ASSUMED half-spread of Rs 0.50 per unit per leg per side, Rs 75
               a lot for one leg in and out. Futures: costs.futures_round_trip, no spread added. All results are
               after cost; the time cost in A is a change in the option's value, not a trade.

KNOWN LIMITS, stated up front
    The workbook holds one strike a day, the 09:15 at-the-money one, so any later entry trades an option that has
    drifted in or out of the money, with a different delta; that is right for "what this contract did" and wrong for
    "buy the at-the-money option at 13:00". A one-minute close is a last trade, not a fill; the workbook holds no
    bid-ask, so the Rs 0.50 is an assumption. One year, 240 days and 53 expiry days: every re-score is indicative.
    The delta is estimated, and a static delta at entry leaves the gamma in the residual by design.
```

## The data

Source: data/options/nifty_1y_1min.xlsx, 18,263,114 bytes, sha256 0598e0d5555be999..., file 43's workbook of real one-minute option and
index bars. 240 days are used, file 43's own: 53 expiry days and 187 ordinary days; dropped are 2025-09-25 (the put is missing) and
2025-10-21 (the Muhurat evening session).

No option or index minute is missing on those days (0 option and 0 index gaps). The strike is fixed at 09:15; the index sat a median 49
points from it at 10:16, 65 at 13:00 and 91 at 15:15.

The workbook's index and data/NIFTY 50_minute.csv agree to the paisa on 97.9% of 79,056 shared minute closes over 212 days and within a
point on 99.4% (largest gap 15.45 points). Sections A to C2 use the workbook's index, the feed its options came with; C3 uses file 46's own
history, that csv, to 2026-05-14 and the workbook's index after.

## A. The buyer's net cost of time

One row is the days that sat a given number of trading days before their weekly expiry; each cell is the average change in value of a long
straddle (one lot of calls plus one of puts) bought at every minute from 09:16 to 14:45 and held that long, in rupees; every price is at the
day's 09:15 strike, which later in the day sits in or out of the money (a median 65 points from the index by 13:00).

| days to expiry                | days   | 5 minutes   | 15 minutes   | 30 minutes   | one hour   | two hours   | to the 15:15 close   | one hour, luck-wobble   |
|:------------------------------|:-------|:------------|:-------------|:-------------|:-----------|:------------|:---------------------|:------------------------|
| expiry day                    | 53     | -33         | -93          | -174         | -356       | -592        | -809                 | 138                     |
| 1 trading day before          | 52     | -5          | -17          | -29          | -66        | -114        | +285                 | 68                      |
| 2 trading days before         | 51     | -2          | -4           | -10          | -37        | -61         | -42                  | 69                      |
| 3 trading days before         | 48     | -6          | -14          | -23          | -61        | -109        | -31                  | 78                      |
| 4 or more trading days before | 36     | +4          | +12          | +12          | +6         | -49         | +86                  | 82                      |
| every ordinary day together   | 187    | -3          | -7           | -14          | -43        | -85         | +76                  | 37                      |

What this table says: held an hour, the straddle lost Rs 43 a lot on an ordinary day and Rs 356 on expiry day, with luck-wobbles (how far an
average would move if the year re-ran with other luck) of Rs 37 and Rs 138.

The last hold column mixes holds of half an hour to six hours; its luck-wobble is Rs 152 on ordinary days and Rs 662 on expiry days, so its
sign on ordinary days means nothing.

One row is the time of day the straddle was bought; each cell is its average change in value over the next hour, in rupees a lot, on
ordinary days and on expiry days; every price is at the day's 09:15 strike, which later in the day sits in or out of the money (a median 65
points from the index by 13:00).

| bought at      | ordinary days, Rs a lot   | ordinary days, luck-wobble   | expiry days, Rs a lot   | expiry days, luck-wobble   |
|:---------------|:--------------------------|:-----------------------------|:------------------------|:---------------------------|
| 09:16 to 09:59 | -91                       | 88                           | -497                    | 215                        |
| 10:00 to 11:29 | -109                      | 58                           | -634                    | 180                        |
| 11:30 to 12:59 | +14                       | 65                           | +50                     | 280                        |
| 13:00 to 14:15 | -4                        | 79                           | -427                    | 318                        |

What this table says: on expiry day the hour bought 10:00 to 11:29 cost most, Rs 634 a lot, while on ordinary days the four slots run from
Rs +14 to Rs -109, each within two luck-wobbles of zero.

One row is one option held alone with the part explained by the index move taken out (its change minus its delta at entry times the index
change), in rupees a lot; the last row is half the straddle, move left in; every price is at the day's 09:15 strike, which later in the day
sits in or out of the money (a median 65 points from the index by 13:00).

| one option, one lot                   | one hour, ordinary day   | one hour, expiry day   | 10:16 to 15:15, ordinary day   | 10:16 to 15:15, expiry day   |
|:--------------------------------------|:-------------------------|:-----------------------|:-------------------------------|:-----------------------------|
| call, index move taken out            | -29                      | -108                   | +89                            | -751                         |
| put, index move taken out             | -19                      | -83                    | -111                           | -503                         |
| the average option (the answer)       | -24                      | -96                    | -11                            | -627                         |
| half the straddle, index move left in | -22                      | -178                   | -54                            | -759                         |

What this table says: the average option costs Rs 24 an hour on an ordinary day (luck-wobble Rs 14) and Rs 96 on expiry day (Rs 47); from
10:16 to 15:15 it cost Rs 11 (Rs 95) and Rs 627 (Rs 364), against the Rs 1,300 once assumed.

Why the straddle row differs on expiry day. By then the 09:15 strike has drifted, so the straddle carries direction: Rs 165 of its hour's
loss came from the index drifting back toward the morning's strike, t -1.40 across the 53 expiry days, not beyond luck; the row with the
move taken out is the cleaner price of time.

The delta used: raw one-minute slopes averaged 0.49 for the call and -0.46 for the put from 10:16 to 13:00, so call minus put was 0.95,
short of the 1 parity demands; scaled, 0.52 and -0.48. Unscaled, the average option's hour costs Rs 22 and Rs 94, so the scaling moves
little.

Tie-out with file 43: the straddle bought at the 10:16 close and sold at the 15:15 close changed by Rs -419 a lot on all 240 days and Rs
-108 on the 187 ordinary days; file 43's seller made Rs +377 and Rs +59 after about Rs 43 of charges, the same trade from the other side.

## B. How rich the first print is

One row is one kind of day compared at one later minute: the straddle at the first print, how far it had fallen by that minute's close, in
rupees a lot and as a share of the first print, and how often it fell; the strike is at the money this early, so the workbook's one-strike
limit barely bites here.

| days, compared with                          | days   | straddle at the first print, Rs a lot   | fall, Rs a lot   | fall, % of the first print   | days it fell     | t-stat of the fall   |
|:---------------------------------------------|:-------|:----------------------------------------|:-----------------|:-----------------------------|:-----------------|:---------------------|
| ordinary days, 09:15 close, one minute later | 187    | 21,553                                  | +1,178           | +5.5                         | 155 of 187 (83%) | +9.66                |
| ordinary days, 09:16 close                   | 187    | 21,553                                  | +1,169           | +5.4                         | 148 of 187 (79%) | +8.26                |
| ordinary days, 09:20 close                   | 187    | 21,553                                  | +1,169           | +5.4                         | 142 of 187 (76%) | +7.83                |
| ordinary days, 09:30 close                   | 187    | 21,553                                  | +1,136           | +5.3                         | 142 of 187 (76%) | +7.11                |
| expiry days, 09:15 close, one minute later   | 53     | 11,754                                  | +1,783           | +15.2                        | 43 of 53 (81%)   | +4.87                |
| expiry days, 09:16 close                     | 53     | 11,754                                  | +2,257           | +19.2                        | 43 of 53 (81%)   | +4.56                |
| expiry days, 09:20 close                     | 53     | 11,754                                  | +2,168           | +18.4                        | 42 of 53 (79%)   | +4.07                |
| expiry days, 09:30 close                     | 53     | 11,754                                  | +2,225           | +18.9                        | 41 of 53 (77%)   | +4.16                |

What this table says: one minute after the first print the straddle was 5.5% cheaper on ordinary days (Rs 1,178 a lot, lower on 155 of 187)
and 15.2% on expiry days (Rs 1,783, 43 of 53), and by 09:30 5.3% and 18.9%, so nearly all of it goes in the first one or two minutes.

How to read it. File 48 found 14.5% one minute later on 46 expiry days; this is the same effect on more days, and it shows ordinary days
carry it too. A buyer at the first print pays it; a seller collects it only with a fill at that first trade, which no historical file can
show and row 49 measures live.

## C. The three buyer tests, re-scored on real prices (indicative: one year)

Every trade below is one lot of 75 at the day's 09:15 strike, after the discount broker's charges and the bid-ask half-spread row 62 measured at each
trade's own entry and exit minutes: Rs 0.50 a unit in the 09:15 minute, which no quote covers, Rs 0.125 at 09:16-09:20 and Rs 0.10 later on
an ordinary day (less near expiry). Each test is read against the gate its own file set.

### C1. File 33's first-candle rule

File 33's own signal code traded on 117 of 240 days (skipped: 117 with an unclear first candle and no break of its range by 09:24, 5 with
the index already past the 50% level at entry, 1 with a solid candle but no pullback bar). One row is a group of those trades, t on the
percent of premium as file 33's gate reads it, indicative; every price is at the day's 09:15 strike, which later in the day sits in or out
of the money (a median 65 points from the index by 13:00).

| trades                 | number   | trades that made money   | win rate needed to break even   | profit per trade, % of premium   | profit per trade, Rs   | t-stat   | reached the target   | hit the stop    | ran out the clock   |
|:-----------------------|:---------|:-------------------------|:--------------------------------|:---------------------------------|:-----------------------|:---------|:---------------------|:----------------|:--------------------|
| every trade (the gate) | 117      | 49 of 117 (42%)          | 45%                             | -2.60                            | -285                   | -1.65    | 30 of 117 (26%)      | 54 of 117 (46%) | 33 of 117 (28%)     |
| expiry days            | 30       | 17 of 30 (57%)           | 54%                             | -1.27                            | -77                    | -0.29    | 15 of 30 (50%)       | 13 of 30 (43%)  | 2 of 30 (7%)        |
| ordinary days          | 87       | 32 of 87 (37%)           | 41%                             | -3.06                            | -357                   | -2.05    | 15 of 87 (17%)       | 41 of 87 (47%)  | 31 of 87 (36%)      |

What this table says: on real prices the rule lost Rs 285 a trade, -2.60% of premium at t -1.65, winning 42% of trades against the 45% it
needs, so it FAILS file 33's gate.

Three checks. Filling the target when the minute's high touches +20%, as a resting order would: Rs -235 a trade, t -1.07. Only the 51 trades
where file 33's own strike (the index at entry rounded to 50) is the workbook's: Rs -174, t -1.50; the other 66 trade a neighbouring strike.

Formula against market, cost held at file 33's own 0.39% of premium: on these same days file 33's formula scores its 117 trades at -2.09% of
premium and the real prices at -2.56%. So its bias against the buyer did not decide this rule; a real stop cost 15% of premium, not the
formula's 12%.

### C2. File 16's 'short the first 15 minutes'

One row is one way to express the short, taken on all 240 days; the last columns split it by kind of day, indicative; every price is at the
day's 09:15 strike, which later in the day sits in or out of the money (a median 65 points from the index by 13:00).

| way                                                               | days   | days that made money   | profit per trade, Rs   | t-stat   | on expiry days, Rs   | on ordinary days, Rs   | passes file 16's gate   |
|:------------------------------------------------------------------|:-------|:-----------------------|:-----------------------|:---------|:---------------------|:-----------------------|:------------------------|
| (a) BUY the put at the 09:16 close, sell at the 09:30 close       | 240    | 101 of 240 (42%)       | -100                   | -0.94    | +389                 | -238                   | no                      |
| (b) SELL the call at the first print, buy back at the 09:30 close | 240    | 150 of 240 (62%)       | +1,019                 | +5.04    | +2,400               | +627                   | yes                     |
| (c) SELL the call at the 09:16 close, buy back at the 09:30 close | 240    | 122 of 240 (51%)       | -136                   | -1.30    | +358                 | -276                   | no                      |

What this table says: the bought put, the buyer test, lost Rs 100 a trade (t -0.94); the call sold at the first print made Rs 1,019 (t 5.04)
but sold one minute later lost Rs 136 (t -1.30), so the whole profit is the rich first print, not the direction.

Two notes. Row (b), median day Rs +757, needs a fill at the first print, row 49's unanswered question. Ending at the 09:29 close, where file
16's bar ended: Rs -125, Rs +990 and Rs -165; file 16's own futures short on these days lost Rs 750 a lot after cost (t -2.19).

### C3. File 46's chart-matching signal

One row is one way of choosing the 25 past days, traded only where file 46 would have traded, on the 238 window days its code could score
(2025-10-23 and 2025-10-24 lose yesterday's label to the Muhurat session); indicative; every price is at the day's 09:15 strike, which later
in the day sits in or out of the money (a median 65 points from the index by 13:00).

| past days used, instrument                                  | trades   | trades that made money   | profit per trade, Rs   | t-stat   | beat random by, control-wobbles   |
|:------------------------------------------------------------|:---------|:-------------------------|:-----------------------|:---------|:----------------------------------|
| most similar 25, bought call or put (graded)                | 146      | 56 of 146 (38%)          | -890                   | -2.10    | -2.07                             |
| 25 random earlier days, bought call or put (average of 200) | 161      | -                        | -197                   | -        | -                                 |
| most similar 25, NIFTY futures (file 46's instrument)       | 146      | 63 of 146 (43%)          | -2,362                 | -3.00    | -                                 |

What this table says: through bought options the matched days lost Rs 890 a trade at t -2.10, -2.07 control-wobbles against random days
(ahead of 1 of 200 random runs), so it FAILS file 46's gate; in futures the same trades lost Rs 2,362.

This year the matched days pointed the wrong way (96 of the 146 trades were puts); file 46's 2020-2026 test had them slightly ahead of
random, +1.07 wobbles. One year cannot say which is the rule. The option route lost far less than futures here because its cost is smaller,
not because it was right.

## D. One directional view, held through futures or through options

One row is one way to hold the exposure of one NIFTY futures lot (about Rs 18.7 lakh of index): the future, or two at-the-money option lots
whose deltas add to one lot, with the time cost from A; every price is at the day's 09:15 strike, which later in the day sits in or out of
the money (a median 65 points from the index by 13:00).

| hold, instrument, day                              | lots for one futures lot's exposure   | charges at the discount broker, Rs   | measured spread, Rs   | time, after the gamma, Rs   | total cost, Rs   | share of the futures cost   |
|:---------------------------------------------------|:--------------------------------------|:---------------------------|:----------------------|:----------------------------|:-----------------|:----------------------------|
| one hour: NIFTY futures                            | 1                                     | 1,060                      | 0                     | 0                           | 1,060            | 1.00                        |
| one hour: at-the-money options, ordinary day       | 2                                     | 48                         | 28                    | 49                          | 125              | 0.12                        |
| one hour: at-the-money options, expiry day         | 2                                     | 20                         | 20                    | 191                         | 231              | 0.22                        |
| 10:16 to 15:15: NIFTY futures                      | 1                                     | 1,060                      | 0                     | 0                           | 1,060            | 1.00                        |
| 10:16 to 15:15: at-the-money options, ordinary day | 2                                     | 49                         | 28                    | 23                          | 99               | 0.09                        |
| 10:16 to 15:15: at-the-money options, expiry day   | 2                                     | 19                         | 15                    | 1,254                       | 1,288            | 1.22                        |

What this table says: for an hour, options cost Rs 125 on an ordinary day and Rs 231 on expiry day against Rs 1,060 for futures; held 10:16
to 15:15, Rs 99 and Rs 1,288.

How to read it. Futures carry charges only, as every futures row in this project did; a tick of spread and the day's basis decay would add a
little. The option spread is row 62's measured one, Rs 28 for the two lots over an ordinary-day hour; the largest item there is the time
value, Rs 49.

The one-hour time figures are averages over many entries a day and are firm (luck-wobbles Rs 28 and Rs 94 for two lots); the 10:16 to 15:15
ones are a single hold a day and wobble by Rs 190 and Rs 728.

Row 46's post-mortem weighed Rs 1,300 of decay against that signal's Rs 280 edge over random days. On real prices the same exposure from
10:16 to 15:15 costs Rs 99 on an ordinary day, below that edge, and Rs 1,288 on expiry day, far above it; Rs 362 averaged over every day.

## Verdict

A, the measurement: the average at-the-money option costs a buyer about Rs 24 a lot an hour on an ordinary day and Rs 96 on expiry day once
its gamma has paid some back, far below the formula's figure. B: the first print is rich, 5.5% on ordinary days and 15.2% on expiry days one
minute on.

C, the re-scores, indicative on 240 days. File 33's first candle fails its gate (Rs -285 a trade, t -1.65). File 16's bought put fails (Rs
-100); its call sold at the first print passes on paper and sold at 09:16 fails. File 46's matching fails (Rs -890, t -2.10, -2.07 wobbles
against random).

Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been measured.

What no table here prices: a day whose quotes sit wider than row 62's median, whether a first-print order fills, and anything outside this
one year. And every later entry is an option already off the money.

## The three things to take away

1. Time is cheap for an at-the-money buyer on an ordinary day, about Rs 24 a lot an hour and Rs 11 from 10:16 to 15:15 (give or take Rs 95),
not Rs 1,300. On expiry day it is Rs 96 an hour and Rs 627 to 15:15. The costliest minute is the first: never buy the first print.

2. The owner was right that his ideas should be judged as option trades: the same exposure for an hour costs Rs 125 through two option lots
on an ordinary day against Rs 1,060 through futures, and the largest part of the option figure is the time value.

3. A cheaper vehicle does not create an edge: none of the three buyer tests makes money on real prices. The only profit in section C is a
call sold at the first print, Rs +1,019 a day, which is the rich opening again and waits on row 49's fill test.
