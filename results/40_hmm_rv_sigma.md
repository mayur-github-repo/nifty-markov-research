Is it working after cost? NO. As a forecaster of tomorrow's move size the two-input HMM beats base rate, RV20, intraday RV in both periods,
but not India VIX (2020+: HMM 1.0525, India VIX 1.0434; lower is better). As the sigma that places row 77's strikes at India VIX's average
distance it made Rs 113 a lot a week less than the published strangle (t -2.12, +2 needed) over 329 weeks: Rs +886 a week, worst run Rs
34,813 a lot.

# Row 40 (amended) - the two-input HMM as a forecaster and as the sigma that places row 77's strikes

Terms are explained in plain words in GLOSSARY.md. Rupee figures are after the discount broker's charges and row 77's spread, per lot of 65 units.

What was tested. Row 32's hidden Markov model saw one number a day, the return, and turned out to know no more than a 20-day average. This
model sees two: the return and how much the index churned inside the day (realised volatility from 15-minute bars), and gives the day a
market switches state its own behaviour. It is graded twice: as a forecaster of tomorrow's move size, against India VIX and three simpler
rules, and as the sigma that places the Monday-to-Friday strangle's strikes, against the published India VIX rule.

## The row, as registered (printed as written)

```
| 40 | HMM WITH INTRADAY REALISED VOLATILITY AS A SECOND OBSERVATION, USED AS THE SIGMA THAT PLACES ROW 77'S STRIKES
(AMENDED 2026-10-15 at the owner's request, before any two-input model was fitted or any of its forecasts was lined up
with a return or a trade; the amendment follows research/baum-papers-read.md sections 5 and 6; known beforehand: row
32's univariate results, the trade results of rows 77 and 79, row 80's switch result, and the realised-volatility facts
in that file's section 5.0. WAS: file 32's bivariate HMM at K = 2 and 3 plus b_ij(k) at K = 2, walk-forward 2010+, gate
on RV20 and direction) | MODEL: the tied transition-dependent bivariate HMM of research/baum-papers-read.md 5.4 at K =
3: hidden pair-state Z_t = (X_(t-1), X_t), transitions masked and tied ((i,j) to (j,l) with probability a_jl), first-day
pair probability pi_i a_ij; daily observation y_t = (official close-to-close log return in percent, natural log of that
day's realised volatility in percent from 15-minute closes inside the session: the 24 bar-to-bar log differences, never
across the overnight gap); emissions bivariate Gaussian, one for each stay pair (i,i) and ONE shared by every switch
pair (i not j); full covariance, eigenvalues floored at 0.0025 (row 32's 0.05 floor squared), absolute correlation at
most 0.99; 28 free parameters. A day without its 25 bars keeps its place in the chain with log-emission 0 for every
pair-state and adds no emission weight. FIT: Baum-Welch on the pair-states; starts = 2-D k-means on standardised
coordinates plus 4 seeded random starts, 20 rounds each, the best run to convergence (tolerance 1e-4, at most 300
rounds), plus last year's fit as a warm start; sticky 0.9 diagonal at start; seed 7; base states relabelled by the
return variance of their stay emission, calmest first. WALK-FORWARD: first fit on 2015-01-09 to 2019-12-31, refit at
each year end on everything before; forward filter only. FORECASTS at day t's close: (i) tomorrow's return, the mixture
over pair-states (i,j) weighted P(X_t = i given data to t) x a_ij, return coordinate only; (ii) the variance of the log
return from t's close to an expiry N trading days ahead, the sum over h = 1..N of each day's predictive mixture variance
(cross-day covariance ignored). BASELINES, each a zero-mean bell curve whose scale c is fitted on that fit's training
years so standardised returns have unit variance: India VIX (sd = VIX/100 x sqrt(calendar days/365)), RV20 (root mean
square of the last 20 daily returns), intraday RV alone (that day's realised volatility); and the training base rate.
STRIKES: row 77 exactly ('always trade': next week's put and call sold at the week's first close at 1.5 sigma, nearest
traded strike, bought back at the week's last close, Black-Scholes at India VIX x 1.25 for a buyback strike outside the
stored band), with sigma to expiry from the HMM instead of India VIX, LEVEL-MATCHED: multiplied by one constant fixed on
the Mondays of 2015-2019 (row 76's pseudo-expiry calendar for the horizon; the first fit's filter for the HMM) so its
average equals India VIX's average sigma on those Mondays, so the two rules differ only in how sigma moves from week to
week. Reported, not graded: the same for RV20 and intraday RV, level-matched the same way, and for the HMM unscaled |
data/NIFTY 50_15minute.csv (full days 2015-01-09 to 2026-05-18) and after it 15-minute closes built from the Dhan one-
minute spot (dhan_loader.load_spot(), to 2026-07-24), validated against the 15-minute file on their 2025-01 to 2026-05
overlap before use; returns as row 76's load_close; data/INDIA VIX_yahoo_daily.csv; real option prices
data/options/nifty_daily_panel.csv.gz | fit through 2019, refit yearly; SCORED 2020-01-01 to 2026-07-24 and 2024-01-01
to 2026-07-24, where intraday data ends; strangle weeks with entries 2020-01-06 to 2026-07-20 | the forecast has none;
the strangle pays row 77's own cost (costs.option_round_trip on each leg plus Rs 0.05 a unit half-spread on sale and
buyback; lot of 65) | BOTH (1) FORECAST: tomorrow's return-band log-loss (row 32's three bands, cut on each fit's
training years) below every baseline (base rate, India VIX, RV20, intraday RV alone) on 2020+ AND on 2024+; AND (2)
TRADE: the HMM-placed strangle's after-cost profit minus the published VIX-placed strangle's on the same weeks, week by
week, above zero with a plain luck-wobble above 2 on the paired weekly differences (month-block bootstrap reported
beside). Reported, not graded: direction as row 32; BIC of the tied K = 3 model against a plain bivariate K = 3
(bivariate against bivariate only); the strangles by half (2020-2023, 2024 on), worst week, worst run and share of weeks
breached; STEP ZERO before any scored week is priced: the paired weekly difference's spread on the 2019 weeks (inside
the fit years) and the smallest average difference the scored weeks could show at t 2 | Dhan check: log RV correlates
1.0000 with the 15-minute file on 339 common days, median log ratio 0.0000; data facts match research/baum-papers-
read.md (median RV 0.52%, log mean -0.63, spread 0.44, return-log RV correlation -0.19); 17 of 2,858 days carry no
observation. Synthetic recovery check passed (a fake 3,000-day tied model refitted blind, true state matched on 96.8% of
days). FORECAST, tomorrow's return-band log-loss, 2020+ (1,629 days) / 2024+ (635): HMM 1.0525 / 1.0803; India VIX
1.0434 / 1.0655; RV20 1.0630 / 1.1014; intraday RV alone 1.0754 / 1.1127; base rate 1.0985 / 1.0986. The HMM beats the
base rate, RV20 and intraday RV in both periods (row 32's model could not beat RV20 in both) but loses to India VIX in
both: part (1) fails. Direction 0.6956 against the base rate's 0.6901, worse. TRADE: level-matching constants on 252
Mondays of 2015-2019: HMM 1.151, RV20 1.164, intraday RV 1.793; step zero: weekly difference sd Rs 635 on 47 weeks of
2019, so about Rs 70 a week was visible; tie-out: the VIX-placed strangle equals row 77's published result on all 329
weeks. HMM-placed minus VIX-placed: Rs -113 a lot a week, t -2.12 (month-block -2.26), Friday beyond a sold strike in
2.7% of weeks against 1.5%; HMM-placed Rs +886 a week (t 4.97), worst run 34,813, against VIX-placed +1,000 (t 5.63),
33,829. Beside: RV20 -69 (t -1.27), intraday RV -85 (t -1.21), HMM unscaled +26 (t +0.44; closer strikes, worst run
39,372). BIC prefers the plain two-input K = 3 to the tied one (3,500.9 against 3,530.2 through 2019; 8,577.0 against
8,600.7 through 2025) | FAIL (2026-10-15, results/40_hmm_rv_sigma.md): a better forecaster than every price-based rule,
still worse than India VIX, and worse than India VIX at placing strikes, beyond luck in the wrong direction |
```

## Step one: the second observation, and the Dhan check

Realised volatility comes from data/NIFTY 50_15minute.csv: 2,794 full days (25 bars) to 2026-05-18. After that it is built the same way from
the broker Dhan's one-minute index file, which was first checked against the 15-minute file on the 339 days both cover: the log realised
volatility of the two correlates 1.0000 and their median log ratio is +0.0000, inside the rule fixed before the check (0.95 and 0.05). Of
2,858 trading days from 2015-01-09 to 2026-07-24, 17 lack a full day of bars and carry no observation.

Sanity against research/baum-papers-read.md's targets (median 0.52%, log mean -0.63, log spread 0.44): median 0.52%, log mean -0.63, log
spread 0.44; correlation of return with log RV -0.19.

## The fitted model

One row is one yearly refit: the years it saw, its log-likelihood, the rounds it took and which start won. BIC is shown only against the
plain two-input model with no switch emission, fitted on the same years, as research/baum-papers-read.md requires (bivariate against
bivariate only); lower is better.

|   fit through |   days |   log-lik |   rounds | start   |   BIC, tied K = 3 (28) |   BIC, plain K = 3 (23) |
|--------------:|-------:|----------:|---------:|:--------|-----------------------:|------------------------:|
|          2019 |  1,228 | -1665.500 |       32 | random4 |               3530.200 |                3500.900 |
|          2020 |  1,480 | -2297.300 |       45 | random3 |               4799.000 |                 nan     |
|          2021 |  1,728 | -2668.000 |       53 | warm    |               5544.800 |                 nan     |
|          2022 |  1,976 | -3081.000 |       25 | warm    |               6374.400 |                 nan     |
|          2023 |  2,222 | -3360.600 |       36 | warm    |               6937.000 |                 nan     |
|          2024 |  2,471 | -3822.300 |       45 | random4 |               7863.400 |                 nan     |
|          2025 |  2,720 | -4189.600 |       33 | random4 |               8600.700 |                8577.000 |

The last fit (through 2025). One row is one emission: the three stay states, calmest first, and the one shared by every switch day. 'return
sd' and 'log RV mean' describe the bell curve; 'stay' is the chance of staying in the state the next day.

|               |   return mean % |   return sd % |   log RV mean |   RV at that mean % |   correlation |    stay |
|:--------------|----------------:|--------------:|--------------:|--------------------:|--------------:|--------:|
| calm (stay)   |           0.122 |         0.536 |        -0.948 |               0.387 |        -0.228 |   0.941 |
| middle (stay) |           0.026 |         0.886 |        -0.498 |               0.608 |        -0.308 |   0.892 |
| wild (stay)   |          -0.214 |         2.482 |         0.119 |               1.127 |        -0.152 |   0.809 |
| switch day    |          -0.049 |         1.002 |        -0.377 |               0.686 |         0.039 | nan     |

## Grade part 1: tomorrow's move size

One row is one forecaster; the columns are its log-loss on tomorrow's return band (small, medium or large, cut at the training years'
thirds), LOWER IS BETTER; a forecaster that knows nothing scores about 1.0986. The three bell-curve baselines had their scale fitted on the
same training years as each HMM refit.

|             |   2020+ |   2024+ |
|:------------|--------:|--------:|
| HMM         |  1.0525 |  1.0803 |
| base rate   |  1.0985 |  1.0986 |
| India VIX   |  1.0434 |  1.0655 |
| RV20        |  1.0630 |  1.1014 |
| intraday RV |  1.0754 |  1.1127 |

Days scored: 1,629 (2020+) and 635 (2024+). Gate part 1 asked the HMM to score below all four in both periods: 2020+ no, 2024+ no, so part 1
fails.

Direction, reported not graded: the HMM's chance of an up day scores 0.6956 against the base rate's 0.6901 (lower is better), as in row 32.

## Grade part 2: the HMM as the sigma that places the strangle's strikes

Every sigma here is to expiry, measured at Monday's close. To compare how sigma MOVES week to week rather than how far out it sits, the HMM,
RV20 and intraday-RV sigmas were multiplied by constants fixed on the 252 Mondays of 2015-2019 so their average equals India VIX's there:
HMM 1.151, RV20 1.164, intraday RV 1.793. A constant above 1 means the raw sigma sat below India VIX's, the volatility premium options
charge.

Step zero, computed before any scored week was priced: on the 2019 weeks (inside the fit years) the HMM-minus-VIX weekly difference had a
spread of Rs 635, so the 330 scored weeks can show an average difference of about Rs 70 a week at t 2.

One row is one way of placing the strikes, over the same weeks. 'Rs a week' is the average after cost; 'distance' is the average sigma to
expiry in % of the index; 'breached' counts weeks whose Friday close sat beyond a sold strike.

| strikes placed by          |   weeks |   Rs a week |     t |   won % |   worst week, Rs |   worst run, Rs |   distance % |   breached % |   2020-23, Rs a week |   2024 on, Rs a week |
|:---------------------------|--------:|------------:|------:|--------:|-----------------:|----------------:|-------------:|-------------:|---------------------:|---------------------:|
| India VIX (published)      |     329 |      +1,000 | 5.630 |      84 |          -23,981 |         -33,829 |        4.310 |        1.500 |                 +972 |               +1,042 |
| HMM, level-matched         |     329 |        +886 | 4.970 |      85 |          -23,644 |         -34,813 |        4.530 |        2.700 |                 +951 |                 +785 |
| RV20, level-matched        |     329 |        +931 | 5.000 |      82 |          -23,981 |         -32,190 |        4.510 |        4.300 |                 +908 |                 +967 |
| intraday RV, level-matched |     329 |        +914 | 4.500 |      83 |          -23,981 |         -40,427 |        4.480 |        5.500 |                 +881 |                 +966 |
| HMM, unscaled              |     329 |      +1,026 | 5.130 |      83 |          -22,806 |         -39,372 |        3.940 |        3.300 |               +1,076 |                 +948 |

Gate part 2 asked whether the HMM-placed strangle made more than the published India VIX one, week by week on the same 329 weeks, by more
than 2 luck-wobbles. It made Rs -113 a week more, t -2.12 (month-block bootstrap: -2.26), so part 2 fails.

Beside the grade: the other sigmas against India VIX the same way. One row is one sigma; the column is its weekly difference from the
published strangle.

| strikes placed by          |   weeks |   minus India VIX, Rs a week |      t |
|:---------------------------|--------:|-----------------------------:|-------:|
| RV20, level-matched        |     329 |                          -69 | -1.270 |
| intraday RV, level-matched |     329 |                          -85 | -1.210 |
| HMM, unscaled              |     329 |                          +26 |  0.440 |

## Added at review, not graded: where the difference sits

One row is one slice of the graded weeks. 'HMM sigma over VIX sigma' is the average ratio of the two sigmas to expiry: above 1 means the HMM
rule sold farther out.

| weeks                           |   count |   HMM minus India VIX, Rs a week |      t |   HMM sigma over VIX sigma |
|:--------------------------------|--------:|---------------------------------:|-------:|---------------------------:|
| 2020-2023                       |     200 |                              -20 | -0.290 |                      1.056 |
| 2024 on                         |     129 |                             -258 | -3.200 |                      1.209 |
| Thursday expiries (to Aug 2025) |     282 |                             -103 | -1.710 |                      1.102 |
| Tuesday expiries (Sep 2025 on)  |      47 |                             -174 | -1.740 |                      1.199 |

What this table says: the two rules were about even in 2020-2023 and the HMM fell behind from 2024, in both expiry calendars; its sigma sat
above India VIX's after 2019 (the level was matched on 2015-2019), so it sold farther out on average and still finished beyond a strike more
often: too wide in calm weeks, too narrow in the weeks that mattered.

## Verdict

Part 1 (forecast): fail. Part 2 (strikes): fail. Row 40 needed both: FAIL.

## What this says, in plain words

1. The second input helped, but not enough. With intraday volatility the HMM now forecasts tomorrow's move size better than base rate, RV20,
intraday RV in both periods, which row 32's one-input model could not do against the 20-day average. It still loses to India VIX (2020+
1.0525 against 1.0434; 2024+ 1.0803 against 1.0655).

2. As the sigma for strikes it was worse than India VIX. At the same average distance the HMM-placed strangle made Rs 113 a week less (t
-2.12; step zero said a difference of about Rs 70 could be seen), and Friday closed beyond a sold strike in 2.7% of weeks against 1.5%.
India VIX is set by traders pricing what they expect next (results, budgets, elections, global news); a model of past prices only knows what
already happened.

3. The unscaled HMM, which sells closer because realised volatility sits below the price options charge, made Rs +26 a week against India
VIX (inside luck) with a deeper worst run: that is the distance chosen, not the model, and rows 76-77 already map distance.

4. The switch-day emission did not earn its keep: BIC prefers the plain two-input model to the tied one (3,500.9 against 3,530.2 on
2015-2019; lower is better).

5. With rows 32 (direction), 80 (a switch) and now 40 (a sigma for strikes), an HMM built on NIFTY's own prices has been tried in every role
this project can trade, and in each one India VIX already knew what it knew.
