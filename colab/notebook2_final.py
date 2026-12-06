# ===== FINAL, corrected 2026-09-18 (see colab/notebook2_review.md) =====
#
# WHAT THIS CELL DOES, IN ONE PARAGRAPH
# ------------------------------------
# Your notebook fits a hidden Markov model (HMM) on 1-minute NIFTY features, reads off "which state
# is the market in right now", and asks: given that state, how often has price risen 0.1% within the
# next 30 minutes (cell A), and how often does +0.1% come before -0.1% (cell B)? This cell does the
# same thing with the three leaks closed: (1) the state label is now computed FORWARD-ONLY, using
# only bars up to and including the current minute, instead of hmmlearn's predict() which reads the
# whole file including the future; (2) the "historical matches" are only minutes whose 30-minute
# outcome had already finished BEFORE the query minute, and only in the same 30-minute slot of the
# trading day; (3) the 0.60 / 0.55 thresholds are printed next to the break-even rate that the real
# The discount broker futures round trip demands, and next to the base rate a random minute in that slot gives.
#
# FIVE WORDS YOU NEED BEFORE READING THE OUTPUT (plain English)
# ------------------------------------------------------------
# in-sample (IS) / TRAIN   The years the model was fitted on (here 2015-2018). Any number measured here
#                          is flattering, because the model was shaped while looking at this data.
#                          VAL (2019) is a small slice kept aside only to pick the number of states.
# out-of-sample (OOS) / TEST  Years the model never saw while it was being fitted (here 2020 onward).
#                          Only these numbers count as evidence.
# t-stat                   An average divided by its "luck wobble" (how much the average would move if
#                          you re-ran history with different luck). It says how many wobbles the average
#                          is from zero. Above +2: hard to get by luck alone. Between -2 and +2: nothing.
#                          Below -2: you are losing, and you can be confident about it. Here it is used
#                          on the EDGE (conditional rate minus base rate), so "t = 1.2" means the edge
#                          is indistinguishable from no edge.
# win rate after cost      The share of trades that end with more rupees than they started with AFTER
#                          paying brokerage, STT, exchange charges, stamp duty and GST. For a +0.1% take-
#                          profit against a -0.1% stop, a "win" pays 0.1% minus about 0.057% of cost and a
#                          loss costs 0.1% plus the same 0.057%; that asymmetry is why the break-even
#                          rate is about 78%, not 50%.
# drawdown                 The largest fall from a running-total peak to a later trough: the worst stretch
#                          you would have had to sit through. Not printed here because this cell is a
#                          forecast check, not a trade ledger; notebook 1 prints it.
# break-even win rate      The take-profit-first rate you would NEED to end flat: (SL + cost)/(TP + SL).
#                          With TP = SL = 0.1% and cost 0.057%, that is about 78%. Your 0.55 is 23 points
#                          below it, so a rule that fires at 0.55 loses money by arithmetic.
#
# WHAT CHANGED FROM YOUR NOTEBOOK
# -------------------------------
#  1. model.predict() (Viterbi, reads the WHOLE sequence) replaced by a hand-written forward filter.
#  2. model.fit(X, lengths=...) so each trading day is its own sequence; no transitions across the close.
#  3. Historical matches restricted to the past AND to the same 30-minute clock slot; base rate printed.
#  4. Break-even threshold derived from the discount broker cost, printed beside your 0.60 and 0.55.
#  5. BIC table shows parameter counts and why BIC on a million minutes always picks the top of the range.
#  6. Features: log return, 15-min and 60-min realised vol, all rolling z-scored (5 trading days). RSI,
#     MACD, VIX dropped: RSI/MACD are smooth functions of the same closes, and the VIX minute file is
#     not needed for this question (see the review, section 5). The overnight bar's return is removed
#     so an overnight gap is never treated as a 1-minute return. No StandardScaler: z-scores are already
#     on a unit scale, so that is one fewer artefact to save and load.
#  7. Days filtered like the rest of the project: 09:15-15:30 only, at least 300 bars a day.

import os
import sys
import time
import numpy as np
import pandas as pd

try:
    from hmmlearn.hmm import GaussianHMM
except ImportError:                                  # Colab: install on first run (the .py version of !pip)
    import subprocess
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-q', 'hmmlearn'])
    from hmmlearn.hmm import GaussianHMM
from scipy.stats import multivariate_normal

# ----------------------------------------------------------------------------- settings
DATA_DIR = os.environ.get('NIFTY_DATA_DIR', 'data')   # folder with the Kaggle minute files; on Colab e.g. '/content/drive/MyDrive/nifty'
DATA_PATH = os.path.join(DATA_DIR, 'NIFTY 50_minute.csv')
DATA_PATH = os.environ.get('NIFTY_MINUTE_CSV', DATA_PATH)   # or set this env var; used for the local test run

QUICK_TEST = os.environ.get('QUICK_TEST', '0') == '1'       # True: fit on 2015-2016, VAL 2017, TEST 2018-2019 (a minute or two)
if QUICK_TEST:
    TRAIN_END, VAL_END, TEST_END = '2016-12-31', '2017-12-31', '2019-12-31'
else:
    TRAIN_END, VAL_END, TEST_END = '2018-12-31', '2019-12-31', None   # full file: TEST = 2020 onward

K_RANGE = range(2, 7)            # numbers of hidden states to try (your 2..6)
K_OVERRIDE = None                # set e.g. 3 to force K; None = pick by out-of-sample log-likelihood on VAL
N_ITER = 50                      # EM iterations per fit (your 200; 50 is enough to compare K, and 4x faster)
RANDOM_STATE = 42
Z_WINDOW = 375 * 5               # rolling z-score window: 5 trading days of 1-minute bars (your choice)
VOL_WINDOWS = (15, 60)           # realised-vol windows in minutes (your choice)
LOOKAHEAD_MIN = 30               # the "within 30 minutes" clock
TP = 0.001                       # +0.1%
SL = 0.001                       # -0.1%
MIN_HISTORY_SAMPLES = 50         # your minimum before trusting a conditional rate
QUERY_TIME_A = '2025-07-25 10:19:00'   # your cell A query
QUERY_TIME_B = '2025-07-25 09:21:00'   # your cell B query
MIN_BARS_PER_DAY = 300
LOT = 75

# ----------------------------------------------------------------------------- cost (copied from costs.py)
# Copied verbatim from simple-MC/costs.py, verified 2026-09-17 against zerodha.com/charges and the NSE
# levies page (NSE circular FA64232 for the 1 Apr 2026 STT change). The discount broker = zero brokerage; the rest
# is statutory and identical at every broker. Result: 0.0568% of contract value per round trip.
# (The review used an older 0.059%: break-even 79.5% there becomes 78.4% here. Same verdict.)
BROKERAGE = {"discount": 0.0, "shoonya": 0.0, "zerodha": 20.0, "dhan": 20.0}
DEFAULT_BROKER = "discount"


def _gst(*charges):
    return 0.18 * sum(charges)


def futures_round_trip(notional, broker=DEFAULT_BROKER):
    """Rupees to buy and sell one futures position of this contract value."""
    b = BROKERAGE[broker] * 2
    stt = 0.0005 * notional
    txn = 0.0000183 * 2 * notional
    sebi = 0.000001 * 2 * notional
    ipft = 0.000001 * 2 * notional
    stamp = 0.00002 * notional
    return b + stt + txn + sebi + ipft + stamp + _gst(b, txn, sebi, ipft)


COST = futures_round_trip(23_400 * LOT) / (23_400 * LOT)     # as a fraction of spot; level-independent at zero brokerage
print(f"The discount broker NIFTY futures round trip: {COST * 100:.4f}% of spot "
      f"(= {COST * 23400:.1f} index points at 23,400, {COST * 8300:.1f} points at 8,300)")

# ----------------------------------------------------------------------------- load, filter, features
t0 = time.perf_counter()
if not os.path.exists(DATA_PATH):
    try:
        from google.colab import drive
        drive.mount('/content/drive')
    except ImportError:
        raise FileNotFoundError(f"Data file not found: {DATA_PATH}. Edit DATA_PATH at the top.")

df = pd.read_csv(DATA_PATH, parse_dates=['date']).set_index('date').sort_index()
df = df.between_time('09:15', '15:30')
day = df.index.normalize()
bars = pd.Series(day).map(pd.Series(day).value_counts()).to_numpy()
df = df[bars >= MIN_BARS_PER_DAY]
if TEST_END:
    df = df.loc[:TEST_END]
day = df.index.normalize()

# log return; the first bar of each day is an OVERNIGHT gap, not a 1-minute move, so it is removed
df['log_ret'] = np.log(df['close']).diff()
first_of_day = np.r_[True, day.values[1:] != day.values[:-1]]
df.loc[first_of_day, 'log_ret'] = np.nan
# realised volatility: rolling std of the 1-minute log return. Rolling windows run over the concatenated
# series, so the first 60 bars of a day carry yesterday's tail in their window. That is STALE information,
# not FUTURE information, so it is allowed (a live system would have exactly the same window).
for w in VOL_WINDOWS:
    df[f'vol_{w}'] = df['log_ret'].rolling(w, min_periods=w - 1).std()     # w-1: the window may hold the one NaN
RAW = ['log_ret'] + [f'vol_{w}' for w in VOL_WINDOWS]
# rolling z-score: (value - trailing mean) / trailing spread. Trailing only => causal, no leak.
for c in RAW:
    m = df[c].rolling(Z_WINDOW, min_periods=int(Z_WINDOW * 0.9)).mean()   # tolerate the 5 overnight NaNs
    s = df[c].rolling(Z_WINDOW, min_periods=int(Z_WINDOW * 0.9)).std()
    df[f'{c}_z'] = (df[c] - m) / (s + 1e-12)
FEATURES = [f'{c}_z' for c in RAW]
df = df.dropna(subset=FEATURES).copy()      # drops the 5-day warm-up and the 09:15 bar of every day (its return is the gap)
df[FEATURES] = df[FEATURES].clip(-8, 8)     # one 40-sigma bar would otherwise own a whole state
day = df.index.normalize()
day_starts = np.r_[True, day.values[1:] != day.values[:-1]]
lengths_all = pd.Series(day).value_counts(sort=False).reindex(pd.unique(day)).to_numpy()
assert lengths_all.sum() == len(df)

X = df[FEATURES].to_numpy()
is_train = np.asarray(day <= pd.Timestamp(TRAIN_END))          # compare whole days, so 31 Dec stays in its year
is_val = np.asarray((day > pd.Timestamp(TRAIN_END)) & (day <= pd.Timestamp(VAL_END)))
is_test = np.asarray(day > pd.Timestamp(VAL_END))


def lengths_for(mask):
    d = day[mask]
    return pd.Series(d).value_counts(sort=False).reindex(pd.unique(d)).to_numpy()


print(f"Rows: {len(df):,} minutes on {len(lengths_all):,} days; features {FEATURES}")
print(f"TRAIN {is_train.sum():,} rows (to {TRAIN_END}), VAL {is_val.sum():,} rows (to {VAL_END}), "
      f"TEST {is_test.sum():,} rows ({df.index[is_test][0].date()} to {df.index[-1].date()})")
print(f"[features built in {time.perf_counter() - t0:.1f} s]")

# ----------------------------------------------------------------------------- fit on TRAIN only, BIC table
# Each trading day is passed as its own sequence (lengths=), so the transition matrix is never estimated
# across the overnight close. The model sees TRAIN rows only.
X_train, len_train = X[is_train], lengths_for(is_train)
X_val, len_val = X[is_val], lengths_for(is_val)
n_train, d = X_train.shape


def n_params(k, d):
    """Free numbers in a full-covariance Gaussian HMM: means k*d, covariances k*d*(d+1)/2,
    transition rows k*(k-1), start vector k-1. With d = 3: 21, 35, 51, 69, 89 for k = 2..6."""
    return int(k * d + k * d * (d + 1) / 2 + k * (k - 1) + (k - 1))


rows, models = [], {}
t0 = time.perf_counter()
for k in K_RANGE:
    t1 = time.perf_counter()
    m = GaussianHMM(n_components=k, covariance_type='full', n_iter=N_ITER, random_state=RANDOM_STATE)
    m.fit(X_train, lengths=len_train)
    ll = m.score(X_train, lengths=len_train)
    ll_val = m.score(X_val, lengths=len_val)
    p = n_params(k, d)
    rows.append({'states K': k, 'free parameters': p, 'TRAIN log-likelihood': ll,
                 'BIC (lower = better)': -2 * ll + p * np.log(n_train),
                 'VAL log-lik per minute (OOS, higher = better)': ll_val / len(X_val),
                 'fit seconds': time.perf_counter() - t1})
    models[k] = m
bic = pd.DataFrame(rows)
bic['BIC change vs K-1'] = bic['BIC (lower = better)'].diff()
bic['penalty per extra parameter (nats)'] = np.log(n_train)
pd.set_option('display.width', 220)
pd.set_option('display.max_columns', 20)
print("\n" + "=" * 110)
print("HOW MANY STATES? BIC on TRAIN, and an honest out-of-sample check on VAL")
print("=" * 110)
print(bic.to_string(index=False, float_format=lambda v: f'{v:,.3f}'))
print(f"""
Why BIC picks the top of the range here. BIC = -2 x log-likelihood + (free parameters) x log(n).
The penalty for one extra parameter is log(n) = {np.log(n_train):.1f} nats, fixed. The fit gain from an extra
state grows with n: on {n_train:,} minutes even a 0.0005-nat-per-minute improvement is {0.0005 * n_train:,.0f} nats,
which buys {0.0005 * n_train / np.log(n_train):.0f} extra parameters. So with a million minutes BIC's penalty has effectively switched
off, and 'Best by BIC' just reports the largest K you allowed (your range(2, 7) => 6). It is the range
ceiling choosing K, not the data. The VAL column is the fairer test: it scores each model on a year it
never saw, so states that only memorise TRAIN noise stop helping there. If VAL ALSO keeps improving up to
the top of the range, the range is still too narrow to say anything about K; widen K_RANGE before trusting
any K, and remember that more states here just means finer shades of volatility (see the state table).""")

bic_best = int(bic.loc[bic['BIC (lower = better)'].idxmin(), 'states K'])
val_best = int(bic.loc[bic['VAL log-lik per minute (OOS, higher = better)'].idxmax(), 'states K'])
K = K_OVERRIDE or val_best
print(f"Best by BIC: K = {bic_best} (top of range = {max(K_RANGE)}). Best by VAL log-likelihood: K = {val_best}. "
      f"USING K = {K}{' (K_OVERRIDE)' if K_OVERRIDE else ''}.")
model = models[K]
print(f"[{len(K_RANGE)} fits in {time.perf_counter() - t0:.1f} s]")

# ----------------------------------------------------------------------------- forward-only filtered states
# WHY NOT model.predict() OR model.predict_proba():
#   predict() is Viterbi: it picks the single most likely path of states over the WHOLE sequence, so the
#   label on minute t is chosen partly by what happened at t+1 ... end of day. predict_proba() is the
#   forward-BACKWARD algorithm: also smoothed, also uses bars after t. A live trader at minute t has
#   neither. Calling predict_proba on the prefix X[:t+1] and taking the last row IS the filtered belief,
#   but doing that for every t is O(T^2): about 10^12 state-steps on a million minutes. So the forward
#   pass is written out below: O(T x K^2), one sweep, and alpha[t] uses only bars <= t by construction.
#   The belief is reset to the start distribution on each day's first bar (days are separate sequences).
t0 = time.perf_counter()
logB = np.column_stack([multivariate_normal(model.means_[k], model.covars_[k], allow_singular=True).logpdf(X)
                        for k in range(K)])                          # (T, K) log density of each bar in each state
A = model.transmat_                                                   # (K, K)  A[i, j] = P(next = j | now = i)
pi = model.startprob_                                                 # (K,)


def forward_filter(logB, A, pi, day_starts):
    """Filtered state probabilities P(state_t | x_1..x_t). Probability domain with per-step normalisation,
    which is numerically safe because each step rescales to sum 1 (the scaling trick from Rabiner 1989)."""
    T, K = logB.shape
    alpha = np.empty((T, K))
    prev = None
    for t in range(T):
        b = np.exp(logB[t] - logB[t].max())                          # emission likelihoods, rescaled
        prior = pi if (t == 0 or day_starts[t]) else prev @ A         # predict one step, or reset at day start
        a = prior * b
        s = a.sum()
        prev = a / s if s > 0 else prior                              # normalise => this row is the belief at t
        alpha[t] = prev
    return alpha


alpha = forward_filter(logB, A, pi, day_starts)
state = alpha.argmax(axis=1)                                           # the state a live system would have called
df['state'] = state
df['state_conf'] = alpha.max(axis=1)
print(f"\n[forward filter over {len(X):,} minutes in {time.perf_counter() - t0:.1f} s]")

# what the states are: they will differ in SPREAD (volatility), not in direction; see the review, section 3
st = df.groupby('state').agg(minutes=('log_ret', 'size'), mean_ret_bp=('log_ret', lambda s: s.mean() * 1e4),
                             std_ret_bp=('log_ret', lambda s: s.std() * 1e4),
                             avg_confidence=('state_conf', 'mean'))
st['share %'] = 100 * st['minutes'] / st['minutes'].sum()
print("\nWhat the states look like (1-minute return in basis points, 1 bp = 0.01%):")
print(st.to_string(float_format=lambda v: f'{v:,.3f}'))
print("Read: 'mean_ret_bp' is the direction, 'std_ret_bp' is the size. If the states differ in std by a factor "
      "of 2-3 and in mean by a fraction of a basis point, the model has found volatility regimes, not direction.")

# ----------------------------------------------------------------------------- outcomes (same day only)
# For minute i: y_up = did any close in bars i+1 .. i+30 reach close_i x (1 + TP)?  (your cell A)
#               y_tpfirst = did +TP come before -SL (1 = yes, 0 = SL first, NaN = neither touched)  (cell B)
# Valid only if bars i+1 .. i+30 are on the same day (this replaces your 'no gap > 120 s' check).
t0 = time.perf_counter()
close = df['close'].to_numpy()
T = len(df)
pos_in_day = np.zeros(T, dtype=int)
day_len = np.zeros(T, dtype=int)
start = 0
for L in lengths_all:
    pos_in_day[start:start + L] = np.arange(L)
    day_len[start:start + L] = L
    start += L
valid = (pos_in_day + LOOKAHEAD_MIN) < day_len            # 30 more bars exist on the same day

# future max / min close over the next 30 bars, and the first-touch order
fut_max = np.full(T, -np.inf)
fut_min = np.full(T, np.inf)
first_tp = np.full(T, LOOKAHEAD_MIN + 1)
first_sl = np.full(T, LOOKAHEAD_MIN + 1)
for h in range(1, LOOKAHEAD_MIN + 1):
    c = np.r_[close[h:], np.full(h, np.nan)]
    r = c / close - 1
    fut_max = np.fmax(fut_max, c)
    fut_min = np.fmin(fut_min, c)
    first_tp = np.where((r >= TP) & (first_tp > LOOKAHEAD_MIN), h, first_tp)
    first_sl = np.where((r <= -SL) & (first_sl > LOOKAHEAD_MIN), h, first_sl)
y_up = (fut_max >= close * (1 + TP)) & valid
touched = valid & ((first_tp <= LOOKAHEAD_MIN) | (first_sl <= LOOKAHEAD_MIN))
y_tpfirst = touched & (first_tp < first_sl)          # a same-bar tie (both on the same close) is impossible with closes
timeout = valid & ~touched

# 30-minute clock slot: 09:15-09:44 is slot 0, 09:45-10:14 slot 1, ... (the review shows a 27-point swing by clock)
minute_of_day = df.index.hour * 60 + df.index.minute
slot = np.asarray((minute_of_day - (9 * 60 + 15)) // 30)
N_SLOTS = int(slot.max()) + 1
slot_label = {s: f"{(9 * 60 + 15 + 30 * s) // 60:02d}:{(9 * 60 + 15 + 30 * s) % 60:02d}" for s in range(N_SLOTS)}
print(f"[outcomes in {time.perf_counter() - t0:.1f} s]")


# ----------------------------------------------------------------------------- walk-forward conditional rates
# The estimate a trader standing at minute i could actually have computed: count only matches j whose
# 30-minute window had already CLOSED (j + 30 <= i), in the same state and the same clock slot. Implemented
# with cumulative sums shifted by 30, so it is exact and O(T) instead of a loop over every (i, j) pair.
def walk_forward_rate(key, n_keys, y, ok):
    """For every i: (#hits, #tries) among j < i - LOOKAHEAD with key[j] == key[i], ok[j] True."""
    hits = np.zeros(T)
    tries = np.zeros(T)
    for kk in range(n_keys):
        sel = (key == kk)
        cum_n = np.cumsum(sel & ok).astype(float)
        cum_k = np.cumsum(sel & ok & y).astype(float)
        # value known at i = cumulative through position i - LOOKAHEAD - 1 (window of j ends at j + 30 <= i)
        sh_n = np.r_[np.zeros(LOOKAHEAD_MIN + 1), cum_n[:-LOOKAHEAD_MIN - 1]]
        sh_k = np.r_[np.zeros(LOOKAHEAD_MIN + 1), cum_k[:-LOOKAHEAD_MIN - 1]]
        hits[sel] = sh_k[sel]
        tries[sel] = sh_n[sel]
    return hits, tries


t0 = time.perf_counter()
key_state_slot = state * N_SLOTS + slot
# cell A: P(+0.1% touched within 30 min)
kA, nA = walk_forward_rate(key_state_slot, K * N_SLOTS, y_up, valid)          # conditional on state AND slot
kA0, nA0 = walk_forward_rate(slot, N_SLOTS, y_up, valid)                      # base rate: slot only
# cell B: P(TP first | one barrier touched)
kB, nB = walk_forward_rate(key_state_slot, K * N_SLOTS, y_tpfirst, touched)
kB0, nB0 = walk_forward_rate(slot, N_SLOTS, y_tpfirst, touched)
kTO, nTO = walk_forward_rate(key_state_slot, K * N_SLOTS, timeout, valid)     # timeout share
with np.errstate(invalid='ignore', divide='ignore'):
    pA, baseA = kA / nA, kA0 / nA0
    pB, baseB = kB / nB, kB0 / nB0
    pTO = kTO / nTO
print(f"[walk-forward rates in {time.perf_counter() - t0:.1f} s]")

# ----------------------------------------------------------------------------- break-even thresholds
BE_B = (SL + COST) / (TP + SL)                       # take-profit-first rate needed to end flat, resolved windows only
print("\n" + "=" * 110)
print("THRESHOLDS: yours, against the base rate and against the cost")
print("=" * 110)
print(f"Cell B (TP +{TP:.1%} before SL -{SL:.1%}): your THRESH = 0.55. Break-even after {COST:.4%} cost = "
      f"(SL + cost)/(TP + SL) = {BE_B:.3f}. A win pays {TP - COST:.4%} of spot, a loss costs {SL + COST:.4%}.")
print(f"Cell A (+{TP:.1%} touched within {LOOKAHEAD_MIN} min): your THRESH = 0.60. There is NO break-even for a touch "
      f"probability: without a stop and an exit price a touch is not a trade, so 0.60 is a number with nothing to "
      f"compare it to except the base rate below.")


# ----------------------------------------------------------------------------- TEST-period tables
def edge_table(p_cond, n_cond, y, ok, label):
    """On TEST minutes: for each (state, slot), the REALISED rate, the slot base rate, the edge and its t-stat.
    'walk-forward P at last TEST minute' is what a live query at the end of TEST would have printed."""
    out = []
    m_test = is_test & ok
    for s in range(K):
        for sl in range(N_SLOTS):
            sel = m_test & (state == s) & (slot == sl)
            base_sel = m_test & (slot == sl)
            n = int(sel.sum())
            if n == 0:
                continue
            rate = y[sel].mean()
            base = y[base_sel].mean()
            nb = int(base_sel.sum())
            se = np.sqrt(rate * (1 - rate) / n + base * (1 - base) / nb) if n > 1 else np.nan
            last = np.where(sel)[0][-1]
            out.append({'state': s, 'slot starts': slot_label[sl], 'TEST minutes n': n,
                        f'{label} realised %': 100 * rate, 'slot base rate %': 100 * base,
                        'edge (pts)': 100 * (rate - base), 't-stat of edge': (rate - base) / se if se else np.nan,
                        'walk-forward P at last TEST minute %': 100 * p_cond[last], 'its history n': int(n_cond[last])})
    return pd.DataFrame(out)


pd.set_option('display.float_format', lambda v: f'{v:,.1f}')
print("\n" + "=" * 110)
print(f"CELL A on TEST ({df.index[is_test][0].date()} to {df.index[-1].date()}): P(+{TP:.1%} within {LOOKAHEAD_MIN} min) by state "
      f"and 30-minute clock slot, against the slot's base rate")
print("=" * 110)
tA = edge_table(pA, nA, y_up, valid, 'up-touch')
print(tA[tA['TEST minutes n'] >= MIN_HISTORY_SAMPLES].to_string(index=False))
print(f"({int((tA['TEST minutes n'] < MIN_HISTORY_SAMPLES).sum())} rows with n < {MIN_HISTORY_SAMPLES} hidden: too few minutes to mean anything)")
print(f"Unconditional base rate on TEST (any state, any slot): {100 * y_up[is_test & valid].mean():.1f}%  "
      f"<- your 0.60 threshold has to beat THIS, and it moves with the clock, not with the state.")
big = tA[tA['TEST minutes n'] >= MIN_HISTORY_SAMPLES]
print(f"Rows with n >= {MIN_HISTORY_SAMPLES} and edge t-stat > 2: {int((big['t-stat of edge'] > 2).sum())} of {len(big)}; "
      f"largest edge {big['edge (pts)'].max():+.1f} points, smallest {big['edge (pts)'].min():+.1f}.")

print("\n" + "=" * 110)
print(f"CELL B on TEST: P(TP first | a barrier was touched) by state and slot, against the slot's base rate")
print("=" * 110)
tB = edge_table(pB, nB, y_tpfirst, touched, 'TP-first')
print(tB[tB['TEST minutes n'] >= MIN_HISTORY_SAMPLES].to_string(index=False))
print(f"({int((tB['TEST minutes n'] < MIN_HISTORY_SAMPLES).sum())} rows with n < {MIN_HISTORY_SAMPLES} hidden)")
share_timeout = timeout[is_test & valid].mean()
# break-even among resolved windows once timeouts (paid the round trip, closed flat) are charged too
resolved = 1 - share_timeout
be_with_timeouts = (resolved * (SL + COST) + share_timeout * COST) / (resolved * (TP + SL))
print(f"Unconditional TP-first base rate on TEST: {100 * y_tpfirst[is_test & touched].mean():.1f}%. "
      f"Break-even after cost: {100 * BE_B:.1f}% (your 0.55 = {100 * 0.55:.0f}%).")
print(f"Timeouts (neither barrier touched) on TEST: {100 * share_timeout:.1f}% of windows. A timeout still pays the round "
      f"trip, so counting them the break-even TP-first rate among resolved windows is {100 * be_with_timeouts:.1f}%.")
bigB = tB[tB['TEST minutes n'] >= MIN_HISTORY_SAMPLES]
print(f"Rows with n >= {MIN_HISTORY_SAMPLES} whose realised TP-first rate clears {100 * BE_B:.1f}%: "
      f"{int((bigB['TP-first realised %'] > 100 * BE_B).sum())} of {len(bigB)}. Best row {bigB['TP-first realised %'].max():.1f}%.")

# would your rule have made money? every TEST minute where the walk-forward P >= your threshold
for label, p, hist_n, thr, y, ok, be in (('Cell A', pA, nA, 0.60, y_up, valid, None),
                                         ('Cell B', pB, nB, 0.55, y_tpfirst, touched, BE_B)):
    fire = is_test & ok & (p >= thr) & (hist_n >= MIN_HISTORY_SAMPLES)
    n = int(fire.sum())
    if n:
        realised = y[fire].mean()
        msg = f"{label}: your rule (walk-forward P >= {thr:.2f}, history >= {MIN_HISTORY_SAMPLES}) fired on {n:,} TEST minutes; " \
              f"realised rate on those minutes {100 * realised:.1f}%"
        if be is not None:
            net = realised * (TP - COST) - (1 - realised) * (SL + COST)
            msg += f"; break-even {100 * be:.1f}%; expected net per trade {100 * net:+.4f}% of spot " \
                   f"(= {net * 23400:+.1f} points at 23,400)"
        print(msg)
    else:
        print(f"{label}: your rule (walk-forward P >= {thr:.2f}) never fired on TEST.")


# ----------------------------------------------------------------------------- your two single queries
def query(ts, p, k, n, base, label, thresh, be=None):
    qt = pd.Timestamp(ts)
    if qt < df.index[0] or qt > df.index[-1]:
        print(f"\n{label} query {ts}: outside the loaded data ({df.index[0]} to {df.index[-1]}); "
              f"{'set QUICK_TEST=0 for the full file' if QUICK_TEST else 'pick another timestamp'}.")
        return
    i = df.index.get_indexer([qt], method='ffill')[0]
    print(f"\n{label} query at {df.index[i]}  close {close[i]:.2f}  filtered state {state[i]} "
          f"(confidence {alpha[i].max():.2f}; the other states had {np.round(np.sort(alpha[i])[:-1][::-1], 2).tolist()})")
    print(f"  slot {slot_label[slot[i]]}; history = same state AND same slot, windows closed before this minute: n = {int(n[i]):,}")
    print(f"  walk-forward P = {100 * p[i]:.1f}%   base rate for this slot (any state) = {100 * base[i]:.1f}%   "
          f"edge = {100 * (p[i] - base[i]):+.1f} points")
    verdict = f"  your threshold {thresh:.2f}: {'met' if p[i] >= thresh else 'not met'}"
    if be is not None:
        verdict += f"; break-even after cost {be:.3f}: {'cleared' if p[i] >= be else 'NOT cleared'}"
    print(verdict + (f"; only {int(n[i])} matches (< {MIN_HISTORY_SAMPLES})" if n[i] < MIN_HISTORY_SAMPLES else ""))


query(QUERY_TIME_A, pA, kA, nA, baseA, 'Cell A', 0.60)
query(QUERY_TIME_B, pB, kB, nB, baseB, 'Cell B', 0.55, BE_B)

print("\n" + "-" * 110)
print("THE THREE THINGS TO TAKE AWAY")
print(f" 1. The state label no longer uses the future. Filtered beliefs flicker more than Viterbi's smoothed path; that is "
      f"the honest amount of certainty a live system has (average confidence {df['state_conf'].mean():.2f}).")
print(f" 2. The states differ in SIZE of move (std), barely in direction (mean). So 'P(+0.1% within 30 min | state)' mostly "
      f"says how volatile it is, and the clock slot moves that probability more than the state does.")
print(f" 3. Cell B's bar is {100 * BE_B:.1f}% after cost ({100 * be_with_timeouts:.1f}% once timeouts pay too), not 55%. "
      f"Cell A's 0.60 has no cost-based meaning at all. Neither is a trading decision as written.")
