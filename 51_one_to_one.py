"""
Step 51 - a 1:1 target and stop at any time of day, graded as a bought option.

WHY THIS FILE EXISTS
The owner's Colab script does not always enter at 10:15, and the project never tested a one-to-one trade: a target
the same size as the stop, 5 points against 5, 10 against 10, up to 50, long and short. His words: "it won't always
be 50%". Files 39 and 47 swept targets and stops at FUTURES cost and found nothing; he trades OPTIONS, where a round
trip costs far less than a futures lot. This file measures, for every entry time and size, how often the target is
hit first, and grades it as a bought at-the-money option.

ROADMAP ROW 51, AS REGISTERED 2026-10-01 BEFORE ITS DATA WAS READ (printed in the report as written)
| 51 | 1:1 TARGET AND STOP AT ANY TIME OF DAY (the user's request, 2026-10-01: 'it won't always be 50%') | on
1-minute NIFTY, enter long or short at the close of the 09:20 bar or any 15-minute bar from 09:30 to 15:00 (24
slots); target equals stop at 0.02, 0.04, 0.06, 0.08, 0.12, 0.16 and 0.20% of price, which is about 5, 10, 15, 20,
30, 40 and 50 points at 25,000; a bar touching both counts as the stop; time stop at the 15:15 close. The
measurement is the chance the target is hit first, against 50% and against the small drift NIFTY has intraday. The
full unconditional table is reported. A conditional search (last 15 minutes up or down, last hour up or down,
position in the day's range so far, gap direction, above or below the open, expiry day or not, yesterday's session
direction) selects its best cells on TRAIN only and grades them once on TEST. NULL: flip the sign of each trade's
path AFTER entry at random, keeping the history that conditions it, 200 times, to set the bar for the best cell |
`NIFTY 50_minute.csv`; the 242-day one-minute option workbook to check the best cells on real option prices | TRAIN
2015-2019, TEST 2020 to 2026-05; a points-only table on 2023 onward | graded as an OPTION trade: charges from
costs.py plus a half-spread, and the net cost of holding an option measured on real prices; the futures figure
shown alongside once | a TRAIN-selected cell holds its direction on TEST beyond the max-statistic bar AND makes
money after option costs on TEST | not run | PROPOSED |

THE RULE (expands row 51; this block is printed in the report as written)
    data       data/NIFTY 50_minute.csv, 1-minute NIFTY spot, 09:15-15:30 (mclib's filter), days with at least 300
               bars (mclib.MIN_BARS) and both the 09:15 and the 15:15 bar present. Slot 0 = the 09:15 bar, slot
               360 = the 15:15 bar.
    entry      at the CLOSE of the bar labelled 09:20 (slot 5) or of any bar from 09:30 to 15:00 every 15 minutes
               (slots 15, 30, ..., 345): 24 entry times. A (day, time) is a trade only if that bar is present.
    sizes      target = stop = 0.02, 0.04, 0.06, 0.08, 0.12, 0.16, 0.20% of the entry price (about 5 to 50 points
               at NIFTY 25,000). Long: target above, stop below. Short: the mirror.
    exits      the bars after the entry bar through slot 360 are scanned. Target touched first = a win; stop
               touched first = a loss; a bar whose high and low touch both levels = the STOP; neither by the 15:15
               close = a timeout, closed at that close. Fills for the money: the target at exactly its level, the
               stop at its level or at the bar's open if that is already past it (file 47's rule).
    hit rate   targets / (targets + stops): the chance the target is hit first among trades that resolve before
               15:15. Luck-wobble = sqrt(p(1-p)/n). Distance from 50% = (p - 0.5) / sqrt(0.25/n), in luck-wobbles.
               The 300-trade minimum is applied to these resolved trades, the n a hit rate rests on.
    drift      long minus short hit rate in each cell. The same-minute rule books a stop for BOTH sides, which
               pushes both below 50%; the difference cancels that and isolates NIFTY's intraday drift.
    split      TRAIN 2015-01-09 to 2019-12-31, TEST 2020-01-01 to 2026-05-15. The full grid uses every year.
    conditions read at the entry bar's close from the day so far and the day before; 18 values in all:
               every day; last 15 minutes up / down (close against the close 15 bars earlier; from 09:30); last 60
               minutes up / down (from 10:15); place in the day's range so far, (close - low) / (high - low) over
               09:15 to the entry bar: lower, middle or upper third; overnight gap (today's 09:15 open against
               yesterday's last close) up above +0.15%, flat, down below -0.15%; price above / below the day's
               09:15 open; expiry day or not (monthly NIFTY expiries before 2019-02-14, weekly from then, file 36's
               calendar loaded read-only); yesterday's session (its close against its open) up above +0.25%,
               flat, down below -0.25%. A zero move counts as down (mclib's convention). A value that cannot be
               read (no bar, a zero range, no valid yesterday) leaves that trade out of that condition only.
    search     a cell = entry time x size x condition value. Long and short in a cell are mirror images and count
               as ONE test, scored by the better side: max(distance of the long, distance of the short). This
               departs from a plain |distance from 50%| for one reason: the same-minute rule pushes both sides
               below 50%, so a long far below 50% does not make the short a winner. On TRAIN every cell with at
               least 300 resolved trades is ranked by that score; the top 20 and their better side are frozen and
               graded ONCE on TEST.
    NULL       for each (day, entry time) one random sign, shared by every size and condition. A flip mirrors
               the path after entry around the entry price, which turns the long's outcome into the short's
               exactly; the history before entry, and so every condition, is untouched. 200 repetitions, numpy
               default_rng(51). On each: the largest better-side score anywhere in the grid, over cells with at
               least 300 resolved trades. The 95th percentile of the 200 is the bar. It is computed on TEST, where
               the verdict is read; the same bar on TRAIN is shown for the selection, and on all years for the
               full unconditional table.
    points     the same grid on 2023-01-01 to 2026-05-15 with literal 5, 10, 15, 20, 30, 40, 50 points.
    OPTION     a bought at-the-money option (the strike nearest the index): the call for long, the put for short,
               one lot of 75, delta 0.5 (an at-the-money option moves about half a point per index point). Rupee
               target W = 0.5 x the index move x 75. Charges C = costs.option_round_trip(premium x 75, premium
               out x 75, legs=1) at the discount broker + an ASSUMED half-spread of Rs 0.50 per unit per side (Rs 75 a round
               trip) + the net cost of time. Break-even hit rate = 0.5 + C / (2W).
    premium    typical at-the-money premium = the median, over the workbook's days and the 24 entry times, of
               (call close + put close) / 2 at the strike nearest the index, as a share of the index; ordinary
               and expiry days separately. A trade's premium = that share x its entry price.
    time cost  the net cost of holding one at-the-money option, measured on file 43's own trade in the workbook:
               the straddle sold at the 10:16 close and bought back at the 15:15 close fell Rs 107.8 a lot in
               price on ordinary days, Rs 53.9 per option over 299 minutes, and Rs 759 per option on expiry days
               (recomputed at run time). Row 43's headline Rs +59 is that SELLER'S figure after his own charges;
               a buyer pays his own charges on top, so the Rs 30 per option quoted when this file was commissioned
               is shown as a sensitivity only. Charged per minute held, prorated linearly, scaled by entry price /
               the workbook's median index. APPROXIMATE: time decay is not linear in the day; file 52 measures it.
    money      per trade, at its own entry level: + W on a target; minus 0.5 x the stop move x 75 on a stop;
               0.5 x the move to the 15:15 close x 75 on a timeout; less C, each day charged its own ordinary or
               expiry-day time cost. The grids show break-even at NIFTY 25,000, which is what he needs today.
    futures    one column: the break-even hit rate for one NIFTY futures lot (delta 1, no time cost),
               0.5 + costs.futures_round_trip(price x 75) / (2 x move x 75). Shown for the instrument he does not trade.
    real price for the five of the 20 with the highest TEST score, on the workbook's days (2025-07-03 to
               2026-06-30): the index path from sheet Spot_1min; buy the call (long) or put (short) at the close
               of the entry bar, at the workbook strike nearest the index then; sell it at the close of the bar in
               which the index touched its target or stop, or at 15:15. The workbook holds only the 09:15
               at-the-money strike on most days, so a later entry trades an option that has drifted in or out of
               the money. Charges and spread as above; no time cost, which is inside the real prices.
    PASS       a TRAIN-selected cell's TEST score, on its TRAIN side, is above the TEST null bar AND its TEST
               average rupees per trade after option costs, at its own entry levels, is above zero.
    sizing     only if it passes: The test capital; a bought option needs its premium, not margin; all-in = capital /
               (premium x 75); risk-managed = the most lots whose worst run on TEST stays at or under 20%.

KNOWN LIMITS, stated up front
    One-minute bars cannot say which level was touched first inside a minute; the rule counts that as a stop,
    which is cautious and matters most at the small sizes. The option is modelled with a fixed delta of 0.5 and a
    prorated time cost; the only real-price check is one year. Index spot, not futures, drives every exit.

Run:
  .venv/bin/python 51_one_to_one.py
  .venv/bin/python 51_one_to_one.py --save

THE SPREAD: a bought leg pays costs.option_half_spread(minute, days to expiry) at its entry bar and at its exit bar,
row 62's measured medians (results/62_real_spread.md), in the model and in the real-price check alike.

ADDED AFTER THE FIRST RUN, never part of the grade: the break-even that also counts trades reaching neither level
(they pay charges with no target), every unconditional cell's average rupees after option costs, the passing cell's
year-by-year table and money by outcome, its figure worked at NIFTY 25,000 and as a futures lot, and the real-price
check split by expiry day. The rule above, the search, the null and the gate were not changed.
"""
import argparse
import importlib.util
import textwrap
import time

import numpy as np
import pandas as pd
from scipy.stats import ttest_1samp

import costs
from mclib import (CAPITAL, DATA, DD_LIMIT, LOT, MIN_BARS, ROOT, Report, add_legs, load_official_daily,
                   load_tradeable_daily, of, rs, size_on_capital, worst_run_rs)

WRAP = 140
MINUTE_CSV = DATA / "NIFTY 50_minute.csv"
XLSX = DATA / "options" / "nifty_1y_1min.xlsx"
SLOTS = [5] + list(range(15, 346, 15))          # 09:20, then 09:30 ... 15:00
EXIT_SLOT, NBAR = 360, 375                      # 15:15; 09:15-15:29
SIZES = [0.02, 0.04, 0.06, 0.08, 0.12, 0.16, 0.20]     # percent of the entry price
POINTS = [5, 10, 15, 20, 30, 40, 50]
REF = 25_000                                    # the index level the grids' break-even is worked at
TEST_FROM, POINTS_FROM = pd.Timestamp("2020-01-01"), pd.Timestamp("2023-01-01")
MIN_N, TOP, REPS, SEED, CHECK = 300, 20, 200, 51, 5
# THE SPREAD: one bought leg pays costs.option_half_spread at its entry minute and again at its exit minute, by days to
# expiry (0, 1, 2 or more), row 62's measured medians; see HSTAB and spread_grid below
DELTA = 0.5
GAP_FLAT, SESS_FLAT = 0.15, 0.25
BRIEF_TIME_RS = 30.0                            # Rs per option per five hours, as commissioned: sensitivity only
ROW43_IN, ROW43_OUT = 61, 360                   # file 43's 10:16 and 15:15 bars
BIG = 10_000

CONDS = [("every", 0, "every day"),
         ("l15", 1, "last 15 minutes up"), ("l15", 0, "last 15 minutes down"),
         ("l60", 1, "last 60 minutes up"), ("l60", 0, "last 60 minutes down"),
         ("third", 0, "lower third of the day's range"), ("third", 1, "middle third of the day's range"),
         ("third", 2, "upper third of the day's range"),
         ("gap", 2, "gap up"), ("gap", 1, "gap flat"), ("gap", 0, "gap down"),
         ("open", 1, "above the day's open"), ("open", 0, "below the day's open"),
         ("expiry", 1, "expiry day"), ("expiry", 0, "not an expiry day"),
         ("yest", 2, "yesterday's session up"), ("yest", 1, "yesterday's session flat"),
         ("yest", 0, "yesterday's session down")]


def say(rep, text):
    lines = textwrap.wrap(text, WRAP)
    if len(lines) > 4:
        print(f"[style] paragraph of {len(lines)} lines: {text[:60]}...")
    rep.text("\n".join(lines))


def table(rep, df: pd.DataFrame):
    """A markdown table that keeps every cell exactly as formatted (signs, trailing zeros), numbers right-aligned."""
    rep.parts.append(df.to_markdown(index=True, disable_numparse=True,
                                    colalign=("left",) + ("right",) * df.shape[1]) + "\n")
    print(df.to_string())


WHEN = {("every", 0): "on any day", ("l15", 1): "after the last 15 minutes rose", ("l15", 0): "after the last 15 minutes fell",
        ("l60", 1): "after the last hour rose", ("l60", 0): "after the last hour fell",
        ("third", 0): "with the index in the lower third of the day's range so far",
        ("third", 1): "with the index in the middle third of the day's range so far",
        ("third", 2): "with the index in the upper third of the day's range so far",
        ("gap", 2): "on a gap-up day", ("gap", 1): "on a flat-opening day", ("gap", 0): "on a gap-down day",
        ("open", 1): "with the index above the day's open", ("open", 0): "with the index below the day's open",
        ("expiry", 1): "on expiry day", ("expiry", 0): "on a day that is not an expiry day",
        ("yest", 2): "after an up session yesterday", ("yest", 1): "after a flat session yesterday",
        ("yest", 0): "after a down session yesterday"}


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def hhmm(slot):
    return f"{(555 + slot) // 60:02d}:{(555 + slot) % 60:02d}"


# the measured half-spread, Rs a unit a side, for every bar of the day (rows) and days to expiry 0, 1, 2 or more (columns)
HSTAB = np.array([[costs.option_half_spread(hhmm(s), b) for b in (0, 1, 2)] for s in range(375)])


def dte_buckets(day_list, exp_set, cal) -> np.ndarray:
    """0 on an expiry day, 1 on the trading day before one, 2 otherwise, on the trading calendar `cal`."""
    cal = sorted(set(pd.DatetimeIndex(cal)) | set(pd.DatetimeIndex(day_list)))
    nxt = dict(zip(cal[:-1], cal[1:]))
    return np.array([0 if d in exp_set else 1 if nxt.get(d) in exp_set else 2 for d in day_list], np.int8)


def spread_grid(Pd: dict, dteb: np.ndarray) -> np.ndarray:
    """Rupees of spread for every day x entry time x size, one bought leg of one lot: the measured half-spread at the
    entry bar and at the exit bar (entry + minutes held: the touch, or 15:15)."""
    shape = Pd["mins"].shape
    s_in = np.broadcast_to(np.array(SLOTS)[None, :, None], shape)
    b = np.broadcast_to(dteb[:, None, None], shape)
    return LOT * (HSTAB[s_in, b] + HSTAB[s_in + Pd["mins"], b])


def size_label(sz):
    return f"{sz:.2f}% (~{sz / 100 * REF:.0f} pts)"


def tstat(x):
    x = np.asarray(x, float)
    return float(ttest_1samp(x, 0.0).statistic) if len(x) > 1 and np.std(x) > 0 else np.nan


def months_spanned(idx) -> int:
    idx = pd.DatetimeIndex(idx)
    return (idx.max().year - idx.min().year) * 12 + idx.max().month - idx.min().month + 1


# ----------------------------------------------------------------------------- data
def to_arrays(mn: pd.DataFrame):
    """(days, O, H, L, C, ok): one row per day, one column per minute 09:15..15:29; NaN where a minute is missing.
    ok = at least MIN_BARS bars in 09:15-15:30 and both the 09:15 and the 15:15 bar present."""
    day = mn.index.normalize()
    slot = (mn.index.hour * 60 + mn.index.minute).values - 555
    days = pd.DatetimeIndex(sorted(day.unique()))
    di = days.get_indexer(day)
    bars = np.bincount(di, minlength=len(days))
    keep = (slot >= 0) & (slot < NBAR)
    arr = {}
    for c in ("open", "high", "low", "close"):
        a = np.full((len(days), NBAR), np.nan)
        a[di[keep], slot[keep]] = mn[c].values[keep]
        arr[c] = a
    ok = (bars >= MIN_BARS) & ~np.isnan(arr["close"][:, 0]) & ~np.isnan(arr["close"][:, EXIT_SLOT])
    return days[ok], arr["open"][ok], arr["high"][ok], arr["low"][ok], arr["close"][ok]


def daily_like_mclib(mn: pd.DataFrame) -> pd.DataFrame:
    """mclib.load_tradeable_daily's collapse, for a minute frame that is not the project's CSV (the workbook)."""
    mn = mn.between_time("09:15", "15:30")
    g = mn.groupby(mn.index.normalize())
    df = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                       "close": g["close"].last(), "bars": g.size()})
    df["valid"] = df["bars"] >= MIN_BARS
    return df


def expiry_calendar():
    f36 = load("f36", "36_short_vol_rescore.py")
    td = load_official_daily("2014-01-01").index
    wk = f36.weekly_expiries(td)["expiry"]
    mo = f36.monthly_expiries(td)["expiry"]
    return set(mo[mo < f36.WEEKLY_FIRST_EXPIRY]) | set(wk), td.max()


def conditions(days, O, H, L, C, legs: pd.DataFrame, is_exp: np.ndarray) -> dict:
    """Each family as a (days x 24) int8 array; -1 = cannot be read."""
    nd, ns = len(days), len(SLOTS)
    E = C[:, SLOTS]
    has = ~np.isnan(E)
    out = {"every": np.where(has, 0, -1).astype(np.int8)}
    for fam, back in (("l15", 15), ("l60", 60)):
        a = np.full((nd, ns), -1, np.int8)
        for j, s in enumerate(SLOTS):
            if s >= back:
                prev = C[:, s - back]
                okj = has[:, j] & ~np.isnan(prev)
                a[okj, j] = (E[okj, j] > prev[okj]).astype(np.int8)
        out[fam] = a
    hi = np.fmax.accumulate(H, axis=1)[:, SLOTS]
    lo = np.fmin.accumulate(L, axis=1)[:, SLOTS]
    with np.errstate(invalid="ignore", divide="ignore"):
        pos = (E - lo) / (hi - lo)
    third = np.where(pos < 1 / 3, 0, np.where(pos > 2 / 3, 2, 1)).astype(np.int8)
    third[~has | ~(hi > lo)] = -1
    out["third"] = third
    op = O[:, [0]]
    out["open"] = np.where(has, (E > op).astype(np.int8), -1).astype(np.int8)
    gap = legs["gap_pct"].reindex(days).values
    yest = legs["sess_pct"].shift(1).reindex(days).values
    for fam, x, band in (("gap", gap, GAP_FLAT), ("yest", yest, SESS_FLAT)):
        v = np.where(x > band, 2, np.where(x < -band, 0, 1)).astype(np.int8)
        v[np.isnan(x)] = -1
        out[fam] = np.where(has, v[:, None], -1).astype(np.int8)
    out["expiry"] = np.where(has, is_exp.astype(np.int8)[:, None], -1).astype(np.int8)
    return out


def masks(cond: dict) -> np.ndarray:
    """(days x 24 x 18) boolean: this trade belongs to this condition value."""
    return np.stack([cond[f] == v for f, v, _ in CONDS], axis=2)


# ----------------------------------------------------------------------------- first passage
def passage(O, H, L, C, sizes, pct=True) -> dict:
    """For every day x entry time x size: the bar (counted from the one after entry) of the first touch of the upper
    level (iu) and the lower level (idn), BIG if none by 15:15; the long's and the short's index move in points under
    the fill rule; minutes held to target, stop or 15:15."""
    nd, ns, nk = C.shape[0], len(SLOTS), len(sizes)
    iu = np.full((nd, ns, nk), BIG, np.int32)
    idn = iu.copy()
    lpts = np.full((nd, ns, nk), np.nan)
    spts = lpts.copy()
    dist = lpts.copy()
    mins = np.zeros((nd, ns, nk), np.int32)
    c_exit = C[:, EXIT_SLOT]
    rows = np.arange(nd)
    for j, s in enumerate(SLOTS):
        E = C[:, s]
        seg = slice(s + 1, EXIT_SLOT + 1)
        hc = np.maximum.accumulate(np.where(np.isnan(H[:, seg]), -np.inf, H[:, seg]), axis=1)
        lc = np.minimum.accumulate(np.where(np.isnan(L[:, seg]), np.inf, L[:, seg]), axis=1)
        o = O[:, seg]
        for k, sz in enumerate(sizes):
            d = E * sz / 100 if pct else np.full(nd, float(sz))
            up, dn = E + d, E - d
            with np.errstate(invalid="ignore"):
                bu, bd = hc >= up[:, None], lc <= dn[:, None]
            a = np.where(bu[:, -1], bu.argmax(1), BIG)
            b = np.where(bd[:, -1], bd.argmax(1), BIG)
            first = np.minimum(a, b)
            res = first < BIG
            o_a, o_b = o[rows, np.where(a < BIG, a, 0)], o[rows, np.where(b < BIG, b, 0)]
            lex = np.where(a < b, up, np.where(res, np.minimum(dn, o_b), c_exit))
            sex = np.where(b < a, dn, np.where(res, np.maximum(up, o_a), c_exit))
            iu[:, j, k], idn[:, j, k] = a, b
            lpts[:, j, k], spts[:, j, k], dist[:, j, k] = lex - E, E - sex, d
            mins[:, j, k] = np.where(res, first + 1, EXIT_SLOT - s)
    res = np.minimum(iu, idn) < BIG
    return {"iu": iu, "idn": idn, "res": res, "lt": iu < idn, "st": idn < iu, "tie": (iu == idn) & res,
            "lpts": lpts, "spts": spts, "dist": dist, "mins": mins}


def counts(P: dict, M: np.ndarray, dmask: np.ndarray) -> dict:
    """Sums over the days in dmask for every entry time x size x condition value."""
    W = (M & dmask[:, None, None]).astype(np.float64)
    f = lambda x: np.einsum("djk,djc->jkc", x.astype(np.float64), W, optimize=True)
    trades = np.broadcast_to(W.sum(0)[:, None, :], (len(SLOTS), P["res"].shape[2], W.shape[2])).copy()
    n, lt, st, tie = f(P["res"]), f(P["lt"]), f(P["st"]), f(P["tie"])
    mins_all = f(P["mins"])
    mins_res = f(P["mins"] * P["res"])
    with np.errstate(invalid="ignore", divide="ignore"):
        zl, zs = (2 * lt - n) / np.sqrt(n), (2 * st - n) / np.sqrt(n)
    return {"trades": trades, "n": n, "lt": lt, "st": st, "tie": tie, "zl": zl, "zs": zs,
            "score": np.maximum(zl, zs), "mins_all": mins_all, "mins_res": mins_res}


def null_max(P: dict, M: np.ndarray, dmask: np.ndarray, flips: np.ndarray, base: dict) -> np.ndarray:
    """The largest better-side score anywhere in the grid on each of the sign-flipped histories."""
    dd = P["st"].astype(np.float64) - P["lt"].astype(np.float64)
    nd, ns, nk = dd.shape
    nc = M.shape[2]
    out = np.full(flips.shape[0], -np.inf)
    for j in range(ns):
        Wj = (M[:, j, :] & dmask[:, None]).astype(np.float64)
        B = (dd[:, j, :, None] * Wj[:, None, :]).reshape(nd, nk * nc)
        X = flips[:, :, j].astype(np.float64) @ B
        n, lt, st = (base[x][j].reshape(-1) for x in ("n", "lt", "st"))
        ok = n >= MIN_N
        if not ok.any():
            continue
        sq = np.sqrt(n[ok])
        zl = (2 * (lt[ok] + X[:, ok]) - n[ok]) / sq
        zs = (2 * (st[ok] - X[:, ok]) - n[ok]) / sq
        out = np.maximum(out, np.maximum(zl, zs).max(1))
    return out


# ----------------------------------------------------------------------------- option money
class OptionModel:
    def __init__(self, prem_ord, prem_exp, t_ord, t_exp, e_wb):
        self.prem_ord, self.prem_exp, self.t_ord, self.t_exp, self.e_wb = prem_ord, prem_exp, t_ord, t_exp, e_wb

    def charges(self, E, is_exp, pts=0.0, *, sp):
        """The discount broker's round trip on a typical premium plus sp, the measured spread each trade pays (Rs a lot)."""
        prem = np.where(is_exp, self.prem_exp, self.prem_ord) * E
        out = np.maximum(prem + DELTA * pts, 0.05)
        return costs.option_round_trip(prem * LOT, out * LOT) + sp

    def time_rs(self, E, is_exp, minutes, t_ord=None):
        rate = np.where(is_exp, self.t_exp, self.t_ord if t_ord is None else t_ord)
        return minutes * rate * E / self.e_wb

    def money(self, pts, E, is_exp, minutes, t_ord=None, *, sp):
        return DELTA * pts * LOT - self.charges(E, is_exp, pts, sp=sp) - self.time_rs(E, is_exp, minutes, t_ord)

    def breakeven(self, dist, E, is_exp, minutes, t_ord=None, *, sp):
        """0.5 + C / 2W on these trades' averages; W = 0.5 x the level distance x 75."""
        W = np.mean(DELTA * dist * LOT)
        C = np.mean(self.charges(E, is_exp, sp=sp) + self.time_rs(E, is_exp, minutes, t_ord))
        return 0.5 + C / (2 * W)


def futures_breakeven(move_pct):
    notional = REF * LOT
    return 0.5 + costs.futures_round_trip(notional) / (2 * move_pct / 100 * notional)


# ----------------------------------------------------------------------------- the workbook
def load_workbook():
    x = pd.read_excel(XLSX, sheet_name=None)
    opt, spot = x["ATM_Options_1min"], x["Spot_1min"]
    sp = spot.rename(columns=str.lower)
    sp.index = pd.to_datetime(spot["Date"] + " " + spot["Time"])
    sp = sp[["open", "high", "low", "close"]].sort_index()
    opt = opt.copy()
    opt["slot"] = opt["Time"].str[:2].astype(int) * 60 + opt["Time"].str[3:5].astype(int) - 555
    opt["day"] = pd.to_datetime(opt["Date"])
    book = {}
    for (d, k, t), g in opt.groupby(["day", "Strike", "Type"]):
        a = np.full(NBAR, np.nan)
        okg = (g["slot"] >= 0) & (g["slot"] < NBAR)
        a[g["slot"][okg].values] = g["Close"][okg].values
        book[(d, int(k), t)] = a
    strikes = opt.groupby("day")["Strike"].apply(lambda s: sorted(int(v) for v in s.unique())).to_dict()
    exp_days = set(opt.loc[opt["Date"] == opt["Expiry"], "day"])
    return sp, book, strikes, exp_days


def measure_option_inputs(wdays, wC, book, strikes, wexp):
    """Row 43's trade for the time cost, and the typical at-the-money premium as a share of the index."""
    rows = []
    for i, d in enumerate(wdays):
        if d not in strikes:
            continue
        k = int(round(wC[i, 0] / 50) * 50)
        if (d, k, "CE") not in book or (d, k, "PE") not in book:
            continue
        ce, pe = book[(d, k, "CE")], book[(d, k, "PE")]
        a, z = ce[ROW43_IN] + pe[ROW43_IN], ce[ROW43_OUT] + pe[ROW43_OUT]
        if np.isnan(a) or np.isnan(z):
            continue
        rows.append({"day": d, "exp": d in wexp, "decay_rs": (a - z) * LOT, "E": wC[i, ROW43_IN]})
    r = pd.DataFrame(rows)
    prem = []
    for i, d in enumerate(wdays):
        for s in SLOTS:
            E = wC[i, s]
            if d not in strikes or np.isnan(E):
                continue
            k = min(strikes[d], key=lambda v: (abs(v - E), v))
            ce, pe = book.get((d, k, "CE")), book.get((d, k, "PE"))
            if ce is None or pe is None or np.isnan(ce[s]) or np.isnan(pe[s]):
                continue
            prem.append({"exp": d in wexp, "share": (ce[s] + pe[s]) / 2 / E})
    p = pd.DataFrame(prem)
    minutes = ROW43_OUT - ROW43_IN
    return {"n_ord": int((~r["exp"]).sum()), "n_exp": int(r["exp"].sum()),
            "decay_ord": r.loc[~r["exp"], "decay_rs"].mean() / 2, "decay_exp": r.loc[r["exp"], "decay_rs"].mean() / 2,
            "straddle_ord": r.loc[~r["exp"], "decay_rs"].mean(), "minutes": minutes, "e_wb": float(r["E"].median()),
            "prem_ord": float(p.loc[~p["exp"], "share"].median()), "prem_exp": float(p.loc[p["exp"], "share"].median())}


def real_price_check(cells, wdays, wP, wM, wC, book, strikes, wexp, model, wsp):
    """Buy the call or put at the entry close, sell at the close of the bar where the index resolved, or 15:15."""
    is_exp = np.array([d in wexp for d in wdays])
    out = []
    for c in cells:
        j, k, ci, side = c["j"], c["k"], c["c"], c["side"]
        s = SLOTS[j]
        typ = "CE" if side == "long" else "PE"
        pts_arr = wP["lpts"] if side == "long" else wP["spts"]
        tgt_arr = wP["lt"] if side == "long" else wP["st"]
        trades, missing = [], 0
        for i in np.where(wM[:, j, ci])[0]:
            d, E = wdays[i], wC[i, s]
            first = min(wP["iu"][i, j, k], wP["idn"][i, j, k])
            xbar = s + 1 + first if first < BIG else EXIT_SLOT
            K = min(strikes.get(d, [np.nan]), key=lambda v: (abs(v - E), v))
            a = book.get((d, K, typ))
            if a is None or np.isnan(a[s]) or np.isnan(a[xbar]):
                missing += 1
                continue
            buy, sell = a[s], a[xbar]
            sp_i = wsp[i, j, k]                    # the measured half-spread at the entry bar and at the exit bar
            pnl = (sell - buy) * LOT - costs.option_round_trip(buy * LOT, sell * LOT) - sp_i
            mdl = model.money(pts_arr[i, j, k], E, is_exp[i], wP["mins"][i, j, k], sp=sp_i)
            trades.append({"pnl": pnl, "model": mdl, "res": bool(wP["res"][i, j, k]), "tgt": bool(tgt_arr[i, j, k]),
                           "exp": bool(is_exp[i]),
                           "itm": (E - K) if typ == "CE" else (K - E), "prem": buy})
        t = pd.DataFrame(trades)
        out.append({**c, "t": t, "missing": missing})
    return out


# ----------------------------------------------------------------------------- tables
def grid_table(C_, side, bar, be_rows, extra_rows, sizes, labeler):
    """Rows = entry times, columns = sizes, cells = the hit rate in percent; a * marks a score above the bar."""
    ci = 0
    body = {}
    for k, sz in enumerate(sizes):
        col = []
        for j in range(len(SLOTS)):
            n = C_["n"][j, k, ci]
            hits = C_["lt"][j, k, ci] if side == "long" else C_["st"][j, k, ci]
            z = C_["zl"][j, k, ci] if side == "long" else C_["zs"][j, k, ci]
            mark = "*" if (bar is not None and n >= MIN_N and z > bar) else ""
            col.append(f"{hits / n * 100:.1f}{mark}" if n else "-")
        body[labeler(sz)] = col
    df = pd.DataFrame(body, index=[hhmm(s) for s in SLOTS])
    for label, vals in list(be_rows.items()) + list(extra_rows.items()):
        df.loc[label] = vals
    df.index.name = "entry time"
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    t0 = time.time()

    # ------------------------------------------------------------------ data
    mn = pd.read_csv(MINUTE_CSV, parse_dates=["date"]).set_index("date").sort_index().between_time("09:15", "15:30")
    days, O, H, L, C = to_arrays(mn)
    legs = add_legs(load_tradeable_daily())
    exp_set, cal_end = expiry_calendar()
    is_exp = np.array([d in exp_set for d in days])
    cond = conditions(days, O, H, L, C, legs, is_exp)
    M = masks(cond)
    E = C[:, SLOTS]
    has = ~np.isnan(E)
    train = days < TEST_FROM
    test = ~train
    everyday = np.ones(len(days), bool)
    print(f"[data] {len(days)} clean days {days.min().date()} to {days.max().date()}, TRAIN {train.sum()}, TEST {test.sum()}; "
          f"expiry days {is_exp.sum()} ({time.time() - t0:.0f}s)")

    P = passage(O, H, L, C, SIZES, pct=True)
    cal_td = load_official_daily("2014-01-01").index
    dteb = dte_buckets(days, exp_set, cal_td)
    SPG = spread_grid(P, dteb)
    print(f"[passage] percent grid done; days by days to expiry {np.bincount(dteb).tolist()}; mean spread a trade Rs "
          f"{SPG[np.broadcast_to(has[:, :, None], SPG.shape)].mean():.2f} ({time.time() - t0:.0f}s)")
    full = counts(P, M, everyday)
    tr, te = counts(P, M, train), counts(P, M, test)

    rng = np.random.default_rng(SEED)
    flips = rng.integers(0, 2, size=(REPS, len(days), len(SLOTS)), dtype=np.int8)
    bar_te_draws = null_max(P, M, test, flips, te)
    bar_tr_draws = null_max(P, M, train, flips, tr)
    full0 = counts(P, M[:, :, :1], everyday)
    bar_full_draws = null_max(P, M[:, :, :1], everyday, flips, full0)
    bar_te, bar_tr, bar_full = (float(np.percentile(x, 95)) for x in (bar_te_draws, bar_tr_draws, bar_full_draws))
    print(f"[null] bars: TEST {bar_te:.2f}, TRAIN {bar_tr:.2f}, full unconditional {bar_full:.2f} ({time.time() - t0:.0f}s)")

    # ------------------------------------------------------------------ the workbook: option inputs and the check days
    sp, book, strikes, wexp = load_workbook()
    wdays, wO, wH, wL, wC = to_arrays(sp)
    oi = measure_option_inputs(wdays, wC, book, strikes, wexp)
    t_ord, t_exp = oi["decay_ord"] / oi["minutes"], oi["decay_exp"] / oi["minutes"]
    t_brief = BRIEF_TIME_RS / 300
    model = OptionModel(oi["prem_ord"], oi["prem_exp"], t_ord, t_exp, oi["e_wb"])
    print(f"[options] time cost per option: ordinary Rs {oi['decay_ord']:.1f}, expiry Rs {oi['decay_exp']:.1f} per "
          f"{oi['minutes']} min; premium share ordinary {oi['prem_ord'] * 100:.3f}%, expiry {oi['prem_exp'] * 100:.3f}% "
          f"({time.time() - t0:.0f}s)")

    # ------------------------------------------------------------------ the search
    cand = []
    for j in range(len(SLOTS)):
        for k in range(len(SIZES)):
            for c in range(len(CONDS)):
                if tr["n"][j, k, c] >= MIN_N:
                    cand.append((tr["score"][j, k, c], j, k, c))
    cand.sort(key=lambda x: (-x[0], x[1], x[2], x[3]))
    top = []
    for rank, (sc, j, k, c) in enumerate(cand[:TOP], 1):
        side = "long" if tr["zl"][j, k, c] >= tr["zs"][j, k, c] else "short"
        hits_tr = tr["lt"][j, k, c] if side == "long" else tr["st"][j, k, c]
        hits_te = te["lt"][j, k, c] if side == "long" else te["st"][j, k, c]
        z_te = te["zl"][j, k, c] if side == "long" else te["zs"][j, k, c]
        sel = M[:, j, c] & test
        pts = (P["lpts"] if side == "long" else P["spts"])[sel, j, k]
        Ei, xi, mi, di = E[sel, j], is_exp[sel], P["mins"][sel, j, k], P["dist"][sel, j, k]
        rr = P["res"][sel, j, k]
        spi = SPG[sel, j, k]
        money = model.money(pts, Ei, xi, mi, sp=spi)
        money30 = model.money(pts, Ei, xi, mi, t_ord=t_brief, sp=spi)
        need = model.breakeven(di[rr], Ei[rr], xi[rr], mi[rr], sp=spi[rr])
        need30 = model.breakeven(di[rr], Ei[rr], xi[rr], mi[rr], t_ord=t_brief, sp=spi[rr])
        # the hit rate that makes the average trade zero once trades that reach neither level are counted: they pay
        # charges without a target, so this sits above the formula's figure when many trades time out
        tg = (P["lt"] if side == "long" else P["st"])[sel, j, k]
        r_ = rr.mean()
        A_, B_ = money[tg].mean(), money[rr & ~tg].mean()
        X_ = money[~rr].mean() if (~rr).any() else 0.0
        need_all = (-(1 - r_) * X_ / r_ - B_) / (A_ - B_)
        top.append({"rank": rank, "j": j, "k": k, "c": c, "side": side, "score_tr": sc, "n_tr": tr["n"][j, k, c],
                    "hit_tr": hits_tr / tr["n"][j, k, c], "n_te": te["n"][j, k, c], "hit_te": hits_te / te["n"][j, k, c],
                    "z_te": z_te, "clears": bool(z_te > bar_te), "need": need, "need30": need30, "need_all": need_all,
                    "money": money, "money30": money30, "days": days[sel], "E": Ei, "prem": np.where(xi, oi["prem_exp"],
                                                                                                    oi["prem_ord"]) * Ei})
    for c in top:
        c["mean"], c["t"] = float(np.mean(c["money"])), tstat(c["money"])
        c["pass"] = bool(c["clears"] and c["mean"] > 0)
    passed = [c for c in top if c["pass"]]
    by_test = sorted(top, key=lambda c: -c["z_te"])
    best = passed[0] if passed else by_test[0]
    print(f"[search] {len(cand)} eligible TRAIN cells; top score {cand[0][0]:.2f}; held on TEST (z>0) "
          f"{sum(c['z_te'] > 0 for c in top)}, above the bar {sum(c['clears'] for c in top)}, pass {len(passed)} "
          f"({time.time() - t0:.0f}s)")

    # ------------------------------------------------------------------ the points table
    pmask = days >= POINTS_FROM
    PP = passage(O, H, L, C, POINTS, pct=False)
    SPP = spread_grid(PP, dteb)
    pc = counts(PP, M[:, :, :1], pmask)

    # ------------------------------------------------------------------ the real-price check
    wlegs = add_legs(daily_like_mclib(sp))
    wis_exp = np.array([d in wexp for d in wdays])
    wcond = conditions(wdays, wO, wH, wL, wC, wlegs, wis_exp)
    wM = masks(wcond)
    wP = passage(wO, wH, wL, wC, SIZES, pct=True)
    wsp = spread_grid(wP, dte_buckets(wdays, wexp, cal_td))
    checked = real_price_check(by_test[:CHECK], wdays, wP, wM, wC, book, strikes, wexp, model, wsp)
    overlap = (wdays >= days.min()) & (wdays <= min(days.max(), cal_end))
    cal_match = sum((d in exp_set) == (d in wexp) for d in wdays[overlap])
    print(f"[real] check done ({time.time() - t0:.0f}s)")

    # ================================================================== numbers the report needs
    k_all = range(len(SIZES))
    fz = [(max(full["zl"][j, k, 0], full["zs"][j, k, 0]), j, k,
           "long" if full["zl"][j, k, 0] >= full["zs"][j, k, 0] else "short") for j in range(len(SLOTS)) for k in k_all]
    fz.sort(key=lambda x: -x[0])
    zb, jb, kb, sb = fz[0]
    hb = (full["lt"] if sb == "long" else full["st"])[jb, kb, 0] / full["n"][jb, kb, 0]
    n_beyond_full = sum(1 for x in fz if x[0] > bar_full)
    beyond = [x for x in fz if x[0] > bar_full]
    if beyond and len({(x[2], x[3]) for x in beyond}) == 1:
        beyond_txt = (f", all {beyond[0][3]}s at {SIZES[beyond[0][2]]:.2f}% entered at "
                      + ", ".join(hhmm(SLOTS[x[1]]) for x in sorted(beyond, key=lambda x: x[1])))
    elif beyond:
        beyond_txt = " (" + "; ".join(f"{x[3]} {hhmm(SLOTS[x[1]])} {SIZES[x[2]]:.2f}%" for x in beyond) + ")"
    else:
        beyond_txt = ""
    lt0 = (P["lt"] & has[:, :, None]).sum((1, 2)).astype(float)
    st0 = (P["st"] & has[:, :, None]).sum((1, 2)).astype(float)
    n0 = (P["res"] & has[:, :, None]).sum((1, 2)).astype(float)
    lms = (lt0.sum() - st0.sum()) / n0.sum()
    lms_se = np.sqrt((((lt0 - st0) - lms * n0) ** 2).sum()) / n0.sum()
    tie_share = [P["tie"][:, :, k][has].mean() for k in k_all]
    tie_0920 = P["tie"][:, 0, 0][has[:, 0]].mean()
    mres = [full["mins_res"][:, k, 0].sum() / full["n"][:, k, 0].sum() for k in k_all]
    # the average measured spread a size's trades paid, ordinary days and expiry days: the break-even rows use it
    sptyp = {(k, ex): float(SPG[:, :, k][has & (is_exp[:, None] == ex)].mean()) for k in k_all for ex in (False, True)}
    pk_has = has & pmask[:, None]
    sptyp_p = {(k, ex): float(SPP[:, :, k][pk_has & (is_exp[:, None] == ex)].mean()) for k in range(len(POINTS))
               for ex in (False, True)}
    be_at = lambda sz, exp, mins, k, t=None: model.breakeven(np.array([sz / 100 * REF]), np.array([REF]), np.array([exp]),
                                                             np.array([mins]), t, sp=sptyp[(k, exp)])
    be5, be50 = be_at(SIZES[0], False, mres[0], 0), be_at(SIZES[-1], False, mres[-1], len(SIZES) - 1)
    clear = [c for c in top if c["clears"]]
    clear_where = sorted({(hhmm(SLOTS[c["j"]]), c["side"]) for c in clear})
    # every unconditional cell's average rupees per trade after option costs, trades that reach neither level included:
    # the percent grid worked at NIFTY 25,000 over every year, the points grid at its own index levels from 2023
    xb = is_exp[:, None, None]
    cell_rs = {}
    for side, key in (("long", "lpts"), ("short", "spts")):
        pr = P[key] / E[:, :, None] * REF
        m_ = model.money(pr, np.full(pr.shape, float(REF)), xb, P["mins"], sp=SPG)
        m_[~np.broadcast_to(has[:, :, None], m_.shape)] = np.nan
        cell_rs[side] = np.nanmean(m_, axis=0)
        mp = model.money(PP[key], np.broadcast_to(E[:, :, None], PP[key].shape), xb, PP["mins"], sp=SPP)
        mp[~np.broadcast_to((has & pmask[:, None])[:, :, None], mp.shape)] = np.nan
        cell_rs["pts_" + side] = np.nanmean(mp, axis=0)

    # the headline cell in detail
    j, k, ci = best["j"], best["k"], best["c"]
    sel = M[:, j, ci] & test
    pts = (P["lpts"] if best["side"] == "long" else P["spts"])[sel, j, k]
    tgt = (P["lt"] if best["side"] == "long" else P["st"])[sel, j, k]
    rr, xi, Ei, mi = P["res"][sel, j, k], is_exp[sel], E[sel, j], P["mins"][sel, j, k]
    money = best["money"]
    money_ref = model.money(pts / Ei * REF, np.full(len(Ei), float(REF)), xi, mi, sp=SPG[sel, j, k])
    fut = pts * LOT - costs.futures_round_trip(Ei * LOT)
    stops = rr & ~tgt
    outcome = {"target": (int(tgt.sum()), money[tgt].mean()), "stop": (int(stops.sum()), money[stops].mean()),
               "timeout": (int((~rr).sum()), money[~rr].mean())}
    chk = next((c for c in checked if (c["j"], c["k"], c["c"], c["side"]) == (j, k, ci, best["side"])), None)
    chk_t = chk["t"] if chk is not None else pd.DataFrame()
    chk_real, chk_model = (chk_t["pnl"].mean(), chk_t["model"].mean()) if len(chk_t) else (np.nan, np.nan)
    sf = chk_model - chk_real
    ce, co = (chk_t[chk_t["exp"]], chk_t[~chk_t["exp"]]) if len(chk_t) else (pd.DataFrame(), pd.DataFrame())
    wexp_arr = np.array([d in wexp for d in wdays])

    # ================================================================== the report
    rep = Report("51_one_to_one", "Step 51 - a 1:1 target and stop at any time of day, graded as a bought option", a.save)
    buy = lambda c: "buy the call" if c["side"] == "long" else "buy the put"
    ctext = lambda c: (f"{buy(c)} at {hhmm(SLOTS[c['j']])} {WHEN[CONDS[c['c']][:2]]}, target and stop "
                       f"{SIZES[c['k']]:.2f}% (about {SIZES[c['k']] / 100 * REF:.0f} points)")
    cap = lambda t: t[0].upper() + t[1:]
    q = "Is there a time of day and size where a 1:1 trade wins more often than it needs to, after option costs?"
    sz = None
    if passed:
        sz = size_on_capital(money, float(np.mean(best["prem"])) * LOT)
        per_month_1 = best["mean"] * len(money) / months_spanned(best["days"])
        per_month = per_month_1 * sz["risk_lots"]
        rep.headline = (f"{q} YES. {cap(ctext(best))}: about Rs {per_month:,.0f} a month on the test capital at "
                        f"{sz['risk_lots']} lots, worst run Rs {sz['risk_dd']:,.0f} ({sz['risk_dd_pct']:.0f}% of capital).")
    else:
        rep.headline = (f"{q} NO. The best of the 20 cells chosen on 2015-2019 ({ctext(best)}) won "
                        f"{best['hit_te'] * 100:.1f}% of its resolved 2020-26 trades; after option costs it needs "
                        f"{best['need'] * 100:.1f}%.")
    rep.headline = "\n".join(textwrap.wrap(rep.headline, WRAP))
    if passed:
        tshare = outcome["timeout"][0] / len(money) * 100
        rep.headline += "\n\n" + "\n".join(textwrap.wrap(
            ("But the money is thin. " if best["t"] < 2 else "But the money is the model's. ")
            + f"It wins {best['hit_te'] * 100:.1f}% of the test trades that reach a level; the break-even "
            f"formula needs {best['need'] * 100:.1f}%, and counting the {tshare:.0f}% that reach neither by 15:15 and pay charges anyway, "
            f"{best['need_all'] * 100:.1f}%. That leaves Rs {best['mean']:+,.0f} a trade at a t-stat of {best['t']:.2f} (the "
            f"average divided by its luck-wobble, the amount chance alone moves it; "
            + ("below 2 is not proof). " if best["t"] < 2 else "above 2 is rarely luck), on a model of the option's price. ")
            + f"On a year of real option prices it made Rs {chk_real:+,.0f} a trade where the model said Rs {chk_model:+,.0f}. "
            f"PASS on the registered rule, NOT CONFIRMED as a tradeable edge.", WRAP))
    print("\n" + rep.headline)

    say(rep, f"What was tested. On {len(days):,} days from {days.min().year} to {days.max().date()}, enter NIFTY at any of "
             f"{len(SLOTS)} times from 09:20 to 15:00 with a target the same size as the stop (a 1:1 trade), 0.02% to 0.20% of "
             f"the price (about 5 to 50 points today), long and short, out at 15:15 if neither is hit. The hit rate is how often "
             f"the target comes first. It is graded as buying the at-the-money option (the strike nearest the index), which "
             f"moves about half a point per index point (its delta).")
    say(rep, f"What happened. Across all {len(SLOTS) * len(SIZES)} time-and-size cells the hit rate stays near 50%. The largest "
             f"distance is {zb:.1f} luck-wobbles (how far chance alone moves a hit rate): the {sb} at {hhmm(SLOTS[jb])} and "
             f"{SIZES[kb]:.2f}% won {hb * 100:.1f}%. {n_beyond_full} cell{'s' if n_beyond_full != 1 else ''} clear the "
             f"{bar_full:.1f} that chance alone reaches in a table this size{beyond_txt}. The short beats the long by "
             f"{-lms * 100:.2f} percentage points pooled: NIFTY drifts down during the session.")
    if clear:
        where = "; ".join(f"{t} {s}" for t, s in clear_where)
        say(rep, f"What it means. A bought option must beat its break-even hit rate, the win rate at which charges, spread and "
                 f"the time value lost while held are just paid: {be5 * 100:.0f}% at 5 points, where the spread alone (about Rs "
                 f"{sptyp[(0, False)]:.0f} on an ordinary day, as row 62 measured it) is "
                 f"{sptyp[(0, False)] / (DELTA * 0.02 / 100 * REF * LOT) * 100:.0f}% of the target, and {be50 * 100:.0f}% at 50. "
                 f"Of the 20 cells chosen on 2015-2019, {len(clear)} cleared the 2020-26 luck bar ({where}), and {len(passed)} "
                 f"also made money after option costs.")
    else:
        say(rep, f"What it means. A bought option must beat its break-even hit rate, the win rate at which charges, spread and "
                 f"the time value lost while held are just paid: {be5 * 100:.0f}% at 5 points and {be50 * 100:.0f}% at 50. None "
                 f"of the 20 cells chosen on 2015-2019 cleared the 2020-26 luck bar.")

    # ------------------------------------------------------------------ the rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    doc = __doc__
    rep.text("```\n" + doc[doc.index("ROADMAP ROW 51"):doc.index("Run:")].rstrip() + "\n```")

    # ------------------------------------------------------------------ data
    rep.h("The data", 2)
    n_trades = int(has.sum())
    say(rep, f"Source: data/NIFTY 50_minute.csv, one-minute NIFTY index bars. {len(days):,} days pass the cleaning (at least "
             f"{MIN_BARS} bars, the 09:15 and 15:15 bars present): {train.sum():,} in TRAIN (2015-2019) and {test.sum():,} in "
             f"TEST (2020 to {days.max().date()}). That gives {n_trades:,} day-and-time entries, each traded at 7 sizes both ways.")
    say(rep, f"Expiry days: {is_exp.sum()} in all, {is_exp[train].sum()} in TRAIN (mostly monthly, since NIFTY weekly options "
             f"began in February 2019) and {is_exp[test].sum()} in TEST. On the {overlap.sum()} days both this calendar and "
             f"the option workbook cover, they agree on {of(cal_match, overlap.sum())}.")
    say(rep, f"Option inputs, measured on the workbook: file 43's straddle, sold at 10:16 and bought back at 15:15, fell Rs "
             f"{oi['straddle_ord']:.1f} a lot on {oi['n_ord']} ordinary days, so one option loses Rs {oi['decay_ord']:.1f} of "
             f"value in {oi['minutes']} minutes; on {oi['n_exp']} expiry days Rs {oi['decay_exp']:,.0f}. A typical at-the-money "
             f"premium is {oi['prem_ord'] * 100:.2f}% of the index (Rs {oi['prem_ord'] * REF:.0f} at {REF:,}), "
             f"{oi['prem_exp'] * 100:.2f}% on expiry day.")
    say(rep, f"That cost of time is approximate: it is one five-hour average spread evenly over the minutes, and time value "
             f"does not fall evenly through the day, least of all on expiry day. File 52 measures it properly. The Rs 30 figure "
             f"quoted when this file was commissioned is row 43's seller profit after his charges, not the option's price fall.")

    # ------------------------------------------------------------------ what each size needs
    rep.h("What each size has to beat, as a bought option", 2)
    say(rep, f"One row is one size of target and stop, worked at NIFTY {REF:,}. The rupee target is half the index move times "
             f"the lot of {LOT}, because an at-the-money option moves about half as much as the index. Charges are the discount broker's "
             f"exact round trip on a typical premium plus the bid-ask spread row 62 measured, at the average that size's "
             f"ordinary-day trades paid at their own entry and exit minutes.")
    srows = []
    for k, sz_ in enumerate(SIZES):
        e1 = np.array([REF])
        srows.append({"size, % of price": f"{sz_:.2f}%", "points at 25,000": f"{sz_ / 100 * REF:.0f}",
                      "rupee target per lot, Rs": f"{DELTA * sz_ / 100 * REF * LOT:,.0f}",
                      "charges and spread per trade, Rs": f"{float(model.charges(e1, np.array([False]), sp=sptyp[(k, False)])[0]):,.0f}",
                      "average minutes to target or stop": f"{mres[k]:.0f}",
                      "time cost at that hold, ordinary day, Rs": f"{float(model.time_rs(e1, np.array([False]), np.array([mres[k]]))[0]):,.0f}",
                      "hit rate needed, ordinary day, %": f"{be_at(sz_, False, mres[k], k) * 100:.1f}",
                      "hit rate needed, expiry day, %": f"{be_at(sz_, True, mres[k], k) * 100:.1f}",
                      "FUTURES, not his instrument: hit rate needed, %": (f"{futures_breakeven(sz_) * 100:.1f}"
                                                                           if futures_breakeven(sz_) <= 1 else "over 100"),
                      "trades where one minute touched both levels, %": f"{tie_share[k] * 100:.1f}"})
    table(rep, pd.DataFrame(srows).set_index("size, % of price"))
    say(rep, f"What this table says: at 5 points the option needs {srows[0]['hit rate needed, ordinary day, %']}%, because the "
             f"spread alone is {sptyp[(0, False)] / (DELTA * 0.02 / 100 * REF * LOT) * 100:.0f}% of a Rs {DELTA * 0.02 / 100 * REF * LOT:,.0f} "
             f"target; at 50 points {srows[-1]['hit rate needed, ordinary day, %']}%. A futures lot pays about Rs "
             f"{costs.futures_round_trip(REF * LOT):,.0f} a round trip, so it needs {srows[-1]['FUTURES, not his instrument: hit rate needed, %']}% "
             f"even at 50 points, and at 5 or 10 points it loses even if every trade wins.")

    # ------------------------------------------------------------------ the two grids
    be_row = lambda exp: [f"{be_at(sz_, exp, mres[k], k) * 100:.1f}" for k, sz_ in enumerate(SIZES)]
    bes = {"NEEDED, option, ordinary day": be_row(False), "NEEDED, option, expiry day": be_row(True)}
    ties_row = {"one minute touched both, % of trades": [f"{t * 100:.1f}" for t in tie_share]}
    for side in ("long", "short"):
        rep.h(f"Every entry time and size, {side}: how often the target is hit first, 2015-2026", 2)
        say(rep, f"One row is one entry time and one column one size; a cell is the {side}'s hit rate in percent over "
                 f"{days.min().year}-{days.max().year}, target first out of trades that hit either level. A * marks a cell "
                 f"further above 50% than the luck bar of {bar_full:.1f} wobbles. The last rows are what a bought option needs.")
        table(rep, grid_table(full, side, bar_full, bes, ties_row, SIZES, size_label))
        cr = cell_rs[side]
        jm, km = np.unravel_index(np.nanargmax(cr), cr.shape)
        stars = [f"{hhmm(SLOTS[x[1]])} at {SIZES[x[2]]:.2f}%" for x in fz if x[3] == side and x[0] > bar_full]
        say(rep, f"What this table says: {int((cr > 0).sum())} of {cr.size} {side} cells make money after option costs at NIFTY "
                 f"{REF:,} across every year, counting the trades that reach neither level; the best is {hhmm(SLOTS[jm])} at "
                 f"{SIZES[km]:.2f}%, Rs {cr[jm, km]:+,.0f} a trade. "
                 + (f"{len(stars)} clear the luck bar ({', '.join(stars)}). " if stars else "None clears the luck bar. ")
                 + f"The 5-point column sits low because a minute touching both levels, {tie_0920 * 100:.0f}% of 5-point trades "
                   f"at 09:20, is booked as a stop.")

    # ------------------------------------------------------------------ long minus short
    rep.h("Long minus short: the drift, with the same-minute rule cancelled", 2)
    say(rep, "One row is one entry time; a cell is the long's hit rate minus the short's, in percentage points, 2015-2026. A "
             "positive number means the index more often went up the distance first. The last row pools every entry time.")
    body = {}
    for k, sz_ in enumerate(SIZES):
        col = [f"{(full['lt'][j, k, 0] - full['st'][j, k, 0]) / full['n'][j, k, 0] * 100:+.1f}" for j in range(len(SLOTS))]
        ltk = (P["lt"][:, :, k] & has).sum(1).astype(float)
        stk = (P["st"][:, :, k] & has).sum(1).astype(float)
        nk_ = (P["res"][:, :, k] & has).sum(1).astype(float)
        v = (ltk.sum() - stk.sum()) / nk_.sum()
        se = np.sqrt((((ltk - stk) - v * nk_) ** 2).sum()) / nk_.sum()
        col.append(f"{v * 100:+.2f} (+/- {se * 100:.2f})")
        body[size_label(sz_)] = col
    lm = pd.DataFrame(body, index=[hhmm(s) for s in SLOTS] + ["all entry times (luck-wobble by day)"])
    lm.index.name = "entry time"
    table(rep, lm)
    d15 = [(full["lt"][-1, k, 0] - full["st"][-1, k, 0]) / full["n"][-1, k, 0] * 100 for k in k_all]
    say(rep, f"What this table says: pooled over every time and size the long trails the short by {-lms * 100:.2f} points, "
             f"luck-wobble {lms_se * 100:.2f} (each day counted once, since one day's trades move together). The short leads in the "
             f"morning and most at 15:00, {min(d15):+.1f} points at 0.20%; from about 11:45 to 13:45 the long leads.")

    # ------------------------------------------------------------------ the conditional search
    rep.h("The conditional search: 20 cells chosen on 2015-2019, graded once on 2020-2026", 2)
    say(rep, f"{len(cand):,} cells (entry time x size x condition, long and short counted once) had at least {MIN_N} resolved "
             f"TRAIN trades. One row is one of the 20 with the largest TRAIN score, its side frozen there. The TEST bar, "
             f"{bar_te:.2f} wobbles, is what the best cell of the whole grid reaches on sign-flipped paths 1 time in 20.")
    trows = []
    for c in top:
        trows.append({"TRAIN rank": c["rank"], "entry time": hhmm(SLOTS[c["j"]]), "size": size_label(SIZES[c["k"]]),
                      "condition": CONDS[c["c"]][2], "side, chosen on TRAIN": c["side"],
                      "TRAIN resolved trades": int(c["n_tr"]), "TRAIN hit rate, %": f"{c['hit_tr'] * 100:.1f}",
                      "TRAIN distance from 50%, wobbles": f"{c['score_tr']:+.2f}",
                      "TEST resolved trades": int(c["n_te"]), "TEST hit rate, %": f"{c['hit_te'] * 100:.1f}",
                      "TEST distance from 50%, wobbles": f"{c['z_te']:+.2f}",
                      "above the TEST bar": "yes" if c["clears"] else "no",
                      "TEST hit rate needed after option costs, %": f"{c['need'] * 100:.1f}",
                      "the same, counting trades that reach neither level, %": f"{c['need_all'] * 100:.1f}",
                      "TEST rupees per trade after option costs": rs(c["mean"]), "t-stat": f"{c['t']:+.2f}",
                      "PASS": "PASS" if c["pass"] else "-"})
    table(rep, pd.DataFrame(trows).set_index("TRAIN rank"))
    say(rep, f"What this table says: {sum(c['z_te'] > 0 for c in top)} of 20 stayed on their TRAIN side of 50% on TEST, "
             f"{len(clear)} cleared the bar of {bar_te:.2f}, and {sum(c['mean'] > 0 for c in top)} made money after option "
             f"costs; {len(passed)} did both. The money column counts every trade, including those that reach neither level.")
    say(rep, f"The luck bars. On TRAIN the best real cell scored {cand[0][0]:.2f} against a TRAIN bar of {bar_tr:.2f}; on "
             f"TEST the bar is {bar_te:.2f}. Both come from {REPS} histories in which each trade's path after entry was "
             f"flipped up-for-down at random, which keeps every condition and removes any real lean.")
    d30 = abs(np.mean(best["money30"]) - best["mean"])
    if d30 < 1:
        say(rep, f"With the Rs 30 cost of time instead of the measured Rs {oi['decay_ord']:.0f}, the best TEST cell barely moves "
                 f"(needs {best['need30'] * 100:.1f}%, makes Rs {np.mean(best['money30']):+,.0f} a trade), because it is held "
                 f"only minutes.")
    else:
        say(rep, f"With the Rs 30 cost of time instead of the measured Rs {oi['decay_ord']:.0f}, the best TEST cell would need "
                 f"{best['need30'] * 100:.1f}% instead of {best['need'] * 100:.1f}% and make Rs {np.mean(best['money30']):+,.0f} "
                 f"a trade instead of Rs {best['mean']:+,.0f}.")
    say(rep, "Added after the first run and not part of the grade: the column counting trades that reach neither level, the "
             "per-cell money in the grid sentences, the passing cell's year table and money by outcome, its figure worked at "
             "NIFTY 25,000 and as a futures lot, and the real-price split by expiry day.")

    # ------------------------------------------------------------------ the passing cell
    if passed:
        rep.h(f"The passing cell, year by year: {ctext(best)}", 2)
        say(rep, "One row is one calendar year of the test half, one lot, after option costs at that year's own index level. "
                 "'Reached a level' counts trades that hit the target or the stop before 15:15.")
        yrows = []
        yy = best["days"].year
        for y in sorted(set(yy)):
            w = yy == y
            yrows.append({"year": y, "trades": int(w.sum()), "reached a level": int(rr[w].sum()),
                          "target first, % of those": f"{tgt[w].sum() / max(rr[w].sum(), 1) * 100:.1f}",
                          "rupees per trade after option costs": rs(money[w].mean()),
                          "total for the year, Rs": rs(money[w].sum())})
        table(rep, pd.DataFrame(yrows).set_index("year"))
        ypos = sum(1 for r in yrows if float(r["total for the year, Rs"].replace(",", "")) > 0)
        say(rep, f"What this table says: {ypos} of {len(yrows)} years finished positive after option costs; the target came "
                 f"first in more than half of the resolved trades in "
                 f"{sum(1 for r in yrows if float(r['target first, % of those']) > 50)} of {len(yrows)} years.")
        (nt, mt), (ns_, ms), (nx, mx) = outcome["target"], outcome["stop"], outcome["timeout"]
        say(rep, f"Where the money goes: {nt} trades hit the target and made Rs {mt:+,.0f} each on average, {ns_} hit the stop "
                 f"and made Rs {ms:+,.0f}, and {nx} reached neither by 15:15 and made Rs {mx:+,.0f}. Expiry days: Rs "
                 f"{money[xi].mean():+,.0f} a trade on {int(xi.sum())}; other days Rs {money[~xi].mean():+,.0f} on {int((~xi).sum())}.")
        say(rep, f"Not graded, added after the run: at today's index level the same record makes more, because the rupee target "
                 f"grows with the index and the spread does not; worked at NIFTY {REF:,}, Rs {money_ref.mean():+,.0f} a trade "
                 f"(t {tstat(money_ref):.2f}, on the model's cost of time). As a futures lot, the instrument he does not trade, the "
                 f"same trades make Rs {fut.mean():+,.0f} each at their own levels.")

        rep.h("What this is worth on the test capital", 2)
        prem_lot = float(np.mean(best["prem"])) * LOT
        say(rep, f"One row is a position size. A bought option needs its premium, not margin: about Rs {prem_lot:,.0f} a lot at "
                 f"test-period levels. Risk-managed is the most lots whose worst losing run on the test half stays at or under "
                 f"{DD_LIMIT * 100:.0f}% of capital; all-in is the most the premium allows. Profit is the test-half monthly average.")
        srows2 = []
        for label, nlots in (("risk-managed", sz["risk_lots"]), ("all-in", sz["all_in_lots"])):
            srows2.append({"size": label, "lots": nlots, "premium paid, Rs": f"{prem_lot * nlots:,.0f}",
                           "profit per month, Rs": rs(per_month_1 * nlots),
                           "worst single trade, Rs": f"{money.min() * nlots:,.0f}",
                           "worst losing run, Rs": f"-{sz['dd_per_lot'] * nlots:,.0f}",
                           "worst losing run, % of capital": f"{sz['dd_per_lot'] * nlots / CAPITAL * 100:.0f}"})
        table(rep, pd.DataFrame(srows2).set_index("size"))
        say(rep, f"What this table says: at {sz['risk_lots']} lots it makes about Rs {per_month:+,.0f} a month, "
                 f"{per_month * 12 / CAPITAL * 100:.1f}% of capital a year, and the worst run on record cost Rs {sz['risk_dd']:,.0f}. "
                 f"All-in at {sz['all_in_lots']} lots the same run would cost {sz['all_in_dd_pct']:.0f}% of capital.")

    # ------------------------------------------------------------------ points
    rep.h("In his own units: literal points, 2023 to 2026-05", 2)
    ppl = lambda p: f"{p} pts"
    pmres = [pc["mins_res"][:, k, 0].sum() / pc["n"][:, k, 0].sum() for k in range(len(POINTS))]
    pbe = lambda exp: [f"{model.breakeven(np.array([float(p)]), np.array([REF]), np.array([exp]), np.array([pmres[k]]), sp=sptyp_p[(k, exp)]) * 100:.1f}"
                       for k, p in enumerate(POINTS)]
    ptie = {"one minute touched both, % of trades": [f"{PP['tie'][pmask][:, :, k][has[pmask]].mean() * 100:.1f}"
                                                   for k in range(len(POINTS))]}
    for side in ("long", "short"):
        say(rep, f"One row is one entry time and one column a fixed number of index points; a cell is the {side}'s hit rate "
                 f"in percent, {pmask.sum()} days from 2023. The last rows are what a bought option needs at NIFTY {REF:,}.")
        table(rep, grid_table(pc, side, None, {"NEEDED, option, ordinary day": pbe(False),
                                              "NEEDED, option, expiry day": pbe(True)}, ptie, POINTS, ppl))
        vals = (pc["lt"] if side == "long" else pc["st"])[:, :, 0] / pc["n"][:, :, 0] * 100
        cr = cell_rs["pts_" + side]
        jm, km = np.unravel_index(np.nanargmax(cr), cr.shape)
        say(rep, f"What this table says: {int((cr > 0).sum())} of {cr.size} {side} cells make money after option costs at their "
                 f"own index levels since 2023, counting trades that reach neither level; the best is {hhmm(SLOTS[jm])} at "
                 f"{POINTS[km]} points, Rs {cr[jm, km]:+,.0f} a trade, {vals[jm, km]:.1f}% on {int(pc['n'][jm, km, 0])} resolved "
                 f"trades (luck-wobble {np.sqrt(0.25 / pc['n'][jm, km, 0]) * 100:.1f}). This table is description, not a test.")

    # ------------------------------------------------------------------ real prices
    rep.h("Real option prices: the five best TEST cells, 2025-07 to 2026-06", 2)
    say(rep, f"One row is one of the five cells with the highest TEST score, traded on the workbook's real one-minute call and "
             f"put prices. These days sit mostly inside the test half, so this is a second price source, not a fresh period. The "
             f"workbook holds only the 09:15 at-the-money strike on most days, so a later entry buys an option already in or out "
             f"of the money; the last-but-one column shows by how much.")
    rrows = []
    for c in checked:
        t = c["t"]
        n_res = int(t["res"].sum()) if len(t) else 0
        rrows.append({"entry time": hhmm(SLOTS[c["j"]]), "size": size_label(SIZES[c["k"]]), "condition": CONDS[c["c"]][2],
                      "side": c["side"], "trades on real prices": len(t),
                      "index hit rate, %": f"{t['tgt'].sum() / n_res * 100:.1f}" if n_res else "-",
                      "real option, Rs per trade after cost": rs(t["pnl"].mean()) if len(t) else "-",
                      "t-stat": f"{tstat(t['pnl']):+.2f}" if len(t) > 1 else "-",
                      "the model's figure on the same trades, Rs": rs(t["model"].mean()) if len(t) else "-",
                      "strike in the money at entry, points (median; the 09:15 strike)": f"{t['itm'].median():+.0f}" if len(t) else "-",
                      "trades with an option bar missing": c["missing"]})
    table(rep, pd.DataFrame(rrows).set_index("entry time"))
    allp = pd.concat([c["t"] for c in checked if len(c["t"])]) if any(len(c["t"]) for c in checked) else pd.DataFrame()
    if len(allp):
        say(rep, f"What this table says: {sum(1 for c in checked if len(c['t']) and c['t']['pnl'].mean() > 0)} of "
                 f"{len(checked)} made money on real prices, {len(allp)} trades averaging Rs {allp['pnl'].mean():+,.0f} after "
                 f"cost, against the model's Rs {allp['model'].mean():+,.0f} on the same trades. One year is indicative only.")
    if len(chk_t):
        say(rep, f"For the headline cell: {len(chk_t)} real trades made Rs {chk_real:+,.0f} each where the model said Rs "
                 f"{chk_model:+,.0f}, a shortfall of Rs {sf:,.0f} a trade. On {len(ce)} expiry days real Rs "
                 f"{ce['pnl'].mean():+,.0f} against the model's Rs {ce['model'].mean():+,.0f}; on {len(co)} other days real Rs "
                 f"{co['pnl'].mean():+,.0f} against Rs {co['model'].mean():+,.0f}. The exit is at the minute's close, not at the level.")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    if passed:
        others = [c for c in passed if c is not best]
        say(rep, f"PASS on the registered rule. Row 51 needs a cell chosen on 2015-2019 to keep its side of 50% on 2020-26 "
                 f"beyond the luck bar AND make money after option costs there. {ctext(best)[0].upper() + ctext(best)[1:]} scored "
                 f"{best['z_te']:.2f} wobbles against a bar of {bar_te:.2f} and made Rs {best['mean']:+,.0f} a trade.")
        if others:
            say(rep, ("One more passed: " if len(others) == 1 else f"{len(others)} more passed: ")
                     + "; ".join(f"{ctext(c)} ({c['z_te']:.2f} wobbles, Rs {c['mean']:+,.0f} a trade)" for c in others) + ".")
        say(rep, f"NOT CONFIRMED as a tradeable edge. The lean is solid, "
                 + ("the money is not" if best["t"] < 2 else "the money is the model's") + f": Rs {best['mean']:+,.0f} a "
                 f"trade at t {best['t']:.2f}. The one real-price year fell Rs {sf:,.0f} a trade short of the model, "
                 + ("more than" if sf > best["mean"] else "less than") + f" the test half's Rs {best['mean']:,.0f} margin at "
                 f"its own index levels, and " + ("more than" if sf > money_ref.mean() else "most of" if sf > money_ref.mean() / 2
                                                   else "less than half of") +
                 f" the Rs {money_ref.mean():,.0f} it would make at today's level.")
        if len(co):
            say(rep, f"The model puts the test half's profit on ordinary days (Rs {money[~xi].mean():+,.0f} a trade there, Rs "
                     f"{money[xi].mean():+,.0f} on expiry days). On the {len(co)} ordinary days of the real-price year the put made "
                     f"Rs {co['pnl'].mean():+,.0f} a trade against the model's Rs {co['model'].mean():+,.0f}, a gap of Rs "
                     f"{co['model'].mean() - co['pnl'].mean():,.0f}, larger than that ordinary-day margin.")
    else:
        why = []
        if not clear:
            why.append(f"no TRAIN-selected cell cleared the TEST bar of {bar_te:.2f}")
        if not any(c["mean"] > 0 for c in top):
            why.append("none made money after option costs on TEST")
        say(rep, f"FAIL. Row 51 needs a cell chosen on 2015-2019 to stay on its side of 50% on 2020-26 beyond the luck bar AND "
                 f"make money after option costs there; {' and '.join(why) if why else 'no cell did both'}.")
    say(rep, "Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been "
             "measured.")
    say(rep, f"The futures verdict differs: a futures lot pays about Rs {costs.futures_round_trip(REF * LOT):,.0f} a round trip "
             f"against about Rs {float(model.charges(np.array([REF]), np.array([False]), sp=sptyp[(4, False)])[0]):,.0f} for an option, "
             f"so it needs {futures_breakeven(0.12) * 100:.0f}% at 0.12% where the option needs about "
             f"{be_at(0.12, False, mres[4], 4) * 100:.0f}%.")
    say(rep, "What no table here prices: a day whose quotes at 15:00 sit wider than row 62's median, and the true fall in time "
             "value over the last quarter-hour, especially on expiry day. File 52 measures the second.")

    rep.h("The three things to take away", 2)
    best_uncond = max(np.nanmax(cell_rs["long"]), np.nanmax(cell_rs["short"]))
    say(rep, f"1. Unconditionally, a 1:1 trade is close to a coin toss at every time and size: the largest distance from 50% is "
             f"{zb:.1f} luck-wobbles, and the best unconditional cell makes Rs {best_uncond:+,.0f} a trade after option costs. "
             f"NIFTY drifts down in the session, so the short wins {-lms * 100:.1f} percentage points more often.")
    share5 = sptyp[(0, False)] / (DELTA * 0.02 / 100 * REF * LOT) * 100
    say(rep, f"2. A bought option needs {be5 * 100:.0f}% at 5 points and {be50 * 100:.0f}% at 50 on an ordinary day. "
             + ("Small targets are ruled out by the spread alone, whatever the time of day." if share5 > 30 else
                f"At 5 points the measured spread is {share5:.0f}% of the target; charges and the time value make up the rest of "
                f"the bill, and a minute touching both levels is booked as a stop."))
    if passed:
        say(rep, f"3. One lean holds. {cap(ctext(best))}: the target came first {best['hit_tr'] * 100:.0f}% of the time on "
                 f"2015-19 and {best['hit_te'] * 100:.0f}% on 2020-26. It passes, but its money is Rs {best['mean']:+,.0f} a trade "
                 f"at t {best['t']:.2f}. The next test is the real cost of time in the last quarter-hour.")
    else:
        say(rep, f"3. The best cell chosen on 2015-2019 won {best['hit_te'] * 100:.1f}% on 2020-26 against "
                 f"{best['need'] * 100:.1f}% needed. The project still has no confirmed strategy.")

    # ------------------------------------------------------------------ appendix
    rep.h("Appendix: every cell of the full table, 2015-2026", 2)
    say(rep, "One row is one entry time and size. 'Stops first' includes the minutes that touched both levels. The hit rate is "
             "targets first out of trades that resolved before 15:15, with its luck-wobble; minutes are averaged over every trade.")
    arows = []
    for j in range(len(SLOTS)):
        for k, sz_ in enumerate(SIZES):
            n, T = full["n"][j, k, 0], full["trades"][j, k, 0]
            ltv, stv, tiev = full["lt"][j, k, 0], full["st"][j, k, 0], full["tie"][j, k, 0]
            pl, ps = ltv / n, stv / n
            arows.append({"entry time": hhmm(SLOTS[j]), "size": size_label(sz_), "trades": int(T),
                          "timeouts at 15:15": int(T - n), "one minute touched both": int(tiev),
                          "long: targets first": int(ltv), "long: stops first": int(n - ltv),
                          "long: hit rate, % +/- wobble": f"{pl * 100:.1f} +/- {np.sqrt(pl * (1 - pl) / n) * 100:.1f}",
                          "short: targets first": int(stv), "short: stops first": int(n - stv),
                          "short: hit rate, % +/- wobble": f"{ps * 100:.1f} +/- {np.sqrt(ps * (1 - ps) / n) * 100:.1f}",
                          "average minutes to target, stop or 15:15": f"{full['mins_all'][j, k, 0] / T:.0f}"})
    table(rep, pd.DataFrame(arows).set_index("entry time"))
    say(rep, f"What this table says: {int(full['trades'][:, :, 0].sum()):,} trades per side in all; timeouts are rare at the "
             f"small sizes and common late in the day at the large ones.")
    rep.save()
    print(f"[done] {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
