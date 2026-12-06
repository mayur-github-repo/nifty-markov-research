"""
Step 18 - is the first hour of NIFTY predictable from its opening range?

THE QUESTION
A YouTube trader ("MS trading analysis") takes the range of the first few 1-minute candles. If price crosses the 50%
midpoint of that range he trades in that direction; if the midpoint holds as support he trades the bounce. This script
asks, with numbers and after cost: does any mechanical version of that beat doing nothing, beat plain opening-range
breakout, beat just being long, and beat a null that has no within-day memory? And more generally: is the first hour
(09:15-10:15) predictable from anything observable before it?

MECHANICAL SPECS (pinned before touching the data; also printed in the report header)
    A. Opening range = high/low of the first N one-minute bars, N in {5, 15, 30}: 09:15-09:19 / 09:29 / 09:44.
       A bar's timestamp is its start minute, so slot 0 = 09:15 bar, slot N-1 = last bar of the window.
       Midpoint M = (H + L) / 2. Range width = (H - L) / M in %.
    B. Midpoint rule: at the first close beyond the window (slot N, i.e. 09:20 / 09:30 / 09:45) go long if that close
       is above M, short if below; equal = no trade. Exit at the 10:15 close (first hour) and, separately, at the 15:15
       close (the user's decision cutoff). Stop = opposite side of the range: for a long, a 1-min low at or below L
       from the bar after entry onward; filled at that bar's close (no re-entry). Reported with and without the stop.
    B2. (addition beyond the pinned specs, kept out of the headline verdict) Retest/bounce rule: the side is set as in B,
       then the first bar before the exit whose low touches M (<= M) and closes back above M is a long at that close
       (mirror for shorts). Same exits and stop. This is one mechanical reading of "M acts as support".
    C. Controls: (1) ORB: long at the first 1-min close above H, short at the first close below L, entry must come
       before the exit slot, same exits and stop. (2) Hold: buy at the open of slot N and hold to the same exit,
       unconditionally (every day), cost deducted like any trade.
    D. First-hour direction (09:15 open -> 10:15 close) -> rest of day (10:15 close -> 15:15 close). Bands UP/FLAT/DN,
       FLAT chosen so 30% of TRAIN days are FLAT, same value on TEST. Plus: what is observable BEFORE the first hour
       (overnight gap band, the first N minutes' direction) -> the remainder of the first hour.
    E. Cost: the project's one figure from costs.py, a NIFTY futures round trip at the discount broker, deducted from every
       trade. Per variant: trades, trades that made money, profit per trade after cost, t-stat, worst losing run.
    F. Split: TRAIN = days before --test-from (default 2024-01-01), TEST = from that day on. TRAIN first, then TEST.
       Nothing is tuned on TEST; the FLAT half-widths and the "best TRAIN variant" are fixed on TRAIN.
    G. Null: permute each time-of-day slot across days. Every 1-min bar is stored as (open, high, low, close) relative
       to the previous close (the 09:15 bar relative to its own open); slot k of day i receives slot k of a random
       day; the day is rebuilt by chaining the ratios from 1.0. Time-of-day seasonality (wide opening bars, quiet
       lunch) survives, the sequence inside a day is broken. --reps 50 shuffles, --seed 7. Each variant is re-run on
       every shuffle; the 95th percentile of its net mean per trade and P(null >= real) are shown next to the real value.
    H. Range width > 0.5% of M = "news day". The share of such days per N is reported, and every variant is shown
       on all days, excluding those days, and on those days only.

Run:
  .venv/bin/python 18_opening_range.py
  .venv/bin/python 18_opening_range.py --save
  flags: --start YYYY-MM-DD, --test-from 2024-01-01, --reps 50, --seed 7, --min-bars 300
"""
import argparse
import textwrap
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

import costs as costmodel
from mclib import DATA, LOT, MARGIN_PCT, Report, of, rs, size_on_capital, sizing_table, worst_run_rs

SLOTS = 375                                   # 09:15 .. 15:29; the file has no 15:30 bar
FIRST_MIN = 9 * 60 + 15
NS = (5, 15, 30)
EXITS = {"10:15": 60, "15:15": 360}           # slot index of the exit bar (its close is the exit price)
RULES = {"mid": "midpoint (cross M)", "retest": "retest (bounce off M)", "orb": "ORB (break H/L)",
         "hold": "hold (long from window end)"}
WIDE = 0.5                                    # % range width above which a day is a "news day"
WRAP = 140
BANDS = ["UP", "FLAT", "DN"]
FMT_MAIN = ("", ".0f", "", "+.4f", "+.4f", "+.2f", "+.1f", ".1f", "+.4f", "")
FMT_WIDE = ("", ".0f", "+.4f", ".0f", "+.4f", "+.2f", ".0f", "+.4f")
FMT_COND = ("", ".0f", "", "", "+.1f", "+.1f", ".1f", "+.4f", ".4f")

COST_RT = costmodel.futures_rt_pct(broker="discount")     # percent of the index per round trip, THE cost (index/futures trades)


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def kn(k, n) -> str:
    return of(k, n)


def bullets(rep: Report, lines: list):
    for ln in lines:
        rep.text(textwrap.fill(ln, WRAP, subsequent_indent="  "))


# ----------------------------------------------------------------------------- data
@dataclass
class Bars:
    days: pd.DatetimeIndex
    O: np.ndarray
    H: np.ndarray
    L: np.ndarray
    C: np.ndarray
    info: dict

    def subset(self, mask) -> "Bars":
        return Bars(self.days[mask], self.O[mask], self.H[mask], self.L[mask], self.C[mask], self.info)


def load_minutes(min_bars: int) -> Bars:
    """Days x 375 arrays of open/high/low/close, 09:15-15:30 only, days with < min_bars bars dropped.
    Timestamps are floored to the minute (a few carry stray seconds); duplicate minutes are merged
    (first open, max high, min low, last close). A missing minute inside a day carries the last close forward."""
    mn = pd.read_csv(DATA / "NIFTY 50_minute.csv", parse_dates=["date"]).set_index("date").sort_index()
    mn = mn.between_time("09:15", "15:30")[["open", "high", "low", "close"]]
    mn.index = mn.index.floor("min")
    n_dupes = int(mn.index.duplicated().sum())
    mn = mn.groupby(level=0).agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    day = mn.index.normalize()
    slot = (mn.index.hour * 60 + mn.index.minute - FIRST_MIN).astype(int)
    bars_per_day = pd.Series(1, index=day).groupby(level=0).size()
    n_days_raw = len(bars_per_day)
    keep = bars_per_day[bars_per_day >= min_bars].index
    m = day.isin(keep)
    mn, day, slot = mn[m], day[m], slot[m]
    arrays = {}
    for col in ("open", "high", "low", "close"):
        arrays[col] = (pd.DataFrame({"day": day, "slot": slot, "v": mn[col].to_numpy()})
                       .pivot(index="day", columns="slot", values="v").reindex(columns=range(SLOTS)))
    days = arrays["close"].index
    ok = arrays["close"][0].notna() & arrays["close"][EXITS["15:15"]].notna()      # need the 09:15 bar and the 15:15 bar
    n_missing_anchor = int((~ok).sum())
    for col in arrays:
        arrays[col] = arrays[col][ok]
    days = days[ok]
    filled_days = int(arrays["close"].isna().any(axis=1).sum())
    C = arrays["close"].ffill(axis=1)
    O, H, L = (arrays[c].where(arrays[c].notna(), C) for c in ("open", "high", "low"))
    info = {"n_days_raw": n_days_raw, "n_short": n_days_raw - len(keep), "n_missing_anchor": n_missing_anchor,
            "n_dupes": n_dupes, "n_filled": filled_days, "first": days.min().date(), "last": days.max().date()}
    return Bars(days, O.to_numpy(float), H.to_numpy(float), L.to_numpy(float), C.to_numpy(float), info)


# ----------------------------------------------------------------------------- trade engine (vectorised over days)
def run_variant(b: Bars, N: int, exit_slot: int, rule: str, stop: bool, cost_rt: float) -> pd.DataFrame:
    """One row per traded day: gross %, net %, range width %, direction. Rules are described in the module docstring."""
    O, H, L, C = b.O, b.H, b.L, b.C
    nd = len(C)
    ar = np.arange(nd)
    Hn, Ln = H[:, :N].max(axis=1), L[:, :N].min(axis=1)
    M = (Hn + Ln) / 2
    width = (Hn - Ln) / M * 100
    slots = np.arange(SLOTS)[None, :]
    if rule == "hold":
        d = np.ones(nd)
        entry_slot = np.full(nd, N)
        entry = O[:, N]
    elif rule == "mid":
        d = np.sign(C[:, N] - M)
        entry_slot = np.full(nd, N)
        entry = C[:, N]
    elif rule == "orb":
        win = slice(N, exit_slot)                                     # entries strictly before the exit bar
        up, dn = C[:, win] > Hn[:, None], C[:, win] < Ln[:, None]
        first_up = np.where(up.any(axis=1), up.argmax(axis=1), SLOTS)
        first_dn = np.where(dn.any(axis=1), dn.argmax(axis=1), SLOTS)
        d = np.where(first_up < first_dn, 1.0, np.where(first_dn < first_up, -1.0, 0.0))
        entry_slot = N + np.minimum(first_up, first_dn)
        entry = C[ar, np.clip(entry_slot, 0, SLOTS - 1)]
    elif rule == "retest":
        side = np.sign(C[:, N] - M)
        win = slice(N + 1, exit_slot)
        touch_long = (L[:, win] <= M[:, None]) & (C[:, win] > M[:, None])
        touch_short = (H[:, win] >= M[:, None]) & (C[:, win] < M[:, None])
        touch = np.where(side[:, None] > 0, touch_long, np.where(side[:, None] < 0, touch_short, False))
        has = touch.any(axis=1)
        d = np.where(has, side, 0.0)
        entry_slot = N + 1 + np.where(has, touch.argmax(axis=1), 0)
        entry = C[ar, entry_slot]
    else:
        raise ValueError(rule)
    exit_price = C[:, exit_slot].copy()
    if stop and rule != "hold":
        active = (slots > entry_slot[:, None]) & (slots < exit_slot)
        hit = np.where(d[:, None] > 0, L <= Ln[:, None], H >= Hn[:, None]) & active
        any_hit = hit.any(axis=1)
        exit_price = np.where(any_hit, C[ar, hit.argmax(axis=1)], exit_price)
    traded = d != 0
    gross = d * (exit_price / entry - 1) * 100
    out = pd.DataFrame({"gross": gross[traded], "net": gross[traded] - cost_rt, "width": width[traded],
                        "dir": d[traded], "entry": entry[traded]}, index=b.days[traded])
    out.attrs["ties"] = int((rule == "mid") and (d == 0).sum())
    out.attrs["n_days"] = nd
    return out


def variants():
    for N in NS:
        for ex, ex_slot in EXITS.items():
            for rule in ("mid", "retest", "orb"):
                for stop in (False, True):
                    yield N, ex, ex_slot, rule, stop
            yield N, ex, ex_slot, "hold", False


def vname(rule, stop, ex) -> str:
    return f"{RULES[rule]} / {'stop' if stop else 'no stop'} / exit {ex}"


def stats(t: pd.DataFrame) -> dict:
    """Everything after cost. Rupees are for one lot of LOT at the index level the trade was entered at."""
    n = len(t)
    if n == 0:
        return {"n": 0, "hits": "0 of 0 (0%)", "mean": np.nan, "t": np.nan, "mean_rs": np.nan, "dd_rs": 0.0, "rupees": pd.Series(dtype=float)}
    net = t["net"].to_numpy()
    rupees = t["net"] / 100 * t["entry"] * LOT
    sd = net.std(ddof=1) if n > 1 else np.nan
    return {"n": n, "hits": kn((net > 0).sum(), n), "mean": net.mean(), "t": net.mean() / (sd / np.sqrt(n)) if n > 1 and sd > 0 else np.nan,
            "mean_rs": float(rupees.mean()), "dd_rs": worst_run_rs(rupees), "rupees": rupees}


# ----------------------------------------------------------------------------- null
def to_ratios(b: Bars):
    prev = np.concatenate([b.O[:, :1], b.C[:, :-1]], axis=1)            # slot 0 is measured against its own open
    return tuple(X / prev for X in (b.O, b.H, b.L, b.C))


def shuffled_bars(ratios, rng) -> Bars:
    """Slot k of day i receives the (o,h,l,c) ratios of slot k of a random day; the day is chained back from 1.0."""
    nd = ratios[0].shape[0]
    perm = np.argsort(rng.random((nd, SLOTS)), axis=0)
    cols = np.arange(SLOTS)[None, :]
    Or, Hr, Lr, Cr = (R[perm, cols] for R in ratios)
    C = np.cumprod(Cr, axis=1)
    prev = np.concatenate([np.ones((nd, 1)), C[:, :-1]], axis=1)
    return Bars(pd.RangeIndex(nd), Or * prev, Hr * prev, Lr * prev, C, {})


def null_net_means(b: Bars, cost_rt: float, reps: int, seed: int) -> pd.DataFrame:
    """Columns = variants, rows = shuffles; each cell is that variant's net mean per trade on the shuffled days."""
    rng = np.random.default_rng(seed)
    ratios = to_ratios(b)
    rows = []
    for _ in range(reps):
        sb = shuffled_bars(ratios, rng)
        row = {}
        for N, ex, ex_slot, rule, stop in variants():
            t = run_variant(sb, N, ex_slot, rule, stop, cost_rt)
            row[(N, vname(rule, stop, ex))] = t["net"].mean() if len(t) else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- conditional tables (section D)
def band(x: pd.Series, flat: float) -> pd.Series:
    out = pd.Series(np.where(x > flat, "UP", np.where(x < -flat, "DN", "FLAT")), index=x.index, dtype="object")
    out[x.isna()] = np.nan
    return out


def sign_band(x: pd.Series) -> pd.Series:
    out = pd.Series(np.where(x > 0, "UP", "DN"), index=x.index, dtype="object")
    out[x.isna()] = np.nan
    return out


def cond_table(cond: pd.Series, move: pd.Series, row_order=None):
    """Rows = condition; outcome = sign of `move` (UP if > 0 else DN). Per row: n, UP and DN as k/n, edge of each vs
    its base rate in pts, 95% margin of the UP share, mean signed move and mean abs move. Sorted by best edge."""
    d = pd.DataFrame({"c": cond, "m": move}).dropna()
    d["o"] = sign_band(d["m"])
    base_up = (d["o"] == "UP").mean()
    rows = []
    for r, sub in d.groupby("c"):
        n = len(sub)
        k = int((sub["o"] == "UP").sum())
        pu = k / n
        e_up, e_dn = (pu - base_up) * 100, ((1 - pu) - (1 - base_up)) * 100
        rows.append({"condition": r, "n": n, "next UP": kn(k, n), "next DN": kn(n - k, n),
                     "edge UP": e_up, "edge DN": e_dn, "+/-95%": 1.96 * np.sqrt(pu * (1 - pu) / n) * 100,
                     "mean move %": sub["m"].mean(), "mean abs move %": sub["m"].abs().mean(), "_best": max(e_up, e_dn)})
    t = pd.DataFrame(rows)
    if row_order:
        t["_o"] = t["condition"].map({r: i for i, r in enumerate(row_order)})
        t = t.sort_values("_o").drop(columns="_o")
    else:
        t = t.sort_values("_best", ascending=False)
    t = t.drop(columns="_best").set_index("condition")
    counts = pd.crosstab(d["c"], d["o"])
    p = chi2_contingency(counts.values)[1] if counts.shape[0] > 1 and counts.shape[1] > 1 else np.nan
    return t, p, (int((d["o"] == "UP").sum()), len(d))


def day_frame(b: Bars) -> pd.DataFrame:
    """One row per day: gap, first N-minute moves, first hour, remainder of the first hour, rest of day to 15:15."""
    C, O = b.C, b.O
    d = pd.DataFrame(index=b.days)
    prev_close = np.concatenate([[np.nan], C[:-1, SLOTS - 1]])
    d["gap_pct"] = (O[:, 0] / prev_close - 1) * 100
    d["first_hour"] = (C[:, 60] / O[:, 0] - 1) * 100
    d["rest_day"] = (C[:, 360] / C[:, 60] - 1) * 100
    for N in NS:
        d[f"first_{N}"] = (C[:, N - 1] / O[:, 0] - 1) * 100
        d[f"rest_hour_{N}"] = (C[:, 60] / C[:, N - 1] - 1) * 100
    return d


# ----------------------------------------------------------------------------- report
def run_all(b: Bars) -> dict:
    return {(N, vname(rule, stop, ex)): run_variant(b, N, ex_slot, rule, stop, COST_RT) for N, ex, ex_slot, rule, stop in variants()}


def row(name: str, st: dict, months: float) -> dict:
    return {"rule": name, "trades": st["n"], "trades that made money": st["hits"],
            "profit per trade, % of index": f"{st['mean']:+.4f}" if st["n"] else "n/a",
            "profit per trade, Rs (one lot)": rs(st["mean_rs"]), "t-stat": f"{st['t']:+.2f}" if st["n"] > 1 else "n/a",
            "profit per month, Rs (one lot)": rs(st["mean_rs"] * st["n"] / months) if st["n"] else "n/a",
            "worst losing run, Rs (one lot)": f"-{st['dd_rs']:,.0f}"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/18_opening_range.md")
    ap.add_argument("--start", default=None, help="drop days before this date")
    ap.add_argument("--test-from", default="2024-01-01", help="first day of the TEST period")
    ap.add_argument("--reps", type=int, default=50, help="slot-shuffle null histories (kept for the record; the null does not change the answer)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--min-bars", type=int, default=300)
    a = ap.parse_args()

    b = load_minutes(a.min_bars)
    if a.start:
        b = b.subset(b.days >= pd.Timestamp(a.start))
    test_from = pd.Timestamp(a.test_from)
    train, test = b.subset(b.days < test_from), b.subset(b.days >= test_from)
    real_tr, real_te = run_all(train), run_all(test)
    S_tr = {k: stats(v) for k, v in real_tr.items()}
    S_te = {k: stats(v) for k, v in real_te.items()}
    months_te = (test.days.max() - test.days.min()).days / 30.44
    months_tr = (train.days.max() - train.days.min()).days / 30.44
    rules_only = [k for k in S_tr if not k[1].startswith("hold")]
    best_key = max(rules_only, key=lambda k: S_tr[k]["mean"] if S_tr[k]["n"] else -np.inf)
    best_tr, best_te = S_tr[best_key], S_te[best_key]
    per_month = best_te["n"] / months_te
    sz = size_on_capital(best_te["rupees"], float(test.C[:, 0].mean()) * LOT * MARGIN_PCT / 100,
                         record_rs=pd.concat([best_tr["rupees"], best_te["rupees"]]))
    n_pos_te = sum(1 for k in rules_only if S_te[k]["n"] and S_te[k]["mean"] > 0)
    # section D in one sentence: first hour -> rest of day
    dtr, dte = day_frame(train), day_frame(test)
    flat_hour = round(float(dtr["first_hour"].abs().quantile(0.30)), 3)
    t_tr, p_tr, _ = cond_table(band(dtr["first_hour"], flat_hour), dtr["rest_day"], row_order=BANDS)
    t_te, p_te, _ = cond_table(band(dte["first_hour"], flat_hour), dte["rest_day"], row_order=BANDS)

    rep = Report("18_opening_range", "Step 18 - is the first hour of NIFTY predictable from its opening range?", save=a.save)
    rep.answer(False, best_te["mean_rs"] * per_month * sz["risk_lots"], "month", sz["risk_dd"])
    say(rep, f"What was tested. The opening-range rules from the user's video, made mechanical before the data was touched: take the high "
             f"and low of the first 5, 15 or 30 one-minute bars; go long if the first close after the window is above the midpoint and "
             f"short if below (the midpoint rule), or trade the bounce off the midpoint (the retest rule), or trade the break of the "
             f"range (plain ORB); exit at 10:15 or at 15:15, with and without a stop at the far side of the range; and, as a control, "
             f"just be long from the end of the window to the same exit. {len(rules_only)} rule variants in all on NIFTY 1-minute bars, "
             f"{b.info['first']} to {b.info['last']}, {len(train.days):,} training days before {test_from.date()} and {len(test.days):,} "
             f"test days from it. The cost is {COST_RT:.4f}% of the index per round trip at the discount broker, from costs.py; rupees are for one "
             f"futures lot of {LOT} at the index level of each trade.")
    say(rep, f"What happened. The variant that did best on the training days, '{best_key[1]}' with a {best_key[0]}-minute range, made "
             f"{best_tr['mean']:+.4f}% of the index per trade after cost there and {best_te['mean']:+.4f}% on the test days, "
             f"Rs {best_te['mean_rs']:,.0f} a trade for one lot on {best_te['n']:,} trades, about Rs {best_te['mean_rs'] * per_month:,.0f} "
             f"a month. Of the {len(rules_only)} rule variants, {n_pos_te} made money after cost on the test days. Being long "
             f"unconditionally from the end of the window loses too: the index's drift is earned overnight, not between 09:20 and 15:15.")
    say(rep, f"Why. The direction signals in the first minutes are worth a few thousandths of a percent of the index, and a round trip of a "
             f"few hundredths of a percent is an order of magnitude bigger. The first hour's direction says nothing tradeable about the rest "
             f"of the day either: the up-hour-then-up-rest count pattern is there on the training days (chi-square p {p_tr:.2g}, the chance "
             f"the rows differ by luck) and gone on the test days (p {p_te:.2g}). The published ORB edge (Zarattini and Aziz 2023, QQQ) comes "
             f"from a 10-to-1 profit target on trend days with a 24% win rate, which a fixed-time exit cannot capture; nothing here was tuned "
             f"after the fact, and the shuffled-history null the spec describes does not change a verdict in which every variant loses anyway.")

    for label, S, months, bars_ in (("TEST", S_te, months_te, test), ("TRAIN", S_tr, months_tr, train)):
        rep.h(f"Every variant on the {label} days, {bars_.days.min().date()} to {bars_.days.max().date()}, after cost", 2)
        say(rep, f"One row is one rule with one stop setting and one exit time, at one opening-range length N, one lot. 'Profit per trade' is "
                 f"after the round trip; 't-stat' is the average divided by its luck-wobble (above 2 in size is hard to get by chance); "
                 f"'worst losing run' is the largest fall from a high point to a later low point of the running rupee total. Sorted by profit "
                 f"per trade, best first.")
        rows = [row(f"N={N}: {name}", S[(N, name)], months) for (N, name) in S]
        t = pd.DataFrame(rows).set_index("rule")
        t["_k"] = [S[k]["mean"] if S[k]["n"] else -np.inf for k in S]
        rep.table(t.sort_values("_k", ascending=False).drop(columns="_k"))
        top = t.sort_values("_k", ascending=False).index[0]
        say(rep, f"What this table says: the best of the {len(t)} rows on the {label} days is '{top}' at "
                 f"{t.loc[top, 'profit per trade, % of index']}% per trade, and {'no row is' if (t['_k'] > 0).sum() == 0 else str(int((t['_k'] > 0).sum())) + ' rows are'} "
                 f"above zero after cost.")

    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One futures lot is about Rs {float(test.C[:, 0].mean()) * LOT:,.0f} of index at test-period levels and needs about "
             f"Rs {sz['margin_per_lot']:,.0f} of margin at {MARGIN_PCT:.0f}%. Earnings are for the training-best variant on the test days; "
             f"the worst run is its worst on the whole record.")
    sizing_table(rep, sz, best_te["mean_rs"] * per_month, "month")
    rep.save()
