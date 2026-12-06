"""
ROW 84 - sell the NIFTY at-the-money straddle after an India VIX spike: the implied-volatility crush.

The owner's question (2026-10-15): row 80 found that the weeks the HMM called wild earned the most for a premium seller.
Does selling options right after India VIX (the market's own fear gauge) jumps pay, after cost, on real NSE prices?

THE ROW is research/roadmap.md row 84, registered 2026-10-15 before any spike day was lined up with an option price.
The report prints it verbatim, read from the roadmap file at run time.

The conventions below fill the gaps the row leaves open. They were written into this file before any profit figure was
computed; CONVENTIONS is printed in the report as written.

Run:  .venv/bin/python 84_vix_spike.py [--save] [--check]
      --check  mechanics only (contract, strike, overlap and calendar assertions); prints no profit figure
"""
import argparse
import importlib.util
import textwrap
from collections import Counter

import numpy as np
import pandas as pd
from scipy.stats import norm

import costs
import mclib
from mclib import CAPITAL, DD_LIMIT, Report, worst_run_rs

ROOT = mclib.ROOT
_spec = importlib.util.spec_from_file_location("r76", ROOT / "76_weekly_otm_selling.py")
r76 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r76)

CONVENTIONS = """\
CONVENTIONS THE ROW LEAVES OPEN, FIXED IN 84_vix_spike.py BEFORE ANY PROFIT FIGURE WAS COMPUTED
    calendar   NSE trading days = the weekday dates of row 76's load_close() (official NIFTY closes; weekend special
               sessions are left out of every count, as row 50's trading calendar does). Plain weekdays after
               2026-09-30 are used only to count the days left to an expiry that lies past the data.
    spike      ratio = India VIX close / average of the previous 20 India VIX closes on file (today not included).
               Spike day: ratio at least 1.20. A trading day with no India VIX close on file is UNCLASSIFIED: it is
               neither a spike day nor a control day.
    contract   among the expiries the panel lists on the entry day, the nearest with at least 4 trading days left,
               where 'trading days left' = trading days after the entry day up to and including expiry day.
    strike     among the strikes of that expiry where BOTH the call and the put traded that day (contracts above 0
               and a close above 0), the one nearest the official index close; a tie goes to the lower strike. If
               there is none, the spike day is skipped and counted, and the next spike day may trade.
    entry      SELL each leg at its NSE closing price that day. One lot of 65.
    exit       the close 'hold' trading days later (hold = 3; 1 and 5 reported). Each leg is bought back at its
               NSE close if it traded that day; else at NSE's settlement price if that is above 0; a leg with no row
               in the panel that day (strike outside the stored band, or 2021-03-30, a trading day the panel lacks)
               or with a settlement printed as 0: Black-Scholes, zero interest rate, volatility = India VIX on the
               exit day (last close on file) x 1.25, time = calendar days to expiry / 365 (at least one day), and
               never below intrinsic value. On expiry day itself a leg that did not trade is worth its intrinsic
               value at the official close (NSE's final settlement) and is left to settle: no buyback spread.
    5-day hold if the exit day falls after expiry (expiry 4 trading days away), the legs are held to expiry and
               paid their intrinsic value at the official close of expiry day: no buyback, no exit spread.
    no overlap the next spike trade may open only on a spike day strictly after the previous trade's exit day.
    data end   a trade whose exit day lies after 2026-09-30 is dropped and counted.
    holiday    an expiry the file lists on a non-trading day (2023-06-29, which NSE moved to 2023-06-28 for a
               holiday) counts as expiring on the trading day before; on that day the file relabels the same
               contracts with the new date, and the buyback lookup follows them.
    control    the same trade (same structure, same hold) entered on every classified NON-spike day (ratio below
               the threshold), trades overlapping, each day weighted equally.
    strangle   sigma = India VIX / 100 x sqrt(calendar days to expiry / 365); put = the traded put strike nearest
               S exp(-1.5 sigma), call = the traded call strike nearest S exp(+1.5 sigma), each leg on its own, no
               distance cap (the distance from the target is reported); a tie goes to the lower strike. Entered on
               the straddle's spike-trade days, same contract, same hold.
    cost       each leg: costs.option_round_trip(price in x 65, price out x 65, legs=1) plus the half-spread x 65
               on the sale and again on the buyback (Rs 0.10 a unit straddle, Rs 0.05 strangle).
    split      by entry date: TRAIN 2019-02-01 to 2022-12-31, TEST 2023-01-01 to 2026-09-30.
    GATE       TEST spike straddle (threshold 1.20, hold 3): average profit per trade after cost above 0, with
               t = average / (standard deviation / sqrt(trades)) above 2, AND above the TEST control's average.
    sizing     margin 13% (mclib.MARGIN_PCT) of index close x 65 per straddle lot; mclib.size_on_capital on the
               TEST trades, worst run over all spike trades in date order; Rs a month = TEST total / 45 months."""

LOT = 65
LOOKBACK = 20
MIN_LEFT = 4
Z_STRANGLE = 1.5
HALF_SPREAD = {"straddle": 0.10, "strangle": 0.05}
VIX_SKEW = 1.25
START = pd.Timestamp("2019-02-01")
TRAIN_END = pd.Timestamp("2022-12-31")
LAST = pd.Timestamp("2026-09-30")
TEST_MONTHS = 45                          # 2023-01 to 2026-09
SINCE = pd.Timestamp("2024-01-01")
MARGIN = mclib.MARGIN_PCT / 100
HOLDS = (1, 3, 5)
STRUCTS = ("straddle", "strangle")
WRAP = 140
VARIANTS = [   # key, label, structure, threshold, hold
    ("registered", "REGISTERED: straddle, ratio 1.20, hold 3 days", "straddle", 1.20, 3),
    ("strangle", "1.5-sigma strangle, same days and contract", "strangle", 1.20, 3),
    ("hold1", "straddle, buy back after 1 day", "straddle", 1.20, 1),
    ("hold5", "straddle, buy back after 5 days", "straddle", 1.20, 5),
    ("thr110", "straddle, spike = ratio 1.10", "straddle", 1.10, 3),
    ("thr130", "straddle, spike = ratio 1.30", "straddle", 1.30, 3),
]
SOURCES = ["NSE close", "NSE settlement price", "formula: strike not in the panel", "formula: settlement printed as 0",
           "expiry day, untraded: intrinsic value", "held to expiry, paid intrinsic value"]


def say(rep, t):
    rep.text(textwrap.fill(t, WRAP))


def to_ts(n):
    return pd.Timestamp(np.datetime64(int(n), "D"))


def day_numbers(values):
    return np.asarray(values).astype("datetime64[D]").astype(np.int64)


def intrinsic(S, K, kind):
    return max(S - K, 0.0) if kind == "CE" else max(K - S, 0.0)


def bs_price(S, K, T, sig, kind):
    """Black-Scholes at zero interest rate, never below intrinsic value (row 77's form, without its one-tick floor)."""
    T = max(T, 1 / 365)
    d1 = (np.log(S / K) + sig * sig * T / 2) / (sig * np.sqrt(T))
    d2 = d1 - sig * np.sqrt(T)
    v = S * norm.cdf(d1) - K * norm.cdf(d2) if kind == "CE" else K * norm.cdf(-d2) - S * norm.cdf(-d1)
    return max(float(v), intrinsic(S, K, kind))


# ----------------------------------------------------------------------------- data and one trade
class Market:
    def __init__(self):
        close, vix = r76.load_close(), r76.load_vix()
        self.cal = close.index[(close.index >= "2018-10-01") & (close.index <= LAST) & (close.index.weekday < 5)]
        self.cal_n = day_numbers(self.cal.values)
        ext = pd.bdate_range(self.cal[-1] + pd.Timedelta(days=1), periods=60)
        self.calx_n = np.concatenate([self.cal_n, day_numbers(ext.values)])
        self.close_n = dict(zip(self.cal_n.tolist(), close.reindex(self.cal).values.tolist()))
        ratio = vix / vix.shift(1).rolling(LOOKBACK).mean()
        self.ratio = ratio.reindex(self.cal).values                 # NaN: no India VIX close that day (unclassified)
        self.vix = vix.reindex(self.cal).values
        self.vix_asof = vix.reindex(self.cal, method="ffill").values
        self.pos = {n: j for j, n in enumerate(self.cal_n.tolist())}
        self.entry_js = [j for j, t in enumerate(self.cal) if t >= START]
        p = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                        usecols=["date", "expiry", "strike", "type", "close", "settle", "contracts"])
        d, e = day_numbers(p.date.values), day_numbers(p.expiry.values)
        self.rows = dict(zip(zip(d.tolist(), e.tolist(), p.type.tolist(), p.strike.tolist()),
                             zip(p.close.tolist(), p.settle.tolist(), p.contracts.tolist())))
        self.panel_days = set(d.tolist())
        de = pd.DataFrame({"d": d, "e": e, "strike": p.strike.values})
        self.exps_on = {k: np.sort(g.e.unique()) for k, g in de.groupby("d")}
        self.listed = {k: np.sort(g.strike.unique()) for k, g in de.groupby(["d", "e"])}
        ok = (p.contracts.values > 0) & (p.close.values > 0)
        t = pd.DataFrame({"d": d[ok], "e": e[ok], "type": p.type.values[ok], "strike": p.strike.values[ok]})
        self.traded = {k: np.sort(g.strike.values) for k, g in t.groupby(["d", "e", "type"])}
        self.n_panel_rows, self.n_panel_days = len(p), len(self.panel_days)

    def days_left(self, d, e):
        """Trading days after day d up to and including expiry e (row 50's days_to)."""
        return int(np.searchsorted(self.calx_n, e, "right") - np.searchsorted(self.calx_n, d, "right"))

    def contract(self, d):
        for e in self.exps_on.get(d, []):
            if self.days_left(d, int(e)) >= MIN_LEFT:
                return int(e)
        return None

    def effective(self, e):
        """The trading day an expiry really falls on: the listed date, or the trading day before it on a holiday."""
        return int(self.calx_n[np.searchsorted(self.calx_n, e, "right") - 1])

    def exit_price(self, x, e, kind, K):
        """(price a unit, source, bought back?) for one leg on exit day x, by the registered order of fallbacks.
        e is the listed expiry; the leg is looked up under it and, on a holiday-moved expiry, under the moved date."""
        S_x = self.close_n[x]
        r = self.rows.get((x, e, kind, K))
        ee = self.effective(e)
        if r is None and ee != e:
            r = self.rows.get((x, ee, kind, K))
        e = ee
        if r is not None and r[2] > 0 and r[0] > 0:
            return r[0], "NSE close", True
        if x == e:
            return intrinsic(S_x, K, kind), "expiry day, untraded: intrinsic value", False
        if r is not None and r[1] > 0:
            return r[1], "NSE settlement price", True
        sig = self.vix_asof[self.pos[x]] / 100 * VIX_SKEW
        src = "formula: strike not in the panel" if r is None else "formula: settlement printed as 0"
        return bs_price(S_x, K, (e - x) / 365, sig, kind), src, True

    def trade(self, j, h, structure):
        d = int(self.cal_n[j])
        rec = {"entry": to_ts(d), "hold": h, "structure": structure, "ratio": self.ratio[j], "vix": self.vix[j]}
        if j + h >= len(self.cal_n):
            return rec | {"status": "exit day after 2026-09-30"}
        x = int(self.cal_n[j + h])
        if d not in self.panel_days:
            return rec | {"status": "no option prices that day"}
        e = self.contract(d)
        if e is None:
            return rec | {"status": "no expiry with 4 trading days left"}
        S = self.close_n[d]
        ee = self.effective(e)
        rec.update({"exit": to_ts(x), "expiry": to_ts(ee), "listed_expiry": to_ts(e), "days_left": self.days_left(d, ee),
                    "cal_days": ee - d, "S": S, "S_exit": self.close_n[x]})
        if structure == "straddle":
            ce, pe = self.traded.get((d, e, "CE")), self.traded.get((d, e, "PE"))
            both = np.intersect1d(ce, pe) if ce is not None and pe is not None else np.array([])
            if both.size == 0:
                return rec | {"status": "no strike with both legs traded"}
            K = int(both[np.argmin(np.abs(both - S))])
            lst = self.listed[(d, e)]
            rec["nearest_listed"] = int(lst[np.argmin(np.abs(lst - S))])
            legs = [("CE", K, S), ("PE", K, S)]
        else:
            if not np.isfinite(self.vix[j]):
                return rec | {"status": "no India VIX that day"}
            sig = self.vix[j] / 100 * np.sqrt((ee - d) / 365)
            rec["sigma"] = sig
            legs = []
            for kind, sgn in (("PE", -1), ("CE", 1)):
                ks = self.traded.get((d, e, kind))
                if ks is None or ks.size == 0:
                    return rec | {"status": "a strangle leg had no traded strike"}
                target = S * np.exp(sgn * Z_STRANGLE * sig)
                legs.append((kind, int(ks[np.argmin(np.abs(ks - target))]), target))
        pnl = pre = 0.0
        sides = 0
        for kind, K, target in legs:
            tag = "call" if kind == "CE" else "put"
            p_in = self.rows[(d, e, kind, K)][0]
            if x > ee:
                p_out, src, bb = intrinsic(self.close_n[ee], K, kind), "held to expiry, paid intrinsic value", False
            else:
                p_out, src, bb = self.exit_price(x, e, kind, K)
            rt = costs.option_round_trip(p_in * LOT, p_out * LOT, legs=1)
            n_sides = 1 + int(bb)
            pre += (p_in - p_out) * LOT - rt
            pnl += (p_in - p_out) * LOT - rt - HALF_SPREAD[structure] * LOT * n_sides
            sides += n_sides
            rec.update({f"{tag}_K": K, f"{tag}_target": target, f"{tag}_in": p_in, f"{tag}_out": p_out,
                        f"{tag}_src": src})
        rec.update({"premium": (rec["call_in"] + rec["put_in"]) * LOT, "pnl": pnl, "pnl_before_spread": pre,
                    "spread_sides": sides, "margin": MARGIN * S * LOT, "status": "ok"})
        return rec


# ----------------------------------------------------------------------------- the rule on top of the trades
def build_all(m):
    allt = {}
    for j in m.entry_js:
        for h in HOLDS:
            for st in STRUCTS:
                allt[(j, h, st)] = m.trade(j, h, st)
    return allt


def select_spikes(m, allt, thr, h):
    """The first spike day while no spike trade is open: (entry positions taken, counts of what happened)."""
    taken, c = [], Counter()
    last_exit = None
    for j in m.entry_js:
        if not (m.ratio[j] >= thr):
            continue
        c["spike days"] += 1
        if last_exit is not None and m.cal[j] <= last_exit:
            c["skipped: a spike trade was open"] += 1
            continue
        t = allt[(j, h, "straddle")]
        if t["status"] != "ok":
            c["skipped: " + t["status"]] += 1
            continue
        taken.append(j)
        last_exit = t["exit"]
    return taken, c


def frame(recs, label):
    df = pd.DataFrame(recs)
    if df.empty:
        return df
    df.insert(0, "variant", label)
    df["half"] = np.where(df.entry <= TRAIN_END, "TRAIN", "TEST")
    df["year"] = df.entry.dt.year
    return df.sort_values("entry").reset_index(drop=True)


def run_variants(m, allt):
    out = {}
    base_taken, base_c = select_spikes(m, allt, 1.20, 3)
    for key, label, st, thr, h in VARIANTS:
        if st == "strangle":
            taken, c = base_taken, Counter(base_c)
            recs = [allt[(j, h, st)] for j in taken]
            for r in recs:
                if r["status"] != "ok":
                    c["strangle not priced: " + r["status"]] += 1
            recs = [r for r in recs if r["status"] == "ok"]
        else:
            taken, c = select_spikes(m, allt, thr, h)
            recs = [allt[(j, h, st)] for j in taken]
        ctrl_js = [j for j in m.entry_js if np.isfinite(m.ratio[j]) and m.ratio[j] < thr]
        ctrl_all = [allt[(j, h, st)] for j in ctrl_js]
        ctrl = [r for r in ctrl_all if r["status"] == "ok"]
        c["control days"] = len(ctrl_js)
        c["control days not priced"] = len(ctrl_all) - len(ctrl)
        out[key] = {"label": label, "structure": st, "thr": thr, "hold": h, "spike": frame(recs, key),
                    "control": frame(ctrl, key + " control"), "counts": c}
    return out


def stats(x):
    x = np.asarray(x, float)
    n = len(x)
    if n == 0:
        return 0, np.nan, np.nan
    m = x.mean()
    sd = x.std(ddof=1) if n > 1 else np.nan
    return n, m, (m / (sd / np.sqrt(n)) if n > 1 and sd > 0 else np.nan)


def break_even(df):
    """The half-spread, Rs a unit paid on each leg going in and again coming out, at which the average profit is 0."""
    return df.pnl_before_spread.sum() / (df.spread_sides.sum() * LOT) if len(df) else np.nan


# ----------------------------------------------------------------------------- mechanics check (no profit printed)
def mechanics_check(m, allt, res):
    print("MECHANICS CHECK (no profit figure is printed)")
    print(f"calendar {m.cal[0].date()} .. {m.cal[-1].date()}, {len(m.cal)} weekdays; entry days from {START.date()}: "
          f"{len(m.entry_js)}; unclassified (no VIX): {int(np.isnan(m.ratio[m.entry_js[0]:]).sum())}")
    print(f"panel rows {m.n_panel_rows:,}, panel days {m.n_panel_days}; calendar days missing from panel: "
          f"{[str(m.cal[j].date()) for j in m.entry_js if int(m.cal_n[j]) not in m.panel_days]}")
    ok = [r for r in allt.values() if r["status"] == "ok"]
    st = pd.DataFrame(ok)
    print("statuses over all (day, hold, structure):", dict(Counter(r["status"] for r in allt.values())))
    assert (st.days_left >= 4).all()
    far = st[st.days_left > 9]
    print("contracts more than 9 trading days away (only the monthly before weekly options began 2019-02-11 expected):",
          sorted({str(t.date()) for t in far.entry}))
    print("days left to the contract: ", st.days_left.value_counts().sort_index().to_dict())
    s3 = st[(st.structure == "straddle")]
    assert (s3.call_K == s3.put_K).all()
    dist = (s3.call_K - s3.S).abs()
    print(f"straddle strike - close: max {dist.max():.1f} points; over 50 points: {(dist > 50).sum()}; strike not the "
          f"listed strike nearest the close: {(s3.call_K != s3.nearest_listed).sum()} of {len(s3)}")
    h3 = st[st.hold == 3]
    assert (h3.exit < h3.expiry).all(), "a 3-day hold reached expiry"
    assert (st[st.hold == 1].exit < st[st.hold == 1].expiry).all()
    h5 = st[st.hold == 5]
    print(f"5-day hold: exit after expiry {(h5.exit > h5.expiry).sum()}, exit on expiry day {(h5.exit == h5.expiry).sum()}, "
          f"before {(h5.exit < h5.expiry).sum()}")
    for key, v in res.items():
        sp = v["spike"]
        if len(sp) > 1:
            assert (sp.entry.values[1:] > sp.exit.values[:-1]).all(), f"{key}: overlapping spike trades"
        assert (sp.ratio >= v["thr"]).all() if v["structure"] == "straddle" else True
        assert (v["control"].ratio < v["thr"]).all()
        print(f"{key:10s} spike trades {len(sp):4d} (TRAIN {(sp.half == 'TRAIN').sum()}, TEST {(sp.half == 'TEST').sum()}); "
              f"control trades {len(v['control']):5d}; counts {dict(v['counts'])}")
    sg = st[st.structure == "strangle"]
    off = pd.concat([(sg.put_K - sg.put_target).abs(), (sg.call_K - sg.call_target).abs()])
    print(f"strangle legs over 100 points from target: {(off > 100).sum()} of {len(off)}")
    print("exit sources (all trades):", dict(Counter(list(st.call_src) + list(st.put_src))))
    print("MECHANICS CHECK PASSED")


# ----------------------------------------------------------------------------- report
def roadmap_row():
    for line in (ROOT / "research" / "roadmap.md").read_text().splitlines():
        if line.startswith("| 84 |"):
            return line
    raise SystemExit("row 84 not found in research/roadmap.md")


def ffmt(df, t_cols):
    """Per-column number formats for a table: two decimals for luck-wobbles and ratios, whole rupees otherwise."""
    return tuple(["g"] + [".2f" if c in t_cols else ",.0f" for c in df.columns])


def fmt_rs(x):
    return f"Rs {x:+,.0f}" if np.isfinite(x) else "n/a"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="write results/84_vix_spike.md and results/84_*.csv")
    ap.add_argument("--check", action="store_true", help="mechanics only; prints no profit figure")
    args = ap.parse_args()
    m = Market()
    allt = build_all(m)
    res = run_variants(m, allt)
    if args.check:
        mechanics_check(m, allt, res)
        return

    rep = Report("84_vix_spike", "Row 84 - sell the NIFTY at-the-money straddle after an India VIX spike", save=args.save)
    R = res["registered"]
    sp, ct = R["spike"], R["control"]
    tr, te = sp[sp.half == "TRAIN"], sp[sp.half == "TEST"]
    ctr, cte = ct[ct.half == "TRAIN"], ct[ct.half == "TEST"]
    n_tr, m_tr, t_tr = stats(tr.pnl)
    n_te, m_te, t_te = stats(te.pnl)
    _, mc_tr, _ = stats(ctr.pnl)
    _, mc_te, _ = stats(cte.pnl)
    g1, g2, g3 = m_te > 0, t_te > 2, m_te > mc_te
    passes = bool(g1 and g2 and g3)
    s24 = sp[sp.entry >= SINCE]
    c24 = ct[ct.entry >= SINCE]
    n24, m24, t24 = stats(s24.pnl)
    _, mc24, _ = stats(c24.pnl)
    dd1 = worst_run_rs(sp.pnl.values)
    sz = mclib.size_on_capital(te.pnl.values, te.margin.mean(), record_rs=sp.pnl.values)
    per_month_1lot = te.pnl.sum() / TEST_MONTHS
    worst = sp.loc[sp.pnl.idxmin()]
    w_te = te.loc[te.pnl.idxmin()]
    be = break_even(te)

    fails = [w for w, ok in (("TEST average below zero", g1), (f"TEST luck-wobble {t_te:.2f}, the gate needs 2", g2),
                             ("below the control", g3)) if not ok]
    prefix = "YES (the registered gate passes)" if passes else "NO (" + "; ".join(fails) + ")"
    rep.answer(passes, per_month_1lot * sz["risk_lots"], "month", sz["risk_dd"], prefix=prefix)

    # ---------------------------------------------------------------- plain summary
    say(rep, "What was tested. India VIX is the market's own estimate of how much NIFTY will move over the next month, read "
             "from option prices. When it jumps, options get expensive. The idea: sell options right after the jump, "
             "because fear often fades and the options lose value fast (the 'volatility crush'). A spike day here is a day "
             "when India VIX closes at least 1.20 times its average over the previous 20 trading days. On the first spike "
             "day (while no spike trade is already open) the rule sells one at-the-money straddle at the close: one call "
             "and one put at the strike nearest the index, of the nearest expiry (weekly or monthly) with at least 4 trading days left. "
             "It buys both back at the close 3 trading days later. Prices are NSE's real end-of-day option prices. The "
             "control is the same trade done on every day that was NOT a spike day, to show what selling on an ordinary "
             "day earns.")
    say(rep, f"What happened. TEST half (2023 to 2026-09, the half that decides): {n_te} spike trades, average "
             f"{fmt_rs(m_te)} a lot per trade after cost, luck-wobble (t-stat) {t_te:.2f}; the control averaged "
             f"{fmt_rs(mc_te)} a trade on {len(cte):,} ordinary days. TRAIN half (2019-02 to 2022): {n_tr} spike trades, "
             f"average {fmt_rs(m_tr)}, luck-wobble {t_tr:.2f}; control {fmt_rs(mc_tr)}. Since 2024: {n24} spike trades, "
             f"average {fmt_rs(m24)} (control {fmt_rs(mc24)}). Worst single spike trade: {fmt_rs(worst.pnl)} a lot, "
             f"entered {worst.entry.date()}. Worst losing run over all {len(sp)} spike trades: Rs {dd1:,.0f} a lot.")
    say(rep, f"The gate (all three must hold): TEST average above zero: {'yes' if g1 else 'no'}; luck-wobble above 2: "
             f"{'yes' if g2 else 'no'} ({t_te:.2f}); above the control's average: {'yes' if g3 else 'no'} "
             f"({fmt_rs(m_te)} vs {fmt_rs(mc_te)}). Result: {'PASS' if passes else 'FAIL'}.")
    both_beat = (m_tr > mc_tr) and (m_te > mc_te)
    var_t = {}
    for k, v in res.items():
        q = v["spike"]
        if k != "registered" and len(q):
            var_t[v["label"]] = stats(q[q.half == "TEST"].pnl)[2]
    over2 = [lab for lab, tv in var_t.items() if tv > 2]
    if passes:
        meaning = (f"What it means. The registered test passes on {n_te} TEST trades. That is few, so the next step is a "
                   f"forward paper record before any money.")
    else:
        meaning = (f"What it means. " + ("The spike trade earned more than the ordinary-day trade in both halves, but "
                   if both_beat else "") + f"its average is small next to its swings: with {n_te} TEST trades the "
                   f"luck-wobble is {t_te:.2f}, well short of the 2 the row asked for. On this evidence the effect cannot be "
                   f"told apart from luck, and row 84 closes as FAIL.")
    if over2:
        meaning += (f" Of the variants the row names (reported, not graded), {len(over2)} clear 2 in TEST ("
                    f"{'; '.join(over2)}); the variants section shows why that is not evidence for them.")
    say(rep, meaning)
    say(rep, f"How much to trust it. The TEST half has only {n_te} spike trades. Under about 50 trades an average is closer "
             f"to an anecdote than a measurement (GLOSSARY.md, 'n / count'): one or two big days can swing it.")
    say(rep, "Words used here, in short (full list in GLOSSARY.md): a straddle is a call and a put at the same strike; a "
             "strangle is a put below and a call above the index; at-the-money means the strike nearest the index; the "
             "luck-wobble (t-stat) is the average divided by how much the average would wobble from luck alone, and above "
             "2 is hard to get by chance; the worst run is the largest fall of the running rupee total from a high point "
             "to a later low; the half-spread is the cost of crossing half the gap between the buy and sell quotes.")

    rep.h("The row as registered (research/roadmap.md, printed verbatim)")
    rep.text("```\n" + roadmap_row() + "\n```")
    rep.h("How the script reads the row")
    rep.text("```\n" + CONVENTIONS + "\n```")

    # ---------------------------------------------------------------- data and spike counts
    rep.h("The data, and how many spike days there were")
    n_uncl = int(np.isnan(m.ratio[m.entry_js[0]:]).sum())
    missing = [str(m.cal[j].date()) for j in m.entry_js if int(m.cal_n[j]) not in m.panel_days]
    say(rep, f"Option prices: data/options/nifty_daily_panel.csv.gz, NSE's end-of-day file, {m.n_panel_rows:,} contract rows "
             f"on {m.n_panel_days:,} days from 2019-02-01 to 2026-09-30 (it keeps strikes within 8% of each day's index). "
             f"Index: official NIFTY closes (row 76's load_close). India VIX: data/INDIA VIX_yahoo_daily.csv. Trading days "
             f"from 2019-02-01: {len(m.entry_js):,}; of these {n_uncl} have no India VIX close on file and are left "
             f"unclassified. Trading days the option file lacks: {', '.join(missing) if missing else 'none'}.")
    yrs = sorted({m.cal[j].year for j in m.entry_js})
    rows = []
    for y in yrs:
        js = [j for j in m.entry_js if m.cal[j].year == y]
        r = m.ratio[js]
        spike = r >= 1.20
        prev = np.concatenate([[m.ratio[js[0] - 1] >= 1.20], spike[:-1]])
        rows.append({"year": y, "trading days": len(js), "no VIX close (unclassified)": int(np.isnan(r).sum()),
                     "spike days": int(spike.sum()), "separate spikes (first day of a run)": int((spike & ~prev).sum()),
                     "spike trades taken": int((sp.year == y).sum()),
                     "spike days at 1.10": int((r >= 1.10).sum()), "spike days at 1.30": int((r >= 1.30).sum()),
                     "control days": int((ct.year == y).sum())})
    yc = pd.DataFrame(rows).set_index("year")
    c = R["counts"]
    say(rep, "One row is a calendar year. Columns: trading days; days with no India VIX close; spike days (ratio at least "
             "1.20); separate spikes (a spike day whose previous day was not one); spike trades the rule took; spike days at "
             "the reported thresholds 1.10 and 1.30; control days (ordinary days the same trade was priced on).")
    rep.table(yc, floatfmt=".0f")
    skipped = {k: v for k, v in c.items() if k.startswith("skipped")}
    say(rep, f"What this table says: there were {int(yc['spike days'].sum())} spike days in all, but they bunch together, "
             f"so the rule took {len(sp)} trades. Spike days not traded: "
             + ("; ".join(f"{k.replace('skipped: ', '')} {v}" for k, v in skipped.items()) if skipped else "none")
             + f". Busiest year: {yc['spike days'].idxmax()} ({int(yc['spike days'].max())} spike days).")

    # ---------------------------------------------------------------- the graded result
    rep.h("The registered trade against its control, after cost")
    rows = []
    for name, a, b in (("TRAIN 2019-02 to 2022", tr, ctr), ("TEST 2023 to 2026-09 (decides)", te, cte),
                       ("since 2024", s24, c24), ("whole record", sp, ct)):
        n, mm, tt = stats(a.pnl)
        nc, mc, _ = stats(b.pnl)
        rows.append({"period": name, "spike trades": n, "won": mclib.of((a.pnl > 0).sum(), n),
                     "premium collected a lot, Rs": a.premium.mean(), "profit a trade, Rs": mm, "luck-wobble (t)": tt,
                     "worst trade, Rs": a.pnl.min() if n else np.nan, "control trades": nc,
                     "control profit a trade, Rs": mc, "spike minus control, Rs": mm - mc})
    say(rep, "One row is a period. Rupees are per lot of 65 after the discount broker charges and the half-spread. 'Control' is the same "
             "trade entered on every ordinary (non-spike) day; its trades overlap, so no luck-wobble is shown for it.")
    main_t = pd.DataFrame(rows).set_index("period")
    rep.table(main_t, floatfmt=ffmt(main_t, ["luck-wobble (t)"]))
    se_te = te.pnl.std(ddof=1) / np.sqrt(n_te) if n_te > 1 else np.nan
    say(rep, f"What this table says: in TEST the spike trade made {fmt_rs(m_te)} a trade against {fmt_rs(mc_te)} for the "
             f"control, a gap of {fmt_rs(m_te - mc_te)}. The spike average's own luck-wobble is about Rs {se_te:,.0f}, so the "
             f"gap is {(m_te - mc_te) / se_te:.1f} wobbles. It won {mclib.of((te.pnl > 0).sum(), n_te)} TEST trades. "
             f"Break-even half-spread on TEST: Rs {be:.2f} a unit (the rule pays Rs 0.10); above that, the TEST average "
             f"turns negative. One trade weighs a lot here: the worst TEST trade ({w_te.entry.date()}, {fmt_rs(w_te.pnl)}) "
             f"alone moves the TEST average by Rs {abs(w_te.pnl) / n_te:,.0f} a trade.")

    # ---------------------------------------------------------------- by year
    rep.h("Year by year")
    rows = []
    for y in yrs:
        a, b = sp[sp.year == y], ct[ct.year == y]
        rows.append({"year": y, "spike trades": len(a), "won": mclib.of((a.pnl > 0).sum(), len(a)) if len(a) else "-",
                     "profit a trade, Rs": a.pnl.mean() if len(a) else np.nan, "year total, Rs": a.pnl.sum(),
                     "control trades": len(b), "control profit a trade, Rs": b.pnl.mean() if len(b) else np.nan})
    yr = pd.DataFrame(rows).set_index("year")
    say(rep, "One row is a calendar year of spike trades (one lot). The control columns are the same trade on that year's "
             "ordinary days.")
    rep.table(yr, floatfmt=",.0f")
    pos = int((yr["year total, Rs"] > 0).sum())
    say(rep, f"What this table says: spike trades made money in {pos} of {int((yr['spike trades'] > 0).sum())} years that had "
             f"any. Best year {yr['year total, Rs'].idxmax()} ({fmt_rs(yr['year total, Rs'].max())}), worst year "
             f"{yr['year total, Rs'].idxmin()} ({fmt_rs(yr['year total, Rs'].min())}). Since 2024: {n24} trades, "
             f"{fmt_rs(s24.pnl.sum())} in total, {fmt_rs(m24)} a trade (control {fmt_rs(mc24)}). Inside TEST, "
             f"{te.year.max()} alone made {fmt_rs(te[te.year == te.year.max()].pnl.sum())} on "
             f"{int((te.year == te.year.max()).sum())} trades; the earlier TEST years together made "
             f"{fmt_rs(te[te.year < te.year.max()].pnl.sum())} on {int((te.year < te.year.max()).sum())} trades.")

    # ---------------------------------------------------------------- worst trades and runs
    rep.h("The worst trades and the worst run")
    w = sp.nsmallest(5, "pnl")
    w = pd.DataFrame({"entry": w.entry.dt.date, "exit": w.exit.dt.date, "India VIX": w.vix, "VIX / 20-day average": w.ratio,
                      "strike": w.call_K, "index at entry": w.S, "index at exit": w.S_exit,
                      "premium collected, Rs": w.premium, "profit, Rs": w.pnl}).set_index("entry")
    say(rep, "One row is one of the five worst spike trades (one lot): dates, India VIX and its ratio to the 20-day average on "
             "the entry day, the strike, the index at entry and exit, the premium taken in and the result after cost.")
    rep.table(w, floatfmt=",.2f")
    dd_te = worst_run_rs(te.pnl.values)
    say(rep, f"What this table says: the worst trade lost Rs {-worst.pnl:,.0f} a lot, "
             f"{-worst.pnl / worst.premium:.1f} times the premium it collected. The worst losing run, adding trades up in "
             f"date order, was Rs {dd1:,.0f} a lot over the whole record and Rs {dd_te:,.0f} within TEST.")

    # ---------------------------------------------------------------- exit prices
    rep.h("How the buybacks were priced")
    rows = []
    for key, v in res.items():
        d = v["spike"]
        cnt = Counter(list(d.call_src) + list(d.put_src)) if len(d) else Counter()
        rows.append({"variant": v["label"], "legs": sum(cnt.values()), **{s: cnt.get(s, 0) for s in SOURCES}})
    d = R["control"]
    cnt = Counter(list(d.call_src) + list(d.put_src))
    rows.append({"variant": "control of the registered trade", "legs": sum(cnt.values()), **{s: cnt.get(s, 0) for s in SOURCES}})
    src = pd.DataFrame(rows).set_index("variant")
    say(rep, "One row is a variant (spike trades only, plus the registered trade's control); the columns count option legs by "
             "how their exit price was found: NSE's closing price (the leg traded), NSE's settlement price (it did not trade), "
             "the Black-Scholes formula (the strike was not stored that day, or its settlement was printed as 0), or intrinsic "
             "value at expiry.")
    rep.table(src, floatfmt=".0f")
    reg = src.loc[R["label"]]
    say(rep, f"What this table says: for the registered trade {int(reg['NSE close'])} of {int(reg['legs'])} legs were bought "
             f"back at a real closing price, {int(reg['NSE settlement price'])} at the settlement price and "
             f"{int(reg['formula: strike not in the panel'] + reg['formula: settlement printed as 0'])} by the formula.")

    # ---------------------------------------------------------------- sizing
    rep.h("What it would mean on the test capital")
    say(rep, f"Margin is assumed at {mclib.MARGIN_PCT:.0f}% of contract value per straddle lot (about Rs {te.margin.mean():,.0f} "
             f"in TEST), not a SPAN run. Profit a month = the TEST total divided by {TEST_MONTHS} months; the worst run is over "
             f"all spike trades.")
    mclib.sizing_table(rep, sz, per_month_1lot, "month")

    # ---------------------------------------------------------------- variants
    rep.h("Reported, not graded: the variants the row names")
    rows = []
    for key, v in res.items():
        a, b = v["spike"], v["control"]
        if a.empty:
            continue
        A_tr, A_te, B_te = a[a.half == "TRAIN"], a[a.half == "TEST"], b[b.half == "TEST"]
        n1, m1, t1 = stats(A_tr.pnl)
        n2, m2, t2 = stats(A_te.pnl)
        n3, m3, _ = stats(a[a.entry >= SINCE].pnl)
        rows.append({"variant": v["label"], "TRAIN trades": n1, "TRAIN profit a trade, Rs": m1, "TRAIN t": t1,
                     "TEST trades": n2, "TEST profit a trade, Rs": m2, "TEST t": t2,
                     "TEST control profit a trade, Rs": B_te.pnl.mean(), "since 2024 trades": n3,
                     "since 2024 profit a trade, Rs": m3, "worst trade, Rs": a.pnl.min(),
                     "worst run, Rs": worst_run_rs(a.pnl.values), "TEST break-even half-spread, Rs a unit": break_even(A_te)})
    var = pd.DataFrame(rows).set_index("variant")
    say(rep, "One row is a variant: the registered trade first, then each change the row names, one at a time. Each variant "
             "has its own control (the same changed trade on that variant's ordinary days). These are shown for context: none "
             "of them is graded, and picking the best-looking one now would be choosing after seeing the answer.")
    rep.table(var, floatfmt=ffmt(var, ["TRAIN t", "TEST t", "TEST break-even half-spread, Rs a unit"]))
    sg = res["strangle"]["spike"]
    off = pd.concat([(sg.put_K - sg.put_target).abs(), (sg.call_K - sg.call_target).abs()]) if len(sg) else pd.Series([])
    best = var["TEST t"].drop(R["label"]).idxmax() if len(var) > 1 else None
    held = [v["label"] for k, v in res.items() if len(v["spike"]) and (v["spike"].entry == w_te.entry).any()]
    notheld = [v["label"] for k, v in res.items() if len(v["spike"]) and not (v["spike"].entry == w_te.entry).any()]
    say(rep, f"What this table says: the variant with the highest TEST luck-wobble is '{best}' at "
             f"{var.loc[best, 'TEST t']:.2f} ({fmt_rs(var.loc[best, 'TEST profit a trade, Rs'])} a trade against "
             f"{fmt_rs(var.loc[best, 'TEST control profit a trade, Rs'])} for its control). Read that with care. The "
             f"registered trade's worst TEST day was {w_te.entry.date()} ({fmt_rs(w_te.pnl)}). Variants that also sold the "
             f"straddle or strangle that day: {'; '.join(held)}. Variants that did not (a trade was already open, or the day "
             f"did not reach their threshold): {'; '.join(notheld)}. With so few trades, whether a rule happens to sell on one "
             f"bad day can decide its luck-wobble, so a variant that looks better here is not evidence for its setting; it "
             f"would need its own registered test on new data. Strangle legs more than 100 points from their 1.5-sigma "
             f"target: {int((off > 100).sum())} of {len(off)}.")

    # ---------------------------------------------------------------- limits
    rep.h("Known limits")
    say(rep, "1. Few trades. Spikes are rare and come in clusters, so each half holds only a few dozen trades at most; one crash "
             "week can decide a half. 2. Prices are NSE's daily closing prices (an average of the last 30 minutes), not "
             "quotes a trader was filled at; the half-spread is the project's measured figure for at-the-money weekly "
             "options in calm conditions, and spreads widen on exactly the days a spike happens. 3. Margin is an assumed "
             "13% of contract value; on spike days brokers often ask for more. 4. Buybacks of strikes the file did not store "
             "use a formula, counted above. 5. The control's trades overlap (a new one every day), so it has no honest "
             "luck-wobble; it is a yardstick, not a test.")

    if args.save:
        allv = pd.concat([v["spike"] for v in res.values() if len(v["spike"])], ignore_index=True)
        allv.to_csv(mclib.RESULTS / "84_trades.csv", index=False)
        daily = frame([r for r in allt.values() if r["status"] == "ok"], "every day")
        daily["spike_1.20"] = daily.ratio >= 1.20
        daily.to_csv(mclib.RESULTS / "84_daily.csv", index=False)
        say(rep, "Files: results/84_trades.csv (every spike trade of every variant, one row each), results/84_daily.csv "
                 "(the trade priced on every day, all holds and both structures: the controls are built from it).")
    rep.save()


if __name__ == "__main__":
    main()
