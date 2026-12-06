Is it working after cost? NO. It loses about Rs 85 per trade on the test capital at the risk-managed size, and the worst run on record cost Rs 154,514 (15% of capital).

# Step 33 - the first-candle option scalp: does the 09:15 candle pay +20% on an ATM option?

Plainly: the average trade loses money after cost in both halves of the data, Rs 15 per trade in 2015-19 and Rs 148 per trade in 2020-26 for
one lot, which at about 12 trades a month is a loss of about Rs 1,049 a month at the risk-managed size of 1 lot. A figure like '-0.84% of
premium' is a loss, not a small profit: it is the share of the option's price lost on an average trade.

What was tested. The rule from the user's video ("MS trading analysis"): if the 09:15 one-minute candle is solid, wait for one pullback bar
and buy an at-the-money call (green candle) or put (red candle) at its close, stop when the index crosses the candle's 50% level, target
+20% of the option's price, time stop 30 minutes, entry no later than 09:24. If the first candle is ambiguous, use the range of the first
four bars and enter on the break. The option is priced minute by minute by Black-Scholes off that day's India VIX with 2 DTE to expiry (0
DTE also shown); the cost is 0.39% of the premium paid per round trip at the discount broker, from costs.py. Every number in the rule was fixed before
the data was read.

What happened. 1,679 trades over 2015-01-09 to 2026-05-14. The target was reached on 281 of 1679 (17%) of trades, the stop hit on 905 of
1679 (54%), and 493 of 1679 (29%) ran out the clock. A stopped trade lost about 9% of the premium on average, not the 'few percent' the
video implies, because an at-the-money option moves about half as much as the index and the stop sits a whole half-candle away. The average
trade lost 0.27% of premium in 2015-19 (t-stat -0.67, meaning the average is 0.7 times its luck-wobble) and 1.35% in 2020-26 (t-stat -3.12).

Why. The rule wins slightly more often than it needs to on the two-outcome arithmetic (38% of trades finish above zero against a break-even
of 32%), but nearly three trades in ten close on the thirty-minute clock wherever the premium happens to sit, and those small exits do not
pay for the stops. Shuffled days with no within-day memory lose about the same (-1.15% of premium per trade), so the loss is built into the
rule's shape. Expiry-day options (0 DTE) do not rescue it. The seconds-level pullback the video describes cannot be seen on one-minute bars,
so this scores the mechanical version written down in advance; the whole file had been read by earlier steps, so this is in-sample-
flavoured, which flatters a rule rather than hurting it.

## Results by half, one lot, after cost

One row is one option variant (days to expiry) in one period. 'Loss per trade, % of premium' is the share of the option's price lost on an
average trade after cost; the rupee columns are for one lot of 75; 't-stat' is the average divided by its luck-wobble (above 2 in size is
hard to get by chance); 'worst losing run' is the largest fall from a high point to a later low point of the running rupee total.

| variant, period   | trades   | trades that made money   | profit per trade, % of premium   | profit per trade, Rs   | t-stat   | reached the target   | hit the stop      | ran out the clock   | worst losing run, Rs   |
|:------------------|:---------|:-------------------------|:---------------------------------|:-----------------------|:---------|:---------------------|:------------------|:--------------------|:-----------------------|
| 2 DTE, 2015-19    | 798      | 304 of 798 (38%)         | -0.27                            | -15                    | -0.67    | 129 of 798 (16%)     | 436 of 798 (55%)  | 233 of 798 (29%)    | -23,741                |
| 2 DTE, 2020-26    | 881      | 329 of 881 (37%)         | -1.35                            | -148                   | -3.12    | 152 of 881 (17%)     | 469 of 881 (53%)  | 260 of 881 (30%)    | -140,549               |
| 2 DTE, all        | 1679     | 633 of 1679 (38%)        | -0.84                            | -85                    | -2.80    | 281 of 1679 (17%)    | 905 of 1679 (54%) | 493 of 1679 (29%)   | -154,514               |
| 0 DTE, 2015-19    | 798      | 344 of 798 (43%)         | -0.95                            | -28                    | -1.60    | 258 of 798 (32%)     | 414 of 798 (52%)  | 126 of 798 (16%)    | -23,821                |
| 0 DTE, 2020-26    | 881      | 353 of 881 (40%)         | -3.22                            | -195                   | -5.18    | 280 of 881 (32%)     | 447 of 881 (51%)  | 154 of 881 (17%)    | -177,304               |
| 0 DTE, all        | 1679     | 697 of 1679 (42%)        | -2.15                            | -115                   | -4.95    | 538 of 1679 (32%)    | 861 of 1679 (51%) | 280 of 1679 (17%)   | -195,176               |

What this table says: every row is negative after cost; over all 1,679 trades the 2 DTE version lost 0.84% of premium, Rs 85 a trade for one
lot, and the two halves agree on the sign.

## What this is worth on the test capital

A bought option needs no margin: the capital per lot is the premium paid, about Rs 7,445 for one at-the-money lot at the average entry.
Earnings are the average over the whole record; the worst run is over the whole record.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per trade, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |               7,445 |                    -85 |               -154,514 |                               15 |
| all-in       |    134 |             997,564 |                -11,397 |            -20,704,938 |                             2070 |

What this table says: at the risk-managed size of 1 lot it makes about Rs -85 per trade and the worst run on record would have cost Rs
154,514; all-in at 134 lots the same run costs Rs 20,704,938, 2070% of the capital.

At about 12 trades a month the risk-managed size loses about Rs 1,049 a month and the all-in size about Rs 140,599 a month.

## Verdict

Roadmap row 33 asked for two things in both halves: a win rate above the break-even rate its stop and target imply, and an average trade
above zero by more than two luck-wobbles. The win-rate gate passes (38% against 29% in 2015-19, 37% against 34% in 2020-26) but it describes
the rule's shape, not its profit; the money gate fails in both halves, so the rule FAILS. When the two disagree, the money is the answer.
The forward file 33_collect_0915.py builds is the clean test, and a mechanical rule that loses in-sample at an honest cost is not rescued by
more data.
