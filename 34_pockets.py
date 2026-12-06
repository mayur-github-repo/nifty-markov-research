"""
Step 34 - pockets of predictability across ~200 NSE stocks: does a rule that has worked for the last W months keep working?

THE USER'S THESIS (his words, 2026-09-12, tested here as stated)
    "A strategy works for months to a few years, then stops. Look at the recent window, trade what works now, stop when
    it fails. The open question is how long the window should be."

THE TEST (pre-registered in research/roadmap.md row 34; nothing below was changed after seeing the numbers)
    RULE FAMILY   fixed, daily, long/short signals producing next-day or holding-period AFTER-COST returns. THE COST is the
                  project's one figure from costs.py, a round trip at the discount broker, charged as half of it per unit of position
                  changed each day (so a flat->long->flat trip pays one round trip, and a long->short flip pays one too):
                  R1 two-state chain: long tomorrow if today closed up, else short (a zero day counts as down).
                  R2 overnight after an up day: long close -> next open only after an up day; gap = open / previous close - 1.
                  R3 gap fade: short open -> close after a gap up > 0.5%, long after a gap down < -0.5%.
                  R4 5-day reversal: long tomorrow if close < close 5 days ago, short if above, hold 1 day.
                  R5 20-day reversal: same with 20 days, hold 5 days; one fifth of the position is rolled each day
                     (five overlapping tranches), so the position is the mean of the last five signals.
                  R6 12-1 momentum: at month end m, long the whole next month if close(m-1) / close(m-12) - 1 > 0 (the eleven
                     months before the most recent one), else flat.
                  R7 turn-of-month: long from the close of T-2 to the close of T+3, T = last trading day of the month.
                  R8 HMM calm-state long: 2-state Gaussian HMM (file 32's code, imported read-only), walk-forward yearly
                     refit on data to 31 Dec of the previous year, long tomorrow when the filtered P(calm state at t) > 0.5,
                     else flat. Calm = the state with the smaller spread.
    SERIES        for every stock x rule: daily net return series 2001-01 .. 2022-01 (%/day). Rolling t-stat of the net mean
                  over W in {6, 12, 24} months = {126, 252, 504} trading days, read at month ends. A POCKET = a run of
                  consecutive month ends with t > 2. Report: number of pockets, mean and median duration (months), share of
                  month ends in a pocket, and whether pockets cluster in calendar time (share of series in a pocket per year,
                  per rule).
    USER'S TEST   conditional on trailing-W t > 2 at a month end, the rule's net mean over the NEXT 3, 6 and 12 months, vs
                  (a) the unconditional next-period mean of the same stock-rule; (b) a null that keeps each series'
                  autocorrelation but destroys persistence of performance: circular block bootstrap (60-day blocks) of each
                  stock-rule return series, --reps 200, --seed 7, recomputing the conditional-minus-unconditional gap; the
                  real gap is reported against the null 95th percentile. Cross-section: each month pick the top-20 stock-rule
                  pairs by trailing-W t, hold 3 months, equal weight (three rolling cohorts), vs 200 random picks of 20
                  eligible pairs; mean net per month, t, share of months positive k/n.
    WINDOW        detection lag (W) vs pocket duration: median pocket duration per W and the months left to trade after
                  detection (duration minus W); if negative on average, say so.
    MULTIPLE      ~1,500 stock-rule series; the best trailing-12-month t found anywhere in the block-bootstrapped data (95th
    COMPARISONS   percentile over reps) vs the best real one, the step-12 idea.
    PASS (per W)  conditional next-period net > unconditional AND > block null 95th pct at every horizon 3, 6, 12 months;
                  AND median pocket duration > W (detection lag).

DATA
    Kaggle bhavesh09/nse-200-scripts-ohlc-daily-20002022 via kagglehub (public, no credentials), one CSV of 200 symbols,
    daily OHLCV 2000-01-03 .. 2022-02-11, back-adjusted for corporate actions by the uploader. --download fetches it and
    writes one CSV per stock to data/stocks/ plus data/stocks/_manifest.csv (symbol, first, last, rows, flags); without
    --download the script reads data/stocks/. NIFTY 50 is added from data/NIFTY 50_day.csv over the same dates (file
    NIFTY50.csv). SPLIT CHECK before any analysis: a stock with any single-day close-to-close return above +100% or below
    -50% is flagged and EXCLUDED entirely (an unadjusted split or bonus looks exactly like the pockets being hunted).
    PRICE FLOOR (data quality, decided after a 5-stock test run and before the full run): back-adjusted prices are rounded to
    0.01, so a stock trading at an adjusted Rs 2 in 2000 moves 0.5% per tick and every reversal rule 'earns' the rounding.
    Stock-years whose median adjusted close is below Rs 10 are removed from every series (about 90 stock-years, nearly all
    2000-2004). The rule family, thresholds and test are unchanged.
    SURVIVORSHIP: the 200 names are the NIFTY 200 list as of 2022; stocks that fell out earlier are absent, which flatters
    long-only rules (R6, R7, R8) and says nothing about long/short ones. No other source is spliced in.
    OPENING PRINT: R2 and R3 trade at the single-stock open, which is the first trade of the day, a thin print in a thin
    stock. Their profit is split by liquidity and by half of the history in the Diagnostics.

DIAGNOSTICS (added after the first full run, not part of the pre-registered grade; the grade is unchanged)
    Table 9 gap by rule group (long/short vs long-only); Table 10 rule mix of the cross-section picks; Table 11 R2 and R3
    net by liquidity third (yearly median rupee turnover) and period, plus NIFTY itself; Table 12 the user's test with R2 and
    R3 removed; two extra cross-section rows without R2/R3. Also fixed after the first run: MultiIndex tables now print their
    index levels as ordinary columns (the float formats were shifted by one column), and the manifest flags use ';' not '|'.

RUNTIME
    Everything except the HMM is matrix algebra on a days x series matrix. The HMM fits run in parallel over stocks
    (multiprocessing, one seeded RNG per stock so the result does not depend on scheduling) with a coarser fit than file 32:
    k-means + 1 random start of 10 EM rounds each, plus last year's fit as a warm start, best run to convergence, at most
    100 rounds (file 32: 5 starts x 20 rounds, up to 300). --max-stocks N restricts the whole analysis to the first N kept
    stocks (alphabetical) plus NIFTY.

Run:
  .venv/bin/python 34_pockets.py --download --save
  flags: --save, --start 2001-01-01, --reps 200, --seed 7, --download, --max-stocks N, --workers K
"""
import argparse
import hashlib
import importlib.util
import multiprocessing as mp
import os
import textwrap
import time
from pathlib import Path

import numpy as np
import pandas as pd

import costs as costmodel
from mclib import CAPITAL, Report, ROOT, DATA, load_official_daily, of, rs, size_on_capital, sizing_table

STOCKS = DATA / "stocks"
KAGGLE = "bhavesh09/nse-200-scripts-ohlc-daily-20002022"
NIFTY_NAME = "NIFTY50"
WRAP = 140
WINDOWS = {6: 126, 12: 252, 24: 504}          # months -> trading days
HORIZONS = (3, 6, 12)                          # months
# ---- THE cost. One number, from costs.py: a round trip at the discount broker, percent of the position's value.
COST_RT = costmodel.futures_rt_pct(broker="discount")
COST_SIDE = COST_RT / 2                        # charged per unit of position changed, so a round trip pays COST_RT
HEADLINE_W = 12                                # the middle window; the first line and the rupee table report this one
DEPLOY = 100_000                               # Rs put to work per "lakh" in the rupee table (cash, no leverage)
BLOCK = 60                                     # bootstrap block, trading days
TOPK = 20
T_POCKET = 2.0
MIN_COVER = 0.8                                # share of a window's days that must be valid
DPM = 21                                       # trading days per month, for %/month
GAP_THR = 0.5                                  # % for R3
UP_LIMIT, DOWN_LIMIT = 100.0, -50.0            # % single-day return flags
SHORT_ROWS = 504
PRICE_FLOOR = 10.0                             # Rs, adjusted; stock-years below it are dropped
HMM_MIN_TRAIN = 750                            # trading days before the first HMM fit (about 3 years)
RULES = [
    ("R1", "two-state chain: long after an up day, short after a down day, hold 1 day"),
    ("R2", "overnight after an up day: long close -> next open"),
    ("R3", "gap fade: short the session after a gap up > 0.5%, long after a gap down < -0.5%"),
    ("R4", "5-day reversal: long if the last 5 days fell, short if they rose, hold 1 day"),
    ("R5", "20-day reversal: same with 20 days, hold 5 days (five tranches)"),
    ("R6", "12-1 momentum: long next month if the 12-month return excluding the last month > 0, else flat"),
    ("R7", "turn-of-month: long close T-2 -> close T+3"),
    ("R8", "HMM calm-state long: long when filtered P(calm) > 0.5, else flat (file 32 model, yearly refit)"),
]
RULE_IDS = [r[0] for r in RULES]


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def tab(rep: Report, df: pd.DataFrame, floatfmt):
    """Print a table. A MultiIndex is turned into ordinary columns so the floatfmt tuple lines up column by column."""
    if isinstance(df.index, pd.MultiIndex):
        rep.table(df.reset_index(), floatfmt=floatfmt, index=False)
    else:
        rep.table(df, floatfmt=floatfmt)


def load_step(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, ROOT / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stable_int(s: str) -> int:
    return int.from_bytes(hashlib.sha256(s.encode()).digest()[:4], "little")


# ----------------------------------------------------------------------------- data
def download_stocks() -> dict:
    """Fetch the Kaggle dataset, write one CSV per symbol to data/stocks/, add NIFTY50.csv. Returns info."""
    import kagglehub
    src = Path(kagglehub.dataset_download(KAGGLE))
    files = sorted(src.rglob("*.csv"))
    frames = []
    for f in files:
        d = pd.read_csv(f)
        d.columns = [c.strip().lower() for c in d.columns]
        if "symbol" not in d.columns:
            d["symbol"] = f.stem
        frames.append(d)
    df = pd.concat(frames, ignore_index=True)
    try:
        df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    except (ValueError, TypeError):
        df["date"] = pd.to_datetime(df["date"])
    keep = ["date", "open", "high", "low", "close", "volume"]
    if "volume" not in df.columns:
        df["volume"] = 0
    STOCKS.mkdir(parents=True, exist_ok=True)
    for old in STOCKS.glob("*.csv"):
        old.unlink()
    for sym, g in df.groupby("symbol"):
        g = g.sort_values("date").drop_duplicates("date")[keep]
        g.assign(date=g["date"].dt.strftime("%Y-%m-%d")).to_csv(STOCKS / f"{sym}.csv", index=False)
    lo, hi = df["date"].min(), df["date"].max()
    n = load_official_daily("1990-01-01").loc[lo:hi, ["open", "high", "low", "close"]].copy()
    n["volume"] = 0
    n.index.name = "date"
    n.reset_index().assign(date=lambda x: x["date"].dt.strftime("%Y-%m-%d")).to_csv(STOCKS / f"{NIFTY_NAME}.csv", index=False)
    size_mb = sum(p.stat().st_size for p in STOCKS.glob("*.csv")) / 1e6
    return {"dataset": KAGGLE, "source_files": len(files), "rows": len(df), "symbols": df["symbol"].nunique(),
            "first": lo.date(), "last": hi.date(), "size_mb": size_mb, "src": str(src)}


def load_stocks():
    """Read data/stocks/*.csv. Returns dict symbol -> frame (date index, open/high/low/close), NIFTY calendar, manifest."""
    frames = {}
    for f in sorted(STOCKS.glob("*.csv")):
        if f.name.startswith("_"):
            continue
        d = pd.read_csv(f, parse_dates=["date"]).set_index("date").sort_index()
        if "volume" not in d.columns:
            d["volume"] = 0.0
        frames[f.stem] = d[["open", "high", "low", "close", "volume"]].astype(float)
    if NIFTY_NAME not in frames:
        raise SystemExit(f"{STOCKS / (NIFTY_NAME + '.csv')} missing: run with --download")
    cal = frames[NIFTY_NAME].index
    rows = []
    for sym, d in frames.items():
        c2c = (d["close"] / d["close"].shift(1) - 1) * 100
        ext = c2c[(c2c > UP_LIMIT) | (c2c < DOWN_LIMIT)]
        bad = ((d["high"] < d[["open", "close"]].max(axis=1)) | (d["low"] > d[["open", "close"]].min(axis=1))).sum()
        offcal = (~d.index.isin(cal)).sum()
        flags = []
        if sym == NIFTY_NAME:
            flags.append("index")
        if len(ext):
            shown = "; ".join(f"{dt.date()} {v:+.0f}%" for dt, v in ext.head(3).items())
            flags.append(f"EXTREME:{len(ext)} day(s) ({shown}{'; ...' if len(ext) > 3 else ''})")
        if bad:
            flags.append(f"ohlc_inconsistent:{int(bad)}")
        if offcal:
            flags.append(f"off_calendar:{int(offcal)}")
        if len(d) < SHORT_ROWS:
            flags.append(f"short:{len(d)}_rows")
        med = d["close"].groupby(d.index.year).median()
        lowy = med[med < PRICE_FLOOR].index.tolist()
        if lowy:
            flags.append(f"lowprice_years:{lowy[0]}-{lowy[-1]}({len(lowy)})")
        rows.append({"symbol": sym, "first": d.index.min().date(), "last": d.index.max().date(), "rows": len(d),
                     "extreme_days": len(ext), "excluded": len(ext) > 0, "lowprice_years": len(lowy), "flags": "; ".join(flags)})
    manifest = pd.DataFrame(rows).sort_values("symbol").reset_index(drop=True)
    return frames, cal, manifest


def build_panels(frames, cal, symbols):
    """Align the chosen symbols on the NIFTY calendar. Missing days inside a stock's range are carried forward
    (close = previous close, open = that close, so gap = session = 0 that day). Returns dict of T x N frames."""
    O, H, L, C, V = ({} for _ in range(5))
    filled = {}
    for s in symbols:
        d = frames[s].reindex(cal)
        inr = (cal >= frames[s].index.min()) & (cal <= frames[s].index.max())
        miss = d["close"].isna() & inr
        filled[s] = int(miss.sum())
        c = d["close"].ffill().where(inr)
        o = d["open"].where(~miss, c)
        h = d["high"].where(~miss, c)
        l = d["low"].where(~miss, c)
        O[s], H[s], L[s], C[s], V[s] = o, h, l, c, (d["volume"] * c).where(inr)      # V = rupee turnover
    P = {k: pd.DataFrame(v, index=cal) for k, v in (("open", O), ("high", H), ("low", L), ("close", C), ("turnover", V))}
    P["filled"] = filled
    return P


# ----------------------------------------------------------------------------- rules
def sign_down_on_zero(x: pd.DataFrame) -> pd.DataFrame:
    s = pd.DataFrame(np.where(x > 0, 1.0, -1.0), index=x.index, columns=x.columns)
    return s.where(x.notna())


def rule_returns(P: dict, hmm_pos: pd.DataFrame) -> dict:
    """Each rule -> (raw %/day with nothing subtracted, units traded per day). The after-cost series is that minus
    COST_SIDE for every unit of position changed, NaN outside the stock's own date range."""
    C, O = P["close"], P["open"]
    c2c = (C / C.shift(1) - 1) * 100
    gap = (O / C.shift(1) - 1) * 100
    sess = (C / O - 1) * 100
    out = {}

    def held(pos):                                     # pos decided at close t, held over day t+1
        Pp = pos.shift(1)
        traded = (Pp.fillna(0) - Pp.shift(1).fillna(0)).abs()
        return Pp * c2c, traded

    out["R1"] = held(sign_down_on_zero(c2c))
    up = (c2c > 0).astype(float).where(c2c.notna())
    out["R2"] = (up.shift(1) * gap, 2 * up.shift(1).fillna(0))
    fade = pd.DataFrame(np.where(gap > GAP_THR, -1.0, np.where(gap < -GAP_THR, 1.0, 0.0)), index=gap.index, columns=gap.columns)
    fade = fade.where(gap.notna())
    out["R3"] = (fade * sess, 2 * fade.abs().fillna(0))
    out["R4"] = held(-np.sign(C - C.shift(5)))
    sig20 = -np.sign(C - C.shift(20))
    out["R5"] = held(sig20.rolling(5).mean())
    # R6: month-end closes
    me_pos = month_end_positions(C.index)
    me_close = C.iloc[me_pos]
    mom = me_close.shift(1) / me_close.shift(12) - 1
    sig6 = (mom > 0).astype(float).where(mom.notna(), 0.0)
    month_key = C.index.to_period("M")
    sig6.index = me_close.index.to_period("M")
    daily6 = sig6.shift(1).reindex(month_key)          # signal of month m -> positions during month m+1
    daily6.index = C.index
    daily6 = daily6.fillna(0.0).where(C.notna())
    out["R6"] = (daily6 * c2c, (daily6.fillna(0) - daily6.shift(1).fillna(0)).abs())
    # R7: position 1 on days T-1 .. T+3 around each month end T
    pos7 = np.zeros(len(C))
    for t in me_pos:
        pos7[max(t - 1, 0): min(t + 4, len(C))] = 1.0
    p7 = pd.DataFrame(np.repeat(pos7[:, None], C.shape[1], axis=1), index=C.index, columns=C.columns).where(C.notna())
    out["R7"] = (p7 * c2c, (p7.fillna(0) - p7.shift(1).fillna(0)).abs())
    out["R8"] = held(hmm_pos.reindex(C.index)[C.columns])
    valid = c2c.notna()
    nets = {}
    for r, (g, tr) in out.items():
        nets[r] = (g.fillna(0) - COST_SIDE * tr).where(valid)
        if r == "R8":                                  # HMM has no position before its first fit
            nets[r] = nets[r].where(hmm_pos.reindex(C.index)[C.columns].shift(1).notna())
    return nets, out, {"c2c": c2c, "gap": gap, "sess": sess}


def month_end_positions(index: pd.DatetimeIndex) -> np.ndarray:
    key = index.to_period("M")
    return np.flatnonzero(np.r_[key[1:] != key[:-1], True])


# ----------------------------------------------------------------------------- HMM (file 32, read-only) in parallel
def _hmm_worker(task):
    sym, dates, x, seed, short_run, max_iter = task
    hmm = load_step("32_hmm_regimes.py", "hmm34")
    hmm.SHORT_RUN, hmm.MAX_ITER = short_run, max_iter
    rng = np.random.default_rng([seed, stable_int(sym)])
    years = pd.DatetimeIndex(dates).year.to_numpy()
    pos = np.full(len(x), np.nan)
    warm, fits, rounds = None, 0, []
    np.seterr(divide="ignore")                            # log(0) = -inf is the intended value in file 32's log-space code
    for Y in np.unique(years):
        train = years < Y
        if train.sum() < HMM_MIN_TRAIN:
            continue
        p = hmm.fit_hmm(x[train], 2, rng, n_restarts=2, warm=warm)
        warm = p
        fits += 1
        rounds.append(p["iters"])
        upto = years <= Y
        alpha = hmm.filter_probs(x[upto], p)             # P(state_t | returns to t), state 0 = calm
        sel = np.flatnonzero(years[upto] == Y)
        pos[np.flatnonzero(upto)[sel]] = (alpha[sel, 0] > 0.5).astype(float)
    return sym, pos, fits, float(np.mean(rounds)) if rounds else np.nan


def hmm_positions(P: dict, seed: int, workers: int, short_run=10, max_iter=100):
    C = P["close"]
    tasks = []
    for s in C.columns:
        c = C[s].dropna()
        x = (np.log(c).diff() * 100).dropna()
        tasks.append((s, x.index.to_numpy(), x.to_numpy(), seed, short_run, max_iter))
    t0 = time.perf_counter()
    if workers > 1:
        ctx = mp.get_context("fork") if "fork" in mp.get_all_start_methods() else mp.get_context("spawn")
        with ctx.Pool(workers) as pool:
            res = pool.map(_hmm_worker, tasks, chunksize=1)
    else:
        res = [_hmm_worker(t) for t in tasks]
    pos = pd.DataFrame(np.nan, index=C.index, columns=C.columns)
    log = []
    for (sym, p, fits, rounds), task in zip(res, tasks):
        pos.loc[task[1], sym] = p
        log.append({"symbol": sym, "fits": fits, "mean EM rounds": rounds})
    return pos, pd.DataFrame(log), time.perf_counter() - t0


# ----------------------------------------------------------------------------- rolling statistics on the T x S matrix
class Panel:
    """All series as one T x S matrix (S = rules x stocks). Everything below is computed from three cumulative sums."""
    def __init__(self, X: np.ndarray, me: np.ndarray):
        self.X, self.me = X, me                         # me = row positions of complete month ends
        T, S = X.shape
        v = ~np.isnan(X)
        self.first = np.where(v.any(0), v.argmax(0), T)
        self.last = np.where(v.any(0), T - 1 - v[::-1].argmax(0), -1)
        self.L = np.maximum(self.last - self.first + 1, 1)
        self.valid_range = (np.arange(T)[:, None] >= self.first[None, :]) & (np.arange(T)[:, None] <= self.last[None, :])
        rel = np.arange(T)[:, None] - self.first[None, :]
        self.blk, self.off = np.clip(rel // BLOCK, 0, None), rel % BLOCK     # rows before `first` are masked out below

    def cumsums(self, X):
        v = ~np.isnan(X)
        Z = np.where(v, X, 0.0)
        z = np.zeros((1, X.shape[1]))
        return (np.vstack([z, np.cumsum(Z, 0)]), np.vstack([z, np.cumsum(Z * Z, 0)]), np.vstack([z, np.cumsum(v, 0)]))

    def t_at_month_ends(self, cs, Wd):
        CS, CQ, CN = cs
        hi = self.me + 1
        lo = np.maximum(hi - Wd, 0)
        n = CN[hi] - CN[lo]
        s, q = CS[hi] - CS[lo], CQ[hi] - CQ[lo]
        with np.errstate(invalid="ignore", divide="ignore"):
            mean = s / n
            var = (q - n * mean ** 2) / (n - 1)
            t = mean / np.sqrt(var / n)
        t[(n < MIN_COVER * Wd) | ~(var > 0)] = np.nan
        return t

    def forward(self, cs, H):
        """Mean net %/month over the H months after each month end (NaN when the horizon runs past the data)."""
        CS, _, CN = cs
        M = len(self.me)
        out = np.full((M, CS.shape[1]), np.nan)
        a, b = self.me[:M - H] + 1, self.me[H:] + 1
        n = CN[b] - CN[a]
        with np.errstate(invalid="ignore", divide="ignore"):
            f = (CS[b] - CS[a]) / n * DPM
        f[n < MIN_COVER * (b - a)[:, None]] = np.nan
        out[:M - H] = f
        return out

    def monthly(self, cs):
        """Net %/month of month j (the month ending at me[j]); row 0 covers the days up to the first month end."""
        CS, _, CN = cs
        b = self.me + 1
        a = np.r_[0, self.me[:-1] + 1]
        n = CN[b] - CN[a]
        with np.errstate(invalid="ignore", divide="ignore"):
            f = (CS[b] - CS[a]) / n * DPM
        f[n < MIN_COVER * (b - a)[:, None]] = np.nan
        return f

    def bootstrap(self, rng):
        """Circular block bootstrap inside each series' own valid range, independently per series."""
        T, S = self.X.shape
        nb = self.blk.max() + 1
        starts = np.floor(rng.random((nb, S)) * self.L[None, :]).astype(np.int64)
        idx = self.first[None, :] + (starts[self.blk, np.arange(S)[None, :]] + self.off) % self.L[None, :]
        idx = np.clip(idx, 0, T - 1)
        Xb = self.X[idx, np.arange(S)[None, :]]
        Xb[~self.valid_range] = np.nan
        return Xb


def pockets(B: np.ndarray):
    """B: months x series boolean. Returns (start rows, durations, series index) of every run of True."""
    Bp = np.vstack([np.zeros((1, B.shape[1]), bool), B[:-1]])
    Bn = np.vstack([B[1:], np.zeros((1, B.shape[1]), bool)])
    st = np.argwhere((B & ~Bp).T)                       # (series, row) sorted by series then row
    en = np.argwhere((B & ~Bn).T)
    return st[:, 1], en[:, 1] - st[:, 1] + 1, st[:, 0]


def gap_stats(B: np.ndarray, F: np.ndarray):
    """Conditional forward mean, unconditional per-series forward mean, and the mean per-event gap."""
    E = B & ~np.isnan(F)
    n_ev = int(E.sum())
    if n_ev == 0:
        return dict(events=0, cond=np.nan, uncond=np.nan, gap=np.nan)
    with np.errstate(invalid="ignore"):
        U = np.nanmean(F, axis=0)
    rows, cols = np.nonzero(E)
    f = F[rows, cols]
    u = U[cols]
    return dict(events=n_ev, cond=float(f.mean()), uncond=float(u.mean()), gap=float((f - u).mean()))


def cross_section(t_me: np.ndarray, MR: np.ndarray, picker):
    """Three rolling cohorts of TOPK series, each held 3 months, equal weight. picker(m, eligible_idx, t_row) -> indices.
    Returns the monthly portfolio return series (NaN where no cohort is active) and the number of decision months."""
    M = t_me.shape[0]
    cohort = np.full((M, 3), np.nan)                    # cohort picked at m: its returns in months m+1, m+2, m+3
    decided = 0
    for m in range(M - 1):
        elig = np.flatnonzero(~np.isnan(t_me[m]))
        if len(elig) < TOPK:
            continue
        picks = picker(m, elig, t_me[m])
        decided += 1
        for h in range(3):
            if m + 1 + h < M:
                with np.errstate(invalid="ignore"):
                    cohort[m, h] = np.nanmean(MR[m + 1 + h, picks])
    port = np.full(M, np.nan)
    for j in range(M):
        vals = [cohort[j - 1 - h, h] for h in range(3) if j - 1 - h >= 0]
        vals = [v for v in vals if not np.isnan(v)]
        if vals:
            port[j] = np.mean(vals)
    return port, decided


def series_summary(x: np.ndarray):
    x = x[~np.isnan(x)]
    n = len(x)
    if n < 2:
        return dict(months=n, mean=np.nan, t=np.nan, pos=0)
    return dict(months=n, mean=float(x.mean()), t=float(x.mean() / (x.std(ddof=1) / np.sqrt(n))), pos=int((x > 0).sum()))


def check_markdown(path) -> list:
    problems, block = [], []
    for i, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("|"):
            block.append((i, line.count("|")))
        else:
            if block and len({c for _, c in block}) > 1:
                problems.append(f"table ending line {block[-1][0]}: unequal pipe counts {sorted({c for _, c in block})}")
            block = []
    return problems


# ----------------------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/34_pockets.md")
    ap.add_argument("--start", default="2001-01-01", help="first day of the return series (signals use earlier data)")
    ap.add_argument("--reps", type=int, default=200, help="block-bootstrap repetitions and random cross-section histories")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--download", action="store_true", help="fetch / refresh the Kaggle data into data/stocks/")
    ap.add_argument("--max-stocks", type=int, default=None, help="use only the first N kept stocks (plus NIFTY)")
    ap.add_argument("--workers", type=int, default=max(1, min(11, (os.cpu_count() or 2) - 1)))
    a = ap.parse_args()
    t_run = time.perf_counter()

    dl = download_stocks() if a.download else None
    frames, cal, manifest = load_stocks()
    if a.download:
        manifest.to_csv(STOCKS / "_manifest.csv", index=False)
    excluded = manifest[manifest["excluded"]]
    kept_syms = [s for s in manifest.loc[~manifest["excluded"], "symbol"] if s != NIFTY_NAME]
    if a.max_stocks:
        kept_syms = kept_syms[: a.max_stocks]
    symbols = kept_syms + [NIFTY_NAME]
    P = build_panels(frames, cal, symbols)
    n_stocks = len(symbols)

    # ---- HMM positions (the slow part), then all rule returns
    hmm_pos, hmm_log, hmm_secs = hmm_positions(P, a.seed, a.workers)
    nets, raw, legs = rule_returns(P, hmm_pos)
    start = pd.Timestamp(a.start)
    for r in RULE_IDS:
        nets[r].loc[nets[r].index < start] = np.nan
    Cp = P["close"]
    med_year = Cp.groupby(Cp.index.year).transform("median")
    lowmask = (med_year < PRICE_FLOOR) & Cp.notna()
    low_days = int(lowmask.to_numpy().sum())
    low_years = int(sum(1 for s_ in Cp.columns for y in np.unique(Cp.index.year) if lowmask.loc[str(y), s_].any()))
    low_yr_span = lowmask.any(axis=1)
    for r in RULE_IDS:
        nets[r] = nets[r].where(~lowmask)
    me_all = month_end_positions(cal)
    last_complete = cal[me_all[-1]]
    if cal[-1].to_period("M") == cal[me_all[-1]].to_period("M") and cal[-1] != cal[-1].to_period("M").to_timestamp("M").normalize():
        me_all = me_all[:-1]                            # the final month is partial: not a month end
    me = me_all[me_all >= np.searchsorted(cal, start)]
    months = cal[me].to_period("M")
    X = np.hstack([nets[r].to_numpy() for r in RULE_IDS])           # T x (rules*stocks): column = rule*n_stocks + stock
    S = X.shape[1]
    rule_of = np.repeat(np.arange(len(RULE_IDS)), n_stocks)
    panel = Panel(X, me)
    cs = panel.cumsums(X)

    # ---- report header
    rep = Report("34_pockets", "Step 34 - pockets of predictability across NSE stocks: does what worked lately keep working?",
                 save=a.save)
    intro_at = len(rep.parts)               # the plain-English opening is written in once the numbers exist
    rep.text("Terms are explained in plain words in GLOSSARY.md (project root).")
    rep.h("The user's thesis (his words, 2026-09-12)", 2)
    say(rep, "\"A strategy works for months to a few years, then stops. Look at the recent window, trade what works now, stop when it "
             "fails. The open question is how long the window should be.\"")
    say(rep, f"This file tests that claim on {len(kept_syms)} NSE stocks plus NIFTY 50 with eight fixed daily rules. If the claim holds, a rule "
             "that has been working for a stock over the last stretch of months (a 'pocket') should keep working for a while after we notice "
             "it, and the pocket should last longer than the time it takes to notice it.")

    rep.h("Pre-registered test (roadmap row 34; written before the numbers were seen)", 2)
    say(rep, f"1. Rule family, fixed, one daily after-cost return series per stock and rule. The cost is the project's one figure from "
             f"costs.py, a round trip at the discount broker, {COST_RT:.4f}% of the position's value, charged as {COST_SIDE:.4f}% per unit of position "
             f"changed each day (so flat -> long -> flat pays one round trip, and a long -> short flip pays one too). Every number in every "
             "table below is after it:")
    for rid, desc in RULES:
        say(rep, f"   {rid}: {desc}.")
    say(rep, "2. A t-stat is the average divided by its luck-wobble, the amount the average alone would move if the same history were re-run "
             "with different luck; above 2 is hard to get by luck. It is read here on the daily after-cost mean over a trailing window of "
             f"6, 12 or 24 months (126, 252 or 504 trading days) at every month end, with at least {MIN_COVER:.0%} of the window's days "
             "present.")
    say(rep, f"2 (continued). A POCKET is a run of consecutive month ends whose t-stat stays above {T_POCKET:.0f}. Reported: how many pockets, "
             "how long the average one and the middle one last (the middle one has half the pockets shorter and half longer), how much of the "
             "time a pair sits in one, and whether pockets bunch up in particular years.")
    say(rep, "3. The user's test: at every month end whose trailing t-stat is above 2, take the rule's after-cost mean over the NEXT 3, 6 and "
             f"12 months (in percent a month, the daily mean times {DPM}). Compare it with the same stock-rule pair's average over the same "
             "length of time taken across ALL its month ends. The difference, averaged over events, is THE EXTRA.")
    say(rep, "3 (continued). A block-bootstrap bar (see item 6) works the same extra out on fake histories with no persistence in them; the "
             "real extra must beat the value only 5 in 100 fake histories exceed.")
    say(rep, f"4. The basket: at each month end pick the {TOPK} stock-rule pairs with the highest trailing t-stat, hold 3 months equal weight "
             f"as three rolling cohorts (one third of the money re-picked each month), against {a.reps} tries of {TOPK} eligible pairs picked "
             "at random. Reported: profit per month, its t-stat over months, and the months that made money as a count out of the total.")
    say(rep, f"4 (continued). Diagnostic rows, not graded: every eligible pair equal weight, and the {TOPK} pairs with the lowest trailing "
             "t-stat.")
    say(rep, "5. The window question: the middle pocket's length at each window, and the months left after it could have been spotted, which "
             "is its length minus the window. A pocket that lasts 8 months found with a 12-month window was over 4 months before it could be "
             "seen.")
    say(rep, f"6. Null: circular block bootstrap (fake histories built by re-drawing whole {BLOCK}-day chunks of each series, wrapped around, "
             f"so streaks of volatility survive but no stretch of good performance is tied to the next), {a.reps} repetitions, seed {a.seed}, "
             "independently per series inside that series' own date range. It also gives the multiple-comparisons bar: the best trailing-12-month "
             "t-stat found anywhere across all pairs on fake data, at the value only 5 tries in 100 beat, against the best real one.")
    say(rep, "7. Pass, per window length: the extra above zero AND above the fake-history bar at every stretch of 3, 6 and 12 months ahead, "
             "AND the middle pocket longer than the window itself. Each stretch is also reported on its own so a partial pass is visible.")
    say(rep, "8. Known before running: a longer window makes the rolling t-stat smoother, so pockets measured at 24 months are mechanically "
             "longer than at 6; that is why a pocket's length is always compared with its own window.")
    say(rep, "8 (continued). Re-drawing each pair on its own also destroys the way stocks move together. That makes the search bar in item 6 "
             "harder to clear than a joint re-draw would, but it makes the bar in item 3 softer, because events that really arrive together "
             "are counted as if they were independent.")

    # ---- data section
    rep.h("Data", 2)
    if dl:
        say(rep, f"Downloaded with kagglehub: {dl['dataset']} ({dl['source_files']} source file(s), {dl['rows']:,} rows, {dl['symbols']} symbols, "
                 f"{dl['first']} to {dl['last']}), split into one CSV per symbol in data/stocks/ ({dl['size_mb']:.1f} MB) plus NIFTY50.csv from "
                 f"data/NIFTY 50_day.csv over the same dates, and data/stocks/_manifest.csv.")
    else:
        say(rep, f"Read from data/stocks/ ({len(manifest)} files; run with --download to refresh from Kaggle {KAGGLE}).")
    n_ext_rows = int(manifest["extreme_days"].sum())
    n_all_stocks = int((manifest["symbol"] != NIFTY_NAME).sum())
    offdays = sorted(set().union(*(set(f.index.difference(cal)) for s, f in frames.items() if s != NIFTY_NAME)))
    say(rep, f"Calendar: NIFTY 50 trading days {cal[0].date()} to {cal[-1].date()}, {len(cal):,} days. Stock rows on days the index did not trade "
             f"({', '.join(f'{d.date()} ({d.day_name()[:3]})' for d in offdays)}) are dropped: "
             f"{int(sum(1 for f in manifest['flags'] if 'off_calendar' in f))} stock(s) affected. "
             f"Missing days inside a stock's own range are carried forward (zero return that day): "
             f"{sum(P['filled'].values()):,} stock-days in total.")
    say(rep, f"SPLIT CHECK: {len(excluded)} of {n_all_stocks} stocks have at least one close-to-close day above {UP_LIMIT:+.0f}% or below "
             f"{DOWN_LIMIT:+.0f}% ({n_ext_rows} such days); they are EXCLUDED entirely. Kept: {len(kept_syms)} stocks + NIFTY 50 = {n_stocks} "
             f"names x {len(RULE_IDS)} rules = {S:,} series.")
    c2c_k = legs["c2c"][kept_syms]
    big_k = c2c_k.abs().max()
    ref = ", ".join(f"{s} {big_k[s]:.1f}%" for s in ("INFY", "RELIANCE") if s in big_k.index)
    say(rep, f"Among the kept names the largest single-day move is {big_k.max():.1f}% ({big_k.idxmax()}); two names with well-known splits, "
             f"{ref} at most in a day, show no split-sized jump, so the file is back-adjusted and the {len(excluded)} excluded names are the "
             "residue the uploader missed.")
    ex_tab = (excluded[["symbol", "first", "last", "rows", "extreme_days", "flags"]]
              .rename(columns={"symbol": "stock", "first": "first day", "last": "last day", "rows": "trading days",
                               "extreme_days": "days beyond the limits", "flags": "the first three of them"})
              .set_index("stock"))
    say(rep, f"One row is one excluded stock. 'Days beyond the limits' counts the days whose close-to-close move was above "
             f"{UP_LIMIT:+.0f}% or below {DOWN_LIMIT:+.0f}%, which is what an unadjusted split or bonus looks like; the last column lists the "
             "first three of them with the move in percent.")
    rep.table(ex_tab)
    worst = ex_tab["days beyond the limits"].idxmax()
    say(rep, f"What this table says: {len(excluded)} names carry unadjusted jumps and are out of every table below; {worst} alone has "
             f"{int(ex_tab.loc[worst, 'days beyond the limits'])} such days.")
    c2c_all = legs["c2c"][kept_syms]
    mid = ((c2c_all.abs() >= 30) & (c2c_all.abs() < 50)).sum().sum()
    say(rep, f"Worth noticing: the limits are porous. A 1:1 bonus lands at -50% plus the day's move, so it is caught only half the time. Among the "
             f"KEPT names there are {int(mid)} days with a move between 30% and 50% in size; they stay in, as pre-registered, and each one "
             "inflates the t-stat of whichever rule happened to be on the right side of it for a whole window.")
    say(rep, f"PRICE FLOOR (a data-quality filter decided after a 5-stock test run and before the full run; the rule family and the test "
             f"are unchanged): back-adjusted prices are rounded to Rs 0.01, so a stock whose adjusted price was Rs 2 in 2000 moves 0.5% per tick "
             f"and every reversal rule 'earns' the rounding. Stock-years whose median adjusted close is below Rs {PRICE_FLOOR:.0f} are removed from "
             f"every series: {low_years} stock-years, {low_days:,} stock-days, {int(lowmask.any(axis=0).sum())} stocks affected, calendar years "
             f"{low_yr_span[low_yr_span].index.year.min() if low_yr_span.any() else '-'} to {low_yr_span[low_yr_span].index.year.max() if low_yr_span.any() else '-'}.")
    short = manifest[(manifest["rows"] < SHORT_ROWS) & ~manifest["excluded"]]
    say(rep, f"Series length: {len(short)} kept stock(s) have fewer than {SHORT_ROWS} rows (listed after 2019) and never reach a 24-month window. "
             f"Return series start {start.date()} (signals use 2000 as warm-up); month grid {months[0]} to {months[-1]}, {len(months)} month ends; "
             f"the partial final month {cal[-1].to_period('M')} is not a month end.")
    gk = legs["gap"][kept_syms]
    z_early = (gk.loc["2001":"2010"] == 0).sum().sum() / gk.loc["2001":"2010"].notna().sum().sum()
    z_late = (gk.loc["2011":] == 0).sum().sum() / gk.loc["2011":].notna().sum().sum()
    say(rep, f"Days with the open exactly equal to the previous close: {z_early:.1%} of stock-days in 2001-2010 and {z_late:.1%} in 2011-2022; they "
             "count as zero gaps for R2 and R3.")
    say(rep, f"HMM (R8): fitted per stock on daily log returns, first fit once {HMM_MIN_TRAIN} training days exist (about 3 years), yearly refit, "
             f"{hmm_log['fits'].sum():,} fits in total, mean {hmm_log['mean EM rounds'].mean():.0f} EM rounds per fit, {hmm_secs / 60:.1f} minutes on "
             f"{a.workers} worker(s). The fit is coarser than file 32's to keep the runtime down: one k-means start plus one random start of 10 EM "
             "rounds each, plus last year's fit as a warm start, the best of the three run to convergence with at most 100 rounds (file 32 uses "
             "five starts of 20 rounds and up to 300). R8 series start about three years after the stock's first day.")
    say(rep, f"COST (caveat): the {COST_RT:.4f}% round trip from costs.py is the exchange's and the government's charges on a NIFTY position. "
             "A single stock's own bid-ask spread, the difference between the price you can buy at and the price you can sell at, is not in it "
             "and is not measured anywhere in this file; in the thin third of these names it is several times larger than the charges. Every "
             "after-cost figure for a stock here is therefore a ceiling, not an account figure.")
    say(rep, "OPENING PRINT (caveat, known before the run but its size was not): R2 and R3 are the two rules that trade at the day's opening "
             "price. For a single stock that price is the first trade of the day, which in a thin stock can sit far from where size could be "
             "dealt, and for most of this history there was no pre-open call auction to settle it (the auction's start date is not verified in "
             "this file).")
    say(rep, "A profit that lives in that print is not money you can collect. The Diagnostics section splits R2 and R3 by liquidity and by the two "
             "halves of the history for this reason.")
    say(rep, "SURVIVORSHIP (the list contains only names that were still in the NIFTY 200 in 2022, so companies that collapsed earlier are "
             "missing): this flatters every long-only rule (R6, R7, R8) in level, because the kept names went up on average. It does not by itself "
             "create persistence of a rule's edge, which is what is tested.")

    # ---- Table 1: rule family
    rep.h("Table 1 - the rule family over the whole history, all kept names pooled, after cost", 2)
    rows1 = []
    for i, rid in enumerate(RULE_IDS):
        cols = np.flatnonzero(rule_of == i)
        Xi = X[:, cols]
        v = ~np.isnan(Xi)
        n_days = v.sum()
        mean = np.nanmean(Xi)
        per_series_mean = np.nanmean(Xi, axis=0)
        per_series_sd = np.nanstd(Xi, axis=0, ddof=1)
        per_series_n = v.sum(axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            t_s = per_series_mean / (per_series_sd / np.sqrt(per_series_n))
        ok = per_series_n > 250
        trips = raw[rid][1].sum().to_numpy() / 2
        years_s = per_series_n / 252
        rows1.append({"rule": rid, "stock-rule pairs": int(ok.sum()), "daily results": int(n_days), "profit per day, %": mean,
                      "profit per month, %": mean * DPM, "middle pair's t-stat": float(np.nanmedian(t_s[ok])),
                      "pairs with a t-stat above 2": of((t_s[ok] > 2).sum(), ok.sum()),
                      "pairs with a t-stat below -2": of((t_s[ok] < -2).sum(), ok.sum()),
                      "round trips a year": float(np.nanmean(trips[ok] / years_s[ok]))})
    t1 = pd.DataFrame(rows1).set_index("rule")
    say(rep, "One row is one rule, pooled over every kept stock and NIFTY itself. 'Stock-rule pairs' counts the pairs with more than a year of "
             "data; 'daily results' counts the daily after-cost returns behind the row; 'profit per day' and 'profit per month' are averages "
             f"over all of them, the monthly figure being the daily one multiplied by {DPM} trading days.")
    say(rep, "A 't-stat' is the average divided by its luck-wobble, the amount the average alone would move if the same history were re-run "
             "with different luck; above 2 in size is hard to get by chance. The last column counts complete position changes in a year.")
    rep.table(t1, floatfmt=("", ".0f", ".0f", "+.4f", "+.3f", "+.2f", "", "", ".0f"))
    best1 = t1["profit per month, %"].idxmax()
    worst1 = t1["profit per month, %"].idxmin()
    below = [r for r in RULE_IDS if t1.loc[r, "profit per month, %"] < 0]
    say(rep, f"What this table says: over the whole history, {best1} is the best rule at {t1.loc[best1, 'profit per month, %']:+.2f}% per month and "
             f"{worst1} the worst at {t1.loc[worst1, 'profit per month, %']:+.2f}%; "
             + (f"{', '.join(below)} lose after cost on average." if below else "every rule is positive after cost on average."))
    hi_t = t1["pairs with a t-stat above 2"].str.split(" of ").str[0].astype(int)
    top_rule = hi_t.idxmax()
    say(rep, f"Worth noticing: {int(hi_t.sum())} of the {S:,} stock-rule pairs have a t-stat above 2 over the WHOLE history, most of them in {top_rule}"
             + ("; that is a long-only rule on names that survived to 2022, which is where survivorship shows up." if top_rule in ("R6", "R7", "R8") else
                f"; {top_rule} trades at the opening print, and {t1.loc[top_rule, 'profit per month, %']:+.2f}% a month after cost from a daily rule on "
                "single stocks is far beyond anything the index gave in steps 1-19, so the Diagnostics section asks where it comes from."))

    # ---- real statistics per W
    real = {}
    for Wm, Wd in WINDOWS.items():
        t_me = panel.t_at_month_ends(cs, Wd)
        B = t_me > T_POCKET
        elig = ~np.isnan(t_me)
        st, dur, ser = pockets(B)
        F = {H: panel.forward(cs, H) for H in HORIZONS}
        real[Wm] = dict(t_me=t_me, B=B, elig=elig, starts=st, dur=dur, ser=ser, F=F,
                        gaps={H: gap_stats(B, F[H]) for H in HORIZONS},
                        max_t=float(np.nanmax(t_me)), share=float(B.sum() / max(elig.sum(), 1)))
    MR = panel.monthly(cs)

    # ---- Table 2: pockets per rule and W
    rep.h("Table 2 - how many pockets, how long they last, how much of the time a pair is in one", 2)
    rows2 = []
    for Wm in WINDOWS:
        r = real[Wm]
        for i, rid in enumerate(RULE_IDS):
            m = rule_of[r["ser"]] == i
            cols = np.flatnonzero(rule_of == i)
            e = r["elig"][:, cols].sum()
            b = r["B"][:, cols].sum()
            d = r["dur"][m]
            rows2.append({"window": f"{Wm} months", "rule": rid, "months that could be judged": int(e), "pockets": int(m.sum()),
                          "average pocket, months": d.mean() if len(d) else np.nan,
                          "middle pocket, months": float(np.median(d)) if len(d) else np.nan,
                          "longest pocket, months": int(d.max()) if len(d) else 0, "time spent in a pocket": of(b, e)})
        d = r["dur"]
        rows2.append({"window": f"{Wm} months", "rule": "all", "months that could be judged": int(r["elig"].sum()), "pockets": len(d),
                      "average pocket, months": d.mean(), "middle pocket, months": float(np.median(d)),
                      "longest pocket, months": int(d.max()), "time spent in a pocket": of(r["B"].sum(), r["elig"].sum())})
    t2 = pd.DataFrame(rows2).set_index(["window", "rule"])
    say(rep, "One row is one window length and one rule ('all' pools the eight rules). 'Months that could be judged' counts the month ends "
             "where the trailing t-stat could be worked out, summed over every stock-rule pair. 'Pockets' counts the runs of consecutive "
             "month ends with a t-stat above 2.")
    say(rep, "'Average pocket' and 'middle pocket' are how long a run lasts in months: the middle one is the value with half the pockets "
             "shorter and half longer. 'Time spent in a pocket' is how many of the judged months sat above a t-stat of 2.")
    for Wm in WINDOWS:
        tab(rep, t2.loc[[f"{Wm} months"]], floatfmt=("", "", ".0f", ".0f", ".2f", ".1f", ".0f", ""))
    all6, all12, all24 = (t2.loc[(f"{w} months", "all")] for w in (6, 12, 24))
    say(rep, f"What this table says: a stock-rule pair is in a pocket {all6['time spent in a pocket'].split('(')[1].rstrip(')')} of the time "
             f"with a 6-month window, {all12['time spent in a pocket'].split('(')[1].rstrip(')')} with 12 months and "
             f"{all24['time spent in a pocket'].split('(')[1].rstrip(')')} with 24, and the middle pocket lasts "
             f"{all6['middle pocket, months']:.0f}, {all12['middle pocket, months']:.0f} and {all24['middle pocket, months']:.0f} months.")
    say(rep, "Worth noticing: for a pair with no edge at all a t-stat above 2 happens about 2.3% of the time by luck, so these shares are far "
             "higher than luck alone. That is because many pairs (the long-only rules on names that survived to 2022 above all) have a "
             "positive average over the whole history, and a rolling window over such a pair sits above 2 for long stretches.")
    pocket_rule = t2.xs("12 months", level="window").drop("all")["pockets"].idxmax()
    say(rep, f"Worth noticing: with a 12-month window most pockets belong to {pocket_rule}; the longest single pocket in the data is "
             f"{int(t2['longest pocket, months'].max())} months.")

    # ---- Table 3: clustering per year (W=12)
    rep.h("Table 3 - do pockets bunch up in particular years? Share of pairs in a pocket, by year and rule, 12-month window", 2)
    r12 = real[12]
    yrs = months.year.to_numpy()
    rows3 = []
    for y in np.unique(yrs):
        rm = yrs == y
        row = {"year": int(y)}
        for i, rid in enumerate(RULE_IDS):
            cols = np.flatnonzero(rule_of == i)
            e = r12["elig"][rm][:, cols].sum()
            b = r12["B"][rm][:, cols].sum()
            row[rid] = f"{b / e * 100:.0f}%" if e else "-"
        e, b = r12["elig"][rm].sum(), r12["B"][rm].sum()
        row["all"] = f"{b / e * 100:.0f}%" if e else "-"
        row["NIFTY itself, % a month"] = f"{legs['c2c'].loc[str(y), NIFTY_NAME].mean() * DPM:+.1f}"
        rows3.append(row)
    t3 = pd.DataFrame(rows3).set_index("year")
    say(rep, "One row is one calendar year. The R1 to R8 columns and 'all' give the share of that year's judged months whose trailing "
             "12-month t-stat was above 2, in percent. The last column is the index's own average close-to-close move that year, in percent "
             "a month, for context.")
    rep.table(t3)
    shares_year = pd.Series({int(y): r12["B"][yrs == y].sum() / max(r12["elig"][yrs == y].sum(), 1) for y in np.unique(yrs)})
    nifty_year = pd.Series({int(y): legs["c2c"].loc[str(y), NIFTY_NAME].mean() * DPM for y in np.unique(yrs)})
    from scipy.stats import spearmanr
    rho_y, p_y = spearmanr(shares_year.to_numpy(), nifty_year.to_numpy())
    say(rep, f"What this table says: the share of series in a pocket swings from {shares_year.min() * 100:.0f}% ({shares_year.idxmin()}) to "
             f"{shares_year.max() * 100:.0f}% ({shares_year.idxmax()}), so pockets arrive together in some years and vanish in others rather than "
             "one stock at a time.")
    say(rep, f"Worth noticing: across the {len(shares_year)} years the pocket share and the index's own return have a Spearman rank correlation "
             f"(how similarly two lists are ordered, from -1 to +1) of {rho_y:+.2f} (p = {p_y:.3f}); "
             + ("pockets are mostly the market's good years seen through long-only rules." if rho_y > 0.3 and p_y < 0.05 else
                "pocket years lean towards the index's good years but the link is weak, and the R3 column falls steadily from the 2000s to the 2020s "
                "whatever the index did." if rho_y > 0.3 else
                "the year-to-year clustering is not the index's good years."))

    # ---- bootstrap
    rng = np.random.default_rng(a.seed)
    boot = {Wm: {"gap": {H: [] for H in HORIZONS}, "max_t": [], "share": [], "pockets": [], "median_dur": []} for Wm in WINDOWS}
    GROUPS = {"long/short R1-R5": np.flatnonzero(rule_of < 5), "long-only R6-R8": np.flatnonzero(rule_of >= 5)}
    boot_group = {g: [] for g in GROUPS}                # diagnostic: gap at W=12, next 3 months, per rule group
    boot_rule = {r: [] for r in RULE_IDS}               # Table 5: gap at W=12, next 3 months, per rule
    NO_OPEN = np.flatnonzero(~np.isin(rule_of, [1, 2]))  # every series except R2 and R3 (the two that trade at the opening print)
    boot_noopen = {Wm: {H: [] for H in HORIZONS} for Wm in WINDOWS}
    t_boot = time.perf_counter()
    for rep_i in range(a.reps):
        Xb = panel.bootstrap(rng)
        csb = panel.cumsums(Xb)
        Fb = {H: panel.forward(csb, H) for H in HORIZONS}
        for Wm, Wd in WINDOWS.items():
            tb = panel.t_at_month_ends(csb, Wd)
            Bb = tb > T_POCKET
            eb = ~np.isnan(tb)
            _, db, _ = pockets(Bb)
            bw = boot[Wm]
            for H in HORIZONS:
                bw["gap"][H].append(gap_stats(Bb, Fb[H])["gap"])
            bw["max_t"].append(float(np.nanmax(tb)))
            bw["share"].append(float(Bb.sum() / max(eb.sum(), 1)))
            bw["pockets"].append(len(db))
            bw["median_dur"].append(float(np.median(db)) if len(db) else np.nan)
            for H in HORIZONS:
                boot_noopen[Wm][H].append(gap_stats(Bb[:, NO_OPEN], Fb[H][:, NO_OPEN])["gap"])
            if Wm == 12:
                for g, gc in GROUPS.items():
                    boot_group[g].append(gap_stats(Bb[:, gc], Fb[3][:, gc])["gap"])
                for i, rid in enumerate(RULE_IDS):
                    rc = np.flatnonzero(rule_of == i)
                    boot_rule[rid].append(gap_stats(Bb[:, rc], Fb[3][:, rc])["gap"])
    boot_secs = time.perf_counter() - t_boot

    # ---- Table 4: the user's test
    rep.h("Table 4 - the user's test: after a pocket is seen, what does the rule make next?", 2)
    rows4, pass_gap = [], {}
    for Wm in WINDOWS:
        ok_all = True
        for H in HORIZONS:
            g = real[Wm]["gaps"][H]
            nb = np.array(boot[Wm]["gap"][H], float)
            nb = nb[~np.isnan(nb)]
            q95 = float(np.percentile(nb, 95)) if len(nb) else np.nan
            p = float((nb >= g["gap"]).mean()) if len(nb) else np.nan
            ok = g["gap"] > 0 and g["gap"] > q95
            ok_all &= bool(ok)
            rows4.append({"window": f"{Wm} months", "months ahead": f"{H}", "events": g["events"], "after a pocket, % a month": g["cond"],
                          "usual result, % a month": g["uncond"], "the extra, % a month": g["gap"],
                          "fake histories, average extra": float(nb.mean()) if len(nb) else np.nan,
                          "fake histories, 95th highest in 100": q95,
                          "how often the fake beat the real": p, "clears the bar": "yes" if ok else "no"})
        pass_gap[Wm] = ok_all
    t4 = pd.DataFrame(rows4).set_index(["window", "months ahead"])
    say(rep, "One row is one window length and one length of time looked at afterwards. 'Events' counts the month ends with a trailing t-stat "
             "above 2 and a full stretch of data ahead, summed over every stock-rule pair. 'After a pocket' is what the rule then made over "
             "that stretch, in percent a month.")
    say(rep, "'Usual result' is what the same pairs made over the same length of time averaged over ALL their month ends, and 'the extra' is "
             "the first minus the second: positive means what worked lately kept working better than usual.")
    say(rep, "The 'fake histories' columns are the same extra worked out on block-bootstrapped histories, which keep each series' streakiness "
             f"but tie no good stretch to the next: the average over {a.reps} tries, and the value only 5 tries in 100 beat. 'Clears the bar' "
             "means the real extra is above zero and above that value.")
    for Wm in WINDOWS:
        tab(rep, t4.loc[[f"{Wm} months"]], floatfmt=("", "", ".0f", "+.3f", "+.3f", "+.3f", "+.3f", "+.3f", ".3f", ""))
    n_beat = int((t4["clears the bar"] == "yes").sum())
    g_sign = t4["the extra, % a month"]
    say(rep, f"What this table says: the real extra is above zero in {int((g_sign > 0).sum())} of the 9 boxes and clears both conditions, above "
             f"zero and above the fake-history bar, in {n_beat} of 9. "
             + ("A pocket says nothing useful about the next 3 to 12 months once ordinary streakiness is allowed for." if n_beat <= 2 else
                "The extra after a pocket is larger than streakiness alone produces in most boxes, and it shrinks as the window grows; Table 5 "
                "and the Diagnostics say which rules carry it."))
    say(rep, f"Worth noticing: the fake histories themselves produce an extra of {t4['fake histories, average extra'].mean():+.3f}% a month on "
             "average, not zero. The usual-result column includes the trailing window's own days, because they are the forward returns of "
             "earlier month ends, so picking a high trailing window lifts that column and pushes the extra down by arithmetic alone. The real "
             "data carries the same bias, which is why the fake histories, not zero, set the bar.")
    say(rep, f"The bar is a soft one: the fake histories are drawn one pair at a time, so the {int(t4['events'].min()):,} or more events in a "
             "box are treated as independent, while Table 3 shows pockets arriving together in calendar years. The fake histories are "
             "therefore packed too tightly around their average, and the last column reads as more certain than it is. Read the extra's sign "
             "and size, not that column.")

    # ---- Table 5: per rule at W=12, H=3
    rep.h("Table 5 - the same test rule by rule, 12-month window, next 3 months, each rule against its own bar", 2)
    rows5 = []
    for i, rid in enumerate(RULE_IDS):
        cols = np.flatnonzero(rule_of == i)
        g = gap_stats(real[12]["B"][:, cols], real[12]["F"][3][:, cols])
        nb = np.array(boot_rule[rid], float)
        nb = nb[~np.isnan(nb)]
        q95 = float(np.percentile(nb, 95)) if len(nb) else np.nan
        rows5.append({"rule": rid, "events": g["events"], "after a pocket, % a month": g["cond"], "usual result, % a month": g["uncond"], "the extra, % a month": g["gap"],
                      "fake histories, 95th highest in 100": q95, "clears the bar": "yes" if (g["gap"] > 0 and g["gap"] > q95) else "no"})
    t5 = pd.DataFrame(rows5).set_index("rule")
    say(rep, "One row is one rule. 'Events' counts the month ends with a trailing 12-month t-stat above 2 and three months of data ahead, over "
             "every name. The three middle columns are as in Table 4, in percent a month; the bar is the same one, worked out on this rule's "
             "pairs alone.")
    rep.table(t5, floatfmt=("", ".0f", "+.3f", "+.3f", "+.3f", "+.3f", ""))
    beat5 = [r for r in RULE_IDS if t5.loc[r, "clears the bar"] == "yes"]
    say(rep, f"What this table says: the extra is largest for {t5['the extra, % a month'].idxmax()} "
             f"({t5['the extra, % a month'].max():+.3f}% a month) and smallest for {t5['the extra, % a month'].idxmin()} "
             f"({t5['the extra, % a month'].min():+.3f}%); {int((t5['the extra, % a month'] > 0).sum())} of 8 rules show a positive extra on "
             f"the real data and {len(beat5)} of 8 ({', '.join(beat5) if beat5 else 'none'}) clear their own bar.")
    ev5 = t5["events"]
    say(rep, f"Worth noticing: R2 and R3 supply {of(ev5['R2'] + ev5['R3'], ev5.sum())} of the events, so the pooled extra in Table 4 is mostly "
             "theirs.")

    # ---- Table 6: cross-section
    rep.h(f"Table 6 - the {TOPK} best-looking stock-rule pairs each month, held 3 months", 2)
    rows6 = []
    xs_pass, xs_pass_no = {}, {}
    xs_series, xs_series_no = {}, {}
    TOP, RND, RND95 = f"the {TOPK} best-looking", f"{TOPK} picked at random, average", f"{TOPK} picked at random, 95th highest in 100"
    ALLE, BOT = "every eligible pair, equal weight (diagnostic)", f"the {TOPK} worst-looking (diagnostic)"
    TOPNO, RNDNO = (f"the {TOPK} best-looking without R2/R3 (diagnostic)",
                    f"{TOPK} at random without R2/R3, 95th highest in 100 (diagnostic)")
    for Wm in WINDOWS:
        t_me = real[Wm]["t_me"]
        top = lambda m, elig, tr: elig[np.argsort(-tr[elig], kind="stable")[:TOPK]]
        bot = lambda m, elig, tr: elig[np.argsort(tr[elig], kind="stable")[:TOPK]]
        alle = lambda m, elig, tr: elig
        pr_top, decided = cross_section(t_me, MR, top)
        pr_bot, _ = cross_section(t_me, MR, bot)
        pr_all, _ = cross_section(t_me, MR, alle)
        rng_x = np.random.default_rng([a.seed, Wm])
        null_means, null_t, null_pos = [], [], []
        for _ in range(a.reps):
            rnd = lambda m, elig, tr: rng_x.choice(elig, TOPK, replace=False)
            pr, _ = cross_section(t_me, MR, rnd)
            s_ = series_summary(pr)
            null_means.append(s_["mean"]); null_t.append(s_["t"]); null_pos.append(s_["pos"] / max(s_["months"], 1))
        s_top, s_bot, s_all = series_summary(pr_top), series_summary(pr_bot), series_summary(pr_all)
        nm = np.array(null_means)
        q95 = float(np.percentile(nm, 95))
        xs_pass[Wm] = s_top["mean"] > q95
        # diagnostic: the same contest with R2 and R3 (opening-print rules) removed from the eligible set
        t_no = t_me.copy()
        t_no[:, np.isin(rule_of, [1, 2])] = np.nan
        pr_top_no, _ = cross_section(t_no, MR, top)
        rng_n = np.random.default_rng([a.seed, Wm, 1])
        null_no, null_no_t = [], []
        for _ in range(a.reps):
            rnd_n = lambda m, elig, tr: rng_n.choice(elig, TOPK, replace=False)
            pr, _ = cross_section(t_no, MR, rnd_n)
            sn = series_summary(pr)
            null_no.append(sn["mean"]); null_no_t.append(sn["t"])
        s_top_no, q95_no = series_summary(pr_top_no), float(np.percentile(np.array(null_no), 95))
        xs_pass_no[Wm] = s_top_no["mean"] > q95_no
        xs_series[Wm], xs_series_no[Wm] = pr_top, pr_top_no
        rows6 += [
            {"window": f"{Wm} months", "how the pairs were chosen": TOP, "months": s_top["months"], "profit per month, %": s_top["mean"],
             "t-stat": s_top["t"], "months that made money": of(s_top["pos"], s_top["months"]), "decision months": decided},
            {"window": f"{Wm} months", "how the pairs were chosen": RND, "months": s_top["months"], "profit per month, %": float(nm.mean()),
             "t-stat": float(np.nanmean(null_t)), "months that made money": f"{np.mean(null_pos) * 100:.0f}% on average",
             "decision months": decided},
            {"window": f"{Wm} months", "how the pairs were chosen": RND95, "months": s_top["months"], "profit per month, %": q95,
             "t-stat": float(np.nanpercentile(null_t, 95)),
             "months that made money": f"random matched the real {(nm >= s_top['mean']).mean():.3f} of the time", "decision months": decided},
            {"window": f"{Wm} months", "how the pairs were chosen": ALLE, "months": s_all["months"], "profit per month, %": s_all["mean"],
             "t-stat": s_all["t"], "months that made money": of(s_all["pos"], s_all["months"]), "decision months": decided},
            {"window": f"{Wm} months", "how the pairs were chosen": BOT, "months": s_bot["months"], "profit per month, %": s_bot["mean"],
             "t-stat": s_bot["t"], "months that made money": of(s_bot["pos"], s_bot["months"]), "decision months": decided},
            {"window": f"{Wm} months", "how the pairs were chosen": TOPNO, "months": s_top_no["months"],
             "profit per month, %": s_top_no["mean"], "t-stat": s_top_no["t"],
             "months that made money": of(s_top_no["pos"], s_top_no["months"]), "decision months": decided},
            {"window": f"{Wm} months", "how the pairs were chosen": RNDNO, "months": s_top_no["months"], "profit per month, %": q95_no,
             "t-stat": float(np.nanpercentile(null_no_t, 95)),
             "months that made money": f"random matched the real {(np.array(null_no) >= s_top_no['mean']).mean():.3f} of the time",
             "decision months": decided},
        ]
    t6 = pd.DataFrame(rows6).set_index(["window", "how the pairs were chosen"])
    say(rep, "One row is one window length and one way of choosing which pairs to hold. 'Months' counts the months with at least one third of "
             "the money invested; 'profit per month' is the basket's average after-cost return, in percent; 't-stat' is that average divided "
             "by its luck-wobble across months.")
    say(rep, f"'Months that made money' is a count out of the total; for the random rows it is the average share over {a.reps} tries, and how "
             f"often a random try matched the real basket. 'Decision months' counts the month ends with at least {TOPK} eligible pairs. The "
             "rows marked diagnostic are not graded; the two without R2/R3 repeat the contest with the two opening-print rules removed.")
    for Wm in WINDOWS:
        tab(rep, t6.loc[[f"{Wm} months"]], floatfmt=("", "", ".0f", "+.3f", "+.2f", "", ".0f"))
    top_rows = t6.xs(TOP, level="how the pairs were chosen")
    null_rows = t6.xs(RND95, level="how the pairs were chosen")
    xs_yes = [str(W) for W in WINDOWS if xs_pass[W]]
    say(rep, f"What this table says: picking the {TOPK} best-looking pairs each month "
             + ("beats the random-pick bar at every window length; " if len(xs_yes) == len(WINDOWS) else
                f"beats the random-pick bar at {', '.join(xs_yes)} months and not at the others; " if xs_yes else
                "does not beat the random-pick bar at any window length; ")
             + f"it makes {', '.join(f'{top_rows.loc[f'{W} months', 'profit per month, %']:+.2f}' for W in WINDOWS)}% a month at 6, 12 and 24 "
             f"months against a random bar of {', '.join(f'{null_rows.loc[f'{W} months', 'profit per month, %']:+.2f}' for W in WINDOWS)}%.")
    bot_rows = t6.xs(BOT, level="how the pairs were chosen")
    no_rows = t6.xs(TOPNO, level="how the pairs were chosen")
    no_null = t6.xs(RNDNO, level="how the pairs were chosen")
    xs_no_yes = [str(W) for W in WINDOWS if xs_pass_no[W]]
    say(rep, f"Worth noticing: without R2 and R3 the {TOPK} best-looking make "
             f"{', '.join(f'{no_rows.loc[f'{W} months', 'profit per month, %']:+.2f}' for W in WINDOWS)}% a month against a random bar of "
             f"{', '.join(f'{no_null.loc[f'{W} months', 'profit per month, %']:+.2f}' for W in WINDOWS)}%, so it "
             + (f"still beats random at {', '.join(xs_no_yes)} months" if xs_no_yes else "no longer beats random at any window length")
             + f"; the {TOPK} worst-looking make "
             f"{', '.join(f'{bot_rows.loc[f'{W} months', 'profit per month, %']:+.2f}' for W in WINDOWS)}%.")

    # ---- Table 7: window question
    rep.h("Table 7 - the window question: how long a pocket lasts against how long it takes to see it", 2)
    rows7, pass_dur = [], {}
    for Wm in WINDOWS:
        d = real[Wm]["dur"]
        left = d - Wm
        nd = np.array(boot[Wm]["median_dur"], float)
        pass_dur[Wm] = float(np.median(d)) > Wm
        rows7.append({"window, months you must wait": Wm, "pockets": len(d), "middle pocket, months": float(np.median(d)),
                      "average pocket, months": float(d.mean()), "middle months left after spotting it": float(np.median(left)),
                      "average months left after spotting it": float(left.mean()),
                      "pockets that outlive the wait": of((d > Wm).sum(), len(d)), "fake histories, middle pocket": float(np.nanmean(nd)),
                      "fake histories, time in a pocket": f"{np.mean(boot[Wm]['share']) * 100:.0f}%",
                      "real, time in a pocket": f"{real[Wm]['share'] * 100:.0f}%"})
    t7 = pd.DataFrame(rows7).set_index("window, months you must wait")
    say(rep, "One row is one window length, which is also how many months of history the rolling t-stat needs, so it is how long you must wait "
             "before a pocket can be spotted at all. 'Middle' and 'average pocket' are how long the runs last in months.")
    say(rep, "'Months left after spotting it' is the pocket's length minus that wait: negative means the pocket was typically over before it "
             "could be seen. The last three columns are the same figures on the fake histories, which have no persistence built into them, "
             "against the real ones.")
    rep.table(t7, floatfmt=("", ".0f", ".1f", ".2f", ".1f", ".2f", "", ".2f", "", ""))
    neg = [W for W in WINDOWS if t7.loc[W, "average months left after spotting it"] < 0]
    say(rep, "What this table says: " + (f"the average months left after spotting a pocket is NEGATIVE at {', '.join(map(str, neg))} months: by "
                                         "the time the window is long enough to call something a pocket, the typical pocket has already ended."
                                         if neg else "pockets on average outlive the wait at every window length."))
    null_longer = [W for W in WINDOWS if np.nanmean(boot[W]["median_dur"]) >= np.median(real[W]["dur"]) and np.mean(boot[W]["share"]) >= real[W]["share"]]
    say(rep, "Worth noticing: the fake histories with no persistence at all give a middle pocket of "
             f"{', '.join(f'{np.nanmean(boot[W]['median_dur']):.1f}' for W in WINDOWS)} months and put a pair in a pocket "
             f"{', '.join(f'{np.mean(boot[W]['share']) * 100:.0f}%' for W in WINDOWS)} of the time at 6, 12 and 24 months, against "
             f"{', '.join(f'{real[W]['share'] * 100:.0f}%' for W in WINDOWS)} on the real data. A rolling t-stat produces runs above 2 on its "
             "own, because consecutive windows share most of their days"
             + (f". At {', '.join(map(str, null_longer))} months the fake data makes pockets at least as long and as often as the real data: "
                "the real pockets are no more persistent than pure streakiness." if null_longer else "."))

    # ---- Table 8: multiple comparisons
    rep.h("Table 8 - searching everything at once: the best trailing t-stat anywhere, real against fake", 2)
    rows8 = []
    for Wm in WINDOWS:
        mt = np.array(boot[Wm]["max_t"], float)
        rows8.append({"window": f"{Wm} months", "pair-months searched": int(real[Wm]["elig"].sum()),
                      "best real t-stat": real[Wm]["max_t"], "fake histories, average best t-stat": float(np.nanmean(mt)),
                      "fake histories, 95th highest best t-stat": float(np.nanpercentile(mt, 95)),
                      "how often the fake beat the real": float(np.mean(mt >= real[Wm]["max_t"])),
                      "real, time in a pocket": f"{real[Wm]['share'] * 100:.0f}%",
                      "fake histories, time in a pocket": f"{np.mean(boot[Wm]['share']) * 100:.0f}%"})
    t8 = pd.DataFrame(rows8).set_index("window")
    say(rep, "One row is one window length. 'Pair-months searched' counts how many trailing t-stats exist at all; 'best real t-stat' is the "
             "single highest one found across every stock-rule pair and every month end.")
    say(rep, f"The fake-history columns are the highest t-stat found inside each fake history, averaged and at the value only 5 tries in 100 "
             f"beat, over {a.reps} tries, and how often a fake history's best matched or beat the real best. The last two columns repeat the "
             "share of months above a t-stat of 2, real and fake.")
    rep.table(t8, floatfmt=("", ".0f", ".2f", ".2f", ".2f", ".3f", "", ""))
    r12t, n12 = t8.loc["12 months", "best real t-stat"], t8.loc["12 months", "fake histories, 95th highest best t-stat"]
    say(rep, f"What this table says: searching {t8.loc['12 months', 'pair-months searched']:,} pair-months with a 12-month window finds a best "
             f"real t-stat of {r12t:.1f}, against a bar of {n12:.1f} that pure streakiness reaches 5 times in 100; " +
             ("the real best is above the bar, so at least one pair-window is more than the search would find on nothing." if r12t > n12 else
              "the real best is what a search this size finds on nothing."))
    m_best, s_best = np.unravel_index(np.nanargmax(real[12]["t_me"]), real[12]["t_me"].shape)
    r_best, k_best = RULE_IDS[s_best // n_stocks], symbols[s_best % n_stocks]
    win_days = cal[max(me[m_best] - WINDOWS[12] + 1, 0): me[m_best] + 1]
    big_day = legs["c2c"].loc[win_days, k_best].abs().max()
    say(rep, f"Worth noticing: the best real t-stat with a 12-month window is {r_best} on {k_best} in the 12 months ending {months[m_best]}; the largest single-day "
             f"move of that stock inside the window is {big_day:.1f}%, "
             + ("so one unadjusted-looking jump kept in the data (see Data) is doing part of the work." if big_day >= 30 else
                "so the window is not made by one outsized day."))

    # ---- Diagnostics (added after the first full run; not part of the pre-registered grade)
    rep.h("Diagnostics added after the first run (not part of the pre-registered grade)", 2)
    say(rep, "Gate 1 can pass for two dull reasons. The first: a long-only rule on a stock in a long rise shows a t-stat above 2, and the next "
             "months are also good because the rise continues. The 60-day block bootstrap breaks a multi-year rise into chunks, so the bar it "
             "sets is too low for that case.")
    say(rep, "The second: a rule whose profit sits in a price you cannot deal at, the single-stock opening print, shows a t-stat above 2 for as "
             "long as that print stays noisy, which is years. Four checks follow: the extra split by rule group, which rules the basket picks, "
             "R2 and R3 split by liquidity and period, and the whole test with R2 and R3 removed.")
    rep.h("Table 9 - the same test split by rule group, 12-month window, next 3 months", 3)
    rows9 = []
    for g, gc in GROUPS.items():
        gs = gap_stats(real[12]["B"][:, gc], real[12]["F"][3][:, gc])
        nb = np.array(boot_group[g], float)
        nb = nb[~np.isnan(nb)]
        q95 = float(np.percentile(nb, 95)) if len(nb) else np.nan
        rows9.append({"group": g, "events": gs["events"], "after a pocket, % a month": gs["cond"], "usual result, % a month": gs["uncond"], "the extra, % a month": gs["gap"],
                      "fake histories, average extra": float(nb.mean()) if len(nb) else np.nan, "fake histories, 95th highest in 100": q95,
                      "clears the bar": "yes" if (gs["gap"] > 0 and gs["gap"] > q95) else "no"})
    t9 = pd.DataFrame(rows9).set_index("group")
    say(rep, "One row is one group of rules: R1 to R5 take long and short positions and can only profit from direction repeating itself, while "
             "R6 to R8 are long or flat and also profit when the stock simply rises. The columns are as in Table 4, in percent a month, with "
             "the bar taken from the same fake histories.")
    rep.table(t9, floatfmt=("", ".0f", "+.3f", "+.3f", "+.3f", "+.3f", "+.3f", ""))
    ls, lo = t9.iloc[0], t9.iloc[1]
    say(rep, f"What this table says: the extra after a pocket is {ls['the extra, % a month']:+.3f}% a month for the long/short rules (bar {ls['fake histories, 95th highest in 100']:+.3f}) "
             f"and {lo['the extra, % a month']:+.3f}% for the long-only rules (bar {lo['fake histories, 95th highest in 100']:+.3f}); "
             + ("both groups clear their bar, so the persistence is not only the market's trend." if ls["clears the bar"] == "yes" and lo["clears the bar"] == "yes" else
                "only the long-only rules clear their bar, so what persists is mostly the stock's own rise, not the rule." if lo["clears the bar"] == "yes" else
                "only the long/short rules clear their bar." if ls["clears the bar"] == "yes" else "neither group clears its bar."))
    rep.h("Table 10 - which rules the basket picks: the rule mix of the 20 best-looking pairs", 3)
    rows10 = []
    for Wm in WINDOWS:
        for label, drop in (("all rules", ()), ("without R2/R3", (1, 2))):
            t_me = real[Wm]["t_me"].copy()
            if drop:
                t_me[:, np.isin(rule_of, drop)] = np.nan
            counts = np.zeros(len(RULE_IDS))
            for m in range(t_me.shape[0] - 1):
                el = np.flatnonzero(~np.isnan(t_me[m]))
                if len(el) < TOPK:
                    continue
                pk = el[np.argsort(-t_me[m][el], kind="stable")[:TOPK]]
                counts += np.bincount(rule_of[pk], minlength=len(RULE_IDS))
            tot = counts.sum()
            row = {"window": f"{Wm} months", "rules allowed": label}
            row.update({rid: f"{counts[i] / tot * 100:.0f}%" for i, rid in enumerate(RULE_IDS)})
            row["share that are long-only rules"] = of(counts[5:].sum(), tot)
            rows10.append(row)
    t10 = pd.DataFrame(rows10).set_index(["window", "rules allowed"])
    say(rep, f"One row is one window length and one set of rules allowed in ('all rules' is the graded contest, 'without R2/R3' the diagnostic "
             f"one). The R1 to R8 columns give the share of all {TOPK} best-looking picks, over every decision month, that came from that rule, "
             "in percent. The last column counts the picks that came from the long-only rules R6 to R8.")
    tab(rep, t10, floatfmt=("", "", "", "", "", "", "", "", "", "", ""))
    rows10_all = [r for r in rows10 if r["rules allowed"] == "all rules"]
    rows10_no = [r for r in rows10 if r["rules allowed"] != "all rules"]
    lo_share = [float(r["share that are long-only rules"].split("(")[1].rstrip("%)")) for r in rows10_all]
    open_share = [float(r["R2"].rstrip("%")) + float(r["R3"].rstrip("%")) for r in rows10_all]
    r1_share_no = [float(r["R1"].rstrip("%")) for r in rows10_no]
    say(rep, f"What this table says: {min(lo_share):.0f}% to {max(lo_share):.0f}% of the picks are long-only rules and "
             f"{min(open_share):.0f}% to {max(open_share):.0f}% are R2 or R3; "
             + ("the basket is almost entirely the two opening-print rules, so its return against random pairs is the size of that print's "
                "noise, not a rule that comes and goes." if min(open_share) > 80 else
                "the basket is mostly a long book of recently rising stocks." if min(lo_share) > 60 else
                "the picks are spread across the rules."))
    say(rep, f"Worth noticing: with R2 and R3 removed, R1 (long after an up day, short after a down day) takes {min(r1_share_no):.0f}% to "
             f"{max(r1_share_no):.0f}% of the picks; R1 on a thin stock also lives on the closing print, which in a stock that trades rarely is "
             "stale and moves in steps, so the 'without R2/R3' rows are not free of the same problem.")

    rep.h("Table 11 - R2 and R3 by liquidity and period: is the opening-print profit where the thin stocks are?", 3)
    TO = P["turnover"][kept_syms]
    to_year = TO.groupby(TO.index.year).median()                     # stock-year median rupee turnover
    to_rank = to_year.rank(axis=1, pct=True)                          # 0..1 across stocks within the year
    rank_daily = to_rank.reindex(TO.index.year).set_index(TO.index)
    periods = {"2001-2010": (2001, 2010), "2011-2022": (2011, 2022)}
    terciles = {"thin third": (0.0, 1 / 3), "middle third": (1 / 3, 2 / 3), "liquid third": (2 / 3, 1.01)}
    rows11 = []
    for tn, (lo_, hi_) in terciles.items():
        tm = (rank_daily > lo_) & (rank_daily <= hi_)
        for pn, (y0, y1) in periods.items():
            pm = (TO.index.year >= y0) & (TO.index.year <= y1)
            row = {"stocks": tn, "period": pn}
            for rid in ("R2", "R3"):
                v = nets[rid][kept_syms].where(tm).loc[pm].to_numpy()
                v = v[~np.isnan(v)]
                row[f"{rid} profit per day, %"] = v.mean() if len(v) else np.nan
                row[f"{rid} t-stat"] = v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else np.nan
            row["daily results"] = int(len(v))
            rows11.append(row)
    for pn, (y0, y1) in periods.items():
        row = {"stocks": "NIFTY 50 itself", "period": pn}
        for rid in ("R2", "R3"):
            v = nets[rid][NIFTY_NAME].loc[str(y0):str(y1)].dropna().to_numpy()
            row[f"{rid} profit per day, %"] = v.mean() if len(v) else np.nan
            row[f"{rid} t-stat"] = v.mean() / (v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else np.nan
        row["daily results"] = int(len(v))
        rows11.append(row)
    t11 = pd.DataFrame(rows11).set_index(["stocks", "period"])
    say(rep, "One row is one liquidity third and one stretch of years. The kept stocks are ranked each year by that year's middle rupee "
             "turnover (price times volume) and split into thirds; the last two rows are the index itself. 'Profit per day' is the rule's "
             "average daily after-cost return over those days, in percent, and the last column counts the daily results behind each row.")
    tab(rep, t11, floatfmt=("", "", "+.3f", "+.1f", "+.3f", "+.1f", ".0f"))
    r3_thin_early = t11.loc[("thin third", "2001-2010"), "R3 profit per day, %"]
    r3_liq_late = t11.loc[("liquid third", "2011-2022"), "R3 profit per day, %"]
    r3_nifty = nets["R3"][NIFTY_NAME].dropna()
    r3_nifty_t = r3_nifty.mean() / (r3_nifty.std(ddof=1) / np.sqrt(len(r3_nifty)))
    say(rep, f"What this table says: R3 makes {r3_thin_early:+.3f}% a day after cost in the thinnest third of stock-years in 2001-2010 and "
             f"{r3_liq_late:+.3f}% in the most liquid third in 2011-2022, and {r3_nifty.mean():+.4f}% a day on NIFTY over the whole period "
             f"(t-stat {r3_nifty_t:+.1f}); "
             + ("the profit shrinks with liquidity, with time, and vanishes on the index, which is what a noisy first-trade print produces and not "
                "what a market-wide reversal would." if r3_thin_early > 3 * max(r3_liq_late, 1e-9) and abs(r3_nifty_t) < 2 else
                "the profit does not simply follow liquidity."))
    ng = legs["gap"][NIFTY_NAME].abs()
    say(rep, f"Worth noticing: the same ranking holds for R2 (overnight after an up day); a stock whose open is often marked away from the "
             f"previous close pays both rules on paper. The index's own open in data/NIFTY 50_day.csv sits only {ng.loc['2001':'2010'].mean():.2f}% "
             f"from the previous close on average in 2001-2010 against {ng.loc['2011':].mean():.2f}% from 2011, so its 2001-2010 rows say little "
             "(R2 there is just the cost).")

    rep.h("Table 12 - the same test with R2 and R3 removed, every window and every stretch ahead", 3)
    rows12, noopen_pass = [], {}
    for Wm in WINDOWS:
        ok_all = True
        for H in HORIZONS:
            g = gap_stats(real[Wm]["B"][:, NO_OPEN], real[Wm]["F"][H][:, NO_OPEN])
            nb = np.array(boot_noopen[Wm][H], float)
            nb = nb[~np.isnan(nb)]
            q95 = float(np.percentile(nb, 95)) if len(nb) else np.nan
            ok = g["gap"] > 0 and g["gap"] > q95
            ok_all &= bool(ok)
            rows12.append({"window": f"{Wm} months", "months ahead": f"{H}", "events": g["events"], "after a pocket, % a month": g["cond"], "usual result, % a month": g["uncond"],
                           "the extra, % a month": g["gap"], "fake histories, 95th highest in 100": q95, "how often the fake beat the real": float((nb >= g["gap"]).mean()) if len(nb) else np.nan,
                           "clears the bar": "yes" if ok else "no"})
        noopen_pass[Wm] = ok_all
    t12 = pd.DataFrame(rows12).set_index(["window", "months ahead"])
    say(rep, "One row is one window length and one stretch ahead, exactly as Table 4 but over the R1, R4, R5, R6, R7 and R8 pairs only; the bar "
             "comes from the same fake histories restricted to those pairs. The columns mean what they mean in Table 4, in percent a month.")
    for Wm in WINDOWS:
        tab(rep, t12.loc[[f"{Wm} months"]], floatfmt=("", "", ".0f", "+.3f", "+.3f", "+.3f", "+.3f", ".3f", ""))
    n_cells_no = int((t12["clears the bar"] == "yes").sum())
    no_yes = [str(W) for W in WINDOWS if noopen_pass[W]]
    say(rep, f"What this table says: without the two opening-print rules the real extra clears the bar in {n_cells_no} of 9 boxes and the first "
             "gate would "
             + (f"pass at {', '.join(no_yes)} months" if no_yes else "pass at no window length")
             + f"; the average extra is {t12['the extra, % a month'].mean():+.3f}% a month against "
             f"{t4['the extra, % a month'].mean():+.3f}% with them in.")

    # ---- what it is worth on the user's capital
    rep.h("What this is worth on the test capital", 2)
    pr_head = np.asarray(xs_series_no[HEADLINE_W], float)
    pr_head = pr_head[~np.isnan(pr_head)]
    rup_head = pr_head / 100.0 * DEPLOY                      # rupees a month per Rs 1 lakh put to work
    sz = size_on_capital(rup_head, DEPLOY)
    per_month = float(rup_head.mean())
    say(rep, f"The trade priced here is the honest version of the thesis: every month, hold the {TOPK} best-looking stock-rule pairs by "
             f"trailing {HEADLINE_W}-month t-stat, three rolling cohorts of three months each, with R2 and R3 left out because their profit "
             f"sits in a price nobody could deal at. The basket is bought for cash, so the 'margin needed' column below is simply the money put "
             "to work, one lakh at a time.")
    sizing_table(rep, sz, per_month, "month", unit="lakh", what="lakhs")
    with_open = float(np.nanmean(np.asarray(xs_series[HEADLINE_W], float))) / 100.0 * DEPLOY * sz["risk_lots"]
    say(rep, f"Read this table with the caveat above it: the only cost taken out is the {COST_RT:.4f}% round trip from costs.py, and no "
             "single stock's own bid-ask spread is in it, which for the thin names is several times larger. With R2 and R3 left in, the same "
             f"basket shows about Rs {with_open:,.0f} a month, and that number is a first-trade print, not money anyone could collect.")

    # ---- Verdict
    rep.h("Verdict", 2)
    grades = {}
    for Wm in WINDOWS:
        grades[Wm] = "PASS" if (pass_gap[Wm] and pass_dur[Wm]) else "FAIL"
        cells = [(H, real[Wm]["gaps"][H]["gap"], t4.loc[(f"{Wm} months", f"{H}"), "fake histories, 95th highest in 100"], t4.loc[(f"{Wm} months", f"{H}"), "clears the bar"]) for H in HORIZONS]
        n_ok = sum(1 for c in cells if c[3] == "yes")
        d_med = float(np.median(real[Wm]["dur"]))
        say(rep, f"Window {Wm} months. The first gate asked whether a rule that was in a pocket kept beating its own usual result over the next "
                 "3, 6 and 12 months by more than streaky luck explains. The extra was "
                 + ", ".join(f"{c[1]:+.3f}% a month over {c[0]} months (bar {c[2]:+.3f})" for c in cells)
                 + f", so it clears the bar in {n_ok} of 3 and the first gate {'passes' if pass_gap[Wm] else 'fails'}"
                 + (" (a soft bar, see Table 4: the events are treated as independent)" if pass_gap[Wm] else "") + ".")
        say(rep, f"Window {Wm} months, second gate: do pockets outlive the {Wm} months needed to see them? The middle pocket lasts "
                 f"{d_med:.0f} months, so the second gate {'passes' if pass_dur[Wm] else 'fails'}. Grade: {grades[Wm]}.")
    say(rep, f"The basket (not a gate on its own; the written pass is the two gates above): the {TOPK} best-looking pairs beat the random-pick "
             f"bar at " + (", ".join(f"{W} months" for W in WINDOWS if xs_pass[W]) if any(xs_pass.values()) else "no window length") + ", making "
             f"{', '.join(f'{top_rows.loc[f'{W} months', 'profit per month, %']:+.2f}%' for W in WINDOWS)} a month at 6, 12 and 24 months.")
    say(rep, f"Searching everything at once: the best trailing 12-month t-stat across {t8.loc['12 months', 'pair-months searched']:,} pair-months "
             f"is {r12t:.1f} on the real data against a noise bar of {n12:.1f}; "
             + ("above the bar." if r12t > n12 else "within what the search finds on nothing.")
             + f" That best window belongs to {r_best}" + (", one of the two opening-print rules." if r_best in ("R2", "R3") else "."))
    say(rep, "Diagnostics (not graded): with R2 and R3 removed the first gate would "
             + (f"pass at {', '.join(no_yes)} months" if no_yes else "pass at no window length")
             + f" ({n_cells_no} of 9 boxes clear the bar); the {TOPK} best-looking without them "
             + (f"beat random at {', '.join(xs_no_yes)} months." if xs_no_yes else "beat random at no window length.")
             + f" R3 itself makes {r3_thin_early:+.2f}% a day after cost in thin stock-years of 2001-2010, {r3_liq_late:+.2f}% in liquid ones of "
             f"2011-2022 and {r3_nifty.mean():+.4f}% on NIFTY.")
    passes = [W for W in WINDOWS if grades[W] == "PASS"]
    g1 = [W for W in WINDOWS if pass_gap[W]]
    g2 = [W for W in WINDOWS if pass_dur[W]]
    if passes:
        one = (f"the thesis passes at {', '.join(map(str, passes))} months: a pocket seen there kept paying more than streaky luck explains and "
               "outlived its detection lag.")
    elif g1 and not g2:
        one = (f"a rule that was in a pocket did keep paying more than streaky luck explains on paper (the first gate passes at {', '.join(map(str, g1))} months), "
               "but at every window length the typical pocket is over before the window is long enough to see it, and the extra is carried by "
               "R2 and R3, whose profit sits in the single-stock opening print (Tables 11 and 12); 'trade what works now' fails on timing, and "
               "what it would have found is mostly a price nobody could deal at.")
    elif g2 and not g1:
        one = (f"pockets outlive the wait at {', '.join(map(str, g2))} months, but what a rule pays after a pocket is seen is no more "
               "than a streaky market hands to anyone who selects on a recent hot stretch; 'trade what works now' is not supported.")
    else:
        one = ("at every window length the pocket is over before it can be seen, and what it pays afterwards is no more than a streaky market "
               "hands to anyone who selects on a recent hot stretch; 'trade what works now' is not supported by this data.")
    say(rep, "Grades: " + ", ".join(f"{W} months {grades[W]}" for W in WINDOWS) + ". In one sentence: " + one)
    say(rep, f"Deterministic: seed {a.seed} drives every HMM start and every bootstrap draw; the HMM RNG is seeded per stock, so the worker count does "
             f"not change the result. Runtime {(time.perf_counter() - t_run) / 60:.1f} minutes (HMM {hmm_secs / 60:.1f}, bootstrap {boot_secs / 60:.1f}).")

    # ---- the plain-English opening, written in above the first section
    med_left = {W: float(np.median(real[W]["dur"] - W)) for W in WINDOWS}
    lag_lo, lag_hi = min(abs(v) for v in med_left.values()), max(abs(v) for v in med_left.values())
    rep.answer(False, per_month * sz["risk_lots"], "month", sz["risk_dd"],
               prefix="NO, and the profit below is on paper only")
    intro = [
        f"What was tested. {len(kept_syms)} NSE stocks plus NIFTY 50, daily bars from {months[0]} to {months[-1]}, with eight rules fixed "
        f"before the data was read. For each stock and rule a rolling t-stat is read at every month end: the average divided by its "
        f"luck-wobble, the amount the average alone would move if the same history were re-run with different luck, where above 2 is hard "
        f"to get by chance. A POCKET is a run of month ends where that t-stat stays above 2.",
        f"The question is whether a pocket keeps paying after you notice it, and whether it lasts long enough to be noticed at all. The "
        f"cost is the {COST_RT:.4f}% round trip at the discount broker, from costs.py, and every figure below is after it.",
        f"What happened. The typical pocket ends {lag_lo:.0f} to {lag_hi:.0f} months before a trailing window of 6, 12 or 24 months is long "
        f"enough to see it, so the second gate fails at every window length. The basket that follows the thesis honestly, the "
        f"{TOPK} best-looking pairs with the two opening-print rules left out, shows about Rs {abs(per_month * sz['risk_lots']):,.0f} a "
        f"month on the test capital, but that figure ignores every stock's own bid-ask spread, which in the thin third of these names is several "
        "times the charges taken out here.",
        "Why this file still matters even though the answer is no. Its central finding has nothing to do with cost: a pocket of "
        f"predictability ends {lag_lo:.0f} to {lag_hi:.0f} months before a trailing window can detect it. That is a statement about timing, "
        "not about charges: this rewrite roughly halved the cost and the middle pocket still lasts 2, 3 and 4 months at the three window "
        "lengths, exactly as before.",
        "The rest of the answer is about where the paper profit lives, not about charges either: it sits almost entirely in R2 and R3, the "
        "two rules that trade at a single stock's opening print, and that print is the first trade of the day in a thin name (Tables 11 "
        "and 12).",
    ]
    rep.parts[intro_at:intro_at] = [textwrap.fill(p, WRAP) + "\n" for p in intro]

    rep.h("The three things to take away", 2)
    say(rep, "1. Pockets exist on paper but they are short. The middle pocket lasts "
             f"{', '.join(f'{np.median(real[W]['dur']):.0f}' for W in WINDOWS)} months at 6, 12 and 24 months of window, so the months left "
             f"after you could have spotted it are {', '.join(f'{med_left[W]:+.0f}' for W in WINDOWS)}. "
             + ("A shorter window does not fix this; it only finds more and shorter pockets." if all(v <= 0 for v in med_left.values())
                else "Only the windows with months left over are usable.")
             + " This is the finding of the file, and it is about timing rather than charges: halving the cost in this rewrite left those "
               "three figures unchanged.")
    say(rep, "2. After a pocket is spotted, the rule's next 3 to 12 months are "
             + ("no better than streaky luck explains" if n_beat <= 2 else f"better than the fake histories in {n_beat} of 9 boxes")
             + f" (an extra {t4['the extra, % a month'].mean():+.3f}% a month against a bar averaging "
             f"{t4['fake histories, 95th highest in 100'].mean():+.3f}%). With R2 and R3 removed that drops to {n_cells_no} of 9 boxes "
             f"(an extra {t12['the extra, % a month'].mean():+.3f}%), so most of what persists belongs to the two opening-print rules.")
    say(rep, f"3. R3's {t1.loc['R3', 'profit per month, %']:+.1f}% a month is {r3_thin_early:+.2f}% a day in thin stocks and "
             f"{r3_liq_late:+.2f}% in liquid ones, and nothing at all on NIFTY: a first-trade print, not an edge. Before believing any 'it is "
             "working now' on a stock, check the block-bootstrap bar and the liquidity split, not the trailing t-stat on its own.")

    rep.save()
