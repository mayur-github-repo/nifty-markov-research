# Step 32 - hidden Markov regimes on daily NIFTY 50 returns: does the regime forecast tomorrow?

## What is being tested (pre-registered)

MODEL: Gaussian hidden Markov model with K = 2 and 3 states on daily OFFICIAL close-to-close log returns from data/NIFTY 50_day.csv, 1996-01-02 to 2026-05-19 (7,555 returns). Options settle on the official close, so that is the target. 11 returns are exactly zero; they count as DOWN, the project convention.

WALK-FORWARD: fit on all returns up to 31 Dec of year Y-1 (first fit through 2009), then for every day t of year Y compute the filtered state probabilities from returns up to and including t (forward pass only, no smoothing, no peeking) and forecast r(t+1) as the mixture of the state bell curves weighted by P(state at t+1 | data to t). Refit at each year end. Scored on forecast days t from 2010 to 2026-05-18 (targets r(t+1) up to 2026-05-19), and separately 2015+ and 2024+. The roadmap row says 'walk-forward 2000+'; the brief for this file fixed the first fit at 2009 and scoring from 2010, and that is what is run.

TARGETS: (1) the size band of |r(t+1)|, three bands cut at the 33rd/67th percentiles of |r| over the training years of that fit (so the base-rate shares are about one third each by construction); (2) the sign of r(t+1). Scores are log-loss and Brier, LOWER IS BETTER. Benchmarks for (1): the training base rate, a bell curve N(0, RV20^2) with RV20 = root-mean-square of the last 20 returns, and the same with 60 days. For (2): the training share of up days. The direction gain must also exceed a 20-day block-bootstrap bar (the step-12 idea).

PASS (roadmap row 32): |move| band log-loss beats base rate AND beats RV20 on 2015+ and 2024+; direction log-loss beats base rate by more than the block-bootstrap 95th percentile. Repetitions 200, seed 7.

IMPLEMENTATION: hmmlearn is not installed and nothing may be installed, so Baum-Welch is written from scratch in numpy (log-space forward-backward, EM with a 0.05% floor on state sd, k-means plus 4 seeded random starts of 20 rounds each, best start run to convergence; yearly refits also try last year's fit as a warm start). The docstring at the top of 32_hmm_regimes.py explains the algorithm in plain words.

## What an HMM is, in this project's words

Steps 1-10 built Markov chains on states you can see: today closed UP or DOWN. A hidden Markov model assumes the market sits in one of K regimes you cannot see (calm, wild, ...). The hidden state is the regime; it moves from day to day by an ordinary transition table, exactly like the chains in step 1. The emissions are the daily returns you can see: each regime draws its returns from its own bell curve (own mean and spread). The fitting algorithm never sees the regimes; it infers them from the returns. Because the regimes differ mostly in spread, an HMM on returns alone is a volatility-regime detector, which is why it must beat trailing realised volatility to be worth anything.

## Check 0 - does the hand-written Baum-Welch recover known parameters?

A fake 3,000-day series was generated from a 2-state HMM whose parameters are known exactly, then fitted blind with the same code used on NIFTY below (5 restarts, 21 EM rounds, 1.3 s). Each row is one parameter: 'true' is the value used to generate the data, 'recovered' is what the fit found. True days in each state: calm 2,346, wild 654.

| parameter                |   true |   recovered |
|:-------------------------|-------:|------------:|
| mean, calm state (%/day) |  0.080 |       0.099 |
| sd, calm state (%/day)   |  0.800 |       0.806 |
| mean, wild state (%/day) | -0.050 |      -0.171 |
| sd, wild state (%/day)   |  2.000 |       2.049 |
| P(stay calm)             |  0.970 |       0.974 |
| P(stay wild)             |  0.920 |       0.899 |

The most likely state (smoothed) matched the true hidden state on 2,813/3,000 days (93.8%). The parameters land close to the truth, so the algorithm is doing what the docstring says. Note the recovered means are the least precise: a mean of 0.08%/day inside an 0.8% spread is a small signal even with 2,346 days.

## The fitted states at the final fit (returns through 2025)

This is the fit that forecasts the last scored year. Each row is one hidden state, numbered from calmest (smallest spread) to wildest. 'mean' and 'sd' are that state's bell curve in % per day; 'P(stay)' is the chance of being in the same state tomorrow; 'mean duration' is 1/(1-P(stay)) in trading days; 'long-run share' is the fraction of days the chain spends in that state if run forever (stationary distribution); 'days now' is how many scored days in the final year had this as the most likely filtered state.

K = 2: log-likelihood -11,976.6, 21 EM rounds, best start = warm.

|         |   mean %/day |   sd %/day |   P(stay) |   mean duration (days) |   long-run share % | days now (k/n)   |
|:--------|-------------:|-----------:|----------:|-----------------------:|-------------------:|:-----------------|
| state 1 |        0.096 |      0.859 |     0.983 |                 58.607 |             69.921 | 71/91            |
| state 2 |       -0.073 |      2.237 |     0.960 |                 25.212 |             30.079 | 20/91            |

The hidden chain's transition table for K = 2: row = today's regime, column = tomorrow's, each row sums to 1.

|              |   to state 1 |   to state 2 |
|:-------------|-------------:|-------------:|
| from state 1 |        0.983 |        0.017 |
| from state 2 |        0.040 |        0.960 |

K = 3: log-likelihood -11,749.4, 27 EM rounds, best start = warm.

|         |   mean %/day |   sd %/day |   P(stay) |   mean duration (days) |   long-run share % | days now (k/n)   |
|:--------|-------------:|-----------:|----------:|-----------------------:|-------------------:|:-----------------|
| state 1 |        0.105 |      0.734 |     0.984 |                 64.375 |             46.904 | 47/91            |
| state 2 |        0.035 |      1.369 |     0.969 |                 32.533 |             43.532 | 44/91            |
| state 3 |       -0.202 |      3.135 |     0.934 |                 15.084 |              9.565 | 0/91             |

The hidden chain's transition table for K = 3: row = today's regime, column = tomorrow's, each row sums to 1.

|              |   to state 1 |   to state 2 |   to state 3 |
|:-------------|-------------:|-------------:|-------------:|
| from state 1 |        0.984 |        0.015 |        0.001 |
| from state 2 |        0.017 |        0.969 |        0.014 |
| from state 3 |        0.000 |        0.066 |        0.934 |

## How many states? BIC on the final fit (returns through 2025)

Each row is one model size fitted to the same returns. 'params' is the number of free numbers; 'log-lik' is how well it fits (higher is better); 'BIC' penalises the extra numbers (lower is better). K = 1 is a single bell curve with no regimes at all.

|   K |   params |   log-lik |     BIC | best   |
|----:|---------:|----------:|--------:|:-------|
|   1 |        2 |  -13226.3 | 26470.4 |        |
|   2 |        7 |  -11976.6 | 24015.7 |        |
|   3 |       14 |  -11749.4 | 23623.6 | <--    |

A regime model beating K = 1 by thousands of BIC points only says returns have fat tails and volatility clusters, which everyone knows. It says nothing yet about forecasting; that is what the tables below test.

## Which state dominated each year (walk-forward filtered, no peeking)

K = 2. Each row is one scored year. 'days' is the number of scored days; the 'state k %' columns are the share of days on which state k was the most likely filtered state (k/n in brackets); 'dominant' is the state with the most days; 'realised sd' is that year's actual daily return spread in %, for context. State 1 is always the calmest of that year's fit, so labels are comparable across rows.

|   year |   days | state 1 %      | state 2 %    | dominant   |   realised sd % |
|-------:|-------:|:---------------|:-------------|:-----------|----------------:|
|   2010 |    252 | 98% (247/252)  | 2% (5/252)   | state 1    |           1.020 |
|   2011 |    247 | 89% (219/247)  | 11% (28/247) | state 1    |           1.320 |
|   2012 |    251 | 100% (251/251) | 0% (0/251)   | state 1    |           0.950 |
|   2013 |    250 | 91% (227/250)  | 9% (23/250)  | state 1    |           1.140 |
|   2014 |    244 | 100% (244/244) | 0% (0/244)   | state 1    |           0.800 |
|   2015 |    248 | 94% (234/248)  | 6% (14/248)  | state 1    |           1.030 |
|   2016 |    247 | 96% (237/247)  | 4% (10/247)  | state 1    |           0.950 |
|   2017 |    248 | 100% (248/248) | 0% (0/248)   | state 1    |           0.570 |
|   2018 |    246 | 96% (236/246)  | 4% (10/246)  | state 1    |           0.810 |
|   2019 |    245 | 96% (236/245)  | 4% (9/245)   | state 1    |           0.860 |
|   2020 |    252 | 72% (181/252)  | 28% (71/252) | state 1    |           1.990 |
|   2021 |    248 | 93% (231/248)  | 7% (17/248)  | state 1    |           0.980 |
|   2022 |    248 | 88% (219/248)  | 12% (29/248) | state 1    |           1.090 |
|   2023 |    246 | 100% (246/246) | 0% (0/246)   | state 1    |           0.620 |
|   2024 |    249 | 97% (241/249)  | 3% (8/249)   | state 1    |           0.880 |
|   2025 |    249 | 94% (235/249)  | 6% (14/249)  | state 1    |           0.740 |
|   2026 |     91 | 78% (71/91)    | 22% (20/91)  | state 1    |           1.150 |

K = 3. Each row is one scored year. 'days' is the number of scored days; the 'state k %' columns are the share of days on which state k was the most likely filtered state (k/n in brackets); 'dominant' is the state with the most days; 'realised sd' is that year's actual daily return spread in %, for context. State 1 is always the calmest of that year's fit, so labels are comparable across rows.

|   year |   days | state 1 %      | state 2 %     | state 3 %    | dominant   |   realised sd % |
|-------:|-------:|:---------------|:--------------|:-------------|:-----------|----------------:|
|   2010 |    252 | 76% (191/252)  | 24% (61/252)  | 0% (0/252)   | state 1    |           1.020 |
|   2011 |    247 | 34% (84/247)   | 66% (163/247) | 0% (0/247)   | state 2    |           1.320 |
|   2012 |    251 | 82% (205/251)  | 18% (46/251)  | 0% (0/251)   | state 1    |           0.950 |
|   2013 |    250 | 73% (182/250)  | 27% (68/250)  | 0% (0/250)   | state 1    |           1.140 |
|   2014 |    244 | 99% (241/244)  | 1% (3/244)    | 0% (0/244)   | state 1    |           0.800 |
|   2015 |    248 | 82% (203/248)  | 17% (42/248)  | 1% (3/248)   | state 1    |           1.030 |
|   2016 |    247 | 86% (213/247)  | 14% (34/247)  | 0% (0/247)   | state 1    |           0.950 |
|   2017 |    248 | 100% (248/248) | 0% (0/248)    | 0% (0/248)   | state 1    |           0.570 |
|   2018 |    246 | 89% (218/246)  | 11% (28/246)  | 0% (0/246)   | state 1    |           0.810 |
|   2019 |    245 | 88% (215/245)  | 11% (27/245)  | 1% (3/245)   | state 1    |           0.860 |
|   2020 |    252 | 50% (125/252)  | 38% (96/252)  | 12% (31/252) | state 1    |           1.990 |
|   2021 |    248 | 68% (169/248)  | 32% (79/248)  | 0% (0/248)   | state 1    |           0.980 |
|   2022 |    248 | 55% (136/248)  | 44% (110/248) | 1% (2/248)   | state 1    |           1.090 |
|   2023 |    246 | 100% (246/246) | 0% (0/246)    | 0% (0/246)   | state 1    |           0.620 |
|   2024 |    249 | 90% (223/249)  | 8% (21/249)   | 2% (5/249)   | state 1    |           0.880 |
|   2025 |    249 | 90% (223/249)  | 10% (26/249)  | 0% (0/249)   | state 1    |           0.740 |
|   2026 |     91 | 52% (47/91)    | 48% (44/91)   | 0% (0/91)    | state 1    |           1.150 |

## Test 1 - the size of tomorrow's move: |r(t+1)| in three bands

Period 2010+: 4,061 scored days, 2010-01-04 to 2026-05-18. Each row is one forecaster. 'log-loss' is the average of -log(probability given to the band that happened); 'Brier' is the average squared error over the three band probabilities; both LOWER IS BETTER. The two 'minus' columns are that row's log-loss minus the benchmark's: NEGATIVE means the row beats the benchmark. A forecaster that knows nothing scores the base-rate row (about ln 3 = 1.0986).

| model         |      days |   log-loss |   Brier |   log-loss minus base |   log-loss minus RV20 |
|:--------------|----------:|-----------:|--------:|----------------------:|----------------------:|
| HMM K=2       | 4061.0000 |     1.0514 |  0.6375 |               -0.0472 |                0.0358 |
| HMM K=3       | 4061.0000 |     1.0224 |  0.6215 |               -0.0762 |                0.0068 |
| base rate     | 4061.0000 |     1.0986 |  0.6667 |                0.0000 |                0.0830 |
| RV20 Gaussian | 4061.0000 |     1.0156 |  0.6180 |               -0.0830 |                0.0000 |
| RV60 Gaussian | 4061.0000 |     1.0217 |  0.6229 |               -0.0769 |                0.0061 |

Period 2015+: 2,817 scored days, 2015-01-01 to 2026-05-18. Each row is one forecaster. 'log-loss' is the average of -log(probability given to the band that happened); 'Brier' is the average squared error over the three band probabilities; both LOWER IS BETTER. The two 'minus' columns are that row's log-loss minus the benchmark's: NEGATIVE means the row beats the benchmark. A forecaster that knows nothing scores the base-rate row (about ln 3 = 1.0986).

| model         |      days |   log-loss |   Brier |   log-loss minus base |   log-loss minus RV20 |
|:--------------|----------:|-----------:|--------:|----------------------:|----------------------:|
| HMM K=2       | 2817.0000 |     1.0456 |  0.6339 |               -0.0530 |                0.0387 |
| HMM K=3       | 2817.0000 |     1.0164 |  0.6180 |               -0.0822 |                0.0095 |
| base rate     | 2817.0000 |     1.0986 |  0.6667 |                0.0000 |                0.0917 |
| RV20 Gaussian | 2817.0000 |     1.0069 |  0.6154 |               -0.0917 |                0.0000 |
| RV60 Gaussian | 2817.0000 |     1.0133 |  0.6197 |               -0.0853 |                0.0064 |

Period 2024+: 589 scored days, 2024-01-01 to 2026-05-18. Each row is one forecaster. 'log-loss' is the average of -log(probability given to the band that happened); 'Brier' is the average squared error over the three band probabilities; both LOWER IS BETTER. The two 'minus' columns are that row's log-loss minus the benchmark's: NEGATIVE means the row beats the benchmark. A forecaster that knows nothing scores the base-rate row (about ln 3 = 1.0986).

| model         |     days |   log-loss |   Brier |   log-loss minus base |   log-loss minus RV20 |
|:--------------|---------:|-----------:|--------:|----------------------:|----------------------:|
| HMM K=2       | 589.0000 |     1.0418 |  0.6314 |               -0.0569 |                0.0080 |
| HMM K=3       | 589.0000 |     1.0173 |  0.6182 |               -0.0813 |               -0.0164 |
| base rate     | 589.0000 |     1.0986 |  0.6667 |                0.0000 |                0.0649 |
| RV20 Gaussian | 589.0000 |     1.0337 |  0.6318 |               -0.0649 |                0.0000 |
| RV60 Gaussian | 589.0000 |     1.0314 |  0.6307 |               -0.0672 |               -0.0023 |

## Test 1b - calibration: predicted band vs realised band

One table per forecaster, all 4,061 scored days (2010+). Row = the band the forecaster gave the highest probability to; columns = the band that actually happened, as k/n where n is the number of days in that row. A useful forecaster has its diagonal cells well above one third; the base rate is left out because it always predicts the same band.

HMM K=2:

| predicted   | realised small   | realised medium   | realised large   |   days |
|:------------|:-----------------|:------------------|:-----------------|-------:|
| small       | 0/0              | 0/0               | 0/0              |      0 |
| medium      | 1736/3685 (47%)  | 1365/3685 (37%)   | 584/3685 (16%)   |   3685 |
| large       | 110/376 (29%)    | 113/376 (30%)     | 153/376 (41%)    |    376 |

The 'small' row is 0/0 because this forecaster never makes that band its most likely one. Its calmest state has sd about 0.95% (median over the yearly fits) while the small band is |r| below about 0.46%, so even the calm state's bell curve puts more weight on 'medium' than on 'small'. With only two states the calm one is too wide; that is what K = 3 fixes.

HMM K=3:

| predicted   | realised small   | realised medium   | realised large   |   days |
|:------------|:-----------------|:------------------|:-----------------|-------:|
| small       | 1432/2839 (50%)  | 1045/2839 (37%)   | 362/2839 (13%)   |   2839 |
| medium      | 186/486 (38%)    | 201/486 (41%)     | 99/486 (20%)     |    486 |
| large       | 228/736 (31%)    | 232/736 (32%)     | 276/736 (38%)    |    736 |

RV20 Gaussian:

| predicted   | realised small   | realised medium   | realised large   |   days |
|:------------|:-----------------|:------------------|:-----------------|-------:|
| small       | 1296/2546 (51%)  | 941/2546 (37%)    | 309/2546 (12%)   |   2546 |
| medium      | 391/984 (40%)    | 362/984 (37%)     | 231/984 (23%)    |    984 |
| large       | 159/531 (30%)    | 175/531 (33%)     | 197/531 (37%)    |    531 |

RV60 Gaussian:

| predicted   | realised small   | realised medium   | realised large   |   days |
|:------------|:-----------------|:------------------|:-----------------|-------:|
| small       | 1186/2359 (50%)  | 874/2359 (37%)    | 299/2359 (13%)   |   2359 |
| medium      | 498/1221 (41%)   | 452/1221 (37%)    | 271/1221 (22%)   |   1221 |
| large       | 162/481 (34%)    | 152/481 (32%)     | 167/481 (35%)    |    481 |

## Test 1c - block-bootstrap bar for the |move| gain (information only, not part of the pass rule)

The forecasts are held fixed and the realised bands are resampled in circular 20-day blocks (200 reps, seed 7), so each forecast lines up with the wrong day while the clustering of the outcomes is kept. Each row is one forecaster and period; 'real gain' is base-rate log-loss minus the row's log-loss (positive = better than base); 'noise 95th pct' is the gain that misalignment alone reached in 5% of reps; 'clears bar' says whether the real gain exceeds it.

|                            |   days |   real gain |   noise mean |   noise 95th pct | clears bar   |
|:---------------------------|-------:|------------:|-------------:|-----------------:|:-------------|
| ('2010+', 'HMM K=2')       |   4061 |      0.0472 |       0.0181 |           0.0245 | yes          |
| ('2010+', 'HMM K=3')       |   4061 |      0.0762 |       0.0252 |           0.0371 | yes          |
| ('2010+', 'RV20 Gaussian') |   4061 |      0.0830 |      -0.0321 |          -0.0063 | yes          |
| ('2010+', 'RV60 Gaussian') |   4061 |      0.0769 |      -0.0059 |           0.0153 | yes          |
| ('2015+', 'HMM K=2')       |   2817 |      0.0530 |       0.0185 |           0.0265 | yes          |
| ('2015+', 'HMM K=3')       |   2817 |      0.0822 |       0.0280 |           0.0409 | yes          |
| ('2015+', 'RV20 Gaussian') |   2817 |      0.0917 |      -0.0331 |           0.0019 | yes          |
| ('2015+', 'RV60 Gaussian') |   2817 |      0.0853 |      -0.0102 |           0.0203 | yes          |
| ('2024+', 'HMM K=2')       |    589 |      0.0569 |       0.0191 |           0.0358 | yes          |
| ('2024+', 'HMM K=3')       |    589 |      0.0813 |       0.0403 |           0.0697 | yes          |
| ('2024+', 'RV20 Gaussian') |    589 |      0.0649 |      -0.0105 |           0.0500 | yes          |
| ('2024+', 'RV60 Gaussian') |    589 |      0.0672 |       0.0207 |           0.0804 | no           |

## Test 2 - the direction of tomorrow's move: P(up) from the HMM vs the base rate

Each row is one forecaster and period. 'P(up) mean' is the average probability of an up day the forecaster gave; 'accuracy' is how often the side it favoured was right (k/n); 'log-loss' is the two-outcome version (lower is better; a coin is 0.6931); 'gain vs base' is base log-loss minus the row's (positive = better); 'noise 95th pct' is the gain reached by 5% of 200 runs in which the realised signs were resampled in circular 20-day blocks with the forecasts held fixed (seed 7); 'clears bar' is the pass test. The RV Gaussians are centred on zero, so they say P(up) = 0.5 and are not direction forecasters.

|                        |   days |   P(up) mean | accuracy          |   log-loss |   gain vs base |   noise 95th pct | clears bar   |
|:-----------------------|-------:|-------------:|:------------------|-----------:|---------------:|-----------------:|:-------------|
| ('2010+', 'HMM K=2')   |   4061 |      0.53721 | 2137/4061 (52.6%) |    0.69196 |       -0.00094 |          0.00035 | no           |
| ('2010+', 'HMM K=3')   |   4061 |      0.54741 | 2158/4061 (53.1%) |    0.69299 |       -0.00197 |          0.00025 | no           |
| ('2010+', 'base rate') |   4061 |      0.53198 | 2168/4061 (53.4%) |    0.69102 |        0.00000 |        nan       | -            |
| ('2015+', 'HMM K=2')   |   2817 |      0.53788 | 1486/2817 (52.8%) |    0.69141 |       -0.00095 |          0.00062 | no           |
| ('2015+', 'HMM K=3')   |   2817 |      0.54618 | 1504/2817 (53.4%) |    0.69206 |       -0.00160 |          0.00084 | no           |
| ('2015+', 'base rate') |   2817 |      0.53236 | 1514/2817 (53.7%) |    0.69046 |        0.00000 |        nan       | -            |
| ('2024+', 'HMM K=2')   |    589 |      0.53885 | 299/589 (50.8%)   |    0.69491 |       -0.00252 |          0.00163 | no           |
| ('2024+', 'HMM K=3')   |    589 |      0.54943 | 305/589 (51.8%)   |    0.69671 |       -0.00432 |          0.00198 | no           |
| ('2024+', 'base rate') |    589 |      0.53481 | 308/589 (52.3%)   |    0.69239 |        0.00000 |        nan       | -            |

Reminder from step 2: the official close is a 30-minute average, which inflates day-to-day return correlation by construction. Any direction gain on official-close returns must be re-checked on tradeable prices (the step-2 procedure) before it is believed.

## Fit log (one row per walk-forward refit)

Each row is one refit: the last year of training data, the number of states, training days, the fitted log-likelihood, how many EM rounds it took (20 short rounds plus the rounds to convergence), and which of the starts won ('warm' = last year's fit).

|           |   train days |   log-lik |   EM rounds | best start   |
|:----------|-------------:|----------:|------------:|:-------------|
| (2009, 2) |         3493 |   -6524.4 |          23 | random2      |
| (2009, 3) |         3493 |   -6449.6 |          43 | random2      |
| (2010, 2) |         3745 |   -6894.7 |          21 | warm         |
| (2010, 3) |         3745 |   -6809.4 |          34 | warm         |
| (2011, 2) |         3992 |   -7325.9 |          21 | random2      |
| (2011, 3) |         3992 |   -7236.2 |          21 | warm         |
| (2012, 2) |         4243 |   -7681.3 |          21 | warm         |
| (2012, 3) |         4243 |   -7584.8 |          21 | warm         |
| (2013, 2) |         4493 |   -8062.1 |          21 | warm         |
| (2013, 3) |         4493 |   -7963.0 |          21 | warm         |
| (2014, 2) |         4737 |   -8374.6 |          22 | random1      |
| (2014, 3) |         4737 |   -8261.5 |          31 | warm         |
| (2015, 2) |         4985 |   -8729.0 |          21 | random2      |
| (2015, 3) |         4985 |   -8613.9 |          21 | warm         |
| (2016, 2) |         5232 |   -9072.3 |          21 | warm         |
| (2016, 3) |         5232 |   -8951.2 |          21 | warm         |
| (2017, 2) |         5480 |   -9340.8 |          21 | warm         |
| (2017, 3) |         5480 |   -9197.4 |          34 | random4      |
| (2018, 2) |         5726 |   -9646.6 |          21 | warm         |
| (2018, 3) |         5726 |   -9492.1 |          30 | random3      |
| (2019, 2) |         5971 |   -9953.6 |          21 | warm         |
| (2019, 3) |         5971 |   -9793.7 |          23 | warm         |
| (2020, 2) |         6223 |  -10415.2 |          21 | warm         |
| (2020, 3) |         6223 |  -10237.2 |          34 | random3      |
| (2021, 2) |         6471 |  -10756.3 |          21 | warm         |
| (2021, 3) |         6471 |  -10569.8 |          27 | warm         |
| (2022, 2) |         6719 |  -11126.6 |          21 | warm         |
| (2022, 3) |         6719 |  -10934.0 |          44 | random3      |
| (2023, 2) |         6965 |  -11389.6 |          21 | warm         |
| (2023, 3) |         6965 |  -11179.0 |          31 | warm         |
| (2024, 2) |         7214 |  -11692.4 |          21 | warm         |
| (2024, 3) |         7214 |  -11478.0 |          27 | warm         |
| (2025, 2) |         7463 |  -11976.6 |          21 | warm         |
| (2025, 3) |         7463 |  -11749.4 |          27 | warm         |

## Verdict

1. HMM K=2, |move| band: FAIL (beats base 2015+: yes, beats RV20 2015+: NO, beats base 2024+: yes, beats RV20 2024+: NO).

2. HMM K=2, direction: FAIL (2015+: gain -0.00095 vs bar 0.00062 -> NO, 2024+: gain -0.00252 vs bar 0.00163 -> NO).

3. HMM K=3, |move| band: FAIL (beats base 2015+: yes, beats RV20 2015+: NO, beats base 2024+: yes, beats RV20 2024+: yes).

4. HMM K=3, direction: FAIL (2015+: gain -0.00160 vs bar 0.00084 -> NO, 2024+: gain -0.00432 vs bar 0.00198 -> NO).

5. Overall: FAIL. Roadmap row 32 needs one K to pass both the |move| test (beat base rate AND RV20 on 2015+ and 2024+) and the direction test (beat base rate by more than the block-bootstrap bar on both periods).

6. Plainly: an HMM on returns is a volatility-regime detector. On 2015+ the best HMM (HMM K=3) scores 1.0164 against base rate 1.0986 and RV20 1.0069; on 2024+ it scores 1.0173 against 1.0986 and 1.0337. Beating the base rate but not RV20 means the model has rediscovered that volatility clusters, which a 20-day average already knows, and adds nothing.

7. Against RV20 in detail: HMM K=2 minus RV20: 2015+ +0.0387 (worse), 2024+ +0.0080 (worse); HMM K=3 minus RV20: 2015+ +0.0095 (worse), 2024+ -0.0164 (better). For scale, the two trivial benchmarks RV20 and RV60 differ from each other by at most 0.0064 in these periods. A win that shows up in one period and not the other is not a consistent edge; the pass rule asks for both.

Deterministic: seed 7 drives every random start and every bootstrap; re-running reproduces this file exactly.
