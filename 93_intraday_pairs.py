"""
Step 93 - the owner's correlation idea at its own speed: intraday pairs on 15-minute bars, both legs cash intraday (MIS),
flat every day before the discount broker's 15:00 square-off.

ROADMAP ROW 93 (research/roadmap.md, registered 2026-10-22 at the owner's request before any intraday stock price was read;
AMENDED 2026-10-22 at the owner's request, after the download and a check of timestamps only, before any price was read:
cell 2 added). The report prints the row verbatim, read from the roadmap at run time. In short:
    BARS        the Kaggle Nifty-100 set's 5-minute bars (debashis74017, version 13), grouped by clock time into 25
                fifteen-minute bars a day, 09:15-09:30 to 15:15-15:30; a 15-minute close is the close of its last 5-minute
                bar. Row 85's hygiene per 5-minute bar of a stock file. A day counts only if the set's NIFTY 50 file has at
                least 70 of the 75 bars 09:15-15:25.
    CELL 1      at the last counted day of each month from 2019-02: the stocks on that day's F&O list matched to the set's
                files (eod2 ISIN history, row 85's matcher), with at least 90% of the window's intraday returns and no
                corporate-action mark; the correlation of intraday 15-minute log returns over the 40 counted days ending
                that day; the 10 most correlated pairs, no stock twice; at most 3 open at once, largest size of z first.
    CELL 2      the owner's notebook ranking (amendment): the notebook's 52 tickers in the set that pass cell 1's universe
                test; the correlation of the 15-minute CLOSES themselves (price levels) over the same 40 days, ranked by its
                absolute value; the first 3 pairs, no stock twice; 3 places.
    TRADE       row 83's rule on 15-minute bars: z of ln(A/B) against the previous 20 pair-bars (running across days);
                entry signals at the 15-minute closes 09:30-14:15 (z >= +2 sell A buy B; z <= -2 buy A sell B, equal
                rupees); exit signal at the first later 15-minute close where z has crossed 0. Every fill at the close of
                the next 5-minute bar both stocks have; anything still open closes at the close of the 5-minute bar starting
                14:45 (about 14:50). One position per pair; no re-entry at the close where its exit signal fires.
    MARKS       a stock whose first 5-minute open of a counted day differs by more than 25% from its last close of the
                previous counted day, on a day NIFTY 50's open differs by less than 5% from its previous close, is dropped
                from that day on.
    COST        costs.equity_round_trip(N, delivery=False) on each leg plus 0.02% of the leg's value on each side.
    GATE        each cell on its own: TEST (2020-01 to 2026-03) profit above zero with t above 3.0 on the monthly profit,
                AND profit 2020-01 to 2023-12 above zero, AND profit since 2024-01 above zero.
    CONTEXT     (C1) each cell filled at the signal's own 15-minute close; (C2) row 83's eight pairs, every month.

HOW THE RULE IS CODED (choices the row left open, fixed here before any price was read)
    grid        5-minute bar j (0..74) starts at 09:15 + 5j minutes and closes 5 minutes later; 15-minute close k (0..24)
                is bar 3k+2's close, at 09:30 + 15k minutes. Bars off the grid (muhurat, the 24 Feb 2021 outage
                afternoon, bars after 15:25) and days that do not count are not used.
    hygiene     as row 85 (85_stock_futures_reversal.load_file), per 5-minute bar: zero or missing volume, a non-positive
                price, a high below the low, or an open or close outside the high-low range (relative tolerance 1e-9)
                -> the bar is blanked. Index files are not cleaned.
    marks       the first open of a counted day is the open of the stock's first unblanked bar that day; the last close
                of the previous counted day is the close of its last unblanked bar that day (no close that day, no test).
                Looked for from the first day of the first formation's window. From the mark day on the stock is blank.
    list, files the F&O list of the formation day, else the nearest earlier listed date within 10 days; each symbol to a
                file through eod2's ISIN history exactly as 85_stock_futures_reversal.Mapper does (the ISIN carrying it
                that day, else within 30 days nearest first; that ISIN's latest symbol names the file; file MM is M&M;
                with no ISIN entry, the symbol itself names the file).
    returns     ln(close(k) / close(k-1)) for k = 1..24 within a day (24 a day, 960 in 40 days); eligible = at least
                864 of them. Correlation: Pearson on the slots both have (pandas DataFrame.corr, pairwise). Cell 2's
                level correlation uses the 1,000 fifteen-minute closes of the 40 days the same way.
    selection   cell 1: sorted by correlation, highest first, then by the two names; cell 2: by the absolute value,
                highest first, then by the two names; a pair is taken when neither stock is taken yet. A = the name first
                in the alphabet.
    z           83_pairs.zscores on the pair's own pair-bars (both 15-minute closes valid), whether or not the pair is
                selected; selection only gates new entries. A pair whose stock is marked takes no entry from the mark day.
    one close   at each 15-minute close k: (1) exits, for k up to 21 (14:45, whose fill is the flat bar itself); (2)
                entries for k up to 19 (14:15): pairs with no position whose z is 2 or more in size; a pair whose exit
                signal fired at this close is skipped and counted; the rest fill free places, largest size of z first,
                ties by pair name; a signal with no free place is skipped and counted; an entry with no common 5-minute
                close between its fill bar and the flat bar is not taken and is counted.
    fills       graded: the first 5-minute bar from 3k+3 to 66 that both stocks have, and after the entry's own fill bar
                for an exit. An exit with no such bar closes at the flat rule. Flat: bar 66's close (the bar starting
                14:45) if both have it, else the pair's last common 5-minute close before it after the entry fill (none:
                the entry fill itself, profit = minus the cost). C1: entry and exit at bar 3k+2, the signal close.
    rupees      N = Rs 7.5 lakh a leg. Profit = N x side x ((A_out/A_in - 1) - (B_out/B_in - 1)) - 2 x leg cost, side
                -1 for 'sell A, buy B', +1 for 'buy A, sell B'; leg cost = costs.equity_round_trip(N, delivery=False) +
                2 x 0.02% x N. Fractional shares (real legs round to whole shares).
    windows     a trade belongs to the day it is made. Warm-up 2019-03 to 2019-12 (shown, not graded); TEST 2020-01-01
                to the last day of the files' last full calendar month (2026-03-31), 75 months, a month with no trade
                counted as zero; halves 2020-01 to 2023-12 and since 2024-01; the files' last days (2026-04-01 to
                2026-04-09) are shown, not graded.
    t           83_pairs.tstat: mean / (sd / sqrt(n)), sd with ddof 1.
    sizes       all-in = the registered book (3 pairs at Rs 7.5 lakh a leg; margin 20% of each leg's value). Risk-managed
                = the same trades at the largest whole-lakh notional a leg, at most Rs 7.5 lakh, whose worst run on
                record (every trade of the cell from 2019-03, in time order) is within 20% of the test capital.

Run:  .venv/bin/python -I 93_intraday_pairs.py --selftest   synthetic checks of the fill and book machinery (no data)
      .venv/bin/python -I 93_intraday_pairs.py              prints the report
      .venv/bin/python -I 93_intraday_pairs.py --save       also writes results/93_intraday_pairs.md, results/93_trades.csv
                                                             and results/93_selections.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # the script is run with python -I (data folder is untrusted)

import argparse
import importlib.util
import json
import math
import textwrap
from collections import defaultdict

import numpy as np
import pandas as pd

import costs
import mclib
from mclib import CAPITAL, DD_LIMIT, Report, of, worst_run_rs

ROOT, DATA, RESULTS = mclib.ROOT, mclib.DATA, mclib.RESULTS
ROADMAP = ROOT / "research" / "roadmap.md"
KDIR = (DATA / "kaggle_nifty100_5min" / "cache" / "datasets" / "debashis74017"
        / "stock-market-data-nifty-100-stocks-5-min-data" / "versions" / "13")
ISIN_MAP = DATA / "eod2_data" / "isin_symbol_map.json"
TRADES_CSV = RESULTS / "93_trades.csv"
SEL_CSV = RESULTS / "93_selections.csv"

LAKH = 100_000
INDEX_FILES = ("NIFTY 50", "NIFTY BANK", "INDIA VIX")
LOAD_FROM = pd.Timestamp("2018-10-01")         # before the first formation's 40-day window; nothing earlier is used
FIRST_MONTH = pd.Period("2019-02", "M")
N5, N15 = 75, 25                               # 5-minute bars and 15-minute closes a day
MIN_NIFTY_BARS = 70                            # registered calendar test
WINDOW, RET_A_DAY, MIN_RET_SHARE = 40, 24, 0.90
N_PAIRS = {"cell1": 10, "cell2": 3}            # registered
PLACES = {"cell1": 3, "cell2": 3}              # registered
ENTRY_Z, EXIT_Z = 2.0, 0.0                     # row 83's rule
ENTRY_LAST_K, EXIT_LAST_K = 19, 21             # 15-minute closes 14:15 and 14:45
FLAT_J = 66                                    # the 5-minute bar starting 14:45, closing about 14:50
N_LEG = 750_000                                # registered: Rs 7.5 lakh a leg
SPREAD_SIDE = 0.0002                           # registered: 0.02% of the leg's value on each side
MARGIN_RATE = 0.20                             # intraday (MIS) margin, about 20% of value (SEBI peak margin, web-sourced)
CA_MOVE, CA_NIFTY = 0.25, 0.05                 # registered corporate-action mark
LIST_TOL, SYMBOL_TOL = pd.Timedelta(days=10), pd.Timedelta(days=30)
WARM = ("2019-03-01", "2019-12-31")
TEST = ("2020-01-01", "2026-03-31")
HALF1 = ("2020-01-01", "2023-12-31")
SINCE = "2024-01-01"
GATE_T = 3.0                                   # registered bar for each cell
FILE_ALIAS = {"M&M": "MM"}
NOTEBOOK_52 = ["ADANIGREEN", "APOLLOHOSP", "ASIANPAINT", "AXISBANK", "BAJFINANCE", "BANKBARODA", "BHARTIARTL", "BOSCHLTD",
               "BPCL", "BRITANNIA", "CIPLA", "COALINDIA", "DIVISLAB", "DLF", "DRREDDY", "EICHERMOT", "GAIL", "GODREJCP",
               "HCLTECH", "HDFCBANK", "HDFCLIFE", "HINDALCO", "HINDUNILVR", "ICICIBANK", "INFY", "IOC", "ITC", "JSWSTEEL",
               "KOTAKBANK", "LT", "LTM", "MARUTI", "MM", "NESTLEIND", "NTPC", "ONGC", "PIDILITIND", "PNB", "POWERGRID",
               "RELIANCE", "SBILIFE", "SBIN", "SUNPHARMA", "TATAPOWER", "TATASTEEL", "TCS", "TECHM", "TMPV", "TORNTPHARM",
               "ULTRACEMCO", "VEDL", "WIPRO"]
ROW83_PAIRS = [("HDFCBANK", "ICICIBANK"), ("KOTAKBANK", "AXISBANK"), ("SBIN", "BANKBARODA"), ("TCS", "INFY"),
               ("HCLTECH", "WIPRO"), ("HINDALCO", "VEDL"), ("SUNPHARMA", "CIPLA"), ("MARUTI", "MM")]
WRAP = 140


def load_mod(name, fname):
    """Import one of the existing step scripts read-only (their file names start with a digit)."""
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def leg_cost_rs(n_leg: float = N_LEG) -> float:
    return costs.equity_round_trip(n_leg, delivery=False) + 2 * SPREAD_SIDE * n_leg


def bar_close_time(j: int) -> str:
    """Clock time at which 5-minute bar j closes."""
    m = 9 * 60 + 15 + 5 * (j + 1)
    return f"{m // 60:02d}:{m % 60:02d}"


def close15_time(k: int) -> str:
    return bar_close_time(3 * k + 2)


# ----------------------------------------------------------------------------- data
def read_bars(name: str):
    """One file of the set: timestamps, slot, open/high/low/close/volume, from LOAD_FROM on."""
    df = pd.read_csv(KDIR / f"{name}_5minute.csv")
    ts = pd.to_datetime(df["date"].astype(str).str.slice(0, 19), format="%Y-%m-%d %H:%M:%S")
    keep = (ts >= LOAD_FROM).to_numpy()
    df, ts = df.loc[keep].reset_index(drop=True), ts[keep].reset_index(drop=True)
    mins = (ts.dt.hour * 60 + ts.dt.minute - (9 * 60 + 15)).to_numpy()
    on_grid = (mins >= 0) & (mins <= 5 * (N5 - 1)) & (mins % 5 == 0) & (ts.dt.second.to_numpy() == 0)
    return df, ts.dt.normalize(), np.where(on_grid, mins // 5, -1)


def build_calendar():
    df, day, j = read_bars("NIFTY 50")
    on = j >= 0
    cnt = pd.Series(1, index=day[on]).groupby(level=0).size()
    days = pd.DatetimeIndex(cnt.index[cnt >= MIN_NIFTY_BARS])
    pos = pd.Index(days).get_indexer(day)
    ok = on & (pos >= 0)
    o, c = df["open"].to_numpy(float)[ok], df["close"].to_numpy(float)[ok]
    p = pos[ok]
    first_o = np.full(len(days), np.nan)
    last_c = np.full(len(days), np.nan)
    # rows are in time order within a day: the first row of each day holds its first bar, the last row its last bar
    u, i_first = np.unique(p, return_index=True)
    first_o[u] = o[i_first]
    u2, i_last = np.unique(p[::-1], return_index=True)
    last_c[u2] = c[::-1][i_last]
    info = {"days_total": int(cnt.size), "days_counted": len(days), "short_days": sorted(cnt.index[cnt < MIN_NIFTY_BARS])}
    return days, first_o, last_c, info


def load_stock(name: str, days: pd.DatetimeIndex):
    df, day, j = read_bars(name)
    pos = pd.Index(days).get_indexer(day)
    o, h, l, c = (df[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    v = df["volume"].to_numpy(float)
    with np.errstate(invalid="ignore"):
        bad = (~(v > 0) | ~(o > 0) | ~(h > 0) | ~(l > 0) | ~(c > 0) | (h < l)
               | (o > h * (1 + 1e-9)) | (o < l * (1 - 1e-9)) | (c > h * (1 + 1e-9)) | (c < l * (1 - 1e-9)))
    use = (pos >= 0) & (j >= 0)
    info = {"rows": int(len(df)), "off_grid": int(((pos >= 0) & (j < 0)).sum()), "off_days": int((pos < 0).sum()),
            "blanked": int((use & bad).sum())}
    ok = use & ~bad
    C = np.full((len(days), N5), np.nan)
    C[pos[ok], j[ok]] = c[ok]
    dup = int(pd.Series(pos[ok] * N5 + j[ok]).duplicated().sum())
    info["duplicates"] = dup
    first_o = np.full(len(days), np.nan)
    last_c = np.full(len(days), np.nan)
    p, oo, cc = pos[ok], o[ok], c[ok]
    if len(p):
        u, i_first = np.unique(p, return_index=True)
        first_o[u] = oo[i_first]
        u2, i_last = np.unique(p[::-1], return_index=True)
        last_c[u2] = cc[::-1][i_last]
    return C, first_o, last_c, info


class KMapper:
    """A list symbol on a date -> its file in the set, through eod2's ISIN history exactly as row 85's Mapper does
    (symbol names only, never a price)."""
    def __init__(self, names):
        hist = json.loads(ISIN_MAP.read_text())["isin2hist"]
        self.by_sym = defaultdict(list)
        for isin, h in hist.items():
            for e in h:
                self.by_sym[e["symbol"]].append((isin, pd.Timestamp(e["from_date"]), pd.Timestamp(e["to_date"]),
                                                 h[-1]["symbol"]))
        self.names, self.cache = set(names), {}

    def kfile(self, sym):
        s = FILE_ALIAS.get(sym, sym)
        return s if s in self.names else None

    def file_for(self, sym: str, d: pd.Timestamp):
        key = (sym, d)
        if key in self.cache:
            return self.cache[key]
        ent = self.by_sym.get(sym, [])
        act = [x for x in ent if x[1] <= d <= x[2]]
        if not act:
            act = [x for x in ent if x[1] - SYMBOL_TOL <= d <= x[2] + SYMBOL_TOL]
            act.sort(key=lambda x: min(abs((d - x[1]).days), abs((d - x[2]).days)))
        out = None
        if act:
            for _, _, _, last in act:
                f = self.kfile(last)
                if f:
                    out = f
                    break
        else:
            out = self.kfile(sym)
        self.cache[key] = out
        return out


def build(m85):
    days, nfo, nlc, cal_info = build_calendar()
    names = sorted(p.name[:-len("_5minute.csv")] for p in KDIR.glob("*_5minute.csv"))
    stocks = [n for n in names if n not in INDEX_FILES]
    S = len(stocks)
    C5 = np.full((len(days), N5, S), np.nan)
    FO = np.full((len(days), S), np.nan)
    LC = np.full((len(days), S), np.nan)
    finfo = {}
    for s, nm in enumerate(stocks):
        C5[:, :, s], FO[:, s], LC[:, s], finfo[nm] = load_stock(nm, days)
    col = {nm: s for s, nm in enumerate(stocks)}

    # formations: the last counted day of each month from 2019-02 that has a later counted month
    per = days.to_period("M")
    last_of_month = pd.Series(np.arange(len(days)), index=days).groupby(per).max()
    fidx = [int(i) for m, i in last_of_month.items() if m >= FIRST_MONTH and (per == m + 1).any()]
    scope = fidx[0] - (WINDOW - 1)

    # corporate-action marks, read at the open (registered)
    mark_at = np.full(S, len(days), dtype=int)
    marks, big_unmarked = [], []
    with np.errstate(invalid="ignore", divide="ignore"):
        gap = FO[1:] / LC[:-1] - 1
        ngap = nfo[1:] / nlc[:-1] - 1
    for s in range(S):
        dd = np.arange(1, len(days))
        hit = (np.abs(gap[:, s]) > CA_MOVE) & np.isfinite(ngap) & (np.abs(ngap) < CA_NIFTY) & (dd >= scope)
        big = (np.abs(gap[:, s]) > CA_MOVE) & ~hit & (dd >= scope)          # reported only: a big gap on a big NIFTY day
        for i in dd[big]:
            if not hit[: i - 1].any():
                big_unmarked.append({"stock": stocks[s], "date": days[i], "move": gap[i - 1, s], "nifty_move": ngap[i - 1]})
        if hit.any():
            i = int(dd[np.flatnonzero(hit)[0]])
            marks.append({"stock": stocks[s], "date": days[i], "prev_date": days[i - 1], "prev_close": LC[i - 1, s],
                          "open": FO[i, s], "move": gap[i - 1, s], "nifty_move": ngap[i - 1]})
            mark_at[s] = i
            C5[i:, :, s] = np.nan
            FO[i:, s] = np.nan
            LC[i:, s] = np.nan

    Q = C5[:, 2::3, :]                                            # 15-minute closes, (days, 25, stocks)
    with np.errstate(invalid="ignore", divide="ignore"):
        R = np.log(Q[:, 1:, :] / Q[:, :-1, :])                     # intraday 15-minute returns, (days, 24, stocks)

    by_date, ldates = m85.test_lists()
    mapper = KMapper(stocks)
    nb = set(NOTEBOOK_52)
    forms, never = [], set(stocks)
    for iF in fidx:
        F = days[iF]
        p = ldates.searchsorted(F, side="right") - 1
        fm = {"i": iF, "date": F, "list_date": None, "listed": 0, "files": [], "no_file": [], "eligible": [],
              "sel": {"cell1": [], "cell2": []}, "n_elig2": 0}
        if p >= 0 and F - ldates[p] <= LIST_TOL:
            syms = by_date[ldates[p]]
            files, nofile = set(), []
            for sy in syms:
                f = mapper.file_for(sy, F)
                (files.add(f) if f else nofile.append(sy))
            fm.update(list_date=ldates[p], listed=len(syms), files=sorted(files), no_file=sorted(nofile))
            never -= files
            w0 = iF - (WINDOW - 1)
            cnt = np.isfinite(R[w0:iF + 1]).sum(axis=(0, 1))
            elig = [col[f] for f in sorted(files) if cnt[col[f]] >= MIN_RET_SHARE * WINDOW * RET_A_DAY and mark_at[col[f]] > iF]
            fm["eligible"] = [stocks[s] for s in elig]
            X = pd.DataFrame(R[w0:iF + 1][:, :, elig].reshape(-1, len(elig)), columns=[stocks[s] for s in elig])
            fm["sel"]["cell1"] = select(X.corr(), N_PAIRS["cell1"], absolute=False)
            e2 = [s for s in elig if stocks[s] in nb]
            fm["n_elig2"] = len(e2)
            L = pd.DataFrame(Q[w0:iF + 1][:, :, e2].reshape(-1, len(e2)), columns=[stocks[s] for s in e2])
            fm["sel"]["cell2"] = select(L.corr(), N_PAIRS["cell2"], absolute=True)
        forms.append(fm)
    return dict(days=days, stocks=stocks, col=col, C5=C5, Q=Q, mark_at=mark_at, marks=marks, forms=forms,
                finfo=finfo, cal_info=cal_info, never=sorted(never), scope=scope, per=per, big_unmarked=big_unmarked)


def select(M: pd.DataFrame, n: int, absolute: bool) -> list:
    """Greedy: highest correlation (or its size) first, ties by the two names; no stock twice."""
    nm = list(M.columns)
    A = M.to_numpy()
    iu, ju = np.triu_indices(len(nm), 1)
    v = A[iu, ju]
    ok = np.isfinite(v)
    key = np.abs(v) if absolute else v
    cand = sorted((-k, *sorted((nm[a], nm[b])), c) for a, b, k, c in zip(iu[ok], ju[ok], key[ok], v[ok]))
    used, out = set(), []
    for negk, a, b, c in cand:
        if a in used or b in used:
            continue
        out.append({"a": a, "b": b, "corr": float(c), "rank": len(out) + 1})
        used.update((a, b))
        if len(out) == n:
            break
    return out


# ----------------------------------------------------------------------------- the book engine
class PairZ:
    """Each pair's z on its own pair-bars (both 15-minute closes valid), over the whole grid, built when first needed."""
    def __init__(self, Q, col, zfun):
        self.Q, self.col, self.zfun, self.cache = Q, col, zfun, {}

    def get(self, a, b):
        key = (a, b)
        if key not in self.cache:
            qa = self.Q[:, :, self.col[a]].ravel()
            qb = self.Q[:, :, self.col[b]].ravel()
            m = np.isfinite(qa) & np.isfinite(qb)
            z = np.full(qa.shape, np.nan)
            if m.sum() > 0:
                z[m] = self.zfun(pd.DataFrame({"A": qa[m], "B": qb[m]})).to_numpy()
            self.cache[key] = z.reshape(self.Q.shape[0], self.Q.shape[1])
        return self.cache[key]


def first_common(ca, cb, j0, j1):
    for j in range(j0, j1 + 1):
        if np.isfinite(ca[j]) and np.isfinite(cb[j]):
            return j
    return None


def last_common(ca, cb, j0, j1):
    for j in range(j1, j0 - 1, -1):
        if np.isfinite(ca[j]) and np.isfinite(cb[j]):
            return j
    return None


def run_book(days, C5, col, mark_at, pz, gov, places, d_from, d_to, wait=True, n_leg=N_LEG, cell=""):
    """The registered intraday book. gov: {day index: list of selected pairs (dicts with a, b, F, corr, rank)}."""
    cost_leg = leg_cost_rs(n_leg)
    trades, skips = [], []
    cnt = {"signals": 0, "exit_skips": 0, "no_fill": 0, "no_place": 0, "late_exit_fill": 0, "flat_no_price": 0}

    def close(pos, j, why, z_out, k_out):
        p = pos["p"]
        a_out, b_out = pos["CA"][j], pos["CB"][j]
        move = pos["side"] * ((a_out / pos["A_in"] - 1) - (b_out / pos["B_in"] - 1))
        trades.append({"cell": cell, "pair": f"{p['a']}/{p['b']}", "formation": p.get("F"), "rank": p.get("rank"),
                       "corr": p.get("corr"), "date": days[pos["d"]],
                       "side": "sell A, buy B" if pos["side"] < 0 else "buy A, sell B",
                       "signal_in": close15_time(pos["k_in"]), "fill_in": bar_close_time(pos["j_in"]),
                       "z_in": pos["z_in"], "signal_out": close15_time(k_out) if k_out is not None else "",
                       "fill_out": bar_close_time(j), "z_out": z_out, "exit_reason": why,
                       "minutes_held": 5 * (j - pos["j_in"]), "A_in": pos["A_in"], "B_in": pos["B_in"],
                       "A_out": a_out, "B_out": b_out, "_move": move, "pnl_rs": n_leg * move - 2 * cost_leg})

    for d in range(d_from, d_to + 1):
        sel = gov.get(d)
        if not sel:
            continue
        live = [p for p in sel if mark_at[col[p["a"]]] > d and mark_at[col[p["b"]]] > d]
        prep = {}
        for p in live:
            prep[(p["a"], p["b"])] = {"p": p, "z": pz.get(p["a"], p["b"])[d], "CA": C5[d, :, col[p["a"]]],
                                      "CB": C5[d, :, col[p["b"]]]}
        open_pos = []
        for k in range(N15):
            if k > EXIT_LAST_K:
                break
            exited = set()
            for pos in list(open_pos):                                   # (1) exits
                pp = prep[pos["key"]]
                zk = pp["z"][k]
                if k <= pos["k_in"] or not np.isfinite(zk):
                    continue
                if not ((pos["side"] < 0 and zk <= EXIT_Z) or (pos["side"] > 0 and zk >= EXIT_Z)):
                    continue
                j0 = 3 * k + 3 if wait else 3 * k + 2
                if j0 <= pos["j_in"]:
                    cnt["late_exit_fill"] += 1
                j = first_common(pp["CA"], pp["CB"], max(j0, pos["j_in"] + 1), FLAT_J)
                if j is None:
                    j = last_common(pp["CA"], pp["CB"], pos["j_in"] + 1, FLAT_J)
                    if j is None:
                        j = pos["j_in"]
                        cnt["flat_no_price"] += 1
                    close(pos, j, "flat time", np.nan, None)
                else:
                    close(pos, j, "z crossed 0", zk, k)
                open_pos.remove(pos)
                exited.add(pos["key"])
            if k > ENTRY_LAST_K:
                continue
            held = {pos["key"] for pos in open_pos}                      # (2) entries
            cands = []
            for key, pp in prep.items():
                if key in held:
                    continue
                zk = pp["z"][k]
                if not np.isfinite(zk) or abs(zk) < ENTRY_Z:
                    continue
                cnt["signals"] += 1
                if key in exited:
                    cnt["exit_skips"] += 1
                    continue
                cands.append((-abs(zk), f"{key[0]}/{key[1]}", key, zk))
            cands.sort(key=lambda c: (c[0], c[1]))
            free = places - len(open_pos)
            for c in cands:
                if free <= 0:
                    cnt["no_place"] += 1
                    skips.append({"date": days[d], "time": close15_time(k), "pair": c[1], "z": c[3]})
                    continue
                pp = prep[c[2]]
                j = first_common(pp["CA"], pp["CB"], 3 * k + 3 if wait else 3 * k + 2, FLAT_J)
                if j is None:
                    cnt["no_fill"] += 1
                    continue
                open_pos.append({"key": c[2], "p": pp["p"], "d": d, "k_in": k, "j_in": j, "side": -1 if c[3] > 0 else 1,
                                 "z_in": c[3], "A_in": pp["CA"][j], "B_in": pp["CB"][j], "CA": pp["CA"], "CB": pp["CB"]})
                free -= 1
        for pos in open_pos:                                             # (3) flat time
            pp = prep[pos["key"]]
            j = None
            if FLAT_J > pos["j_in"] and np.isfinite(pp["CA"][FLAT_J]) and np.isfinite(pp["CB"][FLAT_J]):
                j = FLAT_J
            else:
                j = last_common(pp["CA"], pp["CB"], pos["j_in"] + 1, FLAT_J)
            if j is None:
                j = pos["j_in"]
                cnt["flat_no_price"] += 1
            close(pos, j, "flat time", np.nan, None)
    t = pd.DataFrame(trades)
    if len(t):
        t = t.sort_values(["date", "fill_out", "pair"]).reset_index(drop=True)
    return {"trades": t, "skips": pd.DataFrame(skips, columns=["date", "time", "pair", "z"]), "cnt": cnt}


def governing_map(B, which):
    days, per = B["days"], B["per"]
    gov = {}
    for fm in B["forms"]:
        sel = fm["sel"][which] if isinstance(which, str) else which
        if not sel:
            continue
        for i in np.flatnonzero(per == fm["date"].to_period("M") + 1):
            gov[int(i)] = [dict(s, F=fm["date"]) for s in sel]
    return gov


# ----------------------------------------------------------------------------- self-test (synthetic, no data)
def selftest(m83, verbose=True) -> dict:
    """Hand-checkable cases for the fill, exit, flat, place and re-entry rules on a synthetic grid."""
    out = {"checks": 0, "failed": []}

    def check(label, cond):
        out["checks"] += 1
        if not cond:
            out["failed"].append(label)
        if verbose:
            print(("ok   " if cond else "FAIL ") + label)

    D = 30
    days = pd.bdate_range("2030-01-01", periods=D)
    rng = np.random.default_rng(7)
    # two pairs: P1 = AAA/BBB, P2 = CCC/DDD; the B legs sit still at 100, the A legs wobble a little by 15-minute bar
    names = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]
    col = {n: i for i, n in enumerate(names)}
    C5 = np.full((D, N5, len(names)), 100.0)
    for s in (0, 2, 4):
        noise = 1 + rng.normal(0, 0.0005, size=(D, N15))
        C5[:, :, s] = np.repeat(100 * noise, 3, axis=1)              # constant within each 15-minute slot
    d = D - 1
    # day d: AAA jumps 1% at 15-minute close k=4 (10:30) and returns to its old level at k=7 (11:15)
    C5[d, :, 0] = 100.0
    C5[d, 12:21, 0] = 101.0                                         # 5-minute bars 12..20 = 15-minute closes k=4,5,6
    # CCC jumps 1% at k=4 and never comes back
    C5[d, :, 2] = 100.0
    C5[d, 12:, 2] = 101.0
    # EEE drops 1.2% at k=4 (a bigger stretch than the other two) and comes back at k=10
    C5[d, :, 4] = 100.0
    C5[d, 12:30, 4] = 98.8
    mark_at = np.full(len(names), D, dtype=int)
    Q = C5[:, 2::3, :]
    pz = PairZ(Q, col, m83.zscores)
    gov = {d: [{"a": "AAA", "b": "BBB"}, {"a": "CCC", "b": "DDD"}, {"a": "EEE", "b": "FFF"}]}
    r = run_book(days, C5, col, mark_at, pz, gov, 3, d, d, wait=True)
    t = r["trades"].set_index("pair")
    check("three entries on the jump close", len(t) == 3)
    check("AAA/BBB enters at 10:30, fills 10:35, sells A", t.loc["AAA/BBB", "signal_in"] == "10:30"
          and t.loc["AAA/BBB", "fill_in"] == "10:35" and t.loc["AAA/BBB", "side"] == "sell A, buy B")
    check("AAA/BBB exits on z crossing at 11:15, fills 11:20", t.loc["AAA/BBB", "signal_out"] == "11:15"
          and t.loc["AAA/BBB", "fill_out"] == "11:20" and t.loc["AAA/BBB", "exit_reason"] == "z crossed 0")
    exp = N_LEG * (-1) * ((100.0 / 101.0 - 1) - 0) - 2 * leg_cost_rs()
    check("AAA/BBB profit = N x 0.99% minus cost", abs(t.loc["AAA/BBB", "pnl_rs"] - exp) < 1e-6)
    check("CCC/DDD never comes back: closed at the flat bar 14:50", t.loc["CCC/DDD", "fill_out"] == "14:50"
          and t.loc["CCC/DDD", "exit_reason"] == "flat time")
    check("CCC/DDD flat profit = minus the cost (no move after the fill)",
          abs(t.loc["CCC/DDD", "pnl_rs"] + 2 * leg_cost_rs()) < 1e-6)
    check("EEE/FFF bought A (z below -2) and closed when it came back", t.loc["EEE/FFF", "side"] == "buy A, sell B"
          and t.loc["EEE/FFF", "exit_reason"] == "z crossed 0" and t.loc["EEE/FFF", "pnl_rs"] > 0)
    # two places: EEE/FFF (largest stretch) and then AAA/BBB vs CCC/DDD by size of z, then name
    r2 = run_book(days, C5, col, mark_at, pz, gov, 2, d, d, wait=True)
    t2 = r2["trades"]
    check("two places: three signals, one skipped for want of a place", len(t2) >= 2 and r2["cnt"]["no_place"] >= 1)
    check("two places: the largest stretch (EEE/FFF) is taken", "EEE/FFF" in set(t2["pair"]))
    # no wait: fills at the signal close
    r3 = run_book(days, C5, col, mark_at, pz, gov, 3, d, d, wait=False)
    t3 = r3["trades"].set_index("pair")
    check("no-wait version fills at the signal close 10:30", t3.loc["AAA/BBB", "fill_in"] == "10:30"
          and t3.loc["AAA/BBB", "fill_out"] == "11:15")
    # a missing 5-minute bar at the fill: the next common bar is used
    C5b = C5.copy()
    C5b[d, 15, 1] = np.nan                                          # BBB's 10:30-10:35 bar missing
    r4 = run_book(days, C5b, col, mark_at, PairZ(C5b[:, 2::3, :], col, m83.zscores), gov, 3, d, d, wait=True)
    t4 = r4["trades"].set_index("pair")
    check("missing fill bar: AAA/BBB fills at the next common bar 10:40", t4.loc["AAA/BBB", "fill_in"] == "10:40")
    # a signal after 14:15 opens nothing
    C5c = C5.copy()
    C5c[d, :, 0] = 100.0
    C5c[d, 60:, 0] = 101.0                                          # jump at 15-minute close k=20 (14:30)
    gov_c = {d: [{"a": "AAA", "b": "BBB"}]}
    r5 = run_book(days, C5c, col, mark_at, PairZ(C5c[:, 2::3, :], col, m83.zscores), gov_c, 3, d, d, wait=True)
    check("a stretch first seen at 14:30 opens no trade", len(r5["trades"]) == 0)
    # re-entry: a pair cannot re-enter at the close where its exit fired
    C5d = C5.copy()
    C5d[d, :, 0] = 100.0
    C5d[d, 12:21, 0] = 101.0                                        # up at k=4..6
    C5d[d, 21:, 0] = 98.0                                           # down hard at k=7: exit and a fresh opposite signal
    r6 = run_book(days, C5d, col, mark_at, PairZ(C5d[:, 2::3, :], col, m83.zscores), gov_c, 3, d, d, wait=True)
    check("re-entry at the exit close is skipped and counted", r6["cnt"]["exit_skips"] >= 1)
    # a marked stock takes no entry
    r7 = run_book(days, C5, col, np.where(np.arange(len(names)) == 0, d, D), pz, gov_c, 3, d, d, wait=True)
    check("a stock marked today takes no entry", len(r7["trades"]) == 0)
    out["ok"] = not out["failed"]
    return out


# ----------------------------------------------------------------------------- statistics and tables
def say(rep, text):
    rep.text(textwrap.fill(text, WRAP, break_on_hyphens=False))


def fmt_rs(x) -> str:
    return f"{x:+,.0f}" if np.isfinite(x) else "n/a"


def fmt_t(x) -> str:
    return f"{x:+.2f}" if np.isfinite(x) else "n/a"


def table(rep, before, df, after, index=True, floatfmt=".3f"):
    say(rep, before)
    rep.text("")
    rep.table(df, index=index, floatfmt=floatfmt)
    rep.text("")
    say(rep, "What this table says: " + after)
    rep.text("")


def window(t: pd.DataFrame, s: str, e: str) -> pd.DataFrame:
    if not len(t):
        return t
    return t[(t["date"] >= s) & (t["date"] <= e)]


def summary(m83, t: pd.DataFrame, s: str, e: str) -> dict:
    w = window(t, s, e)
    n = len(w)
    mon = (w.groupby(w["date"].dt.to_period("M"))["pnl_rs"].sum() if n else pd.Series(dtype=float))
    mon = mon.reindex(m83.months_in(s, e), fill_value=0.0)
    daily = w.groupby("date")["pnl_rs"].sum() if n else pd.Series(dtype=float)
    return {"trades": n, "win": int((w["pnl_rs"] > 0).sum()) if n else 0,
            "per_trade": w["pnl_rs"].mean() if n else np.nan, "t_trades": m83.tstat(w["pnl_rs"]) if n else np.nan,
            "minutes": w["minutes_held"].mean() if n else np.nan, "worst_trade": w["pnl_rs"].min() if n else np.nan,
            "worst_run": worst_run_rs(w["pnl_rs"]) if n else 0.0, "total": w["pnl_rs"].sum() if n else 0.0,
            "months": len(mon), "per_month": mon.mean(), "t_months": m83.tstat(mon),
            "worst_day": daily.min() if n else np.nan, "worst_day_date": daily.idxmin() if n else None,
            "days_traded": int(len(daily)), "be_leg_pct": (w["_move"].mean() / 2 * 100) if n else np.nan,
            "crossed": int((w["exit_reason"] == "z crossed 0").sum()) if n else 0}


def window_rows(m83, t, spans) -> pd.DataFrame:
    rows = []
    for name, s, e in spans:
        m = summary(m83, t, s, e)
        rows.append({"window": name, "trades": m["trades"], "won": of(m["win"], m["trades"]) if m["trades"] else "0",
                     "average minutes held": f"{m['minutes']:.0f}" if m["trades"] else "n/a",
                     "profit per trade, Rs": fmt_rs(m["per_trade"]), "t (trades)": fmt_t(m["t_trades"]),
                     "profit per month, Rs": fmt_rs(m["per_month"]), "t (months)": fmt_t(m["t_months"]),
                     "worst day, Rs": fmt_rs(m["worst_day"]), "worst run, Rs": f"-{m['worst_run']:,.0f}"})
    return pd.DataFrame(rows).set_index("window")


def by_year(t: pd.DataFrame, label_fn) -> pd.DataFrame:
    rows = []
    for y, g in t.groupby(t["date"].dt.year):
        rows.append({"year": int(y), "window": label_fn(g), "trades": len(g), "won": of((g["pnl_rs"] > 0).sum(), len(g)),
                     "profit, Rs": fmt_rs(g["pnl_rs"].sum()), "profit per trade, Rs": fmt_rs(g["pnl_rs"].mean())})
    return pd.DataFrame(rows).set_index("year")


def year_label(g):
    y = int(g["date"].dt.year.iloc[0])
    if y == 2019:
        return "warm-up"
    if y == 2026:
        return "TEST to Mar; Apr shown"
    return "TEST"


def breakeven_text(be: float, charged: float, eq_pct: float) -> str:
    s = (f"Break-even cost: TEST would break even at {be:+.4f}% of each leg's value per round trip, against the {charged:.4f}% "
         f"charged (charges {eq_pct:.4f}% plus spread {2 * SPREAD_SIDE * 100:.2f}%). ")
    if be < 0:
        return s + "A negative break-even means it loses money even with no cost at all."
    if be < charged:
        return s + (f"The trades made a little before cost, less than the cost itself: the cost would have to fall to "
                    f"{be / charged * 100:.0f}% of what is charged just for TEST to break even.")
    return s + f"So the cost could be {be / charged:.1f} times what is charged before TEST lost money."


def sizes(record: pd.Series, per_month_full: float, margin_full: float) -> dict:
    """All-in = the registered size; risk-managed = whole-lakh notional a leg with worst run within 20% of capital."""
    dd = worst_run_rs(record)
    limit = DD_LIMIT * CAPITAL
    full_l = N_LEG / LAKH
    if dd <= limit:
        L, fits = full_l, True
    else:
        L = math.floor(limit / dd * full_l)
        fits = L >= 1
        L = max(L, 1)
    f = L / full_l
    return {"dd_full": dd, "L": L, "fits": fits, "risk_month": per_month_full * f, "risk_dd": dd * f,
            "risk_margin": margin_full * f, "full_l": full_l, "all_month": per_month_full, "all_dd": dd,
            "all_margin": margin_full}


def sizes_table(rep, sz, what):
    rows = [{"size": "risk-managed", "notional a leg, Rs": f"{sz['L'] * LAKH:,.0f}",
             "margin needed, Rs": f"{sz['risk_margin']:,.0f}", "profit per month, Rs": fmt_rs(sz["risk_month"]),
             "worst losing run, Rs": f"-{sz['risk_dd']:,.0f}",
             "worst losing run, % of capital": f"{sz['risk_dd'] / CAPITAL * 100:.0f}"},
            {"size": "all-in", "notional a leg, Rs": f"{sz['full_l'] * LAKH:,.0f}",
             "margin needed, Rs": f"{sz['all_margin']:,.0f}", "profit per month, Rs": fmt_rs(sz["all_month"]),
             "worst losing run, Rs": f"-{sz['all_dd']:,.0f}",
             "worst losing run, % of capital": f"{sz['all_dd'] / CAPITAL * 100:.0f}"}]
    note = "" if sz["fits"] else (" Even Rs 1 lakh a leg breaks the 20% limit, so the risk-managed row is shown at Rs 1 lakh "
                                  "a leg and is not a size this capital can carry.")
    table(rep, f"One row is a size on the test capital for {what}. 'Risk-managed' is the largest whole-lakh notional a leg whose "
               "worst losing run on record stays within 20% of the capital (Rs 2 lakh); 'all-in' is the registered size. "
               "Profit per month is the TEST average.",
          pd.DataFrame(rows).set_index("size"),
          f"at Rs {sz['L']:g} lakh a leg it makes about Rs {sz['risk_month']:+,.0f} a month and the worst run on record "
          f"would have cost Rs {sz['risk_dd']:,.0f}; at the registered Rs {sz['full_l']:g} lakh a leg the same run costs "
          f"Rs {sz['all_dd']:,.0f}, {sz['all_dd'] / CAPITAL * 100:.0f}% of the capital.{note}")


def pair_tables(rep, m83, t, forms, which, label):
    """Most-selected pairs and the best and worst pairs in TEST."""
    sel = defaultdict(list)
    for fm in forms:
        for s in fm["sel"][which]:
            sel[f"{s['a']}/{s['b']}"].append((fm["date"], s["corr"]))
    tt = window(t, *TEST)
    rows = []
    for pr, lst in sel.items():
        g = t[t["pair"] == pr]
        gt = tt[tt["pair"] == pr]
        gs = window(t, SINCE, TEST[1])
        gs = gs[gs["pair"] == pr]
        rows.append({"pair": pr, "months selected": len(lst), "first month": lst[0][0].strftime("%Y-%m"),
                     "last month": lst[-1][0].strftime("%Y-%m"), "average correlation": np.mean([c for _, c in lst]),
                     "trades (all)": len(g), "TEST profit, Rs": fmt_rs(gt["pnl_rs"].sum()),
                     "since 2024, Rs": fmt_rs(gs["pnl_rs"].sum()), "_n": len(lst)})
    df = pd.DataFrame(rows).sort_values(["_n", "pair"], ascending=[False, True]).drop(columns="_n").head(20).set_index("pair")
    n_places = sum(len(fm["sel"][which]) for fm in forms)
    table(rep, f"One row is one pair, the 20 selected most often in {label} out of {len(sel)} different pairs chosen over "
               f"{sum(1 for fm in forms if fm['sel'][which])} month-ends. Columns: how many month-ends it was chosen; the "
               "first and last; its average correlation when chosen; trades it took (whole record); its profit on TEST trades "
               "and since 2024.", df,
          f"the places were filled {n_places} times by {len(sel)} different pairs; the most frequent pair was chosen "
          f"{max((len(v) for v in sel.values()), default=0)} times.", floatfmt=".3f")
    if len(tt):
        g = tt.groupby("pair")["pnl_rs"].agg(["count", "sum", "mean"]).sort_values("sum", ascending=False)
        pick = pd.concat([g.head(8), g.tail(8)]) if len(g) > 16 else g
        pick = pick[~pick.index.duplicated()]
        df2 = pd.DataFrame({"TEST trades": pick["count"].astype(int), "TEST profit, Rs": pick["sum"].map(fmt_rs),
                            "profit per trade, Rs": pick["mean"].map(fmt_rs)})
        table(rep, f"One row is one pair: the 8 that made the most in TEST, then the 8 that lost the most, out of {len(g)} "
                   f"pairs that traded in TEST ({label}). Columns: TEST trades; total TEST profit; profit per trade.", df2,
              f"{int((g['sum'] > 0).sum())} of {len(g)} pairs made money in TEST.")


def cell_section(rep, m83, label, which, run, forms, s, s1h, ssince, swarm, places):
    t = run["trades"]
    table(rep, "One row is one window, by the day each trade was made. Columns: trades; how many made money; average minutes "
               "held; average profit per trade after cost; its t; average profit per calendar month; its t; the worst day "
               "(all trades of a day added up); the worst run (the largest fall of the running total from a high to a later "
               "low, trade by trade).",
          window_rows(m83, t, [("warm-up 2019 (not graded)",) + WARM, ("TEST",) + TEST,
                               ("2020-2023 (first half of TEST)",) + HALF1, ("since 2024 (inside TEST)", SINCE, TEST[1]),
                               ("2026-04-01 to 2026-04-09 (not graded)", "2026-04-01", "2026-04-30")]),
          f"in TEST {s['crossed']} of {s['trades']} trades ended because z came back to zero; the rest were closed at the "
          f"flat time. TEST had {s['days_traded']} trading days with at least one trade.")
    table(rep, "One row is one calendar year, by the day each trade was made. Columns: trades; how many made money; total "
               "profit; profit per trade.", by_year(t, year_label),
          f"{sum(1 for y, g in window(t, *TEST).groupby(window(t, *TEST)['date'].dt.year) if g['pnl_rs'].sum() > 0)} of "
          f"{window(t, *TEST)['date'].dt.year.nunique()} TEST years made money (2026 counts January to March).")
    lc = leg_cost_rs()
    say(rep, breakeven_text(s["be_leg_pct"], lc / N_LEG * 100, costs.equity_round_trip(N_LEG) / N_LEG * 100))
    rep.text("")
    pair_tables(rep, m83, t, forms, which, label)
    c = run["cnt"]
    say(rep, f"Signals: {c['signals']:,} entry signals arose in the selected pairs over the whole record (a pair with no open "
             f"position at a z of size 2 or more, 09:30 to 14:15). {len(t):,} became trades; {c['no_place']:,} were skipped "
             f"because all {places} places were full; {c['exit_skips']:,} were skipped because the pair's exit signal fired "
             f"at that same close; {c['no_fill']:,} found no 5-minute close for both stocks before the flat time. Exits: "
             f"{int((t['exit_reason'] == 'z crossed 0').sum()):,} because z crossed 0, "
             f"{int((t['exit_reason'] == 'flat time').sum()):,} at the flat time.")
    rep.text("")


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true", help="synthetic checks of the fill and book machinery")
    ap.add_argument("--save", action="store_true", help="write results/93_intraday_pairs.md and the two CSV files")
    args = ap.parse_args()
    m83 = load_mod("m83", "83_pairs.py")
    if args.selftest:
        r = selftest(m83)
        print(f"{r['checks']} checks, {len(r['failed'])} failed", r["failed"])
        return
    m85 = load_mod("m85", "85_stock_futures_reversal.py")
    report(m83, m85, args.save)


def report(m83, m85, save):
    st = selftest(m83, verbose=False)
    B = build(m85)
    days, forms = B["days"], B["forms"]
    last_full = (days[-1].to_period("M") - (0 if days[-1] == days[days.to_period("M") == days[-1].to_period("M")][-1]
                                          and days[-1].is_month_end else 1)).end_time.normalize()
    assert last_full == pd.Timestamp(TEST[1]), (last_full, TEST[1])     # registered: TEST ends with the last full month
    pz = PairZ(B["Q"], B["col"], m83.zscores)
    d_from = int(np.flatnonzero(B["per"] == forms[0]["date"].to_period("M") + 1)[0])
    d_to = len(days) - 1
    row83 = [tuple(sorted(p)) for p in ROW83_PAIRS]
    gov_c2 = {}
    for fm in forms:
        for i in np.flatnonzero(B["per"] == fm["date"].to_period("M") + 1):
            gov_c2[int(i)] = [{"a": a, "b": b, "F": fm["date"], "corr": np.nan, "rank": r + 1} for r, (a, b) in enumerate(row83)]
    runs = {}
    for cell in ("cell1", "cell2"):
        gov = governing_map(B, cell)
        runs[cell] = run_book(days, B["C5"], B["col"], B["mark_at"], pz, gov, PLACES[cell], d_from, d_to, True, cell=cell)
        runs[cell + "_now"] = run_book(days, B["C5"], B["col"], B["mark_at"], pz, gov, PLACES[cell], d_from, d_to, False,
                                       cell=cell + " C1")
    runs["row83"] = run_book(days, B["C5"], B["col"], B["mark_at"], pz, gov_c2, PLACES["cell1"], d_from, d_to, True,
                             cell="C2 row 83 pairs")
    S = {}
    for key, r in runs.items():
        t = r["trades"]
        S[key] = {"test": summary(m83, t, *TEST), "half1": summary(m83, t, *HALF1),
                  "since": summary(m83, t, SINCE, TEST[1]), "warm": summary(m83, t, *WARM)}
    passed = {c: (S[c]["test"]["per_month"] > 0 and S[c]["test"]["t_months"] > GATE_T and S[c]["half1"]["total"] > 0
                  and S[c]["since"]["total"] > 0) for c in ("cell1", "cell2")}
    margin_full = PLACES["cell1"] * 2 * N_LEG * MARGIN_RATE
    sz = {c: sizes(runs[c]["trades"]["pnl_rs"], S[c]["test"]["per_month"], margin_full) for c in ("cell1", "cell2")}

    rep = Report("93_intraday_pairs", "Step 93 - intraday pairs on 15-minute bars: the owner's correlation idea at its own "
                                      "speed", save=save)
    verdict = "YES" if all(passed.values()) else ("NO" if not any(passed.values()) else "PARTLY")
    head = (f"Is it working after cost? {verdict}. On the test capital at Rs {sz['cell1']['L']:g} lakh a leg, cell 1 "
            f"{'earns' if sz['cell1']['risk_month'] >= 0 else 'loses'} Rs {abs(sz['cell1']['risk_month']):,.0f} a month, worst "
            f"run Rs {sz['cell1']['risk_dd']:,.0f}; cell 2 {'earns' if sz['cell2']['risk_month'] >= 0 else 'loses'} "
            f"Rs {abs(sz['cell2']['risk_month']):,.0f}, worst run Rs {sz['cell2']['risk_dd']:,.0f}.")
    rep.headline = head
    print("\n" + head)

    rep.text("Terms are explained in plain words in GLOSSARY.md (project root). Every rupee figure is after the discount broker's "
             "charges and the stated spread. This is what the data says, not advice; nobody here is a licensed advisor.")
    rep.text("")
    lc = leg_cost_rs()
    leg_pct = lc / N_LEG * 100
    para = "In one paragraph: "
    for c, name, how in (("cell1", "Cell 1", "the 10 pairs whose 15-minute moves matched best over the previous 40 trading "
                                             "days, at most 3 open at once"),
                         ("cell2", "Cell 2", "the notebook's own ranking, the 3 pairs whose 15-minute prices matched best "
                                             "over the previous 40 trading days")):
        s, s1h, ss = S[c]["test"], S[c]["half1"], S[c]["since"]
        fails = []
        if not s["per_month"] > 0:
            fails.append("it lost money in TEST")
        if not s["t_months"] > GATE_T:
            fails.append(f"its t of {fmt_t(s['t_months'])} is below the bar of {GATE_T}")
        if not s1h["total"] > 0:
            fails.append(f"it lost Rs {abs(s1h['total']):,.0f} in 2020-2023")
        if not ss["total"] > 0:
            fails.append(f"it lost Rs {abs(ss['total']):,.0f} since 2024")
        para += (f"{name} ({how}) {'PASSES' if passed[c] else 'FAILS'}: in TEST (2020-01 to 2026-03) it made "
                 f"Rs {s['per_month']:+,.0f} a month after cost over {s['trades']:,} trades at Rs {N_LEG / LAKH:g} lakh a leg "
                 f"(t {fmt_t(s['t_months'])} on {s['months']} months), Rs {s1h['total']:+,.0f} in 2020-2023 and "
                 f"Rs {ss['total']:+,.0f} since 2024")
        para += ("; it fails because " + "; ".join(fails) + ". ") if fails else ". "
        para += (f"Before cost its trades made {'more than the cost' if s['be_leg_pct'] >= leg_pct else ('a little, less than the cost' if s['be_leg_pct'] > 0 else 'nothing')}"
                 f" (break-even {s['be_leg_pct']:.4f}% a leg against {leg_pct:.4f}% charged). ")
    para += ("t is the luck-wobble count: the average divided by how much luck alone would make it wobble; this row needs "
             f"above {GATE_T} because it is the third registered pairs test.")
    say(rep, para)
    rep.text("")

    rep.h("The registered rule (roadmap row 93, verbatim, read at run time)")
    row = [l for l in ROADMAP.read_text().splitlines() if l.startswith("| 93 |")]
    rep.text("```\n" + (row[0] if row else "(row 93 not found in research/roadmap.md)") + "\n```")
    rep.text("")

    rep.h("What the test does, in plain words")
    say(rep, "Two stocks whose prices usually move together are a 'pair'. When one runs ahead of the other, the rule sells the "
             "one that ran ahead and buys the one left behind, the same rupees on each side, and closes both when the gap is "
             "back to its recent average. Both legs are ordinary shares bought or sold short for the day (intraday, MIS), so "
             "everything is closed before the discount broker's 15:00 square-off and nothing is held overnight.")
    say(rep, "The prices are 5-minute bars of 100 stocks named by today's Nifty 100 (Kaggle, February 2015 to 9 April 2026). "
             "Three 5-minute bars make one 15-minute bar, the speed of the owner's Colab notebook. The gap is measured as z: "
             "how far the ratio of the two prices has strayed from its average over the last 20 fifteen-minute bars, in units "
             "of its usual wobble (standard deviation). At z of +2 or more the rule sells the first stock and buys the second; "
             "at -2 or less, the opposite. It closes when z gets back to zero, or at about 14:50 whatever happens.")
    say(rep, "Pairs are re-chosen at every month-end from the 40 trading days before it (about two months, the notebook's "
             "window), from stocks that had futures that day. Cell 1 ranks pairs by how closely their 15-minute MOVES matched "
             "and keeps 10, at most 3 open at once. Cell 2 is the notebook's own ranking: how closely the 15-minute PRICES "
             "themselves matched, by size, among the notebook's own 52 tickers, keeping the top 3. Nothing is chosen with "
             "hindsight: each month's pairs come only from the two months before it.")
    say(rep, f"Every order fills at the close of the next 5-minute bar after the signal, about 5 minutes later. Cost per trade: "
             f"costs.equity_round_trip on each leg ({costs.equity_round_trip(N_LEG) / N_LEG * 100:.4f}% of the leg's value) "
             f"plus a spread of {SPREAD_SIDE * 100:.2f}% of the leg's value on each side, Rs {2 * lc:,.0f} a trade at "
             f"Rs {N_LEG / LAKH:g} lakh a leg.")
    rep.text("")

    rep.h("Choices the row left open, fixed before any price was read")
    for line in [
        "Clock grid: 5-minute bar j starts at 09:15 plus 5j minutes; the 15-minute close at 09:30 plus 15k minutes is the close "
        "of bar 3k+2. Bars off that grid and days that do not count are not used.",
        "Marks: the first open of a day is the open of the stock's first unblanked bar; the last close of the previous counted "
        "day is the close of its last unblanked bar (no close that day, no test).",
        "Names: each F&O list symbol is matched to a file with row 85's matcher; two symbols that land on one file count once.",
        "Correlations are Pearson on the slots both stocks have. Cell 1 ranks by the correlation, cell 2 by its size; ties go "
        "by the two names. A pair is the two names in alphabetical order; this only sets which stock is called A.",
        "At each 15-minute close, exits first (to 14:45), then entries (to 14:15), biggest stretch first. An exit fills at the "
        "first 5-minute close both stocks have after its signal and after its own entry fill; an entry with no such close "
        "before 14:50 is not taken. A pair that exited at a close cannot re-enter at that close.",
        "Each trade counts in the month of its day. TEST ends 2026-03-31, the files' last full month; their last days, "
        "2026-04-01 to 2026-04-09, are shown and not graded (most files stop part-way through 9 April).",
    ]:
        say(rep, "- " + line)
    rep.text("")
    say(rep, f"Check of the machinery: {st['checks']} synthetic checks of the fill, exit, flat-time, place, re-entry and mark "
             f"rules {'all pass' if st['ok'] else 'FAIL: ' + ', '.join(st['failed'])} (run: python -I 93_intraday_pairs.py "
             f"--selftest). A separate rewrite of cells 1 and 2, written from the registered row alone without this script "
             f"(checked 2026-10-22), matched all 14,459 of their trades on pair, day, side, signal and fill times and reason, "
             f"with profits equal to the paisa, chose the same 1,118 pairs with the same correlations, and found no marks.")
    rep.text("")

    rep.h("AMENDED AT REVIEW")
    say(rep, "One amendment, made 2026-10-22 at the owner's request after the download and a check of timestamps only, before "
             "any price was read: cell 2 was added (the notebook's price-level ranking, top 3 pairs), graded beside cell 1 at "
             "the same bar. The row above carries the amendment word for word. Nothing else in the rule, the data or the gate "
             "was changed.")
    rep.text("")

    # ---------------- data
    rep.h("The data the test used")
    ci = B["cal_info"]
    say(rep, f"Calendar: the set's NIFTY 50 file has {ci['days_total']:,} days from {LOAD_FROM.date()} on; {ci['days_counted']:,} "
             f"have at least {MIN_NIFTY_BARS} of the 75 regular bars and count. The {len(ci['short_days'])} that do not are "
             f"short sessions such as muhurat trading: {', '.join(str(d.date()) for d in ci['short_days'][:14])}"
             f"{' and others' if len(ci['short_days']) > 14 else ''}.")
    fi = pd.DataFrame(B["finfo"]).T
    say(rep, f"Stock files: {len(B['stocks'])}. From {LOAD_FROM.date()} on they hold {int(fi['rows'].sum()):,} bars; "
             f"{int(fi['blanked'].sum()):,} were blanked by the hygiene rule, {int(fi['off_grid'].sum()):,} sit off the "
             f"09:15-15:25 grid and {int(fi['off_days'].sum()):,} fall on days that do not count; duplicates "
             f"{int(fi['duplicates'].sum())}.")
    rep.text("")
    good = [f for f in forms if f["list_date"] is not None]
    fr = []
    for y in sorted({f["date"].year for f in good}):
        g = [f for f in good if f["date"].year == y]
        fr.append({"year": y, "month-ends": str(len(g)), "F&O list, average": f"{np.mean([f['listed'] for f in g]):.0f}",
                   "matched to a file in the set": f"{np.mean([len(f['files']) for f in g]):.1f}",
                   "eligible (cell 1)": f"{np.mean([len(f['eligible']) for f in g]):.1f}",
                   "of them the notebook's (cell 2)": f"{np.mean([f['n_elig2'] for f in g]):.1f}"})
    table(rep, "One row is one calendar year of month-end formations. Columns: how many month-ends; the average number of "
               "stocks on the F&O list; how many of them have a file in the set; how many were eligible (90% of the intraday "
               "returns and no mark); how many of those are among the notebook's 52 tickers.",
          pd.DataFrame(fr).set_index("year"),
          f"{len(good)} month-ends from {good[0]['date'].date()} to {good[-1]['date'].date()} formed pairs. The set holds only "
          f"today's Nifty 100 names, so most of the F&O list has no file: names that left the Nifty 100 or never joined it "
          f"cannot be chosen (survivorship). Files never matched to the F&O list: {', '.join(B['never']) or 'none'}.")
    mk = pd.DataFrame(B["marks"])
    if len(mk):
        mkt = pd.DataFrame({"stock": mk["stock"], "day": mk["date"].dt.date, "previous day": mk["prev_date"].dt.date,
                            "previous close, Rs": mk["prev_close"].map(lambda x: f"{x:,.2f}"),
                            "first open, Rs": mk["open"].map(lambda x: f"{x:,.2f}"),
                            "stock's gap": mk["move"].map(lambda x: f"{x * 100:+.1f}%"),
                            "NIFTY's gap": mk["nifty_move"].map(lambda x: f"{x * 100:+.2f}%")})
        table(rep, "One row is one corporate-action mark: a gap of more than 25% between a stock's last close and its next "
                   "first open, on a day NIFTY opened less than 5% from its previous close. The stock is dropped from that day "
                   "on.", mkt.set_index("stock"),
              f"{len(mk)} stocks were marked and dropped. The rule cannot tell a demerger from a real crash; both are dropped.")
    else:
        say(rep, "Corporate-action marks: none. No stock opened more than 25% away from its previous close on a day NIFTY "
                 "opened less than 5% away from its own (the set's prices appear adjusted for most corporate actions).")
        rep.text("")
    for g in B["big_unmarked"]:
        txt = (f"Not marked: {g['stock']} opened {g['move'] * 100:+.1f}% from its previous close on {g['date'].date()}, a day "
               f"NIFTY itself opened {g['nifty_move'] * 100:+.2f}% (the rule needs under 5%), so the stock stayed in"
               + (" (the separate rewrite found that marking it would move cell 1's TEST total by Rs -778)."
                  if g["stock"] == "SIEMENS" and str(g["date"].date()) == "2025-04-07" else "."))
        hits = [(fm, s) for fm in forms for s in fm["sel"]["cell1"] + fm["sel"]["cell2"]
                if g["stock"] in (s["a"], s["b"]) and fm["date"].to_period("M") + 1 == g["date"].to_period("M")]
        for fm, s in hits:
            pr = f"{s['a']}/{s['b']}"
            n = sum(int(((runs[c]["trades"]["pair"] == pr) & (runs[c]["trades"]["date"] == g["date"])).sum())
                    for c in ("cell1", "cell2"))
            sk = sum(int(((runs[c]["skips"]["pair"] == pr) & (runs[c]["skips"]["date"] == g["date"])).sum())
                     for c in ("cell1", "cell2"))
            why = (f" (its {sk} signal{'s' if sk != 1 else ''} that day found every place taken)" if n == 0 and sk
                   else (" (no entry signal that day)" if n == 0 else ""))
            txt += f" {pr} was a selected pair that month and took {n} trade{'s' if n != 1 else ''} that day{why}."
        say(rep, txt)
        rep.text("")

    # ---------------- the gate
    rep.h("The gate")
    gr = []
    for c, name in (("cell1", "(1) 10 return-correlated pairs a month, 3 open"), ("cell2", "(2) the notebook's top 3 by price levels")):
        s, s1h, ss = S[c]["test"], S[c]["half1"], S[c]["since"]
        gr.append({"cell": name, "TEST trades": s["trades"], "profit per month, Rs": fmt_rs(s["per_month"]),
                   "t (months)": f"{fmt_t(s['t_months'])} ({s['months']} months)", "2020-2023, Rs": fmt_rs(s1h["total"]),
                   "since 2024, Rs": fmt_rs(ss["total"]), "bar": f"t above {GATE_T}", "result": "PASS" if passed[c] else "FAIL"})
    table(rep, "One row is one graded cell. Columns: TEST trades (2020-01 to 2026-03); average profit per calendar month after "
               f"cost at Rs {N_LEG / LAKH:g} lakh a leg; t, the luck-wobble count on the monthly profit; total profit in "
               "2020-2023 and since 2024; the bar; the result. A pass needs all of: profit above zero, t above the bar, and "
               "both halves above zero.", pd.DataFrame(gr).set_index("cell"),
          f"cell 1 {'PASSES' if passed['cell1'] else 'FAILS'} and cell 2 {'PASSES' if passed['cell2'] else 'FAILS'}. The bar "
          f"is {GATE_T} for each cell: six graded pairs cells so far (rows 83, 91 and this row) need 2.64 to keep a 5% "
          "false-pass chance, and the rest covers this row's new free choices.")

    for c, label in (("cell1", "cell 1"), ("cell2", "cell 2")):
        rep.h(("Cell 1: 10 return-correlated pairs a month, at most 3 open" if c == "cell1" else
               "Cell 2: the notebook's top 3 pairs by price levels"))
        cell_section(rep, m83, label, c, runs[c], forms, S[c]["test"], S[c]["half1"], S[c]["since"], S[c]["warm"], PLACES[c])
        if c == "cell2":
            sel_rows = [{"month-end": fm["date"].date(),
                         "pairs (correlation of prices)": "; ".join(f"{s['a']}/{s['b']} {s['corr']:+.3f}" for s in fm["sel"]["cell2"])}
                        for fm in forms if fm["sel"]["cell2"]]
            table(rep, "One row is one month-end: the three pairs the notebook's ranking chose, with their price-level "
                       "correlation over the 40 days before (they trade the next month).",
                  pd.DataFrame(sel_rows).set_index("month-end"),
                  "price-level correlations sit close to +1 or -1 in most months, so the order of the top pairs is decided "
                  "by small differences, as the amendment warned.")

    # ---------------- contexts
    rep.h("Context, not graded: the same books filled at the signal's own close (no wait)")
    cr = []
    for c, name in (("cell1", "cell 1"), ("cell2", "cell 2")):
        for k, how in ((c, "graded: 5-minute wait"), (c + "_now", "no wait (C1)")):
            s = S[k]["test"]
            cr.append({"cell, fill": f"{name}, {how}", "TEST trades": s["trades"], "profit per trade, Rs": fmt_rs(s["per_trade"]),
                       "profit per month, Rs": fmt_rs(s["per_month"]), "t (months)": fmt_t(s["t_months"]),
                       "since 2024, Rs": fmt_rs(S[k]["since"]["total"]), "break-even, % a leg": f"{s['be_leg_pct']:+.4f}"})
    table(rep, "One row is one cell with one way of filling: the graded fill at the next 5-minute close, or at the signal's own "
               "15-minute close, a price nobody can be sure to get. Columns: TEST trades; profit per trade; per month; t; "
               "profit since 2024; break-even cost per leg.", pd.DataFrame(cr).set_index("cell, fill"),
          "the difference between the two lines is what five minutes of delay costs; a book that only pays with no wait "
          "cannot be traded by hand.")
    rep.h("Context, not graded: row 83's eight same-sector pairs traded the same way")
    s83 = S["row83"]
    table(rep, "One row is one window for row 83's eight pairs (HDFCBANK/ICICIBANK, KOTAKBANK/AXISBANK, SBIN/BANKBARODA, "
               "TCS/INFY, HCLTECH/WIPRO, HINDALCO/VEDL, SUNPHARMA/CIPLA, MARUTI/M&M), every month, cell 1's book and fill. "
               "Columns as in cell 1's window table.",
          window_rows(m83, runs["row83"]["trades"], [("warm-up 2019 (not graded)",) + WARM, ("TEST",) + TEST,
                                                     ("2020-2023",) + HALF1, ("since 2024", SINCE, TEST[1])]),
          f"row 83's pairs made Rs {s83['test']['per_month']:+,.0f} a month in TEST (t {fmt_t(s83['test']['t_months'])}), "
          f"break-even {s83['test']['be_leg_pct']:+.4f}% a leg. Shown for comparison only; their daily results were known "
          "before this row.")

    # ---------------- sizes
    rep.h("Sizes on the test capital")
    say(rep, f"The registered book holds at most 3 pairs, 6 legs of Rs {N_LEG / LAKH:g} lakh: Rs 45 lakh of intraday positions. "
             f"Intraday (MIS) margin on shares is about {MARGIN_RATE * 100:.0f}% of value under SEBI's peak-margin rules "
             f"(web-sourced; the discount broker's own rate per stock to be checked), so the book needs about Rs {margin_full:,.0f} of "
             "the test capital. Shares can be bought in any whole number, so the two legs can be matched to within one share.")
    rep.text("")
    sizes_table(rep, sz["cell1"], "cell 1")
    sizes_table(rep, sz["cell2"], "cell 2")

    rep.h("What the test does not include")
    for line in [
        "Survivorship: the set holds today's Nifty 100 only. Names that left (YESBANK, IDEA, INDUSINDBK and others) are "
        "missing; the F&O-by-date rule removes names before they had futures but cannot restore the ones that left. It more "
        "likely flatters the result.",
        "The spread: 0.02% a side is NSE's impact cost for small orders on nine of these names (research/stock-futures-facts.md, "
        "web-sourced); a Rs 7.5 lakh order may pay more. The break-even line shows the room.",
        "The fill: the close of a 5-minute bar is a last traded price, not a price both legs are sure to get at once.",
        "Whole shares, short-sale limits and the closing auction: legs are fractional here; some stocks may not allow an "
        "intraday short on a given day; the data end on 2026-04-09, before NSE's closing auction (from 2026-08-03) moved the "
        "end of continuous trading in F&O stocks to 15:15 and the discount broker's intraday square-off to 15:00.",
    ]:
        say(rep, "- " + line)
    rep.text("")

    rep.h("Verdict")
    for c, name in (("cell1", "Cell (1), 10 return-correlated pairs"), ("cell2", "Cell (2), the notebook's top 3 by price levels")):
        s = S[c]["test"]
        say(rep, f"- {name}: {'PASS' if passed[c] else 'FAIL'}. TEST Rs {s['per_month']:+,.0f} a month, t {fmt_t(s['t_months'])} "
                 f"on {s['months']} months ({s['trades']:,} trades); 2020-2023 Rs {S[c]['half1']['total']:+,.0f}; since 2024 "
                 f"Rs {S[c]['since']['total']:+,.0f}.")
    rep.text("")
    if not all(passed.values()):
        rep.h("Post-mortem (three lines)", level=3)
        for c, name in (("cell1", "Cell 1"), ("cell2", "Cell 2")):
            if passed[c]:
                continue
            s = S[c]["test"]
            say(rep, f"- {name}: TEST Rs {s['per_month']:+,.0f} a month (t {fmt_t(s['t_months'])}); break-even "
                     f"{s['be_leg_pct']:+.4f}% a leg against {leg_pct:.4f}% charged"
                     + (", so the 15-minute stretches did not close by enough to pay the round trip." if s["be_leg_pct"] < leg_pct
                        else ", so the trades paid their cost but not reliably enough for the bar."))
        say(rep, "- Not tried and not to be tuned now: other bar lengths, windows, thresholds, flat times, numbers of pairs or "
                 "hedge ratios; any of them needs its own registered row on data this run has not spent.")
        rep.text("")

    rep.h("Files")
    say(rep, "93_intraday_pairs.py (this test), results/93_intraday_pairs.md (this report), results/93_trades.csv (one row per "
             "trade of every book: cell, pair, the month-end it was chosen at, its rank and correlation then, day, side, signal "
             "and fill times, z in and out, why it ended, minutes held, the four fill prices, profit after cost in rupees at "
             "Rs 7.5 lakh a leg), results/93_selections.csv (every month-end's pairs for both cells), "
             "data/kaggle_nifty100_5min/ (the downloaded set). Run: .venv/bin/python -I 93_intraday_pairs.py --save")
    path = rep.save()
    if save:
        allt = pd.concat([runs[k]["trades"] for k in ("cell1", "cell2", "cell1_now", "cell2_now", "row83")], ignore_index=True)
        allt.drop(columns=["_move"]).to_csv(TRADES_CSV, index=False, date_format="%Y-%m-%d")
        srows = [{"month_end": fm["date"].date(), "cell": c, "rank": s["rank"], "pair": f"{s['a']}/{s['b']}", "corr": s["corr"]}
                 for fm in forms for c in ("cell1", "cell2") for s in fm["sel"][c]]
        pd.DataFrame(srows).to_csv(SEL_CSV, index=False)
        print(f"[saved {TRADES_CSV.relative_to(ROOT)} and {SEL_CSV.relative_to(ROOT)}]")
    return path


if __name__ == "__main__":
    main()
