"""
Rows 65 and 66 - NIFTY'S VOLATILITY SKEW (phase 2: the registered tests).

WHY IT EXISTS
research/vol-skew-design.md drew up two tests on real out-of-the-money option prices, registered as roadmap rows 65 and 66
before any skew was computed. Row 65: does the tilt of the smile (SKEW, the 25-delta put's implied deviation minus the
25-delta call's, over the at-the-money one) improve the forecast of the week's realised variance beyond the at-the-money
level? Row 66: once the market's direction is hedged out with futures, is the 25-delta put dearer than the 25-delta call
for the risk it carries, after cost?

RUN
  .venv/bin/python 65_vol_skew.py --step0          step zero only: freeze the out-of-the-money spreads, read TRAIN only,
                                                   print the power check (add --save to write the freeze file and report)
  .venv/bin/python 65_vol_skew.py                  everything (needs the freeze file), prints
  .venv/bin/python 65_vol_skew.py --save           ... and writes results/65_vol_skew.md
WRITES ONLY data/options/skew_cache/ (the 14:31-14:45 option bars, per year, built when missing; the freeze file, written
once and never overwritten) and results/65_vol_skew.md (--save). No download. No Dhan option bar stamped 15:00 or later is
kept: the loader's rows are cut to 14:31-14:45 the moment they arrive, and the script asserts it.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib
import json
import re
import sys
import textwrap
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

import costs
import dhan_loader as dl
import option_chain_loader as ocl
from mclib import check_markdown, worst_run_rs

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data" / "options" / "skew_cache"
FROZEN = CACHE / "rows6566_frozen.json"
TEST_STAMP = CACHE / "rows6566_test_read.json"
STEP0_RECORD = CACHE / "rows6566_step0_record.json"
STEP0_KEYS = ("sig0", "rho0", "r2_m0", "skew_mean", "skew_median", "skew_sd", "corr", "registered_rescaled",
              "sim_effect", "d_sd", "d_sd_x", "d_detect_rs", "d_detect_x", "d_once_detect_x", "skew_visible",
              "put_prem_rs", "w_atm_median")
REPORT = ROOT / "results" / "65_vol_skew.md"
ROADMAP = ROOT / "research" / "roadmap.md"
INDEX_MINUTE = ROOT / "data" / "NIFTY 50_minute.csv"
YAHOO = ROOT / "data" / "NIFTY 50_yahoo_daily.csv"
VIXFILE = ROOT / "data" / "INDIA VIX_yahoo_daily.csv"

LOT = 75                       # units per lot in every table (rows 56-64)
LOT_NOW = 65                   # the lot in force from January 2026, for sizing
Z = 0.674                      # the 25-delta point in standard deviations
CAPITAL = 1_000_000
DD_LIMIT = 0.20
MARGIN_LEG = 166_935           # one short at-the-money option, lot of 65, 18 Sep 2026 (row 50's report)
MARGIN_STRANGLE = 197_612      # short at-the-money straddle, lot of 65, same source
SPOT_SWITCH = pd.Timestamp("2026-05-15")   # the minute file stops at 13:20 that day; Dhan's spot from here on
TRAIN_END = pd.Timestamp("2022-12-31")
TEST1_END = pd.Timestamp("2024-10-31")
DROPS = {pd.Timestamp("2021-11-04"): "registered drop: a Diwali evening session (60 index bars, 18:15-19:14)",
         pd.Timestamp("2023-06-23"): "registered drop: its stated reason, no 14:45 index bar, does not hold (the index file "
                                     "has the bar); the real fault is the contract's label, 2023-06-29, a holiday: it "
                                     "expired on 2023-06-28, so the cycle has no expiry day of its own"}
NW_LAGS = 4
TEST_WEEKS_REGISTERED = 176
SIM_DRAWS = 2000
SIM_BLOCK = 8
KNS_SHARE = 0.40               # the registered row's "about 40%" premium share (Kozhan, Neuberger and Schneider)
REG_HASH = {"65": "7528427f1ef86f8ed168a27e0afd62d5bfcbdc5bd1e88aa1ca893581a9a38387",
            "66": "2b6c872f38abecee845094a9ae2dd7b1942b4416ab071d51d0b0ac3cc9ef0cb9"}
WINDOW = ("14:31", "14:45")
MARK_WINDOW = ("14:41", "14:45")

RULES = """\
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
               so all-in is understated). Profit a month = the average a week x 52 / 12."""

SEEN_BEFORE = """\
WHAT WAS SEEN BEFORE THESE RULES WERE FIXED (2026-10-02; stated so the reader can judge)
    The design phase (research/vol-skew-design.md, section 8.7): Dhan's iv column against parity on 2025-09-03 11:00, a
    day-to-expiry list of the Kaggle files, the strike-coverage count, the gmshroff quote-coverage count, two model
    simulations and a 2015-2019 volatility ballpark; no skew value over time, spread, skew-return relation or trade.
    This phase, before the rules: the docstrings of the loaders, costs.py, mclib.py and 62_real_spread.py; the
    expiry of every Kaggle file (from its first symbol) and the cycle count it gives (253 entry days, 252 unique, 156
    and 96 by expiry before the two drops); the strikes that traded at 14:31-14:45 on 2020-01-03 (TRAIN) and the index
    closes 14:40-14:46 that day; on 2025-09-03 (a TEST day) the list of strikes and the count of traded contracts per
    minute at 14:31-14:45 (no price looked at); the first and last rows of the index, India VIX, Yahoo and gmshroff
    files. No option price from any TEST week was looked at."""

LIMITS = """\
KNOWN LIMITS, stated up front
    The Kaggle and Dhan files hold last trades, not quotes: a minute's close can sit at the bid or the ask, which adds
    noise to every w; the median over up to 15 minutes damps it. The hedge is measured on the parity forward, not a
    traded future: a live hedge with the monthly future would carry basis risk not charged here. The out-of-the-money
    spread is measured on 2023-08 to 2025-12 quotes and applied to 2020-2026, which assumes spreads in 2020-2022 were no
    wider. No margin figure for one short out-of-the-money leg is on file. Licence of the option data unknown: private
    research only."""


# ---------------------------------------------------------------------------------------------------------------- helpers

def hm_int(ts: pd.Series) -> np.ndarray:
    return (ts.dt.hour * 100 + ts.dt.minute).to_numpy()


def stat(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    n = len(v)
    if n < 2:
        return dict(n=n, mean=(v.mean() if n else np.nan), sd=np.nan, t=np.nan)
    m, sd = v.mean(), v.std(ddof=1)
    return dict(n=n, mean=m, sd=sd, t=(m / (sd / np.sqrt(n)) if sd > 0 else np.nan))


def b76(F, K, w, call):
    if w <= 0:
        return max(F - K, 0.0) if call else max(K - F, 0.0)
    d1 = np.log(F / K) / w + w / 2
    c = F * norm.cdf(d1) - K * norm.cdf(d1 - w)
    return c if call else c - (F - K)


def solve_w(price, F, K, call):
    """Total implied deviation from an undiscounted Black-76 price; nan if the price admits none."""
    if not (np.isfinite(price) and np.isfinite(F) and F > 0 and K > 0):
        return np.nan
    intrinsic = max(F - K, 0.0) if call else max(K - F, 0.0)
    cap = F if call else K
    if price <= intrinsic + 1e-9 or price >= cap:
        return np.nan
    f = lambda w: b76(F, K, w, call) - price
    hi = 3.0
    if f(hi) < 0:
        return np.nan
    return brentq(f, 1e-8, hi, xtol=1e-12, maxiter=200)


def delta_of(price, F, K, call):
    """Black-76 delta from a price; (delta, ok)."""
    intrinsic = max(F - K, 0.0) if call else max(K - F, 0.0)
    cap = F if call else K
    if not (np.isfinite(price) and np.isfinite(F)):
        return np.nan, False
    if price >= cap:
        return np.nan, False
    if price <= intrinsic + 1e-9:
        itm = (F > K) if call else (K > F)
        return ((1.0 if call else -1.0) if itm else 0.0), True
    w = solve_w(price, F, K, call)
    if not np.isfinite(w):
        return np.nan, False
    d1 = np.log(F / K) / w + w / 2
    return (norm.cdf(d1) if call else norm.cdf(d1) - 1.0), True


def nearest(value, listed):
    """The listed strike nearest value; a tie goes to the lower."""
    listed = np.asarray(listed)
    d = np.abs(listed - value)
    m = d.min()
    return int(listed[d <= m + 1e-9].min())


def nw_lrv(d, lags=NW_LAGS):
    d = np.asarray(d, float)
    n = len(d)
    e = d - d.mean()
    v = e @ e / n
    for j in range(1, lags + 1):
        v += 2 * (1 - j / (lags + 1)) * (e[j:] @ e[:-j]) / n
    return v


def dm_stat(d, lags=NW_LAGS):
    d = np.asarray(d, float)
    if len(d) < lags + 3:
        return np.nan
    return d.mean() / np.sqrt(nw_lrv(d, lags) / len(d))


def ols(y, X):
    y, X = np.asarray(y, float), np.asarray(X, float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta, y - X @ beta


def ols_nw(y, X, lags=NW_LAGS):
    """Least squares with Newey-West (Bartlett) standard errors."""
    y, X = np.asarray(y, float), np.asarray(X, float)
    beta, u = ols(y, X)
    XtXi = np.linalg.inv(X.T @ X)
    Xu = X * u[:, None]
    S = Xu.T @ Xu
    for j in range(1, lags + 1):
        G = Xu[j:].T @ Xu[:-j]
        S += (1 - j / (lags + 1)) * (G + G.T)
    V = XtXi @ S @ XtXi
    se = np.sqrt(np.diag(V))
    return beta, se, u


def lag1(x):
    x = np.asarray(x, float)
    x = x - x.mean()
    return float((x[1:] @ x[:-1]) / (x @ x)) if len(x) > 2 else np.nan


# ---------------------------------------------------------------------------------------------------------------- index

_IX = None


def load_index() -> pd.Series:
    """One close a minute: the minute file before 2026-05-15, Dhan's spot from then on."""
    global _IX
    if _IX is None:
        ix = pd.read_csv(INDEX_MINUTE, usecols=["date", "close"])
        ix["date"] = pd.to_datetime(ix["date"], format="%Y-%m-%d %H:%M:%S")
        ix = ix.drop_duplicates("date").sort_values("date").set_index("date")["close"].astype(float)
        ix = ix[ix.index < SPOT_SWITCH]
        sp = dl.load_spot(SPOT_SWITCH, None).astype(float)
        s = pd.concat([ix, sp]).sort_index()
        _IX = s[~s.index.duplicated(keep="first")]
    return _IX


def day_bars(ix: pd.Series, day: pd.Timestamp) -> pd.Series:
    lo = ix.index.searchsorted(day)
    hi = ix.index.searchsorted(day + pd.Timedelta(days=1))
    return ix.iloc[lo:hi]


def asof(bars: pd.Series, ts: pd.Timestamp) -> float:
    pos = bars.index.searchsorted(ts, side="right") - 1
    return float(bars.iloc[pos]) if pos >= 0 else np.nan


def trading_days() -> pd.DatetimeIndex:
    ix = load_index()
    return pd.DatetimeIndex(np.unique(ix.index.normalize()))


# ---------------------------------------------------------------------------------------------------------------- cycles

def kaggle_file_expiry() -> pd.Series:
    out = {}
    for d in ocl.available_days():
        with open(ocl.day_path(d)) as f:
            f.readline()
            sym = f.readline().split(",")[2]
        m = re.match(ocl.SYMBOL_RE, sym)
        out[d] = pd.to_datetime(m.group(1), format="%d%b%y")
    return pd.Series(out).sort_index()


def kaggle_cycles() -> pd.DataFrame:
    fx = kaggle_file_expiry()
    days = list(fx.index)
    dayset = set(days)
    rows = []
    for e in sorted(set(fx.values)):
        e = pd.Timestamp(e)
        after = [d for d in days if d > e]
        if not after:
            continue
        entry = after[0]
        exp = pd.Timestamp(fx[entry])
        if exp <= entry:
            continue
        rows.append(dict(entry=entry, expiry=exp, source="kaggle", expiry_is_day=exp in dayset))
    c = pd.DataFrame(rows).drop_duplicates("entry").reset_index(drop=True)
    # a cycle whose symbol date is not a file day keeps the entry only if it is a registered drop (it is then dropped)
    c = c[c["expiry_is_day"] | c["entry"].isin(list(DROPS))].reset_index(drop=True)
    c["days"] = [[d for d in days if r.entry <= d <= r.expiry] for r in c.itertuples()]
    return c.drop(columns="expiry_is_day")


def dhan_cycles() -> pd.DataFrame:
    ec = dl.expiry_codes()
    c1 = ec[ec["expiry_code"] == 1].set_index("date")["expiry"].sort_index()
    days = list(pd.DatetimeIndex(dl.available_days()))
    dayset = set(days)
    exp_days = [d for d in days if d in c1.index and pd.Timestamp(c1[d]) == d]
    rows = []
    for e in exp_days:
        after = [d for d in days if d > e]
        if not after:
            continue
        entry = after[0]
        exp = pd.Timestamp(c1[entry])
        if exp <= entry or exp not in dayset:
            continue
        rows.append(dict(entry=entry, expiry=exp, source="dhan"))
    c = pd.DataFrame(rows).drop_duplicates("entry").reset_index(drop=True)
    c["days"] = [[d for d in days if r.entry <= d <= r.expiry] for r in c.itertuples()]
    return c


def all_cycles() -> pd.DataFrame:
    c = pd.concat([kaggle_cycles(), dhan_cycles()], ignore_index=True)
    c["half"] = np.where(c["expiry"] <= TRAIN_END, "TRAIN",
                         np.where(c["expiry"] <= TEST1_END, "TEST 2023-01 to 2024-10", "TEST 2025-01 to 2026-07"))
    return c.sort_values("entry").reset_index(drop=True)


# ---------------------------------------------------------------------------------------------------------------- caches

def _win(df: pd.DataFrame) -> pd.DataFrame:
    h = hm_int(df["timestamp"])
    return df[(h >= 1431) & (h <= 1445)]


def kaggle_year(year: int):
    """14:31-14:45 bars of every Kaggle day in `year`, and each day's listed strikes (cached)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    bp, sp = CACHE / f"kaggle_1431_1445_{year}.csv.gz", CACHE / f"kaggle_strikes_{year}.csv.gz"
    if not (bp.exists() and sp.exists()):
        t0 = time.time()
        bars, strikes = [], []
        for d in ocl.available_days(f"{year}-01-01", f"{year}-12-31"):
            df = ocl.load_chain(d)
            strikes.append(dict(day=d.strftime("%Y-%m-%d"), expiries=" ".join(sorted({str(pd.Timestamp(e).date())
                                                                                      for e in df["expiry"].unique()})),
                                strikes=" ".join(str(int(k)) for k in sorted(df["strike"].unique()))))
            bars.append(_win(df)[["timestamp", "expiry", "strike", "type", "close", "volume"]])
        b = pd.concat(bars, ignore_index=True)
        b["timestamp"] = b["timestamp"].dt.strftime("%Y-%m-%d %H:%M")
        b["expiry"] = pd.to_datetime(b["expiry"]).dt.strftime("%Y-%m-%d")
        b.to_csv(bp, index=False, compression="gzip")
        pd.DataFrame(strikes).to_csv(sp, index=False, compression="gzip")
        print(f"  built {bp.name} ({len(b):,} bars) in {time.time() - t0:.0f}s", flush=True)
    b = pd.read_csv(bp)
    b["timestamp"] = pd.to_datetime(b["timestamp"], format="%Y-%m-%d %H:%M")
    b["expiry"] = pd.to_datetime(b["expiry"], format="%Y-%m-%d")
    s = pd.read_csv(sp)
    listed = {pd.Timestamp(r.day): np.array([int(x) for x in str(r.strikes).split()]) for r in s.itertuples()}
    return b, listed


def dhan_year(year: int) -> pd.DataFrame:
    """14:31-14:45 traded bars of every Dhan day in `year` (cached). Cut to the window the moment they load."""
    CACHE.mkdir(parents=True, exist_ok=True)
    bp = CACHE / f"dhan_1431_1445_{year}.csv.gz"
    if not bp.exists():
        t0 = time.time()
        days = pd.DatetimeIndex(dl.available_days(f"{year}-01-01", f"{year}-12-31"))
        out = []
        for per in sorted({d.to_period("M") for d in days}):
            lo, hi = per.start_time.normalize(), per.end_time.normalize()
            m = dl.load_dhan(lo, hi)
            m = _win(m)[["timestamp", "expiry", "strike", "type", "close", "volume"]].copy()
            dl._MONTHS.clear()
            assert hm_int(m["timestamp"]).max() <= 1445, "a Dhan bar stamped after 14:45 was kept"
            out.append(m)
        b = pd.concat(out, ignore_index=True)
        b["timestamp"] = b["timestamp"].dt.strftime("%Y-%m-%d %H:%M")
        b["expiry"] = pd.to_datetime(b["expiry"]).dt.strftime("%Y-%m-%d")
        b.to_csv(bp, index=False, compression="gzip")
        print(f"  built {bp.name} ({len(b):,} bars) in {time.time() - t0:.0f}s", flush=True)
    b = pd.read_csv(bp)
    b["timestamp"] = pd.to_datetime(b["timestamp"], format="%Y-%m-%d %H:%M")
    b["expiry"] = pd.to_datetime(b["expiry"], format="%Y-%m-%d")
    assert hm_int(b["timestamp"]).max() <= 1445 and hm_int(b["timestamp"]).min() >= 1431
    return b


class Bars:
    """Window bars for a set of years, with per-day lookups."""

    def __init__(self, years_kaggle, years_dhan):
        kb, self.listed = [], {}
        for y in years_kaggle:
            b, lst = kaggle_year(y)
            kb.append(b.assign(src="kaggle"))
            self.listed.update(lst)
        db = [dhan_year(y).assign(src="dhan") for y in years_dhan]
        allb = pd.concat(kb + db, ignore_index=True)
        allb["day"] = allb["timestamp"].dt.normalize()
        allb["hm"] = allb["timestamp"].dt.strftime("%H:%M")
        self.by_day = {d: g for d, g in allb.groupby("day")}
        self.dhan_days = set(allb.loc[allb["src"] == "dhan", "day"].unique())
        self._px = {}

    def prices(self, day, expiry):
        """{(hh:mm, strike, 'CE'/'PE'): close} for the day's contract of `expiry`."""
        key = (day, expiry)
        if key not in self._px:
            g = self.by_day.get(day)
            if g is None:
                self._px[key] = {}
            else:
                g = g[g["expiry"] == expiry]
                self._px[key] = {(h, int(k), t): float(c) for h, k, t, c in
                                 zip(g["hm"], g["strike"], g["type"], g["close"])}
        return self._px[key]

    def listed_strikes(self, day, around: float):
        if day in self.dhan_days:
            base = 50 * np.floor(around * 0.80 / 50)
            return np.arange(base, 50 * np.ceil(around * 1.20 / 50) + 50, 50).astype(int)
        return self.listed.get(day, np.array([], int))


# ---------------------------------------------------------------------------------------------------------------- S1

MINUTES = [f"14:{m:02d}" for m in range(31, 46)]


def w_at(px, hm, K, F):
    """w at strike K in minute hm: the put's below F, the call's at or above."""
    call = K >= F
    p = px.get((hm, int(K), "CE" if call else "PE"))
    if p is None:
        return np.nan, np.nan
    return solve_w(p, F, K, call), p


def read_minute(px, hm, S, listed):
    K = nearest(S, listed)
    c, p = px.get((hm, K, "CE")), px.get((hm, K, "PE"))
    if c is None or p is None:
        return None
    F = K + c - p
    w_atm = solve_w(c, F, K, True) if K >= F else solve_w(p, F, K, False)
    if not np.isfinite(w_atm) or w_atm <= 0:
        return None
    out = dict(hm=hm, K=K, F=F, w_atm=w_atm)
    for side, zt in (("put", -Z), ("call", Z)):
        target = F * np.exp(zt * w_atm)
        lo = listed[listed <= target]
        hi = listed[listed > target]
        if len(lo) == 0 or len(hi) == 0:
            return None
        klo, khi = int(lo.max()), int(hi.min())
        wlo, plo = w_at(px, hm, klo, F)
        whi, phi = w_at(px, hm, khi, F)
        if not (np.isfinite(wlo) and np.isfinite(whi)):
            return None
        zlo, zhi = np.log(klo / F) / w_atm, np.log(khi / F) / w_atm
        frac = (zt - zlo) / (zhi - zlo)
        out[f"w_{side}"] = wlo + (whi - wlo) * frac
        same_side = (khi < F) if side == "put" else (klo >= F)
        out[f"p_{side}"] = (plo + (phi - plo) * frac) if same_side else np.nan
        out[f"k_{side}"] = (klo, khi)
    out["skew"] = (out["w_put"] - out["w_call"]) / w_atm
    out["put_wing"] = (out["w_put"] - w_atm) / w_atm
    out["call_wing"] = (out["w_call"] - w_atm) / w_atm
    out["ivar"] = w_atm ** 2
    out["ratio"] = out["p_put"] / out["p_call"] if np.isfinite(out["p_put"]) and np.isfinite(out["p_call"]) else np.nan
    return out


def read_week(bars: Bars, ix: pd.Series, cyc) -> dict:
    day, exp = cyc.entry, cyc.expiry
    px = bars.prices(day, exp)
    ib = day_bars(ix, day)
    rec = dict(entry=day, expiry=exp, valid_minutes=0)
    rows = []
    for hm in MINUTES:
        S = asof(ib, day + pd.Timedelta(hours=int(hm[:2]), minutes=int(hm[3:])))
        if not np.isfinite(S):
            continue
        listed = bars.listed_strikes(day, S)
        if len(listed) == 0:
            continue
        r = read_minute(px, hm, S, listed)
        if r is not None:
            rows.append(r)
    rec["valid_minutes"] = len(rows)
    if len(rows) >= 5:
        m = pd.DataFrame(rows)
        for k in ("skew", "put_wing", "call_wing", "ivar", "F", "w_atm"):
            rec[k] = float(np.median(m[k]))
        rr = m["ratio"].dropna()
        rec["ratio"] = float(np.median(rr)) if len(rr) else np.nan
    return rec


# ---------------------------------------------------------------------------------------------------------------- RVAR

def session_marks(bars: pd.Series, start_hm: str | None):
    """Closes at the session's 5-minute marks and its last bar."""
    if len(bars) == 0:
        return []
    day = bars.index[0].normalize()
    special = len(bars) < 300
    if not special:
        bars = bars[(bars.index >= day + pd.Timedelta("09:15:00")) & (bars.index <= day + pd.Timedelta("15:29:00"))]
    first = day + pd.Timedelta(f"{start_hm}:00") if start_hm else bars.index[0]
    last = bars.index[-1]
    marks, t = [], first
    while t < last:
        marks.append(t)
        t += pd.Timedelta(minutes=5)
    marks.append(last)
    vals = [asof(bars, m) for m in marks]
    return [v for v in vals if np.isfinite(v)]


def rvar_week(ix: pd.Series, days) -> dict:
    lr, prev_last = [], None
    for i, d in enumerate(days):
        b = day_bars(ix, d)
        if len(b) == 0:
            continue
        v = session_marks(b, "14:45" if i == 0 else None)
        if len(v) < 2:
            continue
        if prev_last is not None:
            lr.append(np.log(v[0] / prev_last))
        lr.extend(np.diff(np.log(v)))
        prev_last = v[-1]
    lr = np.asarray(lr)
    rv = float((lr ** 2).sum())
    return dict(rvar=rv, rvar_down=float((lr[lr < 0] ** 2).sum()), n_returns=len(lr))


# ---------------------------------------------------------------------------------------------------------------- S2

def leg_mark(px, K, typ, hm_list=("14:45", "14:44", "14:43", "14:42", "14:41")):
    """The leg's 14:45 close, else its last trade in 14:41-14:45: (minute, price) or (None, nan)."""
    for hm in hm_list:
        p = px.get((hm, int(K), typ))
        if p is not None:
            return hm, p
    return None, np.nan


def forward_at(px, ib, day, hm, listed_fn):
    S = asof(ib, day + pd.Timedelta(hours=int(hm[:2]), minutes=int(hm[3:])))
    if not np.isfinite(S):
        return np.nan
    listed = listed_fn(day, S)
    if len(listed) == 0:
        return np.nan
    K = nearest(S, listed)
    c, p = px.get((hm, K, "CE")), px.get((hm, K, "PE"))
    if c is None or p is None:
        return np.nan
    return K + c - p


def run_leg(bars: Bars, ix, cyc, K, typ, settle, h_side, F_week):
    """One sold leg: naked profit, daily-hedged and once-hedged profit, per lot of 75."""
    call = typ == "CE"
    px0 = bars.prices(cyc.entry, cyc.expiry)
    hm0, prem = leg_mark(px0, K, typ)
    if hm0 is None:
        return None
    payoff = max(settle - K, 0.0) if call else max(K - settle, 0.0)
    charges = costs.option_round_trip(LOT * prem, LOT * payoff, legs=1)
    naked = LOT * (prem - payoff) - charges - LOT * h_side
    naked_pre_spread = LOT * (prem - payoff) - charges
    # daily hedge
    marks, fallback = [], 0
    for i, d in enumerate(cyc.days):
        px = bars.prices(d, cyc.expiry)
        ib = day_bars(ix, d)
        hm, p = (hm0, prem) if i == 0 else leg_mark(px, K, typ)
        if hm is None:
            continue
        F = forward_at(px, ib, d, hm, bars.listed_strikes)
        if not np.isfinite(F):
            if i == 0:
                F, fallback = F_week, 1
            else:
                continue
        dlt, ok = delta_of(p, F, K, call)
        if not ok:
            if i == 0:
                return None
            continue
        marks.append((d, F, dlt * LOT))
    if not marks or marks[0][0] != cyc.entry:
        return None
    pnl, traded, h_prev = 0.0, 0.0, 0.0
    for j, (d, F, h) in enumerate(marks):
        traded += abs(h - h_prev) * F
        F_next = marks[j + 1][1] if j + 1 < len(marks) else settle
        pnl += h * (F_next - F)
        h_prev = h
    traded += abs(h_prev) * settle
    hcost = costs.futures_round_trip(traded) / 2
    F0, h0 = marks[0][1], marks[0][2]
    once_pnl = h0 * (settle - F0)
    once_cost = costs.futures_round_trip(abs(h0) * F0 + abs(h0) * settle) / 2
    return dict(K=K, sale_minute=hm0, premium=prem, payoff=payoff, charges=charges, naked=naked,
                naked_pre_spread=naked_pre_spread, hedge_pnl=pnl, hedge_cost=hcost, hedged=naked + pnl - hcost,
                once=naked + once_pnl - once_cost, marks=len(marks), fallback=fallback, delta0=h0 / LOT)


def strike_for_z(listed, F, w, zt):
    z = np.log(listed / F) / w
    d = np.abs(z - zt)
    return int(listed[d <= d.min() + 1e-12].min())


# ---------------------------------------------------------------------------------------------------------------- weeks

def load_settlement() -> pd.Series:
    y = pd.read_csv(YAHOO, usecols=["date", "close"])
    y["date"] = pd.to_datetime(y["date"])
    return y.drop_duplicates("date").set_index("date")["close"].astype(float)


def load_vix() -> pd.Series:
    v = pd.read_csv(VIXFILE, usecols=["date", "close"])
    v["date"] = pd.to_datetime(v["date"])
    return v.drop_duplicates("date").set_index("date")["close"].astype(float).dropna()


def build_weeks(bars: Bars, ix: pd.Series, cycles: pd.DataFrame, fz: dict) -> pd.DataFrame:
    settle_s, vix = load_settlement(), load_vix()
    tdays = trading_days()
    out = []
    t0 = time.time()
    for cyc in cycles.itertuples():
        rec = dict(entry=cyc.entry, expiry=cyc.expiry, source=cyc.source, half=cyc.half, n_days=len(cyc.days),
                   drop="")
        ib = day_bars(ix, cyc.entry)
        has1445 = (cyc.entry + pd.Timedelta("14:45:00")) in ib.index
        if cyc.entry in DROPS:
            rec["drop"] = DROPS[cyc.entry]
        elif not has1445:
            rec["drop"] = "no 14:45 index bar"
        elif len(ib) < 300:
            rec["drop"] = f"special session ({len(ib)} index bars)"
        if rec["drop"]:
            out.append(rec)
            continue
        rec["index_1445"] = float(ib.loc[cyc.entry + pd.Timedelta("14:45:00")])
        rec["settle"] = float(settle_s.get(cyc.expiry, np.nan))
        prev = vix[vix.index < cyc.entry]
        rec["vix_prev"] = float(prev.iloc[-1]) if len(prev) else np.nan
        rec["tau_min"] = ((cyc.expiry + pd.Timedelta("15:30:00")) - (cyc.entry + pd.Timedelta("14:45:00"))
                          ).total_seconds() / 60
        rec.update(read_week(bars, ix, cyc))
        idx_days = list(tdays[(tdays >= cyc.entry) & (tdays <= cyc.expiry)])
        rec["index_days_not_in_option_file"] = len(set(idx_days) - set(cyc.days))
        rec.update(rvar_week(ix, idx_days))
        if rec["valid_minutes"] >= 5 and np.isfinite(rec["settle"]):
            F, w = rec["F"], rec["w_atm"]
            listed = bars.listed_strikes(cyc.entry, F)
            legs = dict(put=(strike_for_z(listed, F, w, -Z), "PE", fz["h_put"]),
                        call=(strike_for_z(listed, F, w, Z), "CE", fz["h_call"]),
                        put300=(nearest(F - 300, listed), "PE", fz["h_put"]),
                        call300=(nearest(F + 300, listed), "CE", fz["h_call"]))
            for name, (K, typ, h) in legs.items():
                r = run_leg(bars, ix, cyc, K, typ, rec["settle"], h, F)
                rec[f"{name}_K"] = K
                rec[f"{name}_z"] = np.log(K / F) / w
                if r is None:
                    rec[f"{name}_ok"] = False
                    continue
                rec[f"{name}_ok"] = True
                for k2, v2 in r.items():
                    if k2 != "K":
                        rec[f"{name}_{k2}"] = v2
        out.append(rec)
    W = pd.DataFrame(out)
    print(f"  {len(W)} cycles read in {time.time() - t0:.0f}s", flush=True)
    return W


def week_ok(W: pd.DataFrame) -> pd.Series:
    return (W["drop"] == "") & (W["valid_minutes"].fillna(0) >= 5) & (W["rvar"].fillna(0) > 0)


def _flag(W: pd.DataFrame, col: str) -> pd.Series:
    if col not in W.columns:
        return pd.Series(False, index=W.index)
    return W[col].map(lambda v: v is True or v == True).astype(bool)   # noqa: E712 (NaN for dropped weeks)


def add_d(W: pd.DataFrame) -> pd.DataFrame:
    W = W.copy()
    for leg in ("put", "call", "put300", "call300"):
        W[f"{leg}_ok"] = _flag(W, f"{leg}_ok")
    both = W["put_ok"] & W["call_ok"]
    W["both"] = both
    W["D"] = np.where(both, W.get("put_hedged", np.nan) - W.get("call_hedged", np.nan), np.nan)
    W["D_once"] = np.where(both, W.get("put_once", np.nan) - W.get("call_once", np.nan), np.nan)
    W["strangle"] = np.where(both, W.get("put_naked", np.nan) + W.get("call_naked", np.nan), np.nan)
    b3 = W["put300_ok"] & W["call300_ok"]
    W["strangle300"] = np.where(b3, W.get("put300_naked", np.nan) + W.get("call300_naked", np.nan), np.nan)
    return W


def fit_models(T: pd.DataFrame):
    """M0 and M1 on the given weeks: (beta0, beta1, residuals0, residuals1)."""
    y = np.log(T["rvar"].to_numpy())
    x = np.log(T["ivar"].to_numpy())
    s = T["skew"].to_numpy()
    b0, e0 = ols(y, np.column_stack([np.ones_like(x), x]))
    b1, e1 = ols(y, np.column_stack([np.ones_like(x), x, s]))
    return b0, b1, e0, e1


def predict(T, b0, b1, level="ivar"):
    x = np.log(T[level].to_numpy())
    s = T["skew"].to_numpy()
    f0 = b0[0] + b0[1] * x
    f1 = b1[0] + b1[1] * x + b1[2] * s
    return f0, f1


# ---------------------------------------------------------------------------------------------------------------- step 0

def sim_power(x, s, u, a, b, deltas, n_train, n_test, draws=SIM_DRAWS, block=SIM_BLOCK, seed=6566):
    """The graded row-65 test on simulated weeks drawn in blocks from TRAIN, with an injected SKEW effect."""
    rng = np.random.default_rng(seed)
    n = len(x)
    sd_s, mu_s = s.std(ddof=1), s.mean()

    def idx(m):
        starts = rng.integers(0, n - block + 1, size=m // block + 2)
        return (starts[:, None] + np.arange(block)[None, :]).ravel()[:m]

    res = []
    for dl_ in deltas:
        c = dl_ / sd_s
        stats = np.empty(draws)
        for i in range(draws):
            itr, ite = idx(n_train), idx(n_test)
            ytr = a + b * x[itr] + c * (s[itr] - mu_s) + u[itr]
            yte = a + b * x[ite] + c * (s[ite] - mu_s) + u[ite]
            Xtr0 = np.column_stack([np.ones(n_train), x[itr]])
            Xtr1 = np.column_stack([Xtr0, s[itr]])
            b0_, _ = ols(ytr, Xtr0)
            b1_, _ = ols(ytr, Xtr1)
            e0 = yte - (b0_[0] + b0_[1] * x[ite])
            e1 = yte - (b1_[0] + b1_[1] * x[ite] + b1_[2] * s[ite])
            stats[i] = dm_stat(e0 ** 2 - e1 ** 2)
        res.append(dict(effect=dl_, pct=(np.exp(dl_) - 1) * 100, median_dm=float(np.median(stats)),
                        pass_share=float((stats > 2).mean() * 100)))
    return pd.DataFrame(res)


def yardstick(w):
    """Black-76: the put-minus-call price gap made by 0.10 of SKEW at the 25-delta strikes, as a share of the put."""
    Kp, Kc = np.exp(-Z * w), np.exp(Z * w)
    P0, C0 = b76(1.0, Kp, w, False), b76(1.0, Kc, w, True)
    P1, C1 = b76(1.0, Kp, w * 1.05, False), b76(1.0, Kc, w * 0.95, True)
    ratio_up = (P1 / C1) / (P0 / C0) - 1
    gap = ((P1 - C1) - (P0 - C0)) / P1
    return dict(ratio_up=ratio_up, gap_share=gap, d_share=KNS_SHARE * gap, put_pct_index=P0 * 100)


def step0_train(fz: dict) -> dict:
    """Step zero (b): TRAIN only."""
    t0 = time.time()
    ix = load_index()
    cyc = all_cycles()
    R = dict(cycles_by_half=cyc["half"].value_counts().to_dict())
    tr = cyc[cyc["half"] == "TRAIN"]
    bars = Bars(years_kaggle=[2020, 2021, 2022], years_dhan=[])
    W = add_d(build_weeks(bars, ix, tr, fz))
    R["W"] = W
    ok = week_ok(W)
    T = W[ok].copy()
    R["train_cycles"], R["train_weeks"] = len(W), int(ok.sum())
    R["train_drops"] = W.loc[W["drop"] != "", ["entry", "drop"]].values.tolist()
    R["train_missing_s1"] = int(((W["drop"] == "") & (W["valid_minutes"].fillna(0) < 5)).sum())
    # row 65 on TRAIN
    b0, b1, e0, e1 = fit_models(T)
    y, x, s = np.log(T["rvar"].to_numpy()), np.log(T["ivar"].to_numpy()), T["skew"].to_numpy()
    n = len(y)
    sig0 = float(np.sqrt(e0 @ e0 / (n - 2)))
    R.update(b0=b0.tolist(), b1=b1.tolist(), sig0=sig0, rho0=lag1(e0), r2_m0=1 - (e0 @ e0) / ((y - y.mean()) @ (y - y.mean())),
             skew_mean=float(s.mean()), skew_median=float(np.median(s)), skew_sd=float(s.std(ddof=1)),
             corr=float(np.corrcoef(s, x)[0, 1]), skew_rho=lag1(s), sd_lnrvar=float(y.std(ddof=1)),
             w_atm_median=float(np.median(np.sqrt(T["ivar"]))),
             put_wing=float(T["put_wing"].median()), call_wing=float(T["call_wing"].median()),
             ratio=float(T["ratio"].median()), valid_min_median=float(T["valid_minutes"].median()))
    R["registered_rescaled"] = 10.0 * sig0 / 0.55 / np.sqrt(1 - R["corr"] ** 2)
    deltas = np.round(np.arange(0.0, 0.401, 0.025), 3)
    sim = sim_power(x, s, e1, b0[0], b0[1], deltas, n_train=n, n_test=TEST_WEEKS_REGISTERED)
    R["sim"] = sim
    m = sim["median_dm"].to_numpy()
    j = np.argmax(m >= 2) if (m >= 2).any() else None
    if j is not None and j > 0:
        e = deltas[j - 1] + (2 - m[j - 1]) / (m[j] - m[j - 1]) * (deltas[j] - deltas[j - 1])
        R["sim_effect"] = float(e)
    else:
        R["sim_effect"] = np.nan
    R["sim_pct"] = (np.exp(R["sim_effect"]) - 1) * 100
    # row 66 on TRAIN
    Dw = W[W["both"]]
    R["d_weeks"] = int(len(Dw))
    R["put_missing"] = int((ok & ~W["put_ok"]).sum())
    R["call_missing"] = int((ok & ~W["call_ok"]).sum())
    prem = float((LOT * Dw["put_premium"]).mean())
    R.update(put_prem_rs=prem, call_prem_rs=float((LOT * Dw["call_premium"]).mean()),
             put_prem_pts=float(Dw["put_premium"].mean()), call_prem_pts=float(Dw["call_premium"].mean()),
             d_sd=float(Dw["D"].std(ddof=1)), d_once_sd=float(Dw["D_once"].std(ddof=1)),
             put_naked_sd=float(Dw["put_naked"].std(ddof=1)), call_naked_sd=float(Dw["call_naked"].std(ddof=1)))
    R["d_sd_x"] = R["d_sd"] / prem
    R["d_once_sd_x"] = R["d_once_sd"] / prem
    R["put_naked_sd_x"] = R["put_naked_sd"] / prem
    R["d_detect_rs"] = 2 * R["d_sd"] / np.sqrt(TEST_WEEKS_REGISTERED)
    R["d_detect_x"] = R["d_detect_rs"] / prem
    R["d_once_detect_x"] = 2 * R["d_once_sd"] / np.sqrt(TEST_WEEKS_REGISTERED) / prem
    ys = yardstick(R["w_atm_median"])
    R["yard"] = ys
    R["skew_visible"] = R["d_detect_x"] / ys["d_share"] * 0.10
    R["skew_visible_once"] = R["d_once_detect_x"] / ys["d_share"] * 0.10
    R["put_z_med"] = float(Dw["put_z"].median())
    R["call_z_med"] = float(Dw["call_z"].median())
    R["put_delta_med"] = float(Dw["put_delta0"].median())
    R["call_delta_med"] = float(Dw["call_delta0"].median())
    R["fallbacks"] = int(Dw["put_fallback"].sum() + Dw["call_fallback"].sum())
    print(f"  step zero (b) on TRAIN in {time.time() - t0:.0f}s", flush=True)
    return R


def step0_spreads() -> dict:
    """Row 66's cost column: the out-of-the-money half-spreads at z = -0.674 and +0.674 (gmshroff quotes)."""
    t0 = time.time()
    m62 = importlib.import_module("62_real_spread")
    ix, tdays = m62.load_index()
    raw = m62.load_compact()
    nbars = ix.groupby(ix.index.normalize()).size()
    special = sorted(d for d in raw["date"].unique() if nbars.get(d, 0) < 300)
    raw = raw[~raw["date"].isin(special)]
    df = m62.prepare(raw, ix, tdays)
    print(f"  gmshroff: {len(df):,} rows flagged in {time.time() - t0:.0f}s", flush=True)
    k = df[(df["flag"] == "kept") & df["nearest"] & df["ref"].notna() & df["dte"].between(3, 5)
           & (df["sec"] >= m62.secs("14:30:00")) & (df["sec"] < m62.secs("15:00:00"))]
    rows, why = [], {}
    for ts, g in k.groupby("ts"):
        ref = float(g["ref"].iloc[0])
        listed = np.array(sorted(g["strike"].unique()), float)
        K = nearest(ref, listed)
        q = g.set_index(["strike", "type"])
        try:
            c, p = q.loc[(K, "CE")], q.loc[(K, "PE")]
        except KeyError:
            why["no ATM pair"] = why.get("no ATM pair", 0) + 1
            continue
        if isinstance(c, pd.DataFrame):
            c = c.iloc[0]
        if isinstance(p, pd.DataFrame):
            p = p.iloc[0]
        if not (c["valid"] and p["valid"]):
            why["ATM quote not valid"] = why.get("ATM quote not valid", 0) + 1
            continue
        F = K + c["mid"] - p["mid"]
        w = solve_w(c["mid"], F, K, True) if K >= F else solve_w(p["mid"], F, K, False)
        if not np.isfinite(w):
            why["no ATM w"] = why.get("no ATM w", 0) + 1
            continue
        rec = dict(ts=ts, date=g["date"].iloc[0], dte=int(g["dte"].iloc[0]), F=F, w_atm=w, ref=ref)
        for side, zt, typ in (("put", -Z, "PE"), ("call", Z, "CE")):
            ks = strike_for_z(listed, F, w, zt)
            rec[f"k_{side}"] = ks
            rec[f"z_{side}"] = np.log(ks / F) / w
            try:
                r = q.loc[(ks, typ)]
                if isinstance(r, pd.DataFrame):
                    r = r.iloc[0]
                ok = bool(r["valid"])
                rec[f"h_{side}"] = float(r["half"]) if ok else np.nan
                rec[f"mid_{side}"] = float(r["mid"]) if ok else np.nan
                rec[f"pct_{side}"] = float(r["pct"]) if ok else np.nan
            except KeyError:
                rec[f"h_{side}"] = rec[f"mid_{side}"] = rec[f"pct_{side}"] = np.nan
        rows.append(rec)
    s = pd.DataFrame(rows)
    R = dict(snapshots=int(len(s)), days=int(s["date"].nunique()), dropped=why, special=[str(d.date()) for d in special])
    for side in ("put", "call"):
        h = s[f"h_{side}"].dropna()
        R[f"h_{side}"] = float(np.median(h))
        R[f"h_{side}_n"] = int(len(h))
        R[f"h_{side}_mean"] = float(h.mean())
        R[f"h_{side}_p90"] = float(np.quantile(h, 0.9))
        R[f"mid_{side}"] = float(s[f"mid_{side}"].median())
        R[f"pct_{side}"] = float(s[f"pct_{side}"].median())
        R[f"z_{side}"] = float(s[f"z_{side}"].median())
        R[f"dist_{side}"] = float((s[f"k_{side}"] - s["F"]).abs().median())
    s["half_year"] = s["date"].dt.year.astype(str) + np.where(s["date"].dt.month <= 6, "-H1", "-H2")
    R["by_half_year"] = {hy: dict(days=int(g["date"].nunique()), snapshots=int(len(g)),
                                  put=float(g["h_put"].median()), call=float(g["h_call"].median()))
                         for hy, g in s.groupby("half_year")}
    R["by_dte"] = {int(d): dict(days=int(g["date"].nunique()), snapshots=int(len(g)), put=float(g["h_put"].median()),
                                call=float(g["h_call"].median())) for d, g in s.groupby("dte")}
    R["day_list"] = sorted(str(d.date()) for d in s["date"].unique())
    R["w_atm_median"] = float(s["w_atm"].median())
    print(f"  out-of-the-money half-spreads: put Rs {R['h_put']:.3f}, call Rs {R['h_call']:.3f} "
          f"({R['days']} days, {R['snapshots']} snapshots) in {time.time() - t0:.0f}s", flush=True)
    return R


# ---------------------------------------------------------------------------------------------------------------- main

def check_registration():
    lines = ROADMAP.read_text().splitlines()
    out = {}
    for n in ("65", "66"):
        ln = [l for l in lines if l.startswith(f"| {n} |")]
        assert len(ln) == 1, f"roadmap row {n} not found once"
        cells = [c.strip() for c in ln[0].strip().strip("|").split(" | ")]
        reg = " | ".join(cells[:7])
        h = hashlib.sha256(reg.encode()).hexdigest()
        assert h == REG_HASH[n], f"roadmap row {n}: the registered cells changed since this script was written"
        out[n] = ln[0]
    return out


def frozen_spreads(S: dict, save: bool) -> dict:
    """Write the freeze file once; afterwards every run must re-derive the same two figures."""
    put, call = round(S["h_put"], 4), round(S["h_call"], 4)
    if FROZEN.exists():
        fz = json.loads(FROZEN.read_text())
        assert abs(fz["h_put"] - put) < 1e-9 and abs(fz["h_call"] - call) < 1e-9, \
            f"step zero re-derived put {put} / call {call}, frozen {fz['h_put']} / {fz['h_call']}"
        return fz
    fz = dict(h_put=put, h_call=call, days=S["days"], snapshots=S["snapshots"], put_quotes=S["h_put_n"],
              call_quotes=S["h_call_n"], special_dropped=S["special"],
              frozen_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
              note="row 66's out-of-the-money half-spreads, Rs a unit, measured as step zero before any trade was priced")
    if save:
        CACHE.mkdir(parents=True, exist_ok=True)
        FROZEN.write_text(json.dumps(fz, indent=1) + "\n")
        print(f"  FROZEN to {FROZEN.relative_to(ROOT)}: put Rs {put}, call Rs {call}", flush=True)
    return fz


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step0", action="store_true")
    ap.add_argument("--save", action="store_true")
    args = ap.parse_args()
    reg = check_registration()
    print("registered rows 65 and 66 unchanged", flush=True)
    S = step0_spreads()
    fz = frozen_spreads(S, args.save)
    if args.step0 and not FROZEN.exists():
        print("step zero (a) printed; run with --save to freeze it", flush=True)
        return
    P = step0_train(fz)
    print_step0(S, P)
    rec = {k: (round(float(P[k]), 10)) for k in STEP0_KEYS}
    if STEP0_RECORD.exists():
        old = json.loads(STEP0_RECORD.read_text())
        bad = [k for k in STEP0_KEYS if abs(old[k] - rec[k]) > 1e-8]
        assert not bad, f"step zero differs from the record written before TEST was read: {bad}"
    if args.step0:
        if args.save:
            if TEST_STAMP.exists():
                sys.exit("TEST has already been read: the step-zero report is not rewritten")
            REPORT.write_text(report(reg, S, fz, P, None))
            STEP0_RECORD.write_text(json.dumps(dict(rec, saved=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                                               indent=1) + "\n")
            print(f"wrote {REPORT.relative_to(ROOT)} (step zero only) and {STEP0_RECORD.name}", flush=True)
        return
    if not FROZEN.exists():
        sys.exit("run --step0 --save first: the spreads must be frozen before any TEST week is read")
    X = run_test(fz, P)
    if args.save:
        txt = report(reg, S, fz, P, X)
        REPORT.write_text(txt)
        probs = check_markdown(REPORT)
        print(f"wrote {REPORT.relative_to(ROOT)}; markdown check: {probs if probs else 'clean'}", flush=True)
        print(f"paragraphs over 4 lines: {LONG_PARAS if LONG_PARAS else 'none'}", flush=True)


def print_step0(S, P):
    print(f"TRAIN cycles {P['train_cycles']}, usable weeks {P['train_weeks']}, drops {P['train_drops']}, "
          f"S1 missing {P['train_missing_s1']}", flush=True)
    print(f"M0 on TRAIN: a {P['b0'][0]:.3f} b {P['b0'][1]:.3f}; residual wobble {P['sig0']:.3f}, lag-1 autocorr "
          f"{P['rho0']:.2f}, R2 {P['r2_m0']:.3f}; M1 c on TRAIN {P['b1'][2]:.3f}", flush=True)
    print(f"SKEW on TRAIN: mean {P['skew_mean']:.3f} median {P['skew_median']:.3f} sd {P['skew_sd']:.3f}, corr with ln "
          f"IVAR {P['corr']:.2f}; w_ATM median {P['w_atm_median']:.4f}", flush=True)
    print(f"row 65 power: registered line rescaled {P['registered_rescaled']:.1f}%; simulated DM test needs effect "
          f"{P['sim_effect']:.3f} in ln RVAR ({P['sim_pct']:.1f}%) per sd of SKEW", flush=True)
    print(P["sim"].round(3).to_string(index=False), flush=True)
    print(f"row 66 power: D weeks {P['d_weeks']}, put premium Rs {P['put_prem_rs']:.0f} ({P['put_prem_pts']:.1f} pts), "
          f"D sd Rs {P['d_sd']:.0f} = {P['d_sd_x']:.2f} x premium; detect {P['d_detect_x'] * 100:.1f}% "
          f"(Rs {P['d_detect_rs']:.0f}); once {P['d_once_sd_x']:.2f}x -> {P['d_once_detect_x'] * 100:.1f}%; naked put "
          f"sd {P['put_naked_sd_x']:.2f}x; yardstick ratio +{P['yard']['ratio_up'] * 100:.1f}%, gap "
          f"{P['yard']['gap_share'] * 100:.1f}% of put, D {P['yard']['d_share'] * 100:.1f}% per 0.10 SKEW; SKEW "
          f"visible from {P['skew_visible']:.3f} (once {P['skew_visible_once']:.3f}) vs TRAIN median "
          f"{P['skew_median']:.3f}", flush=True)


# ---------------------------------------------------------------------------------------------------------------- report

def rs(x, sign=True):
    if x is None or not np.isfinite(x):
        return "n/a"
    return f"{x:+,.0f}" if sign else f"{x:,.0f}"


def tv(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+.2f}"


def f2(x, nd=2):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:.{nd}f}"


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(str(c) for c in cols) + " |",
           "|" + "|".join(":---" if i == 0 else "---:" for i in range(len(cols))) + "|"]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(out)


LONG_PARAS = []


class Rep:
    def __init__(self):
        self.lines, self.long = [], []

    def p(self, text, width=140):
        w = textwrap.wrap(text, width, break_on_hyphens=False)
        if len(w) > 4:
            self.long.append(text[:70])
        self.lines += w + [""]

    def raw(self, text=""):
        self.lines.append(text)

    def item(self, text):
        self.lines += textwrap.wrap(text, 140, subsequent_indent="   ", break_on_hyphens=False)

    def h(self, text):
        self.lines += [text, ""]

    def bullets(self, items):
        for it in items:
            self.lines += textwrap.wrap(it, 140, initial_indent="- ", subsequent_indent="  ", break_on_hyphens=False)
        self.lines.append("")

    def table(self, one_row, cols, df, says, noticing=None):
        self.p(one_row)
        for name, meaning in cols:
            assert name in df.columns, name
            self.lines += textwrap.wrap(f"{name}: {meaning}", 140, initial_indent="- ", subsequent_indent="  ",
                                        break_on_hyphens=False)
        assert [c for c, _ in cols] == list(df.columns), (list(df.columns), [c for c, _ in cols])
        self.lines += ["", md_table(df), ""]
        self.p("What this table says: " + says)
        if noticing:
            self.p("Worth noticing: " + noticing)

    def code(self, text):
        self.lines += ["```", text.rstrip("\n"), "```", ""]

    def text(self):
        LONG_PARAS[:] = self.long
        return "\n".join(self.lines).rstrip("\n") + "\n"


def wrap_code(text, width=118):
    return "\n".join(textwrap.wrap(text, width, break_on_hyphens=False))


def section_rules(rep, reg):
    rep.h("## The rules, as registered (rows 65 and 66, printed as written)")
    block = ["ROADMAP ROWS 65 AND 66, AS REGISTERED 2026-10-02 FROM research/vol-skew-design.md BEFORE ANY SKEW WAS COMPUTED",
             "(printed as written; the script stops if their registered cells ever change)", ""]
    for n in ("65", "66"):
        block += [wrap_code(reg[n]), ""]
    block += [RULES, "", SEEN_BEFORE, "", LIMITS]
    rep.code("\n".join(block))


def section_step0(rep, S, fz, P):
    rep.h("## Step zero, done before any TEST week was read")
    rep.p(f"Step zero ran on 2026-10-02. The two spreads were frozen at {fz['frozen_at'][11:16]} India time, before any trade was "
          "priced. TRAIN was then read alone, and this section was written to disk before the option files for 2023 on were "
          "cut into the cache. The rules have no free parameter, so nothing here changes them; it says how much the TEST can see.")
    rep.h("### (a) Row 66's out-of-the-money spreads, frozen")
    rows = []
    for side, lab in (("put", "25-delta put (z nearest -0.674)"), ("call", "25-delta call (z nearest +0.674)")):
        rows.append({"option": lab, "snapshots": f"{S[f'h_{side}_n']:,}", "days": S["days"],
                     "median half-spread, Rs a unit (FROZEN)": f"{fz[f'h_{side}']:.3f}",
                     "90th percentile, Rs": f"{S[f'h_{side}_p90']:.3f}",
                     "median price, Rs": f"{S[f'mid_{side}']:.1f}",
                     "median distance from the forward, points": f"{S[f'dist_{side}']:.0f}"})
    df = pd.DataFrame(rows)
    rep.table("One row is one side of row 66's trade, measured on NSE option-chain quotes (gmshroff, 2023-08 to 2025-12) at "
              "14:30-15:00, 3 to 5 trading days before an expiry, by row 62's method.",
              [("option", "which option, and how its strike was picked"),
               ("snapshots", "quote snapshots with a valid bid and ask at that strike, about one a minute"),
               ("days", "trading days they come from"),
               ("median half-spread, Rs a unit (FROZEN)", "half the gap between the best ask and the best bid, the "
                "middle value; this is the figure charged on every sale in row 66, in rupees per unit"),
               ("90th percentile, Rs", "nine snapshots in ten were at or below this half-spread"),
               ("median price, Rs", "the option's mid-quote, rupees per unit"),
               ("median distance from the forward, points", "how far the strike sat from the forward price, index "
                "points")],
              df,
              f"an out-of-the-money weekly option costs about Rs {fz['h_put']:.2f} a unit to cross on the way in, half the "
              "at-the-money Rs 0.10 that costs.option_half_spread gives, because the 25-delta prices are smaller.",
              f"on file were 37 days and 1,004 snapshots, the design's count; row 62's cleaning dropped 106 stale and 8 "
              f"out-of-order snapshots and the Diwali session of 2025-10-21, leaving {S['snapshots']}. By half-year the "
              f"medians run from Rs 0.05 to Rs 0.075, so the frozen figure is not one lucky stretch.")
    rep.h("### (b) What TRAIN says the TEST can see")
    rep.p("Two words first. A luck-wobble (the t-stat) is how many times bigger a result is than the amount chance alone "
          "moves it; above 2 is the bar. TRAIN is the data a rule is fitted on (2020-2022 here); TEST is the data it never "
          "saw (2023-01 to 2024-10 and 2025-01 to 2026-07), the only place a result counts.")
    rows = [
        {"input": "weeks the TEST has", "registered": "176", "measured on TRAIN": f"{P['train_weeks']} TRAIN weeks usable "
         f"of {P['train_cycles']} (TEST 176 counted from the files)"},
        {"input": "wobble of weekly ln RVAR around the at-the-money forecast (M0)", "registered": "0.55 (India VIX, 2015-2019)",
         "measured on TRAIN": f"{P['sig0']:.3f}"},
        {"input": "its week-to-week carry-over (lag-1 autocorrelation)", "registered": "0.34",
         "measured on TRAIN": f"{P['rho0']:+.2f}"},
        {"input": "how much of the week's ln RVAR M0 explains (R-squared)", "registered": "not stated",
         "measured on TRAIN": f"{P['r2_m0'] * 100:.0f}%"},
        {"input": "SKEW's correlation with the at-the-money level", "registered": "up to 0.5",
         "measured on TRAIN": f"{P['corr']:+.2f}"},
        {"input": "SKEW: middle value, and its wobble from week to week", "registered": "unknown (0.17-0.27 needed for row 66)",
         "measured on TRAIN": f"{P['skew_median']:.3f}, wobble {P['skew_sd']:.3f}"},
        {"input": "row 65: smallest effect of one wobble of SKEW the registered arithmetic sees",
         "registered": "10-12% of the week's realised variance",
         "measured on TRAIN": f"{P['registered_rescaled']:.1f}% (the same arithmetic at TRAIN's wobble and correlation)"},
        {"input": "row 65: the same for the graded test itself, simulated", "registered": "not computed",
         "measured on TRAIN": f"{P['sim_pct']:.1f}% (median Diebold-Mariano statistic reaches 2)"},
        {"input": "row 66: wobble of the daily-hedged D in a week, times the put's premium", "registered": "0.9 to 1.4",
         "measured on TRAIN": f"{P['d_sd_x']:.2f} (Rs {P['d_sd']:,.0f} a lot of 75 against a premium of Rs {P['put_prem_rs']:,.0f})"},
        {"input": "row 66: smallest average D the TEST sees at 2 luck-wobbles", "registered": "13-21% of the put's premium "
         "(Rs 620-1,010)", "measured on TRAIN": f"{P['d_detect_x'] * 100:.1f}% (Rs {P['d_detect_rs']:,.0f} a lot a week)"},
        {"input": "row 66: the same, hedge set once at entry", "registered": "22-29%",
         "measured on TRAIN": f"{P['d_once_detect_x'] * 100:.1f}% (wobble {P['d_once_sd_x']:.2f} times the premium)"},
        {"input": "row 66: yardstick, the put made dearer than the call by 0.10 of SKEW", "registered": "about 24%",
         "measured on TRAIN": f"{P['yard']['ratio_up'] * 100:.1f}% at TRAIN's middle w_ATM of {P['w_atm_median'] * 100:.2f}%"},
        {"input": "row 66: D per 0.10 of SKEW if 40% of the gap is premium", "registered": "about 8% of the put's premium",
         "measured on TRAIN": f"{P['yard']['d_share'] * 100:.1f}%"},
        {"input": "row 66: SKEW at which a US-sized premium becomes visible", "registered": "about 0.17-0.27",
         "measured on TRAIN": f"{P['skew_visible']:.3f} (hedged once: {P['skew_visible_once']:.3f}); TRAIN's middle SKEW is "
         f"{P['skew_median']:.3f}"},
        {"input": "row 66: a naked leg's wobble, times its premium", "registered": "2.4 to 2.9",
         "measured on TRAIN": f"{P['put_naked_sd_x']:.2f} (the put)"},
    ]
    df = pd.DataFrame(rows)
    rep.table("One row is one input to the power check (how big a real effect would have to be for the TEST to see it): "
              "the figure the registration assumed, and the figure TRAIN measured before any TEST week was read.",
              [("input", "the quantity; ln RVAR is the natural log of the week's realised variance (the sum of the squared "
                "5-minute and overnight moves of the index, a measure of how much it actually moved); w_ATM is the "
                "at-the-money implied deviation to expiry (the move the option price charges for, in percent)"),
               ("registered", "the value written into rows 65 and 66 from the design"),
               ("measured on TRAIN", "the value on the 2020-2022 weeks")],
              df,
              f"row 65 can see a skew effect of about {P['sim_pct']:.0f}% of the week's realised variance per wobble of SKEW, "
              f"and row 66 can see a hedged put dearer than the call by about {P['d_detect_x'] * 100:.0f}% of its premium; a "
              f"US-sized put premium at TRAIN's skew would be about "
              f"{P['yard']['d_share'] * P['skew_median'] / 0.10 * 100:.0f}%, below that line.",
              f"the registered 10-12% matches the arithmetic for testing the skew's coefficient; the graded test compares two "
              f"forecasts' errors out of sample, which needs about {P['sim_pct'] / P['registered_rescaled']:.1f} times the "
              f"effect (the simulation). TRAIN's own fitted c, {P['b1'][2]:+.2f}, is an effect of "
              f"{(np.exp(P['b1'][2] * P['skew_sd']) - 1) * 100:.0f}% per wobble of SKEW, in-sample.")
    sim = P["sim"]
    keep = sim[sim["effect"].isin([0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30])].copy()
    df = pd.DataFrame({"effect of one wobble of SKEW on realised variance": keep["pct"].map(lambda v: f"{v:.0f}%"),
                       "middle Diebold-Mariano statistic": keep["median_dm"].map(lambda v: f"{v:+.2f}"),
                       "share of simulated TESTs that pass": keep["pass_share"].map(lambda v: f"{v:.0f}%")})
    rep.table("One row is one assumed size of a real skew effect, put into 2,000 simulated histories built from TRAIN's own "
              "weeks (8-week blocks), each fitted on 155 weeks and graded on 176, exactly as row 65 is graded.",
              [("effect of one wobble of SKEW on realised variance", "how much more the week moves, beyond the "
                "at-the-money forecast, when SKEW is one wobble higher, percent"),
               ("middle Diebold-Mariano statistic", "the middle value of row 65's graded statistic (forecast errors "
                "compared, a luck-wobble corrected for weeks that cluster); above 2 passes"),
               ("share of simulated TESTs that pass", "how often the graded test would say YES, percent")],
              df,
              f"with no effect at all the test passes about {sim.iloc[0]['pass_share']:.0f}% of the time, and it needs an "
              f"effect near {P['sim_pct']:.0f}% to pass half the time.",
              "with no effect the middle statistic is below zero: a model with an extra fitted number forecasts slightly "
              "worse out of sample when that number is useless.")
    rep.p(f"Power verdict, before TEST. Row 65 is a fair test of a large effect only: it sees about {P['sim_pct']:.0f}% a wobble. "
          f"Row 66 is underpowered for a US-sized premium: at TRAIN's middle SKEW of {P['skew_median']:.3f} such a premium would "
          f"make D about Rs {P['yard']['d_share'] * P['skew_median'] / 0.10 * P['put_prem_rs']:,.0f} a lot a week, against the "
          f"Rs {P['d_detect_rs']:,.0f} the TEST can see.")
    rep.p("The design's note 8.3(c) said to decide here whether to grade row 66 anyway or close it as underpowered. This "
          "phase's brief says step zero changes nothing in the rules, so both rows are graded as registered. A NO from row "
          "66 therefore means 'not seen at this power', not 'not there'.")


def report(reg, S, fz, P, X) -> str:
    rep = Rep()
    if X is None:
        rep.p("Does NIFTY's skew help forecast the week's volatility beyond the at-the-money price? NOT YET GRADED (step zero "
              "only; TEST not read).")
        rep.p("Once the direction is hedged out, is the out-of-the-money put dearer than the call after cost? NOT YET GRADED "
              "(step zero only; TEST not read).")
        rep.h("# Rows 65 and 66 - NIFTY's volatility skew (step zero, written before any TEST week was read)")
        rep.p("Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. "
              "This file holds step zero only. The graded results replace it once TEST is read.")
        section_rules(rep, reg)
        section_step0(rep, S, fz, P)
        return rep.text()
    return full_report(rep, reg, S, fz, P, X)


def full_report(rep, reg, S, fz, P, X) -> str:
    r65, r66, legs, sz, lv, terc = X["r65"], X["r66"], X["legs"], X["sizing"], X["levels"], X["terc"]
    g65, g66 = r65.iloc[0], r66.iloc[0]
    put_sz, call_sz, str_sz = sz["25-delta put, naked"], sz["25-delta call, naked"], sz["25-delta strangle"]
    L = lambda lab, per="TEST": legs[(legs["label"] == lab) & (legs["period"] == per)].iloc[0]
    lp, lc, lsg = L("25-delta put, naked"), L("25-delta call, naked"), L("25-delta strangle (both)")
    n_te = int(g65["weeks"])
    yard = P["yard"]["d_share"]
    us_test = yard * float(g66["skew"]) / 0.10 * float(g66["put_prem"])
    # ---- first lines
    rep.p("Does NIFTY's skew help forecast the week's volatility beyond the at-the-money price? "
          f"{'YES' if X['gate1'] else 'NO'}.")
    rep.p("Once the direction is hedged out, is the out-of-the-money put dearer than the call after cost? "
          f"{'YES' if X['gate2'] else 'NO'}.")
    rep.p(f"The owner's naked trade, the 25-delta put sold each week and held to expiry, made about Rs {put_sz['month'] * put_sz['risk']:,.0f} "
          f"a month on the test capital at the risk-managed size of {put_sz['risk']} lot of 65 over the TEST weeks, with a worst losing run "
          f"of Rs {put_sz['dd_test'] * put_sz['risk']:,.0f} ({put_sz['dd_test'] * put_sz['risk'] / CAPITAL * 100:.0f}% of capital): "
          f"nothing beyond luck (luck-wobble {lp['t']:+.2f}).")
    rep.h("# Rows 65 and 66 - NIFTY's volatility skew, on real out-of-the-money prices")
    rep.p("Terms are explained in plain words in GLOSSARY.md (project root); the new ones are below. Every rupee figure is after "
          "The discount broker's charges and the measured spreads, per lot of 75 units unless it says otherwise; sizing uses the lot of 65 in "
          "force today.")
    rep.bullets([
        "implied volatility: the size of move an option's price charges for, found by running the price backwards through the "
        "Black-76 formula. Here it is kept in total units over the option's remaining life (w): 2% means the price expects a "
        "typical move of about 2% by expiry.",
        "skew (SKEW): how much more implied volatility the 25-delta put is charged than the 25-delta call, as a share of the "
        "at-the-money figure. 0.10 means the put is charged 10% of the at-the-money volatility more than the call.",
        "delta: how much an option's price moves per point of the index. A 25-delta option moves about a quarter as much as "
        "the index; it sits about 0.674 implied deviations from the forward (z = -0.674 for the put, +0.674 for the call).",
        "hedged: holding index futures that cancel the option's delta, reset every day at 14:45. It takes the market's "
        "direction out, so what is left is the option's price against the moves that actually came.",
        "realised variance (RVAR): how much the index actually moved over the week, the sum of its squared 5-minute and "
        "overnight moves. ln RVAR is its natural log.",
        "luck-wobble (the t-stat): how many times bigger an average is than the amount chance alone moves it; above 2 is the "
        "bar. Row 65 uses the Diebold-Mariano statistic, the luck-wobble built for comparing two forecasts' errors, corrected "
        "(Newey-West, 4 lags) for weeks that cluster.",
        "TRAIN and TEST: TRAIN (weeks expiring 2020-2022) is where the forecasts were fitted. TEST (2023-01 to 2024-10 and "
        "2025-01 to 2026-07) was never seen by the fit; only TEST counts.",
        "worst losing run (drawdown): the largest fall of the running rupee total from a high point to a later low."])
    rep.p("What was tested. Once a week, at 14:31-14:45 on the first trading day after an expiry, the script read NIFTY's weekly "
          "option prices at the money and at the 25-delta strikes either side, and measured the skew from them. Row 65 asks "
          "whether the skew improves the at-the-money forecast of how much the coming week moves. Row 66 sells the 25-delta put "
          "and the 25-delta call, hedges each daily, and asks whether the put earns more.")
    rep.p(f"What happened. Neither passes. Adding the skew made the forecast of the week's movement worse, not better (a statistic "
          f"of {g65['dm']:+.2f} against a bar of +2, over {n_te} TEST weeks). The hedged put beat the hedged call by Rs "
          f"{g66['D']:,.0f} a lot a week, a luck-wobble of {g66['D_t']:.2f}, where the TEST could see Rs {P['d_detect_rs']:,.0f} "
          "or more.")
    rep.p(f"What it means. On weekly NIFTY options the at-the-money price already says all the skew says about the week's size, "
          f"and the put is not measurably overpaid against the call. Sold naked, the 25-delta put made Rs {lp['mean']:+,.0f} a lot "
          "a week after cost in 2023-2026. NIFTY's skew is not a usable edge here; the closing dip stays the project's lead.")
    section_rules(rep, reg)
    section_step0(rep, S, fz, P)
    st = X["stamp"]
    rep.p(f"Timing, from the cache folder's records (data/options/skew_cache/): spreads frozen at {st['frozen_at'][11:]}; this "
          f"step-zero section and its record saved at {st['step0_report_saved'][11:]}; the first TEST week read at "
          f"{st['test_first_read'][11:]}, all on 2026-10-02. Every later run re-derived step zero and matched the record exactly.")
    # ---- the skew itself
    rep.h("## The skew itself")
    df = pd.DataFrame({"period": lv["period"], "weeks": lv["weeks"],
                       "middle SKEW": lv["skew"].map(lambda v: f"{v:.3f}"),
                       "SKEW's wobble": lv["skew_sd"].map(lambda v: f"{v:.3f}"),
                       "put wing": lv["put_wing"].map(lambda v: f"{v:+.3f}"),
                       "call wing": lv["call_wing"].map(lambda v: f"{v:+.3f}"),
                       "put price over call price": lv["ratio"].map(lambda v: f"{v:.2f}"),
                       "middle at-the-money w, %": lv["w_atm"].map(lambda v: f"{v:.2f}"),
                       "put's delta at sale": lv["put_delta"].map(lambda v: f"{v:.2f}"),
                       "call's delta at sale": lv["call_delta"].map(lambda v: f"{v:.2f}")})
    rep.table("One row is one stretch of weekly readings (14:31-14:45 on the first day after an expiry, median over the valid "
              "minutes).",
              [("period", "which weeks"), ("weeks", "weeks with a valid reading"),
               ("middle SKEW", "the middle week's skew: (put's w - call's w) / at-the-money w at 25 delta"),
               ("SKEW's wobble", "its standard deviation from week to week"),
               ("put wing", "how much more the 25-delta put is charged than the at-the-money option, as a share of it"),
               ("call wing", "the same for the 25-delta call (negative = charged less)"),
               ("put price over call price", "the model-free check: the put's price at 25 delta over the call's"),
               ("middle at-the-money w, %", "the at-the-money implied move to expiry, percent of the index"),
               ("put's delta at sale", "row 66's sold put, how much it moves per point of the index (sign dropped)"),
               ("call's delta at sale", "the same for the sold call")],
              df,
              f"NIFTY's weekly put is charged about {lv['skew'].min() * 100:.0f}-{lv['skew'].max() * 100:.0f}% of the at-the-money "
              "volatility more than the call at 25 delta, mostly through the put wing, and the put costs more than the call at "
              "matched distance.",
              f"the skew was flatter on TEST than on TRAIN, so TEST's weeks sit mostly in TRAIN's lowest third (table below), and "
              "the sold legs land near 25 delta as intended.")
    # ---- row 65
    rep.h("## Row 65: does the skew improve the week's volatility forecast?")
    df = pd.DataFrame({"weeks scored": r65["label"], "weeks": r65["weeks"],
                       "M0's average squared error": r65["mse0"].map(lambda v: f"{v:.4f}"),
                       "M1's average squared error": r65["mse1"].map(lambda v: f"{v:.4f}"),
                       "Diebold-Mariano statistic": r65["dm"].map(tv)})
    rep.table("One row is one stretch of weeks, scored with M0 (ln RVAR from the at-the-money level alone) and M1 (M0 plus SKEW), "
              "both fitted once on TRAIN.",
              [("weeks scored", "which weeks; the TRAIN row is in-sample, shown only for scale"),
               ("weeks", "weeks with a skew reading and a realised variance"),
               ("M0's average squared error", "how far the at-the-money forecast of ln RVAR missed, squared and averaged; "
                "smaller is better"),
               ("M1's average squared error", "the same with SKEW added"),
               ("Diebold-Mariano statistic", "M0's squared error minus M1's, averaged, over its luck-wobble (Newey-West, 4 "
                "lags); above +2 the skew helped by more than luck, below -2 it hurt")],
              df,
              f"the skew made the forecast worse in 2023-2024 ({r65.iloc[1]['dm']:+.2f}) and changed nothing in 2025-2026 "
              f"({r65.iloc[2]['dm']:+.2f}); over all {n_te} TEST weeks M1 missed by more than M0.",
              f"even on TRAIN, where M1 was fitted, the skew helped by only {r65.iloc[3]['dm']:.2f} luck-wobbles.")
    rep.p(f"Row 65's gate asked whether adding the skew cut the forecast's average squared error on TEST by more than 2 "
          f"luck-wobbles. It raised it, from {g65['mse0']:.3f} to {g65['mse1']:.3f} over {n_te} weeks, a statistic of "
          f"{g65['dm']:+.2f}, so it fails.")
    rep.p(f"Refitted on TEST alone, the skew's coefficient c is {X['c_test']:+.2f}, a luck-wobble of {X['c_test_t']:+.2f} (reported, "
          f"not graded): TRAIN's {P['b1'][2]:+.2f} flips sign and fades. The sign is the one the design expected if anything was "
          "there: a steep skew means more of the price is premium, so the week moves less than the price charged.")
    # ---- row 65 reported lines
    rep.h("## Row 65, reported beside it (not graded)")
    vx = X["vix"]
    df = pd.DataFrame([
        {"forecast": "M0: the at-the-money level (IVAR)", "average squared error": f"{g65['mse0']:.4f}",
         "scored against": "-", "Diebold-Mariano statistic": "-"},
        {"forecast": "M1: IVAR and SKEW (the graded model)", "average squared error": f"{g65['mse1']:.4f}",
         "scored against": "M0", "Diebold-Mariano statistic": tv(g65["dm"])},
        {"forecast": "India VIX in place of IVAR", "average squared error": f"{vx['mse0']:.4f}",
         "scored against": "M0", "Diebold-Mariano statistic": tv(-vx["dm_atm_vs_vix"])},
        {"forecast": "India VIX and SKEW", "average squared error": f"{vx['mse1']:.4f}",
         "scored against": "India VIX alone", "Diebold-Mariano statistic": tv(vx["dm"])}])
    rep.table(f"One row is one forecast of the week's ln RVAR, fitted on TRAIN and scored on the {n_te} TEST weeks.",
              [("forecast", "what goes into it; India VIX is the previous day's close, made into a variance to expiry"),
               ("average squared error", "how far it missed, squared and averaged; smaller is better"),
               ("scored against", "the forecast it is compared with"),
               ("Diebold-Mariano statistic", "positive when this row misses less than the one it is scored against; beyond 2 "
                "either way is more than luck")],
              df,
              "the week's own at-the-money price forecasts the week better than India VIX does, and the skew helps neither.",
              "India VIX is built from out-of-the-money quotes, so it already holds some of the skew; adding SKEW to it still "
              "hurt.")
    tdf = pd.DataFrame({"skew group": terc["group"], "weeks": terc["weeks"],
                        "average SKEW": terc["skew"].map(lambda v: f"{v:.3f}"),
                        "M0's average miss": terc["err"].map(lambda v: f"{v:+.3f}"),
                        "downside share": terc["down"].map(lambda v: f"{v * 100:.0f}%"),
                        "week's return": terc["ret"].map(lambda v: f"{v * 100:+.2f}%"),
                        "falls beyond 2 w_ATM": terc["falls"],
                        "the same on TRAIN": [f"{a} of {b}" for a, b in zip(terc["falls_train"], terc["weeks_train"])]})
    rep.table(f"One row is one group of TEST weeks, cut by SKEW at TRAIN's one-third and two-thirds points "
              f"({X['cuts'][0]:.3f} and {X['cuts'][1]:.3f}).",
              [("skew group", "flat, middle or steep skew, by TRAIN's cut points"), ("weeks", "TEST weeks in the group"),
               ("average SKEW", "the group's average skew"),
               ("M0's average miss", "realised minus forecast ln RVAR, averaged; negative = the week moved less than the "
                "at-the-money price charged"),
               ("downside share", "the share of the week's realised variance that came from falling moves"),
               ("week's return", "the index from 14:45 on the entry day to the expiry-day settlement, in log percent (for "
                "moves this size, the ordinary percent change)"),
               ("falls beyond 2 w_ATM", "weeks the index settled more than 2 at-the-money implied moves below the forward"),
               ("the same on TRAIN", "such falls, out of the TRAIN weeks in the same group")],
              tdf,
              "steep-skew weeks moved less than their price charged, had less of their movement on the way down, and rose more; "
              f"none of the TEST's {int(terc['falls'].sum())} big falls came in a steep-skew week.",
              f"across the TEST weeks the week's return rose {X['slope_ret'] * 0.10 * 100:.2f}% for each 0.10 of SKEW (luck-wobble "
              f"{X['slope_ret_t']:+.2f}) and the downside share fell {abs(X['slope_down']) * 0.10 * 100:.1f} points (luck-wobble "
              f"{X['slope_down_t']:+.2f}).")
    rep.p(f"Those two slopes are reported, not graded. One wobble of SKEW on TEST ({X['skew_sd_test']:.3f}) is worth "
          f"{X['slope_ret'] * X['skew_sd_test'] * 100:.2f}% a week, about the 0.35% the registration said would be needed to see it. "
          "With several lines reported, one clearing 2 by luck is not rare, and the return line is the US finding (a steep skew "
          "is followed by higher returns); it would need its own registered test on new weeks.")
    # ---- row 66
    rep.h("## Row 66: is the hedged put dearer than the hedged call?")
    df = pd.DataFrame({"period": r66["label"], "weeks with both legs": r66["weeks"],
                       "D, Rs a lot a week": r66["D"].map(rs), "luck-wobble of D": r66["D_t"].map(tv),
                       "D hedged once, Rs": r66["once"].map(rs), "luck-wobble, hedged once": r66["once_t"].map(tv),
                       "put's hedged profit, Rs": r66["put_hedged"].map(rs),
                       "call's hedged profit, Rs": r66["call_hedged"].map(rs),
                       "put's premium, Rs": r66["put_prem"].map(lambda v: rs(v, False))})
    rep.table("One row is one stretch of weeks; each week sells one lot of the 25-delta put and, separately, one lot of the "
              "25-delta call at 14:45 on the entry day, each hedged daily and held to the expiry-day settlement.",
              [("period", "which weeks; TRAIN has no fitted number, so it is a fair second look, but it was read in step zero"),
               ("weeks with both legs", "weeks in which both legs traded at the sale"),
               ("D, Rs a lot a week", "the put's hedged profit minus the call's, after charges, the frozen spreads and the "
                "hedge's futures charges, per lot of 75; positive = the put was dearer for its risk"),
               ("luck-wobble of D", "D's average over its luck-wobble: mean / (wobble / square root of the weeks)"),
               ("D hedged once, Rs", "the same with the hedge set at the sale and never reset"),
               ("luck-wobble, hedged once", "its luck-wobble"),
               ("put's hedged profit, Rs", "the sold put with its daily hedge, a lot a week, after cost"),
               ("call's hedged profit, Rs", "the same for the sold call"),
               ("put's premium, Rs", "what the put sold for, a lot of 75, average")],
              df,
              f"the hedged put earned a little more than the hedged call on TEST, about {g66['D'] / g66['put_prem'] * 100:.0f}% of its "
              "premium a week, far inside luck; on TRAIN it earned less.",
              f"both hedged legs made money on TEST (put Rs {g66['put_hedged']:+,.0f}, call Rs {g66['call_hedged']:+,.0f} a week): what "
              "paid was selling volatility on both sides, not the tilt between them.")
    rep.p(f"Row 66's gate asked whether D, after cost, averaged above zero by more than 2 luck-wobbles over the TEST weeks. It "
          f"averaged Rs {g66['D']:+,.0f} a lot a week over {int(g66['weeks'])} weeks, {g66['D_t']:.2f} luck-wobbles, so it fails.")
    rep.p(f"Cost does not decide it: D would stay positive unless the put's half-spread were above Rs {g66['be']:.2f} a unit, "
          f"against the frozen Rs {fz['h_put']:.2f}. Against the power check, the TEST could see Rs {P['d_detect_rs']:,.0f} a week; "
          f"a US-sized premium at TEST's middle SKEW of {g66['skew']:.2f} would be about Rs {us_test:,.0f}, so even that would "
          "most likely not have shown.")
    # ---- the owner's trades
    rep.h("## The trades the owner would place (reported, not graded)")
    rows = []
    for lab in ("25-delta put, naked", "25-delta call, naked", "25-delta strangle (both)", "put 300 points below the forward",
                "call 300 points above the forward", "strangle at 300 points"):
        a, b = L(lab), L(lab, "TRAIN")
        rows.append({"trade": lab, "weeks": a["weeks"], "average a week, Rs": rs(a["mean"]), "luck-wobble": tv(a["t"]),
                     "worst week, Rs": rs(a["worst"]), "weeks in profit": f"{a['win']:.0f}%",
                     "premium collected, Rs": rs(a["prem"], False), "break-even half-spread, Rs a unit": f"{a['be']:.2f}",
                     "TRAIN average a week, Rs": rs(b["mean"])})
    df = pd.DataFrame(rows)
    rep.table("One row is one naked sale (no hedge) held to the expiry-day settlement, every TEST week it could be placed, per lot "
              "of 75 after the discount broker's charges and the frozen spreads.",
              [("trade", "what is sold at 14:45 on the first day after an expiry"),
               ("weeks", "TEST weeks the trade was placed"),
               ("average a week, Rs", "average profit a week, after cost"),
               ("luck-wobble", "the average over its luck-wobble"),
               ("worst week, Rs", "the single worst week"),
               ("weeks in profit", "share of weeks that made money"),
               ("premium collected, Rs", "average premium taken in, a lot"),
               ("break-even half-spread, Rs a unit", "the half-spread on the sale that would bring the average to zero (per "
                "leg for a strangle); the frozen figure is Rs 0.05"),
               ("TRAIN average a week, Rs", "the same trade's average on TRAIN, 2020-2022")],
              df,
              f"every naked sale averaged between Rs {min(L(x)['mean'] for x in ('25-delta put, naked', '25-delta call, naked', '25-delta strangle (both)', 'put 300 points below the forward', 'call 300 points above the forward', 'strangle at 300 points')):+,.0f} "
              f"and Rs {max(L(x)['mean'] for x in ('25-delta put, naked', '25-delta call, naked', '25-delta strangle (both)', 'put 300 points below the forward', 'call 300 points above the forward', 'strangle at 300 points')):+,.0f} "
              "a lot a week on TEST, each well within luck, against worst weeks of about Rs 50,000.",
              f"the 25-delta put, the side the skew calls dear, did worst on TEST (Rs {lp['mean']:+,.0f} a week) and best on TRAIN "
              f"(Rs {L('25-delta put, naked', 'TRAIN')['mean']:+,.0f}).")
    # ---- sizing
    rep.h("## What it is worth on the test capital")
    rows = []
    for lab, s_ in (("25-delta put, naked", put_sz), ("25-delta call, naked", call_sz), ("25-delta strangle", str_sz)):
        for size, n in (("risk-managed", s_["risk"]), ("all-in", s_["all_in"])):
            rows.append({"trade and size": f"{lab}, {size}", "lots of 65": n, "margin needed, Rs": rs(s_["margin"] * n, False),
                         "profit a month, Rs": rs(s_["month"] * n), "worst losing run on TEST, Rs": rs(-s_["dd_test"] * n),
                         "worst losing run, % of capital": f"{s_['dd_test'] * n / CAPITAL * 100:.0f}%",
                         "worst losing run over TRAIN and TEST, Rs": rs(-s_["dd_all"] * n)})
    df = pd.DataFrame(rows)
    rep.table("One row is one naked trade at one of the two sizes on the test capital, in lots of 65 units. Risk-managed is the most "
              "lots whose worst losing run over the TEST weeks stays at or under 20% of capital; all-in is the most the margin "
              "allows.",
              [("trade and size", "which trade, at which size"), ("lots of 65", "how many lots"),
               ("margin needed, Rs", "the exchange margin blocked (an at-the-money figure, so more than a 25-delta leg needs)"),
               ("profit a month, Rs", "the TEST average a week x 52 / 12, at that many lots"),
               ("worst losing run on TEST, Rs", "the drawdown over the TEST weeks in date order"),
               ("worst losing run, % of capital", "the same as a share of the test capital"),
               ("worst losing run over TRAIN and TEST, Rs", "the same over 2020-2026, the longest record")],
              df,
              f"at its risk-managed size of {put_sz['risk']} lot the naked put makes about Rs {put_sz['month'] * put_sz['risk']:,.0f} a "
              f"month, and its worst run on TEST, Rs {put_sz['dd_test']:,.0f}, already uses "
              f"{put_sz['dd_test'] / CAPITAL * 100:.0f}% of capital.",
              f"over the longest record, 2020-2026, the call and the strangle at {call_sz['risk']} lots would have broken the 20% "
              f"limit ({call_sz['dd_all'] * call_sz['risk'] / CAPITAL * 100:.0f}% and "
              f"{str_sz['dd_all'] * str_sz['risk'] / CAPITAL * 100:.0f}% of capital), so one lot is the cautious size for every "
              "naked trade here.")
    rep.p("The margin is the exchange's figure for a short at-the-money call (Rs 1,66,935) and straddle (Rs 1,97,612) of 65 units on "
          "18 September 2026, from row 50's report (Source: Web - https://www.marketcalls.in/python/python-tutorial-on-span-margin-"
          "calculator-using-marginism.html, via row 50; validate before quoting). A 25-delta leg needs less, so all-in is "
          "understated; the broker's calculator gives the true figure.")
    # ---- checks
    rep.h("## Checks")
    ck = X["checks"]
    ms = X["missing_s1"]
    rep.bullets([
        f"Weeks. TRAIN: {P['train_weeks']} of {P['train_cycles']} cycles (the registered drop of 2021-11-04, a Diwali evening "
        "session). TEST: 176 cycles, as registered (95 Kaggle after the registered drop of 2023-06-23, and 81 Dhan). 2023-06-23's "
        "stated reason, no 14:45 index bar, does not hold; its real fault is a contract labelled 2023-06-29, a holiday, that "
        "expired 2023-06-28.",
        f"Of the 176, 2025-10-21 dropped for structure (a Diwali session that ended at 14:45, with no 14:45 index bar), and "
        f"{len(ms)} weeks had fewer than 5 valid minutes and are missing, never filled in: "
        + ", ".join(f"{pd.Timestamp(e).date()} ({int(v)} valid)" for e, _, v in ms)
        + f". So {n_te} TEST weeks are graded.",
        "The missing weeks are all wild ones: the 2024 election week (weekly at-the-money w 4.8%), the 2025 budget week, and "
        "three high-volatility weeks of 2026. In the Dhan weeks the 25-delta strike lay beyond the file's 21 strikes; in 2024-05-31 "
        "a bracketing put did not trade. Their absence tilts TEST toward calmer weeks, which flatters the naked trades.",
        f"Settlement: every expiry date is in data/NIFTY 50_yahoo_daily.csv ({len(X['settle_missing'])} missing).",
        f"The index switch: on the {ck['switch']['days']} days both hold (2025-01 to 2026-05-14), Dhan's spot is within 1 point "
        f"of the minute file's close on {ck['switch']['within1']:.1f}% of {ck['switch']['minutes']:,} minutes "
        f"({ck['switch']['at1445']:.1f}% at 14:45, {ck['switch']['at1529']:.1f}% at 15:29).",
        f"Solver against the design's parity check (2025-09-03 11:00, Dhan prices at 11:00 only): forward minus index "
        f"{ck['parity']['F_minus_index']:.1f} points (the design: 22.5); call and put implied volatility at the same strike agree "
        f"within {ck['parity']['max_gap']:.3f} points at all {ck['parity']['strikes']} strikes from 300 below to 300 above (the "
        "design: within 0.1, within 0.03 at six).",
        "No Dhan option bar stamped 15:00 or later is kept: every Dhan load is cut to 14:31-14:45 (11:00 for the parity check) "
        "at once, and the cache asserts it. Dhan's iv column is never used.",
        f"Hedge: a leg gets a mark on {X['marks'][0]:.1f} of the cycle's {X['marks'][2]:.1f} days on average (put; call "
        f"{X['marks'][1]:.1f}); {X['fallbacks']} sales took the week's forward because the at-the-money pair did not both trade in "
        "the sale minute.",
        "Step zero re-derived on every run: the two spreads equal the frozen file and every step-zero figure equals the record "
        "saved before TEST; TRAIN's weeks inside the full run equal step zero's to the paisa."])
    # ---- take away
    rep.h("## The three things to take away")
    rep.item(f"1. The skew adds nothing to the at-the-money forecast of how much NIFTY moves in a week. Steep-skew weeks moved less "
            "than their price charged, so if anything the skew marks premium, not risk.")
    rep.item(f"2. Once direction is hedged out, the put was not measurably dearer than the call: Rs {g66['D']:+,.0f} a lot a week, "
            f"{g66['D_t']:.2f} luck-wobbles. The TEST could only see a premium of Rs {P['d_detect_rs']:,.0f} or more, so read it as "
            "'not seen', not 'not there'.")
    rep.item(f"3. Selling weekly 25-delta options naked earned nothing reliable in 2023-2026 after cost (Rs {lp['mean']:+,.0f} a week "
            f"for the put, Rs {lc['mean']:+,.0f} for the call, Rs {lsg['mean']:+,.0f} for both), against worst weeks near Rs 50,000 "
            "a lot. The skew is not a usable edge for the owner.")
    rep.raw()
    return rep.text()


def sizing(per_week_75, record_75):
    """Two sizes on the test capital at the lot of 65, from per-week rupees per 75 units (TEST) and the whole record."""
    x = np.asarray(per_week_75, float) * LOT_NOW / LOT
    rec = np.asarray(record_75, float) * LOT_NOW / LOT
    x, rec = x[np.isfinite(x)], rec[np.isfinite(rec)]
    dd_test, dd_all = worst_run_rs(x), worst_run_rs(rec)
    return dict(dd_test=dd_test, dd_all=dd_all, mean=float(x.mean()), month=float(x.mean() * 52 / 12),
                worst_week=float(x.min()), risk_raw=int(CAPITAL * DD_LIMIT // dd_test) if dd_test > 0 else 99,
                risk_all_raw=int(CAPITAL * DD_LIMIT // dd_all) if dd_all > 0 else 99)


def run_test(fz, P):
    t0 = time.time()
    ix = load_index()
    cyc = all_cycles()
    first_time = not TEST_STAMP.exists()
    if first_time:
        CACHE.mkdir(parents=True, exist_ok=True)
        TEST_STAMP.write_text(json.dumps(dict(
            test_first_read=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            step0_report_saved=dt.datetime.fromtimestamp(REPORT.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            if REPORT.exists() else None,
            frozen_at=fz["frozen_at"]), indent=1) + "\n")
    bars = Bars(years_kaggle=[2020, 2021, 2022, 2023, 2024], years_dhan=[2025, 2026])
    W = add_d(build_weeks(bars, ix, cyc, fz))
    X = dict(W=W, stamp=json.loads(TEST_STAMP.read_text()))
    # TRAIN must reproduce step zero exactly
    trw = W[W["half"] == "TRAIN"]
    pw = P["W"]
    for col in ("skew", "ivar", "rvar", "D", "put_naked", "call_naked"):
        a, b = trw[col].to_numpy(float), pw[col].to_numpy(float)
        assert np.allclose(a, b, equal_nan=True, rtol=0, atol=1e-9), f"TRAIN {col} differs from step zero"
    ok = week_ok(W)
    X["ok"] = ok
    X["drops"] = W.loc[W["drop"] != "", ["entry", "half", "drop"]].values.tolist()
    X["missing_s1"] = W.loc[(W["drop"] == "") & (W["valid_minutes"].fillna(0) < 5), ["entry", "half", "valid_minutes"]
                            ].values.tolist()
    X["settle_missing"] = W.loc[(W["drop"] == "") & W["settle"].isna(), "expiry"].astype(str).tolist()
    # ---- row 65
    b0, b1 = np.array(P["b0"]), np.array(P["b1"])
    TR = W[ok & (W["half"] == "TRAIN")].copy()
    TE = W[ok & (W["half"] != "TRAIN")].copy().sort_values("entry")
    for D_ in (TR, TE):
        f0, f1 = predict(D_, b0, b1)
        D_["y"] = np.log(D_["rvar"])
        D_["f0"], D_["f1"] = f0, f1
        D_["e0"], D_["e1"] = D_["y"] - f0, D_["y"] - f1
        D_["d"] = D_["e0"] ** 2 - D_["e1"] ** 2
        D_["lvix"] = (D_["vix_prev"] / 100) ** 2 * D_["tau_min"] / 525_600
    X["TR"], X["TE"] = TR, TE
    rows = []
    for lab, g in [("TEST, both halves (graded)", TE)] + [(h, TE[TE["half"] == h]) for h in
                                                            ("TEST 2023-01 to 2024-10", "TEST 2025-01 to 2026-07")] + \
                  [("TRAIN, in-sample (fitted here)", TR)]:
        rows.append(dict(label=lab, weeks=len(g), mse0=float((g["e0"] ** 2).mean()), mse1=float((g["e1"] ** 2).mean()),
                         dm=dm_stat(g["d"].to_numpy()), mean_e0=float(g["e0"].mean()), r=float(np.corrcoef(g["y"], g["f0"])[0, 1])))
    X["r65"] = pd.DataFrame(rows)
    X["gate1"] = bool(X["r65"].iloc[0]["dm"] > 2)
    y, xx, ss = TE["y"].to_numpy(), np.log(TE["ivar"].to_numpy()), TE["skew"].to_numpy()
    bt, se, _ = ols_nw(y, np.column_stack([np.ones_like(xx), xx, ss]))
    X["c_test"], X["c_test_t"] = float(bt[2]), float(bt[2] / se[2])
    X["b_test"] = bt.tolist()
    # VIX in place of IVAR (fitted on TRAIN)
    yv = np.log(TR["rvar"].to_numpy())
    xv = np.log(TR["lvix"].to_numpy())
    bv0, _ = ols(yv, np.column_stack([np.ones_like(xv), xv]))
    bv1, _ = ols(yv, np.column_stack([np.ones_like(xv), xv, TR["skew"].to_numpy()]))
    xvt = np.log(TE["lvix"].to_numpy())
    ev0 = TE["y"].to_numpy() - (bv0[0] + bv0[1] * xvt)
    ev1 = TE["y"].to_numpy() - (bv1[0] + bv1[1] * xvt + bv1[2] * TE["skew"].to_numpy())
    X["vix"] = dict(b0=bv0.tolist(), b1=bv1.tolist(), mse0=float((ev0 ** 2).mean()), mse1=float((ev1 ** 2).mean()),
                    dm=dm_stat(ev0 ** 2 - ev1 ** 2), dm_atm_vs_vix=dm_stat(ev0 ** 2 - TE["e0"].to_numpy() ** 2),
                    halves={h: dm_stat((ev0 ** 2 - ev1 ** 2)[(TE["half"] == h).to_numpy()]) for h in
                            ("TEST 2023-01 to 2024-10", "TEST 2025-01 to 2026-07")})
    # terciles (cuts from TRAIN) and slopes
    cuts = np.quantile(TR["skew"], [1 / 3, 2 / 3])
    X["cuts"] = cuts.tolist()
    for D_ in (TR, TE):
        D_["terc"] = np.where(D_["skew"] <= cuts[0], "low", np.where(D_["skew"] <= cuts[1], "middle", "high"))
        D_["ret"] = np.log(D_["settle"] / D_["index_1445"])
        D_["fall2"] = np.log(D_["settle"] / D_["F"]) < -2 * D_["w_atm"]
        D_["rise2"] = np.log(D_["settle"] / D_["F"]) > 2 * D_["w_atm"]
        D_["down_share"] = D_["rvar_down"] / D_["rvar"]
    terc = []
    for lab in ("low", "middle", "high"):
        g = TE[TE["terc"] == lab]
        gt = TR[TR["terc"] == lab]
        terc.append(dict(group=lab, weeks=len(g), skew=float(g["skew"].mean()), err=float(g["e0"].mean()),
                         down=float(g["down_share"].mean()), ret=float(g["ret"].mean()), falls=int(g["fall2"].sum()),
                         rises=int(g["rise2"].sum()), falls_train=int(gt["fall2"].sum()), weeks_train=len(gt)))
    X["terc"] = pd.DataFrame(terc)
    Xs = np.column_stack([np.ones(len(TE)), TE["skew"].to_numpy()])
    br, ser, _ = ols_nw(TE["ret"].to_numpy(), Xs)
    bd, sed, _ = ols_nw(TE["down_share"].to_numpy(), Xs)
    X["slope_ret"], X["slope_ret_t"] = float(br[1]), float(br[1] / ser[1])
    X["slope_down"], X["slope_down_t"] = float(bd[1]), float(bd[1] / sed[1])
    X["ret_sd"] = float(TE["ret"].std(ddof=1))
    # ---- row 66
    Wd = W[ok].copy()
    X["Wd"] = Wd
    out = []
    groups = [("TEST, both halves (graded)", Wd["half"] != "TRAIN")] + \
             [(h, Wd["half"] == h) for h in ("TEST 2023-01 to 2024-10", "TEST 2025-01 to 2026-07")] + \
             [("TRAIN (no fitted number; shown beside)", Wd["half"] == "TRAIN")]
    for lab, sel in groups:
        g = Wd[sel & Wd["both"]]
        sD, sO = stat(g["D"]), stat(g["D_once"])
        pre = g["D"] + LOT * fz["h_put"]
        out.append(dict(label=lab, weeks=sD["n"], D=sD["mean"], D_t=sD["t"], D_sd=sD["sd"], once=sO["mean"],
                        once_t=sO["t"], put_prem=float((LOT * g["put_premium"]).mean()),
                        be=float(pre.mean() / LOT), skew=float(g["skew"].median()),
                        put_hedged=float(g["put_hedged"].mean()), call_hedged=float(g["call_hedged"].mean())))
    X["r66"] = pd.DataFrame(out)
    X["gate2"] = bool(X["r66"].iloc[0]["D"] > 0 and X["r66"].iloc[0]["D_t"] > 2)
    legs = []
    for lab, col, okcol in (("25-delta put, naked", "put_naked", "put_ok"), ("25-delta call, naked", "call_naked", "call_ok"),
                            ("25-delta strangle (both)", "strangle", "both"),
                            ("put 300 points below the forward", "put300_naked", "put300_ok"),
                            ("call 300 points above the forward", "call300_naked", "call300_ok"),
                            ("strangle at 300 points", "strangle300", None)):
        for half_lab, sel in (("TEST", Wd["half"] != "TRAIN"), ("TRAIN", Wd["half"] == "TRAIN")):
            g = Wd[sel]
            v = g[col].dropna()
            st = stat(v)
            if col in ("put_naked", "call_naked", "put300_naked", "call300_naked"):
                pre = g[col.replace("naked", "naked_pre_spread")].dropna()
                prem = (LOT * g[col.replace("naked", "premium")]).dropna()
                be = float(pre.mean() / LOT)
            elif col == "strangle":
                gg = g[g["both"]]
                pre = gg["put_naked_pre_spread"] + gg["call_naked_pre_spread"]
                prem = LOT * (gg["put_premium"] + gg["call_premium"])
                be = float(pre.mean() / (2 * LOT))
            else:
                gg = g[g["put300_ok"] & g["call300_ok"]]
                pre = gg["put300_naked_pre_spread"] + gg["call300_naked_pre_spread"]
                prem = LOT * (gg["put300_premium"] + gg["call300_premium"])
                be = float(pre.mean() / (2 * LOT))
            legs.append(dict(label=lab, period=half_lab, weeks=st["n"], mean=st["mean"], t=st["t"],
                             worst=float(v.min()) if len(v) else np.nan, win=float((v > 0).mean() * 100) if len(v) else np.nan,
                             prem=float(prem.mean()), be=be))
    X["legs"] = pd.DataFrame(legs)
    # sizing on the test capital (TEST weeks in date order; whole record beside)
    Wd_sorted = Wd.sort_values("entry")
    te = Wd_sorted[Wd_sorted["half"] != "TRAIN"]
    sz = {}
    for lab, col, margin in (("25-delta put, naked", "put_naked", MARGIN_LEG), ("25-delta call, naked", "call_naked", MARGIN_LEG),
                             ("25-delta strangle", "strangle", MARGIN_STRANGLE)):
        s_ = sizing(te[col], Wd_sorted[col])
        s_["all_in"] = int(CAPITAL // margin)
        s_["margin"] = margin
        s_["risk"] = max(1, min(s_["risk_raw"], s_["all_in"]))
        s_["fits"] = s_["risk_raw"] >= 1
        sz[lab] = s_
    X["sizing"] = sz
    # ---- the skew itself, by period (descriptive)
    lv = []
    for lab, sel in (("TRAIN 2020-2022", Wd["half"] == "TRAIN"), ("TEST 2023-01 to 2024-10", Wd["half"] == "TEST 2023-01 to 2024-10"),
                     ("TEST 2025-01 to 2026-07", Wd["half"] == "TEST 2025-01 to 2026-07")):
        g = Wd[sel]
        lv.append(dict(period=lab, weeks=len(g), skew=float(g["skew"].median()), skew_sd=float(g["skew"].std(ddof=1)),
                       put_wing=float(g["put_wing"].median()), call_wing=float(g["call_wing"].median()),
                       ratio=float(g["ratio"].median()), w_atm=float(np.sqrt(g["ivar"]).median() * 100),
                       minutes=float(g["valid_minutes"].median()), put_z=float(g["put_z"].median()),
                       call_z=float(g["call_z"].median()), put_delta=float(-g["put_delta0"].median()),
                       call_delta=float(g["call_delta0"].median())))
    X["levels"] = pd.DataFrame(lv)
    worst = te.nsmallest(3, "put_naked")[["entry", "expiry", "put_naked", "put_K", "settle", "index_1445"]]
    X["worst_put"] = worst
    X["worst_call"] = te.nsmallest(3, "call_naked")[["entry", "expiry", "call_naked", "call_K", "settle", "index_1445"]]
    X["fallbacks"] = int(Wd["put_fallback"].fillna(0).sum() + Wd["call_fallback"].fillna(0).sum())
    X["marks"] = (float(Wd["put_marks"].mean()), float(Wd["call_marks"].mean()), float(Wd["n_days"].mean()))
    X["skew_sd_test"] = float(TE["skew"].std(ddof=1))
    X["idx_gap_days"] = int(W["index_days_not_in_option_file"].fillna(0).sum())
    # ---- checks
    X["checks"] = checks(ix, W)
    print(f"  TEST read and graded in {time.time() - t0:.0f}s", flush=True)
    print_test(X)
    return X


def checks(ix, W) -> dict:
    C = {}
    # the index switch: minute file against Dhan's spot on the days both hold
    mf = pd.read_csv(INDEX_MINUTE, usecols=["date", "close"])
    mf["date"] = pd.to_datetime(mf["date"], format="%Y-%m-%d %H:%M:%S")
    mf = mf.drop_duplicates("date").set_index("date")["close"]
    sp = dl.load_spot("2025-01-01", "2026-05-14")
    both = mf.reindex(sp.index).dropna()
    gap = (both - sp.reindex(both.index)).abs()
    h = both.index.strftime("%H:%M")
    C["switch"] = dict(minutes=int(len(gap)), within1=float((gap <= 1).mean() * 100),
                       at1445=float((gap[h == "14:45"] <= 1).mean() * 100), at1529=float((gap[h == "15:29"] <= 1).mean() * 100),
                       days=int(len(np.unique(both.index.normalize()))))
    # the design's parity check on 2025-09-03 11:00 (Dhan prices at 11:00 only)
    d = dl.load_dhan("2025-09-03")
    d = d[d["timestamp"] == pd.Timestamp("2025-09-03 11:00")].copy()
    dl._MONTHS.clear()
    S = float(ix.loc[pd.Timestamp("2025-09-03 11:00")])
    K = nearest(S, np.arange(20000, 30001, 50))
    px = {(int(k), t): float(c) for k, t, c in zip(d["strike"], d["type"], d["close"])}
    F = K + px[(K, "CE")] - px[(K, "PE")]
    T = ((pd.Timestamp("2025-09-09 15:30") - pd.Timestamp("2025-09-03 11:00")).total_seconds() / 86400) / 365
    rows = []
    for k in range(K - 300, K + 301, 100):
        if (k, "CE") in px and (k, "PE") in px:
            wc, wp = solve_w(px[(k, "CE")], F, k, True), solve_w(px[(k, "PE")], F, k, False)
            rows.append(dict(strike=k, call=wc / np.sqrt(T) * 100, put=wp / np.sqrt(T) * 100))
    pr = pd.DataFrame(rows)
    pr["gap"] = (pr["call"] - pr["put"]).abs()
    C["parity"] = dict(F_minus_index=F - S, strikes=len(pr), max_gap=float(pr["gap"].max()),
                       within_003=int((pr["gap"] <= 0.03).sum()), table=pr)
    return C


def print_test(X):
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(X["r65"].round(4).to_string(index=False))
        print(f"gate 1: {X['gate1']}; c on TEST alone {X['c_test']:+.3f} (t {X['c_test_t']:+.2f}); VIX: {X['vix']}")
        print(X["terc"].round(4).to_string(index=False))
        print(f"slope of return on SKEW {X['slope_ret']:+.4f} (t {X['slope_ret_t']:+.2f}); downside share "
              f"{X['slope_down']:+.3f} (t {X['slope_down_t']:+.2f})")
        print(X["r66"].round(2).to_string(index=False))
        print(f"gate 2: {X['gate2']}")
        print(X["legs"].round(2).to_string(index=False))
        for k, v in X["sizing"].items():
            print(k, {a: (round(b, 1) if isinstance(b, float) else b) for a, b in v.items()})
        print("drops", X["drops"])
        print("missing S1", X["missing_s1"], "settle missing", X["settle_missing"])
        print("checks", {k: v for k, v in X["checks"]["switch"].items()},
              {k: v for k, v in X["checks"]["parity"].items() if k != "table"})
        print(X["checks"]["parity"]["table"].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
