"""
ROW 81 - T-minus-x grid for selling weekly NIFTY options, Thursday and Tuesday expiry calendars graded separately.

The owner's request (2026-10-15): define every trade by T-x, T = expiry day, so the Thursday-expiry and Tuesday-expiry
calendars are compared on the same T-x; T-1, T-2, T-7, T-14; the weekend trade (sell Friday, buy back Monday); every trade
at 12:00. "If not, design your own system, test everything and tell me what is the best thing."

THE RULE (as registered in research/roadmap.md row 81 on 2026-10-15, before any price was read for it)
    T = expiry day; T-x = x TRADING days before it.
    GRID B, AT THE CLOSE (the complete grid): sell at the close of T-x, x = 1..10 (T-5 is the previous expiry day, 7 calendar
        days; T-10 is 14), the contract expiring at T; buy back at the close of T-y, y = x-1..1, or hold to settlement (y = 0);
        put at S exp(-z sigma), call at S exp(+z sigma), sigma = India VIX (that day's close) / 100 x sqrt(calendar days to
        expiry / 365), z in {1.0, 1.5, 2.0}, nearest traded strike every week (a strike more than 100 points from its target
        counted as substituted); strangle, put alone, call alone; buyback at the panel close if traded, else NSE settlement,
        else Black-Scholes at India VIX x 1.25 (row 77's amendment), counted; worst mid-trade mark = the worst loss on the
        position at any daily close between sale and exit.
    GRID A, AT 12:00 (real minute prices, nearest weekly only): sell at 12:00 on T-x, x = 0..4, buy back at 12:00 on T-y
        (y < x, y = 0 is expiry-day noon) or hold to settlement; price at 12:00 = the last traded close 11:45-11:59, else the
        first traded open 12:00-12:14; sigma from the PREVIOUS day's India VIX close and calendar time to the 15:30 settlement;
        entry strike = the strike nearest the target with a 12:00 price, missing if more than 100 points off (counted: the
        Jan 2025 - Jul 2026 file holds only strikes within 10 of the money); exit fallbacks: last trade earlier that day or
        before (stale), floored at intrinsic, else Black-Scholes at the previous India VIX close x 1.25, counted; worst
        mid-trade mark from every minute, each leg carried forward from its last trade and floored at intrinsic.
    THE WEEKEND TRADE, sell Friday buy back Monday on the same contract: T-4 to T-3 under Thursday expiries, T-2 to T-1 under
        Tuesday expiries; reported by name.
    SPLIT: Thursday-expiry weeks (to 2025-08) and Tuesday-expiry weeks (2025-09 on). No tuning, so no train/test.
    COST: costs.option_round_trip per leg plus Rs 0.05 a unit half-spread on every sale and buyback (settlement pays none);
        lot of 65.
    GATE (primary family: grid B, 1.5 sigma strangle, 55 (x, y) combinations): a combination works if the Thursday-expiry
        mean is above zero with t above 3.32 (Bonferroni, 55, two-sided 5%) AND the Tuesday-expiry mean is above zero.
        Grid A is a timing check, graded only where at least 80% of weeks have the strike.

Run:  .venv/bin/python 81_tminus_grid.py [--save] [--rebuild-noon]
"""
import argparse
import importlib
import textwrap
import time

import numpy as np
import pandas as pd
from scipy.stats import norm

import costs
import dhan_loader as dl
import mclib
import option_chain_loader as oc
from mclib import Report

r76 = importlib.import_module("76_weekly_otm_selling")
r77 = importlib.import_module("77_monday_friday_strangle")

LOT, HS, ZS = 65, 0.05, [1.0, 1.5, 2.0]
TUESDAY_FROM = pd.Timestamp("2025-09-01")
WEEKLY_FIRST = pd.Timestamp("2019-02-14")
B_MAX_X, A_MAX_X = 10, 4
BAR = float(norm.ppf(1 - 0.025 / 55))
INDEX_MINUTE = mclib.DATA / "NIFTY 50_minute.csv"
NOON_FILE = mclib.RESULTS / "81_noon_trades.csv"
CLOSE_FILE = mclib.RESULTS / "81_close_trades.csv"
WRAP = 140


AMEND = {"on": False}      # ADDED AT REVIEW (2026-10-15): model out-of-window Dhan legs instead of carrying stale prices
NOON_FILE_AMENDED = mclib.RESULTS / "81_noon_trades_amended.csv"


def bs_vec(S, K, T, sig, kind):
    S, T = np.asarray(S, float), np.maximum(np.asarray(T, float), 1 / (365 * 24 * 60))
    v = sig * np.sqrt(T)
    d1 = (np.log(S / K) + v * v / 2) / v
    d2 = d1 - v
    if kind == "CE":
        prc, intr = S * norm.cdf(d1) - K * norm.cdf(d2), np.maximum(S - K, 0)
    else:
        prc, intr = K * norm.cdf(-d2) - S * norm.cdf(-d1), np.maximum(K - S, 0)
    return np.maximum(np.maximum(prc, intr), 0.05)


def implied_vol(price, S, K, T, kind):
    lo, hi = 0.01, 3.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if float(bs_vec(S, K, T, mid, kind)) > price:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def era_of(e):
    return np.where(pd.to_datetime(e) < TUESDAY_FROM, "Thursday expiry", "Tuesday expiry")


def leg_cost(prem, out, buyback):
    return costs.option_round_trip(prem * LOT, out * LOT, legs=1) + HS * LOT * (2 if buyback else 1)


# ============================================================================== GRID B (close)
def grid_b(close, vix):
    p = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                    usecols=["date", "expiry", "strike", "type", "close", "settle", "contracts"])
    p["di"] = p.date.values.astype("datetime64[D]").astype(np.int64)
    p["ei"] = p.expiry.values.astype("datetime64[D]").astype(np.int64)
    book = dict(zip(zip(p.di, p.ei, p.type, p.strike), zip(p.close, p.settle, p.contracts)))
    traded = p[(p.contracts > 0) & (p.close > 0)]
    chains = {k: (g.strike.to_numpy(), g.close.to_numpy()) for k, g in traded.groupby(["di", "ei", "type"])}
    td = close.index
    tdi = td.values.astype("datetime64[D]").astype(np.int64)
    tdset = set(td)
    last_day = p.date.max()
    exps = [pd.Timestamp(e) for e in sorted(p.expiry.unique()) if WEEKLY_FIRST <= e <= last_day and e in tdset]
    rows, nflag = [], {"close": 0, "settle": 0, "model": 0}
    for E in exps:
        j = td.get_loc(E)
        ei = int(np.datetime64(E, "D").astype(np.int64))
        ST = close.iloc[j]
        for x in range(1, B_MAX_X + 1):
            if j - x < 0:
                continue
            s = td[j - x]
            if s not in vix.index:
                continue
            S0, cal = close.iloc[j - x], (E - s).days
            sig = vix[s] / 100 * np.sqrt(cal / 365)
            path = list(range(j - x + 1, j))                  # day indices T-(x-1) .. T-1
            for z in ZS:
                legs = {}
                for kind, sgn in (("PE", -1), ("CE", 1)):
                    ch = chains.get((int(tdi[j - x]), ei, kind))
                    if ch is None:
                        continue
                    tgt = S0 * np.exp(sgn * z * sig)
                    k = int(np.argmin(np.abs(ch[0] - tgt)))
                    K, prem = float(ch[0][k]), float(ch[1][k])
                    vals, flags = [], []
                    for jj in path:
                        r = book.get((int(tdi[jj]), ei, kind, int(K)))
                        if r is not None and r[2] > 0 and r[0] > 0:
                            v, f = r[0], "close"
                        elif r is not None and pd.notna(r[1]):
                            v, f = max(float(r[1]), 0.0), "settle"
                        else:
                            v = r77.bs_price(close.iloc[jj], K, (E - td[jj]).days / 365,
                                             vix.get(td[jj], vix[s]) / 100 * 1.25, kind)
                            f = "model"
                        vals.append(v)
                        flags.append(f)
                    stl = max(K - ST, 0.0) if kind == "PE" else max(ST - K, 0.0)
                    legs[kind] = dict(K=K, prem=prem, vals=vals, flags=flags, settle=stl, subst=abs(K - tgt) > 100)
                if len(legs) == 0:
                    continue
                for y in list(range(x - 1, 0, -1)) + [0]:
                    ex = td[j - y]
                    rec = {"expiry": E, "x": x, "y": y, "exit_label": f"T-{y} close" if y else "settle", "z": z,
                           "sale": s, "exit": ex, "cal_to_expiry": cal, "hold_cal": (ex - s).days,
                           "weekend": (ex - s).days > (x - y)}
                    marks_sum = None
                    for kind, L in legs.items():
                        tag = "put" if kind == "PE" else "call"
                        if y > 0:
                            pos = (x - 1) - y
                            out, marks = L["vals"][pos], L["vals"][:pos + 1]
                            nflag[L["flags"][pos]] += 1 if z == 1.5 else 0
                            pnl = (L["prem"] - out) * LOT - leg_cost(L["prem"], out, True)
                        else:
                            out, marks = L["settle"], L["vals"] + [L["settle"]]
                            pnl = (L["prem"] - out) * LOT - leg_cost(L["prem"], out, False)
                        rec[tag] = pnl
                        rec[f"{tag}_credit"] = L["prem"] * LOT
                        rec[f"{tag}_mae"] = -max(0.0, max(marks) - L["prem"]) * LOT
                        rec[f"{tag}_subst"] = L["subst"]
                        m = np.array(marks) - L["prem"]
                        marks_sum = m if marks_sum is None else marks_sum + m
                    if "PE" in legs and "CE" in legs:
                        rec["strangle"] = rec["put"] + rec["call"]
                        rec["strangle_credit"] = rec["put_credit"] + rec["call_credit"]
                        rec["strangle_mae"] = -max(0.0, float(marks_sum.max())) * LOT
                    rows.append(rec)
    t = pd.DataFrame(rows)
    t["era"] = era_of(t.expiry)
    return t, nflag


# ============================================================================== GRID A (noon)
def load_index_minutes():
    ix = pd.read_csv(INDEX_MINUTE, usecols=["date", "close"])
    ix["date"] = pd.to_datetime(ix["date"], format="%Y-%m-%d %H:%M:%S")
    ix = ix[(ix.date >= "2019-12-01") & (ix.date < "2026-05-15")]
    return {d: g.set_index("date")["close"] for d, g in ix.groupby(ix.date.dt.normalize())}


def noon_map(bars):
    """(strike, type) -> price at 12:00: last traded close 11:45-11:59, else first traded open 12:00-12:14."""
    hm = bars.timestamp.dt.hour * 100 + bars.timestamp.dt.minute
    pre = bars[(hm >= 1145) & (hm <= 1159)].sort_values("timestamp")
    post = bars[(hm >= 1200) & (hm <= 1214)].sort_values("timestamp")
    out = {}
    for (k, t), g in post.groupby(["strike", "type"]):
        out[(int(k), t)] = float(g.open.iloc[0])
    for (k, t), g in pre.groupby(["strike", "type"]):
        out[(int(k), t)] = float(g.close.iloc[-1])                 # the pre-noon trade wins
    return out


def grid_a(close, vix, log):
    idx_min = load_index_minutes()
    spot_dhan = dl.load_spot()
    sd_days = {d: g for d, g in spot_dhan.groupby(spot_dhan.index.normalize())}
    k_days = oc.available_days()
    d_days = dl.available_days()
    sources = [(d, "kaggle") for d in k_days] + [(d, "dhan") for d in d_days]
    spot_of = lambda d, src: idx_min.get(d) if src == "kaggle" else sd_days.get(d)

    def has_noon(sp):
        if sp is None or sp.empty:
            return False
        hm = sp.index.hour * 100 + sp.index.minute
        return bool(((hm >= 1145) & (hm <= 1159)).any())

    noon_days = {src: sorted(d for d, s in sources if s == src and has_noon(spot_of(d, s))) for src in ("kaggle", "dhan")}
    end_of = {"kaggle": max(k_days), "dhan": max(d_days)}
    open_pos, done = [], []
    counts = {"entries": 0, "missing_leg": 0, "noon": 0, "stale": 0, "model": 0, "model_iv": 0, "skipped_days": 0}
    t0 = time.time()
    for n, (d, src) in enumerate(sources):
        if n % 200 == 0:
            log(f"  noon pass: {n} of {len(sources)} days, {time.time() - t0:.0f}s")
        sp = spot_of(d, src)
        try:
            bars = oc._read_day(oc.day_path(d)) if src == "kaggle" else dl.load_dhan(d)
        except FileNotFoundError:
            counts["skipped_days"] += 1
            continue
        if bars.empty or sp is None or sp.empty:
            counts["skipped_days"] += 1
            continue
        E = pd.Timestamp(bars.expiry.min())
        bars = bars[bars.expiry == E]
        grid = sp.index
        spot = sp.to_numpy()
        hm = grid.hour * 100 + grid.minute
        pre_mask, post_mask = hm < 1200, hm >= 1200
        noon_ok = has_noon(sp)
        noon_spot = float(sp[hm <= 1159].iloc[-1]) if (hm <= 1159).any() else np.nan
        nm = noon_map(bars) if noon_ok else {}
        grp = {kt: g for kt, g in bars.groupby(["strike", "type"])}
        vprev = vix[vix.index < d]
        vprev = float(vprev.iloc[-1]) if len(vprev) else np.nan
        nd = noon_days[src]
        x_today = sum(1 for q in nd if d < q <= E) if noon_ok else None

        def leg_path(leg):
            g = grp.get((int(leg["K"]), leg["type"]))
            s = pd.Series(np.nan, index=grid)
            if g is not None:
                s = g.set_index("timestamp")["close"].groupby(level=0).last().reindex(grid)
            s.iloc[0] = s.iloc[0] if pd.notna(s.iloc[0]) else leg["last"]
            s = s.ffill().fillna(leg["last"])
            if AMEND["on"] and src == "dhan" and "iv" in leg:
                atm = np.round(spot / 50) * 50
                out = np.abs(leg["K"] - atm) > 500
                if out.any():
                    T = ((E + pd.Timedelta(hours=15, minutes=30)) - grid).total_seconds().to_numpy() / (365 * 86400)
                    model = bs_vec(spot[out], leg["K"], T[out], leg["iv"], leg["type"])
                    s = s.copy()
                    s.iloc[np.flatnonzero(out)] = model
            intr = np.maximum(spot - leg["K"], 0) if leg["type"] == "CE" else np.maximum(leg["K"] - spot, 0)
            return np.maximum(s.to_numpy(), intr), s

        # 1) positions already open: morning minutes, noon exit snapshot
        paths = {}
        for P in open_pos:
            if P["E"] != E:
                continue
            for leg in P["legs"].values():
                paths[(id(P), leg["type"])] = leg_path(leg)
            if pre_mask.any():
                pre_vals = {t: paths[(id(P), t)][0][pre_mask] for t in P["legs"]}
                update_max(P, pre_vals)
            if noon_ok and x_today is not None:
                ex = {}
                for t, leg in P["legs"].items():
                    v = nm.get((int(leg["K"]), t))
                    out_now = abs(leg["K"] - round(noon_spot / 50) * 50) > 500
                    if AMEND["on"] and src == "dhan" and out_now and "iv" in leg:
                        T = ((E + pd.Timedelta(hours=15, minutes=30)) - (d + pd.Timedelta(hours=11, minutes=59))).total_seconds() / (365 * 86400)
                        ex[t], f = float(bs_vec(noon_spot, leg["K"], T, leg["iv"], t)), "model_iv"
                    elif v is not None:
                        ex[t], f = v, "noon"
                    else:
                        raw = paths[(id(P), t)][1]
                        before = raw[hm <= 1159]
                        intr = max(noon_spot - leg["K"], 0) if t == "CE" else max(leg["K"] - noon_spot, 0)
                        if len(before) and pd.notna(before.iloc[-1]):
                            ex[t], f = max(float(before.iloc[-1]), intr), "stale"
                        else:
                            ex[t] = r77.bs_price(noon_spot, leg["K"], ((E - d).days + 3.5 / 24) / 365,
                                                 vprev / 100 * 1.25, t)
                            f = "model"
                    counts[f] += 1
                    P["flags"][(x_today, t)] = f
                P["exits"][x_today] = (ex, dict(P["max"]), d)

        # 2) new positions at noon
        if noon_ok and x_today is not None and x_today <= A_MAX_X and np.isfinite(vprev) and E <= end_of[src]:
            cal = (E - d).days + 3.5 / 24
            sig = vprev / 100 * np.sqrt(cal / 365)
            for z in ZS:
                legs = {}
                for t, sgn in (("PE", -1), ("CE", 1)):
                    tgt = noon_spot * np.exp(sgn * z * sig)
                    cands = [(abs(k - tgt), k) for (k, tt) in nm if tt == t]
                    if not cands:
                        counts["missing_leg"] += 1
                        continue
                    dist, K = min(cands)
                    if dist > 100:
                        counts["missing_leg"] += 1
                        continue
                    legs[t] = {"K": float(K), "type": t, "prem": nm[(K, t)], "last": nm[(K, t)],
                               "iv": implied_vol(nm[(K, t)], noon_spot, float(K), cal / 365, t)}
                if legs:
                    counts["entries"] += 1
                    P = {"E": E, "x": x_today, "z": z, "sale": d, "src": src, "legs": legs, "exits": {}, "flags": {},
                         "max": {t: leg["prem"] for t, leg in legs.items()} | {"sum": sum(l["prem"] for l in legs.values())}}
                    open_pos.append(P)
                    for leg in legs.values():
                        paths[(id(P), leg["type"])] = leg_path(leg)

        # 3) afternoon minutes for every open position on this contract
        for P in open_pos:
            if P["E"] != E or not post_mask.any():
                continue
            post_vals = {}
            for t, leg in P["legs"].items():
                key = (id(P), t)
                arr, raw = paths[key] if key in paths else leg_path(leg)
                post_vals[t] = arr[post_mask]
                last = raw.dropna()
                if len(last):
                    leg["last"] = float(last.iloc[-1])
            update_max(P, post_vals)

        # 4) settlement on expiry day
        if d == E and E in close.index:
            ST = close[E]
            for P in [P for P in open_pos if P["E"] == E]:
                stl = {t: (max(ST - leg["K"], 0.0) if t == "CE" else max(leg["K"] - ST, 0.0)) for t, leg in P["legs"].items()}
                update_max(P, {t: np.array([v]) for t, v in stl.items()})
                P["settle"] = (stl, dict(P["max"]))
                done.append(P)
            open_pos = [P for P in open_pos if P["E"] != E]
        # a position whose expiry day had no file keeps its earlier noon exits but has no settlement
        done.extend(P for P in open_pos if P["E"] < d)
        open_pos = [P for P in open_pos if P["E"] >= d and P["E"] <= end_of[P["src"]]]
    done.extend(open_pos)
    log(f"  noon pass done in {time.time() - t0:.0f}s: {counts}")
    return expand_noon(done), counts


def update_max(P, vals):
    n = None
    for t, arr in vals.items():
        if len(arr) == 0:
            return
        P["max"][t] = max(P["max"][t], float(np.max(arr)))
        n = len(arr)
    if len(vals) == 2 and n:
        tot = vals["PE"] + vals["CE"]
        P["max"]["sum"] = max(P["max"]["sum"], float(np.max(tot)))
    elif len(vals) == 1:
        t = next(iter(vals))
        P["max"]["sum"] = max(P["max"]["sum"], float(np.max(vals[t])))


def expand_noon(done):
    rows = []
    for P in done:
        x = P["x"]
        exits = [(y, P["exits"][y][0], P["exits"][y][1], P["exits"][y][2], True) for y in sorted(P["exits"], reverse=True)
                 if y < x]
        if "settle" in P:
            exits.append(("settle", P["settle"][0], P["settle"][1], P["E"], False))
        for y, px, mx, exday, buyback in exits:
            rec = {"expiry": P["E"], "x": x, "y": y, "exit_label": f"T-{y} noon" if y != "settle" else "settle", "z": P["z"],
                   "sale": P["sale"], "exit": exday, "hold_cal": (pd.Timestamp(exday) - P["sale"]).days,
                   "weekend": (pd.Timestamp(exday) - P["sale"]).days > (x - (0 if y == "settle" else y)), "src": P["src"]}
            for t, leg in P["legs"].items():
                tag = "put" if t == "PE" else "call"
                out = px[t]
                rec[tag] = (leg["prem"] - out) * LOT - leg_cost(leg["prem"], out, buyback)
                rec[f"{tag}_credit"] = leg["prem"] * LOT
                rec[f"{tag}_mae"] = -max(0.0, mx[t] - leg["prem"]) * LOT
                if buyback:
                    rec[f"{tag}_flag"] = P["flags"].get((y, t), "")
            if len(P["legs"]) == 2:
                rec["strangle"] = rec["put"] + rec["call"]
                rec["strangle_credit"] = rec["put_credit"] + rec["call_credit"]
                rec["strangle_mae"] = -max(0.0, mx["sum"] - sum(l["prem"] for l in P["legs"].values())) * LOT
            rows.append(rec)
    t = pd.DataFrame(rows)
    t["era"] = era_of(t.expiry)
    return t


# ============================================================================== summaries
def tstat(v):
    v = v.dropna()
    return v.mean() / (v.std() / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else np.nan


def cell_stats(t, st, n_expiries):
    rows = []
    for (x, yl, z, era), g in t.groupby(["x", "exit_label", "z", "era"], sort=False):
        v = g[st].dropna()
        if len(v) == 0:
            continue
        rows.append({"x": x, "exit": yl, "z": z, "era": era, "weeks": len(v),
                     "coverage %": len(v) / n_expiries[era] * 100 if n_expiries.get(era) else np.nan,
                     "weekend held": g.weekend.mean() > 0.5, "calendar days held": g.hold_cal.median(),
                     "credit Rs": g[f"{st}_credit"].mean(), "won %": (v > 0).mean() * 100, "Rs/week": v.mean(),
                     "t": tstat(v), "worst week": v.min(), "worst mid-trade mark": g[f"{st}_mae"].min(),
                     "median worst mark": g[f"{st}_mae"].median()})
    return pd.DataFrame(rows)


def matrix(cs, era, col, xs, exits):
    q = cs[cs.era == era].pivot_table(index="x", columns="exit", values=col, aggfunc="first")
    q = q.reindex(index=[x for x in xs if x in q.index], columns=[e for e in exits if e in q.columns])
    q.index = [f"sell T-{x}" for x in q.index]
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--rebuild-noon", action="store_true")
    args = ap.parse_args()
    rep = Report("81_tminus_grid", "Row 81 - T-minus-x grid, Thursday and Tuesday expiry calendars", save=args.save)
    say = lambda s: rep.text(textwrap.fill(s, WRAP))
    close, vix = r76.load_close(), r76.load_vix()

    # ---------------- grid B
    tb, nflag = grid_b(close, vix)
    if args.save:
        tb.to_csv(CLOSE_FILE, index=False)
    nB = tb.groupby("era").expiry.nunique().to_dict()
    rep.h("Grid B - at the close, T-1 to T-10, every strike (NSE daily prices)")
    say(f"Expiries: {nB}. Buybacks on the 1.5 sigma cells priced at the close {nflag['close']:,}, at NSE's settlement price "
        f"(untraded) {nflag['settle']:,}, by Black-Scholes (strike outside the stored band) {nflag['model']:,}. Entry strikes "
        f"more than 100 points from target (substituted), 1.5 sigma: put {int(tb[tb.z == 1.5].put_subst.sum())}, call "
        f"{int(tb[tb.z == 1.5].call_subst.sum())} trade-rows.")
    exitsB = [f"T-{y} close" for y in range(9, 0, -1)] + ["settle"]
    xsB = list(range(10, 0, -1))
    csB = {st: cell_stats(tb, st, nB) for st in ("strangle", "put", "call")}
    for z in ZS:
        for era in ("Thursday expiry", "Tuesday expiry"):
            c = csB["strangle"][csB["strangle"].z == z]
            say(f"Strangle at {z} sigma, {era}: average rupees a week per lot of 65 after cost. Rows: sale day; columns: exit.")
            rep.table(matrix(c, era, "Rs/week", xsB, exitsB), floatfmt=",.0f")
    # gate
    s15 = csB["strangle"][csB["strangle"].z == 1.5]
    th = s15[s15.era == "Thursday expiry"].set_index(["x", "exit"])
    tu = s15[s15.era == "Tuesday expiry"].set_index(["x", "exit"])
    g = th[["weeks", "calendar days held", "weekend held", "credit Rs", "won %", "Rs/week", "t", "worst week",
            "worst mid-trade mark"]].join(
        tu[["weeks", "calendar days held", "weekend held", "Rs/week", "t", "worst week", "worst mid-trade mark"]],
        lsuffix=" Thu", rsuffix=" Tue")
    g["works"] = (g["Rs/week Thu"] > 0) & (g["t Thu"] > BAR) & (g["Rs/week Tue"] > 0)
    g = g.sort_values("t Thu", ascending=False)
    rep.h("The registered gate: 1.5 sigma strangle at the close, ranked by the Thursday-expiry luck-wobble")
    say(f"Works = Thursday-expiry average above zero with t above {BAR:.2f} AND Tuesday-expiry average above zero. "
        f"{int(g.works.sum())} of {len(g)} combinations work.")
    rep.table(g.head(25), floatfmt=",.1f")
    if args.save:
        g.to_csv(mclib.RESULTS / "81_gate.csv")

    # named trades
    named = [("Weekend: sell Fri, buy back Mon", {"Thursday expiry": (4, "T-3 close"), "Tuesday expiry": (2, "T-1 close")}),
             ("Sell Fri, hold to expiry", {"Thursday expiry": (4, "settle"), "Tuesday expiry": (2, "settle")}),
             ("Sell Mon, hold to expiry", {"Thursday expiry": (3, "settle"), "Tuesday expiry": (1, "settle")}),
             ("Sell day after expiry, hold to expiry", {"Thursday expiry": (4, "settle"), "Tuesday expiry": (4, "settle")}),
             ("Sell T-1, hold to expiry", {"Thursday expiry": (1, "settle"), "Tuesday expiry": (1, "settle")}),
             ("Sell T-2, hold to expiry", {"Thursday expiry": (2, "settle"), "Tuesday expiry": (2, "settle")}),
             ("Sell previous expiry day (T-5, 7 calendar days), hold", {"Thursday expiry": (5, "settle"), "Tuesday expiry": (5, "settle")}),
             ("Sell T-10 (14 calendar days), hold", {"Thursday expiry": (10, "settle"), "Tuesday expiry": (10, "settle")}),
             ("Sell T-10, buy back T-5 (the week before)", {"Thursday expiry": (10, "T-5 close"), "Tuesday expiry": (10, "T-5 close")}),
             ("Sell Mon, buy back Fri, next week's contract (row 77)", {"Thursday expiry": (8, "T-4 close"), "Tuesday expiry": (6, "T-2 close")})]
    rows = []
    for name, m in named:
        for era, (x, ex) in m.items():
            for z in ZS:
                c = csB["strangle"]
                r = c[(c.era == era) & (c.x == x) & (c.exit == ex) & (c.z == z)]
                if len(r):
                    r = r.iloc[0]
                    rows.append({"trade": name, "era": era, "T-x to exit": f"T-{x} to {ex}", "z": z, "weeks": r.weeks,
                                 "won %": r["won %"], "Rs/week": r["Rs/week"], "t": r.t, "worst week": r["worst week"],
                                 "worst mid-trade mark": r["worst mid-trade mark"]})
    rep.h("Named trades, strangle, at the close")
    rep.table(pd.DataFrame(rows).set_index(["trade", "era", "z"]), floatfmt=",.1f")

    # ---------------- grid A
    rep.h("Grid A - at 12:00 noon, T-4 to T-0, nearest weekly contract (real minute prices)")
    if NOON_FILE.exists() and not args.rebuild_noon:
        ta = pd.read_csv(NOON_FILE, parse_dates=["expiry", "sale", "exit"])
        ta["y"] = ta["y"].astype(str)
        say("Noon trades read from the saved file results/81_noon_trades.csv (built by an earlier run of this script).")
    else:
        ta, counts = grid_a(close, vix, lambda s: print(s, flush=True))
        say(f"Noon pass: {counts['entries']:,} positions opened; legs missing at entry (no 12:00 price within 100 points of "
            f"target) {counts['missing_leg']:,}; exits at a real 12:00 price {counts['noon']:,}, carried from an earlier trade "
            f"(stale) {counts['stale']:,}, Black-Scholes {counts['model']:,}; days skipped {counts['skipped_days']}.")
        if args.save:
            ta.to_csv(NOON_FILE, index=False)
    nA = {}
    for era, g_ in ta.groupby("era"):
        nA[era] = g_.expiry.nunique()
    csA = {st: cell_stats(ta, st, nA) for st in ("strangle", "put", "call")}
    exitsA = [f"T-{y} noon" for y in range(3, -1, -1)] + ["settle"]
    xsA = list(range(4, -1, -1))
    for z in ZS:
        for era in ("Thursday expiry", "Tuesday expiry"):
            c = csA["strangle"][csA["strangle"].z == z]
            say(f"Strangle at {z} sigma, {era}, at 12:00: average rupees a week per lot (coverage in the second table).")
            rep.table(matrix(c, era, "Rs/week", xsA, exitsA), floatfmt=",.0f")
            rep.table(matrix(c, era, "coverage %", xsA, exitsA), floatfmt=",.0f")
    # noon vs close on the same cells (x <= 4)
    cmp_rows = []
    for era in ("Thursday expiry", "Tuesday expiry"):
        for z in ZS:
            for x in range(1, 5):
                for y in list(range(x - 1, 0, -1)) + [0]:
                    b = csB["strangle"]
                    b = b[(b.era == era) & (b.z == z) & (b.x == x) & (b.exit == (f"T-{y} close" if y else "settle"))]
                    a = csA["strangle"]
                    a = a[(a.era == era) & (a.z == z) & (a.x == x) & (a.exit == (f"T-{y} noon" if y else "settle"))]
                    if len(a) and len(b):
                        cmp_rows.append({"era": era, "z": z, "trade": f"T-{x} to {'T-' + str(y) if y else 'expiry'}",
                                         "close: Rs/week": b.iloc[0]["Rs/week"], "close: t": b.iloc[0].t,
                                         "noon: Rs/week": a.iloc[0]["Rs/week"], "noon: t": a.iloc[0].t,
                                         "noon coverage %": a.iloc[0]["coverage %"],
                                         "noon worst mid-trade mark": a.iloc[0]["worst mid-trade mark"]})
    rep.h("Noon against close, the same T-x trades (strangle)")
    rep.table(pd.DataFrame(cmp_rows).set_index(["era", "z", "trade"]), floatfmt=",.1f")
    # ---------------- grid A amended (ADDED AT REVIEW, 2026-10-15)
    rep.h("Grid A amended at review: out-of-window legs in the Jan 2025 - Jul 2026 file priced by their own entry IV")
    say("Why: the Dhan file holds only strikes within 10 of the money, so a leg the index moved away from drops out of the file "
        "and the registered rule carried its last seen price, often its entry price days earlier: 40-90% of Tuesday-expiry noon "
        "exits had one such stale leg, against 0.2% in the 2020-24 Kaggle file. That overstates the buyback and the mid-trade "
        "marks. Amendment, decided after seeing the stale share and before seeing the amended numbers: in the Dhan file only, a leg "
        "more than 10 strikes from the money at a minute is valued by Black-Scholes at that minute's index with the implied "
        "volatility backed out of its own entry price (floored at intrinsic and one tick). It ignores later IV changes, which "
        "mostly overstates a far out-of-the-money leg after a move away from it, so it still leans against the seller.")
    if NOON_FILE_AMENDED.exists() and not args.rebuild_noon:
        tam = pd.read_csv(NOON_FILE_AMENDED, parse_dates=["expiry", "sale", "exit"])
        tam["y"] = tam["y"].astype(str)
    else:
        AMEND["on"] = True
        tam, counts_am = grid_a(close, vix, lambda s_: print(s_, flush=True))
        AMEND["on"] = False
        say(f"Amended noon pass: exits at a real 12:00 price {counts_am['noon']:,}, by entry-IV model {counts_am['model_iv']:,}, "
            f"stale {counts_am['stale']:,}.")
        if args.save:
            tam.to_csv(NOON_FILE_AMENDED, index=False)
    nAm = {era: g_.expiry.nunique() for era, g_ in tam.groupby("era")}
    csAm = {st: cell_stats(tam, st, nAm) for st in ("strangle", "put", "call")}
    for z in ZS:
        for era in ("Thursday expiry", "Tuesday expiry"):
            c = csAm["strangle"][csAm["strangle"].z == z]
            say(f"AMENDED. Strangle at {z} sigma, {era}, at 12:00: average rupees a week per lot.")
            rep.table(matrix(c, era, "Rs/week", xsA, exitsA), floatfmt=",.0f")
    if args.save:
        for st in ("strangle", "put", "call"):
            csB[st].assign(structure=st).to_csv(mclib.RESULTS / f"81_cells_close_{st}.csv", index=False)
            csA[st].assign(structure=st).to_csv(mclib.RESULTS / f"81_cells_noon_{st}.csv", index=False)
            csAm[st].assign(structure=st).to_csv(mclib.RESULTS / f"81_cells_noon_amended_{st}.csv", index=False)
    rep.save()


if __name__ == "__main__":
    main()
