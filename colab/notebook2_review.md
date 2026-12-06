# Review: "Building a Quant Trading System" (colab/notebook2_quant_trading_system.txt)

Terms are explained in plain words in GLOSSARY.md (project root).

Reviewed 2026-09-17 against `colab/notebook2_quant_trading_system.txt` (12 cells, extracted
2026-09-17). Nothing in the notebook was edited. Numbers in section 3 were computed fresh from
`data/NIFTY 50_minute.csv` with `.venv/bin/python`.

**What the notebook is trying to do.** Fit a Gaussian hidden Markov model (HMM) on 1-minute NIFTY
features, read off which hidden state the market is in right now, and ask: given that state, how
often has the price risen 0.1% within the next 30 minutes?

**The short verdict.** The machinery is competently written, but the state label it feeds into the
probability question is computed with knowledge of the future. Fixing that is edit 1 below.

Even with it fixed, the probability being estimated is mostly about how much the market is moving,
not which way — and the threshold it is compared against is far below the level that pays for
trading costs.

A **glossary note before we start**, since these five terms recur:

- **Viterbi** — the algorithm that picks the single most likely *whole path* of hidden states over a
  sequence. It reads the entire sequence, start to finish, before labelling any one point.
- **Filtered vs smoothed** — *filtered* = what you believe about the state at minute t using data up
  to and including t. *Smoothed* = what you believe about minute t after also seeing everything
  after t. Viterbi and hmmlearn's `predict_proba` are smoothed. A live system only ever has
  filtered.
- **Log-likelihood** — how well a model fits the data it was fitted on; higher is better. It is
  measured in **nats**: +1 nat means the model made the data about e = 2.7 times as likely.
- **BIC (Bayesian Information Criterion)** — a score for choosing how many states. It is
  `-2 x log-likelihood + (number of free numbers) x log(number of observations)`. Lower is better.
  The second term is the penalty for complexity. **AIC** is the same idea with a lighter penalty.
- **Full covariance** — each state gets its own correlation between every pair of features, so with
  5 features that is 15 free numbers per state, on top of the 5 means.
- **Triple barrier** — a way of labelling a trade: set an upper price barrier (take-profit), a lower
  one (stop-loss), and a time limit. The label is whichever barrier is touched first, or "timeout".
- **z-score** — `(value - average) / spread`. "Rolling" z-score means the average and spread come
  from a trailing window, so only past data is used.

---

## 1. What the notebook does, cell by cell

A row is one cell of the notebook, in notebook order. Columns: **cell** the cell number as marked in
the extract; **purpose** what it does, in one sentence; **inputs** what it reads; **outputs** what it
leaves behind; **verdict** keep / fix / drop / duplicate.

| cell | purpose | inputs | outputs | verdict |
|---|---|---|---|---|
| 1 | Colab's whole-notebook model: cells 2-12 concatenated with `# %%` separators, plus two IPython imports. | none | none | duplicate of cells 2-12 (an artefact of the extraction, not a real cell) |
| 2 | A markdown cell holding one Gemini chat URL. | none | none | drop (no content; the link is not a source) |
| 3 | Mounts Google Drive at `/content/drive0`. | Drive | mounted filesystem | keep |
| 4 | Installs `hmmlearn` (the `pandas_ta` install is commented out although cell 5 imports it). | pip | installed package | fix — uncomment the `pandas_ta` install or cell 5 fails on a fresh runtime |
| 5 | Loads NIFTY and INDIA VIX minute CSVs, inner-joins them, builds log return, intraday position features, two realised-volatility windows, RSI, MACD histogram, then rolling z-scores six of them over 5 trading days. | `NIFTY 50_minute.csv`, `INDIA VIX_minute.csv` | `processed_df` (all raw + z-scored columns) | fix — see 2(f) and the notes below the table |
| 6 | Writes `processed_df` to `nifty_features.parquet` on Drive. | `processed_df` | parquet file | keep |
| 7 | A second, standalone feature pipeline: NIFTY only, no VIX, adds high-low range and open-close return, hand-written RSI/MACD, same rolling z-score, returns z-columns only. Author marked it `#ignore`. | `NIFTY 50_minute.csv` | `df_features` (unused downstream) | duplicate of cell 5 — drop. Nothing reads its output; cell 8 reads cell 6's parquet |
| 8 | Loads the parquet, checks the sampling interval, builds a `segment_id` for continuous runs, picks 5 features, fills gaps, splits by calendar year (train <= 2022, val 2023, test 2024+), fits a scaler on train only, saves arrays. | parquet | `X_train/X_val/X_test.npy`, scaler, feature list, index CSVs | fix — see 2(b), and the path and unused-split notes below |
| 9 | Fits `GaussianHMM` with full covariance for 2 to 6 states, computes AIC and BIC (two complexity-penalised fit scores, lower is better), picks the BIC-best, decodes the training states, prints per-state return statistics and emission means, saves the model, plots. | `X_train.npy` + artefacts | `hmm_chosen_model.joblib`, printed tables | fix — see 2(a) and 2(e) |
| 10 | "Cell A": for one query timestamp, labels every minute in the file with a state, finds all historical minutes in the same state, and reports how often the close rose >= 0.1% within 30 minutes. Recommends "Long" if that rate >= 0.60. | parquet + model | printed probability and a recommendation | fix — this cell carries the three biggest leaks, 2(a), 2(c), 2(d) |
| 11 | "Cell B": the same scan, but scored as a triple barrier — take-profit +0.1% against stop-loss -0.1% within 30 minutes, counting only windows where one of the two was touched. Recommends "Long" if the take-profit-first rate >= 0.55. | parquet + model | printed rate and a recommendation | fix — same leaks as cell 10, plus no cost line and timeouts dropped from the denominator (section 4) |
| 12 | Prints the head and tail of the three saved index CSVs. As extracted, it ends at a bodyless `else:`, so this may be extraction truncation rather than the real cell. | index CSVs | printed rows | fix or drop — a debugging scrap, not part of the pipeline |

What this table says: cells 3-6 and 8-9 are a clean feature-and-fit pipeline; cell 7 is an abandoned
duplicate the author already flagged; cells 10 and 11 are where the notebook turns the model into a
trading claim, and that is where the problems are.

Four smaller things that belong in the table but need a sentence each:

- **Cell 5 computes `vix_close_z` but cell 8 never selects it.** So the VIX file's only effect is that
  the inner join silently drops every NIFTY minute with no matching VIX minute. If VIX is not wanted
  as a feature, drop the join; if it is wanted, add it to `FEATURES`.
- **`FEATURES` mixes raw and z-scored inputs.** `FEATURES = ['log_ret', 'vol_15_z', 'vol_60_z',
  'rsi_z', 'macd_diff_z']` — four are rolling z-scored, the raw `log_ret` is not, even though
  `log_ret_z` exists. Not a leak, but inconsistent: the model's covariance is then dominated by
  whichever scale survives `StandardScaler`.
- **Two paths do not line up, so the notebook does not run end to end as pasted.** Cell 8 saves the
  scaler to `/content/hmm_scaler.joblib`; cells 9-11 load it from
  `/content/drive0/MyDrive/<data folder>/markov/hmm_scaler.joblib`. Cell 8 writes the index CSVs to Drive;
  cell 12 looks for them in `/content/`.
- **The validation split is built and never used.** `X_val` is created, scaled and saved, but cell 9
  selects the number of states by BIC on `X_train` alone. Nothing is ever scored out of sample.

---

## 2. Look-ahead and leakage, line by line

Each item quotes the exact line and gives a one-line fix. "Look-ahead" means the calculation uses
information that did not exist yet at the moment it claims to describe.

### (a) The biggest one: the state label is computed using the future

Cell 9:

```python
states_train = chosen_model.predict(X_train)
```

Cells 10 and 11, identically:

```python
states_all = model.predict(X_all)
```

**Why this is a leak, in plain words.** `hmmlearn`'s `predict` runs **Viterbi**. Viterbi does not ask
"what state is minute t in, given what I have seen so far?" It asks "what single sequence of states
over the whole file best explains the whole file?" To answer that it reads to the end and works
backwards.

So the state stamped on 25 July 2025 at 10:19 is chosen partly because of what the market did at
10:20, at 15:30, and in 2026. A live system standing at 10:19 has none of that. Viterbi will
retroactively re-label a minute once it sees how the next hour turned out.

The size of this effect is not small for a sticky model. Viterbi's whole job is to smooth away
one-off state flickers by looking at both neighbours; the filtered estimate, which has only the left
neighbour, flickers far more and is far less confident. The two disagree most exactly where a trade
would be placed — at the turns.

**Fix:** replace both `predict` calls with a forward-only (filtered) pass, so minute t's state uses
only minutes up to and including t. Pasteable code is edit 1 in section 6.

**A second, related leak in the same line.** Cell 8 builds `df['segment_id'] = segment_id.values` to
mark continuous intraday runs, and then never uses it. `model.fit(X_train)` and `model.predict(...)`
are called with no `lengths` argument, so `hmmlearn` treats eight years of minutes as one unbroken
sequence.

The transition matrix is therefore estimated partly across overnight gaps, and Viterbi runs its path
straight through the close.

**Fix:** pass per-day `lengths` to `fit`, and reset the filter to `startprob_` at each day's first
bar. Also in edit 1.

### (b) The scaler is fit on train only (correct), but the fill back-fills from the future

Cell 8, correct and worth keeping:

```python
scaler.fit(X_train_df)
```

Cell 8, the problem:

```python
X_df = X_df.ffill().bfill()   # robust replacement for fillna(method=...)
```

`ffill` (carry the last value forward) is fine — it only uses the past. `bfill` (carry the *next*
value backward) copies a future observation into a past row. It fires on any leading NaN, which is
exactly the warm-up at the start of the series.

**Harmless as run, wrong as written:** cell 5 already ends with `df.dropna(inplace=True)`, so in
practice there is nothing left for `bfill` to fill. But the line is one feature-list edit away from
silently injecting the future.

**Fix:** `X_df = X_df.ffill().dropna()` — forward-fill only, then drop whatever is still missing at
the start.

### (c) The historical-match loops scan the query's own future, and the test period

Cell 10:

```python
for i in range(0, N - LOOKAHEAD_MIN):
    if df['hmm_state'].iat[i] == cur_state:
```

Cell 11, the same in one line:

```python
valid_positions = [i for i in range(0, len(df)-LOOKAHEAD_MIN) if df['hmm_state'].iat[i] == cur_state]
```

`N` is the length of the **whole file**. The query timestamp in cell 10 is `'2025-07-25 10:19:00'`.
The loop therefore counts matches from 2015 through 2026 — including minutes after the query, and
including the entire 2024+ test period the notebook had carefully carved out in cell 8.

There is a subtler version of the same problem even for matches before the query: a match at minute
`i` only has a resolved outcome once `i + 30` has passed. Matches inside the last 30 minutes before
the query have not finished yet.

**Fix:** restrict the loop to `range(0, pos - LOOKAHEAD_MIN)` so every match's 30-minute window has
closed before the query minute begins, and fit the model itself only on data before the query's year.
Pasteable code is edit 2 in section 6.

### (d) "Same state" ignores the clock, and the clock is the bigger effect

Cells 10 and 11:

```python
    if df['hmm_state'].iat[i] == cur_state:
```

Nothing here conditions on time of day. Two minutes get pooled as equivalent if the model gave them
the same state label, whether one is the 09:15 opening bar and the other is 12:30.

This project already knows that is wrong. `results/16_intraday_15min.md` reports the 09:15 bar as its
own beast: short the 09:15 bar is the single largest gross edge in that file (+0.0475% TRAIN,
+0.0253% TEST) and the shuffle null in that file is built by swapping each *time-of-day slot* across
days precisely because slots differ.

The measured size of the effect is in section 3: the unconditional chance of a +0.1% move within 30
minutes runs from **60.0% at 09:15 to 32.9% at 11:00**. That is a 27-point swing from the clock alone,
against direction tilts of 3-5 points elsewhere in this project.

**Fix:** add a clock condition to the match, e.g. same 30-minute bucket of the trading day, and report
the base rate for that bucket alongside the conditional number. Also in edit 2.

### (e) BIC over 2 to 6 states on a million minutes will pick 6

Cell 9:

```python
for k in range(2, 7):  # 2..6 components
    model = GaussianHMM(n_components=k, covariance_type='full', n_iter=200, random_state=42, verbose=False)
```

This is not a leak. It is a selection rule that cannot do the job it is being asked to do, at this
sample size. The notebook's own `n_params_gaussian_hmm` counts the free numbers correctly; here is
what it returns.

A row is one candidate model size. Columns: **K** the number of hidden states; **means** free numbers
in the state means (K x 5); **covariances** free numbers in the full covariance matrices
(K x 5 x 6 / 2); **transitions** K x (K-1); **start** K-1; **total params** the sum, which is the `p`
in the BIC formula; **extra vs K-1** how many more free numbers than the previous row;
**log-likelihood it must buy** how much better the fit must be, in nats, for BIC to prefer this row
over the previous one (that is `extra params x log(n) / 2`, with n about 730,000 training minutes).

| K | means | covariances | transitions | start | total params | extra vs K-1 | log-likelihood it must buy |
|---|---|---|---|---|---|---|---|
| 2 | 10 | 30 | 2 | 1 | 43 | - | - |
| 3 | 15 | 45 | 6 | 2 | 68 | 25 | 169 |
| 4 | 20 | 60 | 12 | 3 | 95 | 27 | 182 |
| 5 | 25 | 75 | 20 | 4 | 124 | 29 | 196 |
| 6 | 30 | 90 | 30 | 5 | 155 | 31 | 209 |

What this table says: going from 2 states to 6 costs 112 extra free numbers, and at n = 730,000 the
whole climb has to buy only about 756 nats of fit — which is **0.001 nats per observation**, spread
over the four steps.

**Why that is nothing.** Each single step needs roughly 0.00023 extra nats *per minute*. For scale,
this project's own daily HMM (`results/32_hmm_regimes.md`) gained 227 nats going from K=2 to K=3 on
7,463 days — 0.030 nats per observation, a hundred times the per-observation bar here.

**So BIC will almost certainly return 6, the top of `range(2, 7)`.** The ceiling of the loop is
choosing the number of states, not the data. BIC's complexity penalty grows like `log(n)` while the
fit gain grows like `n`; at a million observations the penalty has effectively switched off.

Two consequences worth stating plainly. First, `print("\nBest by BIC:", ...)` will look like a
principled answer and is not. Second, a 6-state model with full covariances on minute data will split
volatility into six shades, which makes the per-state sample counts in cells 10-11 smaller and the
"same state" match narrower without making it more meaningful.

**Fix:** decide K by out-of-sample score on the untouched `X_val`, not by in-sample BIC; and if BIC is
kept, widen the range until it turns around, and report the log-likelihood column so the reader can
see that it never does.

### (f) The 30-minute lookahead does guard day boundaries — this part is right

Cell 10:

```python
    diffs = window_idx.to_series().diff().dt.total_seconds().fillna(60)
    if (diffs > 120).sum() == 0:   # no gaps bigger than 2 minutes inside the lookahead
        good_positions.append(i)
```

Cell 11 does the same. This is correct and worth saying out loud: because consecutive rows across an
overnight close are hours apart, the `> 120` seconds test throws out any 30-minute window that would
straddle a day boundary or a data gap. No outcome is measured across the close. Keep this exactly as
it is.

Two smaller correct things, also worth keeping: the scaler fit on train only (2(b) above), and the
train/val/test split by calendar year in cell 8 — which is the right shape even though nothing
currently scores on val.

---

## 3. What the model can and cannot find

The five features fed to the HMM are: the 1-minute log return, realised volatility over 15 minutes,
realised volatility over 60 minutes, RSI, and the MACD histogram — the last four rolling z-scored over
5 trading days.

**Three of the five are volatility by construction.** `vol_15` and `vol_60` are literally the spread of
recent returns; they carry no sign at all. The log return itself carries a sign, but its *size* is
what a Gaussian bell curve mostly reacts to: a state with a wide bell explains a big move far better
than a narrow one, whichever way the move went.

`research/baum-hmm.md` section 5 puts the mechanism precisely for this project's own daily HMM: the
fitted states differed in **spread** by a factor of 2.6 but in **mean** by 0.17 percentage points
inside spreads of 0.86% and 2.24%. So the likelihood is driven almost entirely by how big the return
was, not by its sign.

RSI and the MACD histogram are directional, which is the one thing pulling the other way. But they are
smooth functions of the same recent closes, and file 16's verdict on 15-minute direction memory was
that the signed autocorrelation is +0.036 while the *absolute*-return autocorrelation is +0.318 — size
persists, direction barely does.

**Therefore the decoded states will be volatility regimes**, the same finding as `results/32_hmm_regimes.md`
("an HMM on returns is a volatility-regime detector") and the same finding as Rydén, Teräsvirta &
Åsbrink 1998 cited in `research/baum-hmm.md`.

**Why that makes cells 10 and 11 mostly a volatility statement.** "Did the close rise 0.1% at any point
in the next 30 minutes?" is overwhelmingly a question about whether the market moved 0.1% at all. A
state that says "wide bell curve" raises that probability and raises the mirror-image probability by
about the same amount. The tables below show exactly that.

### The base rate the 0.60 threshold has to beat

Computed from `data/NIFTY 50_minute.csv`, 2015-01-09 09:15 to 2026-05-15 13:20, 1,048,738 minute bars.
**Definition of n:** every minute whose following 30 bars fall on the same calendar day (so the last
30 minutes of each day are excluded), giving n = 964,468. Barriers are measured on closes, matching
the notebook.

Two caveats on that definition: the notebook's extra "no gap over 120 seconds inside the window"
filter was not applied, and 627 stray after-hours rows (0.06% of the file) were left in.

A row is one unconditional outcome over all 964,468 qualifying minutes. Columns: **outcome** what is
being counted in the next 30 minutes; **k/n** how many minutes it happened on, out of how many;
**rate** k divided by n.

| outcome | k/n | rate |
|---|---|---|
| close rises at least +0.1% at some point | 390,414/964,468 | 40.5% |
| close falls at least -0.1% at some point | 401,619/964,468 | 41.6% |
| both barriers touched | 78,880/964,468 | 8.2% |
| neither barrier touched (timeout) | 251,315/964,468 | 26.1% |
| **+0.1% touched before -0.1%** (among the 713,153 minutes where one of them was touched) | 350,174/713,153 | **49.1%** |

What this table says: with no model at all, a random minute has a 40.5% chance of a +0.1% touch inside
30 minutes; cell 10's threshold of 0.60 is asking the state to add **19.5 percentage points** to that.
Worth noticing: the *down* barrier is touched slightly more often than the up one (41.6% vs 40.5%)
across a period in which NIFTY went from 8,292 to 23,785. Why is not tested here.

And for cell 11 specifically: the unconditional take-profit-before-stop-loss rate is 49.1%, so its
threshold of 0.55 is asking for **6 percentage points** of edge. Section 4 shows the number it actually
needs is 79.5%.

### The same numbers by time of day — why "same state" is the wrong condition

A row is one stretch of the trading day. Columns: **clock window** the minutes counted;
**n** qualifying minutes in that window; **up 0.1% k/n** how often +0.1% was touched within 30 minutes;
**down 0.1% k/n** the same for -0.1%; **TP-first** among minutes where a barrier was touched, the share
where the up barrier came first.

| clock window | n | up 0.1% k/n | down 0.1% k/n | TP-first |
|---|---|---|---|---|
| 09:15-09:29 | 41,944 | 22,580/41,944 (53.8%) | 24,249/41,944 (57.8%) | 18,720/38,872 (48.2%) |
| 09:30-09:59 | 83,884 | 39,510/83,884 (47.1%) | 41,207/83,884 (49.1%) | 34,523/71,163 (48.5%) |
| 10:00-10:59 | 167,672 | 62,472/167,672 (37.3%) | 67,168/167,672 (40.1%) | 57,072/118,968 (48.0%) |
| 11:00-13:59 | 503,034 | 187,362/503,034 (37.2%) | 189,868/503,034 (37.7%) | 170,829/345,142 (49.5%) |
| 14:00-14:59 | 167,636 | 78,459/167,636 (46.8%) | 78,945/167,636 (47.1%) | 68,999/138,797 (49.7%) |

What this table says: the up-barrier rate swings from 37% at midday to 54% in the first fifteen minutes
— and the down-barrier rate swings by exactly as much, in the same direction, while the TP-first
column sits flat at 48-50% everywhere. The clock moves *how much* the market moves; it does not move
*which way*.

Two single-minute numbers drive the point home, since they are the notebook's own query times. At
**09:15** the unconditional up rate is 1,677/2,796 = **60.0%** — cell 10's 0.60 threshold is already met
by the clock, with no model at all — while the down rate at 09:15 is 59.5% and TP-first is 50.6%.

At **09:21**, cell 11's query minute, up is 1,520/2,796 = 54.4%, down is 57.8%, TP-first is 48.3%. At
**10:19**, cell 10's query minute, up is 1,089/2,795 = 39.0%, down 39.8%, TP-first 49.4%.

**So the honest reading of cells 10 and 11 as written:** any "high probability" they report at an
opening minute is the clock, not the model, and any directional claim has to clear a TP-first base rate
of about 49% that barely moves anywhere in the day.

---

## 4. Costs the notebook omits

Neither cell 10 nor cell 11 subtracts a trading cost anywhere. The target is 0.1% of spot. This
project's verified cost (`NOTES.md` entry 32, re-verified 2026-09-15 against the NSE levies page) is a
**NIFTY futures round trip of 0.059% of spot** — statutory 0.0566%, 0.0593% with brokerage. At the
file's last close of 23,785 that is about **14 index points against a 24-point target**.

### The break-even arithmetic for cell 11's triple barrier

Cell 11 sets `TP = 0.001` and `SL = 0.001`. The break-even take-profit-before-stop-loss rate is

```
p_breakeven = (SL + cost) / (TP + SL)
```

A row is one cost assumption. Columns: **cost charged** the round-trip cost as a fraction of spot;
**win if TP first** what a winning trade nets, TP minus cost; **loss if SL first** what a losing trade
costs, SL plus cost; **break-even p** the formula above; **in index points at 23,785** the same three
numbers in points, at the file's last close.

| cost charged | win if TP first | loss if SL first | break-even p | in index points at 23,785 |
|---|---|---|---|---|
| 0 (the notebook's implied assumption) | 0.100% | 0.100% | (0.001 + 0) / 0.002 = **50.0%** | win 23.8, lose 23.8 |
| 0.059% futures round trip | 0.041% | 0.159% | (0.001 + 0.00059) / 0.002 = **79.5%** | win 9.8, lose 37.8 |

What this table says: charging the verified futures round trip moves the bar from a coin flip to 79.5%,
because a 14-point cost on a 24-point target turns a symmetric bet into one that pays 9.8 and costs
37.8. Worth noticing: the cost is 59% of the target, which is why the bar moves 29.5 points and not a
few.

**So cell 11's `THRESH = 0.55` must become about 0.795.** Against the 49.1% unconditional TP-first rate
computed in section 3, that is asking the hidden state to supply **30 percentage points** of directional
edge at the 1-minute scale.

For scale: the bar-to-bar directional tilt file 16 found on 15-minute NIFTY bars is 3-5 points, and its
own conclusion was that the break-even tilt there was 100 points against a real 3-5. Its largest single
row, shorting the 09:15 bar, is +6.4 points TRAIN and +4.4 TEST — still nowhere near 30.

### The timeout problem makes it worse

Cell 11 counts only resolved windows:

```python
    if outcome in ('tp', 'sl'):
        total += 1
```

Timeouts are dropped from the denominator. But in real money a timeout is not a non-event: you paid the
round trip and closed roughly flat, so it is a loss of about 0.059%. Section 3 measured timeouts at
26.1% of all windows, i.e. 73.9% resolve.

Treating a timeout as costing exactly the round trip and returning nothing gross, the break-even rate
*among resolved windows* becomes

```
0.739 x [p x 0.00041 - (1-p) x 0.00159] = 0.261 x 0.00059
p = 89.9%
```

**Fix:** charge the cost explicitly (edit 3), and either count timeouts in the denominator or report the
timeout share next to the rate so the reader can do this arithmetic.

### Cell 10's number is not a profit-and-loss statistic at all

Cell 10 asks whether the maximum close over the next 30 minutes reached +0.1%. That is a *touch*
probability. To convert a touch into money you need a resting limit order at +0.1% that actually fills,
and you need to know what happens on the 59.5% of opening minutes where the -0.1% barrier is also
touched — often first.

Without a stop and an exit rule, "60% chance of touching +0.1%" and "this trade makes money" are
different statements. Cell 11's triple-barrier framing is the right one; cell 10's is not, and the two
cells' thresholds (0.60 and 0.55) are not comparable to each other.

---

## 5. How this relates to roadmap row 40

Row 40 of `research/roadmap.md` is pre-registered and not yet run: file 32's walk-forward **daily**
Gaussian HMM, K = 2 and 3, with a **bivariate** emission per day — the official close-to-close return
*and* the log of realised volatility computed from that day's 15-minute bars — plus a version with
transition-dependent emissions, and "report parameter counts and BIC alongside".

It is rank 1 in `research/baum-hmm.md` section 7: the only upgrade that gives the model information
that trailing 20-day realised volatility does not already have.

A row is one piece of this notebook. Columns: **piece** what it is; **carry into row 40?** yes or no;
**why**.

| piece | carry into row 40? | why |
|---|---|---|
| The realised-volatility features `vol_15` / `vol_60` built from minute returns | **yes** | This is the row-40 idea in miniature. Row 40 wants log realised volatility from 15-minute bars as a second daily observation; the aggregation code here is the starting point |
| The BIC table with explicit parameter counts (`n_params_gaussian_hmm`) | **yes** | Row 40 explicitly asks for parameter counts and BIC. The function is correct; at row 40's daily sample size (about 7,500 days) the penalty actually bites, unlike here |
| The per-state statistics table (count, mean return, spread per state) | **yes** | File 32 already prints this shape and it is how the "states differ in spread, not mean" finding becomes visible. Keep the format |
| The train / val / test split by calendar year, scaler fit on train only | **yes, in spirit** | Row 40 uses a yearly walk-forward refit, which is the stronger version of the same discipline. Keep the habit, upgrade the mechanism |
| The day-boundary guard in the lookahead (`diffs > 120`) | **yes** | Any intraday aggregation for row 40's second observation needs the same guard |
| The 1-minute horizon and the +0.1%-in-30-minutes target | **no** | Row 40 forecasts the next *day's* move size and direction. Section 4 shows the 1-minute target is 0.1% against a 0.059% cost, which the roadmap's "What we will NOT do again" list already closes: "No intraday direction rules on the index at 0.10% cost" |
| Viterbi / `predict` over the full sequence | **no** | File 32 already does this correctly — forward filter only, no smoothing, no peeking. Row 40 inherits that. This notebook's approach is a step backwards |
| RSI and the MACD histogram | **no** | Not in row 40's specification, and they add no information the volatility observation does not already carry; file 16 measured signed memory at +0.036 against +0.318 for size |
| The India VIX minute join | **no, not here** | VIX is a *separate* upgrade (rank 3 in `research/baum-hmm.md` section 7), and file 30 already found India VIX holds all the out-of-sample information about tomorrow's move size. Mixing it into row 40 would confound the test |
| The 0.60 / 0.55 thresholds and the "RECOMMENDATION" prints | **no** | Row 40 has no cost gate because it is a forecast, scored by log-loss against the base rate and RV20. Thresholds belong to a trading rule, and would need section 4's 79.5% |

What this table says: the *inputs* this notebook builds are worth keeping and the *machinery* around
them is not — which is exactly the judgement `research/baum-hmm.md` reaches about upgrades generally
("changes the model's inputs rather than its shape").

---

## 6. Three concrete edits, in order of importance

### Edit 1 — in cells 9, 10 and 11, replace `predict` with a forward-only filtered pass

**Replace X:** `states_train = chosen_model.predict(X_train)` (cell 9) and `states_all =
model.predict(X_all)` (cells 10 and 11).

**With Y:**

```python
# --- forward-only (filtered) state decoding -------------------------------
# P(state at t | data up to and including t). No information after t is used.
import numpy as np
from scipy.special import logsumexp

def filtered_log_posterior(model, X, day_starts):
    """Forward recursion only. day_starts: bool array, True on each day's first bar."""
    logB  = model._compute_log_likelihood(X)            # (T, K): log density of x_t in each state
    logA  = np.log(model.transmat_  + 1e-300)           # (K, K)
    logpi = np.log(model.startprob_ + 1e-300)           # (K,)
    T, K  = logB.shape
    alpha = np.empty((T, K))
    for t in range(T):
        prior = logpi if (t == 0 or day_starts[t]) else logsumexp(alpha[t-1][:, None] + logA, axis=0)
        a = prior + logB[t]
        alpha[t] = a - logsumexp(a)                     # normalised => this row IS the filtered belief
    return alpha

# --- in cells 10 and 11, replacing  states_all = model.predict(X_all) ---
day_starts = np.r_[True, df.index.normalize().values[1:] != df.index.normalize().values[:-1]]
states_all = np.exp(filtered_log_posterior(model, X_all, day_starts)).argmax(axis=1)

# --- in cell 9, replacing  states_train = chosen_model.predict(X_train) ---
_d = train_index.normalize().values
day_starts_train = np.r_[True, _d[1:] != _d[:-1]]
states_train = np.exp(filtered_log_posterior(chosen_model, X_train, day_starts_train)).argmax(axis=1)

# --- and fit with day boundaries, so transitions are not estimated across the close ---
# lengths = df.loc[train_mask].groupby(df.loc[train_mask].index.normalize()).size().to_numpy()
# model.fit(X_train, lengths=lengths)
```

*(If a future `hmmlearn` renames the private `_compute_log_likelihood`, substitute
`logB = np.column_stack([multivariate_normal.logpdf(X, model.means_[k], model.covars_[k]) for k in
range(model.n_components)])` from `scipy.stats`.)*

**Because Z:** `predict` is Viterbi over the whole sequence, so the label on minute t is chosen with
knowledge of every minute after t — knowledge a live system does not have. `alpha[t]` here is by
construction the filtered belief, the exact quantity a live system would hold at t.

**On the two obvious alternatives, and the runtime cost.** `model.predict_proba(X)` returns *smoothed*
posteriors (forward-backward), so calling it on the whole file leaks just as badly as `predict`. It
becomes correct only if you call it on the **prefix** `X[:t+1]` and take the **last row**, which then
equals the filtered belief at t.

Doing that once per minute over the whole file is O(T^2) — about 10^12 state-steps on a million
minutes, which will not finish. Restricted to per-day prefixes it is about 1.05 million
`predict_proba` calls: tens of minutes to hours in Colab.

The forward recursion above is O(T x K^2): one pass, a few minutes on a million minutes in pure
Python, seconds if you vectorise the inner `logsumexp`. Use it.

### Edit 2 — in cells 10 and 11, restrict the historical matches to the past, and add the clock

**Replace X (cell 10):**

```python
for i in range(0, N - LOOKAHEAD_MIN):
    if df['hmm_state'].iat[i] == cur_state:
        valid_positions.append(i)
```

and its one-line twin in cell 11:

```python
valid_positions = [i for i in range(0, len(df)-LOOKAHEAD_MIN) if df['hmm_state'].iat[i] == cur_state]
```

**With Y:**

```python
# --- walk-forward match selection ----------------------------------------
# A match counts only if its own 30-minute outcome closed BEFORE the query minute,
# and only if it sits in the same 30-minute slot of the trading day.
CUTOFF = pos - LOOKAHEAD_MIN                       # last position whose window ends at or before pos
if CUTOFF <= 0:
    raise ValueError("query time is too early in the file to have any resolved history")

slot = lambda ts: ts.hour * 2 + (ts.minute >= 30)  # 30-minute clock buckets
q_slot = slot(qt)

states = df['hmm_state'].to_numpy()
idx    = df.index
valid_positions = [i for i in range(0, CUTOFF)
                   if states[i] == cur_state and slot(idx[i]) == q_slot]

# the comparison the conditional number is meaningless without:
base_positions  = [i for i in range(0, CUTOFF) if slot(idx[i]) == q_slot]
```

then, after computing `prob` from `valid_positions`, print the base rate from `base_positions` the
same way and report `prob - base_rate` as the edge in percentage points.

**Also required for this edit to mean anything:** the model whose `hmm_state` column you are matching on
must itself have been fit only on data before the query's year. File 32's pattern — refit at each year
end on everything up to 31 December of the previous year — is the one to copy.

**Because Z:** as written the loop scans the whole file, so the "historical" matches include the
query's own future and the 2024+ test period that cell 8 set aside; and pooling 09:15 with 12:30 hides
a 27-point time-of-day swing (section 3) behind a state label.

Printing the slot's base rate turns the output from an unanchored probability into an edge, which is
the only form this project accepts (GLOSSARY.md, "base rate").

### Edit 3 — in cell 11, replace the bare threshold with a cost-derived one

**Replace X:**

```python
MIN_HISTORY_SAMPLES = 50
THRESH = 0.55
```

and the recommendation block at the end of the cell.

**With Y:**

```python
MIN_HISTORY_SAMPLES = 50
COST = 0.00059        # NIFTY futures round trip, 0.059% of spot (NOTES.md entry 32, re-verified 2026-09-15)

# break-even take-profit-before-stop-loss rate, among resolved windows only
THRESH = (SL + COST) / (TP + SL)                       # 0.795 at TP = SL = 0.1%
print(f"break-even TP-first rate after {COST*100:.3f}% round-trip cost: {THRESH:.3f}")

# expected money per trade, in % of spot, counting only resolved windows
edge = prob_tp_before_sl * (TP - COST) - (1 - prob_tp_before_sl) * (SL + COST)
print(f"expected net per trade (resolved windows only): {edge*100:+.4f}% of spot")

# timeouts are not free: you paid the round trip and closed flat
n_timeout = len(good_positions) - total
share_resolved = total / len(good_positions) if good_positions else float('nan')
edge_all = share_resolved * edge - (1 - share_resolved) * COST
print(f"timeouts: {n_timeout}/{len(good_positions)} ({1-share_resolved:.1%}) "
      f"-> expected net per trade including timeouts: {edge_all*100:+.4f}% of spot")

if not np.isnan(prob_tp_before_sl) and edge_all > 0 and total >= MIN_HISTORY_SAMPLES:
    print(f"RECOMMENDATION: Long (TP-first {prob_tp_before_sl:.2%} vs break-even {THRESH:.2%}).")
else:
    print(f"RECOMMENDATION: No trade (TP-first {prob_tp_before_sl:.2%} below break-even {THRESH:.2%}, "
          f"or insufficient history).")
```

**Because Z:** at TP = SL = 0.1% against a 0.059% round trip, a winner nets 9.8 index points and a
loser costs 37.8, so 0.55 is not a threshold for making money — it is 24.5 points below break-even.
Printing the expected net per trade next to it means the cell can never again report a "Long" that
loses money by arithmetic.

Note there are deliberately two criteria in that block. `THRESH` (79.5%) is printed for reference and
ignores timeouts; the decision uses `edge_all > 0`, which charges the round trip on timeouts too and
is therefore the stricter of the two.

---

## The three things to take away

1. **The state label cheats.** `model.predict()` is Viterbi over the whole file, so a minute's state is
   chosen using minutes that had not happened yet — and the model is fit as one unbroken eight-year
   sequence, day boundaries computed then discarded. Every probability in cells 10 and 11 rests on
   that label. Edit 1 fixes it in one cheap forward pass.

2. **The question being asked is about size, not direction.** Three of the five features are volatility
   by construction, so the states will be volatility regimes — the same result as
   `results/32_hmm_regimes.md`. Section 3 shows it directly: both barriers move together with the
   clock while the take-profit-first share stays flat at 48-50% all day.

3. **As written, this notebook cannot support a trading decision.** The base rates are 40.5% (up touch)
   and 49.1% (take-profit first), against thresholds of 0.60 and 0.55 and a true after-cost break-even
   of 79.5%. What is worth keeping — the realised-volatility features, the parameter-count-and-BIC
   table, the per-state statistics table — belongs in roadmap row 40, on daily bars.
