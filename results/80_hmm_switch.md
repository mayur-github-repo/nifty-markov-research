Does an HMM calm/wild switch make the short-volatility trades better after cost, beyond a plain India VIX rule? NO. It made them worse: the
weeks it skipped on the Monday-to-Friday strangle earned Rs 3,114 a lot on average, so the switch changed the result by Rs -283 a week
(-2.69 luck-wobbles; +2.24 needed), and the closing dip by Rs -25 a day (-2.40); against a same-rate India VIX rule -0.49 and -0.60. Its one
gain, reported not graded: by skipping the week of 9 March 2020 it cut the strangle's worst run from Rs 33,829 to Rs 15,285 a lot, as the
VIX rule did.

# Row 80 - the HMM calm/wild switch on the short-volatility trades, against a same-rate India VIX cut

Terms are explained in plain words in GLOSSARY.md. Every rupee figure is after the discount broker's charges and each trade's own bid-ask spread, per
lot of 65 units. The trades are the ones row 79 rebuilt and tied out to their own reports (results/79_components.csv).

What was tested. Row 32's hidden Markov model sorts every day into a calm or a wild state from the returns alone. Here it is used the way an
HMM can actually help an option seller: as a switch. If, at the previous close, the model put more than a 50% chance on tomorrow being wild,
the trade is skipped. To count, the skipped trades must have lost money, and the switch must also beat a plain rule that skips the same
number of trades on the days India VIX was highest.

## The row, as registered (printed as written)

```
| 80 | THE HMM CALM/WILD SWITCH ON THE SHORT-VOLATILITY TRADES, against a same-rate India VIX cut (registered 2026-10-15
at the owner's request, before any HMM state or VIX level was lined up with any trade; known beforehand: the trades'
published results, row 77's five worst weeks and yearly totals, and row 32's yearly share of wild days) | HMM: row 32's
code unchanged (from-scratch Baum-Welch, k-means plus 4 random starts plus last year's fit as a warm start, 0.05% floor
on state sd, states relabelled calmest first, seed 7), K = 2 Gaussian states on daily official close-to-close log
returns from 1996-01-02 (data/NIFTY 50_day.csv to 2026-05-19, data/NIFTY 50_yahoo_daily.csv after, nothing after
2026-09-29), refit at each year end on all returns to 31 December of the year before; forward filter only. SIGNAL for a
trade entered on trading day t: P(wild at t given returns to t-1), the filtered probability at t-1 pushed one step
through that year's transition table, so only the previous close is used. SWITCH: skip the trade when that probability
is above 0.5; a skipped trade books zero. CONTROL AT THE SAME RATE: within each strategy's graded trades, skip the same
NUMBER of trades the switch skipped, choosing those with the highest India VIX close at t-1 (ties to the earlier date);
the VIX threshold is therefore set with hindsight, which favours the control. GRADED: row 77 as published ('always
trade' 1.5 sigma strangle, first close to last close of the week) and row 60 (15:00 to 15:29 straddle, ordinary days,
measured spread). Beside, not graded: row 48 (expiry-day straddle at the open), and K = 3 with wild = the wildest state
| as row 79, plus data/INDIA VIX_yahoo_daily.csv | every graded trade: row 77 2019-02 to 2026-09, row 60 2020-01 to
2024-10 and 2025-01 to 2026-07-24; the HMM is walk-forward, so no trade is scored by a fit that saw it; before 2024 and
from 2024 shown apart | each row's own published cost; a skipped trade costs nothing | for at least one of the two
graded strategies, BOTH (1) the switched book minus always trading, profit per trade with skipped trades at zero, above
zero by more than 2.24 luck-wobbles (two strategies; block bootstrap by calendar month, 5,000 draws, seed 7), meaning
the trades it skips lost money; AND (2) the switched book minus the same-rate VIX book, the same measure, above zero by
more than 2.24 luck-wobbles. Reported: trades skipped and their overlap with the VIX skips, profit given up, worst week
or day avoided, worst run of each book. POWER, from published spreads before any switch is computed: if the switch skips
about 9% of trades (K = 2's wild share in 2019-2026, row 32), part (1) needs the skipped weeks of row 77 to lose about
Rs 2,400 a lot on average and the skipped days of row 60 about Rs 260 a lot of 75; a FAIL most likely means 'not shown',
not 'absent' | Step zero: row 32's yearly wild-day counts 2010-2025 and its final fit reproduced exactly by replaying
its seed. ROW 77: the switch skipped 35 of 385 weeks (20 of them the VIX rule's too); the skipped weeks earned Rs +3,114
a lot on average against +953 for all, so part (1) is Rs -283 a week, -2.69 luck-wobbles; part (2), against the same-
rate VIX rule, Rs -25, -0.49. ROW 60: skipped 126 of 1,247 days (74 shared); skipped days Rs +248 against +161; part (1)
Rs -25 a day, -2.40; part (2) Rs -7, -0.60. Beside: row 48 skipped 33 of 378, skipped days +2,789, part (1) -1.92; K = 3
skips 8 to 28 trades, same direction (-0.85 to -1.75). Reported, not graded: both rules cut row 77's worst run from Rs
33,829 to 15,285 a lot by skipping the week of 2020-03-09, giving up 30% of its profit; of each trade's ten worst
results the switch skipped 1 (row 77) and 2 (row 60) | FAIL (2026-10-15, results/80_hmm_switch.md): the switch made both
trades worse, by about as much as the bar asked in the other direction; wild markets were where these sellers earned
most, and the HMM adds nothing a same-rate India VIX rule lacks |
```

## Step zero: this is row 32's own HMM

One row is one year. 'row 32's report' is the number of days its K = 2 model called wild (the wild state more likely than the calm one, on
the returns up to that day) out of the year's days; 'this script' is the same count from the replayed fits.

|   year | row 32's report   | this script   | same   |
|-------:|:------------------|:--------------|:-------|
|   2010 | 5/252             | 5/252         | yes    |
|   2011 | 28/247            | 28/247        | yes    |
|   2012 | 0/251             | 0/251         | yes    |
|   2013 | 23/250            | 23/250        | yes    |
|   2014 | 0/244             | 0/244         | yes    |
|   2015 | 14/248            | 14/248        | yes    |
|   2016 | 10/247            | 10/247        | yes    |
|   2017 | 0/248             | 0/248         | yes    |
|   2018 | 10/246            | 10/246        | yes    |
|   2019 | 9/245             | 9/245         | yes    |
|   2020 | 71/252            | 71/252        | yes    |
|   2021 | 17/248            | 17/248        | yes    |
|   2022 | 29/248            | 29/248        | yes    |
|   2023 | 0/246             | 0/246         | yes    |
|   2024 | 8/249             | 8/249         | yes    |
|   2025 | 14/249            | 14/249        | yes    |

The final fit (returns to 2025): calm state mean 0.096% a day, swing 0.859%, stays calm 0.983; wild state mean -0.073%, swing 2.237%, stays
wild 0.960, the values in row 32's report. What this table says: every yearly fit is row 32's, so nothing about the model was chosen after
seeing the trades.

## How often it said wild

One row is one year. Each cell counts the trades whose previous close had the wild state above 50%, out of that strategy's trades that year.

|   year | Monday-to-Friday strangle (row 77)   | closing dip (row 60)   | expiry-day straddle (row 48)   | all trading days   |
|-------:|:-------------------------------------|:-----------------------|:-------------------------------|:-------------------|
|   2019 | 2 of 47                              | -                      | 2 of 46                        | 9 of 245           |
|   2020 | 16 of 51                             | 55 of 198              | 14 of 53                       | 71 of 252          |
|   2021 | 4 of 48                              | 14 of 194              | 3 of 51                        | 17 of 248          |
|   2022 | 5 of 50                              | 24 of 195              | 5 of 52                        | 29 of 248          |
|   2023 | 0 of 51                              | 0 of 193               | 0 of 52                        | 0 of 246           |
|   2024 | 1 of 49                              | 7 of 163               | 1 of 52                        | 8 of 249           |
|   2025 | 2 of 51                              | 11 of 195              | 3 of 52                        | 14 of 249          |
|   2026 | 5 of 38                              | 15 of 109              | 5 of 20                        | 20 of 184          |

What this table says: the switch fires in bursts, most in 2020, then 2022 and 2026; in 2023 it never fired.

## The grade

### Monday-to-Friday strangle (row 77)

One row is one way of running the trade over its 385 trades. 'trades taken' counts trades not skipped; 'Rs a trade, all trades' averages
over every trade with a skipped one at zero, so the three rows compare directly; 'worst run' is the largest fall of the running total.

| book              |   trades taken |   Rs a trade, all trades |   Rs a month |   worst trade, Rs |   worst run, Rs |
|:------------------|---------------:|-------------------------:|-------------:|------------------:|----------------:|
| always trade      |            385 |                     +953 |       +4,019 |           -23,981 |         -33,829 |
| HMM switch        |            350 |                     +670 |       +2,826 |           -15,285 |         -15,285 |
| same-rate VIX cut |            350 |                     +695 |       +2,931 |           -15,285 |         -15,285 |

The switch skipped 35 of 385 (9%); the VIX rule skipped the same number, 20 of them the same trades. The trades the switch skipped made Rs
+3,114 on average (worst Rs -23,981); the trades the VIX rule skipped made Rs +2,838 (worst Rs -23,981).

Gate part 1 asked whether the switched trade made more than always trading, by more than 2.24 luck-wobbles. It made Rs -283.1 a trade more,
-2.69 luck-wobbles, so part 1 fails. Part 2 asked the same against the same-rate VIX rule: Rs -25.1 a trade, -0.49 luck-wobbles, so part 2
fails.

Its ten worst trades, and what each rule did with them. One row is one trade; 'result' is what it booked when traded.

| entry      |   result, Rs |   India VIX the close before | HMM switch   | same-rate VIX rule   |
|:-----------|-------------:|-----------------------------:|:-------------|:---------------------|
| 2020-03-09 |      -23,981 |                       25.600 | skipped      | skipped              |
| 2024-12-16 |      -15,285 |                       13.100 | traded       | traded               |
| 2020-02-24 |      -13,335 |                       13.700 | traded       | traded               |
| 2025-03-17 |      -11,612 |                       13.300 | traded       | traded               |
| 2024-09-30 |       -8,454 |                       12.000 | traded       | traded               |
| 2023-01-23 |       -7,069 |                       13.800 | traded       | traded               |
| 2022-01-17 |       -6,234 |                       16.600 | traded       | traded               |
| 2022-12-19 |       -5,401 |                       14.100 | traded       | traded               |
| 2022-05-02 |       -4,931 |                       19.400 | traded       | traded               |
| 2022-02-21 |       -4,727 |                       22.200 | traded       | traded               |

What this table says: of its ten worst trades the switch skipped 1 and the VIX rule 1; a big loss that starts from a calm market cannot be
seen by either.

The same differences in each half. One row is one half; 't' is the plain luck-wobble of each difference.

| half        |   trades |   skipped by the switch |   switch minus always, Rs a trade |      t |   switch minus VIX rule, Rs a trade |     t  |
|:------------|---------:|------------------------:|----------------------------------:|-------:|------------------------------------:|-------:|
| before 2024 |      247 |                      27 |                          -322.100 | -1.870 |                              11.500 |  0.250 |
| 2024 on     |      138 |                       8 |                          -213.200 | -2.560 |                             -90.600 | -0.810 |

### closing dip (row 60)

One row is one way of running the trade over its 1247 trades. 'trades taken' counts trades not skipped; 'Rs a trade, all trades' averages
over every trade with a skipped one at zero, so the three rows compare directly; 'worst run' is the largest fall of the running total.

| book              |   trades taken |   Rs a trade, all trades |   Rs a month |   worst trade, Rs |   worst run, Rs |
|:------------------|---------------:|-------------------------:|-------------:|------------------:|----------------:|
| always trade      |          1,247 |                     +161 |       +2,554 |            -5,736 |          -5,736 |
| HMM switch        |          1,121 |                     +136 |       +2,157 |            -5,736 |          -5,736 |
| same-rate VIX cut |          1,121 |                     +143 |       +2,262 |            -5,736 |          -5,736 |

The switch skipped 126 of 1247 (10%); the VIX rule skipped the same number, 74 of them the same trades. The trades the switch skipped made
Rs +248 on average (worst Rs -2,731); the trades the VIX rule skipped made Rs +183 (worst Rs -4,551).

Gate part 1 asked whether the switched trade made more than always trading, by more than 2.24 luck-wobbles. It made Rs -25.1 a trade more,
-2.40 luck-wobbles, so part 1 fails. Part 2 asked the same against the same-rate VIX rule: Rs -6.6 a trade, -0.60 luck-wobbles, so part 2
fails.

Its ten worst trades, and what each rule did with them. One row is one trade; 'result' is what it booked when traded.

| entry      |   result, Rs |   India VIX the close before | HMM switch   | same-rate VIX rule   |
|:-----------|-------------:|-----------------------------:|:-------------|:---------------------|
| 2022-04-19 |       -5,736 |                       19.300 | traded       | traded               |
| 2024-06-03 |       -4,551 |                       24.600 | traded       | skipped              |
| 2026-03-19 |       -2,891 |                       18.700 | traded       | traded               |
| 2020-03-13 |       -2,731 |                       41.200 | skipped      | skipped              |
| 2026-02-19 |       -2,025 |                       12.200 | traded       | traded               |
| 2022-03-02 |       -1,874 |                       28.600 | skipped      | skipped              |
| 2025-04-07 |       -1,684 |                       13.800 | traded       | traded               |
| 2022-06-15 |       -1,674 |                       21.900 | traded       | traded               |
| 2026-02-13 |       -1,669 |                       11.700 | traded       | traded               |
| 2023-12-27 |       -1,554 |                       14.700 | traded       | traded               |

What this table says: of its ten worst trades the switch skipped 2 and the VIX rule 3; a big loss that starts from a calm market cannot be
seen by either.

The same differences in each half. One row is one half; 't' is the plain luck-wobble of each difference.

| half        |   trades |   skipped by the switch |   switch minus always, Rs a trade |      t |   switch minus VIX rule, Rs a trade |     t  |
|:------------|---------:|------------------------:|----------------------------------:|-------:|------------------------------------:|-------:|
| before 2024 |      780 |                      93 |                           -20.900 | -2.030 |                               7.100 |  1.160 |
| 2024 on     |      467 |                      33 |                           -32.100 | -1.970 |                             -29.600 | -1.610 |

## Beside the grade, not graded

One row is one trade and model. The expiry-day straddle (row 48) is shown with the same K = 2 switch, and all three trades with K = 3, where
wild means the wildest of three states. Columns as in the grade.

| trade and model                           |   trades |   skipped |   skipped trades' average, Rs |   switch minus always, Rs a trade |   luck-wobbles |   switch minus VIX rule, Rs a trade |   luck-wobbles  |
|:------------------------------------------|---------:|----------:|------------------------------:|----------------------------------:|---------------:|------------------------------------:|----------------:|
| expiry-day straddle (row 48), K = 2       |      378 |        33 |                        +2,789 |                          -243.500 |         -1.920 |                             -55.800 |          -0.610 |
| Monday-to-Friday strangle (row 77), K = 3 |      385 |         8 |                        +8,964 |                          -186.300 |         -1.320 |                             -13.400 |          -0.710 |
| closing dip (row 60), K = 3               |     1247 |        28 |                          +362 |                            -8.100 |         -1.750 |                              -3.300 |          -1.110 |
| expiry-day straddle (row 48), K = 3       |      378 |         9 |                        +2,093 |                           -49.800 |         -0.850 |                              40.600 |           0.490 |

## Verdict

Monday-to-Friday strangle (row 77): part 1 -2.69 luck-wobbles, part 2 -0.49, against 2.24 for each: fail.

closing dip (row 60): part 1 -2.40 luck-wobbles, part 2 -0.60, against 2.24 for each: fail.

Overall: FAIL. Row 80 needed one graded trade to pass both parts.

## What this says, in plain words

1. Wild markets are where these trades earned the most, not where they lost. The weeks the switch skipped averaged Rs +3,114 a lot against
Rs +953 for all weeks, and the skipped closing-dip days Rs +248 against Rs +161: when the market is already wild, options are priced for it
and the seller is paid for it. The gate only asked for a gain; the result points the other way, at -2.69 and -2.40 luck-wobbles, which is
itself worth knowing but was not the registered question.

2. The losses that matter most start from a calm market. Of each trade's ten worst results the switch skipped 1 (the strangle) and 2 (the
closing dip); the rest came on days when the previous close looked ordinary, which no model that only knows yesterday can see.

3. What the HMM knows, India VIX largely knows too. The two rules skipped the same trades 20 times out of 35 on the strangle and 74 out of
126 on the closing dip, and their results differ by less than luck (-0.49 and -0.60). Row 32 found the same for forecasting; this row finds
it for switching.

4. The one thing it did, either rule did: skipping the week of 9 March 2020 cut the strangle's worst run from Rs 33,829 to Rs 15,285 a lot
while giving up 30% of the profit. That rests on one week, so it is a reason to keep a crash plan, not evidence for a regime model.

## Added at review, not graded: the switch on the fixed test capital

Row 79 found that margin, not risk, limits these trades on the test capital, so a switch that shrinks the worst run might let the capital carry
more lots and win back what it skips. One row is one position and rule on row 79's daily book (common window, the strangle marked at every
daily close), sized exactly as row 79 sizes it: the most lots whose worst run stays within 20% of capital and whose margin fits on the
busiest day.

|                                                  |   Rs a month, one lot |   worst run on daily marks, one lot |   profit a year per rupee of worst run |   lots on the test capital |   Rs a month at those lots |   worst run at those lots |
|:-------------------------------------------------|----------------------:|------------------------------------:|---------------------------------------:|---------------------:|---------------------------:|--------------------------:|
| ('the book, equal lots of each', 'always trade') |               +11,886 |                              56,583 |                                  2.520 |                    2 |                    +23,773 |                   113,166 |
| ('the strangle alone', 'always trade')           |                +4,313 |                              44,865 |                                  1.150 |                    4 |                    +17,253 |                   179,459 |
| ('the book, equal lots of each', 'HMM switch')   |                +8,884 |                              49,339 |                                  2.160 |                    2 |                    +17,767 |                    98,678 |
| ('the strangle alone', 'HMM switch')             |                +2,880 |                              34,113 |                                  1.010 |                    5 |                    +14,398 |                   170,564 |

What this table says: on the fixed test capital the switch still loses. The book stays at 2 lots of each either way (margin binds) and earns Rs
17,767 a month against Rs 23,773; per rupee of worst run it earns 2.16 a year against 2.52. The strangle alone can carry 5 lots with the
switch against 4 without, and still earns Rs 14,398 a month against Rs 17,253. Marked daily, the switch cuts the strangle's worst run only
from Rs 44,865 to Rs 34,113 a lot, because the 3 June 2024 week, its second-worst daily mark, began from a close the HMM called calm.
