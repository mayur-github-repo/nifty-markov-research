"""
Step 52 - what an at-the-money NIFTY option really costs a buyer intraday, on real prices, and the three buyer tests
the formula penalised, re-scored.

WHY THIS FILE EXISTS
Two things this project told the owner were wrong, and both ran against the option BUYER.
(1) It said buying an at-the-money option from 10:16 to 15:15 costs about Rs 1,300 a lot in time decay (roadmap,
    review of rows 46 and 47). That was decay with the index frozen, priced by Black-Scholes off India VIX. It left
    out the gamma a buyer owns, which pays much of the decay back whenever the index moves, and the formula also
    overstates intraday decay (file 43: 15% too high at 10:16, about 4% at 15:15). On real prices file 43's short
    straddle held 10:16 to 15:15 on non-expiry days made only Rs +59 a day after cost.
(2) Every intraday direction idea (files 16, 18, 19, 39, 46, 47) was graded at the FUTURES round trip, 0.0568% of
    contract value, but the owner trades options, whose statutory charges per unit of direction are far smaller.
    And file 33, the one option-buying test, was priced by the same formula, which overstated the premium at entry
    by more than at exit: biased against a buyer.
This file measures the real cost on file 43's one-minute workbook and re-scores the three buyer tests on real prices.

ROADMAP ROW 52, AS REGISTERED 2026-10-01 BEFORE ITS DATA WAS READ (printed in the report as written)
| 52 | WHAT INTRADAY OPTIONS REALLY COST A BUYER, and the buyer tests the formula penalised (2026-10-01; corrects
the earlier claim that holding an option from 10:16 to 15:15 costs about Rs 1,300 in decay) | on 242 days of real
one-minute option prices, measure the net cost of holding a long at-the-money straddle for 5, 15, 30, 60, 120
minutes and to 15:15 from each time of day, by days to expiry, which is what a buyer pays for time after the gamma
he owns pays some of it back; measure how rich the 09:15 first print is against 09:16, 09:20 and 09:30 on ordinary
days and on expiry days; then re-run on real prices file 33's first-candle rule, file 16's 'short the first 15
minutes' as a bought put at 09:16 and as a sold call at 09:15 and at 09:16, and file 46's chart-matching signal on
the days inside the window | the 242-day one-minute option workbook; it holds only the 09:15 at-the-money strike
each day, so any later entry trades an option that has drifted in or out of the money, stated in every table | the
window only; 242 days is short, so re-scores are indicative | The discount broker charges from costs.py plus a stated
half-spread | measurement row; each re-score re-reads its own original gate on real prices, labelled indicative |
not run | PROPOSED |

THE MEASUREMENTS (expands row 52; this block is printed in the report as written)
    data       data/options/nifty_1y_1min.xlsx, file 43's workbook: real one-minute call and put bars at ONE strike a
               day, the 09:15 at-the-money strike, on the nearest weekly expiry, and the index on its Spot_1min sheet,
               same minutes. Days, strike and days to expiry are file 43's own (build_days, loaded read-only through
               importlib): 240 days, strike = the 09:15 index close rounded to 50, days to expiry counted in trading
               days on file 43's calendar (0 = the expiry day itself).
    clock      "the HH:MM close" is the close of the one-minute bar stamped HH:MM, which prints one minute later (file
               43's convention: entry at the 10:16 close, exit at the 15:15 close). "The first print" is the 09:15
               bar's OPEN, the day's first trade (file 48: NSE's official open equals it on 46 of 46 expiry days). A
               hold of h minutes runs from the entry bar's close to the close of the bar h minutes later. Nothing is
               held past the 15:15 close.
    A          LONG straddle, one lot of 75 calls plus one lot of 75 puts at the day's strike, bought at the close of
               every bar from 09:16 to 14:45 and held 5, 15, 30, 60 or 120 minutes (only when the exit is at or before
               15:15) or to the 15:15 close. Reported: the average change in value per lot, by days to expiry (0, 1,
               2, 3, 4 or more) and, for the one-hour hold, by the time of day of the purchase (09:16-09:59,
               10:00-11:29, 11:30-12:59, 13:00-14:15). Each day's entries are averaged first; every luck-wobble and
               t-stat is taken across DAYS, never across the overlapping entries of one day.
               ONE OPTION ALONE: the same holds for the call and for the put with the part explained by the index
               move taken out: change - delta at entry x index change. The delta comes from the real prices: the
               slope of the leg's one-minute change on the index's one-minute change over the 30 minutes up to and
               including the entry bar (at least 10; before 09:25 it is set to +0.5 and -0.5, since the strike is at
               the money at 09:15 by construction). Both legs are then scaled so that the call delta minus the put
               delta is exactly 1, which put-call parity requires; one-minute index closes lag the options, which
               pulls every raw slope toward zero. THE ANSWER per option is the average of the call and the put.
    B          the straddle at the first print (call open + put open of the 09:15 bar) against the 09:15, 09:16,
               09:20 and 09:30 closes: the fall in rupees per lot, the fall as a percent of the first print (average
               fall over average first print, file 48's definition), and the days it fell, ordinary and expiry apart.
    C1         file 33's first-candle rule: its own signals() run unchanged on the workbook's index minutes, traded
               on REAL option prices. Entry at the entry bar's close; stop at the close of the first bar whose index
               low (call) or high (put) reaches the candle's 50% level; target +20% of the entry premium checked at
               each minute close and filled at exactly +20%; time stop 30 minutes; stop beats target on the same bar.
               Only the strike differs: file 33 rounds the index at entry to 50, the workbook has the 09:15 strike;
               the days they differ are counted. File 33 skipped days without a VIX print only because it priced by
               formula; VIX plays no part here.
               GATE (row 33): win rate above the break-even rate the stop and target imply in premium terms, AND mean
               profit after cost > 0 with t > 2. The window sits inside file 33's 2020-26 half. Indicative.
    C2         file 16's best signal, short the 09:15 fifteen-minute bar, every day, three ways: (a) BUY the put at
               the 09:16 close, sell at the 09:30 close; (b) SELL the call at the first print, buy back at the 09:30
               close; (c) SELL the call at the 09:16 close, buy back at the 09:30 close. File 16's own bar ended at
               09:30:00, the 09:29 close; that version is reported in a sentence. (b) needs a fill at the first
               print, row 49's unanswered question.
               GATE (row 16): the average trade makes money after cost (its registry line: mean gross above the round
               trip); the t-stat is shown beside it. File 16 chose this signal on its pre-2024 TRAIN, so the window is
               out of sample. Indicative.
    C3         file 46's chart-matching signal: its own build(), neighbour_order() and trade_rs() run unchanged. At
               10:15 the 25 most similar EARLIER days (25 was file 46's TRAIN choice) on file 46's features,
               standardised on its 2015-2019 TRAIN; a trade only where file 46 would have traded (forecast larger
               than that day's futures round trip). Expressed by BUYING the call (forecast up) or the put (down) at
               the 10:16 close and selling at the 15:15 close. History: data/NIFTY 50_minute.csv to 2026-05-14, then
               the workbook's index, because that file stops part-way through 2026-05-15.
               GATE (row 46): mean profit after cost > 0 with t > 2, AND the most similar days beat 25 RANDOM earlier
               days by more than 2 luck-wobbles (file 46's control, re-run on the option trade: --reps 200,
               --seed 7). Indicative.
    D          one hour of the same directional exposure: one NIFTY futures lot against at-the-money options of the
               same delta (two lots, since by parity the average call and put delta is 0.5), on ordinary days and on
               expiry day, for one hour and for 10:16 to 15:15. Futures: costs.futures_round_trip at the window's
               average index at 10:16. Options: The discount broker charges, plus the spread, plus the time cost from A (the
               average option, index move taken out).
    cost       the discount broker, from costs.py. A SOLD leg: costs.option_round_trip(sale, purchase), as the function is
               written. A BOUGHT leg: costs.option_round_trip(sale at exit, purchase at entry), the same function with
               the sale first, so the 0.15% STT falls on the closing sale and stamp duty on the opening purchase,
               which is exactly a buyer's bill. PLUS an ASSUMED half-spread of Rs 0.50 per unit per leg per side, Rs 75
               a lot for one leg in and out. Futures: costs.futures_round_trip, no spread added. All results are
               after cost; the time cost in A is a change in the option's value, not a trade.

KNOWN LIMITS, stated up front
    The workbook holds one strike a day, the 09:15 at-the-money one, so any later entry trades an option that has
    drifted in or out of the money, with a different delta; that is right for "what this contract did" and wrong for
    "buy the at-the-money option at 13:00". A one-minute close is a last trade, not a fill; the workbook holds no
    bid-ask, so the Rs 0.50 is an assumption. One year, 240 days and 53 expiry days: every re-score is indicative.
    The delta is estimated, and a static delta at entry leaves the gamma in the residual by design.

Run:
  .venv/bin/python 52_option_economics.py
  .venv/bin/python 52_option_economics.py --save
  flags: --reps 200, --seed 7 (file 46's random-days control)

THE SPREAD: each leg pays costs.option_half_spread(minute, days to expiry) at its entry bar and at its exit bar, row 62's
measured medians (results/62_real_spread.md); the first print is the 09:15 minute, where costs.py keeps Rs 0.50.
"""
import argparse
import hashlib
import importlib.util
import re
import textwrap
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

import costs
from mclib import DATA, LOT, ROOT, Report, of, rs

WRAP = 140
SLOTS = 375                                   # 09:15 .. 15:29; slot 0 = the 09:15 bar
FIRST_MIN = 9 * 60 + 15
S0916, S0920, S0929, S0930, S1016, S1300, S1515 = 1, 5, 14, 15, 61, 225, 360
ENTRY_FIRST, ENTRY_LAST = 1, 330              # buys at the 09:16 .. 14:45 closes
HOLDS = (5, 15, 30, 60, 120)
DELTA_WIN, DELTA_MIN = 30, 10
TOD = (("09:16 to 09:59", 1, 44), ("10:00 to 11:29", 45, 134), ("11:30 to 12:59", 135, 224),
       ("13:00 to 14:15", 225, 300))
# THE SPREAD: each leg pays costs.option_half_spread at its entry minute and at its exit minute, by days to expiry (0, 1,
# 2 or more), row 62's measured medians: HS[slot, bucket], slot 0 = the 09:15 bar (its open is the unquoted first minute)
HS = np.array([[costs.option_half_spread(f"{(FIRST_MIN + s) // 60:02d}:{(FIRST_MIN + s) % 60:02d}", b) for b in (0, 1, 2)]
               for s in range(SLOTS)])


def leg_sp(e_slot, x_slot, b):
    """Rupees of spread, one leg, one lot, in and out: the half-spread at the entry bar and at the exit bar."""
    return LOT * (HS[np.asarray(e_slot), np.asarray(b)] + HS[np.asarray(x_slot), np.asarray(b)])
K46 = 25                                      # file 46's TRAIN choice
CSV_STOP = pd.Timestamp("2026-05-15")         # data/NIFTY 50_minute.csv stops part-way through this day
XLSX = DATA / "options" / "nifty_1y_1min.xlsx"
HOLD_NAME = {5: "5 minutes", 15: "15 minutes", 30: "30 minutes", 60: "one hour", 120: "two hours",
             None: "to the 15:15 close"}


def say(rep, text):
    lines = textwrap.wrap(text, WRAP)
    if len(lines) > 4:
        print(f"[style] paragraph of {len(lines)} lines: {text[:60]}...")
    rep.text("\n".join(lines))


def table(rep, df):
    """Cells exactly as formatted (tabulate is told not to re-read numbers, so the + signs stay)."""
    rep.parts.append(df.to_markdown(index=True, disable_numparse=True) + "\n")
    print(df.to_string())


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def row52_text():
    doc = __doc__
    return " ".join(doc[doc.index("| 52 |"):doc.index("THE MEASUREMENTS")].split())


def check_row52():
    live = next((ln for ln in (ROOT / "research" / "roadmap.md").read_text().splitlines() if ln.startswith("| 52 |")), "")
    cells = lambda x: [" ".join(c.split()) for c in re.split(r"(?<!\\)\|", x)[1:8]]   # registered cells only
    same = cells(live) == cells(row52_text())
    print("[row 52] the header's copy matches research/roadmap.md" if same
          else "[row 52] WARNING: the header's copy of row 52 differs from research/roadmap.md")
    return same


def slot_of(t: str) -> int:
    return int(t[:2]) * 60 + int(t[3:5]) - FIRST_MIN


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


def mean(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(x.mean()) if len(x) else float("nan")


def c0(x):
    return f"{x:,.0f}" if np.isfinite(x) else "n/a"


# ----------------------------------------------------------------------------- data
def build_grid(opt, spot, d):
    """Days x 375 one-minute arrays: the day's strike (call and put) and the index, open/high/low/close."""
    dates = [x.strftime("%Y-%m-%d") for x in d.index]
    sel = pd.DataFrame({"Date": dates, "Strike": d["strike"].astype(int).to_numpy()})
    o = opt.merge(sel, on=["Date", "Strike"], how="inner")
    o = o.assign(slot=o["Time"].map(slot_of))
    s = spot[spot["Date"].isin(dates)]
    s = s.assign(slot=s["Time"].map(slot_of))
    g, holes = {}, {}
    for tag, frame in (("CE", o[o["Type"] == "CE"]), ("PE", o[o["Type"] == "PE"]), ("S", s)):
        arr = {c: frame.pivot_table(index="Date", columns="slot", values=c, aggfunc="first")
               .reindex(index=dates, columns=range(SLOTS)).to_numpy(float) for c in ("Open", "High", "Low", "Close")}
        holes[tag] = int(np.isnan(arr["Close"]).sum())
        C = pd.DataFrame(arr["Close"]).ffill(axis=1).to_numpy()
        g[tag] = {"o": np.where(np.isnan(arr["Open"]), C, arr["Open"]),
                  "h": np.where(np.isnan(arr["High"]), C, arr["High"]),
                  "l": np.where(np.isnan(arr["Low"]), C, arr["Low"]), "c": C}
    return g, holes


# ----------------------------------------------------------------------------- delta from the real prices
def rolling_slope(y, x):
    """Slope of y's one-minute change on x's one-minute change over the DELTA_WIN changes up to and including each slot
    (a slot's own change is known at its close, so nothing later is used); NaN where fewer than DELTA_MIN exist."""
    dy, dx = np.diff(y, axis=1), np.diff(x, axis=1)
    z = np.zeros((len(y), 1))
    cx, cy = np.hstack([z, np.cumsum(dx, 1)]), np.hstack([z, np.cumsum(dy, 1)])
    cxx, cxy = np.hstack([z, np.cumsum(dx * dx, 1)]), np.hstack([z, np.cumsum(dx * dy, 1)])
    out = np.full(y.shape, np.nan)
    for t in range(DELTA_MIN, y.shape[1]):
        a = max(0, t - DELTA_WIN)
        m = t - a
        sx, sy = cx[:, t] - cx[:, a], cy[:, t] - cy[:, a]
        var = (cxx[:, t] - cxx[:, a]) - sx * sx / m
        cov = (cxy[:, t] - cxy[:, a]) - sx * sy / m
        out[:, t] = np.where(var > 1e-9, cov / np.where(var > 1e-9, var, 1.0), np.nan)
    return out


def deltas(CEc, PEc, Sc):
    raw_c, raw_p = rolling_slope(CEc, Sc), rolling_slope(PEc, Sc)
    gap = raw_c - raw_p
    clipped = float(np.mean((gap[:, DELTA_MIN:ENTRY_LAST + 1] < 0.5) | (gap[:, DELTA_MIN:ENTRY_LAST + 1] > 1.5)))
    scale = np.clip(gap, 0.5, 1.5)
    dc, dp = raw_c / scale, raw_p / scale
    for arr, v in ((dc, 0.5), (dp, -0.5), (raw_c, 0.5), (raw_p, -0.5)):
        arr[:, :DELTA_MIN] = v
        arr[np.isnan(arr)] = v                   # a window with no index movement: the at-the-money value
    return {"c": dc, "p": dp, "c_raw": raw_c, "p_raw": raw_p, "gap": gap, "clipped": clipped}


ENTRIES = np.arange(ENTRY_FIRST, ENTRY_LAST + 1)


def hold_pairs(h):
    """Entry and exit slots for a hold of h minutes with the exit at or before 15:15, or to the 15:15 close (None)."""
    if h is None:
        return ENTRIES, np.full(len(ENTRIES), S1515)
    e = ENTRIES[ENTRIES + h <= S1515]
    return e, e + h


# ----------------------------------------------------------------------------- one leg, one lot, after cost
def long_leg(entry, exit_, sp):
    """Rs per lot for a BOUGHT option: STT on the closing sale, stamp on the opening purchase, plus sp, the measured
    spread in and out (leg_sp)."""
    ent, ex = np.asarray(entry, float) * LOT, np.asarray(exit_, float) * LOT
    return ex - ent - costs.option_round_trip(ex, ent, legs=1) - sp


def short_leg(entry, exit_, sp):
    ent, ex = np.asarray(entry, float) * LOT, np.asarray(exit_, float) * LOT
    return ent - ex - costs.option_round_trip(ent, ex, legs=1) - sp


def buyer_bill(entry, exit_):
    ent, ex = np.asarray(entry, float) * LOT, np.asarray(exit_, float) * LOT
    return costs.option_round_trip(ex, ent, legs=1)


# ----------------------------------------------------------------------------- C1: file 33 on real prices
def c1_first_candle(f33, g, days, strike, bkt):
    S = g["S"]
    n_slot = f33.NSLOT
    b = f33.Bars(days, S["o"][:, :n_slot], S["h"][:, :n_slot], S["l"][:, :n_slot], S["c"][:, :n_slot],
                 np.ones(len(days)), {})       # VIX is only a formula input in file 33; any non-missing value
    sig = f33.signals(b)
    rows = np.where(sig["trade"])[0]
    e, direction, mid = sig["entry_slot"][rows], sig["direction"][rows], sig["mid"][rows]
    is_call = direction > 0
    n = len(rows)
    ar = np.arange(n)
    oc = np.where(is_call[:, None], g["CE"]["c"][rows], g["PE"]["c"][rows])
    oh = np.where(is_call[:, None], g["CE"]["h"][rows], g["PE"]["h"][rows])
    prem_e = oc[ar, e]
    path = e[:, None] + np.arange(1, f33.HOLD + 1)[None, :]
    rr = ar[:, None]
    Lp, Hp = b.L[rows][rr, path], b.H[rows][rr, path]
    stop_hit = np.where(is_call[:, None], Lp <= mid[:, None], Hp >= mid[:, None])
    S_e = b.C[rows, e]
    out = {}
    for tag, touch in (("close", oc[rr, path]), ("high", oh[rr, path])):
        tgt_hit = touch >= prem_e[:, None] * (1 + f33.TARGET / 100)
        first_stop = np.where(stop_hit.any(1), stop_hit.argmax(1), f33.HOLD)
        first_tgt = np.where(tgt_hit.any(1), tgt_hit.argmax(1), f33.HOLD)
        outcome = np.where(first_stop <= first_tgt, np.where(first_stop < f33.HOLD, "stop", "time"), "target")
        exit_i = np.where(outcome == "stop", first_stop, np.where(outcome == "target", first_tgt, f33.HOLD - 1))
        exit_prem = np.where(outcome == "target", prem_e * (1 + f33.TARGET / 100), oc[ar, e + 1 + exit_i])
        sp = leg_sp(e, e + 1 + exit_i, bkt[rows])
        net_rs = long_leg(prem_e, exit_prem, sp)
        cost_rs = buyer_bill(prem_e, exit_prem) + sp
        t = pd.DataFrame({"day": days[rows], "side": np.where(is_call, "call", "put"), "entry_slot": e,
                          "exit_slot": e + 1 + exit_i, "minutes": 1 + exit_i, "outcome": outcome,
                          "prem_entry": prem_e, "prem_exit": exit_prem, "spot_entry": S_e,
                          "prem_entry_pct": prem_e / S_e * 100, "stop_dist_pct": np.abs(S_e - mid) / S_e * 100,
                          "gross": (exit_prem / prem_e - 1) * 100, "net": net_rs / (prem_e * LOT) * 100,
                          "cost_pct": cost_rs / (prem_e * LOT) * 100, "net_rs": net_rs,
                          "gross_idx": (exit_prem - prem_e) / S_e * 100, "net_idx": net_rs / (S_e * LOT) * 100,
                          "strike": strike[rows], "k33": np.round(S_e / 50) * 50})
        out[tag] = t
    reasons = pd.Series(sig["reason"]).value_counts()
    return out, reasons


def c1_stats(f33, t):
    if len(t) == 0:
        return {"n": 0}
    s = f33.stats(t, float(t["cost_pct"].mean()))
    s["rs_mean"], s["rs_t"] = float(t["net_rs"].mean()), tstat(t["net_rs"])
    s["gate"] = bool(s["win_rate"] > s["break_even"] and s["mean_net"] > 0 and s["t"] > 2)
    return s


# ----------------------------------------------------------------------------- C3: file 46 on real prices
def combined_minutes(spot):
    csv = pd.read_csv(DATA / "NIFTY 50_minute.csv", parse_dates=["date"])
    ts = pd.to_datetime(spot["Date"] + " " + spot["Time"])
    wb = pd.DataFrame({"date": ts, "open": spot["Open"].to_numpy(), "high": spot["High"].to_numpy(),
                       "low": spot["Low"].to_numpy(), "close": spot["Close"].to_numpy(), "volume": 0})
    both = wb.merge(csv, on="date", suffixes=("_wb", "_csv"))
    diff = (both["close_wb"] - both["close_csv"]).abs()
    agree = {"minutes": len(both), "days": both["date"].dt.normalize().nunique(), "same": float((diff < 0.005).mean()),
             "max": float(diff.max()), "within1": float((diff <= 1.0).mean())}
    comb = pd.concat([csv[csv["date"] < CSV_STOP], wb[wb["date"] >= CSV_STOP]], ignore_index=True)
    return comb.sort_values("date").reset_index(drop=True), agree


def c3_chart_match(f46, spot, days, g, reps, seed, bkt):
    comb, agree = combined_minutes(spot)
    real_read = pd.read_csv

    def fake(path, *a, **k):
        if Path(str(path)).name == "NIFTY 50_minute.csv":
            return comb.copy()
        return real_read(path, *a, **k)

    with mock.patch.object(pd, "read_csv", fake):
        days46, lab, feats, info = f46.build(None)
    F = f46_main = feats["main"]
    num = F["num"]
    train = days46 <= pd.Timestamp(f46.TRAIN_END)
    mu, sd = num[train].mean(0), num[train].std(0, ddof=1)
    Z = (num - mu) / sd
    labels_all = sorted(pd.unique(lab))
    onehot = (lab[:, None] == np.array(labels_all)[None, :]).astype(float)
    order = f46.neighbour_order(Z, onehot, lab, False)
    pos = {dd: i for i, dd in enumerate(days46)}
    jj = np.array([j for j, dd in enumerate(days) if dd in pos])
    gi = np.array([pos[days[j]] for j in jj])
    tgt = F["target"]
    fc = tgt[order[gi, :K46]].mean(1)
    fut_pnl, cost_pct = f46.trade_rs(fc, f46_main["entry"][gi], f46_main["exit"][gi])
    go = np.isfinite(fut_pnl)
    CEc, PEc = g["CE"]["c"], g["PE"]["c"]
    sp_day = leg_sp(np.full(len(jj), S1016), np.full(len(jj), S1515), bkt[jj])
    call_pnl = long_leg(CEc[jj, S1016], CEc[jj, S1515], sp_day)
    put_pnl = long_leg(PEc[jj, S1016], PEc[jj, S1515], sp_day)
    opt_pnl = np.where(fc > 0, call_pnl, put_pnl)
    rng = np.random.default_rng(seed)
    n = len(days46)
    earlier = np.arange(n)[None, :] < gi[:, None]
    ctrl, ctrl_n = [], []
    for _ in range(reps):
        key = rng.random((len(gi), n))
        key[~earlier] = np.inf
        pick = np.argpartition(key, K46 - 1, axis=1)[:, :K46]
        f_r = tgt[pick].mean(1)
        go_r = np.abs(f_r) > cost_pct
        p_r = np.where(f_r > 0, call_pnl, put_pnl)
        ctrl.append(p_r[go_r].mean() if go_r.any() else np.nan)
        ctrl_n.append(int(go_r.sum()))
    ctrl = np.array(ctrl, float)
    real = opt_pnl[go]
    c_ok = ctrl[np.isfinite(ctrl)]
    wob = float(c_ok.std(ddof=1))
    res = {"n_window": len(days), "n_matched": len(jj), "trades": int(go.sum()), "mean": mean(real), "t": tstat(real),
           "wins": int((real > 0).sum()), "calls": int((go & (fc > 0)).sum()), "puts": int((go & (fc < 0)).sum()),
           "ctrl_avg": float(c_ok.mean()), "ctrl_wob": wob, "z": (mean(real) - float(c_ok.mean())) / wob,
           "rank": int((c_ok < mean(real)).sum()), "reps": len(c_ok), "ctrl_trades": float(np.mean(ctrl_n)),
           "fut_mean": mean(fut_pnl[go]), "fut_t": tstat(fut_pnl[go]), "fut_wins": int((fut_pnl[go] > 0).sum()),
           "agree": agree, "real_series": real, "cost_pct": float(np.mean(cost_pct)), "first": days46[0].date(), "last": days46[-1].date(),
           "jj_go": jj[go], "jj": jj}
    res["gate"] = bool(res["mean"] > 0 and res["t"] > 2 and res["z"] > 2)
    return res


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()

    same52 = check_row52()
    f43, f33, f46 = load("f43", "43_real_straddle.py"), load("f33", "33_first_candle.py"), load("f46", "46_chart_match.py")
    opt, spot = f43.load_workbook()
    d, dropped, extra = f43.build_days(opt, spot)
    days = pd.DatetimeIndex(d.index)
    g, holes = build_grid(opt, spot, d)
    N = len(d)
    tdte = d["tdte"].to_numpy()
    exp, ordy = tdte == 0, tdte > 0
    bkt = np.minimum(tdte, 2).astype(int)              # days-to-expiry bucket for the measured half-spread
    n_exp, n_ord = int(exp.sum()), int(ordy.sum())
    K = d["strike"].to_numpy(float)
    CEo, CEc, PEo, PEc = g["CE"]["o"], g["CE"]["c"], g["PE"]["o"], g["PE"]["c"]
    So, Sc = g["S"]["o"], g["S"]["c"]
    V = (CEc + PEc) * LOT
    dl = deltas(CEc, PEc, Sc)
    off = {s: float(np.median(np.abs(Sc[:, s] - K))) for s in (S1016, S1300, S1515)}
    limit = (f"every price is at the day's 09:15 strike, which later in the day sits in or out of the money (a median "
             f"{off[S1300]:.0f} points from the index by 13:00)")

    # ------------------------------------------------------------------ A: the straddle
    per_day = {}
    for h in HOLDS + (None,):
        e, x = hold_pairs(h)
        per_day[h] = np.nanmean(V[:, x] - V[:, e], axis=1)
    bucket = np.minimum(tdte, 4)
    e60, x60 = hold_pairs(60)
    ch60 = V[:, x60] - V[:, e60]
    tod = {}
    for name, lo, hi in TOD:
        m = (e60 >= lo) & (e60 <= hi)
        tod[name] = ch60[:, m].mean(1)

    # one option alone, index move taken out (delta fixed at entry)
    def resid(e, x, kc="c", kp="p"):
        dS = Sc[:, x] - Sc[:, e]
        rc = LOT * ((CEc[:, x] - CEc[:, e]) - dl[kc][:, e] * dS)
        rp = LOT * ((PEc[:, x] - PEc[:, e]) - dl[kp][:, e] * dS)
        return rc.mean(1), rp.mean(1)
    rc60, rp60 = resid(e60, x60)
    ra60 = (rc60 + rp60) / 2
    rc60u, rp60u = resid(e60, x60, "c_raw", "p_raw")
    ra60u = (rc60u + rp60u) / 2
    e1, x1 = np.array([S1016]), np.array([S1515])
    rc1, rp1 = resid(e1, x1)
    ra1 = (rc1 + rp1) / 2
    st1 = (V[:, S1515] - V[:, S1016])
    gap60 = per_day[60] - (rc60 + rp60)          # the straddle's leftover direction: (call delta + put delta) x move
    cost_h = {"ord": -mean(ra60[ordy]), "exp": -mean(ra60[exp])}
    cost_day = {"ord": -mean(ra1[ordy]), "exp": -mean(ra1[exp])}
    bill60 = (buyer_bill(CEc[:, e60], CEc[:, x60]) + buyer_bill(PEc[:, e60], PEc[:, x60])).mean(1) / 2
    bill1 = (buyer_bill(CEc[:, S1016], CEc[:, S1515]) + buyer_bill(PEc[:, S1016], PEc[:, S1515])) / 2
    sp60 = leg_sp(e60[None, :], x60[None, :], bkt[:, None]).mean(1)    # a day's one-hour holds, one leg, in and out
    sp1 = leg_sp(np.full(N, S1016), np.full(N, S1515), bkt)           # 10:16 to 15:15, one leg
    allin_h = {k: cost_h[k] + mean(bill60[m]) + mean(sp60[m]) for k, m in (("ord", ordy), ("exp", exp))}
    dmean = {"c": float(np.mean(dl["c"][:, S1016:S1300])), "p": float(np.mean(dl["p"][:, S1016:S1300])),
             "c_raw": float(np.mean(dl["c_raw"][:, S1016:S1300])), "p_raw": float(np.mean(dl["p_raw"][:, S1016:S1300]))}
    print(f"[check] file 43 tie-out: straddle bought 10:16, sold 15:15: all {N} days Rs {mean(st1):+,.0f} a lot "
          f"(file 43 seller +377 after about 43 of charges), non-expiry Rs {mean(st1[ordy]):+,.0f} (file 43: +59 + charges)")
    print(f"[check] delta: raw call {dmean['c_raw']:.3f}, raw put {dmean['p_raw']:.3f}, parity-scaled {dmean['c']:.3f} / "
          f"{dmean['p']:.3f}; share of entry minutes clipped {dl['clipped'] * 100:.1f}%")

    # ------------------------------------------------------------------ B: the first print
    first = (CEo[:, 0] + PEo[:, 0]) * LOT
    brows, bsum = [], {}
    for grp, m in (("ordinary days", ordy), ("expiry days", exp)):
        for slot, lab in ((0, "09:15 close, one minute later"), (S0916, "09:16 close"), (S0920, "09:20 close"),
                          (S0930, "09:30 close")):
            fall = first[m] - V[m, slot]
            pct = fall.mean() / first[m].mean() * 100
            bsum[(grp, slot)] = {"fall": fall.mean(), "pct": pct, "fell": int((fall > 0).sum()), "n": int(m.sum()),
                                 "t": tstat(fall)}
            brows.append({"days, compared with": f"{grp}, {lab}", "days": int(m.sum()),
                          "straddle at the first print, Rs a lot": c0(first[m].mean()),
                          "fall, Rs a lot": rs(fall.mean()), "fall, % of the first print": f"{pct:+.1f}",
                          "days it fell": of((fall > 0).sum(), m.sum()), "t-stat of the fall": f"{tstat(fall):+.2f}"})

    # ------------------------------------------------------------------ C1, C2, C3
    c1, reasons = c1_first_candle(f33, g, days, K, bkt)
    t1 = c1["close"]
    dte_of = pd.Series(tdte, index=days)
    t1_exp = t1["day"].map(dte_of).to_numpy() == 0
    s1 = {"all": c1_stats(f33, t1), "exp": c1_stats(f33, t1[t1_exp]), "ord": c1_stats(f33, t1[~t1_exp]),
          "high": c1_stats(f33, c1["high"]), "exact": c1_stats(f33, t1[t1["k33"] == t1["strike"]])}
    k_off = int((t1["k33"] != t1["strike"]).sum())
    # file 33's own formula on the same days at its own cost (2 days to expiry, same-day VIX, 0.39% of premium),
    # against the real prices charged that same 0.39%: the pricing difference alone, cost held equal
    S = g["S"]
    bv = f33.Bars(days, S["o"][:, :f33.NSLOT], S["h"][:, :f33.NSLOT], S["l"][:, :f33.NSLOT], S["c"][:, :f33.NSLOT],
                  f33.load_vix().reindex(days).to_numpy(float), {})
    tf = f33.run_rule(bv, 2.0, costs.OPTION_RT_PCT_OF_PREMIUM, f33.signals(bv))
    f33cmp = {"n": len(tf), "formula": float(tf["net"].mean()),
              "real": float((t1["gross"] - costs.OPTION_RT_PCT_OF_PREMIUM).mean()),
              "stop_real": float(t1.loc[t1["outcome"] == "stop", "gross"].mean()),
              "stop_formula": float(tf.loc[tf["outcome"] == "stop", "gross"].mean())}

    one = np.ones(N, int)
    sp16_30, sp15_30 = leg_sp(S0916 * one, S0930 * one, bkt), leg_sp(0 * one, S0930 * one, bkt)
    sp16_29, sp15_29 = leg_sp(S0916 * one, S0929 * one, bkt), leg_sp(0 * one, S0929 * one, bkt)
    c2 = {"a": long_leg(PEc[:, S0916], PEc[:, S0930], sp16_30), "b": short_leg(CEo[:, 0], CEc[:, S0930], sp15_30),
          "c": short_leg(CEc[:, S0916], CEc[:, S0930], sp16_30)}
    c2_29 = {"a": long_leg(PEc[:, S0916], PEc[:, S0929], sp16_29), "b": short_leg(CEo[:, 0], CEc[:, S0929], sp15_29),
             "c": short_leg(CEc[:, S0916], CEc[:, S0929], sp16_29)}
    fut16 = (So[:, 0] - Sc[:, S0929]) * LOT - costs.futures_round_trip(So[:, 0] * LOT)
    c2_name = {"a": "(a) BUY the put at the 09:16 close, sell at the 09:30 close",
               "b": "(b) SELL the call at the first print, buy back at the 09:30 close",
               "c": "(c) SELL the call at the 09:16 close, buy back at the 09:30 close"}

    c3 = c3_chart_match(f46, spot, days, g, a.reps, a.seed, bkt)
    unscored = [days[j].date() for j in range(N) if j not in set(c3["jj"].tolist())]
    print(f"[check] C3: {c3['n_matched']} of {N} window days scored by file 46's code; not scored: {unscored}")

    # ------------------------------------------------------------------ D: futures against options
    notional = float(np.mean(Sc[:, S1016])) * LOT
    fut_rt = costs.futures_round_trip(notional)
    drows = []

    def drow(label, lots, charges, spread, time_):
        tot = charges + spread + time_
        return {"hold, instrument, day": label, "lots for one futures lot's exposure": lots,
                "charges at the discount broker, Rs": c0(charges), "measured spread, Rs": c0(spread),
                "time, after the gamma, Rs": c0(time_), "total cost, Rs": c0(tot),
                "share of the futures cost": f"{tot / fut_rt:.2f}"}, tot
    D, DPART = {}, {}
    for hold, bill, tcost, spd in (("one hour", bill60, cost_h, sp60), ("10:16 to 15:15", bill1, cost_day, sp1)):
        r, D[(hold, "fut")] = drow(f"{hold}: NIFTY futures", "1", fut_rt, 0.0, 0.0)
        drows.append(r)
        for k, m, lab in (("ord", ordy, "ordinary day"), ("exp", exp, "expiry day")):
            r, D[(hold, k)] = drow(f"{hold}: at-the-money options, {lab}", "2", 2 * mean(bill[m]), 2 * mean(spd[m]),
                                   2 * tcost[k])
            DPART[(hold, k)] = {"charges": 2 * mean(bill[m]), "spread": 2 * mean(spd[m]), "time": 2 * tcost[k]}
            drows.append(r)
    day_avg = (n_ord * D[("10:16 to 15:15", "ord")] + n_exp * D[("10:16 to 15:15", "exp")]) / N

    # ------------------------------------------------------------------ verdict numbers
    buyer = {"C1": (s1["all"]["rs_mean"], s1["all"]["t"]), "C2a": (mean(c2["a"]), tstat(c2["a"])),
             "C3": (c3["mean"], c3["t"])}
    any_money = any(v[0] > 0 for v in buyer.values())
    g16 = {k: bool(mean(v) > 0) for k, v in c2.items()}
    wob1 = {"ord": wobble(ra1[ordy]), "exp": wobble(ra1[exp])}

    def ml(x):
        return f"made Rs {x:,.0f}" if x >= 0 else f"lost Rs {-x:,.0f}"

    # ================================================================== report
    rep = Report("52_option_economics", "Step 52 - what an at-the-money NIFTY option really costs a buyer, on real prices",
                 a.save)
    line1 = (f"What does it really cost to buy an at-the-money NIFTY option for an hour, after the gamma pays some of it "
             f"back? About Rs {cost_h['ord']:,.0f} a lot on an ordinary day and Rs {cost_h['exp']:,.0f} on expiry day, or "
             f"Rs {allin_h['ord']:,.0f} and Rs {allin_h['exp']:,.0f} once the discount broker's charges and the bid-ask spread row 62 "
             f"measured are paid each way.")
    line2 = (f"Does any of the three re-scored buyer tests now make money on real prices? {'YES' if any_money else 'NO'}. "
             f"After cost, file 33's first candle {ml(buyer['C1'][0])} a trade (t {buyer['C1'][1]:.2f}), file 16's bought "
             f"put {ml(buyer['C2a'][0])} (t {buyer['C2a'][1]:.2f}) and file 46's matched days {ml(buyer['C3'][0])} "
             f"(t {buyer['C3'][1]:.2f}), all indicative on one year.")
    rep.headline = "\n".join(textwrap.wrap(line1, WRAP)) + "\n\n" + "\n".join(textwrap.wrap(line2, WRAP))
    print("\n" + rep.headline)

    b15o, b15e = bsum[("ordinary days", 0)], bsum[("expiry days", 0)]
    best_t = max(buyer.values(), key=lambda v: v[1])[1]
    say(rep, "What was measured. An at-the-money option has the strike nearest the index; its delta, the rupees it moves per "
             "rupee of index move, is about 0.5. Its theta is what it loses each minute the index stands still, its gamma what "
             "it wins back when the index moves far either way. A straddle, a call and a put at one strike, has almost no "
             "delta, so its change while held is theta net of gamma, taken here by days to expiry (trading days left before "
             "the weekly expiry; 0 is expiry day, every other day is ordinary).")
    say(rep, f"What happened. On {N} days of real one-minute prices the average at-the-money option held an hour lost "
             f"Rs {cost_h['ord']:,.0f} a lot on an ordinary day and Rs {cost_h['exp']:,.0f} on expiry day, index move taken "
             f"out. The dearest minute is the first: the straddle at the first print, the day's first trade at 09:15, stood "
             f"{b15o['pct']:.1f}% above its price a minute later on ordinary days and {b15e['pct']:.1f}% on expiry days. No "
             f"buyer test clears its gate; the best t-stat (the average over its luck-wobble; above 2 is rarely luck) is "
             f"{best_t:.2f}.")
    say(rep, f"Two corrections. An at-the-money option held 10:16 to 15:15 was said to lose about Rs 1,300 a lot to decay; "
             f"on real prices it lost Rs {cost_day['ord']:,.0f} on an ordinary day (Rs {-mean(st1[ordy]) / 2:,.0f} by the straddle, "
             f"wobble Rs {wob1['ord']:,.0f}) and "
             f"Rs {cost_day['exp']:,.0f} on expiry day, as the buyer's gamma paid most of it back. Direction ideas were "
             f"graded at the futures round trip, Rs {fut_rt:,.0f} a lot, yet two option lots with the same exposure cost "
             f"Rs {D[('one hour', 'ord')]:,.0f} for an hour on an ordinary day and Rs {D[('one hour', 'exp')]:,.0f} on "
             f"expiry day, all costs included.")

    # ------------------------------------------------------------------ the rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    doc = __doc__
    rep.text("```\n" + doc[doc.index("ROADMAP ROW 52"):doc.index("Run:")].rstrip() + "\n```")
    if not same52:
        say(rep, "Note: the row printed above no longer matches the live line in research/roadmap.md.")

    # ------------------------------------------------------------------ the data
    rep.h("The data", 2)
    sha = hashlib.sha256(XLSX.read_bytes()).hexdigest()[:16]
    why = {"a leg or the index is missing at 10:16 or 15:15": "the put is missing",
           "no 09:15 index bar (Muhurat evening session)": "the Muhurat evening session"}
    say(rep, f"Source: data/options/nifty_1y_1min.xlsx, {XLSX.stat().st_size:,} bytes, sha256 {sha}..., file 43's workbook "
             f"of real one-minute option and index bars. {N} days are used, file 43's own: {n_exp} expiry days and {n_ord} "
             f"ordinary days; dropped are " + " and ".join(f"{x} ({why.get(y, y)})" for x, y in dropped) + ".")
    say(rep, f"No option or index minute is missing on those days ({holes['CE'] + holes['PE']} option and {holes['S']} "
             f"index gaps). The strike is fixed at 09:15; the index sat a median {off[S1016]:.0f} points from it at 10:16, "
             f"{off[S1300]:.0f} at 13:00 and {off[S1515]:.0f} at 15:15.")
    ag = c3["agree"]
    say(rep, f"The workbook's index and data/NIFTY 50_minute.csv agree to the paisa on {ag['same'] * 100:.1f}% of "
             f"{ag['minutes']:,} shared minute closes over {ag['days']} days and within a point on {ag['within1'] * 100:.1f}% "
             f"(largest gap {ag['max']:.2f} points). Sections A to C2 use the workbook's index, the feed its options came with; C3 "
             f"uses file 46's own history, that csv, to 2026-05-14 and the workbook's index after.")

    # ------------------------------------------------------------------ A
    rep.h("A. The buyer's net cost of time", 2)
    say(rep, f"One row is the days that sat a given number of trading days before their weekly expiry; each cell is the "
             f"average change in value of a long straddle (one lot of calls plus one of puts) bought at every minute from "
             f"09:16 to 14:45 and held that long, in rupees; {limit}.")
    arows = []
    for name, m in [(f43.bucket(b), bucket == b) for b in range(5)] + [("every ordinary day together", ordy)]:
        row = {"days to expiry": name, "days": int(m.sum())}
        for h in HOLDS + (None,):
            row[HOLD_NAME[h]] = rs(mean(per_day[h][m]))
        row["one hour, luck-wobble"] = c0(wobble(per_day[60][m]))
        arows.append(row)
    table(rep, pd.DataFrame(arows).set_index("days to expiry"))
    say(rep, f"What this table says: held an hour, the straddle lost Rs {-mean(per_day[60][ordy]):,.0f} a lot on an "
             f"ordinary day and Rs {-mean(per_day[60][exp]):,.0f} on expiry day, with luck-wobbles (how far an average would "
             f"move if the year re-ran with other luck) of Rs {wobble(per_day[60][ordy]):,.0f} and "
             f"Rs {wobble(per_day[60][exp]):,.0f}.")
    say(rep, f"The last hold column mixes holds of half an hour to six hours; its luck-wobble is Rs "
             f"{wobble(per_day[None][ordy]):,.0f} on ordinary days and Rs {wobble(per_day[None][exp]):,.0f} on expiry days, "
             f"so its sign on ordinary days means nothing.")

    say(rep, f"One row is the time of day the straddle was bought; each cell is its average change in value over the next "
             f"hour, in rupees a lot, on ordinary days and on expiry days; {limit}.")
    trows = []
    for name, _, _ in TOD:
        x = tod[name]
        trows.append({"bought at": name, "ordinary days, Rs a lot": rs(mean(x[ordy])),
                      "ordinary days, luck-wobble": c0(wobble(x[ordy])), "expiry days, Rs a lot": rs(mean(x[exp])),
                      "expiry days, luck-wobble": c0(wobble(x[exp]))})
    table(rep, pd.DataFrame(trows).set_index("bought at"))
    worst = min(TOD, key=lambda z: mean(tod[z[0]][exp]))[0]
    ord_vals = [mean(tod[z[0]][ordy]) for z in TOD]
    within = all(abs(mean(tod[z[0]][ordy])) <= 2 * wobble(tod[z[0]][ordy]) for z in TOD)
    say(rep, f"What this table says: on expiry day the hour bought {worst} cost most, Rs {-mean(tod[worst][exp]):,.0f} a lot, "
             f"while on ordinary days the four slots run from Rs {max(ord_vals):+,.0f} to Rs {min(ord_vals):+,.0f}"
             + (", each within two luck-wobbles of zero." if within else "."))

    say(rep, f"One row is one option held alone with the part explained by the index move taken out (its change minus its "
             f"delta at entry times the index change), in rupees a lot; the last row is half the straddle, move left in; "
             f"{limit}.")
    xrows = []
    for lab, h1, h2 in (("call, index move taken out", rc60, rc1), ("put, index move taken out", rp60, rp1),
                        ("the average option (the answer)", ra60, ra1),
                        ("half the straddle, index move left in", per_day[60] / 2, st1 / 2)):
        xrows.append({"one option, one lot": lab, "one hour, ordinary day": rs(mean(h1[ordy])),
                      "one hour, expiry day": rs(mean(h1[exp])), "10:16 to 15:15, ordinary day": rs(mean(h2[ordy])),
                      "10:16 to 15:15, expiry day": rs(mean(h2[exp]))})
    table(rep, pd.DataFrame(xrows).set_index("one option, one lot"))
    say(rep, f"What this table says: the average option costs Rs {cost_h['ord']:,.0f} an hour on an ordinary day (luck-wobble "
             f"Rs {wobble(ra60[ordy]):,.0f}) and Rs {cost_h['exp']:,.0f} on expiry day (Rs {wobble(ra60[exp]):,.0f}); from "
             f"10:16 to 15:15 it cost Rs {cost_day['ord']:,.0f} (Rs {wob1['ord']:,.0f}) and Rs {cost_day['exp']:,.0f} "
             f"(Rs {wob1['exp']:,.0f}), against the Rs 1,300 once assumed.")
    tg = tstat(gap60[exp])
    say(rep, f"Why the straddle row differs on expiry day. By then the 09:15 strike has drifted, so the straddle carries "
             f"direction: Rs {-mean(gap60[exp]):,.0f} of its hour's loss came from the index drifting back toward the morning's "
             f"strike, t {tg:.2f} across the {n_exp} expiry days, "
             + ("not beyond luck; the row with the move taken out is the cleaner price of time." if abs(tg) < 2 else
                "a real pull, which belongs to row 53 rather than to the price of time."))
    say(rep, f"The delta used: raw one-minute slopes averaged {dmean['c_raw']:.2f} for the call and {dmean['p_raw']:.2f} for "
             f"the put from 10:16 to 13:00, so call minus put was {dmean['c_raw'] - dmean['p_raw']:.2f}, short of the 1 parity "
             f"demands; scaled, {dmean['c']:.2f} and {dmean['p']:.2f}. Unscaled, the average option's hour costs "
             f"Rs {-mean(ra60u[ordy]):,.0f} and Rs {-mean(ra60u[exp]):,.0f}, so the scaling moves little.")
    say(rep, f"Tie-out with file 43: the straddle bought at the 10:16 close and sold at the 15:15 close changed by "
             f"Rs {mean(st1):+,.0f} a lot on all {N} days and Rs {mean(st1[ordy]):+,.0f} on the {n_ord} ordinary days; file "
             f"43's seller made Rs +377 and Rs +59 after about Rs 43 of charges, the same trade from the other side.")

    # ------------------------------------------------------------------ B
    rep.h("B. How rich the first print is", 2)
    say(rep, "One row is one kind of day compared at one later minute: the straddle at the first print, how far it had fallen "
             "by that minute's close, in rupees a lot and as a share of the first print, and how often it fell; the strike is "
             "at the money this early, so the workbook's one-strike limit barely bites here.")
    table(rep, pd.DataFrame(brows).set_index("days, compared with"))
    b16o, b16e, b30o, b30e = (bsum[("ordinary days", S0916)], bsum[("expiry days", S0916)],
                              bsum[("ordinary days", S0930)], bsum[("expiry days", S0930)])
    say(rep, f"What this table says: one minute after the first print the straddle was {b15o['pct']:.1f}% cheaper on ordinary "
             f"days (Rs {b15o['fall']:,.0f} a lot, lower on {b15o['fell']} of {b15o['n']}) and {b15e['pct']:.1f}% on expiry "
             f"days (Rs {b15e['fall']:,.0f}, {b15e['fell']} of {b15e['n']}), and by 09:30 {b30o['pct']:.1f}% and "
             f"{b30e['pct']:.1f}%, so nearly all of it goes in the first one or two minutes.")
    say(rep, f"How to read it. File 48 found 14.5% one minute later on 46 expiry days; this is the same effect on more days, "
             f"and it shows ordinary days carry it too. A buyer at the first print pays it; a seller collects it only with a "
             f"fill at that first trade, which no historical file can show and row 49 measures live.")

    # ------------------------------------------------------------------ C
    rep.h("C. The three buyer tests, re-scored on real prices (indicative: one year)", 2)
    say(rep, "Every trade below is one lot of 75 at the day's 09:15 strike, after the discount broker's charges and the bid-ask "
             "half-spread row 62 measured at each trade's own entry and exit minutes: Rs 0.50 a unit in the 09:15 minute, which "
             "no quote covers, Rs 0.125 at 09:16-09:20 and Rs 0.10 later on an ordinary day (less near expiry). Each test is "
             "read against the gate its own file set.")

    rep.h("C1. File 33's first-candle rule", 3)
    sa = s1["all"]
    plain = {"ambiguous, no break by cutoff": "with an unclear first candle and no break of its range by 09:24",
             "invalidated at entry": "with the index already past the 50% level at entry",
             "solid, no pullback": "with a solid candle but no pullback bar", "ambiguous, flat 4-bar": "with a flat first four minutes"}
    rest = ", ".join(f"{v} {plain.get(k, k)}" for k, v in reasons.items() if k != "trade")
    say(rep, f"File 33's own signal code traded on {sa['n']} of {N} days (skipped: {rest}). One row is a group of those "
             f"trades, t on the percent of premium as file 33's gate reads it, indicative; {limit}.")
    crows = []
    for lab, s in (("every trade (the gate)", sa), ("expiry days", s1["exp"]), ("ordinary days", s1["ord"])):
        if s["n"] == 0:
            continue
        crows.append({"trades": lab, "number": s["n"], "trades that made money": of(s["wins"], s["n"]),
                      "win rate needed to break even": f"{s['break_even']:.0f}%" if np.isfinite(s["break_even"]) else "n/a",
                      "profit per trade, % of premium": f"{s['mean_net']:+.2f}", "profit per trade, Rs": rs(s["rs_mean"]),
                      "t-stat": f"{s['t']:+.2f}", "reached the target": of(s["n_target"], s["n"]),
                      "hit the stop": of(s["n_stop"], s["n"]), "ran out the clock": of(s["n_time"], s["n"])})
    table(rep, pd.DataFrame(crows).set_index("trades"))
    say(rep, f"What this table says: on real prices the rule {ml(sa['rs_mean'])} a trade, {sa['mean_net']:+.2f}% of premium "
             f"at t {sa['t']:.2f}, winning {sa['win_rate']:.0f}% of trades against the {sa['break_even']:.0f}% it needs, so it "
             f"{'PASSES' if sa['gate'] else 'FAILS'} file 33's gate.")
    sh, sx = s1["high"], s1["exact"]
    say(rep, f"Three checks. Filling the target when the minute's high touches +20%, as a resting order would: "
             f"Rs {sh['rs_mean']:+,.0f} a trade, t {sh['t']:.2f}. Only the {sx['n']} trades where file 33's own strike (the "
             f"index at entry rounded to 50) is the workbook's: Rs {sx['rs_mean']:+,.0f}, t {sx['t']:.2f}; the other {k_off} "
             f"trade a neighbouring strike.")
    say(rep, f"Formula against market, cost held at file 33's own 0.39% of premium: on these same days file 33's formula "
             f"scores its {f33cmp['n']} trades at {f33cmp['formula']:+.2f}% of premium and the real prices at "
             f"{f33cmp['real']:+.2f}%. So its bias against the buyer did not decide this rule; a real stop cost "
             f"{-f33cmp['stop_real']:.0f}% of premium, not the formula's {-f33cmp['stop_formula']:.0f}%.")

    rep.h("C2. File 16's 'short the first 15 minutes'", 3)
    say(rep, f"One row is one way to express the short, taken on all {N} days; the last columns split it by kind of day, "
             f"indicative; {limit}.")
    c2rows = []
    for k in ("a", "b", "c"):
        x = c2[k]
        c2rows.append({"way": c2_name[k], "days": N, "days that made money": of((x > 0).sum(), N),
                       "profit per trade, Rs": rs(mean(x)), "t-stat": f"{tstat(x):+.2f}",
                       "on expiry days, Rs": rs(mean(x[exp])), "on ordinary days, Rs": rs(mean(x[ordy])),
                       "passes file 16's gate": "yes" if g16[k] else "no"})
    table(rep, pd.DataFrame(c2rows).set_index("way"))
    say(rep, f"What this table says: the bought put, the buyer test, {ml(mean(c2['a']))} a trade (t {tstat(c2['a']):.2f}); "
             f"the call sold at the first print {ml(mean(c2['b']))} (t {tstat(c2['b']):.2f}) but sold one minute later "
             f"{ml(mean(c2['c']))} (t {tstat(c2['c']):.2f}), so the whole profit is the rich first print, not the direction.")
    say(rep, f"Two notes. Row (b), median day Rs {np.median(c2['b']):+,.0f}, needs a fill at the first print, row 49's "
             f"unanswered question. Ending at the 09:29 close, where file 16's bar ended: Rs {mean(c2_29['a']):+,.0f}, "
             f"Rs {mean(c2_29['b']):+,.0f} and Rs {mean(c2_29['c']):+,.0f}; file 16's own futures short on these days "
             f"{ml(mean(fut16))} a lot after cost (t {tstat(fut16):.2f}).")

    rep.h("C3. File 46's chart-matching signal", 3)
    say(rep, f"One row is one way of choosing the {K46} past days, traded only where file 46 would have traded, on the "
             f"{c3['n_matched']} window days its code could score (" + " and ".join(str(u) for u in unscored)
             + f" lose yesterday's label to the Muhurat session); indicative; {limit}.")
    c3rows = [{"past days used, instrument": f"most similar {K46}, bought call or put (graded)", "trades": c3["trades"],
               "trades that made money": of(c3["wins"], c3["trades"]), "profit per trade, Rs": rs(c3["mean"]),
               "t-stat": f"{c3['t']:+.2f}", "beat random by, control-wobbles": f"{c3['z']:+.2f}"},
              {"past days used, instrument": f"{K46} random earlier days, bought call or put (average of {c3['reps']})",
               "trades": f"{c3['ctrl_trades']:.0f}", "trades that made money": "-", "profit per trade, Rs": rs(c3["ctrl_avg"]),
               "t-stat": "-", "beat random by, control-wobbles": "-"},
              {"past days used, instrument": f"most similar {K46}, NIFTY futures (file 46's instrument)",
               "trades": c3["trades"], "trades that made money": of(c3["fut_wins"], c3["trades"]),
               "profit per trade, Rs": rs(c3["fut_mean"]), "t-stat": f"{c3['fut_t']:+.2f}",
               "beat random by, control-wobbles": "-"}]
    table(rep, pd.DataFrame(c3rows).set_index("past days used, instrument"))
    say(rep, f"What this table says: through bought options the matched days {ml(c3['mean'])} a trade at t {c3['t']:.2f}, "
             f"{c3['z']:+.2f} control-wobbles against random days (ahead of {c3['rank']} of {c3['reps']} random runs), so it "
             f"{'PASSES' if c3['gate'] else 'FAILS'} file 46's gate; in futures the same trades {ml(c3['fut_mean'])}.")
    say(rep, f"This year the matched days pointed the wrong way ({c3['puts']} of the {c3['trades']} trades were puts); file "
             f"46's 2020-2026 test had them slightly ahead of random, +1.07 wobbles. One year cannot say which is the rule. "
             f"The option route lost far less than futures here because its cost is smaller, not because it was right.")

    # ------------------------------------------------------------------ D
    rep.h("D. One directional view, held through futures or through options", 2)
    say(rep, f"One row is one way to hold the exposure of one NIFTY futures lot (about Rs {notional / 1e5:,.1f} lakh of "
             f"index): the future, or two at-the-money option lots whose deltas add to one lot, with the time cost from A; "
             f"{limit}.")
    table(rep, pd.DataFrame(drows).set_index("hold, instrument, day"))
    say(rep, f"What this table says: for an hour, options cost Rs {D[('one hour', 'ord')]:,.0f} on an ordinary day and "
             f"Rs {D[('one hour', 'exp')]:,.0f} on expiry day against Rs {fut_rt:,.0f} for futures; held 10:16 to 15:15, "
             f"Rs {D[('10:16 to 15:15', 'ord')]:,.0f} and Rs {D[('10:16 to 15:15', 'exp')]:,.0f}.")
    po = DPART[("one hour", "ord")]
    big = max(po, key=po.get)
    say(rep, f"How to read it. Futures carry charges only, as every futures row in this project did; a tick of spread and "
             f"the day's basis decay would add a little. The option spread is row 62's measured one, Rs {po['spread']:,.0f} for "
             f"the two lots over an ordinary-day hour; the largest item there is the "
             + {"charges": "charges", "spread": "spread", "time": "time value"}[big]
             + f", Rs {po[big]:,.0f}.")
    say(rep, f"The one-hour time figures are averages over many entries a day and are firm (luck-wobbles Rs "
             f"{2 * wobble(ra60[ordy]):,.0f} and Rs {2 * wobble(ra60[exp]):,.0f} for two lots); the 10:16 to 15:15 ones are a "
             f"single hold a day and wobble by Rs {2 * wob1['ord']:,.0f} and Rs {2 * wob1['exp']:,.0f}.")
    say(rep, f"Row 46's post-mortem weighed Rs 1,300 of decay against that signal's Rs 280 edge over random days. On real "
             f"prices the same exposure from 10:16 to 15:15 costs Rs {D[('10:16 to 15:15', 'ord')]:,.0f} on an ordinary day, "
             f"below that edge, and Rs {D[('10:16 to 15:15', 'exp')]:,.0f} on expiry day, far above it; Rs {day_avg:,.0f} "
             f"averaged over every day.")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    say(rep, f"A, the measurement: the average at-the-money option costs a buyer about Rs {cost_h['ord']:,.0f} a lot an hour "
             f"on an ordinary day and Rs {cost_h['exp']:,.0f} on expiry day once its gamma has paid some back, far below the "
             f"formula's figure. B: the first print is rich, {b15o['pct']:.1f}% on ordinary days and {b15e['pct']:.1f}% on "
             f"expiry days one minute on.")
    say(rep, f"C, the re-scores, indicative on {N} days. File 33's first candle {'passes' if sa['gate'] else 'fails'} its gate "
             f"(Rs {sa['rs_mean']:+,.0f} a trade, t {sa['t']:.2f}). File 16's bought put {'passes' if g16['a'] else 'fails'} "
             f"(Rs {mean(c2['a']):+,.0f}); its call sold at the first print {'passes on paper' if g16['b'] else 'fails'} and "
             f"sold at 09:16 {'passes' if g16['c'] else 'fails'}. File 46's matching {'passes' if c3['gate'] else 'fails'} "
             f"(Rs {c3['mean']:+,.0f}, t {c3['t']:.2f}, {c3['z']:+.2f} wobbles against random).")
    say(rep, "Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been "
             "measured.")
    say(rep, "What no table here prices: a day whose quotes sit wider than row 62's median, whether a first-print order fills, "
             "and anything outside this one year. And every later entry is an option already off the money.")

    rep.h("The three things to take away", 2)
    say(rep, f"1. Time is cheap for an at-the-money buyer on an ordinary day, about Rs {cost_h['ord']:,.0f} a lot an hour and "
             f"Rs {cost_day['ord']:,.0f} from 10:16 to 15:15 (give or take Rs {wob1['ord']:,.0f}), not Rs 1,300. On expiry day it is Rs {cost_h['exp']:,.0f} an "
             f"hour and Rs {cost_day['exp']:,.0f} to 15:15. The costliest minute is the first: never buy the first print.")
    say(rep, f"2. The owner was right that his ideas should be judged as option trades: the same exposure for an hour costs "
             f"Rs {D[('one hour', 'ord')]:,.0f} through two option lots on an ordinary day against Rs {fut_rt:,.0f} through "
             f"futures, and the largest part of the option figure is the "
             + {"charges": "charges", "spread": "spread", "time": "time value"}[max(DPART[("one hour", "ord")],
                                                                              key=DPART[("one hour", "ord")].get)]
             + ".")
    say(rep, "3. A cheaper vehicle does not create an edge: "
             + ("none of the three buyer tests makes money on real prices. " if not any_money else
                "one buyer test shows a profit that one year cannot tell from luck. ")
             + f"The only profit in section C is a call sold at the first print, Rs {mean(c2['b']):+,.0f} a day, which "
               f"is the rich opening again and waits on row 49's fill test.")
    rep.save()


if __name__ == "__main__":
    main()
