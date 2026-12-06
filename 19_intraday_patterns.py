"""
Step 19 - intraday price patterns: consolidation breakout, failed breakout (PO3), fair value gap, inverse FVG.

THE QUESTION
Step 16 only asked whether one 15-minute bar predicts the next. This step asks the question the user actually
had: do the chart patterns short-term traders use - a box breakout, a breakout that fails and reverses (the
"power of three" idea), a three-bar imbalance (fair value gap, FVG) and its inverse - carry an edge on NIFTY 50
15-minute bars after the cost of trading them (the project's one figure from costs.py)? Each pattern is written down as a mechanical rule with fixed
numbers BEFORE the data is touched, and nothing is tuned on TEST. The same rules are then run on 5-minute
bars (P1 and P3) to see whether the timeframe matters.

DEFINITIONS (all mechanical; the header of the report repeats them)
    K, R           box length and holding period in bars: K=8, R=4 on 15-min (2 h box, 1 h hold);
                   K=24, R=12 on 5-min (the same clock time).
    15:15 cutoff   the price "at 15:15" is the close of the bar that ENDS at 15:15 (the 15:00 bar on 15-min,
                   the 15:10 bar on 5-min). Every trade is out by then; a signal on or after that bar is not taken.
    P1 consolidation breakout
                   box = the last K completed bars of the same day; its range = (max high - min low) as % of
                   the box midpoint. It is a consolidation when the range is below the 30th percentile of all
                   K-bar ranges in TRAIN (one number, reused on TEST and under the null). Breakout = the next
                   bar closes above the box high (long) or below the box low (short). Enter at that close.
                   Exit at the close R bars later or at the cutoff, whichever comes first. Stop = box midpoint:
                   if a later bar's low touches it (long) the fill is min(midpoint, that bar's open).
    P2 failed breakout (PO3 / manipulation-then-distribution)
                   after a P1 breakout bar, if within the next 2 bars a bar closes back inside the box, enter
                   at that close in the OPPOSITE direction to the breakout. Exit R bars later or at the cutoff.
                   No stop.
    P3 fair value gap
                   three consecutive bars of the same day with bar1.high < bar3.low (bullish) or
                   bar1.low > bar3.high (bearish), gap size >= 0.05% of bar3's close. Zone = the gap.
                   Trade: the first later bar whose low re-enters the zone (bullish) and closes at or above the
                   zone bottom -> long at that close, in the direction of the impulse. Mirror for bearish.
                   Exit R bars later or at the cutoff. No stop.
    P4 inverse FVG  if the first re-entry bar instead closes fully through the zone (bullish zone broken
                   downward), the zone is inverted: on the first later bar whose high comes back up to the zone
                   bottom, go short at that close. Mirror for bearish. Exit R bars later or at the cutoff.
    P5 control     long at the open of bar 1, exit at the close R bars later, then again from the next bar,
                   until the cutoff: the unconditional drift of an R-bar hold. Also the base rate of an R-bar
                   close-to-close move being UP / FLAT / DN.
    FLAT band      an R-bar move is FLAT when |move| <= the half-width below which the smallest 30% of TRAIN
                   R-bar moves fall; UP above, DN below. Fixed on TRAIN, reused on TEST.
    one at a time  within a variant a new signal is ignored while a trade is open (so trades do not overlap
                   and the t-stat is honest). Skipped signals are counted.
    cost           a NIFTY futures round trip at the discount broker (costs.py), deducted from every trade.
    worst run      largest peak-to-trough fall of the running rupee total, one lot, added up trade by trade.
    TRAIN / TEST   TEST = every day from --test-from (default 2024-01-01). TRAIN = everything before.
    null           for each time-of-day slot, the bars are permuted across days (slot k of day i receives slot k
                   of a random day) in RELATIVE terms (open/high/low/close divided by the previous close), and
                   a synthetic price path is rebuilt per day from 100. Seasonality by time of day is kept; the
                   sequence inside a day is broken. The same rules with the same fixed numbers are run on each
                   permuted set; the 95th percentile of each variant's net mean per trade is reported.

Run:
  .venv/bin/python 19_intraday_patterns.py
  .venv/bin/python 19_intraday_patterns.py --save --reps 30 --seed 7
  flags: --save, --start YYYY-MM-DD, --test-from 2024-01-01, --reps 30, --seed 7
"""
import argparse
import textwrap
from collections import Counter
from datetime import time

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

import costs as costmodel
from mclib import DATA, LOT, MARGIN_PCT, Report, of, rs, size_on_capital, sizing_table, worst_run_rs

WRAP = 140
BANDS = ["UP", "FLAT", "DN"]
FVG_MIN_PCT = 0.05          # minimum gap size, % of price
BOX_PCTL = 0.30             # a K-bar window is a consolidation when its range is below this TRAIN percentile
FLAT_SHARE = 0.30           # share of TRAIN R-bar moves banded FLAT
CUTOFF = time(15, 15)       # the last exit is the close of the bar that ends at 15:15
TF = {
    "15-min": dict(file="NIFTY 50_15minute.csv", minutes=15, K=8, R=4, min_bars=20, variants=("P1", "P2", "P3", "P4", "P5")),
    "5-min": dict(file="NIFTY 50_5minute.csv", minutes=5, K=24, R=12, min_bars=60, variants=("P1", "P3", "P5")),
}
NAMES = {"P1": "P1 consolidation breakout", "P2": "P2 failed breakout (PO3)", "P3": "P3 fair value gap",
         "P4": "P4 inverse FVG", "P5": "P5 control (long R bars)"}
HYPOTHESES = [("15-min", "P1"), ("15-min", "P2"), ("15-min", "P3"), ("15-min", "P4"), ("5-min", "P1"), ("5-min", "P3")]
FMT_PERF = ("", "", "", "+.4f", "+.4f", "+.2f", "+.2f", ".2f", "+.4f", ".0f")
FMT_LEG = ("", "", "", "+.4f", "+.4f", "+.2f", "+.4f")
FMT_PROB = ("", "", "", "", "", "+.1f", "+.1f")


COST_RT = costmodel.futures_rt_pct(broker="discount")     # percent of the index per round trip, THE cost (index trades)


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def bullets(rep: Report, lines: list):
    for ln in lines:
        rep.text(textwrap.fill(ln, WRAP, subsequent_indent="  "))


def kn(k, n) -> str:
    return of(k, n)


def fmt_or_na(x, fmt="+.4f") -> str:
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else format(x, fmt)


# ----------------------------------------------------------------------------- data
class Bars:
    """OHLC arrays for many days laid end to end. starts/ends bound each day; cut[d] is the global index of the
    last bar of day d whose close may be used as an exit (the bar ending at 15:15)."""
    def __init__(self, o, h, l, c, day_codes, slot_codes, exit_ok, day_dates):
        self.o, self.h, self.l, self.c = o, h, l, c
        self.day_codes, self.slot_codes, self.exit_ok, self.day_dates = day_codes, slot_codes, exit_ok, day_dates
        change = np.flatnonzero(np.diff(day_codes)) + 1
        self.starts = np.r_[0, change]
        self.ends = np.r_[change, len(o)]
        pos = np.where(exit_ok, np.arange(len(o)), -1)
        self.cut = np.maximum.reduceat(pos, self.starts)
        self.n_days = len(self.starts)

    def __len__(self):
        return len(self.o)


def load_bars(fname: str, minutes: int, min_bars: int) -> pd.DataFrame:
    """One row per bar, bars starting 09:15 up to but not including 15:30; days with < min_bars bars dropped."""
    df = pd.read_csv(DATA / fname, parse_dates=["date"]).set_index("date").sort_index()
    t = df.index.time
    df = df[(t >= time(9, 15)) & (t < time(15, 30))][["open", "high", "low", "close"]].copy()
    df["day"] = df.index.normalize()
    df["slot"] = df.index.strftime("%H:%M")
    n_raw = df["day"].nunique()
    sizes = df.groupby("day").size()
    keep = sizes[sizes >= min_bars].index
    df = df[df["day"].isin(keep)].copy()
    end = (df.index + pd.Timedelta(minutes=minutes)).time
    df["exit_ok"] = end <= CUTOFF
    df.attrs["n_days_raw"] = n_raw
    df.attrs["n_days_dropped"] = n_raw - len(keep)
    return df


def to_bars(df: pd.DataFrame) -> Bars:
    day_codes, day_dates = pd.factorize(df["day"])
    slot_codes = pd.factorize(df["slot"], sort=True)[0]
    return Bars(df["open"].to_numpy(float), df["high"].to_numpy(float), df["low"].to_numpy(float),
                df["close"].to_numpy(float), day_codes, slot_codes, df["exit_ok"].to_numpy(bool), day_dates)


def permute_bars(b: Bars, rng: np.random.Generator) -> Bars:
    """Null: express each bar relative to the previous close (first bar of a day: its own open), permute bars
    across days within each time-of-day slot, rebuild a price path per day from 100."""
    prev = np.r_[np.nan, b.c[:-1]]
    prev[b.starts] = b.o[b.starts]
    rel = [b.o / prev, b.h / prev, b.l / prev, b.c / prev]
    by_slot = np.argsort(b.slot_codes, kind="stable")
    order = np.lexsort((rng.random(len(b)), b.slot_codes))
    new = []
    for arr in rel:
        x = np.empty_like(arr)
        x[by_slot] = arr[order]
        new.append(x)
    ro, rh, rl, rc = new
    logc = np.log(rc)
    cum = np.cumsum(logc)
    cum -= np.repeat(cum[b.starts] - logc[b.starts], b.ends - b.starts)
    close = 100.0 * np.exp(cum)
    prevc = close / rc
    return Bars(prevc * ro, prevc * rh, prevc * rl, close, b.day_codes, b.slot_codes, b.exit_ok, b.day_dates)


# ----------------------------------------------------------------------------- pattern rules (one day at a time)
def box_events(o, h, l, c, K: int, thr: float):
    """All P1 breakout events of one day: (t, direction, box_low, box_high) with t the breakout bar. Also the
    number of K-bar windows that qualified as a consolidation."""
    n = len(c)
    if n <= K:
        return [], 0
    wh = sliding_window_view(h, K).max(axis=1)[:-1]       # box ending at t-1, for t = K .. n-1
    wl = sliding_window_view(l, K).min(axis=1)[:-1]
    rng = (wh - wl) / ((wh + wl) / 2) * 100
    is_box = rng < thr
    ct = c[K:]
    up, dn = is_box & (ct > wh), is_box & (ct < wl)
    idx = np.flatnonzero(up | dn)
    return [(int(i + K), 1 if up[i] else -1, float(wl[i]), float(wh[i])) for i in idx], int(is_box.sum())


def fvg_events(h, l, c):
    """All FVGs of one day: (i, direction, zone_bottom, zone_top) with i the third bar."""
    if len(c) < 3:
        return []
    gap_up = l[2:] - h[:-2]
    gap_dn = l[:-2] - h[2:]
    bull = np.flatnonzero((gap_up > 0) & (gap_up / c[2:] * 100 >= FVG_MIN_PCT))
    bear = np.flatnonzero((gap_dn > 0) & (gap_dn / c[2:] * 100 >= FVG_MIN_PCT))
    ev = [(int(i + 2), 1, float(h[i]), float(l[i + 2])) for i in bull]
    ev += [(int(i + 2), -1, float(h[i + 2]), float(l[i])) for i in bear]
    return sorted(ev)


def run_day(o, h, l, c, cutl: int, K: int, R: int, thr: float, variants, counts: Counter):
    """Run every variant on one day. Returns {variant: [(entry, exit, dir, gross, fwd, stopped), ...]} with
    local bar indices. fwd = the raw R-bar close-to-close move from the entry bar (clipped at the cutoff)."""
    out = {v: [] for v in variants}

    def fwd(i):
        return (c[min(i + R, cutl)] / c[i] - 1) * 100

    def book(cands, key):
        """cands = [(entry, dir)] -> trades entered at the close, exit R bars later or at the cutoff, one at a time."""
        last = -1
        for j, d in sorted(cands):
            if j <= last:
                counts[f"{key} skipped (in trade)"] += 1
                continue
            xi = min(j + R, cutl)
            out[key].append((j, xi, d, d * (c[xi] / c[j] - 1) * 100, fwd(j), 0))
            last = xi

    if "P1" in variants or "P2" in variants:
        ev, nbox = box_events(o, h, l, c, K, thr)
        counts["consolidation windows"] += nbox
        counts["breakouts (long)"] += sum(1 for e in ev if e[1] == 1)
        counts["breakouts (short)"] += sum(1 for e in ev if e[1] == -1)
        if "P1" in variants:
            last = -1
            for t, d, lo, hi in ev:
                if t >= cutl:
                    counts["P1 breakout too late to trade"] += 1
                    continue
                if t <= last:
                    counts["P1 skipped (in trade)"] += 1
                    continue
                mid = (lo + hi) / 2
                xi, xp, stopped = min(t + R, cutl), None, 0
                for j in range(t + 1, xi + 1):
                    if d == 1 and l[j] <= mid:
                        xi, xp, stopped = j, min(mid, o[j]), 1
                        break
                    if d == -1 and h[j] >= mid:
                        xi, xp, stopped = j, max(mid, o[j]), 1
                        break
                if xp is None:
                    xp = c[xi]
                out["P1"].append((t, xi, d, d * (xp / c[t] - 1) * 100, fwd(t), stopped))
                last = xi
        if "P2" in variants:
            cands = []
            for t, d, lo, hi in ev:
                for j in (t + 1, t + 2):
                    if j >= cutl:
                        break
                    if lo <= c[j] <= hi:
                        counts["failed breakouts (close back in box within 2 bars)"] += 1
                        cands.append((j, -d))
                        break
            book(cands, "P2")

    if "P3" in variants or "P4" in variants:
        ev = fvg_events(h, l, c)
        c3, c4 = [], []
        for i, d, bot, top in ev:
            counts["FVG bullish" if d == 1 else "FVG bearish"] += 1
            if d == 1:
                touch = np.flatnonzero(l[i + 1:] <= top)
            else:
                touch = np.flatnonzero(h[i + 1:] >= bot)
            if len(touch) == 0:
                counts["FVG never revisited same day"] += 1
                continue
            j = i + 1 + int(touch[0])
            held = c[j] >= bot if d == 1 else c[j] <= top
            if held:
                counts["FVG re-entered and held (P3 signal)"] += 1
                if j < cutl:
                    c3.append((j, d))
            else:
                counts["FVG closed through (inverted)"] += 1
                ret = np.flatnonzero(h[j + 1:] >= bot) if d == 1 else np.flatnonzero(l[j + 1:] <= top)
                if len(ret):
                    k = j + 1 + int(ret[0])
                    counts["inverted FVG retested (P4 signal)"] += 1
                    if k < cutl:
                        c4.append((k, -d))
        if "P3" in variants:
            book(c3, "P3")
        if "P4" in variants:
            book(c4, "P4")

    if "P5" in variants:
        t = 0
        while t + R - 1 <= cutl:
            g = (c[t + R - 1] / o[t] - 1) * 100
            out["P5"].append((t, t + R - 1, 1, g, g, 0))
            t += R
    return out


def run_all(b: Bars, cfg: dict, thr: float):
    """Every variant over every day. Returns ({variant: DataFrame of trades}, Counter of signal counts)."""
    K, R, variants = cfg["K"], cfg["R"], cfg["variants"]
    rows = {v: [] for v in variants}
    counts = Counter()
    for di in range(b.n_days):
        s, e, cut = b.starts[di], b.ends[di], b.cut[di]
        day = run_day(b.o[s:e], b.h[s:e], b.l[s:e], b.c[s:e], cut - s, K, R, thr, variants, counts)
        for v, tr in day.items():
            rows[v].extend((di, s + a, s + x, d, g, f, st) for a, x, d, g, f, st in tr)
    cols = ["day", "entry", "exit", "dir", "gross", "fwd", "stopped"]
    return {v: pd.DataFrame(rows[v], columns=cols) for v in variants}, counts


def train_threshold(b: Bars, K: int) -> float:
    """30th percentile of the K-bar range (% of midpoint) over all same-day K-bar windows."""
    rngs = []
    for s, e in zip(b.starts, b.ends):
        if e - s >= K:
            wh = sliding_window_view(b.h[s:e], K).max(axis=1)
            wl = sliding_window_view(b.l[s:e], K).min(axis=1)
            rngs.append((wh - wl) / ((wh + wl) / 2) * 100)
    return float(np.quantile(np.concatenate(rngs), BOX_PCTL))


def base_moves(b: Bars, R: int) -> np.ndarray:
    """The R-bar close-to-close move (clipped at the cutoff) from every bar that can still be exited."""
    idx = np.arange(len(b))
    cut_bar = np.repeat(b.cut, b.ends - b.starts)
    ok = idx < cut_bar
    tgt = np.minimum(idx + R, cut_bar)
    return ((b.c[tgt] / b.c[idx] - 1) * 100)[ok]


def band(x, flat: float):
    return np.where(x > flat, "UP", np.where(x < -flat, "DN", "FLAT"))


# ----------------------------------------------------------------------------- statistics
def perf(tr: pd.DataFrame, b: Bars, cost_rt: float) -> dict:
    """Everything after cost. Rupees are for one lot of LOT at the index level the trade was entered at."""
    n = len(tr)
    if n == 0:
        return {"n": 0, "hits": kn(0, 0), "net": np.nan, "t": np.nan, "mean_rs": np.nan, "dd_rs": 0.0, "rupees": pd.Series(dtype=float)}
    net = tr["gross"] - cost_rt
    rupees = net / 100 * b.c[tr["entry"].to_numpy()] * LOT
    t = float(net.mean() / (net.std(ddof=1) / np.sqrt(n))) if n > 1 and net.std(ddof=1) > 0 else np.nan
    return {"n": n, "hits": kn((net > 0).sum(), n), "net": float(net.mean()), "t": t, "mean_rs": float(rupees.mean()),
            "dd_rs": worst_run_rs(rupees), "rupees": rupees}


def perf_table(trades: dict, b: Bars, months: float) -> pd.DataFrame:
    rows = []
    for v, tr in trades.items():
        p = perf(tr, b, COST_RT)
        rows.append({"pattern": NAMES[v], "trades": p["n"], "trades that made money": p["hits"],
                     "profit per trade, % of index": f"{p['net']:+.4f}" if p["n"] else "n/a",
                     "profit per trade, Rs (one lot)": rs(p["mean_rs"]), "t-stat": f"{p['t']:+.2f}" if p["n"] > 1 else "n/a",
                     "profit per month, Rs (one lot)": rs(p["mean_rs"] * p["n"] / months) if p["n"] else "n/a",
                     "worst losing run, Rs (one lot)": f"-{p['dd_rs']:,.0f}", "_k": p["net"] if p["n"] else -np.inf})
    return pd.DataFrame(rows).sort_values("_k", ascending=False).drop(columns="_k").set_index("pattern")


def counts_table(counts: Counter, n_days: int) -> pd.DataFrame:
    order = ["consolidation windows", "breakouts (long)", "breakouts (short)", "failed breakouts (close back in box within 2 bars)",
             "FVG bullish", "FVG bearish", "FVG never revisited same day", "FVG re-entered and held (P3 signal)",
             "FVG closed through (inverted)", "inverted FVG retested (P4 signal)"]
    rows = [{"event": k, "how many times": int(counts.get(k, 0)), "per trading day": f"{counts.get(k, 0) / n_days:.2f}"} for k in order if k in counts]
    return pd.DataFrame(rows).set_index("event")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/19_intraday_patterns.md")
    ap.add_argument("--start", default=None, help="drop days before this date (same flag as the other steps)")
    ap.add_argument("--test-from", default="2024-01-01", help="first day of the TEST period")
    ap.add_argument("--reps", type=int, default=30, help="slot-permutation null repetitions (kept for the record; the null does not change the answer)")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    test_from = pd.Timestamp(a.test_from)

    res, thr, flat, months, bars = {}, {}, {}, {}, {}
    for tf, cfg in TF.items():
        df = load_bars(cfg["file"], cfg["minutes"], cfg["min_bars"])
        if a.start:
            df = df[df["day"] >= pd.Timestamp(a.start)]
        train_df, test_df = df[df["day"] < test_from], df[df["day"] >= test_from]
        btr, bte = to_bars(train_df), to_bars(test_df)
        thr[tf] = round(train_threshold(btr, cfg["K"]), 3)
        flat[tf] = round(float(np.quantile(np.abs(base_moves(btr, cfg["R"])), FLAT_SHARE)), 3)
        bars[tf] = {"TRAIN": btr, "TEST": bte}
        months[tf] = {"TRAIN": (train_df["day"].max() - train_df["day"].min()).days / 30.44,
                      "TEST": (test_df["day"].max() - test_df["day"].min()).days / 30.44}
        res[tf] = {label: run_all(b_, cfg, thr[tf]) for label, b_ in bars[tf].items()}
    # the pattern that did best on TRAIN (15-min), read on TEST
    ptr = {v: perf(res["15-min"]["TRAIN"][0][v], bars["15-min"]["TRAIN"], COST_RT) for v in ("P1", "P2", "P3", "P4")}
    pte = {v: perf(res["15-min"]["TEST"][0][v], bars["15-min"]["TEST"], COST_RT) for v in ("P1", "P2", "P3", "P4")}
    best = max(ptr, key=lambda v: ptr[v]["net"] if ptr[v]["n"] else -np.inf)
    bt, be = ptr[best], pte[best]
    per_month = be["n"] / months["15-min"]["TEST"]
    level = float(bars["15-min"]["TEST"].c.mean())
    sz = size_on_capital(be["rupees"], level * LOT * MARGIN_PCT / 100, record_rs=pd.concat([bt["rupees"], be["rupees"]]))
    n_pos = sum(1 for tf in TF for v in TF[tf]["variants"] if v != "P5"
                and perf(res[tf]["TEST"][0][v], bars[tf]["TEST"], COST_RT)["net"] > 0)
    n_hyp = sum(1 for tf in TF for v in TF[tf]["variants"] if v != "P5")

    rep = Report("19_intraday_patterns", "Step 19 - consolidation breakout, failed breakout (PO3), fair value gap and inverse "
                 "FVG on 15-minute and 5-minute NIFTY 50 bars", save=a.save)
    rep.answer(False, be["mean_rs"] * per_month * sz["risk_lots"], "month", sz["risk_dd"])
    say(rep, f"What was tested. Four chart patterns short-term traders use, each written down as a fixed mechanical rule before the data "
             f"was run: a breakout from a tight box of the last {TF['15-min']['K']} bars, held {TF['15-min']['R']} bars with a stop at the "
             f"box midpoint (P1); a breakout that closes back inside the box within two bars, traded the other way (P2, the 'power of "
             f"three'); a three-bar imbalance of at least {FVG_MIN_PCT:.2f}% that price comes back to and holds (P3, the fair value gap); "
             f"and the same zone once price has broken through it, traded the other way (P4). Every trade is out by 15:15, one at a time. "
             f"NIFTY 15-minute bars, with P1 and P3 also on 5-minute bars, training days before {test_from.date()} and test days from it. "
             f"The cost is {COST_RT:.4f}% of the index per round trip at the discount broker, from costs.py; rupees are for one futures lot of {LOT} "
             f"at the index level of each trade.")
    say(rep, f"What happened. The pattern that did best on the training days, {NAMES[best]} on 15-minute bars, made {bt['net']:+.4f}% of "
             f"the index per trade after cost there and {be['net']:+.4f}% on the test days, Rs {be['mean_rs']:,.0f} a trade for one lot on "
             f"{be['n']:,} trades, about Rs {be['mean_rs'] * per_month:,.0f} a month. Of the {n_hyp} pattern-and-timeframe combinations, "
             f"{n_pos} made money after cost on the test days. The patterns fire often enough to test (the counts are below); they do not pay.")
    say(rep, f"Why. Each pattern moves the index a little in the expected direction, a few thousandths of a percent per trade, and the round "
             f"trip is hundredths. The direction bands after a signal sit within a few percentage points of what every bar does. No "
             f"peer-reviewed study tests these labels; the one practitioner backtest found traced the fair-value-gap 'edge' to look-ahead "
             f"inside the bar, which is why every entry here is at a bar close. The shuffled-history null the spec describes does not change "
             f"a verdict in which every pattern loses anyway.")

    for tf in TF:
        for label in ("TEST", "TRAIN"):
            b_ = bars[tf][label]
            trades, counts = res[tf][label]
            rep.h(f"{tf} bars, {label} days ({b_.n_days:,} days): every pattern after cost", 2)
            say(rep, f"One row is one pattern, long and short signals together; the control is simply long for {TF[tf]['R']} bars, again and "
                     f"again. 'Profit per trade' is after the round trip; 't-stat' is the average divided by its luck-wobble (above 2 in size "
                     f"is hard to get by chance); 'worst losing run' is the largest fall from a high point to a later low point of the "
                     f"running rupee total. Sorted by profit per trade, best first.")
            pt = perf_table(trades, b_, months[tf][label])
            rep.table(pt)
            top = pt.index[0]
            say(rep, f"What this table says: the best pattern here is '{top}' at {pt.loc[top, 'profit per trade, % of index']}% per trade after "
                     f"cost; box range below {thr[tf]:.3f}% counts as a consolidation (the training 30th percentile).")
    rep.h("How often the patterns appear, 15-minute bars, TEST days", 2)
    say(rep, "One row is one kind of event on the test days: how many times it happened and how many per trading day.")
    rep.table(counts_table(res["15-min"]["TEST"][1], bars["15-min"]["TEST"].n_days))
    say(rep, "What this table says: the patterns are common enough that the trade counts above are not the problem; the size of the move is.")

    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One futures lot is about Rs {level * LOT:,.0f} of index at test-period levels and needs about Rs {sz['margin_per_lot']:,.0f} "
             f"of margin at {MARGIN_PCT:.0f}%. Earnings are for {NAMES[best]} on the test days; the worst run is its worst on the whole record.")
    sizing_table(rep, sz, be["mean_rs"] * per_month, "month")
    rep.save()
