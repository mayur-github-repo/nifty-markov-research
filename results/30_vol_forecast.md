# Step 30 - volatility forecast for premium selling

## What this step tests, fixed in advance

Data: NIFTY 50 OFFICIAL daily closes from data/NIFTY 50_day.csv, and India VIX daily closes from Yahoo (^INDIAVIX, snapshot data/INDIA
VIX_yahoo_daily.csv: 4,539 rows, 2008-03-03 to 2026-09-10). Returns and the target are computed on the full NIFTY calendar first; the VIX is
then joined on date and days with no VIX print are dropped as forecast rows only (48 NIFTY days since 2008-03-03 had no VIX print; 293 days
predate the VIX), so no close-to-close return is ever stretched across a missing day. The target is the OFFICIAL close-to-close move because
index options settle on the official close, not on the last traded print.

Target: |r(t+1)|, the size of tomorrow's official close-to-close % move, cut into three bands (small / medium / large) at the 33rd and 67th
percentiles of TRAIN. Features known at today's close: log VIX(t); the 5-day VIX change log(VIX(t)/VIX(t-5)), five VIX prints back; log RV20
and log RV5 (std of r over the trailing 20 and 5 days); |r(t)|; |session(t)| = |close/open - 1| from the same daily file.

Models, all fit on TRAIN only: (a) base rate; (b) VIX-alone: multinomial logistic on log VIX; (c) RV20-alone: multinomial logistic on log
RV20; (d) full: multinomial logistic on all six features; (e) lookup: VIX tercile -> band frequencies k/n. Neither sklearn nor statsmodels
is installed, so the logistic models are a plain numpy softmax (reference class 'small', features standardised on TRAIN, L2 weight 0.001 on
non-intercept coefficients, fixed in advance, not tuned) minimised with scipy L-BFGS and an analytic gradient.

Split: TRAIN 2010-01-04 to 2023-12-29 (3,438 days); TEST 2024-01-02 to 2026-05-18 (580 days; the last forecast day is the day before the
daily file ends, because the file's last close is that day's realised outcome). Scoring on TEST: log-loss and Brier (lower is better), each
model against the base rate; paired bootstrap of the per-day log-loss difference, 2,000 draws, seed 7.

Trade: 1-day short ATM straddle (K = S(t)) priced by Black-Scholes with sigma = VIX(t)/100, T = 1/252, r = 6.5%, q = 1.2%. Because K = S(t),
the payoff at expiry divided by S(t) is exactly |r(t+1)|, so P&L in % of spot = premium - |r(t+1)| - 0.20% (0.10% per leg, two legs).
Variants: (1) constant size every TEST day; (2) trade only when the VIX-alone model puts its highest probability on 'small'; (3) same with
the full model; (4) same with RV20-alone. Untraded days count 0.

PASS rule (roadmap row 30): the full forecast beats the base rate AND VIX-alone AND RV20-alone by log-loss on TEST, AND variant (3) adds
total net over variant (2) on TEST. A positive result for variant (1) is the variance risk premium, not forecast skill.

Caveats stated up front: NIFTY options expire weekly, so a fresh 1-day ATM straddle every day is a pricing construct, not a product; and the
VIX is a 30-day implied vol used here to price a 1-day option, which ignores the term structure. Both affect every variant equally, so the
comparison between variants still stands.

## Band cuts and base rates

One row per band. 'range' is the size of the next-day official move that lands in the band, cut on TRAIN at 0.347% and 0.839%; the TRAIN and
TEST columns are how many days fell in each band, as k/n. If TEST volatility differs from TRAIN the TEST shares drift away from one third;
that drift is itself information the base rate cannot use.

| band   | range            | TRAIN days        | TEST days       |
|:-------|:-----------------|:------------------|:----------------|
| small  | 0 to 0.347%      | 1146/3438 (33.3%) | 230/580 (39.7%) |
| medium | 0.347% to 0.839% | 1146/3438 (33.3%) | 202/580 (34.8%) |
| large  | above 0.839%     | 1146/3438 (33.3%) | 148/580 (25.5%) |

## Lookup (e): VIX tercile -> next-day move band, raw counts

One row per VIX tercile (cuts on TRAIN VIX: 15.22 and 19.36). Each band column is how many days in that tercile were followed by a small /
medium / large official move, as k/n. TRAIN first, then TEST with the same VIX cuts; a TEST row with mostly 'small' days is a calm regime,
and the base rate cannot see it.

TRAIN:

| VIX tercile          |   days | next small       | next medium      | next large       |
|:---------------------|-------:|:-----------------|:-----------------|:-----------------|
| VIX <= 15.22         |   1147 | 483/1147 (42.1%) | 434/1147 (37.8%) | 230/1147 (20.1%) |
| 15.22 < VIX <= 19.36 |   1146 | 376/1146 (32.8%) | 403/1146 (35.2%) | 367/1146 (32.0%) |
| VIX > 19.36          |   1145 | 287/1145 (25.1%) | 309/1145 (27.0%) | 549/1145 (47.9%) |

TEST:

| VIX tercile          |   days | next small      | next medium     | next large     |
|:---------------------|-------:|:----------------|:----------------|:---------------|
| VIX <= 15.22         |    408 | 176/408 (43.1%) | 153/408 (37.5%) | 79/408 (19.4%) |
| 15.22 < VIX <= 19.36 |    124 | 43/124 (34.7%)  | 41/124 (33.1%)  | 40/124 (32.3%) |
| VIX > 19.36          |     48 | 11/48 (22.9%)   | 8/48 (16.7%)    | 29/48 (60.4%)  |

## Full model: fitted coefficients (standardised features)

One row per feature. The two columns are the log-odds change of 'medium' and of 'large' relative to 'small' for a one-standard-deviation
rise in the feature, fitted on TRAIN. Positive means the feature pushes tomorrow's move towards that band. Reported so the reader can see
which inputs the full model actually leans on.

| feature        |   medium vs small |   large vs small |
|:---------------|------------------:|-----------------:|
| log VIX        |            +0.028 |           +0.414 |
| VIX 5d change  |            +0.066 |           +0.080 |
| log RV20       |            +0.056 |           +0.271 |
| log RV5        |            +0.048 |           +0.038 |
| abs r(t)       |            -0.091 |           -0.139 |
| abs session(t) |            +0.033 |           +0.115 |

Optimiser converged: VIX-alone True, RV20-alone True, full True.

## Scoring on TEST: log-loss and Brier against the base rate

One row per model. 'TRAIN log-loss' is in-sample (the fit saw these days) and is shown only for reference; the TEST columns are the honest
ones. Log-loss is the mean of -ln(probability given to the band that happened); Brier is the mean squared distance between the probability
vector and the outcome; both are errors, LOWER IS BETTER. 'vs base' is TEST log-loss minus the base-rate row: negative = better than base.
The base rate gives about 1/3 to each band, so its log-loss is close to ln 3 = 1.0986 by construction.

| model              |   TRAIN log-loss |   TEST log-loss |   TEST Brier |   vs base | beats base   |
|:-------------------|-----------------:|----------------:|-------------:|----------:|:-------------|
| base rate          |           1.0986 |          1.0986 |       0.6667 |   +0.0000 | no           |
| VIX-tercile lookup |           1.0682 |          1.0538 |       0.6381 |   -0.0448 | YES          |
| VIX-alone          |           1.0608 |          1.0476 |       0.6357 |   -0.0510 | YES          |
| RV20-alone         |           1.0666 |          1.0773 |       0.6551 |   -0.0213 | YES          |
| full               |           1.0576 |          1.0501 |       0.6372 |   -0.0485 | YES          |

## How big a log-loss gain is meaningful at this sample size

One row per comparison. The per-day log-loss difference (first model minus second) is resampled with replacement over the 580 TEST days,
2,000 draws, seed 7. 'mean' is the observed mean difference (negative = first model better), 'SE' its bootstrap standard error, and the 2.5%
/ 97.5% columns are the 95% interval. A gain whose interval includes zero is indistinguishable from no gain.

| comparison                 |    mean |     SE |    2.5% |   97.5% |
|:---------------------------|--------:|-------:|--------:|--------:|
| full minus VIX-alone       | +0.0025 | 0.0033 | -0.0037 | +0.0089 |
| full minus RV20-alone      | -0.0272 | 0.0067 | -0.0409 | -0.0141 |
| full minus base rate       | -0.0485 | 0.0107 | -0.0683 | -0.0273 |
| VIX-alone minus base rate  | -0.0510 | 0.0106 | -0.0716 | -0.0301 |
| RV20-alone minus base rate | -0.0213 | 0.0102 | -0.0408 | -0.0019 |

At n = 580 TEST days the bootstrap SE of the full-minus-VIX log-loss difference is 0.0033, so a gain smaller than about 0.006 in log-loss
(the interval half-width) cannot be told from zero here.

## Calibration on TEST: what happened when each model called a band

One table per model. A row is the band the model gave its highest probability; the three 'realised' columns are how often each band actually
happened on those days, as k/n. A useful model has the diagonal cell (predicted small -> realised small, and so on) well above one third. A
model that never calls a band shows 0 days for it.

VIX-alone:

| predicted band   |   days | realised small   | realised medium   | realised large   |
|:-----------------|-------:|:-----------------|:------------------|:-----------------|
| small            |    470 | 201/470 (42.8%)  | 174/470 (37.0%)   | 95/470 (20.2%)   |
| medium           |     31 | 9/31 (29.0%)     | 9/31 (29.0%)      | 13/31 (41.9%)    |
| large            |     79 | 20/79 (25.3%)    | 19/79 (24.1%)     | 40/79 (50.6%)    |

RV20-alone:

| predicted band   |   days | realised small   | realised medium   | realised large   |
|:-----------------|-------:|:-----------------|:------------------|:-----------------|
| small            |    362 | 157/362 (43.4%)  | 132/362 (36.5%)   | 73/362 (20.2%)   |
| medium           |     45 | 12/45 (26.7%)    | 18/45 (40.0%)     | 15/45 (33.3%)    |
| large            |    173 | 61/173 (35.3%)   | 52/173 (30.1%)    | 60/173 (34.7%)   |

full:

| predicted band   |   days | realised small   | realised medium   | realised large   |
|:-----------------|-------:|:-----------------|:------------------|:-----------------|
| small            |    353 | 155/353 (43.9%)  | 128/353 (36.3%)   | 70/353 (19.8%)   |
| medium           |    127 | 45/127 (35.4%)   | 45/127 (35.4%)    | 37/127 (29.1%)   |
| large            |    100 | 30/100 (30.0%)   | 29/100 (29.0%)    | 41/100 (41.0%)   |

## Implied vs realised: the variance risk premium on its own

One row per statistic, TRAIN and TEST columns. 'mean VIX / sqrt(252)' is the daily move the VIX implies; 'std of r' is the like-for-like
realised figure; 'mean abs r(t+1)' is what a straddle actually pays out (about 0.80 x std for normal moves); 'mean BS straddle premium' is
what the short seller collects per day before cost. The gap between premium and mean abs r is the variance risk premium: it is earned by
selling every day with no forecast at all, so a positive constant-size result below is NOT forecast skill.

| statistic                                 |   TRAIN |    TEST |
|:------------------------------------------|--------:|--------:|
| mean VIX (annual %)                       | 18.3312 | 14.4494 |
| mean VIX / sqrt(252) (daily %)            |  1.1548 |  0.9102 |
| std of r (daily %)                        |  1.0652 |  0.8773 |
| mean abs r(t+1) (daily %)                 |  0.7511 |  0.6191 |
| mean BS straddle premium (% of spot)      |  0.9214 |  0.7263 |
| premium minus mean abs r, before cost (%) |  0.1703 |  0.1073 |

## Short 1-day ATM straddle on TEST, cost 0.10% per leg

One column per sizing variant, one row per statistic, all on the TEST calendar. 'days traded' is k/n of TEST days on which the variant sold
the straddle; 'mean gross' and 'mean net' are the average P&L per traded day in % of spot, before and after the two-leg cost; 't (net)' is
mean net over its standard error; 'hit rate' is traded days with net > 0, as k/n; 'total net' sums every traded day; 'max drawdown' is the
largest fall of the cumulative net curve from its peak; 'worst day' is the single worst net day.

| statistic          | (1) constant     | (2) VIX-alone says small   | (3) full says small   | (4) RV20-alone says small   |
|:-------------------|:-----------------|:---------------------------|:----------------------|:----------------------------|
| days traded        | 580/580 (100.0%) | 470/580 (81.0%)            | 353/580 (60.9%)       | 362/580 (62.4%)             |
| mean gross %       | +0.1073          | +0.1330                    | +0.1070               | +0.1302                     |
| mean net %         | -0.0927          | -0.0670                    | -0.0930               | -0.0698                     |
| t (net)            | -3.8703          | -3.1246                    | -3.1785               | -2.7633                     |
| hit rate (net > 0) | 303/580 (52.2%)  | 251/470 (53.4%)            | 184/353 (52.1%)       | 189/362 (52.2%)             |
| total net %        | -53.7702         | -31.5004                   | -32.8281              | -25.2501                    |
| max drawdown %     | 56.13            | 31.74                      | 33.05                 | 26.21                       |
| worst day net %    | -5.0769          | -2.7516                    | -5.0769               | -2.2179                     |

Reference, TRAIN in-sample, constant size only: mean gross +0.1703%, mean net -0.0297% per day over 3,438 days. The forecast-sized variants
are not shown on TRAIN because the models were fit there.

## Verdict

1. Data: India VIX 2008-03-03 to 2026-09-10 (^INDIAVIX); TRAIN 3,438 days, TEST 580 days; band cuts 0.347% / 0.839%.

2. TEST log-loss: base 1.0986, lookup 1.0538, VIX-alone 1.0476, RV20-alone 1.0773, full 1.0501.

3. Full minus VIX-alone log-loss: +0.0025, 95% bootstrap interval [-0.0037, +0.0089]; gains below 0.006 are noise at n = 580.

4. PASS: full beats base rate by TEST log-loss (1.0501 vs 1.0986).

5. FAIL: full beats VIX-alone by TEST log-loss (1.0501 vs 1.0476).

6. PASS: full beats RV20-alone by TEST log-loss (1.0501 vs 1.0773).

7. FAIL: full-sized straddle total net -32.83% vs VIX-sized -31.50% on TEST (constant size -53.77%, RV20-sized -25.25%). Read with care: per traded day the full model made -0.0930% vs -0.0670% for VIX-alone, on 353/580 (60.9%) vs 470/580 (81.0%) days, so a smaller total loss here means fewer days traded, not better days.

8. Cost: every variant is negative after 0.20% per straddle. Constant-size gross is +0.1073% per day, so the round trip must cost under about 0.054% per leg before even the plain variance premium clears cost on TEST.

9. Implied vs realised on TEST: premium 0.7263% vs mean |r| 0.6191% per day (gap +0.1073% before cost, -0.0927% after); this gap is the variance risk premium and is available with no forecast.

10. OVERALL FAIL: roadmap row 30's pre-registered bar is not cleared; the parts that fail are marked FAIL above. Line 7 compares two losing strategies, so whichever way it falls it is about days traded, not skill. Do not tune the features or the L2 weight to rescue it.
