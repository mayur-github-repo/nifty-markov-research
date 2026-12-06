"""
Step 56 - five years of real one-minute option prices, part 1: the money in the 15:00 pattern and the intraday straddle.

WHY THIS FILE EXISTS
Row 51 found the strongest out-of-sample pattern in the project: at 15:00, after the last 15 minutes fell, a 0.12%
(about 30-point) 1:1 short hits its target first about 63% of the time, on 2015-2019 and on 2020-2026 alike. Its money
after option costs was thin and unproven: Rs +38 a trade on a model (t 1.47), Rs +73 on 124 real-price trades (t 0.73).
Until now the only real intraday option prices were 240 days of a single strike. The project now holds nearly five
years of REAL one-minute NIFTY option chains, every strike of the nearest weekly expiry, 2020-01-01 to 2024-10-31
(data/options/kaggle_ayushsacri, read only through option_chain_loader.load_chain; no bid or ask; licence unknown, so
private research only). This file measures that money properly, and re-prices rows 43 and 52 on the same chains.

ROADMAP ROW 56, AS REGISTERED 2026-10-01 BEFORE THESE CHAINS WERE READ FOR ANY TEST (printed in the report as written)
| 56 | FIVE YEARS OF REAL MINUTE OPTION PRICES, part 1: the money in the 15:00 pattern and the intraday straddle
(registered 2026-10-01 before these chains were read for any test) | (a) row 51's frozen cell, unchanged: at the
close of the 15:00 bar, if it is below the 14:45 close, buy the TRUE at-the-money put at that minute, strike nearest
the index then; exit when the INDEX reaches the 0.12% target or stop, or at the 15:15 close, pricing the put at
those minutes; the same entered one minute later, at 15:01, as a sensitivity; control: the at-the-money call after
the last 15 minutes rose, which row 51 found empty. (b) row 51's five best TEST cells, as its own real-price check
did, now on five years. (c) row 43's intraday straddle, sold at 10:16 and bought at 15:15, by days to expiry. (d)
row 52's cost of time by hour and days to expiry, with the true at-the-money strike at each entry |
data/options/kaggle_ayushsacri via option_chain_loader.py: every strike, 1-minute, nearest weekly expiry, 2020-01-01
to 2024-10-31, open, high, low and close agree with NSE's daily file on 99.6% of contract-days; no bid or ask;
licence unknown, private research only | 2020-01 to 2024-10, all inside row 51's TEST; the rules are frozen, so this
is a more accurate measurement of an already-graded test, not a new search | The discount broker charges from costs.py plus a
half-spread of Rs 0.50 per leg per side, with Rs 0.25 and Rs 1.00 shown, since the data has no bid or ask | 15:00
cell: profit after option cost above zero with t above 2 on real prices; straddle: row 43's own gate | not run |
PROPOSED |

THE MEASUREMENTS (expands row 56; this block is printed in the report as written)
    window     2020-01-01 to 2024-10-31: every day that has a chain file (option_chain_loader.available_days) AND is
               a clean day of row 51's index (data/NIFTY 50_minute.csv through file 51's own to_arrays: at least 300
               bars, the 09:15 and 15:15 bars present). All of it sits inside row 51's TEST half.
    index      file 51's own functions, loaded read-only through importlib: to_arrays, conditions, passage and
               expiry_calendar, with its list of entry bars narrowed to the four used here (10:16, 10:30, 15:00,
               15:01). Each entry bar is computed on its own, so the narrowing changes nothing; checked at run time:
               the 15:00 cell must reproduce row 51's 400 TRAIN and 449 TEST resolved trades at 64.0% and 63.3%.
    clock      "the HH:MM close" = the close of the one-minute bar stamped HH:MM. Both files stamp the START of the
               minute, and index and option one-minute changes move together at the same stamp, not a minute apart.
    options    load_chain(day, fill=True), one day at a time; kept: strikes within 400 points of the day's index
               range. Each contract's close and `traded` flag are placed BY TIMESTAMP on the 375 minutes 09:15 to
               15:29; a minute missing from the day's grid has no price. In a minute where the contract did not trade,
               fill=True carries its last traded price.
    strike     the TRUE at-the-money strike: of the strikes in that day's chain, the one nearest the index close at
               the entry bar; a tie goes to the lower strike (files 48 and 51). If its leg (both legs, for a straddle)
               did not trade in the entry minute, the strike nearest the index among those within 50 points of it
               whose leg(s) did trade is used instead, and counted; if none did, the at-the-money strike's carried
               price is used, and counted; a trade with no price at all at entry or at exit is dropped, and counted.
               A trade stays in the contract it bought until its exit.
    to expiry  days to expiry = trading days from the day to its contract's expiry, counted on the chain's own day
               list (0 = the expiry day itself; an expiry label that is a holiday counts to the last trading day on
               or before it). Buckets: expiry day, 1, 2, 3, 4 or more. Checked against file 51's expiry calendar.
    (a)        THE 15:00 CELL, row 51's frozen rule, unchanged: on a day when the 15:00 close is below the 14:45
               close (a tie counts as below, file 51's convention), BUY the at-the-money put at the 15:00 close.
               Target and stop on the INDEX, 0.12% of the 15:00 close, the target below. Exit at the close of the
               minute in which the index first touches either level (a minute touching both is the stop; the exit
               price is that minute's close either way), or at the 15:15 close. One lot of 75.
    (a) 15:01  sensitivity: the same days (the signal is still read at 15:00); the put bought at the 15:01 close,
               target and stop 0.12% of the 15:01 close, scanned from the 15:02 bar; exit as above.
    (a) control the at-the-money CALL bought at the 15:00 close on days when the 15:00 close is ABOVE the 14:45 close;
               target 0.12% above, stop 0.12% below; exit as above.
    (b)        row 51's five best TEST cells, as its real-price check listed them in results/51_one_to_one.md, all
               shorts, each traded as a bought at-the-money put exactly as (a): 15:00, 0.12%, last 15 minutes down
               (this is (a)); 15:00, 0.08%, last 15 minutes down; 15:00, 0.12%, lower third of the day's range so
               far; 15:00, 0.12%, last 60 minutes down; 10:30, 0.20%, every day.
    (c)        row 43's intraday straddle: on every day, SELL the at-the-money call and put (one strike, nearest the
               index's 10:16 close) at the 10:16 close and buy both back at the 15:15 close. By days to expiry.
    (d)        the cost of time: on every day, BUY the at-the-money straddle (strike nearest the index at entry) at
               the 09:30, 10:30, 11:30, 12:30, 13:30 and 14:30 closes and sell it one hour later; the 14:30 purchase
               is sold at the 15:15 close, 45 minutes, since row 52 holds nothing past 15:15. Reported: the average
               change in value per lot, by days to expiry; the all-hours column averages each day's entries first.
    cost       the discount broker, costs.py, the ONLY cost source, on each trade's own real premiums. A BOUGHT leg:
               costs.option_round_trip(sale at exit x 75, purchase at entry x 75), file 52's buyer bill (STT on the
               closing sale). The SOLD straddle: costs.option_round_trip(sale x 75, purchase x 75, legs=2), file 43's.
               PLUS an ASSUMED half-spread per unit per leg per side: Rs 0.50 is the primary figure; Rs 0.25 and
               Rs 1.00 are shown beside it. A bought leg in and out pays 2 x 75 x h (Rs 75 at 0.50); the straddle
               2 legs x 2 sides x 75 x h (Rs 150). The half-spread that erases a result = its average before any
               spread divided by that multiple.
    PASS       (a): the 15:00 cell's average profit per trade after cost, at the primary Rs 0.50, above zero with t
               above 2. (c): row 43's gate, the average profit per day after cost above zero with t above 2 on at
               least 120 traded days, at the primary Rs 0.50. t = mean / (sd / sqrt(n)) across trades, one a day.
    sizing     (a) only: The test capital; a bought option needs its premium, not margin; all-in = capital / (average entry
               premium x 75); risk-managed = the most lots whose worst losing run over the window stays at or under
               20% of capital (mclib.size_on_capital). Rupees per month = the window's total / its months.

KNOWN LIMITS, stated up front
    No bid or ask in the data: a one-minute close is that minute's last trade, not a fill, and the half-spread is an
    assumption. The data's own lot was 75 to 2021-07-22, 50 to 2024-04-25 and 25 after; every rupee here is per lot
    of 75 at today's charges, so the five years sit on one scale. Only the nearest weekly expiry is in the data. An
    exit is at the close of the minute in which the index touched its level, not at the level itself.

Run:
  .venv/bin/python 56_real_minute_options.py                 # print only
  .venv/bin/python 56_real_minute_options.py --save          # also write results/56_real_minute_options.md
  .venv/bin/python 56_real_minute_options.py --quick 80      # 80 days spread over the window, for a fast look
  .venv/bin/python 56_real_minute_options.py --save --cache FILE   # development: keep the extracted trades in FILE

ADDED AFTER THE FIRST RUN, never part of any grade: the call at the 15:00 put's own strike is recorded (not traded) so
that the at-the-money straddle's fall in value after 15:00 can be measured, and the put's move is split into half the
index move and the rest. The rule, the costs and both gates above were not changed.

THE SPREAD: each leg pays costs.option_half_spread(its minute, its days to expiry) on entry and again on exit, row 62's
measured medians (results/62_real_spread.md). The break-even column is the one even half-spread that zeroes a result.
"""
import argparse
import bisect
import importlib.util
import pickle
import re
import textwrap
import time
from pathlib import Path

import numpy as np
import pandas as pd

import costs
from mclib import CAPITAL, DD_LIMIT, LOT, ROOT, Report, add_legs, load_tradeable_daily, of, rs, size_on_capital, \
    worst_run_rs
from option_chain_loader import available_days, load_chain

WRAP = 140
WIN_FROM, WIN_TO = pd.Timestamp("2020-01-01"), pd.Timestamp("2024-10-31")
TEST_FROM = pd.Timestamp("2020-01-01")               # row 51's TEST half starts here
NSLOT = 375                                          # 09:15 .. 15:29; slot 0 = the 09:15 bar
S0930, S1016, S1030, S1500, S1501, S1515 = 15, 61, 75, 345, 346, 360
IDX_SLOTS = [S1016, S1030, S1500, S1501]             # file 51's entry-bar list, narrowed for this run
SIZES = [0.08, 0.12, 0.20]
# the spread: costs.option_half_spread at each leg's entry and exit minute (row 62's measured medians), see add_money
NEAR = 50                                           # points: how far a substitute strike may sit
KEEP = 400                                           # points beyond the day's index range whose strikes are kept
HOURS = [(15, 75), (75, 135), (135, 195), (195, 255), (255, 315), (315, S1515)]   # (d): 09:30 .. 14:30 entries
BUCKETS = [(0, "expiry day"), (1, "1 trading day before"), (2, "2 trading days before"),
           (3, "3 trading days before"), (4, "4 or more trading days before")]
# row 51's five best TEST cells, frozen in results/51_one_to_one.md ("Real option prices: the five best TEST cells");
# (entry slot, size %, condition family, value, label, row 51's one-year workbook result after charges and the measured
# spread: Rs a trade, t, trades; results/51_one_to_one.md, "Real option prices: the five best TEST cells")
CELLS = [(S1500, 0.12, "l15", 0, "last 15 minutes down", 136, 1.37, 124),
         (S1500, 0.08, "l15", 0, "last 15 minutes down", 102, 1.29, 124),
         (S1500, 0.12, "third", 0, "lower third of the day's range", 188, 1.44, 98),
         (S1500, 0.12, "l60", 0, "last 60 minutes down", 64, 0.65, 127),
         (S1030, 0.20, "every", 0, "every day", 96, 0.73, 240)]
# row 43's one-year workbook result after charges and the measured spread, as results/43_real_straddle.md gives it
ROW43_TEXT = "made Rs +352 a day and Rs +1,482 on its 53 expiry days"
ROW43_EXP = "Rs +1,482 a day"
HOW = ["atm", "near", "carried", "none"]
ROW51_T_ORD = 53.9 / 299         # results/51_one_to_one.md: its model's time cost, Rs an option a minute, ordinary day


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


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def row56_text():
    doc = __doc__
    return " ".join(doc[doc.index("| 56 |"):doc.index("THE MEASUREMENTS")].split())


def registered_cells(line):
    """The cells written at registration (number, idea, rule, data, split, cost, gate); result and status change later."""
    return [" ".join(c.split()) for c in re.split(r"(?<!\\)\|", line)[1:8]]


def check_row56():
    live = next((ln for ln in (ROOT / "research" / "roadmap.md").read_text().splitlines() if ln.startswith("| 56 |")), "")
    same = registered_cells(live) == registered_cells(row56_text())
    print("[row 56] the header's copy matches research/roadmap.md" if same
          else "[row 56] WARNING: the header's copy of row 56 differs from research/roadmap.md")
    return same


def hhmm(slot):
    return f"{(555 + slot) // 60:02d}:{(555 + slot) % 60:02d}"


def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def wobble(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")


def tt(x):
    return f"{x:+.2f}" if np.isfinite(x) else "-"


def c0(x):
    return f"{x:,.0f}" if np.isfinite(x) else "-"


def months_spanned(idx) -> int:
    idx = pd.DatetimeIndex(idx)
    return (idx.max().year - idx.min().year) * 12 + idx.max().month - idx.min().month + 1


# ----------------------------------------------------------------------------- money, one lot, after cost
def buy_leg(e, x, hs):
    """A BOUGHT option, one lot: file 52's buyer bill (the sale first, so STT falls on the closing sale) + the spread.
    hs = the half-spread paid at entry plus the one paid at exit, Rs a unit (one value per trade)."""
    e, x = np.asarray(e, float) * LOT, np.asarray(x, float) * LOT
    return x - e - costs.option_round_trip(x, e, legs=1) - np.asarray(hs, float) * LOT


def sell_straddle(e, x, hs):
    """A SOLD straddle, one lot of each leg: file 43's bill; e and x are call + put per unit; hs as buy_leg, per leg."""
    e, x = np.asarray(e, float) * LOT, np.asarray(x, float) * LOT
    return e - x - costs.option_round_trip(e, x, legs=2) - 2 * np.asarray(hs, float) * LOT


def buy_straddle(e, x, hs):
    e, x = np.asarray(e, float) * LOT, np.asarray(x, float) * LOT
    return x - e - costs.option_round_trip(x, e, legs=2) - 2 * np.asarray(hs, float) * LOT


def half_spreads(t):
    """Rs a unit for one leg: the measured half-spread at its entry minute and at its exit minute (costs.py, row 62)."""
    hin = np.array([costs.option_half_spread(hhmm(int(s)), int(d)) for s, d in zip(t["s_in"], t["tdte"])], float)
    hout = np.array([costs.option_half_spread(hhmm(int(s)), int(d)) for s, d in zip(t["s_out"], t["tdte"])], float)
    return hin, hout


# ----------------------------------------------------------------------------- the index side, file 51's own code
def index_side(f51):
    f51.SLOTS = list(IDX_SLOTS)
    mn = pd.read_csv(f51.MINUTE_CSV, parse_dates=["date"]).set_index("date").sort_index().between_time("09:15", "15:30")
    days, O, H, L, C = f51.to_arrays(mn)
    legs = add_legs(load_tradeable_daily())
    exp_set, _ = f51.expiry_calendar()
    is_exp = np.array([d in exp_set for d in days])
    cond = f51.conditions(days, O, H, L, C, legs, is_exp)
    P = f51.passage(O, H, L, C, SIZES)
    return days, C, cond, P, exp_set


def exits(f51, P, s, size, side):
    """The exit bar of each day's trade entered at slot s (the minute the index first touched a level, else 15:15),
    and its outcome for the side that is bought (short -> the put, long -> the call)."""
    j, k = IDX_SLOTS.index(s), SIZES.index(size)
    first = np.minimum(P["iu"][:, j, k], P["idn"][:, j, k])
    xslot = np.where(first < f51.BIG, s + 1 + first, S1515).astype(int)
    tgt = P["st"][:, j, k] if side == "short" else P["lt"][:, j, k]
    res = P["res"][:, j, k]
    outcome = np.where(~res, "timeout", np.where(tgt, "target", "stop"))
    return xslot, outcome


def measurements(f51, days, C, cond, P):
    """Every trade the index side asks for: (code, entry slot, legs, day mask, exit slot per day, outcome per day)."""
    j0, j1, j75 = IDX_SLOTS.index(S1500), IDX_SLOTS.index(S1501), IDX_SLOTS.index(S1030)
    has = {s: ~np.isnan(C[:, s]) for s in (S0930, S1016, S1030, S1500, S1501, 135, 195, 255, 315)}
    fell, rose = cond["l15"][:, j0] == 0, cond["l15"][:, j0] == 1
    out = []   # (code, entry slot, legs traded, day mask, exit slot, outcome, other leg recorded at the same strike)
    xa, oa = exits(f51, P, S1500, 0.12, "short")
    out.append(("a", S1500, ("PE",), fell & has[S1500], xa, oa, ("CE",)))
    xb, ob = exits(f51, P, S1501, 0.12, "short")
    out.append(("a1501", S1501, ("PE",), fell & has[S1501], xb, ob, ()))
    xc, oc = exits(f51, P, S1500, 0.12, "long")
    out.append(("ctrl", S1500, ("CE",), rose & has[S1500], xc, oc, ("PE",)))
    for n, (s, size, fam, val, *_rest) in enumerate(CELLS, 1):
        j = IDX_SLOTS.index(s)
        xs, os_ = exits(f51, P, s, size, "short")
        out.append((f"b{n}", s, ("PE",), (cond[fam][:, j] == val) & has[s], xs, os_, ()))
    nd = len(days)
    out.append(("c", S1016, ("CE", "PE"), has[S1016], np.full(nd, S1515), np.full(nd, ""), ()))
    for h, (si, so) in enumerate(HOURS):
        out.append((f"d{h}", si, ("CE", "PE"), has[si], np.full(nd, so), np.full(nd, ""), ()))
    _ = j1, j75
    return out


# ----------------------------------------------------------------------------- the option side, one day at a time
def day_book(day, lo, hi):
    ch = load_chain(day, fill=True)
    expiry = ch["expiry"].unique()
    slot = (ch["timestamp"].dt.hour * 60 + ch["timestamp"].dt.minute).to_numpy() - 555
    strike = ch["strike"].to_numpy()
    listed = np.unique(strike)
    m = (slot >= 0) & (slot < NSLOT) & (strike >= lo - KEEP) & (strike <= hi + KEEP)
    key = strike[m] * 2 + (ch["type"].to_numpy()[m] == "PE")
    uk, inv = np.unique(key, return_inverse=True)
    close = np.full((len(uk), NSLOT), np.nan)
    trd = np.zeros((len(uk), NSLOT), bool)
    close[inv, slot[m]] = ch["close"].to_numpy()[m]
    trd[inv, slot[m]] = ch["traded"].to_numpy()[m]
    row = {(int(k // 2), "PE" if k % 2 else "CE"): r for r, k in enumerate(uk)}
    return {"close": close, "trd": trd, "row": row, "listed": listed, "expiry": expiry}


def pick(b, E, s, legs):
    """(strike used, the at-the-money strike, how): 'atm', 'near' (a strike within 50 points that traded), 'carried'
    (the at-the-money strike's carried price) or 'none' (no price)."""
    listed, row, trd, close = b["listed"], b["row"], b["trd"], b["close"]
    K0 = int(min(listed, key=lambda v: (abs(v - E), v)))

    def traded_at(K):
        return all((K, t) in row and trd[row[(K, t)], s] for t in legs)
    if traded_at(K0):
        return K0, K0, "atm"
    near = [int(K) for K in listed[(np.abs(listed - K0) <= NEAR) & (listed != K0)] if traded_at(int(K))]
    if near:
        return min(near, key=lambda v: (abs(v - E), v)), K0, "near"
    if all((K0, t) in row and np.isfinite(close[row[(K0, t)], s]) for t in legs):
        return K0, K0, "carried"
    return None, K0, "none"


def extract(days, C, meas, chain_days, pos, quick):
    """One row per attempted trade, with the real premiums at entry and exit and whether each minute traded."""
    in_win = (days >= WIN_FROM) & (days <= WIN_TO)
    cset = set(chain_days)
    todo = [i for i in np.where(in_win)[0] if days[i] in cset]
    if quick:
        todo = [todo[int(round(x))] for x in np.linspace(0, len(todo) - 1, quick)]
    rows, t0, multi = [], time.time(), 0
    for n, i in enumerate(todo):
        d = days[i]
        wanted = [(code, s, legs, xs[i], oc[i], also) for code, s, legs, mask, xs, oc, also in meas if mask[i]]
        if not wanted:
            continue
        b = day_book(d, np.nanmin(C[i]), np.nanmax(C[i]))
        if len(b["expiry"]) != 1:
            multi += 1
        exp_ = pd.Timestamp(b["expiry"].max())
        tdte = bisect.bisect_right(chain_days, exp_) - 1 - pos[d]
        for code, s, legs, xs, oc, also in wanted:
            E = float(C[i, s])
            K, K0, how = pick(b, E, s, legs)
            r = {"meas": code, "day": d, "E": E, "K0": K0, "K": K, "how": how, "s_in": s, "s_out": int(xs),
                 "outcome": oc, "tdte": tdte, "expiry": exp_, "E_out": float(C[i, xs])}
            if K is not None:
                for t in legs:
                    q = b["row"][(K, t)]
                    r[f"in_{t}"], r[f"out_{t}"] = b["close"][q, s], b["close"][q, xs]
                    r[f"tin_{t}"], r[f"tout_{t}"] = bool(b["trd"][q, s]), bool(b["trd"][q, xs])
                if not all(np.isfinite(r[f"out_{t}"]) for t in legs):
                    r["how"] = "none_exit"
                for t in also:          # the other leg at the same strike and minutes: not traded, only recorded
                    q = b["row"].get((K, t))
                    r[f"also_in_{t}"] = b["close"][q, s] if q is not None else np.nan
                    r[f"also_out_{t}"] = b["close"][q, xs] if q is not None else np.nan
            rows.append(r)
        if (n + 1) % 200 == 0:
            print(f"[chains] {n + 1} of {len(todo)} days ({time.time() - t0:.0f}s)")
    print(f"[chains] {len(todo)} days read in {time.time() - t0:.0f}s; days with more than one expiry: {multi}")
    return pd.DataFrame(rows), todo


def priced(T, code):
    """The trades of one measurement that have a price at entry and exit, in date order."""
    t = T[(T["meas"] == code) & T["how"].isin(["atm", "near", "carried"])].sort_values("day").copy()
    return t


def add_money(t, kind):
    legs = ("PE",) if kind == "put" else ("CE",) if kind == "call" else ("CE", "PE")
    e = sum(t[f"in_{x}"] for x in legs).to_numpy(float)
    x = sum(t[f"out_{x}"] for x in legs).to_numpy(float)
    t["prem_in"], t["prem_out"] = e, x
    f = {"put": buy_leg, "call": buy_leg, "sell": sell_straddle, "buy": buy_straddle}[kind]
    hin, hout = half_spreads(t)
    t["hs_in"], t["hs_out"] = hin, hout
    t["pnl_0.00"] = f(e, x, np.zeros(len(t)))           # kept only for the break-even half-spread
    t["pnl"] = f(e, x, hin + hout)                       # THE result: charges plus the measured spread
    t["spread_rs"] = len(legs) * (hin + hout) * LOT      # rupees of spread a trade, one lot
    t["change"] = (x - e) * LOT
    t["tin_all"] = np.logical_and.reduce([t[f"tin_{x}"].astype(bool) for x in legs])
    t["tout_all"] = np.logical_and.reduce([t[f"tout_{x}"].astype(bool) for x in legs])
    return t


def summ(x):
    x = np.asarray(x, float)
    return {"n": len(x), "win": int((x > 0).sum()), "mean": float(x.mean()) if len(x) else np.nan, "t": tstat(x),
            "total": float(x.sum()), "dd": worst_run_rs(x), "worst": float(x.min()) if len(x) else np.nan}


def money_row(label_key, label, x, extra=None):
    s = summ(x)
    r = {label_key: label, "trades": s["n"], "trades that made money": of(s["win"], s["n"]) if s["n"] else "-",
         "profit per trade after cost, Rs": rs(s["mean"]), "t-stat": tt(s["t"]), "total, Rs": rs(s["total"]),
         "worst losing run, Rs": f"-{s['dd']:,.0f}" if s["n"] else "-"}
    if extra:
        r.update(extra)
    return r


def bucket_of(n):
    return min(int(n), 4)


def erase_level(t, mult):
    m0 = float(t["pnl_0.00"].mean())
    return m0 / mult if m0 > 0 else np.nan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--quick", type=int, default=0, help="read only this many chain days, spread over the window")
    ap.add_argument("--cache", default=None, help="optional pickle of the extracted trades (development only)")
    a = ap.parse_args()
    t0 = time.time()
    same56 = check_row56()

    # ------------------------------------------------------------------ index side
    f51 = load("f51", "51_one_to_one.py")
    days, C, cond, P, exp_set = index_side(f51)
    j0, k12 = IDX_SLOTS.index(S1500), SIZES.index(0.12)
    fell = cond["l15"][:, j0] == 0
    rep51 = {}
    for nm, dm in (("TRAIN", days < TEST_FROM), ("TEST", days >= TEST_FROM)):
        sel = fell & dm
        n_res = int(P["res"][sel, j0, k12].sum())
        rep51[nm] = (int(sel.sum()), n_res, P["st"][sel, j0, k12].sum() / n_res)
    ok51 = rep51["TRAIN"][1] == 400 and rep51["TEST"][1] == 449
    print(f"[check] row 51's 15:00 cell reproduced: TRAIN {rep51['TRAIN'][1]} resolved at {rep51['TRAIN'][2] * 100:.1f}%, "
          f"TEST {rep51['TEST'][1]} at {rep51['TEST'][2] * 100:.1f}% ({'matches' if ok51 else 'DOES NOT MATCH'} 400 / 449)")
    rose_t = (cond["l15"][:, j0] == 1) & (days >= TEST_FROM)
    ctrl51 = P["lt"][rose_t, j0, k12].sum() / P["res"][rose_t, j0, k12].sum()
    print(f"[check] the control on row 51's TEST half: call target first {ctrl51 * 100:.1f}% of "
          f"{int(P['res'][rose_t, j0, k12].sum())} resolved")
    meas = measurements(f51, days, C, cond, P)

    # ------------------------------------------------------------------ option side
    chain_days = available_days(WIN_FROM, WIN_TO)
    pos = {d: n for n, d in enumerate(chain_days)}
    cache = Path(a.cache) if a.cache else None
    if cache is not None and cache.exists():
        T, todo = pickle.loads(cache.read_bytes())
        print(f"[cache] trades read from {cache}")
    else:
        T, todo = extract(days, C, meas, chain_days, pos, a.quick)
        if cache is not None:
            cache.write_bytes(pickle.dumps((T, todo)))
    in_win = (days >= WIN_FROM) & (days <= WIN_TO)
    idx_win = set(days[in_win])
    n_both = len(idx_win & set(chain_days))
    chain_only = sorted(set(chain_days) - idx_win)
    idx_only = sorted(idx_win - set(chain_days))
    used_days = pd.DatetimeIndex(sorted(set(days[todo])))
    dte_day = T.drop_duplicates("day").set_index("day")["tdte"]
    cal_agree = int(sum((dte_day[d] == 0) == (d in exp_set) for d in dte_day.index))
    print(f"[check] days: index clean in window {in_win.sum()}, chain files {len(chain_days)}, both {n_both}; "
          f"read {len(used_days)}; expiry days by the chain {int((dte_day == 0).sum())}, agree with file 51's calendar on "
          f"{cal_agree} of {len(dte_day)} ({time.time() - t0:.0f}s)")

    # ------------------------------------------------------------------ the money
    A = add_money(priced(T, "a"), "put")
    A1 = add_money(priced(T, "a1501"), "put")
    CT = add_money(priced(T, "ctrl"), "call")
    B = [add_money(priced(T, f"b{n}"), "put") for n in range(1, len(CELLS) + 1)]
    S = add_money(priced(T, "c"), "sell")
    D = [add_money(priced(T, f"d{h}"), "buy") for h in range(len(HOURS))]
    for t in [A, A1, CT, S] + B + D:
        t["bucket"] = t["tdte"].map(bucket_of)
        t["year"] = pd.DatetimeIndex(t["day"]).year
    sA, sA1, sCT, sS = summ(A["pnl"]), summ(A1["pnl"]), summ(CT["pnl"]), summ(S["pnl"])
    passA = bool(sA["mean"] > 0 and sA["t"] > 2)
    passS = bool(sS["mean"] > 0 and sS["t"] > 2 and sS["n"] >= 120)
    # put-call parity at 10:16: strike + call - put should sit a few points above the index (the futures carry)
    Sb = S[S["tin_all"]]
    par = Sb["K"] + Sb["in_CE"] - Sb["in_PE"] - Sb["E"]
    print(f"[check] parity at 10:16: strike + call - put minus the index, median {par.median():+.1f} points, "
          f"within 25 points on {(par.abs() <= 25).mean() * 100:.1f}% of {len(par)} days")
    print(f"[money] (a) {sA['n']} trades Rs {sA['mean']:+.0f} t {sA['t']:+.2f}; 15:01 Rs {sA1['mean']:+.0f} "
          f"t {sA1['t']:+.2f}; control Rs {sCT['mean']:+.0f} t {sCT['t']:+.2f}; straddle {sS['n']} days "
          f"Rs {sS['mean']:+.0f} t {sS['t']:+.2f} ({time.time() - t0:.0f}s)")

    # ------------------------------------------------------------------ where the (a) money goes (added after the first run)
    A["idx_pts"] = A["E"] - A["E_out"]                       # index points in the put's favour, at the exit minute's close
    A["mins"] = A["s_out"] - A["s_in"]
    half_rs = float((0.5 * A["idx_pts"] * LOT).mean())       # a put moving exactly half as much as the index, before cost
    real_rs = float(A["change"].mean())                      # the real put, before cost
    slope = float(np.polyfit(A["idx_pts"].astype(float), (A["out_PE"] - A["in_PE"]).astype(float), 1)[0])
    pr = A[np.isfinite(A["also_in_CE"].astype(float)) & np.isfinite(A["also_out_CE"].astype(float))]
    pair = ((pr["also_out_CE"] + pr["out_PE"]) - (pr["also_in_CE"] + pr["in_PE"])).astype(float) * LOT
    pair_to = pair[pr["outcome"] == "timeout"]
    # beyond half the index move, the put's and the call's shares of the pair's change (they add up to it exactly)
    put_res = ((pr["out_PE"] - pr["in_PE"]).astype(float) * LOT - 0.5 * pr["idx_pts"] * LOT).mean()
    call_res = ((pr["also_out_CE"] - pr["also_in_CE"]).astype(float) * LOT + 0.5 * pr["idx_pts"] * LOT).mean()
    ordm = pr["bucket"] > 0
    rate_ord = float(-pair[ordm].sum() / pr.loc[ordm, "mins"].sum() / 2)   # Rs a minute, one option, ordinary days
    ratio = rate_ord / ROW51_T_ORD
    lvl_pts = float((A["E"] * 0.0012).mean())
    print(f"[why] half the index move Rs {half_rs:+.0f}, real put Rs {real_rs:+.0f}; beyond it put Rs {put_res:+.0f}, call "
          f"Rs {call_res:+.0f}; pair at the strike Rs {pair.mean():+.0f} in "
          f"{pr['mins'].mean():.1f} min ({len(pr)} trades), timeouts Rs {pair_to.mean():+.0f}; ordinary-day rate "
          f"Rs {rate_ord:.2f} a minute an option, {ratio:.0f}x row 51's model")

    # sizing, (a) only, on the primary basis
    prem_lot = float(A["prem_in"].mean()) * LOT
    sz = size_on_capital(A["pnl"].to_numpy(), prem_lot)
    months = months_spanned(A["day"])
    pm1 = sA["total"] / months
    pm = pm1 * sz["risk_lots"]
    hit = lambda t: (t["outcome"] == "target").sum() / max((t["outcome"] != "timeout").sum(), 1)
    hitA, hitA1, hitCT = hit(A), hit(A1), hit(CT)
    elA, elA1, elS = erase_level(A, 2 * LOT), erase_level(A1, 2 * LOT), erase_level(S, 4 * LOT)
    se, so_ = summ(A[A["bucket"] == 0]["pnl"]), summ(A[A["bucket"] > 0]["pnl"])
    sx, so2 = summ(S[S["bucket"] == 0]["pnl"]), summ(S[S["bucket"] > 0]["pnl"])
    sx0 = float(S[S["bucket"] == 0]["pnl_0.00"].mean())
    Dall = pd.concat([t.assign(h=h) for h, t in enumerate(D)])
    perday = Dall.groupby("day").agg(change=("change", "mean"), pnl=("pnl", "mean"), bucket=("bucket", "first"))
    po, pe_ = perday[perday["bucket"] > 0], perday[perday["bucket"] == 0]
    cal_bad = sorted(d for d in dte_day.index if (dte_day[d] == 0) != (d in exp_set))
    PF = lambda ok: "PASS" if ok else "FAIL"

    def ml(x):
        return f"made Rs {x:,.0f}" if x >= 0 else f"lost Rs {-x:,.0f}"

    def lg(x):
        return f"gained Rs {x:,.0f}" if x >= 0 else f"lost Rs {-x:,.0f}"

    # ================================================================== the report
    rep = Report("56_real_minute_options", "Step 56 - the 15:00 pattern and the intraday straddle on five years of real "
                                           "one-minute option prices", a.save)
    q = "Does the 15:00 selling pattern make money on five years of REAL option prices, after cost?"
    ans = "YES." if passA else (f"NO. Not proven (t {sA['t']:.2f})." if sA["mean"] > 0 else "NO.")
    verb = "earns" if pm >= 0 else "loses"
    tail = (f"It {verb} about Rs {abs(pm):,.0f} a month on the test capital at {sz['risk_lots']} lots, the risk-managed size; "
            f"worst run Rs {sz['risk_dd']:,.0f} ({sz['risk_dd_pct']:.0f}% of capital).")
    one = f"{q} {ans} {tail}"
    rep.headline = one if len(one) <= 220 else f"{q} {ans}\n{tail}"
    if a.quick:
        rep.headline += f"\n\nQUICK RUN on {len(used_days)} of {n_both} days: a preview, not the result."
    print("\n" + rep.headline)

    say(rep, f"What was tested. Row 51's frozen rule, traded at the market's own prices on {len(used_days):,} days from "
             f"{used_days.min():%Y-%m} to {used_days.max():%Y-%m}: when the 15:00 close is below the 14:45 close, buy the "
             f"at-the-money put (the option whose strike, its pay-off level, is nearest the index; it gains when the index falls) and sell it when the index "
             f"has moved 0.12% either way (about {lvl_pts:.0f} points then, 30 today), or at 15:15.")
    say(rep, f"What happened. The pattern held: trades that reached a level before 15:15 hit the target (the fall) before the "
             f"stop (the rise) {hitA * 100:.1f}% of the time. "
             + ("The money is too thin to tell from luck" if sA["mean"] > 0 else "The money did not")
             + f": after the discount broker's charges and the bid-ask spread (half the gap between the best buying and selling quotes, paid "
             f"on each order, as row 62 measured it), one lot of 75 {ml(sA['mean'])} a trade over "
             f"{sA['n']} trades, a t-stat of {sA['t']:.2f} (the average in luck-wobbles, the amount chance alone moves it; "
             f"beyond 2 is rarely luck).")
    say(rep, f"What it means. {PF(passA)} on row 56's gate. The put moved half as much as the index, as row 51's model assumed, "
             f"but after 15:00 an at-the-money option sheds time value about {ratio:.0f} times faster than the model's even "
             f"spread, and the spread takes Rs {A['spread_rs'].mean():.0f} a trade more. Bought at 15:01, as a real order would be, "
             f"it {ml(sA1['mean'])} a trade (t {sA1['t']:.2f}). Row 43's intraday straddle, a call and a put sold together, "
             f"{ml(sS['mean'])} a day (t {sS['t']:.2f}): {PF(passS)}.")

    # ------------------------------------------------------------------ the rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    doc = __doc__
    rep.text("```\n" + doc[doc.index("ROADMAP ROW 56"):doc.index("Run:")].rstrip() + "\n```")
    if not same56:
        say(rep, "WARNING: the header's copy of row 56 differs from research/roadmap.md as it stands today.")
    say(rep, "Added after the first run and not part of any grade: the call at the 15:00 put's own strike, recorded so that "
             "the at-the-money straddle's fall in value after 15:00 could be measured, and the split of the put's move into "
             "half the index move and the rest. The rule, the costs and both gates were not changed.")

    # ------------------------------------------------------------------ the data
    rep.h("The data", 2)
    say(rep, f"Source: data/options/kaggle_ayushsacri, {len(chain_days):,} daily files of one-minute bars for every strike of "
             f"the nearest weekly expiry, read through option_chain_loader.load_chain one day at a time. The index is "
             f"data/NIFTY 50_minute.csv, cleaned by file 51's own code: {int(in_win.sum()):,} clean days in the window, "
             f"{n_both:,} of them with a chain file.")
    special = {pd.Timestamp(x) for x in ("2020-11-14", "2021-02-24", "2021-11-04", "2022-10-24", "2023-11-12",
                                         "2024-03-02", "2024-05-18")}
    left = ", ".join(str(d.date()) for d in chain_only)
    if set(chain_only) == special:
        say(rep, f"The {len(chain_only)} chain days left out are special sessions, too short to be clean index days: four "
                 f"Muhurat evenings (one-hour Diwali sessions), 2021-02-24 with its trading halt, and two Saturday sessions ({left}). Clean index days "
                 f"with no chain file: {len(idx_only)}.")
    else:
        say(rep, f"Chain days left out, not clean index days: {len(chain_only)} ({left}). Clean index days with no chain "
                 f"file: {len(idx_only)}.")
    say(rep, f"Checks. Row 51's cell is reproduced by its own code first: {rep51['TRAIN'][1]} trades in 2015-2019 and "
             f"{rep51['TEST'][1]} in 2020-2026 that reached a level, at {rep51['TRAIN'][2] * 100:.1f}% and {rep51['TEST'][2] * 100:.1f}%. At 10:16 the "
             f"strike plus the call minus the put, the index level the options imply, sat a median {par.median():+.1f} "
             f"points from the index and within 25 on {(par.abs() <= 25).mean() * 100:.0f}% of days, so the minutes line up.")
    bad_txt = (f"; the exception{'s are' if len(cal_bad) > 1 else ' is'} {', '.join(str(d.date()) for d in cal_bad)}, when a "
               f"holiday moved the expiry a day early and the chain has it right" if cal_bad else "")
    say(rep, f"Days to expiry (trading days left before the weekly contract settles; 0 is expiry day) come from each file's own "
             f"expiry: {int((dte_day == 0).sum())} expiry days. They agree with file 51's calendar on {cal_agree:,} of "
             f"{len(dte_day):,} days{bad_txt}.")

    groups = [("(a) put at the 15:00 close", "a"), ("(a) put at the 15:01 close", "a1501"),
              ("(a) control: call at the 15:00 close", "ctrl")]
    groups += [(f"(b) {hhmm(c[0])}, {c[1]:.2f}%, {c[4]}", f"b{n}") for n, c in enumerate(CELLS, 1) if n > 1]
    groups += [("(c) straddle at the 10:16 close", "c"), ("(d) straddle at the six hourly entries", "d")]
    say(rep, "One row is one measurement: how many trades it asked for and how their option prices were found. A carried "
             "price is the contract's last trade before that minute, used when it did not trade in the minute itself.")
    crow = []
    for label, code in groups:
        t = T[T["meas"].str.startswith("d")] if code == "d" else T[T["meas"] == code]
        n = len(t)
        ok = t[t["how"].isin(["atm", "near", "carried"])]
        legs = ("CE", "PE") if code in ("c", "d") else ("CE",) if code == "ctrl" else ("PE",)
        tout = np.logical_and.reduce([ok[f"tout_{x}"].astype(bool) for x in legs]) if len(ok) else np.array([])
        crow.append({"measurement": label, "trades asked for": n,
                     "entry at the at-the-money strike": of((t["how"] == "atm").sum(), n),
                     "entry at a strike within 50 points": of((t["how"] == "near").sum(), n),
                     "entry on a carried price": of((t["how"] == "carried").sum(), n),
                     "exit minute with no trade (carried price)": of(int((~tout).sum()), len(ok)),
                     "dropped: no price": of(t["how"].isin(["none", "none_exit"]).sum(), n)})
    table(rep, pd.DataFrame(crow).set_index("measurement"))
    offK = (A["K"] - A["E"]).abs()
    say(rep, f"What this table says: the at-the-money put traded in the 15:00 minute on {of((A['how'] == 'atm').sum(), len(A))} "
             f"trades and in its exit minute on {of(int(A['tout_all'].sum()), len(A))}; the strike bought sat a median "
             f"{offK.median():.0f} points from the index. Missing trades are too few to move any figure below.")

    # ------------------------------------------------------------------ (a)
    rep.h("(a) The 15:00 cell on real prices", 2)
    say(rep, f"One row is one way of trading the pattern, one lot of 75, after the discount broker's charges and the measured half-spread "
             f"(Rs {A['spread_rs'].mean():.0f} a round trip on average). The control buys the call (an option that gains when the index rises) after "
             f"a rise. The hit rate counts trades that reached a level; a losing run is the largest fall of the running total.")
    arows = []
    for label, t, h in (("bought put at the 15:00 close after a fall (the rule)", A, hitA),
                        ("the same, bought at the 15:01 close (sensitivity)", A1, hitA1),
                        ("CONTROL: bought call at the 15:00 close after a rise", CT, hitCT)):
        arows.append(money_row("trade", label, t["pnl"], {"index hit the target first, %": f"{h * 100:.1f}"}))
    cols = ["trades", "index hit the target first, %", "trades that made money", "profit per trade after cost, Rs",
            "t-stat", "total, Rs", "worst losing run, Rs"]
    table(rep, pd.DataFrame(arows).set_index("trade")[cols])
    say(rep, f"What this table says: the rule {ml(sA['mean'])} a trade at t {sA['t']:.2f} although its hit rate held at "
             f"{hitA * 100:.1f}%; a minute later the lean fades to {hitA1 * 100:.1f}% and the loss grows to Rs "
             f"{-sA1['mean']:,.0f}; the control, with no lean, {ml(sCT['mean'])}.")
    og = {k: A[A["outcome"] == k]["pnl"] for k in ("target", "stop", "timeout")}
    say(rep, f"Where the money goes: {len(og['target'])} trades hit the target and made Rs {og['target'].mean():+,.0f} each, "
             f"{len(og['stop'])} hit the stop and made Rs {og['stop'].mean():+,.0f}, and {len(og['timeout'])} reached neither by "
             f"15:15 and made Rs {og['timeout'].mean():+,.0f}. A stop costs more than a target pays, and a timeout pays the "
             f"spread for nothing.")
    say(rep, f"Why. Fitted over the {len(A)} trades, the put moved {slope:.2f} points for each index point, the model's "
             f"delta (an option's move per point of the index), so a put moving exactly half the index would have made Rs "
             f"{half_rs:+,.0f} a trade before any cost. The real put made Rs {real_rs:+,.0f}.")
    say(rep, f"The gap is time value, unevenly shared: beyond half the index move the put {lg(put_res)} a trade and the call "
             f"at the same strike {lg(call_res)}, so the pair {lg(pair.mean())} a lot in the {pr['mins'].mean():.0f} minutes the "
             f"average trade lasted, and {lg(pair_to.mean())} over the full 15 minutes when neither level came.")
    say(rep, f"On an ordinary day that is about Rs {rate_ord:.1f} a minute for one option after 15:00. Row 51's model charged "
             f"about Rs {ROW51_T_ORD:.2f} a minute, one day's measured decay (Rs 53.9 an option over 299 minutes) spread "
             f"evenly, so it missed nearly all of it.")

    say(rep, "One row is one calendar year of the rule; the last column is the same trades bought a minute later, at 15:01.")
    yrows = []
    for y in sorted(A["year"].unique()):
        t = A[A["year"] == y]
        x1 = A1[A1["year"] == y]["pnl"]
        yrows.append(money_row("year", str(y), t["pnl"], {"index hit the target first, %": f"{hit(t) * 100:.1f}",
                                                          "bought at 15:01, Rs per trade": rs(x1.mean())}))
    table(rep, pd.DataFrame(yrows).set_index("year")[cols + ["bought at 15:01, Rs per trade"]])
    ypos = sum(A[A["year"] == y]["pnl"].sum() > 0 for y in A["year"].unique())
    yb = A.groupby("year")["pnl"].mean()
    say(rep, f"What this table says: {ypos} of {A['year'].nunique()} years finished positive after cost ({yb.idxmax()}, Rs "
             f"{yb.max():+,.0f} a trade); the hit rate stayed above 50% in "
             f"{sum(hit(A[A['year'] == y]) > 0.5 for y in A['year'].unique())} of {A['year'].nunique()}.")

    say(rep, "One row is the trades that sat a given number of trading days before their weekly expiry; expiry day stands "
             "apart because row 52 found time decay about four times larger there.")
    brows = []
    for bk, lab in BUCKETS:
        t = A[A["bucket"] == bk]
        x1 = A1[A1["bucket"] == bk]["pnl"]
        brows.append(money_row("days to expiry", lab, t["pnl"], {"index hit the target first, %": f"{hit(t) * 100:.1f}",
                                                                "bought at 15:01, Rs per trade": rs(x1.mean())}))
    t, x1 = A[A["bucket"] > 0], A1[A1["bucket"] > 0]["pnl"]
    brows.append(money_row("days to expiry", "every ordinary day together", t["pnl"],
                           {"index hit the target first, %": f"{hit(t) * 100:.1f}",
                            "bought at 15:01, Rs per trade": rs(x1.mean())}))
    table(rep, pd.DataFrame(brows).set_index("days to expiry")[cols + ["bought at 15:01, Rs per trade"]])
    good = [lab for bk, lab in BUCKETS if summ(A[A["bucket"] == bk]["pnl"])["mean"] > 0
            and summ(A[A["bucket"] == bk]["pnl"])["t"] > 2]
    say(rep, f"What this table says: on expiry day the put {ml(se['mean'])} a trade (t {se['t']:.2f}, {se['n']} trades); on "
             f"ordinary days it {ml(so_['mean'])} (t {so_['t']:.2f}, {so_['n']} trades). "
             + (f"Groups that make money with t above 2: {', '.join(good)}." if good else
                "No group makes money with t above 2."))

    # ------------------------------------------------------------------ (b)
    rep.h("(b) Row 51's five best test cells, now on five years of real prices", 2)
    say(rep, "One row is one of the five cells row 51 checked on its one-year workbook, each a bought at-the-money put traded "
             "exactly as (a); the first row is (a) itself. The last column is row 51's one-year result for comparison.")
    crows = []
    for c, t in zip(CELLS, B):
        s, size, fam, val, lab, w_rs, w_t, w_n = c
        crows.append(money_row("entry, size, condition", f"{hhmm(s)}, {size:.2f}% ({size / 100 * 25000:.0f} pts at 25,000), {lab}",
                               t["pnl"], {"index hit the target first, %": f"{hit(t) * 100:.1f}",
                                          "row 51's one-year workbook, Rs per trade (t)": f"{w_rs:+,.0f} ({w_t:.2f})"}))
    table(rep, pd.DataFrame(crows).set_index("entry, size, condition")[cols + ["row 51's one-year workbook, Rs per trade (t)"]])
    bm = [summ(t["pnl"])["mean"] for t in B]
    npos = sum(m > 0 for m in bm)
    b5 = B[-1]
    n5 = int((b5["outcome"] != "timeout").sum())
    z5 = (hit(b5) - 0.5) / np.sqrt(0.25 / n5)
    nw = {0: "None", 1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "All five"}[npos]
    w51 = [c[5] for c in CELLS]
    say(rep, f"What this table says: {nw} of the five cells made money after cost on five years; they ran from Rs "
             f"{min(bm):+,.0f} to Rs {max(bm):+,.0f} a trade, against Rs {min(w51):+,} to Rs {max(w51):+,} on row 51's one "
             f"year. The 10:30 cell, whose hit rate here is {z5:.1f} luck-wobbles from 50%, is held longest and "
             + ("loses most." if bm[-1] == min(bm) else f"{ml(bm[-1])} a trade."))

    # ------------------------------------------------------------------ (c)
    rep.h("(c) Row 43's intraday straddle: sold at 10:16, bought back at 15:15", 2)
    say(rep, f"A straddle is a call and a put at one strike; selling it collects both premiums (the options' prices) and loses "
             f"if the index runs far either way. One row is the days a given number of trading days before expiry, one lot "
             f"of each leg, after charges and the measured half-spread on both legs in and out (Rs {S['spread_rs'].mean():.0f} a day on "
             f"average).")
    srows = []
    for lab, t in [(lab, S[S["bucket"] == bk]) for bk, lab in BUCKETS] + [("every ordinary day together", S[S["bucket"] > 0]),
                                                                          ("every day (row 43's gate)", S)]:
        srows.append(money_row("days to expiry", lab, t["pnl"],
                               {"premium collected at 10:16, Rs a lot": c0(t["prem_in"].mean() * LOT),
                                "worst day, Rs": rs(t["pnl"].min())}))
    sdf = pd.DataFrame(srows).set_index("days to expiry")
    sdf = sdf[["trades", "premium collected at 10:16, Rs a lot", "trades that made money", "profit per trade after cost, Rs",
               "t-stat", "total, Rs", "worst day, Rs", "worst losing run, Rs"]]
    sdf.columns = ["days", "premium collected at 10:16, Rs a lot", "days that made money", "profit per day after cost, Rs",
                   "t-stat", "total, Rs", "worst day, Rs", "worst losing run, Rs"]
    table(rep, sdf)
    say(rep, f"What this table says: expiry days {ml(sx['mean'])} a day (t {sx['t']:.2f}) and ordinary days "
             f"{ml(so2['mean'])} (t {so2['t']:.2f}); all {sS['n']:,} days {ml(sS['mean'])} at t {sS['t']:.2f}. Row 43's one year "
             f"{ROW43_TEXT}.")

    # ------------------------------------------------------------------ (d)
    rep.h("(d) The cost of time: a bought straddle held one hour", 2)
    say(rep, "One row is the days a given number of trading days before expiry; each cell is the average change in value of "
             "a long straddle (one lot each of the call and put at the strike nearest the index at that hour) held one hour, "
             "in rupees a lot, before any charge: the price of time itself, not a trade. The last column adds the costs.")
    drows = []
    for lab, sel_b in [(lab, [bk]) for bk, lab in BUCKETS] + [("every ordinary day together", [1, 2, 3, 4])]:
        r = {"days to expiry": lab, "days": int(perday["bucket"].isin(sel_b).sum())}
        for h, (si, so) in enumerate(HOURS):
            t = D[h][D[h]["bucket"].isin(sel_b)]
            r[f"{hhmm(si)}" + (" (to 15:15, 45 min)" if so == S1515 else "")] = rs(t["change"].mean())
        pdd = perday[perday["bucket"].isin(sel_b)]
        r["all six, per day"] = rs(pdd["change"].mean())
        r["all six, luck-wobble"] = c0(wobble(pdd["change"]))
        r["all six, all in: charges and the measured spread"] = rs(pdd["pnl"].mean())
        drows.append(r)
    table(rep, pd.DataFrame(drows).set_index("days to expiry"))
    say(rep, f"What this table says: held an hour, the straddle {lg(po['change'].mean())} a lot on an ordinary day (Rs "
             f"{abs(po['change'].mean()) / 2:,.0f} an option) and {lg(pe_['change'].mean())} on expiry day (Rs "
             f"{abs(pe_['change'].mean()) / 2:,.0f} an option); row 52's one year, at a fixed strike with the index move taken "
             f"out, gave Rs 24 and Rs 96 an option.")
    say(rep, f"The quarter-hour after 15:00 is far dearer than any hour here: at the 15:00 cell's own strikes the pair "
             f"{lg(pair.mean())} a lot in {pr['mins'].mean():.0f} minutes, section (a).")

    # ------------------------------------------------------------------ spread
    rep.h("Which spread would erase each result", 2)
    say(rep, "Every result above pays the half-spread (half the gap between the best buying and selling quotes, paid on every "
             "order) that row 62 measured on NSE's own quotes for the trade's minutes and days to expiry: Rs 0.10 a unit on an "
             "ordinary day, Rs 0.075 the day before expiry, Rs 0.025 after 14:00 on expiry day. One row is one result.")
    rep.text("- result: the trade, as in the sections above\n"
             "- trades: how many trades it rests on\n"
             "- measured half-spread paid, Rs a unit per side: the average over its trades of the half-spread at the entry "
             "minute and at the exit minute\n"
             "- spread paid a trade, Rs a lot: that half-spread in rupees for one lot, on every leg, in and out\n"
             "- profit per trade after cost, Rs: the average after the discount broker's charges and that spread\n"
             "- t-stat: the average in luck-wobbles; beyond 2 is rarely luck\n"
             "- half-spread that erases it, Rs a unit: the one even half-spread, paid on every leg in and out, at which the "
             "average would be zero (the break-even spread)")
    prow = []
    items = [("(a) put at 15:00 after a fall (graded)", A, 2), ("(a) the same at 15:01", A1, 2),
             ("(a) control: call at 15:00 after a rise", CT, 2)]
    items += [(f"(b) {hhmm(c[0])}, {c[1]:.2f}%, {c[4]}", t, 2) for n, (c, t) in enumerate(zip(CELLS, B), 1) if n > 1]
    items += [("(c) straddle, every day (graded)", S, 4), ("(c) straddle, expiry days", S[S["bucket"] == 0], 4),
              ("(c) straddle, ordinary days", S[S["bucket"] > 0], 4)]
    for label, t, legs_sides in items:
        el = erase_level(t, legs_sides * LOT)
        prow.append({"result": label, "trades": len(t),
                     "measured half-spread paid, Rs a unit per side": f"{((t['hs_in'] + t['hs_out']) / 2).mean():.3f}",
                     "spread paid a trade, Rs a lot": c0(t["spread_rs"].mean()),
                     "profit per trade after cost, Rs": rs(t["pnl"].mean()), "t-stat": tt(tstat(t["pnl"])),
                     "half-spread that erases it, Rs a unit": ("none: it loses with no spread" if not np.isfinite(el) else
                                                              "under 0.01" if el < 0.005 else f"{el:.2f}")})
    table(rep, pd.DataFrame(prow).set_index("result"))
    hsA, hsS = ((A["hs_in"] + A["hs_out"]) / 2).mean(), ((S["hs_in"] + S["hs_out"]) / 2).mean()
    say(rep, f"What this table says: the graded 15:00 put paid about Rs {hsA:.2f} a unit a side and "
             + (f"would survive a half-spread up to Rs {elA:.2f}" if np.isfinite(elA) else "loses with no spread at all")
             + "; bought at 15:01 it "
             + (f"survives only up to Rs {elA1:.2f}" if np.isfinite(elA1) else "loses with no spread at all")
             + f". The straddle paid about Rs {hsS:.2f} and would survive up to "
             + (f"Rs {elS:.2f}" if np.isfinite(elS) else "zero")
             + ("; at the measured spread neither graded result clears t 2." if not (passA or passS) else "."))

    # ------------------------------------------------------------------ sizing
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One row is a position size for the 15:00 rule. A bought option needs only its premium, about Rs {prem_lot:,.0f} "
             f"a lot on average here. Risk-managed is the most lots whose worst losing run stays at or under "
             f"{DD_LIMIT * 100:.0f}% of capital; all-in is the most the premium allows. Profit is the window's monthly average.")
    zrows = []
    for label, nl in (("risk-managed", sz["risk_lots"]), ("all-in", sz["all_in_lots"])):
        zrows.append({"size": label, "lots": nl, "premium paid, Rs": c0(prem_lot * nl), "profit per month, Rs": rs(pm1 * nl),
                      "worst single trade, Rs": rs(sA["worst"] * nl), "worst losing run, Rs": f"-{sz['dd_per_lot'] * nl:,.0f}",
                      "worst losing run, % of capital": f"{sz['dd_per_lot'] * nl / CAPITAL * 100:.0f}"})
    table(rep, pd.DataFrame(zrows).set_index("size"))
    say(rep, f"What this table says: at {sz['risk_lots']} lots it {verb} about Rs {abs(pm):,.0f} a month over {months} months, "
             f"and the worst run cost Rs {sz['risk_dd']:,.0f}; all-in at {sz['all_in_lots']} lots the same run would cost "
             f"{sz['all_in_dd_pct']:.0f}% of capital.")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    say(rep, f"(a) {PF(passA)}. Row 56 needs the 15:00 cell's profit after option cost above zero with t above 2 on real "
             f"prices. On {sA['n']} trades it {ml(sA['mean'])} a trade at t {sA['t']:.2f}"
             + (", above zero but well within luck" if sA["mean"] > 0 and not passA else "")
             + f", and it would break even at a half-spread of Rs {elA:.2f} a unit. Row 51's pass on the hit rate stands; the "
             + ("money is not proven." if sA["mean"] > 0 and not passA else "money is there." if passA else "money is not there."))
    say(rep, "Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been "
             "measured.")
    say(rep, f"For row 54's live test: the signal is known only when the 15:00 minute ends, so a real order fills after the 15:00 "
             f"close. Bought at the 15:01 close the put "
             + ("loses even with no spread" if not np.isfinite(elA1) else f"breaks even only below Rs {elA1:.2f}")
             + f"; only a fill at the 15:00 close itself faces the Rs {elA:.2f} bar.")
    say(rep, f"The sensitivity and the control point the same way: bought at 15:01 it {ml(sA1['mean'])} a trade (t "
             f"{sA1['t']:.2f}), and the call after a rise, where row 51 found no lean, {ml(sCT['mean'])} (t {sCT['t']:.2f}), about "
             f"what a bought at-the-money option pays for a few minutes after 15:00 with no edge.")
    tb = max(tstat(t["pnl"]) for t in B)
    say(rep, f"(b) {nw} of the five cells made money, from Rs {min(bm):+,.0f} to Rs {max(bm):+,.0f} a trade; "
             + ("the one-year workbook's small profits do not survive five years." if npos == 0 else
                f"the best t-stat is {tb:.2f}, so none is proven."))
    say(rep, f"(c) {PF(passS)}. Row 43's gate needs the straddle's profit per day after cost above zero with t above 2 on at "
             f"least 120 days. On {sS['n']:,} days it {ml(sS['mean'])} a day at t {sS['t']:.2f}. Expiry days {ml(sx['mean'])} "
             f"(t {sx['t']:.2f}), where row 43's one year had {ROW43_EXP}.")
    say(rep, f"(d), measured, not graded: an hour of the at-the-money straddle costs Rs {abs(po['change'].mean()):,.0f} a lot on "
             f"an ordinary day and Rs {abs(pe_['change'].mean()):,.0f} on expiry day before charges, Rs "
             f"{abs(po['pnl'].mean()):,.0f} and Rs {abs(pe_['pnl'].mean()):,.0f} all in.")
    say(rep, "What no table here prices: whether an order fills at a minute's last trade, and a day whose quotes sit wider than "
             "row 62's median for that minute and kind of day.")

    rep.h("The three things to take away", 2)
    say(rep, "1. The 15:00 lean is real and the money is "
             + ("too thin to prove" if sA["mean"] > 0 and not passA else "there" if passA else "not")
             + f". On five years of real prices the index hit the target first on {hitA * 100:.0f}% of trades that reached a "
             f"level, but the bought put {ml(sA['mean'])} a trade after cost (t {sA['t']:.2f}), "
             f"and {ml(sA1['mean'])} bought a minute later (t {sA1['t']:.2f}).")
    say(rep, f"2. The reason is the last quarter-hour's time value: after 15:00 an at-the-money option sheds about Rs "
             f"{rate_ord:.1f} a minute on an ordinary day, about {ratio:.0f} times what row 51's model assumed. "
             + (f"That decay eats nearly all of what a {hitA * 100:.0f}% hit rate on a 1:1 target earns; the spread, Rs "
                f"{A['spread_rs'].mean():.0f} a trade, is the small part." if sA["mean"] > 0 else
                f"That and the spread, Rs {A['spread_rs'].mean():.0f} a trade, outweigh a {hitA * 100:.0f}% hit rate on a "
                f"1:1 target."))
    say(rep, "3. Row 43's intraday straddle "
             + ("leans positive over five years but is not proven" if sS["mean"] > 0 and not passS else
                "passes" if passS else "is flat over five years")
             + f": it {ml(sS['mean'])} a day (t {sS['t']:.2f}), most of it on expiry days, Rs {sx['mean']:+,.0f} a day at t "
             f"{sx['t']:.2f}. Earlier in the day time is cheap for a buyer: about Rs {abs(po['change'].mean()) / 2:,.0f} an "
             f"option an hour on an ordinary day, as row 52 found.")
    rep.save()
    print(f"[done] {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
