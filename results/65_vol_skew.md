Does NIFTY's skew help forecast the week's volatility beyond the at-the-money price? NO.

Once the direction is hedged out, is the out-of-the-money put dearer than the call after cost? NO.

The owner's naked trade, the 25-delta put sold each week and held to expiry, made about Rs 204 a month on the test capital at the risk-managed
size of 1 lot of 65 over the TEST weeks, with a worst losing run of Rs 117,440 (12% of capital): nothing beyond luck (luck-wobble +0.07).

# Rows 65 and 66 - NIFTY's volatility skew, on real out-of-the-money prices

Terms are explained in plain words in GLOSSARY.md (project root); the new ones are below. Every rupee figure is after the discount broker's charges
and the measured spreads, per lot of 75 units unless it says otherwise; sizing uses the lot of 65 in force today.

- implied volatility: the size of move an option's price charges for, found by running the price backwards through the Black-76 formula.
  Here it is kept in total units over the option's remaining life (w): 2% means the price expects a typical move of about 2% by expiry.
- skew (SKEW): how much more implied volatility the 25-delta put is charged than the 25-delta call, as a share of the at-the-money figure.
  0.10 means the put is charged 10% of the at-the-money volatility more than the call.
- delta: how much an option's price moves per point of the index. A 25-delta option moves about a quarter as much as the index; it sits
  about 0.674 implied deviations from the forward (z = -0.674 for the put, +0.674 for the call).
- hedged: holding index futures that cancel the option's delta, reset every day at 14:45. It takes the market's direction out, so what is
  left is the option's price against the moves that actually came.
- realised variance (RVAR): how much the index actually moved over the week, the sum of its squared 5-minute and overnight moves. ln RVAR is
  its natural log.
- luck-wobble (the t-stat): how many times bigger an average is than the amount chance alone moves it; above 2 is the bar. Row 65 uses the
  Diebold-Mariano statistic, the luck-wobble built for comparing two forecasts' errors, corrected (Newey-West, 4 lags) for weeks that
  cluster.
- TRAIN and TEST: TRAIN (weeks expiring 2020-2022) is where the forecasts were fitted. TEST (2023-01 to 2024-10 and 2025-01 to 2026-07) was
  never seen by the fit; only TEST counts.
- worst losing run (drawdown): the largest fall of the running rupee total from a high point to a later low.

What was tested. Once a week, at 14:31-14:45 on the first trading day after an expiry, the script read NIFTY's weekly option prices at the
money and at the 25-delta strikes either side, and measured the skew from them. Row 65 asks whether the skew improves the at-the-money
forecast of how much the coming week moves. Row 66 sells the 25-delta put and the 25-delta call, hedges each daily, and asks whether the put
earns more.

What happened. Neither passes. Adding the skew made the forecast of the week's movement worse, not better (a statistic of -1.59 against a
bar of +2, over 170 TEST weeks). The hedged put beat the hedged call by Rs 159 a lot a week, a luck-wobble of 0.54, where the TEST could see
Rs 596 or more.

What it means. On weekly NIFTY options the at-the-money price already says all the skew says about the week's size, and the put is not
measurably overpaid against the call. Sold naked, the 25-delta put made Rs +54 a lot a week after cost in 2023-2026. NIFTY's skew is not a
usable edge here; the closing dip stays the project's lead.

## The rules, as registered (rows 65 and 66, printed as written)

```
ROADMAP ROWS 65 AND 66, AS REGISTERED 2026-10-02 FROM research/vol-skew-design.md BEFORE ANY SKEW WAS COMPUTED
(printed as written; the script stops if their registered cells ever change)

| 65 | THE SKEW AS A FORECAST OF THE WEEK'S REALISED VOLATILITY, BEYOND THE AT-THE-MONEY PRICE (vol-skew branch,
research/vol-skew-design.md, drafted 2026-10-02 before any skew was computed) | once per weekly cycle, on the first
trading day after an expiry, over the minutes 14:31-14:45: F = K + call - put at the listed strike nearest the index;
each out-of-the-money option's total implied deviation w = sigma x sqrt(time) solved from Black-76 on F (puts below F,
calls above); z = ln(K/F)/w_ATM; w read at z = -0.674 and +0.674 by straight-line interpolation between the bracketing
strikes, never extrapolated; SKEW = (w_put - w_call)/w_ATM and IVAR = w_ATM squared, each the median over the minutes
in which the at-the-money pair and all four bracketing options traded, at least 5 or the week is missing (counted).
Target RVAR = the index's realised variance from the 14:45 bar to the expiry day's 15:29 bar: squared 5-minute log
returns inside sessions plus squared overnight returns (15:29 close to the 09:15 bar's close). M0: ln RVAR = a + b ln
IVAR; M1: M0 + c SKEW; both fitted once on TRAIN by least squares; TEST predicted with TRAIN's coefficients, no refit.
Reported, not graded: India VIX in place of IVAR; the downside share of RVAR (squared negative returns only); the
week's index return against SKEW; falls beyond 2 w_ATM by SKEW tercile (cuts from TRAIN) |
data/options/kaggle_ayushsacri via option_chain_loader.py (every strike, 2020-01 to 2024-10);
data/options/kaggle_rahultr1 via dhan_loader.py (at the money +-10 strikes, 2025-01 to 2026-07; option prices only:
its iv column fails put-call parity and is NOT used); index data/NIFTY 50_minute.csv to 2026-05-15,
dhan_loader.load_spot() after; no Dhan option price stamped 15:00-15:29 is read | TRAIN 2020-01 to 2022-12 (155 weekly
cycles); TEST 2023-01 to 2024-10 (95) and 2025-01 to 2026-07 (81), graded together and shown apart; 2021-11-04 and
2023-06-23 drop for structure | none; a forecast | on TEST, M1's average squared error of ln RVAR is below M0's by
more than 2 luck-wobbles (Diebold-Mariano on the weekly loss differences, Newey-West with 4 lags); c refitted on TEST
alone is reported beside it, its sign and luck-wobble, not graded. POWER: 176 TEST weeks. Weekly ln RVAR wobbled 0.55
around an India-VIX forecast in 2015-2019 (outside both halves; residual lag-1 autocorrelation 0.34), so if SKEW
correlates up to 0.5 with the at-the-money level, one standard deviation of SKEW must move the week's realised
variance by about 10-12% beyond the at-the-money forecast (about 1.5 to 2 points of R-squared) to be seen; TRAIN
re-measures the wobble before TEST is read. The weekly-return line would need about 0.35% a week per standard
deviation of SKEW (the weekly index wobble is 2.3%), which is why it is reported, not graded | not run | PROPOSED
(registered 2026-10-02 from research/vol-skew-design.md, before any skew was computed) |

| 66 | PUT PREMIUM AGAINST CALL PREMIUM AT MATCHED DISTANCE: once the market's direction is hedged out, is the
out-of-the-money put dearer than the call for the risk it carries? (vol-skew branch; also prices on real strikes the
strangle row 45 said the skew "could move either way") | once per weekly cycle, on the first trading day after an
expiry, with F, w_ATM and z from row S1's 14:31-14:45 reading: SELL one lot of the nearest-weekly put at the listed
strike nearest z = -0.674 (about 25 delta) and, separately, one lot of the call at the listed strike nearest z =
+0.674, each at the 14:45 bar's close if it traded in that minute, else its last trade in 14:41-14:45, else the leg is
missing (counted); hold both to expiry; each leg's seller profit = premium - settlement payoff - costs, settlement =
the index's official close on expiry day. Each leg is delta-hedged, for measurement only: at 14:45 on the entry day
and on each later trading day, expiry day included, the seller holds a futures position of the option's own Black-76
delta x lot (short for the put, long for the call), the delta found at that mark from the option's price and that
minute's parity forward as in S1 step 1 (mark = the 14:45 close, else the last trade in 14:41-14:45; with none, the
previous hedge is kept); the hedge's profit is measured on the parity forward from mark to mark and ends at the
settlement index. GRADED, per week: D = the put's hedged profit - the call's hedged profit. Reported, not graded: D
with the hedge set once at entry; each NAKED leg (what the owner would trade: profit a week, worst week, and the
risk-managed and all-in sizes on the test capital); the two sold together (the weekly 25-delta strangle on real prices); the
same at a fixed 300 points either side of F | as row S1 (prices only; settlement from data/NIFTY 50_yahoo_daily.csv);
the out-of-the-money half-spread from data/options/gmshroff_nifty_compact.csv.gz | TRAIN 2020-01 to 2022-12 (155
weeks); TEST 2023-01 to 2024-10 (95) and 2025-01 to 2026-07 (81), graded together and shown apart; the rule has no
free parameter, so TRAIN only measures the wobble of D and the level of SKEW for the power check, before TEST is read
| The discount broker charges from costs.option_round_trip(premium x lot, payoff x lot, legs=1), as row 48 charged a settlement
exit; PLUS on each sale the out-of-the-money half-spread, measured as step zero of phase 2 and frozen before any trade
is priced: the median half-spread of puts (calls) at the listed strike nearest z = -0.674 (+0.674) in gmshroff
snapshots stamped 14:30-15:00 on ordinary days 3 to 5 trading days before expiry, by row 62's method (valid bid and
ask; stale, out-of-order and not-live snapshots dropped; 37 such days and 1,004 snapshots on file, all quoted at both
strikes), one figure per side for every week; settlement pays no spread; hedge trades charged pro rata at
costs.futures_round_trip (they nearly cancel in D); the hedge is measured on the parity forward, not a traded future,
so a live hedge with the monthly future would carry basis risk not charged here; break-even spread reported | on TEST,
D after cost averages above zero by more than 2 luck-wobbles over the weeks. POWER: 176 TEST weeks. On model
arithmetic (flat smile, daily moves normal or fat-tailed) the daily-hedged D wobbles 0.9 to 1.4 times the put's
premium in a week, so the test sees a put dearer than the call by 13-21% of the put's premium a week (about Rs
620-1,010 a lot of 75 at a 64-point premium); hedged once at entry it would need 22-29%. Yardstick: each 0.10 of SKEW
makes the put about 24% dearer than the call at these strikes; if about 40% of that gap is premium (Kozhan, Neuberger
and Schneider's US share), D is about 8% of the put's premium per 0.10 of SKEW, so a US-sized premium is visible only
if NIFTY's weekly SKEW is about 0.17-0.27 or more; TRAIN measures both before TEST is read. A naked leg wobbles
2.4-2.9 times its premium, and a market rising 0.2% a week hands the 25-delta put seller about a fifth of the premium
a week for no skew reason, which is why the naked trade is reported, not graded | not run | PROPOSED (registered
2026-10-02 from research/vol-skew-design.md, before any skew was computed) |

THE MEASUREMENTS AND DECISION RULES (fixed 2026-10-02 after the structure checks under SEEN BEFORE, before any skew,
spread, realised variance or trade was computed; printed in the report as written)
    order      step zero first, before any TEST week is read: (a) row 66's out-of-the-money half-spreads are measured
               from the gmshroff quotes and written to data/options/skew_cache/rows6566_frozen.json, which is never
               overwritten; (b) TRAIN only (cycles expiring 2020-01 to 2022-12) is read, M0 and M1 are fitted, D is
               measured and the power check printed. Only then are the option caches from 2023 on built and TEST read.
               Every later run re-derives step zero and stops if a frozen figure differs.
    cycles     a weekly cycle runs from the first trading day after an expiry (the entry day) to the next expiry, on
               the contract expiring then (the nearest weekly on the entry day). Kaggle: the expiry of the entry day's
               file, read from its symbols, which must itself be a file day; cycles are unique by entry day (the
               2023-06-29 symbol date, a contract that expired 2023-06-28, would otherwise give the entry day 2023-06-30
               twice). Dhan: the code-1 expiry of the entry day (dhan_loader.expiry_codes). Split by expiry date: TRAIN
               2020-01 to 2022-12; TEST 2023-01 to 2024-10 (Kaggle) and 2025-01 to 2026-07 (Dhan). Dropped for
               structure: the registered 2021-11-04 (a Diwali evening session) and 2023-06-23 (no 14:45 index bar); any
               other entry day with no 14:45 index bar, or under 300 index bars, is dropped the same way and listed.
    index      data/NIFTY 50_minute.csv for every day before 2026-05-15; dhan_loader.load_spot() from 2026-05-15 on (the
               minute file stops at 13:20 that day). Bars are stamped at the start of their minute: "the HH:MM close" is
               the close of the bar stamped HH:MM. A minute with no bar takes the last earlier bar of the same day.
    listed     the strikes a reading may use. Kaggle: every strike in that day's file, calls and puts together (the file
               holds every strike that traded that day). Dhan: the 50-point grid (the file shows the 21 strikes nearest
               the money each minute; a strike outside them has no price and is never filled in).
    traded     Kaggle: a row exists for the minute. Dhan: volume above zero (dhan_loader's default; zero-volume rows are
               copies). Prices are the minute's close. Dhan rows are cut to the bars stamped 14:31-14:45 the moment the
               loader returns them, and the script asserts that none stamped 15:00 or later is kept. Dhan's iv column is
               never used.
    Black-76   undiscounted (seven days or less; under a point): call = F N(d1) - K N(d2), put = call - (F - K),
               d1 = ln(F/K)/w + w/2, d2 = d1 - w, w = the total implied deviation (sigma x sqrt(time left)), solved by
               root-finding; delta = N(d1) for a call, N(d1) - 1 for a put. A price at or below its value at w = 0 has
               delta 1 (call) or -1 (put) if in the money, 0 if not; a price at or above the ceiling (F for a call, K for
               a put) gives no reading.
    S1 minute  each minute 14:31-14:45 of the entry day: K = the listed strike nearest that minute's index close (a tie
               goes to the lower); F = K + call - put from that minute's closes; w_ATM = the w of whichever of the two is
               out of the money on F (by parity the same number); at any other strike, w is the put's below F and the
               call's at or above F. z = ln(K/F)/w_ATM. Targets F x exp(-0.674 w_ATM) and F x exp(+0.674 w_ATM); the
               bracketing strikes of a target are the listed strikes immediately below and above it (never one further
               out, never extrapolated); w at the target is the straight line in z between the two. A minute is valid if
               the ATM call and put and the four bracketing options all traded in it and all six give a w. Per valid
               minute: SKEW = (w_put - w_call) / w_ATM; put wing = (w_put - w_ATM) / w_ATM; call wing = (w_call - w_ATM)
               / w_ATM; IVAR = w_ATM squared; price ratio = the put's price at z = -0.674 over the call's at +0.674, each
               the straight line in z between the bracketing strikes' prices (model-free, reported beside).
    S1 week    each figure = the median over the valid minutes; the week's F and w_ATM = the medians of the per-minute F
               and w_ATM. Fewer than 5 valid minutes: the week is missing, counted, never filled in.
    RVAR       from the entry day's 14:45 close to the expiry day's 15:29 close: closes at 5-minute marks from each
               session's first mark (14:45 on the entry day, 09:15 after) plus the session's last bar (15:29); squared
               log changes between consecutive marks inside a session, plus the squared overnight log change from each
               15:29 close to the next 09:15 close (one term across weekends and holidays). A special session (under 300
               bars) uses all its own bars: its first bar, every fifth minute, and its last. Downside part = the same sum
               over negative changes only; downside share = downside part / RVAR.
    M0, M1     ln RVAR = a + b ln IVAR (M0), plus c SKEW (M1); least squares on the TRAIN weeks that have both; TEST is
               predicted with TRAIN's coefficients, no refit. Loss = squared error of ln RVAR; d = M0's loss - M1's loss
               per TEST week; Diebold-Mariano statistic = mean(d) / sqrt(LRV / n), LRV = Newey-West with 4 lags
               (Bartlett weights), weeks in date order, the two halves joined. GATE 1 (row 65): YES if the statistic is
               above 2 on the TEST weeks together; each half shown apart. c refitted on TEST alone (a, b and c), with its
               Newey-West (4 lags) luck-wobble: reported, not graded.
    VIX line   reported, not graded: India VIX's close on the trading day before the entry day as a variance to expiry,
               (VIX/100)^2 x calendar minutes from 14:45 on the entry day to 15:30 on the expiry day / 525,600, in place of
               IVAR in M0 and M1 (fitted on TRAIN; Diebold-Mariano on TEST).
    terciles   reported, not graded: TRAIN's one-third and two-thirds points of weekly SKEW cut the weeks into low,
               middle and high skew; per group: weeks, average SKEW, average M0 error (realised minus forecast ln RVAR),
               average downside share, average week's return = ln(settlement / the entry day's 14:45 index close), and
               falls beyond 2 w_ATM = weeks with ln(settlement / F) below -2 w_ATM. On TEST: the slopes of the week's
               return and of the downside share on SKEW, each with its Newey-West (4 lags) luck-wobble.
    S2 legs    the put at the listed strike whose z (on the week's F and w_ATM) is nearest -0.674, the call at the one
               nearest +0.674; each sold at the 14:45 close if it traded in that minute, else at its last trade in
               14:41-14:45, else the leg is missing (counted). One lot of 75 units each. Settlement = the index close on
               the expiry day in data/NIFTY 50_yahoo_daily.csv (a missing date is reported, not filled); payoff =
               max(K - settlement, 0) for the put, max(settlement - K, 0) for the call.
    cost       each leg: costs.option_round_trip(75 x premium, 75 x payoff, legs=1) at the discount broker, plus 75 x the frozen
               out-of-the-money half-spread of its side, paid once, on the sale; settlement pays no spread. Hedge trades:
               every change in the hedge, the opening and the final close included, pays half of
               costs.futures_round_trip on its notional (units changed x the forward, or x the settlement index at the
               close). Break-even half-spread = the average after charges and before any spread, over 75; for D, the
               put's half-spread that would bring D's average to zero with the call's held at its frozen figure.
    hedge      for measurement only. Marks: the entry day and every later trading day of the cycle, expiry day included.
               A mark = the leg's 14:45 close, else its last trade in 14:41-14:45, with that same minute's parity forward
               (the ATM pair at the listed strike nearest the index in that minute, both traded in it). At each mark the
               hedge is reset to the leg's Black-76 delta x 75 futures units on that forward (short for the sold put,
               long for the sold call); a day without a mark keeps the previous hedge. On the entry day the sale is the
               mark; if the ATM pair did not both trade in the sale minute, the entry forward is the week's F (counted).
               Hedge profit = the sum of units x the change in the forward from mark to mark, the last piece ending at
               the settlement index. A leg's hedged profit = its naked profit + hedge profit - hedge cost.
    GATE 2     row 66: D = the put's hedged profit - the call's hedged profit, weeks with both legs; YES if D's average
               over the TEST weeks together is above 2 luck-wobbles, luck-wobble = mean / (sd / sqrt(weeks)); each half
               shown apart.
    reported   not graded: D with the hedge set at entry and never reset (charged its opening and its close); each
               naked leg; the two naked legs sold together (the 25-delta strangle, weeks with both); the same naked legs
               and strangle at the listed strikes nearest F - 300 and F + 300 points, priced the same way and charged the
               same frozen spreads.
    spreads    step zero (a), row 66's cost column: the gmshroff snapshots (data/options/gmshroff_nifty_compact.csv.gz)
               read and cleaned by row 62's own code, imported unchanged (62_real_spread.load_index, load_compact and
               prepare: stale, out-of-order, not-live and outside-session snapshots dropped; a quote is valid with bid and
               ask above zero and bid below ask; special sessions under 300 bars dropped). Kept: kept snapshots, nearest
               expiry, stamped 14:30:00 to before 15:00:00, 3 to 5 trading days before expiry (row 62's day count). Per
               snapshot: the ATM strike = the strike nearest the reference index (a tie: the lower); F = K + call mid -
               put mid (both valid); w_ATM from the out-of-the-money one's mid; the put strike = the snapshot's strike
               whose ln(K/F)/w_ATM is nearest -0.674, the call strike the one nearest +0.674; half-spread = (ask - bid)/2
               at each, valid quotes only. FROZEN: the median over snapshots of the put's half-spread, and of the call's.
    power      step zero (b), TRAIN only: M0's residual wobble (standard deviation) and its lag-1 autocorrelation;
               SKEW's mean, median and wobble, and its correlation with ln IVAR. The registered line rescaled: 10% (an
               uncorrelated SKEW at a wobble of 0.55) x TRAIN's wobble / 0.55 / sqrt(1 - correlation^2). And the graded
               test simulated: TRAIN-sized fits and 176 TEST weeks, (ln IVAR, SKEW, M1 residual) triples drawn in 8-week
               blocks from TRAIN, an injected effect, 2,000 draws per effect size; the effect at which the median
               Diebold-Mariano statistic reaches 2. Row 66: D's wobble on TRAIN in rupees and as a share of the put's
               average premium; the smallest average D 176 weeks see at 2 luck-wobbles; the yardstick redone by Black-76
               at TRAIN's median w_ATM (the put-minus-call price gap per 0.10 of SKEW, the put wing up 0.05 and the call
               wing down 0.05, as a share of the put, x 40%), and the SKEW at which that premium would be seen, against
               TRAIN's median SKEW. Nothing in the rules changes with it.
    sizing     the test capital, lot of 65: rupees per 75 units x 65/75, exact since charges and spreads are proportional to
               units at the discount broker. Risk-managed = the most lots whose worst losing run (drawdown) over the TEST weeks in
               date order stays at or under 20% of capital (design section 6.2); the worst run over TRAIN and TEST
               together is shown beside. All-in = the most lots the margin allows: Rs 1,66,935 a lot for one short option
               and Rs 1,97,612 for the strangle (the exchange's figures for a short at-the-money call and straddle of 65
               on 18 Sep 2026, from row 50's report; no project file gives a short out-of-the-money leg, which needs less,
               so all-in is understated). Profit a month = the average a week x 52 / 12.

WHAT WAS SEEN BEFORE THESE RULES WERE FIXED (2026-10-02; stated so the reader can judge)
    The design phase (research/vol-skew-design.md, section 8.7): Dhan's iv column against parity on 2025-09-03 11:00, a
    day-to-expiry list of the Kaggle files, the strike-coverage count, the gmshroff quote-coverage count, two model
    simulations and a 2015-2019 volatility ballpark; no skew value over time, spread, skew-return relation or trade.
    This phase, before the rules: the docstrings of the loaders, costs.py, mclib.py and 62_real_spread.py; the
    expiry of every Kaggle file (from its first symbol) and the cycle count it gives (253 entry days, 252 unique, 156
    and 96 by expiry before the two drops); the strikes that traded at 14:31-14:45 on 2020-01-03 (TRAIN) and the index
    closes 14:40-14:46 that day; on 2025-09-03 (a TEST day) the list of strikes and the count of traded contracts per
    minute at 14:31-14:45 (no price looked at); the first and last rows of the index, India VIX, Yahoo and gmshroff
    files. No option price from any TEST week was looked at.

KNOWN LIMITS, stated up front
    The Kaggle and Dhan files hold last trades, not quotes: a minute's close can sit at the bid or the ask, which adds
    noise to every w; the median over up to 15 minutes damps it. The hedge is measured on the parity forward, not a
    traded future: a live hedge with the monthly future would carry basis risk not charged here. The out-of-the-money
    spread is measured on 2023-08 to 2025-12 quotes and applied to 2020-2026, which assumes spreads in 2020-2022 were no
    wider. No margin figure for one short out-of-the-money leg is on file. Licence of the option data unknown: private
    research only.
```

## Step zero, done before any TEST week was read

Step zero ran on 2026-10-02. The two spreads were frozen at 10:04 India time, before any trade was priced. TRAIN was then read alone, and
this section was written to disk before the option files for 2023 on were cut into the cache. The rules have no free parameter, so nothing
here changes them; it says how much the TEST can see.

### (a) Row 66's out-of-the-money spreads, frozen

One row is one side of row 66's trade, measured on NSE option-chain quotes (gmshroff, 2023-08 to 2025-12) at 14:30-15:00, 3 to 5 trading
days before an expiry, by row 62's method.

- option: which option, and how its strike was picked
- snapshots: quote snapshots with a valid bid and ask at that strike, about one a minute
- days: trading days they come from
- median half-spread, Rs a unit (FROZEN): half the gap between the best ask and the best bid, the middle value; this is the figure charged
  on every sale in row 66, in rupees per unit
- 90th percentile, Rs: nine snapshots in ten were at or below this half-spread
- median price, Rs: the option's mid-quote, rupees per unit
- median distance from the forward, points: how far the strike sat from the forward price, index points

| option | snapshots | days | median half-spread, Rs a unit (FROZEN) | 90th percentile, Rs | median price, Rs | median distance from the forward, points |
|:---|---:|---:|---:|---:|---:|---:|
| 25-delta put (z nearest -0.674) | 876 | 36 | 0.050 | 0.100 | 48.8 | 198 |
| 25-delta call (z nearest +0.674) | 875 | 36 | 0.050 | 0.075 | 41.8 | 201 |

What this table says: an out-of-the-money weekly option costs about Rs 0.05 a unit to cross on the way in, half the at-the-money Rs 0.10
that costs.option_half_spread gives, because the 25-delta prices are smaller.

Worth noticing: on file were 37 days and 1,004 snapshots, the design's count; row 62's cleaning dropped 106 stale and 8 out-of-order
snapshots and the Diwali session of 2025-10-21, leaving 876. By half-year the medians run from Rs 0.05 to Rs 0.075, so the frozen figure is
not one lucky stretch.

### (b) What TRAIN says the TEST can see

Two words first. A luck-wobble (the t-stat) is how many times bigger a result is than the amount chance alone moves it; above 2 is the bar.
TRAIN is the data a rule is fitted on (2020-2022 here); TEST is the data it never saw (2023-01 to 2024-10 and 2025-01 to 2026-07), the only
place a result counts.

One row is one input to the power check (how big a real effect would have to be for the TEST to see it): the figure the registration
assumed, and the figure TRAIN measured before any TEST week was read.

- input: the quantity; ln RVAR is the natural log of the week's realised variance (the sum of the squared 5-minute and overnight moves of
  the index, a measure of how much it actually moved); w_ATM is the at-the-money implied deviation to expiry (the move the option price
  charges for, in percent)
- registered: the value written into rows 65 and 66 from the design
- measured on TRAIN: the value on the 2020-2022 weeks

| input | registered | measured on TRAIN |
|:---|---:|---:|
| weeks the TEST has | 176 | 155 TRAIN weeks usable of 156 (TEST 176 counted from the files) |
| wobble of weekly ln RVAR around the at-the-money forecast (M0) | 0.55 (India VIX, 2015-2019) | 0.459 |
| its week-to-week carry-over (lag-1 autocorrelation) | 0.34 | +0.04 |
| how much of the week's ln RVAR M0 explains (R-squared) | not stated | 73% |
| SKEW's correlation with the at-the-money level | up to 0.5 | +0.40 |
| SKEW: middle value, and its wobble from week to week | unknown (0.17-0.27 needed for row 66) | 0.126, wobble 0.064 |
| row 65: smallest effect of one wobble of SKEW the registered arithmetic sees | 10-12% of the week's realised variance | 9.1% (the same arithmetic at TRAIN's wobble and correlation) |
| row 65: the same for the graded test itself, simulated | not computed | 15.8% (median Diebold-Mariano statistic reaches 2) |
| row 66: wobble of the daily-hedged D in a week, times the put's premium | 0.9 to 1.4 | 0.89 (Rs 3,954 a lot of 75 against a premium of Rs 4,433) |
| row 66: smallest average D the TEST sees at 2 luck-wobbles | 13-21% of the put's premium (Rs 620-1,010) | 13.4% (Rs 596 a lot a week) |
| row 66: the same, hedge set once at entry | 22-29% | 20.4% (wobble 1.35 times the premium) |
| row 66: yardstick, the put made dearer than the call by 0.10 of SKEW | about 24% | 23.8% at TRAIN's middle w_ATM of 2.15% |
| row 66: D per 0.10 of SKEW if 40% of the gap is premium | about 8% of the put's premium | 7.7% |
| row 66: SKEW at which a US-sized premium becomes visible | about 0.17-0.27 | 0.174 (hedged once: 0.264); TRAIN's middle SKEW is 0.126 |
| row 66: a naked leg's wobble, times its premium | 2.4 to 2.9 | 2.47 (the put) |

What this table says: row 65 can see a skew effect of about 16% of the week's realised variance per wobble of SKEW, and row 66 can see a
hedged put dearer than the call by about 13% of its premium; a US-sized put premium at TRAIN's skew would be about 10%, below that line.

Worth noticing: the registered 10-12% matches the arithmetic for testing the skew's coefficient; the graded test compares two forecasts'
errors out of sample, which needs about 1.7 times the effect (the simulation). TRAIN's own fitted c, +1.56, is an effect of 11% per wobble
of SKEW, in-sample.

One row is one assumed size of a real skew effect, put into 2,000 simulated histories built from TRAIN's own weeks (8-week blocks), each
fitted on 155 weeks and graded on 176, exactly as row 65 is graded.

- effect of one wobble of SKEW on realised variance: how much more the week moves, beyond the at-the-money forecast, when SKEW is one wobble
  higher, percent
- middle Diebold-Mariano statistic: the middle value of row 65's graded statistic (forecast errors compared, a luck-wobble corrected for
  weeks that cluster); above 2 passes
- share of simulated TESTs that pass: how often the graded test would say YES, percent

| effect of one wobble of SKEW on realised variance | middle Diebold-Mariano statistic | share of simulated TESTs that pass |
|:---|---:|---:|
| 0% | -0.37 | 1% |
| 5% | +0.76 | 6% |
| 11% | +1.52 | 26% |
| 16% | +2.04 | 52% |
| 22% | +2.47 | 75% |
| 28% | +2.89 | 91% |
| 35% | +3.32 | 98% |

What this table says: with no effect at all the test passes about 1% of the time, and it needs an effect near 16% to pass half the time.

Worth noticing: with no effect the middle statistic is below zero: a model with an extra fitted number forecasts slightly worse out of
sample when that number is useless.

Power verdict, before TEST. Row 65 is a fair test of a large effect only: it sees about 16% a wobble. Row 66 is underpowered for a US-sized
premium: at TRAIN's middle SKEW of 0.126 such a premium would make D about Rs 433 a lot a week, against the Rs 596 the TEST can see.

The design's note 8.3(c) said to decide here whether to grade row 66 anyway or close it as underpowered. This phase's brief says step zero
changes nothing in the rules, so both rows are graded as registered. A NO from row 66 therefore means 'not seen at this power', not 'not
there'.

Timing, from the cache folder's records (data/options/skew_cache/): spreads frozen at 10:04:12; this step-zero section and its record saved
at 10:11:43; the first TEST week read at 10:13:08, all on 2026-10-02. Every later run re-derived step zero and matched the record exactly.

## The skew itself

One row is one stretch of weekly readings (14:31-14:45 on the first day after an expiry, median over the valid minutes).

- period: which weeks
- weeks: weeks with a valid reading
- middle SKEW: the middle week's skew: (put's w - call's w) / at-the-money w at 25 delta
- SKEW's wobble: its standard deviation from week to week
- put wing: how much more the 25-delta put is charged than the at-the-money option, as a share of it
- call wing: the same for the 25-delta call (negative = charged less)
- put price over call price: the model-free check: the put's price at 25 delta over the call's
- middle at-the-money w, %: the at-the-money implied move to expiry, percent of the index
- put's delta at sale: row 66's sold put, how much it moves per point of the index (sign dropped)
- call's delta at sale: the same for the sold call

| period | weeks | middle SKEW | SKEW's wobble | put wing | call wing | put price over call price | middle at-the-money w, % | put's delta at sale | call's delta at sale |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TRAIN 2020-2022 | 155 | 0.126 | 0.064 | +0.073 | -0.056 | 1.28 | 2.15 | 0.26 | 0.25 |
| TEST 2023-01 to 2024-10 | 94 | 0.109 | 0.046 | +0.059 | -0.045 | 1.25 | 1.34 | 0.26 | 0.24 |
| TEST 2025-01 to 2026-07 | 76 | 0.080 | 0.056 | +0.053 | -0.029 | 1.17 | 1.51 | 0.26 | 0.25 |

What this table says: NIFTY's weekly put is charged about 8-13% of the at-the-money volatility more than the call at 25 delta, mostly
through the put wing, and the put costs more than the call at matched distance.

Worth noticing: the skew was flatter on TEST than on TRAIN, so TEST's weeks sit mostly in TRAIN's lowest third (table below), and the sold
legs land near 25 delta as intended.

## Row 65: does the skew improve the week's volatility forecast?

One row is one stretch of weeks, scored with M0 (ln RVAR from the at-the-money level alone) and M1 (M0 plus SKEW), both fitted once on
TRAIN.

- weeks scored: which weeks; the TRAIN row is in-sample, shown only for scale
- weeks: weeks with a skew reading and a realised variance
- M0's average squared error: how far the at-the-money forecast of ln RVAR missed, squared and averaged; smaller is better
- M1's average squared error: the same with SKEW added
- Diebold-Mariano statistic: M0's squared error minus M1's, averaged, over its luck-wobble (Newey-West, 4 lags); above +2 the skew helped by
  more than luck, below -2 it hurt

| weeks scored | weeks | M0's average squared error | M1's average squared error | Diebold-Mariano statistic |
|:---|---:|---:|---:|---:|
| TEST, both halves (graded) | 170 | 0.2536 | 0.2639 | -1.59 |
| TEST 2023-01 to 2024-10 | 94 | 0.1784 | 0.2013 | -3.90 |
| TEST 2025-01 to 2026-07 | 76 | 0.3467 | 0.3414 | +0.46 |
| TRAIN, in-sample (fitted here) | 155 | 0.2076 | 0.1991 | +1.15 |

What this table says: the skew made the forecast worse in 2023-2024 (-3.90) and changed nothing in 2025-2026 (+0.46); over all 170 TEST
weeks M1 missed by more than M0.

Worth noticing: even on TRAIN, where M1 was fitted, the skew helped by only 1.15 luck-wobbles.

Row 65's gate asked whether adding the skew cut the forecast's average squared error on TEST by more than 2 luck-wobbles. It raised it, from
0.254 to 0.264 over 170 weeks, a statistic of -1.59, so it fails.

Refitted on TEST alone, the skew's coefficient c is -0.79, a luck-wobble of -0.96 (reported, not graded): TRAIN's +1.56 flips sign and
fades. The sign is the one the design expected if anything was there: a steep skew means more of the price is premium, so the week moves
less than the price charged.

## Row 65, reported beside it (not graded)

One row is one forecast of the week's ln RVAR, fitted on TRAIN and scored on the 170 TEST weeks.

- forecast: what goes into it; India VIX is the previous day's close, made into a variance to expiry
- average squared error: how far it missed, squared and averaged; smaller is better
- scored against: the forecast it is compared with
- Diebold-Mariano statistic: positive when this row misses less than the one it is scored against; beyond 2 either way is more than luck

| forecast | average squared error | scored against | Diebold-Mariano statistic |
|:---|---:|---:|---:|
| M0: the at-the-money level (IVAR) | 0.2536 | - | - |
| M1: IVAR and SKEW (the graded model) | 0.2639 | M0 | -1.59 |
| India VIX in place of IVAR | 0.3264 | M0 | -3.18 |
| India VIX and SKEW | 0.3507 | India VIX alone | -2.30 |

What this table says: the week's own at-the-money price forecasts the week better than India VIX does, and the skew helps neither.

Worth noticing: India VIX is built from out-of-the-money quotes, so it already holds some of the skew; adding SKEW to it still hurt.

One row is one group of TEST weeks, cut by SKEW at TRAIN's one-third and two-thirds points (0.109 and 0.158).

- skew group: flat, middle or steep skew, by TRAIN's cut points
- weeks: TEST weeks in the group
- average SKEW: the group's average skew
- M0's average miss: realised minus forecast ln RVAR, averaged; negative = the week moved less than the at-the-money price charged
- downside share: the share of the week's realised variance that came from falling moves
- week's return: the index from 14:45 on the entry day to the expiry-day settlement, in log percent (for moves this size, the ordinary
  percent change)
- falls beyond 2 w_ATM: weeks the index settled more than 2 at-the-money implied moves below the forward
- the same on TRAIN: such falls, out of the TRAIN weeks in the same group

| skew group | weeks | average SKEW | M0's average miss | downside share | week's return | falls beyond 2 w_ATM | the same on TRAIN |
|:---|---:|---:|---:|---:|---:|---:|---:|
| low | 103 | 0.066 | -0.031 | 50% | -0.14% | 2 | 1 of 52 |
| middle | 45 | 0.129 | -0.157 | 49% | +0.03% | 2 | 0 of 51 |
| high | 22 | 0.192 | -0.178 | 42% | +0.72% | 0 | 3 of 52 |

What this table says: steep-skew weeks moved less than their price charged, had less of their movement on the way down, and rose more; none
of the TEST's 4 big falls came in a steep-skew week.

Worth noticing: across the TEST weeks the week's return rose 0.71% for each 0.10 of SKEW (luck-wobble +2.71) and the downside share fell 5.5
points (luck-wobble -2.61).

Those two slopes are reported, not graded. One wobble of SKEW on TEST (0.052) is worth 0.37% a week, about the 0.35% the registration said
would be needed to see it. With several lines reported, one clearing 2 by luck is not rare, and the return line is the US finding (a steep
skew is followed by higher returns); it would need its own registered test on new weeks.

## Row 66: is the hedged put dearer than the hedged call?

One row is one stretch of weeks; each week sells one lot of the 25-delta put and, separately, one lot of the 25-delta call at 14:45 on the
entry day, each hedged daily and held to the expiry-day settlement.

- period: which weeks; TRAIN has no fitted number, so it is a fair second look, but it was read in step zero
- weeks with both legs: weeks in which both legs traded at the sale
- D, Rs a lot a week: the put's hedged profit minus the call's, after charges, the frozen spreads and the hedge's futures charges, per lot
  of 75; positive = the put was dearer for its risk
- luck-wobble of D: D's average over its luck-wobble: mean / (wobble / square root of the weeks)
- D hedged once, Rs: the same with the hedge set at the sale and never reset
- luck-wobble, hedged once: its luck-wobble
- put's hedged profit, Rs: the sold put with its daily hedge, a lot a week, after cost
- call's hedged profit, Rs: the same for the sold call
- put's premium, Rs: what the put sold for, a lot of 75, average

| period | weeks with both legs | D, Rs a lot a week | luck-wobble of D | D hedged once, Rs | luck-wobble, hedged once | put's hedged profit, Rs | call's hedged profit, Rs | put's premium, Rs |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| TEST, both halves (graded) | 170 | +159 | +0.54 | +467 | +1.11 | +453 | +295 | 4,218 |
| TEST 2023-01 to 2024-10 | 94 | +173 | +0.55 | +85 | +0.16 | +310 | +136 | 3,738 |
| TEST 2025-01 to 2026-07 | 76 | +140 | +0.26 | +939 | +1.37 | +631 | +490 | 4,812 |
| TRAIN (no fitted number; shown beside) | 155 | -540 | -1.70 | -468 | -0.97 | +52 | +592 | 4,433 |

What this table says: the hedged put earned a little more than the hedged call on TEST, about 4% of its premium a week, far inside luck; on
TRAIN it earned less.

Worth noticing: both hedged legs made money on TEST (put Rs +453, call Rs +295 a week): what paid was selling volatility on both sides, not
the tilt between them.

Row 66's gate asked whether D, after cost, averaged above zero by more than 2 luck-wobbles over the TEST weeks. It averaged Rs +159 a lot a
week over 170 weeks, 0.54 luck-wobbles, so it fails.

Cost does not decide it: D would stay positive unless the put's half-spread were above Rs 2.16 a unit, against the frozen Rs 0.05. Against
the power check, the TEST could see Rs 596 a week; a US-sized premium at TEST's middle SKEW of 0.10 would be about Rs 312, so even that
would most likely not have shown.

## The trades the owner would place (reported, not graded)

One row is one naked sale (no hedge) held to the expiry-day settlement, every TEST week it could be placed, per lot of 75 after the discount broker's
charges and the frozen spreads.

- trade: what is sold at 14:45 on the first day after an expiry
- weeks: TEST weeks the trade was placed
- average a week, Rs: average profit a week, after cost
- luck-wobble: the average over its luck-wobble
- worst week, Rs: the single worst week
- weeks in profit: share of weeks that made money
- premium collected, Rs: average premium taken in, a lot
- break-even half-spread, Rs a unit: the half-spread on the sale that would bring the average to zero (per leg for a strangle); the frozen
  figure is Rs 0.05
- TRAIN average a week, Rs: the same trade's average on TRAIN, 2020-2022

| trade | weeks | average a week, Rs | luck-wobble | worst week, Rs | weeks in profit | premium collected, Rs | break-even half-spread, Rs a unit | TRAIN average a week, Rs |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 25-delta put, naked | 170 | +54 | +0.07 | -55,693 | 79% | 4,218 | 0.78 | +1,033 |
| 25-delta call, naked | 170 | +365 | +0.57 | -47,919 | 81% | 3,505 | 4.91 | -274 |
| 25-delta strangle (both) | 170 | +419 | +0.47 | -52,763 | 69% | 7,724 | 2.84 | +759 |
| put 300 points below the forward | 170 | +167 | +0.24 | -49,567 | 85% | 3,315 | 2.27 | +763 |
| call 300 points above the forward | 170 | +477 | +0.81 | -53,199 | 88% | 2,620 | 6.41 | +137 |
| strangle at 300 points | 170 | +644 | +0.79 | -47,404 | 76% | 5,935 | 4.34 | +899 |

What this table says: every naked sale averaged between Rs +54 and Rs +644 a lot a week on TEST, each well within luck, against worst weeks
of about Rs 50,000.

Worth noticing: the 25-delta put, the side the skew calls dear, did worst on TEST (Rs +54 a week) and best on TRAIN (Rs +1,033).

## What it is worth on the test capital

One row is one naked trade at one of the two sizes on the test capital, in lots of 65 units. Risk-managed is the most lots whose worst losing run
over the TEST weeks stays at or under 20% of capital; all-in is the most the margin allows.

- trade and size: which trade, at which size
- lots of 65: how many lots
- margin needed, Rs: the exchange margin blocked (an at-the-money figure, so more than a 25-delta leg needs)
- profit a month, Rs: the TEST average a week x 52 / 12, at that many lots
- worst losing run on TEST, Rs: the drawdown over the TEST weeks in date order
- worst losing run, % of capital: the same as a share of the test capital
- worst losing run over TRAIN and TEST, Rs: the same over 2020-2026, the longest record

| trade and size | lots of 65 | margin needed, Rs | profit a month, Rs | worst losing run on TEST, Rs | worst losing run, % of capital | worst losing run over TRAIN and TEST, Rs |
|:---|---:|---:|---:|---:|---:|---:|
| 25-delta put, naked, risk-managed | 1 | 166,935 | +204 | -117,440 | 12% | -117,440 |
| 25-delta put, naked, all-in | 5 | 834,675 | +1,021 | -587,198 | 59% | -587,198 |
| 25-delta call, naked, risk-managed | 2 | 333,870 | +2,738 | -197,487 | 20% | -302,441 |
| 25-delta call, naked, all-in | 5 | 834,675 | +6,846 | -493,718 | 49% | -756,103 |
| 25-delta strangle, risk-managed | 2 | 395,224 | +3,147 | -190,966 | 19% | -218,883 |
| 25-delta strangle, all-in | 5 | 988,060 | +7,868 | -477,415 | 48% | -547,207 |

What this table says: at its risk-managed size of 1 lot the naked put makes about Rs 204 a month, and its worst run on TEST, Rs 117,440,
already uses 12% of capital.

Worth noticing: over the longest record, 2020-2026, the call and the strangle at 2 lots would have broken the 20% limit (30% and 22% of
capital), so one lot is the cautious size for every naked trade here.

The margin is the exchange's figure for a short at-the-money call (Rs 1,66,935) and straddle (Rs 1,97,612) of 65 units on 18 September 2026,
from row 50's report (Source: Web - https://www.marketcalls.in/python/python-tutorial-on-span-margin-calculator-using-marginism.html, via
row 50; validate before quoting). A 25-delta leg needs less, so all-in is understated; the broker's calculator gives the true figure.

## Checks

- Weeks. TRAIN: 155 of 156 cycles (the registered drop of 2021-11-04, a Diwali evening session). TEST: 176 cycles, as registered (95 Kaggle
  after the registered drop of 2023-06-23, and 81 Dhan). 2023-06-23's stated reason, no 14:45 index bar, does not hold; its real fault is a
  contract labelled 2023-06-29, a holiday, that expired 2023-06-28.
- Of the 176, 2025-10-21 dropped for structure (a Diwali session that ended at 14:45, with no 14:45 index bar), and 5 weeks had fewer than 5
  valid minutes and are missing, never filled in: 2024-05-31 (4 valid), 2025-01-31 (3 valid), 2026-03-04 (0 valid), 2026-03-11 (0 valid),
  2026-04-01 (0 valid). So 170 TEST weeks are graded.
- The missing weeks are all wild ones: the 2024 election week (weekly at-the-money w 4.8%), the 2025 budget week, and three high-volatility
  weeks of 2026. In the Dhan weeks the 25-delta strike lay beyond the file's 21 strikes; in 2024-05-31 a bracketing put did not trade. Their
  absence tilts TEST toward calmer weeks, which flatters the naked trades.
- Settlement: every expiry date is in data/NIFTY 50_yahoo_daily.csv (0 missing).
- The index switch: on the 338 days both hold (2025-01 to 2026-05-14), Dhan's spot is within 1 point of the minute file's close on 97.7% of
  126,430 minutes (98.5% at 14:45, 97.9% at 15:29).
- Solver against the design's parity check (2025-09-03 11:00, Dhan prices at 11:00 only): forward minus index 22.5 points (the design:
  22.5); call and put implied volatility at the same strike agree within 0.025 points at all 7 strikes from 300 below to 300 above (the
  design: within 0.1, within 0.03 at six).
- No Dhan option bar stamped 15:00 or later is kept: every Dhan load is cut to 14:31-14:45 (11:00 for the parity check) at once, and the
  cache asserts it. Dhan's iv column is never used.
- Hedge: a leg gets a mark on 4.6 of the cycle's 4.8 days on average (put; call 4.6); 0 sales took the week's forward because the
  at-the-money pair did not both trade in the sale minute.
- Step zero re-derived on every run: the two spreads equal the frozen file and every step-zero figure equals the record saved before TEST;
  TRAIN's weeks inside the full run equal step zero's to the paisa.

## The three things to take away

1. The skew adds nothing to the at-the-money forecast of how much NIFTY moves in a week. Steep-skew weeks moved less than their price
   charged, so if anything the skew marks premium, not risk.
2. Once direction is hedged out, the put was not measurably dearer than the call: Rs +159 a lot a week, 0.54 luck-wobbles. The TEST could
   only see a premium of Rs 596 or more, so read it as 'not seen', not 'not there'.
3. Selling weekly 25-delta options naked earned nothing reliable in 2023-2026 after cost (Rs +54 a week for the put, Rs +365 for the call,
   Rs +419 for both), against worst weeks near Rs 50,000 a lot. The skew is not a usable edge for the owner.
