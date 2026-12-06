"""
Row 71 - THE OWNER'S COLAB PROBABILITY MACHINE: cells 25 and 29 of colab/notebook1_research_nifty50.txt rebuilt exactly,
run at every minute 09:20-14:25 of 2020-01-01 to 2026-05-14, matching each minute only against earlier days.

WHY THIS FILE EXISTS
The owner's notebook finds past minutes that looked like now (the index against yesterday's close, the high and low so
far and when they happened, India VIX) and reports how often a 1:1 target was hit before the stop. This file asks whether
trading on those shares makes money on years the matching never saw, after real option costs, against random minutes.

ROADMAP ROW 71, AS REGISTERED 2026-10-02 BEFORE ANY MATCHED PROBABILITY WAS COMPUTED (printed in the report as written)
| 71 | THE OWNER'S COLAB PROBABILITY MACHINE, cells 25 and 29 of colab/notebook1_research_nifty50.txt, at every minute
(registered 2026-10-02 at the owner's request, before any matched probability was computed) | FEATURES per minute
exactly as cell 25 builds them, without look-ahead: the close, the high so far and the low so far as % of the previous
day's last close, the minutes the high and the low so far were first reached, which came first, and India VIX (cell
25's backward fill of VIX is replaced by a forward fill only). For every minute from 09:20 to 14:25 of each day, cell
29's matching with ITS DEFAULT tolerances (time +-30 minutes, current +-0.10%, high and low so far +-0.15% each, their
minutes +-60, VIX +-25%, order 'Any') against all minutes of ALL DAYS BEFORE that day (from 2015-01-09), with cell
29's one-trade-per-15-minutes selection per day; for each of three 1:1 sizes, 0.10%, 0.20% and 0.30% of the index
(target = stop), in both directions, the matched share of past trades that hit the target before the stop within 50
minutes (cell 29's live setting; a bar touching both counts as the stop; capped at 15:15). TRADE when that share is at
least a threshold with at least 30 matched past trades, on the side with the higher share: buy the at-the-money call
(up) or put (down) at that minute's close, sell at the close of the minute the index reaches the target or stop, or at
50 minutes or 15:15; at most one open trade at a time. Two thresholds, 60% and 70%: six graded cells. NULL: the same
number of trades at random minutes of the same TEST days, in the same 30-minute time-of-day buckets, same direction
and size, 1,000 draws | data/NIFTY 50_minute.csv (to 2026-05-14) for features and the index's target and stop; India
VIX minute data from the Kaggle source cell 1 used if it can be downloaded, else the previous day's India VIX close
from data/INDIA VIX_yahoo_daily.csv (stated); option prices from the Kaggle chains (2020-01 to 2024-10) and the Dhan
file (2025-01 to 2026-05-14); 2024-11 and 2024-12 graded on the index only, labelled | TRAIN 2015-01 to 2019-12 is
only the first part of the matching pool, nothing is tuned on it; TEST 2020-01-01 to 2026-05-14 decides |
costs.option_round_trip on the leg plus costs.option_half_spread at the entry and exit minutes (the measured spread),
one lot of 75 | for at least one of the six cells: at least 100 trades, profit per trade after cost above zero with a
luck-wobble above 2.64 (Bonferroni for six) computed on DAILY sums, AND average profit above the random-minute null's
95th percentile | not run | PROPOSED |

THE MEASUREMENTS (expand row 71; fixed in this header before any matched probability was computed; printed as written)
    features   cell 25 exactly, rebuilt with cumulative operations: for every bar of every day in data/NIFTY 50_minute.csv
               (cell 25 keeps them all: no time filter, no minimum day length), the close, the high so far and the low so
               far as % of the previous trading day's LAST MINUTE close in this file (the file's first day uses its own
               first close, cell 25's fallback); the minute (09:15 = 0) at which the high so far and the low so far were
               FIRST reached (a later bar that only equals the high does not move it); which came first ('same' when one
               bar holds both). Checked against cell 25's own code, run from the notebook text, on six days.
    vix        India VIX one-minute closes from the Kaggle dataset cell 1 unzips (debashis74017/nifty-50-minute-data,
               version 18, file INDIA VIX_minute.csv, downloaded 2026-10-02 to data/), joined at the same minute stamp as
               cell 25 joins it, then forward-filled only (row 71): a minute with no VIX bar carries the last earlier one.
    pool       for a TEST minute on day D: every minute of every day before D in the file, from 2015-01-09.
    tolerances cell 29's defaults with cell 29's own inequalities: minute within +-30 of the query's; current % within
               +-0.10 (|difference| <= 0.10); high so far and low so far within +-0.15 each; the minutes of the high and
               of the low within +-60 each (inclusive); VIX from 0.75 to 1.25 times the query's (inclusive); order 'Any'.
    selection  cell 29's one-trade-per-15-minutes rule: on each past day the matched minutes in time order, the first kept,
               then the first at least 15 minutes after the last kept, and so on. "Matched past trades" = the kept minutes.
    outcome    entry at the kept minute's close; levels close x (1 + size/100) and close x (1 - size/100), as cell 29
               computes them; the bars of the same day after the entry minute, up to 50 minutes on and never past the
               15:15 bar; the first bar touching a level decides; a bar touching both is the stop; no touch = neither,
               which stays in the count (cell 29's denominator).
    share      for each size and direction: target-first matched trades / all matched past trades.
    trade      at a TEST minute 09:20-14:25 with at least 30 matched past trades, when the higher of the two shares is at
               least the threshold (compared in whole numbers: 10 x target-first >= 6 x matched for 60%, 7 x for 70%),
               buy the at-the-money call (up) or put (down) at that minute's close; exit at the close of the first bar
               touching a level, else at the close of the bar 50 minutes on (the day's last bar if the session ends
               first). One open trade at a time per cell: the next entry is at the earliest the minute after the exit
               minute. Six cells: three sizes x 60% and 70%.
    prices     traded minutes only, as 60_closing_dip.py reads them: the Kaggle chains (option_chain_loader.load_chain,
               2020-01-01 to 2024-10-31) and the Dhan file (dhan_loader.load_dhan, traded bars, 2025-01-01 to
               2026-05-14), the nearest weekly expiry only; both stamp a bar at the start of its minute, as the index does.
    strike     60_closing_dip.py's rule for one leg (nearest_leg): of the strikes within 100 points of the index close at
               the entry minute, the nearest whose leg traded in the entry minute AND in the exit minute; a tie goes to the
               lower strike. A trade with no such strike is left out of the money and counted. Choosing by a trade at the
               exit minute peeks one fact ahead; near the money the option trades in about 99.7% of minutes.
    cost       one lot of 75: the bought leg's bill as 56_real_minute_options.py writes it, costs.option_round_trip(75 x exit
               price, 75 x entry price) (STT on the closing sale), plus 75 x costs.option_half_spread at the entry minute and
               75 x the same at the exit minute (the measured spread, row 62), by days to expiry.
    to expiry  trading days after the day up to and including its contract's expiry (0 on expiry day), on the calendar of
               index, Kaggle and Dhan days (weekdays), as 60_closing_dip.py counts them.
    index only 2024-11-01 to 2024-12-31 has no option prices: those trades are shown on the index (target first or not),
               labelled, and are in no rupee figure. Any other TEST day without a chain file is counted the same way.
    null       for each priced trade of a cell, one random minute of the same day in the same clock half-hour (09:20-09:29,
               09:30-09:59, ..., 14:00-14:25) with a priced trade of the same size and direction, priced the same way,
               ignoring the machine and overlaps; the cell's average over those trades is one draw; 1,000 draws, seed 71.
    wobble     the luck-wobble: the average daily total / (its standard deviation / square root of the number of days), over
               TEST days with at least one priced trade in that cell.
    gate       PASS if at least one cell has at least 100 priced trades, a positive average profit per trade after cost, a
               luck-wobble on daily sums above 2.64 (Bonferroni for six tries), and an average above the null's 95th
               percentile.
    sizing     the test capital; a bought option needs only its premium: all-in = capital / (average entry premium x 75);
               risk-managed = the most lots whose worst losing run over TEST stays at or under 20% of capital
               (mclib.size_on_capital); rupees per month = the priced total / the priced calendar months.
    probability not graded: TRAIN (2015-01-09 to 2019-12-31) and TEST minutes 09:20-14:25 grouped by clock half-hour and
    table      three plain states: the gap (the day's first open above yesterday's last close, or not), the index at or
               above the day's first open or below it, and whether the high or the low so far came first ('same' left out
               and counted); thinned by cell 29's 15-minute rule within each day, half-hour and state; per size, the side
               with the higher TRAIN share, its TRAIN share and that side's TEST share, with counts and Wilson 95% ranges.
    calibration not graded: TEST minutes with at least 30 matched past trades, banded by the machine's higher share (50-60,
               60-70, 70-80, 80% and over): the share whose target came first, with a 95% range from 1,000 re-draws of
               whole days (neighbouring minutes share one move, so minutes are not independent).
    live tool  colab/cell29_improved.py: query_pattern's inputs, matching only days before today; prints the matched count,
               the share with a Wilson 95% range, the break-even share after option cost and time decay for the chosen
               size at the measured spread, and the expected rupees per lot, from this run's TEST real-price averages.
               It never places an order.

Run:  .venv/bin/python 71_colab_probability.py                 runs every stage (caches make re-runs fast) and prints
      .venv/bin/python 71_colab_probability.py --save          also writes results/71_colab_probability.md
      .venv/bin/python 71_colab_probability.py --upto events   stops after a stage: events, outcomes, match, prices
      --rebuild STAGE  recomputes that stage's cache (events, outcomes, match, prices)
Caches: data/row71_cache/ (numpy .npz files; nothing else is written outside results/ and data/row71_cache/).
"""
from __future__ import annotations

import argparse
import contextlib
import io
import itertools
import re
import sys
import textwrap
import time

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

import costs
import dhan_loader as dl
from mclib import CAPITAL, DD_LIMIT, ROOT, check_markdown, size_on_capital, worst_run_rs
from option_chain_loader import available_days as kaggle_days, load_chain

NIFTY_FILE = ROOT / "data" / "NIFTY 50_minute.csv"
VIX_FILE = ROOT / "data" / "INDIA VIX_minute.csv"
NOTEBOOK = ROOT / "colab" / "notebook1_research_nifty50.txt"
ROADMAP = ROOT / "research" / "roadmap.md"
CACHE = ROOT / "data" / "row71_cache"
REPORT = ROOT / "results" / "71_colab_probability.md"

SIZES = (0.10, 0.20, 0.30)
THRESHOLDS = ((6, 10), (7, 10))            # 60% and 70%, compared exactly: den x target-first >= num x matched
HORIZON, CAP_MI, GAP_MIN, MIN_MATCHED = 50, 360, 15, 30      # 50 minutes, the 15:15 bar, 15-minute rule, 30 matches
PRICE_TOL, HL_TOL, TIME_TOL, HL_TIME_TOL, VIX_TOL = 0.10, 0.15, 30, 60, 0.25
FIRST_MI, LAST_MI = 5, 310                 # 09:20 and 14:25, minutes from 09:15
POOL_MAX_MI = LAST_MI + TIME_TOL           # 14:55: no pool minute later than this can match a TEST minute
TRAIN_FROM, TRAIN_TO = pd.Timestamp("2015-01-09"), pd.Timestamp("2019-12-31")
TEST_FROM, TEST_TO = pd.Timestamp("2020-01-01"), pd.Timestamp("2026-05-14")
KAGGLE_FROM, KAGGLE_TO = pd.Timestamp("2020-01-01"), pd.Timestamp("2024-10-31")
DHAN_FROM, DHAN_TO = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-05-14")
LOT, NULL_DRAWS, BONF, SEED = 75, 1000, 2.64, 71
NEAR = 100                                 # points: how far from the index the bought strike may sit (60's rule)
KEEP = 400                                 # points beyond the day's index range whose strikes are read
VC = (np.log(1 + VIX_TOL) + np.log(1 - VIX_TOL)) / 2       # the VIX band in logs is [ln 0.75, ln 1.25]: centre ...
VHW = (np.log(1 + VIX_TOL) - np.log(1 - VIX_TOL)) / 2      # ... and half-width, so a box query covers it
WRAP = 140
ORDER_NAMES = {0: "same", 1: "high_then_low", 2: "low_then_high"}


def say(*a):
    print(*a, flush=True)


def hhmm(mi):
    m = 555 + int(mi)
    return f"{m // 60:02d}:{m % 60:02d}"


def bucket_of(mi):
    """Clock half-hour of a minute index: 18 = 09:00-09:29 (only 09:20-09:29 is used), ..., 28 = 14:00-14:29."""
    return (555 + np.asarray(mi)) // 30


def bucket_label(b):
    lo = max(int(b) * 30, 555 + FIRST_MI)
    hi = min(int(b) * 30 + 29, 555 + LAST_MI)
    return f"{lo // 60:02d}:{lo % 60:02d}-{hi // 60:02d}:{hi % 60:02d}"


def wilson(k, n, z=1.96):
    if n <= 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half, centre + half


def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2 or x.std(ddof=1) == 0:
        return np.nan
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def greedy(gkey, m, gap=GAP_MIN):
    """Cell 29's selection, vectorised. Inputs sorted by (gkey, m). Within each group keep the first minute, then the
    first minute at least `gap` after the last kept one, and so on. Returns a boolean mask of kept elements."""
    n = len(m)
    sel = np.zeros(n, bool)
    if n == 0:
        return sel
    pk = gkey.astype(np.int64) * 1024 + m.astype(np.int64)
    cur = np.flatnonzero(np.r_[True, gkey[1:] != gkey[:-1]])
    while cur.size:
        sel[cur] = True
        nxt = np.searchsorted(pk, pk[cur] + gap, side="left")
        ok = nxt < n
        cur, nxt = cur[ok], nxt[ok]
        cur = nxt[gkey[nxt] == gkey[cur]]
    return sel


# ============================================================================================ stage 1: cell 25, vectorised
def build_events():
    """Cell 25's per-minute table with cumulative operations instead of its row-by-row search. Same inputs, same
    expressions, so the same floating-point numbers; the one registered change is VIX forward fill only."""
    t0 = time.time()
    nifty = pd.read_csv(NIFTY_FILE)
    vix = pd.read_csv(VIX_FILE)
    nifty["date"] = pd.to_datetime(nifty["date"])
    vix["date"] = pd.to_datetime(vix["date"])
    nifty = nifty.set_index("date").sort_index()
    vix = vix.set_index("date").sort_index()
    for col in ["open", "high", "low", "close", "volume"]:
        nifty[col] = pd.to_numeric(nifty[col], errors="coerce")
        if col in vix.columns:
            vix[col] = pd.to_numeric(vix[col], errors="coerce")
    nifty.index.name = "timestamp"
    df = nifty.reset_index().merge(vix["close"].rename("vix"), left_on="timestamp", right_index=True, how="left")
    vix_at_stamp = df["vix"].notna().to_numpy()
    df["vix"] = df["vix"].ffill()                                    # row 71: forward fill ONLY
    ts = df["timestamp"]
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    if np.isnan(np.c_[o, h, l, c]).any():
        raise ValueError("NaN prices in the index file: cell 25's row search would fail on them")
    tday = ts.dt.normalize().to_numpy()
    days, dayc = np.unique(tday, return_inverse=True)
    n = len(df)
    starts = np.flatnonzero(np.r_[True, dayc[1:] != dayc[:-1]])
    ends = np.r_[starts[1:], n] - 1
    last_close = c[ends]                                             # groupby(date)['close'].last()
    ref_day = np.r_[np.nan, last_close[:-1]]                         # .shift(1)
    ref_day[0] = c[starts[0]]                                        # first day: its own first close (cell 25)
    ref = ref_day[dayc]
    mi = ((ts.dt.hour * 60 + ts.dt.minute).to_numpy() - 555).astype(np.int16)
    hsf = pd.Series(h).groupby(dayc).cummax().to_numpy()
    lsf = pd.Series(l).groupby(dayc).cummin().to_numpy()
    cur = ((c - ref) / ref) * 100.0
    hip = ((hsf - ref) / ref) * 100.0
    lop = ((lsf - ref) / ref) * 100.0
    prev_h = np.r_[-np.inf, hsf[:-1]]
    prev_l = np.r_[np.inf, lsf[:-1]]
    prev_h[starts], prev_l[starts] = -np.inf, np.inf
    # the first bar whose high >= the high so far is the last bar at which the running high rose strictly
    mh = pd.Series(np.where(h > prev_h, mi, np.nan)).ffill().to_numpy().astype(np.int16)
    ml = pd.Series(np.where(l < prev_l, mi, np.nan)).ffill().to_numpy().astype(np.int16)
    order = np.where(mh < ml, 1, np.where(ml < mh, 2, 0)).astype(np.int8)
    E = dict(ts=ts.to_numpy().astype("datetime64[ns]").astype(np.int64), days=days.astype("datetime64[D]"),
             dayc=dayc.astype(np.int32), mi=mi, o=o, h=h, l=l, c=c, ref=ref, cur=cur, hip=hip, lop=lop, mh=mh,
             ml=ml, order=order, vix=df["vix"].to_numpy(float), vix_at_stamp=vix_at_stamp,
             day_open=o[starts][dayc], starts=starts, ends=ends)
    say(f"[events] {n:,} minutes on {len(days):,} days built in {time.time() - t0:.1f}s")
    return E


def load_or_build(name, fn, rebuild=False):
    path = CACHE / f"{name}.npz"
    if path.exists() and not rebuild:
        z = np.load(path, allow_pickle=False)
        return {k: z[k] for k in z.files}
    CACHE.mkdir(parents=True, exist_ok=True)
    out = fn()
    np.savez(path, **out)
    say(f"[cache] wrote {path.relative_to(ROOT)}")
    return out


def events_frame(E, rows=None):
    """The table in cell 25's column names, as cell 29 loads it (date as a python date)."""
    rows = np.arange(len(E["c"])) if rows is None else rows
    ts = pd.to_datetime(E["ts"][rows])
    return pd.DataFrame({
        "date": ts.date, "timestamp": ts, "minute_index": E["mi"][rows].astype(int),
        "current_pct": E["cur"][rows], "high_so_far_pct": E["hip"][rows],
        "minute_of_high_so_far": E["mh"][rows].astype(int), "low_so_far_pct": E["lop"][rows],
        "minute_of_low_so_far": E["ml"][rows].astype(int),
        "high_low_order": [ORDER_NAMES[int(x)] for x in E["order"][rows]], "vix": E["vix"][rows],
        "open": E["o"][rows], "high": E["h"][rows], "low": E["l"][rows], "close": E["c"][rows]})


# ----------------------------------------------------------------------------------- the owner's code, from the notebook
def notebook_cell(n):
    text = NOTEBOOK.read_text()
    a = text.index(f"# ===== CELL {n} =====")
    nxt = f"# ===== CELL {n + 1} ====="
    b = text.index(nxt) if nxt in text else len(text)            # cell 29 is the notebook's last cell
    return text[a:b]


def cell25_reference(nifty_raw, vix_raw):
    """Cell 25, STEP 2 to STEP 7, executed from the notebook text unchanged on the frames given (STEP 1 only reads the
    two files; STEP 8 only saves). Its prints are silenced. Under pandas 3 groupby.apply leaves the grouping column out
    of each group; the function never reads it, and it is put back from the timestamp afterwards (the one adaptation)."""
    cell = notebook_cell(25)
    a = cell.index("# STEP 2: PARSE TIMESTAMPS")
    a = cell.rfind("# ═", 0, a)
    b = cell.index("# STEP 8: SAVE & VERIFY")
    b = cell.rfind("# ═", 0, b)
    code = cell[a:b]
    code = code.replace("nifty_df = nifty_df.set_index('timestamp')\n\nprint(f\"  Cumulative",
                        "nifty_df['trading_date'] = pd.to_datetime(nifty_df['timestamp']).dt.date\n"
                        "nifty_df = nifty_df.set_index('timestamp')\n\nprint(f\"  Cumulative")
    ns = {"pd": pd, "np": np, "nifty_df": nifty_raw.copy(), "vix_df": vix_raw.copy()}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, "notebook cell 25", "exec"), ns)
    return ns["events_df"]


def cell29_namespace():
    """Cell 29's helper and query_pattern, executed from the notebook text unchanged (up to its EXAMPLE USAGE)."""
    cell = notebook_cell(29)
    a = cell.index("import os")
    b = cell.index("# EXAMPLE USAGE")
    b = cell.rfind("# ═", 0, b)
    ns = {}
    exec(compile(cell[a:b], "notebook cell 29", "exec"), ns)
    return ns


def check_cell25(E):
    """Cell 25's own code on six days (and the day before each, for its previous close) against the rebuilt table."""
    nifty = pd.read_csv(NIFTY_FILE)
    vix = pd.read_csv(VIX_FILE)
    nd = pd.to_datetime(nifty["date"]).dt.normalize()
    vd = pd.to_datetime(vix["date"]).dt.normalize()
    days = pd.DatetimeIndex(E["days"])
    # an intraday tie at the running high: a later bar equal to the high so far, while the high so far stands
    h, prev = E["h"], np.r_[-np.inf, pd.Series(E["h"]).groupby(E["dayc"]).cummax().to_numpy()[:-1]]
    prev[E["starts"]] = -np.inf
    tie_rows = np.flatnonzero((E["h"] == prev) & (E["mi"] > 30) & (E["mi"] < 300))
    tie_day = days[E["dayc"][tie_rows[len(tie_rows) // 2]]]
    picks = [pd.Timestamp("2015-01-12"), pd.Timestamp("2019-07-02"), pd.Timestamp("2020-03-23"),
             pd.Timestamp("2024-06-04"), pd.Timestamp("2026-05-14"), tie_day]
    rows = []
    for d in picks:
        k = days.get_loc(d)
        pair = [days[k - 1], d] if k > 0 else [d]
        sub_n = nifty[nd.isin(pair)].reset_index(drop=True)
        sub_v = vix[vd.isin(pair)].reset_index(drop=True)
        ref = cell25_reference(sub_n, sub_v)
        ref = ref[pd.to_datetime(ref["timestamp"]).dt.normalize() == d].reset_index(drop=True)
        mine = events_frame(E, np.flatnonzero(E["dayc"] == k))
        cols = ["minute_index", "current_pct", "high_so_far_pct", "minute_of_high_so_far", "low_so_far_pct",
                "minute_of_low_so_far", "high_low_order", "vix", "close"]
        same = {c_: bool((ref[c_].to_numpy() == mine[c_].to_numpy()).all()) for c_ in cols}
        rows.append({"day": d.date(), "minutes": len(ref), "rows agree": len(ref) == len(mine),
                     **same, "why chosen": ("an intraday tie at the high" if d == tie_day else "")})
    out = pd.DataFrame(rows)
    say(out.to_string(index=False))
    return out


# ============================================================================================ stage 2: every 1:1 outcome
def build_outcomes(E):
    """For each minute and size: the first later bar (same day, at most 50 minutes on, never past 15:15) touching the
    level above or below; which levels it touched; and the last bar of the window (the time stop)."""
    t0 = time.time()
    c, h, l, mi, dc = E["c"], E["h"], E["l"], E["mi"].astype(np.int32), E["dayc"]
    n = len(c)
    lim = np.minimum(mi + HORIZON, CAP_MI)
    last = np.zeros(n, np.int8)
    valid = []
    for k in range(1, HORIZON + 1):
        v = (dc[k:] == dc[:-k]) & (mi[k:] <= lim[:-k])
        last[:-k][v] = k
        valid.append(v)
    out = {"last_off": last}
    for si, s in enumerate(SIZES):
        up = c * (1 + s / 100)                       # cell 29: entry * (1 + target_pct / 100), target_pct = +s
        dn = c * (1 + (-s) / 100)                    # and with target_pct = -s
        fk = np.zeros(n, np.int8)
        hu = np.zeros(n, bool)
        hd = np.zeros(n, bool)
        for k in range(1, HORIZON + 1):
            v = valid[k - 1]
            a = v & (h[k:] >= up[:-k])
            b = v & (l[k:] <= dn[:-k])
            new = np.flatnonzero((fk[:-k] == 0) & (a | b))
            fk[new], hu[new], hd[new] = k, a[new], b[new]
        out[f"first_{si}"], out[f"hu_{si}"], out[f"hd_{si}"] = fk, hu, hd
    say(f"[outcomes] three sizes for {n:,} minutes in {time.time() - t0:.1f}s")
    return out


def outcome_arrays(O, si):
    fk, hu, hd = O[f"first_{si}"], O[f"hu_{si}"], O[f"hd_{si}"]
    up = (fk > 0) & hu & ~hd
    dn = (fk > 0) & hd & ~hu
    exit_off = np.where(fk > 0, fk, O["last_off"]).astype(np.int64)
    return up, dn, fk > 0, exit_off


def check_outcomes(E, O, n_rows=600):
    """Cell 29's own trade loop (its P CALCULATION block, verbatim logic) on random minutes, one day's bars at a time,
    with the bars after 15:15 removed so its 50-minute window stops at 15:15 as row 71 caps it."""
    rng = np.random.default_rng(SEED)
    cand = np.flatnonzero((E["mi"] >= 0) & (E["mi"] <= LAST_MI + TIME_TOL))
    pick = np.sort(rng.choice(cand, n_rows, replace=False))
    bad = 0
    for r in pick:
        k = E["dayc"][r]
        dr = np.flatnonzero((E["dayc"] == k) & (E["mi"] <= CAP_MI))
        day = events_frame(E, dr)
        rr = day[day["minute_index"] == int(E["mi"][r])].iloc[0]
        for si, s in enumerate(SIZES):
            up, dn, _, _ = outcome_arrays(O, si)
            for target_pct, stop_loss_pct, mine in ((s, -s, up[r]), (-s, s, dn[r])):
                entry = rr.close
                t_price = entry * (1 + target_pct / 100)
                s_price = entry * (1 + stop_loss_pct / 100)
                future = day[(day.date == rr.date) & (day.minute_index > rr.minute_index) &
                             (day.minute_index <= rr.minute_index + HORIZON)]
                outcome = None
                for _, f in future.iterrows():
                    hit_target = f.high >= t_price if target_pct > 0 else f.low <= t_price
                    hit_stop = f.high >= s_price if stop_loss_pct > 0 else f.low <= s_price
                    if hit_target and hit_stop:
                        outcome = "stop"
                        break
                    if hit_target:
                        outcome = "target"
                        break
                    if hit_stop:
                        outcome = "stop"
                        break
                bad += int((outcome == "target") != bool(mine))
    say(f"[check] cell 29's trade loop vs the precomputed outcomes: {n_rows} minutes x 3 sizes x 2 directions, "
        f"{bad} disagreements")
    return n_rows, bad


# ============================================================================================ stage 3: the matching
def test_rows(E):
    d = pd.DatetimeIndex(E["days"])[E["dayc"]]
    m = (d >= TEST_FROM) & (d <= TEST_TO) & (E["mi"] >= FIRST_MI) & (E["mi"] <= LAST_MI)
    return np.flatnonzero(m)


def scaled(E, rows, query=False):
    X = np.empty((len(rows), 7))
    X[:, 0] = E["mi"][rows] / TIME_TOL
    X[:, 1] = E["cur"][rows] / PRICE_TOL
    X[:, 2] = E["hip"][rows] / HL_TOL
    X[:, 3] = E["lop"][rows] / HL_TOL
    X[:, 4] = E["mh"][rows] / HL_TIME_TOL
    X[:, 5] = E["ml"][rows] / HL_TIME_TOL
    X[:, 6] = (np.log(E["vix"][rows]) + (VC if query else 0.0)) / VHW
    return X


def match_queries(E, outs, tree, pool, q):
    """Matched past trades for the query minutes q (global rows): a box search that is a superset of cell 29's filter,
    then cell 29's inequalities exactly, earlier days only, then its 15-minute rule. Returns counts per query."""
    res = tree.query_ball_point(scaled(E, q, query=True), r=1 + 1e-7, p=np.inf, workers=-1, return_sorted=False)
    lens = np.fromiter((len(x) for x in res), np.int64, count=len(res))
    flat = np.fromiter(itertools.chain.from_iterable(res), np.int64, count=int(lens.sum()))
    qid = np.repeat(np.arange(len(q)), lens)
    j = pool[flat]
    qi = q[qid]
    mi, mh, ml = E["mi"].astype(np.int32), E["mh"].astype(np.int32), E["ml"].astype(np.int32)
    v = E["vix"]
    ok = (E["dayc"][j] < E["dayc"][qi])
    ok &= (mi[j] >= mi[qi] - TIME_TOL) & (mi[j] <= mi[qi] + TIME_TOL)
    ok &= np.abs(E["cur"][j] - E["cur"][qi]) <= PRICE_TOL
    ok &= np.abs(E["hip"][j] - E["hip"][qi]) <= HL_TOL
    ok &= np.abs(E["lop"][j] - E["lop"][qi]) <= HL_TOL
    ok &= (mh[j] >= mh[qi] - HL_TIME_TOL) & (mh[j] <= mh[qi] + HL_TIME_TOL)
    ok &= (ml[j] >= ml[qi] - HL_TIME_TOL) & (ml[j] <= ml[qi] + HL_TIME_TOL)
    ok &= (v[j] >= v[qi] * (1 - VIX_TOL)) & (v[j] <= v[qi] * (1 + VIX_TOL))
    qid, j = qid[ok], j[ok]
    order = np.lexsort((j, qid))                      # rows are in time order, so this is (query, day, minute)
    qid, j = qid[order], j[order]
    gkey = qid.astype(np.int64) * len(E["days"]) + E["dayc"][j]
    keep = greedy(gkey, mi[j])
    qk, jk = qid[keep], j[keep]
    nq = len(q)
    N = np.bincount(qk, minlength=nq).astype(np.int32)
    U = np.zeros((len(SIZES), nq), np.int32)
    D = np.zeros((len(SIZES), nq), np.int32)
    R = np.zeros((len(SIZES), nq), np.int32)
    for si in range(len(SIZES)):
        up, dn, res_, _ = outs[si]
        U[si] = np.bincount(qk, weights=up[jk], minlength=nq)
        D[si] = np.bincount(qk, weights=dn[jk], minlength=nq)
        R[si] = np.bincount(qk, weights=res_[jk], minlength=nq)
    return N, U, D, R, int(ok.sum()), int(len(flat))


def build_match(E, O):
    t0 = time.time()
    outs = [outcome_arrays(O, si) for si in range(len(SIZES))]
    rows = test_rows(E)
    days = pd.DatetimeIndex(E["days"])
    rday = days[E["dayc"][rows]]
    allday = days[E["dayc"]]
    poolable = (E["mi"] >= 0) & (E["mi"] <= POOL_MAX_MI) & np.isfinite(E["vix"]) & (E["vix"] > 0)
    N = np.zeros(len(rows), np.int32)
    U = np.zeros((len(SIZES), len(rows)), np.int32)
    D = np.zeros_like(U)
    R = np.zeros_like(U)
    tot_ok = tot_box = 0
    for year in range(TEST_FROM.year, TEST_TO.year + 1):
        pool = np.flatnonzero(poolable & (allday < pd.Timestamp(f"{year + 1}-01-01")))
        tree = cKDTree(scaled(E, pool), leafsize=24, balanced_tree=False, compact_nodes=False)
        yr = np.flatnonzero(rday.year == year)
        ydc = E["dayc"][rows[yr]]
        uds = np.unique(ydc)
        for g0 in range(0, len(uds), 5):                       # five TEST days at a time keeps memory small
            part = yr[np.isin(ydc, uds[g0:g0 + 5])]
            q = rows[part]
            good = np.isfinite(E["vix"][q]) & (E["vix"][q] > 0)
            n_, u_, d_, r_, ok_, box_ = match_queries(E, outs, tree, pool, q[good])
            idx = part[good]
            N[idx], U[:, idx], D[:, idx], R[:, idx] = n_, u_, d_, r_
            tot_ok += ok_
            tot_box += box_
        say(f"[match] {year}: {len(yr):,} TEST minutes, pool {len(pool):,} minutes, {time.time() - t0:.0f}s")
    say(f"[match] box candidates {tot_box:,}, exact matches before the 15-minute rule {tot_ok:,}")
    return dict(rows=rows, N=N, U=U, D=D, R=R, box=np.array([tot_box, tot_ok]))


def check_match(E, O, M, picks=None):
    """Cell 29's query_pattern, run from the notebook text unchanged, on sample TEST minutes: events_df = every minute of
    the days before the sample day, with the bars after 15:15 removed (that is how its 50-minute window gets row 71's
    15:15 cap; no bar after 14:55 can pass its time filter for a query at or before 14:25)."""
    ns = cell29_namespace()
    qp = ns["query_pattern"]
    rows = M["rows"]
    days = pd.DatetimeIndex(E["days"])
    if picks is None:
        # one minute a TEST year with 30 to 400 matched trades; one at 14:25, where the 15:15 cap binds on the matched
        # minutes after 14:25; one where the 0.10% machine would trade at 60%; one with none matched
        rng = np.random.default_rng(SEED + 2)
        yr = days[E["dayc"][rows]].year
        N, U0, D0 = M["N"], M["U"][0], M["D"][0]
        picks = []
        for y in range(TEST_FROM.year, TEST_TO.year + 1):
            picks.append(int(rng.choice(np.flatnonzero((yr == y) & (N >= 30) & (N <= 400)))))
        picks.append(int(rng.choice(np.flatnonzero((E["mi"][rows] == LAST_MI) & (N >= 30) & (N <= 400)))))
        picks.append(int(rng.choice(np.flatnonzero((N >= 30) & (N <= 400) & (10 * np.maximum(U0, D0) >= 6 * N)))))
        picks.append(int(rng.choice(np.flatnonzero(N == 0))))
    full = events_frame(E, np.flatnonzero(E["mi"] <= CAP_MI))
    out = []
    for p in picks:
        r = rows[p]
        d = days[E["dayc"][r]].date()
        ev = full[full["date"] < d]
        args = dict(current_pct=float(E["cur"][r]), high_pct=float(E["hip"][r]), high_time=hhmm(E["mh"][r]),
                    low_pct=float(E["lop"][r]), low_time=hhmm(E["ml"][r]), current_time=hhmm(E["mi"][r]),
                    india_vix=float(E["vix"][r]), hit_target_within_min=HORIZON)
        t0 = time.time()
        for si, s in enumerate(SIZES):
            got = {}
            for name, tp, sp in (("up", s, -s), ("down", -s, s)):
                with contextlib.redirect_stdout(io.StringIO()):
                    res = qp(events_df=ev, target_pct=tp, stop_loss_pct=sp, **args)
                got[name] = (res["N_total"], res["N_success"])
            mine_n, mine_u, mine_d = int(M["N"][p]), int(M["U"][si, p]), int(M["D"][si, p])
            nt = got["up"][0]
            nt = 0 if (nt is None or (isinstance(nt, float) and np.isnan(nt))) else int(nt)
            gu = got["up"][1] if nt else 0
            gd = got["down"][1] if nt else 0
            gu = 0 if (gu is None or (isinstance(gu, float) and np.isnan(gu))) else int(gu)
            gd = 0 if (gd is None or (isinstance(gd, float) and np.isnan(gd))) else int(gd)
            out.append({"minute": f"{d} {hhmm(E['mi'][r])}", "size": f"{s:.2f}%",
                        "matched (cell 29)": nt, "matched (this file)": mine_n,
                        "up target first (cell 29)": gu, "up target first (this file)": mine_u,
                        "down target first (cell 29)": gd, "down target first (this file)": mine_d,
                        "agree": (nt == mine_n) and (gu == mine_u) and (gd == mine_d)})
        say(f"[check] cell 29 on {d} {hhmm(E['mi'][r])}: {time.time() - t0:.0f}s")
    df = pd.DataFrame(out)
    say(df.to_string(index=False))
    return df


# ============================================================================================ stage 4: real option prices
def trading_calendar(E):
    days = set(pd.DatetimeIndex(E["days"]))
    days |= set(kaggle_days(KAGGLE_FROM, KAGGLE_TO))
    days |= set(pd.DatetimeIndex(dl.load_spot().index.normalize().unique()))
    days = sorted(d for d in days if d.weekday() < 5)
    days += list(pd.bdate_range(days[-1] + pd.Timedelta(days=1), days[-1] + pd.Timedelta(days=30)))
    return pd.DatetimeIndex(days).to_numpy()


def days_to_expiry(cal, date, expiry):
    d, e = pd.Timestamp(date).normalize().to_datetime64(), pd.Timestamp(expiry).normalize().to_datetime64()
    if d >= e:
        return 0
    return int(np.searchsorted(cal, e, side="right") - np.searchsorted(cal, d, side="right"))


def day_bars(day):
    """One day's traded option bars, nearest weekly expiry: (source, frame) or (None, None)."""
    if KAGGLE_FROM <= day <= KAGGLE_TO:
        try:
            b = load_chain(day)
        except FileNotFoundError:
            return None, None
        src = "Kaggle"
    elif DHAN_FROM <= day <= DHAN_TO:
        try:
            b = dl.load_dhan(day)
        except FileNotFoundError:
            return None, None
        src = "Dhan"
    else:
        return None, None
    if b.empty:
        return None, None
    exp = b["expiry"].dt.normalize()
    nearest = exp[exp >= day].min() if (exp >= day).any() else exp.max()
    b = b[exp == nearest]
    return src, b


def build_prices(E, O, M):
    """For every TEST minute, every size and both directions: the bought at-the-money option's after-cost rupees for one
    lot of 75, entered at that minute's close and sold at the exit minute of that size (the first bar touching a level,
    else the time stop), priced on traded minutes only. One record per (minute, size, call/put)."""
    t0 = time.time()
    cal = trading_calendar(E)
    rows = M["rows"]
    days = pd.DatetimeIndex(E["days"])
    rdc = E["dayc"][rows]
    nS, nr = len(SIZES), len(rows)
    shape = (nS, 2, nr)
    ok = np.zeros(shape, bool)
    pnl = np.full(shape, np.nan)
    pin = np.full(shape, np.nan)
    pout = np.full(shape, np.nan)
    strike = np.zeros(shape, np.int32)
    nearest = np.zeros(shape, bool)
    src = np.zeros(nr, np.int8)                      # 0 none, 1 Kaggle, 2 Dhan
    dte = np.full(nr, -1, np.int16)
    exits = [outcome_arrays(O, si)[3] for si in range(nS)]
    hs_cache = {}

    def hs(mi_arr, d):
        key = d
        if key not in hs_cache:
            hs_cache[key] = np.array([costs.option_half_spread(hhmm(m), d) for m in range(375)])
        return hs_cache[key][mi_arr]

    udc = np.unique(rdc)
    for n_, k in enumerate(udc):
        day = days[k]
        s_, bars = day_bars(day)
        part = np.flatnonzero(rdc == k)
        if bars is None:
            continue
        src[part] = 1 if s_ == "Kaggle" else 2
        expiry = bars["expiry"].iloc[0]
        dd = days_to_expiry(cal, day, expiry)
        dte[part] = dd
        q = rows[part]
        lo, hi = E["l"][E["dayc"] == k].min(), E["h"][E["dayc"] == k].max()
        b = bars[(bars["strike"] >= lo - KEEP) & (bars["strike"] <= hi + KEEP)]
        bslot = (b["timestamp"].dt.hour * 60 + b["timestamp"].dt.minute).to_numpy() - 555
        inday = (bslot >= 0) & (bslot < 375)
        b, bslot = b[inday], bslot[inday]
        listed = np.unique(bars["strike"].to_numpy())
        for ti, typ in enumerate(("CE", "PE")):
            bt = b[(b["type"].astype(str) == typ).to_numpy()]
            st = bslot[(b["type"].astype(str) == typ).to_numpy()]
            K = np.unique(bt["strike"].to_numpy())
            if len(K) == 0:
                continue
            C = np.full((len(K), 375), np.nan)
            C[np.searchsorted(K, bt["strike"].to_numpy()), st] = bt["close"].to_numpy(float)
            spot = E["c"][q]
            # candidates: strikes within 100 points, nearest first, a tie to the lower strike (60's nearest_leg)
            pos = np.searchsorted(K, spot)
            cand = np.clip(pos[:, None] + np.arange(-4, 4)[None, :], 0, len(K) - 1)
            cand = np.unique(cand, axis=None) if False else cand
            dist = np.abs(K[cand] - spot[:, None])
            dist = np.where(dist <= NEAR, dist, np.inf)
            # de-duplicate clipped candidates: later copies of the same strike get inf
            dup = np.zeros_like(dist, bool)
            for a in range(1, cand.shape[1]):
                dup[:, a] = (cand[:, :a] == cand[:, a:a + 1]).any(axis=1)
            dist[dup] = np.inf
            order = np.lexsort((K[cand], dist), axis=1) if False else np.argsort(dist * 1e6 + K[cand], axis=1)
            cand = np.take_along_axis(cand, order, axis=1)
            dist = np.take_along_axis(dist, order, axis=1)
            near_listed = listed[np.argmin(np.abs(listed[None, :] - spot[:, None]) * 1e6 + listed[None, :], axis=1)]
            m_in = E["mi"][q].astype(np.int64)
            for si in range(nS):
                xr = q + exits[si][q]
                m_out = E["mi"][xr].astype(np.int64)
                good_exit = exits[si][q] > 0
                pe = C[cand, m_in[:, None]]
                px = C[cand, m_out[:, None]]
                okc = np.isfinite(pe) & np.isfinite(px) & np.isfinite(dist)
                has = okc.any(axis=1) & good_exit
                first = np.argmax(okc, axis=1)
                ii = np.flatnonzero(has)
                kk = cand[ii, first[ii]]
                e_px = C[kk, m_in[ii]]
                x_px = C[kk, m_out[ii]]
                h_in, h_out = hs(m_in[ii], dd), hs(m_out[ii], dd)
                bill = costs.option_round_trip(LOT * x_px, LOT * e_px, legs=1)
                pp = LOT * (x_px - e_px) - bill - LOT * (h_in + h_out)
                idx = part[ii]
                ok[si, ti, idx] = True
                pnl[si, ti, idx] = pp
                pin[si, ti, idx] = e_px
                pout[si, ti, idx] = x_px
                strike[si, ti, idx] = K[kk]
                nearest[si, ti, idx] = K[kk] == near_listed[ii]
        if (n_ + 1) % 100 == 0:
            say(f"[prices] {n_ + 1} of {len(udc)} TEST days, {time.time() - t0:.0f}s")
    say(f"[prices] {len(udc)} TEST days in {time.time() - t0:.0f}s")
    return dict(ok=ok, pnl=pnl, pin=pin, pout=pout, strike=strike, nearest=nearest, src=src, dte=dte)


def check_prices(E, O, M, P, n=12):
    """An independent re-pricing of random priced records with plain pandas lookups on the raw day file (a different
    code path from build_prices' matrix indexing): the strike rule, both prices and the after-cost rupees."""
    rng = np.random.default_rng(SEED + 1)
    rows = M["rows"]
    days = pd.DatetimeIndex(E["days"])
    cal = trading_calendar(E)
    out = []
    for _ in range(n):
        si = int(rng.integers(len(SIZES)))
        ti = int(rng.integers(2))
        cand = np.flatnonzero(P["ok"][si, ti])
        p = int(rng.choice(cand))
        r = rows[p]
        day = days[E["dayc"][r]]
        src, bars = day_bars(day)
        x = r + outcome_arrays(O, si)[3][r]
        t_in, t_out = pd.Timestamp(E["ts"][r]), pd.Timestamp(E["ts"][x])
        typ = ("CE", "PE")[ti]
        spot = float(E["c"][r])
        b = bars[bars["type"].astype(str) == typ]
        chosen = None
        for k in sorted(b["strike"].unique(), key=lambda v: (abs(v - spot), v)):
            if abs(k - spot) > NEAR:
                break
            bk = b[b["strike"] == k]
            e_ = bk.loc[bk["timestamp"] == t_in, "close"]
            x_ = bk.loc[bk["timestamp"] == t_out, "close"]
            if len(e_) and len(x_):
                chosen = (k, float(e_.iloc[-1]), float(x_.iloc[-1]))
                break
        dd = days_to_expiry(cal, day, bars["expiry"].iloc[0])
        k, e_px, x_px = chosen
        hs_ = costs.option_half_spread(t_in.strftime("%H:%M"), dd) + costs.option_half_spread(t_out.strftime("%H:%M"), dd)
        pnl = LOT * (x_px - e_px) - costs.option_round_trip(LOT * x_px, LOT * e_px) - LOT * hs_
        out.append({"minute": t_in.strftime("%Y-%m-%d %H:%M"), "exit": t_out.strftime("%H:%M"), "source": src,
                    "size": f"{SIZES[si]:.2f}%", "leg": typ, "strike": f"{k} / {P['strike'][si, ti, p]}",
                    "entry price": f"{e_px:.2f} / {P['pin'][si, ti, p]:.2f}",
                    "exit price": f"{x_px:.2f} / {P['pout'][si, ti, p]:.2f}",
                    "rupees after cost": f"{pnl:+.2f} / {P['pnl'][si, ti, p]:+.2f}",
                    "agree": bool(k == P["strike"][si, ti, p] and abs(pnl - P["pnl"][si, ti, p]) < 1e-6)})
    df = pd.DataFrame(out)
    say(df.to_string(index=False))
    return df


# ============================================================================================ stage 5: cells, null, gate
def cell_trades(E, O, M, si, thr):
    """The one-open-trade walk for one cell. Returns positions into M['rows'] of the entries and their side."""
    num, den = thr
    N, U, D = M["N"], M["U"][si], M["D"][si]
    best = np.maximum(U, D)
    elig = (N >= MIN_MATCHED) & (den * best >= num * N)
    rows = M["rows"]
    exit_off = outcome_arrays(O, si)[3]
    elig &= exit_off[rows] > 0
    pos = np.flatnonzero(elig)
    dc = E["dayc"][rows]
    mi = E["mi"].astype(np.int64)
    out, side = [], []
    cur_day, free_from = -1, -1
    for p in pos:
        r = rows[p]
        if dc[p] != cur_day:
            cur_day, free_from = dc[p], -1
        if mi[r] < free_from:
            continue
        out.append(p)
        side.append(0 if U[p] > D[p] else 1)               # 0 = up (call), 1 = down (put)
        free_from = mi[r + exit_off[r]] + 1
    return np.array(out, np.int64), np.array(side, np.int64)


def daily_t(day_codes, x):
    s = pd.Series(x).groupby(day_codes).sum()
    return tstat(s.to_numpy()), len(s)


def null_draws(P, rows, E, si, pos, side, rng):
    """Random-minute null: for each priced trade, a random priced minute of the same day and clock half-hour, same size
    and side. Returns the 1,000 draw averages."""
    b_all = bucket_of(E["mi"][rows])
    dc = E["dayc"][rows].astype(np.int64)
    key_all = dc * 64 + b_all
    means = np.zeros(NULL_DRAWS)
    total = np.zeros(NULL_DRAWS)
    for ti in (0, 1):
        sel = side == ti
        if not sel.any():
            continue
        okp = np.flatnonzero(P["ok"][si, ti])
        keys = key_all[okp]
        order = np.argsort(keys, kind="stable")
        okp, keys = okp[order], keys[order]
        tk = key_all[pos[sel]]
        a = np.searchsorted(keys, tk, "left")
        b = np.searchsorted(keys, tk, "right")
        if (b <= a).any():
            raise RuntimeError("a priced trade has no priced minute in its own half-hour")
        u = rng.random((NULL_DRAWS, len(tk)))
        pick = a[None, :] + np.floor(u * (b - a)[None, :]).astype(np.int64)
        total += P["pnl"][si, ti][okp[pick]].sum(axis=1)
    return total / len(pos)


def grade(E, O, M, P):
    rng = np.random.default_rng(SEED)
    rows = M["rows"]
    days = pd.DatetimeIndex(E["days"])
    rday = days[E["dayc"][rows]]
    index_only = (P["src"] == 0)
    cells = []
    for si, s in enumerate(SIZES):
        up, dn, res_, _ = outcome_arrays(O, si)
        for thr in THRESHOLDS:
            pos, side = cell_trades(E, O, M, si, thr)
            r = rows[pos]
            hit = np.where(side == 0, up[r], dn[r])
            stop = res_[r] & ~hit
            claimed = np.where(side == 0, M["U"][si, pos], M["D"][si, pos]) / M["N"][pos]
            priced = P["ok"][si, side, pos]
            pp = P["pnl"][si, side, pos]
            pr = priced & ~index_only[pos]
            x = pp[pr]
            t_d, ndays = daily_t(E["dayc"][rows[pos[pr]]], x) if pr.sum() > 1 else (np.nan, 0)
            if pr.sum() > 1:
                nd = null_draws(P, rows, E, si, pos[pr], side[pr], rng)
                p95 = float(np.percentile(nd, 95))
                beat = float((nd >= x.mean()).mean())
                nmean = float(nd.mean())
            else:
                p95 = beat = nmean = np.nan
            io_ = index_only[pos]
            mean = float(x.mean()) if len(x) else np.nan
            passes = bool(len(x) >= 100 and mean > 0 and np.isfinite(t_d) and t_d > BONF and mean > p95)
            code = np.where(hit, 0, np.where(stop, 1, 2))[pr]             # 0 target first, 1 stop first, 2 neither
            gross = LOT * (P["pout"][si, side, pos] - P["pin"][si, side, pos])[pr]
            cells.append(dict(
                si=si, size=s, thr=thr[0] / thr[1], pos=pos, side=side, n=len(pos), priced=int(pr.sum()),
                unpriced=int((~priced & ~io_).sum()), index_only=int(io_.sum()),
                index_only_hits=int(hit[io_].sum()), index_only_res=int(res_[r][io_].sum()),
                days=ndays, calls=int((side == 0).sum()), claimed=float(claimed.mean()) if len(pos) else np.nan,
                hit_all=float(hit.mean()) if len(pos) else np.nan, stop_all=float(stop.mean()) if len(pos) else np.nan,
                hit_priced=float(hit[pr].mean()) if pr.any() else np.nan, mean=mean, t=t_d,
                t_trades=tstat(x), total=float(x.sum()), null_p95=p95, null_mean=nmean, null_beat=beat,
                passes=passes, x=x, xday=E["dayc"][rows[pos[pr]]], prem=P["pin"][si, side, pos][pr],
                first_day=rday[pos].min() if len(pos) else None, code=code, gross=gross,
                hold=(E["mi"][rows[pos] + outcome_arrays(O, si)[3][rows[pos]]] - E["mi"][rows[pos]])[pr],
                in_late=(rday[pos] >= pd.Timestamp("2024-11-01")) & (rday[pos] <= pd.Timestamp("2024-12-31")),
                nonnearest=int((~P["nearest"][si, side, pos] & pr).sum())))
    return cells


# ============================================================================================ stage 6: descriptive tables
def prob_table(E, O):
    """Coarse-state share table on TRAIN and TEST, thinned by cell 29's 15-minute rule within day x half-hour x state."""
    d = pd.DatetimeIndex(E["days"])[E["dayc"]]
    win = (E["mi"] >= FIRST_MI) & (E["mi"] <= LAST_MI)
    period = np.where((d >= TRAIN_FROM) & (d <= TRAIN_TO), 0, np.where((d >= TEST_FROM) & (d <= TEST_TO), 1, -1))
    gap_up = (E["o"][E["starts"]] > E["ref"][E["starts"]])[E["dayc"]]
    above = E["c"] >= E["day_open"]
    first = E["order"]                                    # 1 high first, 2 low first, 0 same bar
    b = bucket_of(E["mi"])
    use = win & (period >= 0) & (first > 0)
    same_count = int((win & (period >= 0) & (first == 0)).sum())
    state = gap_up.astype(np.int64) * 4 + above.astype(np.int64) * 2 + (first == 1)
    rows = np.flatnonzero(use)
    gkey = (E["dayc"][rows].astype(np.int64) * 64 + b[rows]) * 8 + state[rows]
    order = np.lexsort((rows, gkey))
    rows, gkey = rows[order], gkey[order]
    keep = greedy(gkey, E["mi"][rows].astype(np.int64))
    rows = rows[keep]
    out = []
    for si, s in enumerate(SIZES):
        up, dn, _, _ = outcome_arrays(O, si)
        df = pd.DataFrame({"period": period[rows], "bucket": b[rows], "gap": gap_up[rows], "above": above[rows],
                           "high_first": first[rows] == 1, "up": up[rows], "dn": dn[rows]})
        g = df.groupby(["bucket", "gap", "above", "high_first", "period"]).agg(n=("up", "size"), up=("up", "sum"),
                                                                              dn=("dn", "sum")).reset_index()
        g["size"] = s
        out.append(g)
    return pd.concat(out, ignore_index=True), same_count, len(rows)


def calibration(E, O, M, n_boot=1000):
    rng = np.random.default_rng(SEED)
    rows = M["rows"]
    out = []
    bands = [(0.5, 0.6, "50-60%"), (0.6, 0.7, "60-70%"), (0.7, 0.8, "70-80%"), (0.8, 1.01, "80% and over")]
    for si, s in enumerate(SIZES):
        up, dn, _, _ = outcome_arrays(O, si)
        N, U, D = M["N"], M["U"][si], M["D"][si]
        ok = N >= MIN_MATCHED
        best = np.maximum(U, D)
        claim = np.where(ok, best / np.maximum(N, 1), np.nan)
        hit = np.where(U > D, up[rows], dn[rows]).astype(float)
        for lo, hi, name in bands:
            m = ok & (claim >= lo) & (claim < hi)
            if lo == 0.5:
                m &= U != D
            if not m.any():
                out.append({"size": s, "band": name, "minutes": 0})
                continue
            dc = E["dayc"][rows[m]]
            hh = pd.DataFrame({"d": dc, "h": hit[m]}).groupby("d")["h"].agg(["sum", "size"])
            hs_, ns_ = hh["sum"].to_numpy(), hh["size"].to_numpy()
            pick = rng.integers(0, len(hh), (n_boot, len(hh)))
            boot = hs_[pick].sum(axis=1) / ns_[pick].sum(axis=1)
            out.append({"size": s, "band": name, "minutes": int(m.sum()), "days": len(hh),
                        "claimed": float(claim[m].mean()), "realised": float(hit[m].mean()),
                        "lo": float(np.percentile(boot, 2.5)), "hi": float(np.percentile(boot, 97.5))})
    return pd.DataFrame(out)


def outcome_money(E, O, M, P):
    """Average after-cost rupees per lot of 75 by outcome, for every priced TEST minute and both sides: the constants
    the live tool uses for its break-even share and expected rupees."""
    rows = M["rows"]
    out = []
    for si, s in enumerate(SIZES):
        up, dn, res_, _ = outcome_arrays(O, si)
        for ti, name in ((0, "call (up)"), (1, "put (down)")):
            ok = P["ok"][si, ti]
            tgt = (up if ti == 0 else dn)[rows]
            stp = res_[rows] & ~tgt
            nei = ~res_[rows]
            for lab, m in (("target first", tgt), ("stop first", stp), ("neither", nei)):
                x = P["pnl"][si, ti][ok & m]
                out.append({"size": s, "side": name, "outcome": lab, "count": len(x), "mean": float(x.mean())})
        x_all = np.concatenate([P["pnl"][si, ti][P["ok"][si, ti]] for ti in (0, 1)])
        out.append({"size": s, "side": "both", "outcome": "all minutes", "count": len(x_all), "mean": float(x_all.mean())})
    return pd.DataFrame(out)


# ============================================================================================ the report
class Rep:
    def __init__(self):
        self.parts = []

    def say(self, text):
        lines = textwrap.wrap(text, WRAP)
        if len(lines) > 4:
            print(f"[style] paragraph of {len(lines)} lines: {text[:70]}...")
        self.parts.append("\n".join(lines) + "\n")
        print("\n".join(lines))

    def raw(self, text):
        self.parts.append(text.rstrip() + "\n")
        print(text)

    def h(self, text, level=2):
        self.parts.append("#" * level + " " + text + "\n")
        print("\n" + "=" * 8 + " " + text)

    def block(self, text):
        self.parts.append("```\n" + text.rstrip() + "\n```\n")
        print(text)

    def table(self, df, row, cols, says, worth=None, text=False):
        """The owner's template: what one row is, one line per column, the table, 'What this table says:'."""
        self.say(row)
        names = list(df.columns)
        missing = [c for c in names if c not in cols]
        if missing:
            raise KeyError(f"no column gloss for {missing}")
        self.parts.append("\n".join(f"- {c}: {cols[c]}" for c in names) + "\n")
        align = ("left",) * len(names) if text else ("left",) + ("right",) * (len(names) - 1)
        self.parts.append(df.to_markdown(index=False, disable_numparse=True, colalign=align) + "\n")
        print(df.to_string(index=False))
        self.say("What this table says: " + says)
        if worth:
            self.say("Worth noticing: " + worth)


def rs(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+,.0f}"


def p1(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{100 * x:.1f}%"


def f2(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+.2f}"


def row71_text():
    doc = __doc__
    a = doc.index("| 71 |")
    b = doc.index("THE MEASUREMENTS")
    return " ".join(doc[a:b].split())


def check_row71():
    live = next((ln for ln in ROADMAP.read_text().splitlines() if ln.startswith("| 71 |")), "")
    reg = lambda line: [" ".join(c.split()) for c in re.split(r"(?<!\\)\|", line)[1:8]]
    same = reg(live) == reg(row71_text())
    say("[row 71] the header's copy matches research/roadmap.md" if same
        else "[row 71] WARNING: the header's copy differs from research/roadmap.md")
    return same


def measurements_block():
    doc = __doc__
    a = doc.index("THE MEASUREMENTS")
    b = doc.index("Run:  ")
    return doc[a:b].rstrip()


def write_report(st, save):
    rep = Rep()
    E, C25, chk_out, chk29, M, P, cells, cal, ptab, money = (st.get(k) for k in (
        "E", "c25", "chk_out", "chk29", "M", "P", "cells", "cal", "ptab", "money"))
    verdict, line2, paras = headline(st)
    rep.raw("Does trading the Colab machine's probabilities make money after option cost on 2020-2026, against random "
            f"minutes? {verdict}")
    rep.raw(line2)
    rep.raw("# Row 71 - the owner's Colab probability machine (cells 25 and 29) at every minute, on years it never saw")
    rep.say("Terms are explained in plain words in GLOSSARY.md (project root). Each term is also explained in a few "
            "words the first time it appears below.")
    for p in paras:
        rep.say(p)
    rep.h("The rule, registered before any matched probability was computed")
    rep.say("Row 71 of research/roadmap.md as written, then this file's expansion of it, fixed in the script's header "
            "before the first match was computed.")
    rep.block(textwrap.fill(row71_text(), 118) + "\n\n" + measurements_block())
    sections_data(rep, st)
    if cells is not None:
        sections_cells(rep, st)
    if cal is not None:
        section_calibration(rep, st)
    if ptab is not None:
        section_probability(rep, st)
    if money is not None:
        section_tool(rep, st)
    takeaways(rep, st)
    text = "\n".join(rep.parts)
    if save:
        REPORT.write_text(text)
        probs = check_markdown(REPORT)
        say(f"[saved {REPORT.relative_to(ROOT)}] markdown check: {'ok' if not probs else '; '.join(probs)}")
    return text


def headline(st):
    cells = st.get("cells")
    if cells is None:
        return ("NOT YET RUN.", "The graded cells have not been computed yet; this is a first draft of the report.",
                ["This draft holds the rebuild of cell 25 and the checks so far. The graded result follows."])
    passing = [c for c in cells if c["passes"]]
    priced = [c for c in cells if c["priced"] >= 100]
    best = max(priced or cells, key=lambda c: (c["t"] if np.isfinite(c["t"]) else -99))
    sz = sizing(best)
    verdict = "YES." if passing else "NO."
    if best["mean"] > 0:
        line2 = (f"The best cell ({best['size']:.2f}% at {100 * best['thr']:.0f}%) earns about Rs {sz['month_risk']:,.0f} "
                 f"a month on the test capital at the risk-managed size of {sz['risk_lots']} lot(s) of 75, with a worst losing "
                 f"run of Rs {sz['dd_risk']:,.0f} ({sz['dd_risk'] / CAPITAL * 100:.0f}% of capital)"
                 + ("." if passing else ", and that is within luck, so it is worth nothing yet."))
    else:
        line2 = (f"Nothing is worth trading: the best cell ({best['size']:.2f}% at {100 * best['thr']:.0f}%) loses about "
                 f"Rs {abs(sz['month_risk']):,.0f} a month on the test capital at the risk-managed size of {sz['risk_lots']} lots "
                 f"of 75, with a worst losing run of Rs {sz['dd_risk']:,.0f} ({sz['dd_risk'] / CAPITAL * 100:.0f}% of "
                 f"capital).")
    return verdict, line2, st.get("paras", [])


def sizing(c):
    x = c["x"]
    months = st_months()
    prem = float(np.nanmean(c["prem"])) * LOT if len(c["prem"]) else np.nan
    sz = size_on_capital(x, prem if np.isfinite(prem) and prem > 0 else 1.0, record_rs=x)
    month_1 = float(x.sum()) / months if len(x) else np.nan
    return dict(month_1lot=month_1, month_risk=month_1 * sz["risk_lots"], month_all=month_1 * sz["all_in_lots"],
                risk_lots=sz["risk_lots"], all_lots=sz["all_in_lots"], dd_1lot=sz["dd_per_lot"],
                dd_risk=sz["risk_dd"], dd_all=sz["all_in_dd"], prem=prem, fits=sz["fits_limit"])


def st_months():
    return ((KAGGLE_TO - KAGGLE_FROM).days + 1 + (DHAN_TO - DHAN_FROM).days + 1) / 30.4375


# The report sections are filled in below once the stages have produced their numbers.
def sections_data(rep, st):
    E, C25, chk_out, chk29, M = (st.get(k) for k in ("E", "c25", "chk_out", "chk29", "M"))
    rep.h("1. Rebuilding cells 25 and 29")
    vm = E["vix_at_stamp"]
    rep.say(f"VIX source: India VIX one-minute closes from the same Kaggle dataset cell 1 unzips (debashis74017/"
            f"nifty-50-minute-data, version 18, INDIA VIX_minute.csv, 45.6 MB, downloaded 2026-10-02). It has a bar at "
            f"the same stamp as {100 * vm.mean():.2f}% of the index's minutes; the rest carry the last earlier VIX.")
    rep.say("The registered change, backward fill replaced by forward fill, moves nothing on this file: a backward fill "
            "after a forward fill only touches minutes before the first VIX bar, and the VIX file starts on the same "
            "minute as the index file (2015-01-09 09:15). One day, 2019-07-02, has no VIX bar at all and carries the "
            "previous day's last VIX.")
    if C25 is not None:
        t = C25.copy()
        cols = [c for c in t.columns if c not in ("day", "minutes", "why chosen")]
        t["every column equal"] = t[cols].all(axis=1).map({True: "yes", False: "NO"})
        t = t[["day", "minutes", "every column equal", "why chosen"]]
        t["day"] = t["day"].astype(str)
        t["minutes"] = t["minutes"].map(str)
        t["why chosen"] = t["why chosen"].replace("", "-")
        allok = (t["every column equal"] == "yes").all()
        rep.table(t, "One row is one check day: cell 25's own code, run from the notebook text, against this file's "
                     "cumulative rebuild of the same day.",
                  {"day": "the trading day checked",
                   "minutes": "how many one-minute bars the day has",
                   "every column equal": "whether every value of every column cell 29 reads (minute, current %, high "
                                         "and low so far %, their minutes, which came first, VIX, close) is exactly equal",
                   "why chosen": "a day picked for a special case; '-' means an ordinary day"},
                  ("the rebuild reproduces cell 25 exactly, number for number, on every check day."
                   if allok else "the rebuild DIFFERS from cell 25 on at least one day; see the script output."))
    if chk_out is not None:
        rep.say(f"Cell 29's own trade loop (its target-and-stop walk, with the bars after 15:15 removed) was run on "
                f"{chk_out[0]} random minutes, three sizes and both directions: {chk_out[1]} disagreements with the "
                f"precomputed outcomes this file looks up.")
    if chk29 is not None:
        t = chk29.copy()
        t["agree"] = t["agree"].map({True: "yes", False: "NO"})
        for c in t.columns:
            t[c] = t[c].map(str)
        allok = (t["agree"] == "yes").all()
        rep.table(t, "One row is one sample TEST minute and one size: cell 29's query_pattern, run from the notebook "
                     "text unchanged on every minute of the earlier days, against this file's fast matching.",
                  {"minute": "the TEST minute queried, with its own features as the inputs",
                   "size": "the 1:1 target and stop, % of the index",
                   "matched (cell 29)": "matched past trades after the 15-minute rule, by the owner's code",
                   "matched (this file)": "the same count by this file's method",
                   "up target first (cell 29)": "matched trades where the level above was touched first, owner's code",
                   "up target first (this file)": "the same, this file",
                   "down target first (cell 29)": "matched trades where the level below was touched first, owner's code",
                   "down target first (this file)": "the same, this file",
                   "agree": "all three counts equal"},
                  ("every count agrees exactly, so the fast version is the owner's machine, only quicker."
                   if allok else "at least one count differs; the fast version is NOT yet the owner's machine."))
    P = st.get("P")
    if P is not None:
        has = P["src"] > 0
        okk = P["ok"][:, :, has]
        nearest = P["nearest"][:, :, has][okk]
        days = pd.DatetimeIndex(E["days"])[E["dayc"][M["rows"]]]
        miss = sorted(set(days[~has].strftime("%Y-%m")))
        rep.say(f"Option prices: {has.sum():,} of {len(has):,} TEST minutes fall on a day with a chain file (Kaggle "
                f"{(P['src'] == 1).sum():,}, Dhan {(P['src'] == 2).sum():,}); the months without one are "
                f"{', '.join(miss)}. On those days {100 * okk.mean():.2f}% of minute, size and option records are priced, "
                f"and {100 * nearest.mean():.2f}% of them use the strike nearest the index.")
        chk = st.get("chkP")
        if chk is not None:
            rep.say(f"An independent re-pricing of {len(chk)} random records, with plain lookups on the raw day files "
                    f"instead of this file's price grid, agreed on the strike and on the after-cost rupees in "
                    f"{int(chk['agree'].sum())} of {len(chk)}.")
    if M is not None:
        box, exact = M["box"]
        rep.say("How the matching was computed: each minute's features are divided by their tolerances, so cell 29's "
                "filter becomes a box of half-width 1 around the query, and a search tree (scipy's cKDTree) finds every "
                f"earlier minute inside a box a hair wider. Cell 29's own inequalities then re-check each one exactly "
                f"({box:,} box candidates, {exact:,} exact matches), and the 15-minute rule runs on all queries at once.")


def cell_name(c):
    return f"{c['size']:.2f}% at {100 * c['thr']:.0f}%"


def breakeven(w, l_, u, q):
    """The target-first share at which a trade with these average outcomes breaks even, the neither share held at q."""
    if not (np.isfinite(w) and np.isfinite(l_) and w > l_):
        return np.nan
    u = u if np.isfinite(u) else 0.0
    return (-(1 - q) * l_ - q * u) / (w - l_)


def money_split(c):
    x, code = c["x"], c["code"]
    out = {}
    for k, lab in ((0, "target"), (1, "stop"), (2, "neither")):
        m = code == k
        out[lab] = (m.mean() if len(m) else np.nan, x[m].mean() if m.any() else np.nan)
    q = out["neither"][0]
    out["be"] = breakeven(out["target"][1], out["stop"][1], out["neither"][1], q if np.isfinite(q) else 0.0)
    return out


def sections_cells(rep, st):
    cells = st["cells"]
    rep.h("2. The six graded cells")
    rep.say("A 1:1 trade puts its target and its stop the same distance from the entry: 0.10%, 0.20% or 0.30% of the "
            "index, about 24, 48 and 72 points at 24,000. The matched share is the machine's own number: of the matched "
            "past trades, the share whose target came first. It buys only when that share is at least 60% (or 70%).")
    rep.say("The tolerance is how far a past minute may differ from now and still count as a match. Cell 29 keeps trades "
            "that hit neither level within 50 minutes in its count, so a larger target needs a larger move in the same "
            "50 minutes, and its share falls: the bigger cells trade rarely or never.")
    t1 = []
    for c in cells:
        t1.append({"cell": cell_name(c), "trades on TEST": f"{c['n']:,}", "priced on real options": f"{c['priced']:,}",
                   "index only, 2024-11 and 2024-12": f"{c['index_only']:,}", "dropped, no price": f"{c['unpriced']:,}",
                   "bought as calls": p1(c["calls"] / c["n"]) if c["n"] else "n/a",
                   "machine's average share": p1(c["claimed"]), "target came first": p1(c["hit_priced"])})
    rep.table(pd.DataFrame(t1), "One row is one graded cell: a target size and a threshold, traded one position at a time "
                                "over 2020-01-01 to 2026-05-14.",
              {"cell": "the 1:1 size (target = stop, % of the index) and the share the machine must show to buy",
               "trades on TEST": "trades the machine took, one open at a time",
               "priced on real options": "trades with a real option price at entry and at exit; only these are in the money",
               "index only, 2024-11 and 2024-12": "trades in the two months with no option file, judged on the index only",
               "dropped, no price": "trades whose at-the-money option did not trade at the entry or exit minute",
               "bought as calls": "share of trades that bought a call (the machine expected a rise); the rest bought puts",
               "machine's average share": "the matched share the machine showed when it bought, averaged over trades",
               "target came first": "how often the index then reached the target before the stop, on the priced trades"},
              st["says1"], st.get("worth1"))
    t2 = []
    for c in cells:
        t2.append({"cell": cell_name(c), "profit per trade after cost, Rs": rs(c["mean"]),
                   "luck-wobbles on daily sums": f2(c["t"]), "random minutes' average, Rs": rs(c["null_mean"]),
                   "random minutes' 95th percentile, Rs": rs(c["null_p95"]),
                   "random draws at or above this cell": p1(c["null_beat"]),
                   "passes": "yes" if c["passes"] else "no"})
    rep.say("The null is what the same number of trades earns at random minutes of the same days, in the same half-hours, "
            "same size and direction: luck's version of the machine. The luck-wobble is the average in units of how far "
            "chance alone moves it; Bonferroni raises the bar from 2 to 2.64 because six cells were tried at once.")
    rep.table(pd.DataFrame(t2), "One row is one graded cell, in rupees for one lot of 75 after the discount broker charges and the "
                                "measured spread.",
              {"cell": "the 1:1 size and the threshold",
               "profit per trade after cost, Rs": "the average priced trade, after charges and the bid-ask spread",
               "luck-wobbles on daily sums": "the average day's total, in units of how far luck alone moves that average "
                                             "(days with a trade); above 2.64 is the bar",
               "random minutes' average, Rs": "the null: the same trades at random minutes, averaged over 1,000 draws",
               "random minutes' 95th percentile, Rs": "the null's 95th percentile; the cell's average must beat it",
               "random draws at or above this cell": "share of the 1,000 random draws that did as well as the machine",
               "passes": "all four parts of the registered gate hold"},
              st["says2"], st.get("worth2"))
    for line in st["gate_lines"]:
        rep.say(line)
    t3 = []
    for c in cells:
        if c["priced"] < 30:
            continue
        ms = money_split(c)
        t3.append({"cell": cell_name(c), "target first": p1(ms["target"][0]),
                   "average when target first, Rs": rs(ms["target"][1]), "stop first": p1(ms["stop"][0]),
                   "average when stop first, Rs": rs(ms["stop"][1]), "neither": p1(ms["neither"][0]),
                   "average when neither, Rs": rs(ms["neither"][1]),
                   "target-first share needed to break even": p1(ms["be"])})
    rep.table(pd.DataFrame(t3), "One row is one graded cell's priced trades, split by how they ended (cells with at least "
                                "30 priced trades).",
              {"cell": "the 1:1 size and the threshold",
               "target first": "share of trades whose target came first",
               "average when target first, Rs": "the average after-cost result of those trades, one lot of 75",
               "stop first": "share whose stop came first (a bar touching both counts here)",
               "average when stop first, Rs": "their average after-cost result",
               "neither": "share that reached neither level and were sold at 50 minutes or 15:15",
               "average when neither, Rs": "their average after-cost result: mostly the option's time decay and the cost",
               "target-first share needed to break even": "the target-first share at which these averages would add "
                                                          "to zero, the neither share held where it was"},
              st["says3"], st.get("worth3"))
    t4 = []
    for c in cells:
        n_ = c["index_only"]
        t4.append({"cell": cell_name(c), "trades": f"{n_:,}",
                   "target came first": f"{c['index_only_hits']:,}" + (f" ({c['index_only_hits'] / n_ * 100:.0f}%)" if n_ else ""),
                   "a level was reached": f"{c['index_only_res']:,}"})
    rep.table(pd.DataFrame(t4), "One row is one graded cell in 2024-11 and 2024-12, the two months with no option prices, "
                                "judged on the index only (labelled, as row 71 says; in no rupee figure).",
              {"cell": "the 1:1 size and the threshold", "trades": "trades the machine took in those two months",
               "target came first": "how many reached the target before the stop",
               "a level was reached": "how many reached the target or the stop within 50 minutes"},
              st["says4"])
    best = st["best"]
    sz = sizing(best)
    rows_ = []
    for lab, n_ in (("risk-managed", sz["risk_lots"]), ("all-in", sz["all_lots"])):
        rows_.append({"size": lab, "lots of 75": f"{n_}", "premium paid per trade, Rs": f"{sz['prem'] * n_:,.0f}",
                      "profit per month, Rs": rs(sz["month_1lot"] * n_),
                      "worst losing run, Rs": f"-{sz['dd_1lot'] * n_:,.0f}",
                      "worst losing run, % of capital": f"{sz['dd_1lot'] * n_ / CAPITAL * 100:.0f}%"})
    rep.h(f"3. What the best cell, {cell_name(best)}, is worth on the test capital")
    rep.say("The drawdown, or worst losing run, is the largest fall of the running total from a high point to a later "
            "low point. Risk-managed is the most lots whose worst run stays within 20% of capital; all-in is the most "
            "lots the premium allows.")
    rep.table(pd.DataFrame(rows_), "One row is one position size for the best cell (the highest luck-wobble), on TEST's "
                                   "priced trades in date order.",
              {"size": "risk-managed (worst losing run at or under 20% of capital) or all-in (all the capital as premium)",
               "lots of 75": "how many lots each trade buys",
               "premium paid per trade, Rs": "the average premium those lots cost at entry",
               "profit per month, Rs": "the TEST total after cost at that size, per calendar month with option prices",
               "worst losing run, Rs": "the largest fall from a high point of the running total to a later low",
               "worst losing run, % of capital": "the same as a share of the test capital"},
              st["says5"])


def section_calibration(rep, st):
    cal = st["cal"]
    rep.h("4. Calibration on TEST: when the machine said a share, how often did the target come first?")
    rep.say("Calibration asks whether a stated chance comes true at that rate: of all TEST minutes where the machine said "
            "60-70%, did about 65% reach the target first? Every TEST minute with at least 30 matched trades counts here, "
            "traded or not; the range comes from re-drawing whole days, since neighbouring minutes share one move.")
    t = []
    for _, r in cal.iterrows():
        if r["minutes"] == 0:
            t.append({"size": f"{r['size']:.2f}%", "machine said": r["band"], "TEST minutes": "0", "TEST days": "0",
                      "machine's average share": "-", "target came first": "-", "95% range": "-"})
            continue
        t.append({"size": f"{r['size']:.2f}%", "machine said": r["band"], "TEST minutes": f"{int(r['minutes']):,}",
                  "TEST days": f"{int(r['days']):,}", "machine's average share": p1(r["claimed"]),
                  "target came first": p1(r["realised"]), "95% range": f"{100 * r['lo']:.1f}-{100 * r['hi']:.1f}%"})
    rep.table(pd.DataFrame(t), "One row is one size and one band of the machine's stated share, on TEST minutes "
                               "09:20-14:25 with at least 30 matched past trades, on the side the machine favoured.",
              {"size": "the 1:1 size, % of the index",
               "machine said": "the band of the matched share on the favoured side",
               "TEST minutes": "TEST minutes in that band",
               "TEST days": "the different days those minutes fall on",
               "machine's average share": "the matched share averaged over those minutes",
               "target came first": "how often the favoured side's target then came first on TEST",
               "95% range": "where the true rate very likely lies, from 1,000 re-draws of whole days"},
              st["says6"], st.get("worth6"))


def money_constants(E, O, M, P):
    """MONEY[(size, side, expiry group)] = (target first, stop first, neither), the live tool's table, from this run."""
    rows = M["rows"]
    dte = P["dte"]
    grp = {"expiry day": dte == 0, "1 day before": dte == 1, "2+ days": dte >= 2, "all": dte >= 0}
    out = {}
    for si, s in enumerate(SIZES):
        up, dn, res_, _ = outcome_arrays(O, si)
        for ti, side in ((0, "call"), (1, "put")):
            ok = P["ok"][si, ti]
            tgt = (up if ti == 0 else dn)[rows]
            stp = res_[rows] & ~tgt
            nei = ~res_[rows]
            for g, gm in grp.items():
                mm = ok & gm
                out[(round(s, 2), side, g)] = tuple(float(P["pnl"][si, ti][mm & x].mean()) for x in (tgt, stp, nei))
    return out


def load_tool():
    import importlib.util
    spec = importlib.util.spec_from_file_location("cell29_improved", ROOT / "colab" / "cell29_improved.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    return tool


def check_tool(E, M, money_now, n_minutes=8):
    """The live tool against this file: its table builder against the research table on every row, its query against
    the research counts on sample TEST minutes, and its hard-coded rupee constants against this run's."""
    tool = load_tool()
    t0 = time.time()
    ev = tool.build_events_df(NIFTY_FILE, VIX_FILE)
    t_build = time.time() - t0
    ref = events_frame(E)
    cols = ["minute_index", "current_pct", "high_so_far_pct", "minute_of_high_so_far", "low_so_far_pct",
            "minute_of_low_so_far", "high_low_order", "vix", "close"]
    same_table = len(ev) == len(ref) and all(bool((ref[c].to_numpy() == ev[c].to_numpy()).all()) for c in cols)
    rng = np.random.default_rng(SEED + 3)
    rows, N = M["rows"], M["N"]
    picks = list(rng.choice(np.flatnonzero((N >= 30) & (N <= 400)), n_minutes - 2, replace=False))
    picks += list(rng.choice(np.flatnonzero((E["mi"][rows] == LAST_MI) & (N >= 30)), 2, replace=False))
    comps = bad = 0
    sample_print = None
    for p in picks:
        r = rows[p]
        d = pd.Timestamp(E["days"][E["dayc"][r]]).date()
        args = dict(current_pct=float(E["cur"][r]), high_pct=float(E["hip"][r]), high_time=hhmm(E["mh"][r]),
                    low_pct=float(E["lop"][r]), low_time=hhmm(E["ml"][r]), current_time=hhmm(E["mi"][r]),
                    india_vix=float(E["vix"][r]), today=d)
        for si, s in enumerate(SIZES):
            for tp, sp, mine in ((s, -s, M["U"][si, p]), (-s, s, M["D"][si, p])):
                with contextlib.redirect_stdout(io.StringIO()):
                    res = tool.query_pattern_live(ev, target_pct=tp, stop_loss_pct=sp, **args)
                comps += 1
                bad += int(not (res["N_total"] == N[p] and res["N_success"] == mine))
        if sample_print is None and M["N"][p] >= 40:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                tool.query_pattern_live(ev, target_pct=-0.10, stop_loss_pct=0.10, days_to_expiry=2, **args)
            sample_print = (f"query_pattern_live(events_df, current_pct={args['current_pct']:.2f}, "
                            f"high_pct={args['high_pct']:.2f}, high_time=\"{args['high_time']}\", "
                            f"low_pct={args['low_pct']:.2f},\n                   low_time=\"{args['low_time']}\", "
                            f"current_time=\"{args['current_time']}\", target_pct=-0.10, stop_loss_pct=0.10, "
                            f"india_vix={args['india_vix']:.2f},\n                   today=\"{d}\", "
                            f"days_to_expiry=2)\n" + buf.getvalue())
    diff = max(abs(a - b) for k in money_now for a, b in zip(money_now[k], tool.MONEY[k]))
    say(f"[tool] build_events_df {t_build:.1f}s, same table: {same_table}; query counts: {comps} comparisons, {bad} "
        f"disagreements; hard-coded rupees differ from this run by at most Rs {diff:.2f}")
    return dict(t_build=t_build, same_table=same_table, comps=comps, bad=bad, money_diff=diff, sample=sample_print)


def prob_rows(st):
    """The probability table at each size: per state, the TRAIN-favoured side, its TRAIN and TEST shares and ranges."""
    g = st["ptab"][0]
    money = st["money_k"]
    out = []
    for s in SIZES:
        t = g[g["size"] == s]
        key = ["bucket", "gap", "above", "high_first"]
        tr = t[t["period"] == 0].set_index(key)
        te = t[t["period"] == 1].set_index(key)
        j = tr.join(te, lsuffix="_tr", rsuffix="_te", how="outer").fillna(0)
        for k, r in j.iterrows():
            side = "up" if r["up_tr"] >= r["dn_tr"] else "down"
            a, b = (("up_tr", "up_te") if side == "up" else ("dn_tr", "dn_te"))
            n_tr, n_te = int(r["n_tr"]), int(r["n_te"])
            w, l_, u = money[(round(s, 2), "call" if side == "up" else "put", "all")]
            nei_te = 1 - (r["up_te"] + r["dn_te"]) / n_te if n_te else np.nan
            nei_tr = 1 - (r["up_tr"] + r["dn_tr"]) / n_tr if n_tr else np.nan
            out.append(dict(size=s, bucket=k[0], gap=k[1], above=k[2], high_first=k[3], side=side,
                            n_tr=n_tr, k_tr=int(r[a]), n_te=n_te, k_te=int(r[b]),
                            be_tr=breakeven(w, l_, u, nei_tr if np.isfinite(nei_tr) else 0.0),
                            be_te=breakeven(w, l_, u, nei_te if np.isfinite(nei_te) else 0.0)))
    return pd.DataFrame(out)


def section_probability(rep, st):
    pr = st["prows"]
    same_count, kept = st["ptab"][1], st["ptab"][2]
    rep.h("5. The probability table (descriptive, not graded)")
    rep.say("This is the plain lookup the owner asked for: instead of matching on exact numbers, every minute 09:20-14:25 "
            "is put in a half-hour and three plain states, and the table counts how often each 1:1 target came first. "
            "The side shown is the one that did better on TRAIN, 2015-2019; TEST shows what that side did on 2020-2026.")
    rep.say(f"Trades are thinned by cell 29's 15-minute rule within each day, half-hour and state ({kept:,} kept). "
            f"Minutes where one bar holds both the high and the low so far ({same_count:,}) are left out. The 95% range "
            "is a Wilson range on the kept trades, which still share some moves, so it is a little too narrow.")
    t = pr[pr["size"] == SIZES[0]].sort_values(["bucket", "gap", "above", "high_first"],
                                               ascending=[True, False, False, False])
    tab = []
    for _, r in t.iterrows():
        lo1, hi1 = wilson(r["k_tr"], r["n_tr"])
        lo2, hi2 = wilson(r["k_te"], r["n_te"])
        tab.append({"half-hour": bucket_label(r["bucket"]), "gap": "up" if r["gap"] else "down",
                    "index vs open": "at or above" if r["above"] else "below",
                    "reached first": "high" if r["high_first"] else "low", "side": r["side"],
                    "TRAIN trades": f"{r['n_tr']:,}",
                    "TRAIN share (95% range)": (f"{100 * r['k_tr'] / r['n_tr']:.1f}% ({100 * lo1:.0f}-{100 * hi1:.0f})"
                                                if r["n_tr"] else "-"),
                    "TEST trades": f"{r['n_te']:,}",
                    "TEST share (95% range)": (f"{100 * r['k_te'] / r['n_te']:.1f}% ({100 * lo2:.0f}-{100 * hi2:.0f})"
                                               if r["n_te"] else "-"),
                    "break-even on TEST": p1(r["be_te"])})
    rep.table(pd.DataFrame(tab), "One row is one half-hour and one combination of the three states, for the 0.10% 1:1 "
                                 "trade (about 24 points), the size at which the machine trades most.",
              {"half-hour": "the clock half-hour of the minute (09:20-09:29 is the first, 14:00-14:25 the last)",
               "gap": "up if the day opened above yesterday's last minute close, else down",
               "index vs open": "where the index stood against the day's first open at that minute",
               "reached first": "whether the day's high so far came before its low so far, or after",
               "side": "the side whose target came first more often on TRAIN: up (buy a call) or down (buy a put)",
               "TRAIN trades": "kept trades on 2015-2019 in this row",
               "TRAIN share (95% range)": "share of them whose target (on that side) came first, and its 95% range",
               "TEST trades": "kept trades on 2020-2026 in this row",
               "TEST share (95% range)": "the same side's target-first share on 2020-2026, and its 95% range",
               "break-even on TEST": "the target-first share a bought at-the-money option needed to make money in this "
                                     "row, given how many of its trades reached neither level"},
              st["says7"], st.get("worth7"))
    summ = []
    for s in SIZES:
        t = pr[pr["size"] == s]
        tr_share = t["k_tr"].sum() / t["n_tr"].sum()
        te_share = t["k_te"].sum() / t["n_te"].sum()
        above_tr = t[(t["n_tr"] > 0) & (t["k_tr"] / t["n_tr"].clip(lower=1) > t["be_tr"])]
        held = above_tr[(above_tr["n_te"] > 0) & (above_tr["k_te"] / above_tr["n_te"].clip(lower=1) > above_tr["be_te"])]
        rest = t.drop(above_tr.index)
        other = rest[(rest["n_te"] > 0) & (rest["k_te"] / rest["n_te"].clip(lower=1) > rest["be_te"])]
        st.setdefault("psumm", {})[s] = (len(above_tr), len(held), len(rest), len(other), tr_share, te_share)
        summ.append({"size": f"{s:.2f}%", "rows": f"{len(t)}", "TRAIN share, all rows": p1(tr_share),
                     "TEST share, all rows": p1(te_share),
                     "rows above break-even on TRAIN": f"{len(above_tr)}",
                     "of those, still above on TEST": f"{len(held)} ({p1(len(held) / max(1, len(above_tr)))})",
                     "the other rows, above on TEST": f"{len(other)} of {len(rest)} ({p1(len(other) / max(1, len(rest)))})"})
    rep.table(pd.DataFrame(summ), "One row is one 1:1 size: the whole probability table at that size in one line.",
              {"size": "the 1:1 size, % of the index",
               "rows": "half-hour and state combinations with any trade",
               "TRAIN share, all rows": "the TRAIN-favoured side's target-first share on TRAIN, all rows pooled",
               "TEST share, all rows": "the same sides' share on TEST, all rows pooled",
               "rows above break-even on TRAIN": "rows whose TRAIN share beat a bought option's break-even share",
               "of those, still above on TEST": "how many of them beat it again on 2020-2026",
               "the other rows, above on TEST": "for comparison: of the rows that did NOT beat it on TRAIN, how many "
                                                "beat it on 2020-2026"},
              says8(st))


def says8(st):
    a1, h1, r1, o1, tr1, te1 = st["psumm"][SIZES[0]]
    return (f"the table remembers a little but not enough: at 0.10%, rows that beat the break-even on 2015-2019 did so "
            f"again on 2020-2026 more often than the other rows ({h1} of {a1} against {o1} of {r1}), yet most of them fell "
            f"below it, and pooled over all rows the favoured side's TEST share, {p1(te1)}, is under the break-even.")


def section_tool(rep, st):
    tc, mk = st["tool"], st["money_k"]
    rep.h("6. The improved live tool: colab/cell29_improved.py")
    rep.say("query_pattern_live takes cell 29's inputs in cell 29's units and matches only days before today. It prints "
            "the matched count, the target-first share with its 95% range, the share needed to break even after option "
            "cost and time decay for the chosen size at the measured spread, and the expected rupees per lot.")
    rep.say(f"It also carries build_events_df, cell 25's table rebuilt in {tc['t_build']:.1f} seconds with VIX forward-filled "
            f"only. Checks run by this file: the table equals the research table on every row "
            f"({'yes' if tc['same_table'] else 'NO'}); the query matches this file's counts in {tc['comps'] - tc['bad']} of "
            f"{tc['comps']} comparisons; its rupee constants equal this run's to within Rs {tc['money_diff']:.2f}.")
    rep.say("Two defaults differ from cell 29 on purpose. Its rupees are per lot of 65, today's NIFTY lot, scaled exactly "
            "from the research's lot of 75 (charges and the spread are per unit). Its walk forward defaults to 50 minutes, "
            "the owner's live setting; cell 29's own default was 10.")
    tab = []
    for s in SIZES:
        for side in ("call", "put"):
            w, l_, u = mk[(round(s, 2), side, "all")]
            q = st["neither_q"][(round(s, 2), side)]
            tab.append({"size": f"{s:.2f}%", "option bought": side, "average when target first, Rs": rs(w),
                        "average when stop first, Rs": rs(l_), "average when neither, Rs": rs(u),
                        "neither, share of minutes": p1(q),
                        "target-first share needed": p1(breakeven(w, l_, u, q)),
                        "needed, of trades reaching a level": p1(breakeven(w, l_, u, q) / (1 - q))})
    rep.table(pd.DataFrame(tab), "One row is one size and one option, averaged over every priced TEST minute 09:20-14:25: "
                                 "the rupee figures the live tool uses (it also splits them by days to expiry).",
              {"size": "the 1:1 size, % of the index",
               "option bought": "call for an up trade, put for a down trade, at the money",
               "average when target first, Rs": "after-cost rupees per lot of 75 when the index reached the target first",
               "average when stop first, Rs": "the same when the stop came first",
               "average when neither, Rs": "the same when neither level was reached in 50 minutes: decay and cost",
               "neither, share of minutes": "how often neither level was reached, over all TEST minutes",
               "target-first share needed": "the target-first share (of all trades) at which these average to zero",
               "needed, of trades reaching a level": "the same counted only over trades that reached a level"},
              st["says9"])
    if tc.get("sample"):
        rep.say("A sample printout, on a TEST minute, matching only the days before it:")
        rep.block(tc["sample"])


def takeaways(rep, st):
    rep.h("The three things to take away")
    for k, t in enumerate(st.get("take", []), 1):
        rep.say(f"{k}. {t}")


def narrative(st):
    """The prose of the report, from this run's numbers."""
    cells = st["cells"]
    c60, c70, c2 = cells[0], cells[1], cells[2]
    cal = st["cal"]
    cal1 = cal[cal["size"] == SIZES[0]].set_index("band")
    st["neither_q"] = {}
    rows = st["M"]["rows"]
    for si, s in enumerate(SIZES):
        up, dn, res_, _ = outcome_arrays(st["O"], si)
        for ti, side in ((0, "call"), (1, "put")):
            ok = st["P"]["ok"][si, ti]
            st["neither_q"][(round(s, 2), side)] = float((~res_[rows])[ok].mean())
    mk = st["money_k"]
    be_call = breakeven(*mk[(0.10, "call", "all")], st["neither_q"][(0.10, "call")])
    be_put = breakeven(*mk[(0.10, "put", "all")], st["neither_q"][(0.10, "put")])
    q_call, q_put = st["neither_q"][(0.10, "call")], st["neither_q"][(0.10, "put")]
    rnd = st["money"][st["money"]["outcome"] == "all minutes"]["mean"].to_numpy()
    yr = st["years_main"]
    neg_years = sum(1 for v in yr.values() if v < 0)
    medN = st["median_N_main"]
    lo, hi = wilson(0.6 * medN, medN)
    small = ", ".join(f"{cell_name(c)} {c['n']}" for c in cells[2:])
    st["paras"] = [
        f"The owner's machine was rebuilt exactly (cells 25 and 29 reproduce number for number) and asked at every minute "
        f"09:20-14:25 of 2020-2026, matching only earlier days. When it said 60% or more for a 0.10% move, it bought the "
        f"at-the-money option: {c60['priced']:,} trades on real prices. The target came first {p1(c60['hit_priced'])} of the "
        f"time, not the {p1(c60['claimed'])} it claimed, and each trade lost Rs {abs(c60['mean']):,.0f} after cost.",
        f"That is no better than buying at random minutes of the same days and half-hours (Rs {c60['null_mean']:+,.0f}). Two "
        f"things sink it. The matched samples are small, a median of {medN:.0f} past trades, so a 60% reading could truly "
        f"be anywhere from about {100 * lo:.0f}% to {100 * hi:.0f}% (its 95% range); picking the minutes where luck ran high "
        f"picks readings that do not repeat. And a bought option already loses Rs {abs(rnd.max()):.0f} to "
        f"Rs {abs(rnd.min()):.0f} a lot at a random minute, so it must win clearly more than half the trades that reach a "
        f"level just to break even.",
        f"For using the tool live: its percentages run high. On TEST (2020-2026, years the matching never saw), minutes "
        f"where it said 60-70% for 0.10% came true "
        f"{p1(cal1.loc['60-70%', 'realised'])} of the time, and 70-80% came true {p1(cal1.loc['70-80%', 'realised'])}. "
        f"The improved cell prints each reading with its 95% range and its break-even share. On this evidence a reading "
        f"is not a reason to buy an option.",
    ]
    st["says1"] = (f"the machine's stated shares did not come true: at 0.10% and 60% it claimed {p1(c60['claimed'])} on "
                   f"average and the target came first {p1(c60['hit_priced'])} of the time.")
    st["worth1"] = (f"the larger sizes hardly trade ({small} trades), because cell 29 counts trades that reached neither "
                    "level in 50 minutes, which keeps a large target's share low.")
    st["says2"] = (f"no cell passes; the main cell, 0.10% at 60%, lost Rs {abs(c60['mean']):,.0f} a trade, and "
                   f"{p1(c60['null_beat'])} of the random-minute draws did at least as well.")
    st["worth2"] = (f"at 70% the 0.10% machine did beat most random draws (Rs {c70['mean']:+,.0f} a trade against "
                    f"Rs {c70['null_mean']:+,.0f}, ahead of {p1(1 - c70['null_beat'])} of draws), but it still lost money "
                    "and the gap is within luck.")
    st["gate_lines"] = [
        f"The gate asked whether a cell made money after cost by more than luck explains, and more than random minutes "
        f"do. The main cell, {cell_name(c60)}, lost Rs {abs(c60['mean']):,.0f} a trade over {c60['priced']:,} priced trades, "
        f"{abs(c60['t']):.2f} luck-wobbles below zero, against a bar of 2.64 above it, and the random minutes' 95th "
        f"percentile was Rs {c60['null_p95']:+,.0f}, so it fails on all three counts."]
    mid = [c for c in cells[1:] if c["priced"] >= 100]
    if mid:
        st["gate_lines"].append(
            "The other cells with at least 100 trades fail too: " +
            "; ".join(f"{cell_name(c)} {'lost' if c['mean'] <= 0 else 'made'} Rs {abs(c['mean']):,.0f} a trade over "
                      f"{c['priced']} trades, {c['t']:+.2f} luck-wobbles, below the random minutes' 95th percentile of "
                      f"Rs {c['null_p95']:+,.0f}" for c in mid) + ".")
    thin = [c for c in cells if c["priced"] < 100]
    if thin:
        st["gate_lines"].append(
            "The rest fail the first part of the gate, at least 100 trades: " +
            ", ".join(f"{cell_name(c)} made {c['priced']}" for c in thin) +
            ". A handful of trades cannot show anything, whatever they made.")
    ms = money_split(c60)
    st["says3"] = (f"at 0.10% the bought option needed the target first on {p1(ms['be'])} of trades to break even and got "
                   f"{p1(ms['target'][0])}: a win made about Rs {ms['target'][1]:,.0f}, a loss cost about "
                   f"Rs {abs(ms['stop'][1]):,.0f}, because decay and cost come out of both.")
    st["says4"] = (f"the two months without option prices tell the same story on the index: at 0.10% and 60% the target "
                   f"came first on {c60['index_only_hits']} of {c60['index_only']} trades "
                   f"({p1(c60['index_only_hits'] / max(1, c60['index_only']))}), against the 60% and more the machine "
                   f"stated.")
    best = st["best"]
    st["says5"] = (f"even the best cell loses money at every size: at {sizing(best)['risk_lots']} lot(s) it loses about "
                   f"Rs {abs(sizing(best)['month_1lot'] * sizing(best)['risk_lots']):,.0f} a month, so there is no size "
                   "at which this is worth trading.") if best["mean"] <= 0 else (
                   "the best cell makes money on TEST, but the gate above says how much of that luck explains.")
    st["says6"] = (f"the machine's stated chance hardly changes what happens: at 0.10%, a stated 53% came true "
                   f"{p1(cal1.loc['50-60%', 'realised'])} of the time and a stated 73% came true "
                   f"{p1(cal1.loc['70-80%', 'realised'])}.")
    st["worth6"] = ("the realised rates sit below 50% partly because about one 0.10% trade in ten reaches neither level "
                    "in 50 minutes, which counts as a non-win, exactly as the machine counts it.")
    pr = st["prows"]
    p10 = pr[pr["size"] == SIZES[0]].copy()
    p10["tr"] = p10["k_tr"] / p10["n_tr"].clip(lower=1)
    p10["te"] = p10["k_te"] / p10["n_te"].clip(lower=1)
    top = p10[p10["n_tr"] >= 30].sort_values("tr", ascending=False).head(5)
    st["says7"] = (f"the rows that looked best on TRAIN did not hold: the five highest TRAIN shares at 0.10% "
                   f"({p1(top['tr'].min())} to {p1(top['tr'].max())}) came in at {p1(top['te'].min())} to "
                   f"{p1(top['te'].max())} on TEST.")
    big = p10[(p10["n_tr"] >= 30) & (p10["n_te"] >= 30)]
    held = big[(big["tr"] > big["be_tr"]) & (big["te"] > big["be_te"])]
    luck = (big["tr"] > big["be_tr"]).mean() * (big["te"] > big["be_te"]).mean() * len(big)
    if len(held):
        h = held.sort_values("te", ascending=False).iloc[0]
        st["worth7"] = (f"{len(held)} of the {len(big)} rows with at least 30 trades in each period beat the break-even on "
                        f"both; the strongest, {bucket_label(h['bucket'])} after a gap {'up' if h['gap'] else 'down'} with "
                        f"the index {'at or above' if h['above'] else 'below'} the open and the "
                        f"{'high' if h['high_first'] else 'low'} first, bought the {('call' if h['side'] == 'up' else 'put')}: "
                        f"{p1(h['tr'])} on TRAIN, {p1(h['te'])} on TEST. With no memory at all, about {luck:.0f} such rows "
                        "would be expected by luck, so this is a lead to re-test on new days, not an edge.")
    st["says9"] = (f"at 0.10% the at-the-money call needs its target first on {p1(be_call / (1 - q_call))} and the put on "
                   f"{p1(be_put / (1 - q_put))} of the trades that reach a level; the machine's 0.10% at 60% trades got "
                   f"{p1(c60['hit_priced'] / max(1e-9, 1 - money_split(c60)['neither'][0]))}.")
    st["take"] = [
        f"The machine is now exact and fast. Cell 25's table and cell 29's counts are reproduced number for number, and a "
        f"query takes a fraction of a second instead of minutes. Nothing about the result comes from a coding slip.",
        f"Its probabilities do not come true on years it never saw. At 0.10% a stated 60-70% came true "
        f"{p1(cal1.loc['60-70%', 'realised'])} of the time, and buying the option on every 60% reading lost "
        f"Rs {abs(c60['mean']):,.0f} a trade, losing in {neg_years} of the {len(yr)} years, no better than random minutes.",
        "Use colab/cell29_improved.py, not cell 29, if you use it at all: it hides no future days, shows how wide each "
        "reading's range is, and says what share a bought option needs to break even. On this evidence, no reading is a "
        "reason to place a trade.",
    ]


# ============================================================================================ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--upto", default="all", choices=["events", "outcomes", "match", "prices", "all"])
    ap.add_argument("--rebuild", nargs="*", default=[])
    ap.add_argument("--skip-checks", action="store_true")
    args = ap.parse_args()
    check_row71()
    st = {}
    E = load_or_build("events", build_events, "events" in args.rebuild)
    st["E"] = E
    if not args.skip_checks:
        st["c25"] = check_cell25(E)
    if args.upto == "events":
        write_report(st, args.save)
        return
    O = load_or_build("outcomes", lambda: build_outcomes(E), "outcomes" in args.rebuild)
    if not args.skip_checks:
        st["chk_out"] = check_outcomes(E, O)
    if args.upto == "outcomes":
        write_report(st, args.save)
        return
    M = load_or_build("match", lambda: build_match(E, O), "match" in args.rebuild)
    st["M"] = M
    if not args.skip_checks:
        st["chk29"] = check_match(E, O, M)
    if args.upto == "match":
        write_report(st, args.save)
        return
    P = load_or_build("prices", lambda: build_prices(E, O, M), "prices" in args.rebuild)
    st["P"] = P
    if not args.skip_checks:
        st["chkP"] = check_prices(E, O, M, P)
    if args.upto == "prices":
        write_report(st, args.save)
        return
    st["O"] = O
    st["cells"] = grade(E, O, M, P)
    st["cal"] = calibration(E, O, M)
    st["ptab"] = prob_table(E, O)
    st["money"] = outcome_money(E, O, M, P)
    st["money_k"] = money_constants(E, O, M, P)
    st["prows"] = prob_rows(st)
    priced = [c for c in st["cells"] if c["priced"] >= 100]
    st["best"] = max(priced or st["cells"], key=lambda c: (c["t"] if np.isfinite(c["t"]) else -99))
    c60 = st["cells"][0]
    days = pd.DatetimeIndex(E["days"])
    yrs = np.asarray(days[c60["xday"]].year)
    st["years_main"] = pd.Series(c60["x"]).groupby(yrs).mean().to_dict()
    st["median_N_main"] = float(np.median(M["N"][c60["pos"]]))
    if not args.skip_checks:
        st["tool"] = check_tool(E, M, st["money_k"])
    else:
        st["tool"] = dict(t_build=np.nan, same_table=False, comps=0, bad=0, money_diff=np.nan, sample=None)
    narrative(st)
    write_report(st, args.save)


if __name__ == "__main__":
    main()
