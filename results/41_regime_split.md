Does trading only in a downtrend help, after cost? YES. The 5-day reversal, one of the three, makes about Rs 476 more per trade in a downtrend than in an uptrend, and that held in both halves.

# Step 41 - do our signals work better in a falling market?

Terms are explained in plain words in GLOSSARY.md (project root).

What was tested. Three strategies this project has already graded were re-scored with no rule changed, split by the state of the market on
the trading day BEFORE each signal: the NIFTY official close below its 200-day simple average is a DOWNTREND, at or above it an UPTREND. The
three are the turn-of-month long (file 17), the weekly short straddle (file 36) and the five-day stock reversal (file 37).

A fourth arm, the trend-following control, is simply being long the index for one day. It is the trade the 200-day rule takes in an uptrend
and skips in a downtrend, so the gap between its two states is what the average is worth with no strategy attached. One cost only,
The discount broker, from costs.py: 0.0568% of contract value on the futures arms, 0.39% of premium on the straddle, 0.0352% of the position on the
stock book.

What happened. Only the 5-day reversal separates: it kept Rs 680 per Rs 1 lakh of book in a downtrend against Rs 204 in an uptrend, a gap of
Rs 476 at +4.51 times its luck-wobble (the amount the gap would move if history were re-run with different luck; above 2 in size is hard to
get by chance), pointing the same way in both halves.

The other two go the wrong way for the thesis and neither is real: the weekly straddle made Rs 2,183 LESS per week in a downtrend, at only
-0.82 wobbles, and turn-of-month Rs +180 per event at +0.12 wobbles, which is nothing. The control is flat too: Rs 213 a day in a downtrend
against Rs 187 in an uptrend, +0.15 wobbles.

What he should take from it. One arm of four crossed the one-in-twenty bar, and with four arms graded that is roughly a one-in-five event by
luck alone. The one that crossed is also the one he cannot actually run: Indian retail may not hold a short equity position overnight, which
is file 37's own caveat and it applies in full here. Of the two he can trade, one is indifferent to the regime and one is worse in a
downtrend.

It survives a harder look, barely. Regimes last months, so the 5,240 reversal cohorts are not that many independent draws; counting each
unbroken run of one regime as a single observation the gap is +2.48 wobbles at p 0.014, still inside the bar but no longer comfortable.
Treat it as a lead to test properly, not a rule to trade.

## The spec, printed as it was pre-registered

```

| 41 | do our signals work better in a falling market? (user's thesis 2026-09-17 from Medallion's down-year record, NOTES 28) | define regime on the day before the signal: NIFTY official close below its 200-day average = DOWN, else UP (fixed, no tuning); re-score, without changing any rule, rows 17 (turn-of-month), 36 (weekly straddle) and 37 (5d/5d reversal) inside each regime; also the trend-following control (long when above the average) so the reader sees what the regime itself is worth; report n, mean, t, win rate per regime and the difference with its luck wobble | the three files' own data | their own splits | their own costs | a regime difference larger than its luck wobble at p < 0.05 for at least one row, in the same direction on TRAIN and TEST | not run | PROPOSED |

```

## What one trade and one lot mean in each arm

One row is one of the four arms: what a single trade is, what the rupee figures are measured on, how many trades carry a regime label, and
where that arm's own data is cut into halves.

| strategy                | one trade is                                                                               | rupees are per              |   trades |   dropped, no average yet | first signal   | halves cut at   |
|:------------------------|:-------------------------------------------------------------------------------------------|:----------------------------|---------:|--------------------------:|:---------------|:----------------|
| turn-of-month           | one month-end window, bought at the close of T-2 and sold at the close of T+3              | one NIFTY futures lot of 75 |      418 |                        12 | 1991-07-29     | 2015-01-01      |
| weekly straddle         | one week's short at-the-money straddle, sold the day after expiry and held to the next     | one straddle of 75          |      376 |                         0 | 2019-02-15     | 2024-01-01      |
| 5-day reversal          | one day's long-the-losers short-the-winners stock book, held five days                     | Rs 1,00,000 of gross book   |    5,240 |                         0 | 2001-01-01     | 2015-01-01      |
| trend-following control | one day long the index: the trade the average takes in an uptrend and skips in a downtrend | one NIFTY futures lot of 75 |    8,520 |                         0 | 1991-07-17     | 2015-01-01      |

What this table says: 418 turn-of-month events, 376 weekly straddles, 5,240 reversal cohorts and 8,520 index days carry a regime label; the
dropped ones fall in the first 200 rows of the file, before the average exists.

## Each strategy inside each regime, after cost

One row is one strategy in one market state, over that strategy's whole record. 'Downtrend' means the index closed below its average on the
day before the signal. The last column is what one lot kept on an average trade after the round trip.

| strategy                | market state   |   trades | trades that made money   |   profit per trade after cost, Rs per lot |
|:------------------------|:---------------|---------:|:-------------------------|------------------------------------------:|
| turn-of-month           | downtrend      |      138 | 84 of 138 (61%)          |                                    +2,713 |
| turn-of-month           | uptrend        |      280 | 166 of 280 (59%)         |                                    +2,532 |
| weekly straddle         | downtrend      |       83 | 56 of 83 (67%)           |                                    +1,024 |
| weekly straddle         | uptrend        |      293 | 200 of 293 (68%)         |                                    +3,208 |
| 5-day reversal          | downtrend      |    1,537 | 981 of 1537 (64%)        |                                      +680 |
| 5-day reversal          | uptrend        |    3,703 | 2015 of 3703 (54%)       |                                      +204 |
| trend-following control | downtrend      |    2,764 | 1432 of 2764 (52%)       |                                      +213 |
| trend-following control | uptrend        |    5,756 | 3092 of 5756 (54%)       |                                      +187 |

What this table says: the reversal book kept Rs 680 in a downtrend against Rs 204 in an uptrend; the weekly straddle kept Rs 1,024 against
Rs 3,208, the wrong way round for the thesis; turn-of-month kept Rs 2,713 against Rs 2,532, which is the same number twice over.

## The gap between the two regimes, and how big it is against luck

One row is one strategy. 'Gap' is the average downtrend trade minus the average uptrend trade, so a positive number means the downtrend pays
more. 'Times its luck-wobble' is the gap divided by how far it would move on a re-run of history; above 2 in size is hard to get by chance.
'Chance of luck alone' is the two-sided p-value: 0.05 is one time in twenty.

| strategy                |   gap, downtrend minus uptrend, Rs per trade |   luck-wobble, Rs |   times its luck-wobble | chance of luck alone             |   first half gap, Rs |   second half gap, Rs | same direction in both halves   |
|:------------------------|---------------------------------------------:|------------------:|------------------------:|:---------------------------------|---------------------:|----------------------:|:--------------------------------|
| turn-of-month           |                                         +180 |             1,482 |                   0.120 | 0.903                            |                 -737 |                +3,624 | no                              |
| weekly straddle         |                                       -2,183 |             2,663 |                  -0.820 | 0.414                            |               -2,049 |                -2,543 | yes                             |
| 5-day reversal          |                                         +476 |               106 |                   4.510 | under 0.001 (about 1 in 143,250) |                 +432 |                  +507 | yes                             |
| trend-following control |                                          +26 |               171 |                   0.150 | 0.879                            |                 -139 |                  +561 | no                              |

What this table says: only the 5-day reversal clears the pre-registered bar, at +4.51 wobbles with both halves agreeing. Its wobble is
already widened by the Newey-West correction at 4 lags, the standard fix for holds that overlap. A rougher cross-check that counts each
unbroken run of one regime as a single observation, because a downtrend is one long episode rather than hundreds of fresh coin flips, leaves
it at +2.48 wobbles, p 0.014.

## The two halves, arm by arm

One row is one strategy in one half of its own data. The gap is again the average downtrend trade minus the average uptrend trade; the pre-
registered test needs it to point the same way in both rows of a strategy.

| strategy                | half                          |   downtrend trades |   uptrend trades |   profit per downtrend trade, Rs |   profit per uptrend trade, Rs |   gap, Rs per trade |   times its luck-wobble |
|:------------------------|:------------------------------|-------------------:|-----------------:|---------------------------------:|-------------------------------:|--------------------:|------------------------:|
| turn-of-month           | first half, before 2015-01-01 |                104 |              178 |                           +1,310 |                         +2,047 |                -737 |                  -0.750 |
| turn-of-month           | second half, from 2015-01-01  |                 34 |              102 |                           +7,004 |                         +3,379 |              +3,624 |                   0.800 |
| weekly straddle         | first half, before 2024-01-01 |                 54 |              198 |                             +668 |                         +2,717 |              -2,049 |                  -0.610 |
| weekly straddle         | second half, from 2024-01-01  |                 29 |               95 |                           +1,688 |                         +4,230 |              -2,543 |                  -0.570 |
| 5-day reversal          | first half, before 2015-01-01 |              1,085 |            2,399 |                             +772 |                           +340 |                +432 |                   3.030 |
| 5-day reversal          | second half, from 2015-01-01  |                452 |            1,304 |                             +458 |                            -48 |                +507 |                   4.410 |
| trend-following control | first half, before 2015-01-01 |              2,068 |            3,634 |                              +12 |                           +151 |                -139 |                  -1.400 |
| trend-following control | second half, from 2015-01-01  |                696 |            2,122 |                             +809 |                           +248 |                +561 |                   0.970 |

What this table says: the reversal's gap is +432 in the first half and +507 in the second, the only strategy that keeps its sign. The
straddle's second half holds only 29 downtrend weeks against 95 uptrend ones, because NIFTY spent little of 2024 and 2025 below its average,
so that cell is thin however the arithmetic comes out.

## What the trend-following control is worth on its own

The control is the regime signal with no strategy attached: long one NIFTY lot while the index is above its 200-day average, flat while it
is below, the round trip charged once per switch. From 1991-07-17 to 2026-05-19 that rule earned about Rs 30,875 a year for one lot after
cost, against about Rs 49,899 a year for buying one lot and holding it. Sitting out the downtrends cost money.

Per day the two states are indistinguishable in rupees: Rs 213 in a downtrend against Rs 187 in an uptrend, a gap of Rs 26 at +0.15 wobbles.
As a percentage of the index the uptrend is ahead (+0.066% a day against +0.041%), but downtrends have landed at higher index levels and
bigger daily swings, so in rupees per lot the advantage disappears.

## What this is worth on the test capital

The size below is for the 5-day reversal taken only in a downtrend, the arm the headline is about. A new cohort is formed every day and held
five days, so five are open at once: running one book of Rs 1,00,000 ties up Rs 5,00,000, and there is no margin leverage in cash stock.
Earnings are the average downtrend trade over the whole record; the worst run is that arm's worst on the same record.

One row is a position size on the test capital. 'Risk-managed' is the most whole one-lakh books whose worst run on record stays at or under 20% of
capital; 'all-in' is the most the margin allows.

| size         |   one-lakh books |   margin needed, Rs |   profit per trade, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-----------------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |                2 |           1,000,000 |                 +1,359 |                -99,304 |                               10 |
| all-in       |                2 |           1,000,000 |                 +1,359 |                -99,304 |                               10 |

What this table says: at the risk-managed size of 2 one-lakh books it makes about Rs +1,359 per trade and the worst run on record would have
cost Rs 99,304; all-in at 2 one-lakh books the same run costs Rs 99,304, 10% of the capital.

Read that table as arithmetic, not as a plan. Half of this book is short stock held for five days, and Indian retail cannot hold a short
equity position overnight at all, so the size shown is what the numbers imply, not a trade he can place. File 37 says the same thing about
the same book.

## Verdict

Row 41's pass criterion: a regime difference larger than its luck-wobble at p below 0.05 for at least one of the three strategies, in the
same direction in both halves. Result: PASS - 5-day reversal.

The user's question is narrower: does trading ONLY in a downtrend help? Yes, for the 5-day reversal and nothing else. Turn-of-month is
unchanged by the regime and the weekly straddle is worse in a downtrend, not better.

What no table here prices: the cost of switching a strategy on and off as the regime flips, the thinness of the downtrend cells (NIFTY spent
32% of the record below its 200-day average), and the fact that four arms were graded at the one-in-twenty bar. Carry on the futures arms is
not charged because costs.py does not carry it.

One more thing about the cost. The stock book is charged the intraday schedule although it holds for five days, which file 37 flags as
generous, because a close-to-close hold is legally a delivery trade. That choice cannot move the GAP: the same round trip is taken off every
trade in both regimes and cancels in the subtraction. It does move the profit levels in the regime table and the size on the test capital, both of
which would be worse on a delivery charge.

## The three things to take away

1. The thesis is half right at best. Of the three strategies, one is better in a downtrend, one is clearly worse (the weekly straddle, Rs
2,183 a week worse) and one does not care. There is no general rule here that signals are clearer when the market falls.

2. The one that separates is the five-day stock reversal, by Rs 476 per Rs 1 lakh of book per trade, at +4.51 wobbles and the same sign in
both halves. Counting each regime spell as one observation it holds at +2.48 wobbles (p 0.014), but its short leg cannot be held overnight
by Indian retail. It is a lead, not a trade.

3. The 200-day average is not worth money by itself. Long only above it earned about Rs 30,875 a year a lot against Rs 49,899 for simply
holding, and the per-day gap between the two states is +0.15 wobbles. Before any regime switch is added to a live rule, it has to beat doing
nothing, and on this record it does not.
