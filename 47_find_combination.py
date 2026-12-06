"""
Step 47 - find a target-and-stop combination that makes money after cost, chosen on one period and judged on another.

THE OWNER'S QUESTION (2026-09-30)
    "If no case is profitable after cost, then find some combination where I become profitable."

WHY THIS FILE EXISTS
    File 39 set targets in index POINTS (5 to 30) while the cost is a PERCENT of the contract value, 0.0568% at
    the discount broker. The same 5-point target was cheap in 2015 (NIFTY about 8,300, cost about 4.7 points) and hopeless
    in 2026 (NIFTY about 24,600, cost about 14 points), so its few profitable trades sat in 2015-2016 for that reason
    alone. Here every target and stop is a PERCENT of the entry price, which keeps the cost-to-target ratio the same
    in every year, and the winning settings are translated into today's points at NIFTY 24,600 for the reader.

THE RULE, frozen here before the run (printed in the report as written)
    data       1-minute NIFTY spot, data/NIFTY 50_minute.csv, 09:15-15:30, days with >= 300 bars and both the 09:15
               and the 15:15 bar present (file 18's and file 39's cleaning; no VIX filter, futures need none).
               Slot 0 = the 09:15 bar, slot 60 = 10:15, slot 360 = 15:15.
    range      H = highest high, L = lowest low of slots 0..60 (09:15 through the 10:15 bar).
    entry      the first bar at or after the entry time whose CLOSE is strictly inside the range (L < close < H), at
               that close. Entry times: 10:16 (slot 61), 12:00 (slot 165), 14:00 (slot 285). Last entry slot 359.
               No inside close by then = no trade that day. One trade per day per combination.
    direction  long, short.
    target     0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0 percent of the entry price.
    stop       0.5x, 1x, 2x, 3x the target, or none (exit on target or at the 15:15 close only).
    exits      checked on every bar after the entry bar up to and including slot 360. Target = a resting limit
               order filled at exactly the target level. Stop filled at the stop level, or at the bar's open if the
               open is already past it (worse). Target and stop touched in the same bar = STOP. Neither = exit at
               the 15:15 close.
    instrument NIFTY futures, one lot = 75 (constant across history, the project's convention). Cost = costs.py's
               the discount broker futures_round_trip on each trade's own contract value (entry price x 75).
    grid       7 targets x 5 stops x 2 directions x 3 entry times = 210 combinations.
    split      TRAIN 2015-01 to 2019-12, TEST 2020-01 to 2026-05.
    selection  rank all 210 on TRAIN by total after-cost rupees per lot over 2015-2019. The single best is the
               chosen combination. It is run ONCE on TEST, and its TEST result is the verdict. The TEST result of
               the top five TRAIN combinations is also shown.
    YES        the chosen combination's TEST average profit per trade after cost is above zero AND its t-stat is
               above 2. Nothing else changes the first line: not the other four, not the best TEST row in hindsight.
    sizing     the test capital. Margin 13% of contract value, taken at the highest entry price in the period so the lot
               count fits on every day. Risk-managed size = the most whole lots whose worst run inside that same
               period stays at or under 20% of capital (mclib.size_on_capital), floored at 1 lot.

Run:  .venv/bin/python 47_find_combination.py [--save]. Deterministic, no random numbers. Runs in well under a minute.
"""
import argparse
import textwrap
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import costs
from mclib import DATA, DD_LIMIT, LOT, MARGIN_PCT, Report, of, plural, rs, size_on_capital

SLOTS = 375
FIRST_MIN = 9 * 60 + 15
HOUR_END = 60
TIME_STOP = 360
LAST_ENTRY = TIME_STOP - 1
MIN_BARS = 300
ENTRY_TIMES = {"10:16": 61, "12:00": 165, "14:00": 285}
TARGETS = [0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0]          # percent of entry price
STOP_MULTS = [0.5, 1.0, 2.0, 3.0, np.inf]                # inf = no stop
DIRS = {1: "long", -1: "short"}
SPLIT = pd.Timestamp("2020-01-01")
TODAY = 24_600                                           # NIFTY level used to translate percent into today's points
WRAP = 140
COST_PCT = costs.futures_rt_pct()                        # percent of contract value, the discount broker (0.0568)


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP, break_on_hyphens=False))


# ----------------------------------------------------------------------------- data (file 39's loader, no VIX)
@dataclass
class Bars:
    days: pd.DatetimeIndex
    O: np.ndarray
    H: np.ndarray
    L: np.ndarray
    C: np.ndarray


def load_minutes() -> Bars:
    mn = pd.read_csv(DATA / "NIFTY 50_minute.csv", parse_dates=["date"]).set_index("date").sort_index()
    mn = mn.between_time("09:15", "15:30")[["open", "high", "low", "close"]]
    mn.index = mn.index.floor("min")
    mn = mn.groupby(level=0).agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    day = mn.index.normalize()
    per_day = pd.Series(1, index=day).groupby(level=0).size()
    keep = per_day[per_day >= MIN_BARS].index
    slot = (mn.index.hour * 60 + mn.index.minute - FIRST_MIN).astype(int)
    m = day.isin(keep)
    mn, day, slot = mn[m], day[m], slot[m]
    arr = {c: pd.DataFrame({"day": day, "slot": slot, "v": mn[c].to_numpy()})
           .pivot(index="day", columns="slot", values="v").reindex(columns=range(SLOTS)) for c in mn.columns}
    ok = arr["close"][0].notna() & arr["close"][TIME_STOP].notna()
    arr = {c: a[ok] for c, a in arr.items()}
    C = arr["close"].ffill(axis=1)
    O, H, L = (arr[c].where(arr[c].notna(), C) for c in ("open", "high", "low"))
    return Bars(C.index, O.to_numpy(float), H.to_numpy(float), L.to_numpy(float), C.to_numpy(float))


# ----------------------------------------------------------------------------- one entry time
class Setup:
    """Range, entry bar and entry price for one entry time. Days with no inside close are dropped here."""

    def __init__(self, b: Bars, entry_from: int):
        Hr, Lr = b.H[:, :HOUR_END + 1].max(axis=1), b.L[:, :HOUR_END + 1].min(axis=1)
        inside = (b.C > Lr[:, None]) & (b.C < Hr[:, None])
        inside[:, :entry_from] = False
        inside[:, LAST_ENTRY + 1:] = False
        has = inside.any(axis=1)
        e = inside.argmax(axis=1)[has]
        self.n_no_entry = int((~has).sum())
        self.days = b.days[has]
        self.O, self.H, self.L, self.C = b.O[has], b.H[has], b.L[has], b.C[has]
        self.e = e
        self.ar = np.arange(len(e))
        self.S_e = self.C[self.ar, e]
        self.at_start = float((e == entry_from).mean() * 100)
        slots = np.arange(SLOTS)[None, :]
        self.active = (slots > e[:, None]) & (slots <= TIME_STOP)
        self.cost_rs = costs.futures_round_trip(self.S_e * LOT)       # exact the discount broker cost on each trade's value


def first_hit(hit, never):
    return np.where(hit.any(axis=1), hit.argmax(axis=1), never)


def run(s: Setup, d: int, tpct: float, mult: float) -> dict:
    """One trade per day. Returns after-cost rupees per lot and the outcome of each trade."""
    never = SLOTS + 1
    S = s.S_e
    tgt_lvl = S * (1 + d * tpct / 100)
    ft = first_hit((s.H >= tgt_lvl[:, None] if d > 0 else s.L <= tgt_lvl[:, None]) & s.active, never)
    if np.isfinite(mult):
        stop_lvl = S * (1 - d * mult * tpct / 100)
        fs = first_hit((s.L <= stop_lvl[:, None] if d > 0 else s.H >= stop_lvl[:, None]) & s.active, never)
    else:
        stop_lvl, fs = np.full_like(S, np.nan), np.full(len(S), never)
    outcome = np.where(fs <= ft, np.where(fs < never, "stop", "time"), "target")
    xs = np.where(outcome == "stop", fs, TIME_STOP)
    open_at = s.O[s.ar, np.clip(xs, 0, SLOTS - 1)]
    stop_fill = np.where(d > 0, np.fmin(stop_lvl, open_at), np.fmax(stop_lvl, open_at))
    exit_px = np.where(outcome == "target", tgt_lvl, np.where(outcome == "stop", stop_fill, s.C[:, TIME_STOP]))
    net = d * (exit_px - S) * LOT - s.cost_rs
    return {"net": net, "outcome": outcome}


# ----------------------------------------------------------------------------- statistics
def tstat(x):
    n = len(x)
    if n < 2:
        return np.nan
    sd = x.std(ddof=1)
    return float(x.mean() / (sd / np.sqrt(n))) if sd > 0 else np.nan


def period_stats(net, S_e, months) -> dict:
    n = len(net)
    margin = MARGIN_PCT / 100 * S_e.max() * LOT
    sz = size_on_capital(net, margin)
    mean = float(net.mean())
    return {"n": n, "wins": int((net > 0).sum()), "mean": mean, "t": tstat(net), "total": float(net.sum()),
            "risk_lots": sz["risk_lots"], "fits": sz["fits_limit"], "pm": mean * n / months * sz["risk_lots"],
            "worst": sz["risk_dd"], "worst_pct": sz["risk_dd_pct"], "sz": sz, "pm_1lot": mean * n / months}


def label(r) -> str:
    stop = "no stop" if not np.isfinite(r["mult"]) else f"stop {r['mult'] * r['target']:g}%"
    return f"{r['dir']} from {r['entry']}, target {r['target']:g}%, {stop}"


def pts(pct):
    return pct / 100 * TODAY


def row_cells(r, p) -> dict:
    """The one fixed column list every combination table uses."""
    st = r[p]
    has_stop = np.isfinite(r["mult"])
    return {
        "combination": f"{r['dir']} from {r['entry']}",
        "target, % of entry (points today)": f"{r['target']:g}% ({pts(r['target']):.0f})",
        "stop, % of entry (points today)": (f"{r['mult'] * r['target']:g}% ({pts(r['mult'] * r['target']):.0f})"
                                            if has_stop else "none, out at 15:15"),
        "trades": st["n"],
        "trades that made money after cost": of(st["wins"], st["n"]),
        "profit per trade after cost, Rs per lot": rs(st["mean"]),
        "t-stat": f"{st['t']:.2f}",
        "lots": st["risk_lots"],
        "profit per month on the test capital, Rs": rs(st["pm"]),
        "worst losing run, Rs": f"-{st['worst']:,.0f}",
        "worst losing run, % of capital": f"{st['worst_pct']:.0f}",
    }


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()

    b = load_minutes()
    setups = {name: Setup(b, slot) for name, slot in ENTRY_TIMES.items()}
    all_days = b.days
    months = {"TRAIN": (all_days[all_days < SPLIT].max() - all_days[all_days < SPLIT].min()).days / 30.44,
              "TEST": (all_days[all_days >= SPLIT].max() - all_days[all_days >= SPLIT].min()).days / 30.44}

    rows, trades = [], {}
    for ename, s in setups.items():
        masks = {"TRAIN": s.days < SPLIT, "TEST": s.days >= SPLIT}
        for d, dname in DIRS.items():
            for tp in TARGETS:
                for m in STOP_MULTS:
                    res = run(s, d, tp, m)
                    key = (ename, dname, tp, m)
                    trades[key] = res
                    r = {"entry": ename, "dir": dname, "target": tp, "mult": m, "key": key}
                    for p, mk in masks.items():
                        r[p] = period_stats(res["net"][mk], s.S_e[mk], months[p])
                    rows.append(r)
    n_combos = len(rows)
    train_rank = sorted(rows, key=lambda r: r["TRAIN"]["total"], reverse=True)
    top5 = train_rank[:5]
    best = top5[0]
    test_best = max(rows, key=lambda r: r["TEST"]["total"])
    test_best_train_rank = train_rank.index(test_best) + 1
    bt = best["TEST"]
    yes = bool(bt["mean"] > 0 and bt["t"] > 2)

    tr_pos = sum(r["TRAIN"]["mean"] > 0 for r in rows)
    tr_sig = sum(r["TRAIN"]["mean"] > 0 and r["TRAIN"]["t"] > 2 for r in rows)
    te_pos = sum(r["TEST"]["mean"] > 0 for r in rows)
    te_bad = sum(r["TEST"]["mean"] < 0 and r["TEST"]["t"] < -2 for r in rows)
    top5_pos = sum(r["TEST"]["mean"] > 0 for r in top5)
    top5_sig = sum(r["TEST"]["mean"] > 0 and r["TEST"]["t"] > 2 for r in top5)
    rho = spearmanr([r["TRAIN"]["mean"] for r in rows], [r["TEST"]["mean"] for r in rows])[0]

    # the key fix, in numbers: the same percent cost is a different number of points in each year
    s0 = setups["10:16"]
    yr = pd.Series(s0.S_e, index=s0.days).groupby(s0.days.year).mean()
    cost_pts_first, cost_pts_last = yr.iloc[0] * COST_PCT / 100, yr.iloc[-1] * COST_PCT / 100
    cost_today = costs.futures_round_trip(TODAY * LOT) / LOT
    cost_rs_today = costs.futures_round_trip(TODAY * LOT)

    # the two mechanism sentences, on the smallest target
    small = TARGETS[0]
    win_left_pct = small - COST_PCT                                  # what a hit target keeps, percent of entry
    be_half = (0.5 * small + COST_PCT) / (small + 0.5 * small) * 100
    be_3x = (3 * small + COST_PCT) / (small + 3 * small) * 100
    small_tgt_hits = sum(int((trades[r["key"]]["outcome"][setups[r["entry"]].days >= SPLIT] == "target").sum())
                         for r in rows if r["target"] == small)
    small_tgt_n = sum(r["TEST"]["n"] for r in rows if r["target"] == small)
    small_tgt_wins = sum(r["TEST"]["wins"] for r in rows if r["target"] == small)

    # year by year for the chosen combination
    s_b = setups[best["entry"]]
    net_b = trades[best["key"]]["net"]
    yy = pd.DataFrame({"y": s_b.days.year, "net": net_b}).groupby("y")["net"]
    by_year = pd.DataFrame({"year": yy.size().index, "trades": yy.size().values,
                            "profit per trade after cost, Rs per lot": [rs(v) for v in yy.mean().values],
                            "total for the year, Rs per lot": [rs(v) for v in yy.sum().values],
                            "trades that made money after cost": [of((g > 0).sum(), len(g)) for _, g in yy]})
    ysum = yy.sum()
    years_pos = int((ysum > 0).sum())
    test_years_pos = int((ysum[ysum.index >= 2020] > 0).sum())
    n_test_years = int((ysum.index >= 2020).sum())
    train_total = float(ysum[ysum.index < 2020].sum())
    first_year, first_year_total = int(ysum.index[0]), float(ysum.iloc[0])
    worst_years = ysum[ysum.index >= 2020].nsmallest(4).index.sort_values()
    ycost = pd.Series(s_b.cost_rs, index=s_b.days.year).groupby(level=0).mean()
    ymean = yy.mean()
    wy_loss = (float(-ymean[worst_years].max()), float(-ymean[worst_years].min()))
    wy_cost = (float(ycost[worst_years].min()), float(ycost[worst_years].max()))

    # the average TEST cost per trade, and the median combination's TEST result, to anchor "about minus the cost"
    test_cost_rs = float(np.mean(np.concatenate([s.cost_rs[s.days >= SPLIT] for s in setups.values()])))
    med_test = float(np.median([r["TEST"]["mean"] for r in rows]))
    lo_test, hi_test = min(r["TEST"]["mean"] for r in rows), max(r["TEST"]["mean"] for r in rows)

    # ------------------------------------------------------------------ report
    rep = Report("47_find_combination", "Step 47 - searching for a target and stop that makes money after cost", save=a.save)
    best_name = label(best)
    lots_txt = plural(bt["risk_lots"], "lot")
    if yes:
        rep.headline = (f"Is there any target-and-stop combination that makes money after cost? YES: {best_name}. On 2020 to 2026-05 "
                        f"earns Rs {bt['pm']:,.0f} a month on the test capital ({lots_txt}), worst run "
                        f"Rs {bt['worst']:,.0f} ({bt['worst_pct']:.0f}% of capital).")
    else:
        verb = "earns" if bt["pm"] >= 0 else "loses"
        rep.headline = (f"Is there any target-and-stop combination that makes money after cost? NO. Best on 2015-19 ({best_name}): "
                        f"{verb} Rs {abs(bt['pm']):,.0f} a month on the test capital in 2020-26, worst run "
                        f"Rs {bt['worst']:,.0f} ({bt['worst_pct']:.0f}% of capital).")
    print("\n" + rep.headline)

    say(rep, f"A warning first. Searching many combinations always finds some that look profitable by luck alone. This search "
             f"tried {n_combos}; at the usual one-in-twenty bar about {n_combos / 20:.0f} would look significant (too good to be "
             f"luck) even if nothing works. So the best was chosen on 2015-2019 (TRAIN, the years it may look at) and judged once "
             f"on 2020 to 2026-05 (TEST, years it never saw).")
    say(rep, f"What was tested. His file-39 trade: NIFTY futures, long or short, at the first minute from 10:16, 12:00 or 14:00 "
             f"whose close is inside the 09:15-10:15 range; out on target, stop or 15:15. The fix: target and stop are a percent "
             f"of the entry price, because the cost is {COST_PCT:.4f}% of contract value, {cost_pts_first:.1f} points in "
             f"{yr.index[0]} and {cost_pts_last:.1f} in {yr.index[-1]}, so a fixed point target meant something different each year.")
    say(rep, f"What happened, and why. Only {tr_pos} of {n_combos} made money after cost even on TRAIN. On TEST "
             f"{'none' if te_pos == 0 else te_pos} did and {te_bad} lost beyond luck: the average trade ran from Rs {lo_test:+,.0f} to Rs {hi_test:+,.0f} a lot, median (the middle one of the {n_combos}) Rs {med_test:+,.0f}, against a cost of "
             f"about Rs {test_cost_rs:,.0f} a trade. From inside this range the index has no lean to pay the round trip, and a "
             f"target and stop only reshuffle wins and losses; the cost is charged on every trade.")

    rep.h("The rule, frozen in this file's header before the run")
    spec = __doc__.split("THE RULE, frozen here before the run (printed in the report as written)")[1].split("Run:")[0].strip("\n")
    rep.text("```\n" + textwrap.dedent(spec) + "\n```")
    say(rep, f"Data: {len(b.days):,} clean days, {b.days.min().date()} to {b.days.max().date()}. Days with an entry: "
             + "; ".join(f"from {k} {len(s.days):,} ({s.at_start:.0f}% of them at exactly {k})" for k, s in setups.items())
             + f". TRAIN covers {months['TRAIN']:.0f} months and TEST {months['TEST']:.0f}.")

    rep.h("Why hitting the target can still lose money")
    say(rep, f"The smallest target, {small:g}% of entry, is {pts(small):.1f} points at NIFTY {TODAY:,}, and the cost is "
             f"{cost_today:.1f} points, so a trade that hits it still loses {abs(pts(win_left_pct)):.1f} points "
             f"(Rs {abs(pts(win_left_pct)) * LOT:,.0f} a lot): the target was smaller than the cost.")
    say(rep, f"That is why its break-even win rate, the share of winners needed just to end flat, comes out at {be_3x:.0f}% with a "
             f"stop of 3x the target and {be_half:.0f}% with a stop of half: even winning every single trade loses money, because "
             f"each win earns less than it costs. On TEST those rows hit their target {small_tgt_hits:,} times and made money on "
             f"{small_tgt_wins:,} of {small_tgt_n:,} trades.")

    rep.h("How to read the tables")
    say(rep, "t-stat: the average profit divided by its luck-wobble, how far the average would move if history were re-run with "
             "different luck. Above 2 is hard to get by chance, -2 to 2 cannot be told from nothing, below -2 is a reliable loss. "
             "Worst losing run: the largest fall from a high point of the running rupee total to a later low.")
    say(rep, f"Lots and profit per month: the risk-managed size, the most whole lots whose worst losing run in that period stays "
             f"at or under {DD_LIMIT * 100:.0f}% of the test capital, margin {MARGIN_PCT:.0f}% of contract value. When even one lot breaks "
             f"that limit the row shows 1 lot, which is not a size this capital can carry.")

    # ---- table 1: top five on TRAIN
    rep.h("The five best combinations on TRAIN, 2015-2019")
    say(rep, "One row is one combination (direction, entry time, target, stop) traded once a day on every TRAIN day, ranked by "
             "total after-cost rupees per lot. Points are today's, at NIFTY 24,600; money is one lot of 75 after the discount broker cost.")
    t1 = pd.DataFrame([{"TRAIN rank": i + 1, **row_cells(r, "TRAIN")} for i, r in enumerate(top5)])
    rep.table(t1, floatfmt=".2f", index=False)
    n5_tr = sum(r["TRAIN"]["mean"] > 0 for r in top5)
    say(rep, f"What this table says: the best the whole search found on TRAIN is {best_name}, at Rs {best['TRAIN']['mean']:+,.0f} "
             f"a trade per lot and t {best['TRAIN']['t']:.2f}, which is indistinguishable from nothing; "
             f"{'only it' if n5_tr == 1 else f'{n5_tr} of the five'} made money after cost at all.")

    # ---- table 2: same five on TEST
    rep.h("The same five combinations on TEST, 2020 to 2026-05")
    say(rep, "One row is the same combination as in the table above, run once on the TEST years it never saw, same columns; the "
             "first row is the verdict.")
    t2 = pd.DataFrame([{"TRAIN rank": i + 1, **row_cells(r, "TEST")} for i, r in enumerate(top5)])
    rep.table(t2, floatfmt=".2f", index=False)
    say(rep, f"What this table says: {top5_pos} of the five TRAIN leaders made money on TEST and all five lost beyond luck "
             f"(t from {min(r['TEST']['t'] for r in top5):.2f} to {max(r['TEST']['t'] for r in top5):.2f}); the chosen one lost "
             f"Rs {-bt['mean']:,.0f} a trade per lot." if all(r["TEST"]["t"] < -2 for r in top5) else
             f"What this table says: {top5_pos} of the five TRAIN leaders made money on TEST and {top5_sig} cleared the t-stat bar; "
             f"the chosen one made Rs {bt['mean']:+,.0f} a trade per lot at t {bt['t']:.2f}.")
    say(rep, f"Worth noticing: even with hindsight the least bad TEST row, {label(test_best)}, lost Rs {-test_best['TEST']['mean']:,.0f} "
             f"a trade (t {test_best['TEST']['t']:.2f}). TRAIN and TEST rank the {n_combos} rows alike (Spearman rank agreement "
             f"{rho:+.2f}, where +1 is the same order), but that order is set by cost: the smallest targets lose most in both.")

    # ---- table 3: the chosen combination year by year
    rep.h("The chosen combination year by year")
    say(rep, f"One row is one calendar year of the chosen combination ({best_name}); years before 2020 are TRAIN, the rest TEST.")
    rep.table(by_year, index=False)
    say(rep, f"What this table says: its whole TRAIN profit of Rs {train_total:+,.0f} a lot rests on {first_year}'s "
             f"Rs {first_year_total:+,.0f}; {years_pos} of {len(by_year)} years made money, {test_years_pos} of {n_test_years} in "
             f"TEST. In {worst_years[0]}-{worst_years[-1]} it lost Rs {wy_loss[0]:,.0f} to {wy_loss[1]:,.0f} a trade, close to "
             f"that period's cost of Rs {wy_cost[0]:,.0f} to {wy_cost[1]:,.0f} a trade: the cost, not the market, is the loss.")

    rep.h("The three things to take away")
    say(rep, f"1. No combination survives: the one chosen honestly on 2015-2019 lost Rs {-bt['mean']:,.0f} a trade per lot on 2020 "
             f"to 2026-05 (t {bt['t']:.2f}); {top5_pos} of the top five TRAIN rows and {te_pos} of all {n_combos} made money on TEST." if not yes
             else f"1. The combination chosen on 2015-2019 made Rs {bt['mean']:+,.0f} a trade per lot on 2020 to 2026-05 (t {bt['t']:.2f}).")
    say(rep, f"2. Percent targets removed the year effect, not the problem. A target under {COST_PCT:.3f}% of the price, about "
             f"{cost_today:.0f} points today, loses even when hit; bigger targets and other stops only reshuffle wins and losses "
             f"around an average of about minus the cost.")
    say(rep, f"3. With {n_combos} tries about {n_combos / 20:.0f} could look good by luck, which is why only the TEST row counts. "
             f"On NIFTY futures from this range nothing does; the only after-cost pass in the project is file 36's weekly short "
             f"straddle, an option-selling trade still awaiting row 45's check on real traded prices.")
    rep.save()


if __name__ == "__main__":
    main()
