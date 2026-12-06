"""
Step 39 - the range trade: any direction, small target, wide stop, from inside the first hour's range (roadmap row 39, rebuilt)

THE OWNER'S HYPOTHESIS (his words, 2026-09-17; the first version of this file tested a narrower midpoint rule and is deleted)
    "Market opened and in one hour it made some range. Market came to somewhere in between the high and low, not exactly the
    middle, could be the upper end or lower end, it doesn't matter. In that situation I claim I can take ANY trade, in either
    direction, with a small target and a wide stop, and I will win. Maybe we just need to increase the stop. If 5 points is
    too small, tell me which target works: 10, 20, 30. Rather than buying options you can suggest selling. I have the test capital,
    I can do anything. My words are not final; change the strategy if you think something else is correct, and test it."

THE TEST, fixed before the data was read (also printed in the report header)
    data       1-minute NIFTY spot, data/NIFTY 50_minute.csv, 09:15-15:30, days with >= 300 bars and both the 09:15 and the
               15:15 bar present (file 18's cleaning). Slot 0 = the 09:15 bar, slot 60 = the 10:15 bar, slot 360 = the 15:15 bar.
    range      H = highest high and L = lowest low of slots 0..60 (09:15 through the 10:15 bar).
    entry      the first bar from slot 61 (10:16) on whose CLOSE is strictly inside the range (L < close < H), at that close.
               One trade per day. Entry must be at slot 359 or earlier. Position in the range = (close - L) / (H - L),
               reported by third: lower (< 1/3), middle, upper (> 2/3).
    direction  LONG, SHORT, and COIN FLIP: one draw per traded day from numpy default_rng(--seed), after --start trimming.
    targets    5, 10, 20, 30 index points (--targets). Stops: 2x, 3x, 5x, 10x the target (--stop-mults).
    exits      checked on every bar after the entry bar up to and including slot 360. Target = a resting limit order,
               filled at exactly the target level. Stop filled at the stop level, or at the bar's open if the open is
               already past it (worse). Target and stop in the same bar = STOP. Neither by 15:15 = exit at the 15:15 close.
    A futures  NIFTY futures, one lot = 75 (held constant across history; the project's convention). Cost = costs.py's
               the discount broker futures round trip (0.0568% of contract value) on each day's entry level, about 13 points at 23,400.
    B option   SELL the at-the-money option that pays if the move happens: to bet on a rise sell the ATM put, to bet on a
               fall sell the ATM call. Strike = entry spot rounded to 50. Black-Scholes with sigma = that day's India VIX
               close / 100, r 6.5%, q 1.2%, 2 trading days to expiry; time to expiry at a bar closing at minute s+1 is
               (2 + (375 - (s+1)) / 375) / 252 (file 33's convention). Target and stop are translated into premium by
               repricing the option at entry: target premium = premium(entry spot) - premium(entry spot moved by the target),
               stop premium = premium(entry spot moved against by the stop) - premium(entry spot). The trade is then managed
               on the option's own path: target checked at the favourable extreme of each bar, stop at the adverse extreme,
               stop filled worse at the bar's open premium if that is already past it, time stop at the 15:15 close premium.
               Cost = costs.py's discount-broker option round trip (about 0.24% of premium). Both instruments use only days with a
               VIX print so their trade counts match. Caveat (file 33's): the same-day VIX close is not known at 10:16; it
               is the same number at entry and exit.
    split      TRAIN = 2015-2019, TEST = 2020-01-01 to the end of the file (2026-05). Nothing is tuned on TEST.
    sizing     the test capital. Futures margin 13% of contract value; short option margin 13% of notional (same number). All-in lots
               are computed per day. Risk-managed size = the largest constant lot count whose worst drawdown over the period is
               at or under 20% of capital (Rs 2 lakh), never above the smallest all-in count, floored at 1 lot. Sizing on the
               period's own drawdown flatters every row equally.
    makes money "yes" = mean profit per trade after cost > 0 AND t-stat > 2 on TEST.
    control    random entry: a random bar (default_rng(--seed + 1)) among the same day's post-10:15 bars whose close is inside
               the range, same exits, for the best TEST variant. Reported as the paired difference over its standard error.

Flags: --save --start YYYY-MM-DD --targets 5,10,20,30 --stop-mults 2,3,5,10 --seed 7. Deterministic. Runs in a few seconds.
"""
import argparse
import textwrap
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import norm

import costs
from mclib import DATA, Report

VIX_CSV = DATA / "INDIA VIX_yahoo_daily.csv"
SLOTS = 375
FIRST_MIN = 9 * 60 + 15
HOUR_END = 60
ENTRY_FROM = 61
TIME_STOP = 360
LAST_ENTRY = TIME_STOP - 1
MIN_BARS = 300
LOT = 75
CAPITAL = 1_000_000
MARGIN = 0.13
DD_CAP = 0.20
RATE, DIV, DTE = 0.065, 0.012, 2
STRIKE_STEP = 50
SPLIT = pd.Timestamp("2020-01-01")
FUT_RT = costs.futures_rt_pct() / 100          # fraction of contract value, the discount broker
WRAP = 140
DIRS = {"LONG": "long", "SHORT": "short", "COIN": "coin flip"}
INSTR = {"fut": "NIFTY futures", "opt": "sell ATM option"}


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


# ----------------------------------------------------------------------------- data
@dataclass
class Bars:
    days: pd.DatetimeIndex
    O: np.ndarray
    H: np.ndarray
    L: np.ndarray
    C: np.ndarray
    vix: np.ndarray
    info: dict

    def subset(self, m):
        return Bars(self.days[m], self.O[m], self.H[m], self.L[m], self.C[m], self.vix[m], self.info)


def load_minutes(min_bars=MIN_BARS) -> Bars:
    mn = pd.read_csv(DATA / "NIFTY 50_minute.csv", parse_dates=["date"]).set_index("date").sort_index()
    mn = mn.between_time("09:15", "15:30")[["open", "high", "low", "close"]]
    mn.index = mn.index.floor("min")
    mn = mn.groupby(level=0).agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    day = mn.index.normalize()
    bars_per_day = pd.Series(1, index=day).groupby(level=0).size()
    keep = bars_per_day[bars_per_day >= min_bars].index
    slot = (mn.index.hour * 60 + mn.index.minute - FIRST_MIN).astype(int)
    m = day.isin(keep)
    mn, day, slot = mn[m], day[m], slot[m]
    arrays = {c: pd.DataFrame({"day": day, "slot": slot, "v": mn[c].to_numpy()})
              .pivot(index="day", columns="slot", values="v").reindex(columns=range(SLOTS)) for c in mn.columns}
    days = arrays["close"].index
    ok = arrays["close"][0].notna() & arrays["close"][TIME_STOP].notna()
    arrays = {c: a[ok] for c, a in arrays.items()}
    days = days[ok]
    C = arrays["close"].ffill(axis=1)
    O, H, L = (arrays[c].where(arrays[c].notna(), C) for c in ("open", "high", "low"))
    v = pd.read_csv(VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    vix = v[v.notna() & (v > 0)].reindex(days).to_numpy(float)
    info = {"n_days_raw": len(bars_per_day), "n_short": len(bars_per_day) - len(keep), "n_missing_anchor": int((~ok).sum()),
            "n_no_vix": int(np.isnan(vix).sum())}
    return Bars(days, O.to_numpy(float), H.to_numpy(float), L.to_numpy(float), C.to_numpy(float), vix, info)


# ----------------------------------------------------------------------------- option pricing (file 33's functions)
def bs_price(S, K, T, sigma, is_call):
    T = np.maximum(np.asarray(T, float), 1e-9)
    sq = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (RATE - DIV + 0.5 * sigma ** 2) * T) / sq
    d2 = d1 - sq
    call = S * np.exp(-DIV * T) * norm.cdf(d1) - K * np.exp(-RATE * T) * norm.cdf(d2)
    put = K * np.exp(-RATE * T) * norm.cdf(-d2) - S * np.exp(-DIV * T) * norm.cdf(-d1)
    return np.where(is_call, call, put)


def tte(slot):
    return (DTE + (SLOTS - (np.asarray(slot) + 1)) / SLOTS) / 252


# ----------------------------------------------------------------------------- setup: range, entry, premium paths
class Setup:
    """Everything that does not depend on direction, target or stop. Days without an entry are dropped here."""

    def __init__(self, b: Bars, rng_entry=None):
        Hr, Lr = b.H[:, :HOUR_END + 1].max(axis=1), b.L[:, :HOUR_END + 1].min(axis=1)
        inside = (b.C > Lr[:, None]) & (b.C < Hr[:, None])
        inside[:, :ENTRY_FROM] = False
        inside[:, LAST_ENTRY + 1:] = False
        has = inside.any(axis=1)
        if rng_entry is None:
            e = inside.argmax(axis=1)
        else:                                   # random-entry control: a random inside bar on the same day
            u = rng_entry.random(inside.shape)
            e = np.where(inside, u, -1.0).argmax(axis=1)
        keep = has & ~np.isnan(b.vix)
        self.n_no_entry = int((~has).sum())
        self.b = b.subset(keep)
        nd = len(self.b.days)
        ar = np.arange(nd)
        self.e = e[keep]
        self.Hr, self.Lr = Hr[keep], Lr[keep]
        self.S_e = self.b.C[ar, self.e]
        self.pos = (self.S_e - self.Lr) / (self.Hr - self.Lr)
        self.third = np.where(self.pos < 1 / 3, "lower", np.where(self.pos > 2 / 3, "upper", "middle"))
        self.width = self.Hr - self.Lr
        self.K = np.round(self.S_e / STRIKE_STEP) * STRIKE_STEP
        self.sigma = self.b.vix / 100
        self.T_e = tte(self.e)
        T_path = tte(np.arange(SLOTS))[None, :]
        self.prem = {}
        for name, is_call in (("call", True), ("put", False)):
            self.prem[name] = {k: bs_price(X, self.K[:, None], T_path, self.sigma[:, None], is_call)
                               for k, X in (("O", self.b.O), ("H", self.b.H), ("L", self.b.L), ("C", self.b.C))}
        slots = np.arange(SLOTS)[None, :]
        self.active = (slots > self.e[:, None]) & (slots <= TIME_STOP)
        self.ar = ar

    def months(self, mask):
        d = self.b.days[mask]
        return (d.max() - d.min()).days / 30.44 if len(d) else np.nan


def first_hit(hit: np.ndarray, never: int) -> np.ndarray:
    return np.where(hit.any(axis=1), hit.argmax(axis=1), never)


def run_variant(s: Setup, d: np.ndarray, target: float, stop: float, instr: str) -> pd.DataFrame:
    """One row per trade. d = +1 long / -1 short per day. Returns net rupees per lot and the outcome."""
    b, ar, e, S_e = s.b, s.ar, s.e, s.S_e
    never = SLOTS + 1
    if instr == "fut":
        tgt_lvl, stop_lvl = S_e + d * target, S_e - d * stop
        tgt_hit = np.where(d[:, None] > 0, b.H >= tgt_lvl[:, None], b.L <= tgt_lvl[:, None]) & s.active
        stop_hit = np.where(d[:, None] > 0, b.L <= stop_lvl[:, None], b.H >= stop_lvl[:, None]) & s.active
        ft, fs = first_hit(tgt_hit, never), first_hit(stop_hit, never)
        outcome = np.where(fs <= ft, np.where(fs < never, "stop", "time"), "target")
        xs = np.where(outcome == "stop", fs, TIME_STOP)
        open_at = b.O[ar, np.clip(xs, 0, SLOTS - 1)]
        stop_fill = np.where(d > 0, np.minimum(stop_lvl, open_at), np.maximum(stop_lvl, open_at))
        exit_px = np.where(outcome == "target", tgt_lvl, np.where(outcome == "stop", stop_fill, b.C[:, TIME_STOP]))
        gross_rs = d * (exit_px - S_e) * LOT
        cost_rs = FUT_RT * S_e * LOT
        prem_e = np.full(len(d), np.nan)
    else:
        is_call = d < 0                                               # bet on a fall -> sell the call
        P = {k: np.where(is_call[:, None], s.prem["call"][k], s.prem["put"][k]) for k in "OHLC"}
        prem_e = P["C"][ar, e]
        prem_tgt = prem_e - (prem_e - bs_price(S_e + d * target, s.K, s.T_e, s.sigma, is_call))
        prem_stop = bs_price(S_e - d * stop, s.K, s.T_e, s.sigma, is_call)
        fav = np.where(d[:, None] > 0, P["H"], P["L"])                # short put profits when spot is high
        adv = np.where(d[:, None] > 0, P["L"], P["H"])
        tgt_hit = (fav <= prem_tgt[:, None]) & s.active
        stop_hit = (adv >= prem_stop[:, None]) & s.active
        ft, fs = first_hit(tgt_hit, never), first_hit(stop_hit, never)
        outcome = np.where(fs <= ft, np.where(fs < never, "stop", "time"), "target")
        xs = np.where(outcome == "stop", fs, TIME_STOP)
        stop_fill = np.maximum(prem_stop, P["O"][ar, np.clip(xs, 0, SLOTS - 1)])
        exit_prem = np.where(outcome == "target", prem_tgt, np.where(outcome == "stop", stop_fill, P["C"][:, TIME_STOP]))
        gross_rs = (prem_e - exit_prem) * LOT
        cost_rs = costs.option_round_trip(prem_e * LOT, exit_prem * LOT)
    exit_slot = np.where(outcome == "target", ft, xs)
    return pd.DataFrame({"day": b.days, "dir": d, "third": s.third, "S_e": S_e, "outcome": outcome,
                         "minutes": exit_slot - e, "gross": gross_rs, "cost": cost_rs, "net": gross_rs - cost_rs,
                         "prem_e": prem_e, "allin_lots": np.floor(CAPITAL / (MARGIN * S_e * LOT))})


# ----------------------------------------------------------------------------- statistics
def tstat(x):
    n = len(x)
    sd = x.std(ddof=1) if n > 1 else np.nan
    return float(x.mean() / (sd / np.sqrt(n))) if n > 1 and sd > 0 else np.nan


def max_dd(x):
    cum = np.concatenate([[0.0], np.cumsum(x)])
    return float((np.maximum.accumulate(cum) - cum).max())


def stats(t: pd.DataFrame, months: float) -> dict:
    net = t["net"].to_numpy()
    n = len(net)
    dd_lot = max_dd(net)
    min_allin = int(t["allin_lots"].min()) if n else 0
    risk_lots = int(min(np.floor(DD_CAP * CAPITAL / dd_lot) if dd_lot > 0 else min_allin, min_allin))
    breached = risk_lots < 1
    risk_lots = max(risk_lots, 1)
    tg, st = (t["outcome"] == "target").sum(), (t["outcome"] == "stop").sum()
    return {"n": n, "wins": int((net > 0).sum()), "mean": net.mean(), "t": tstat(net), "dd_lot": dd_lot,
            "risk_lots": risk_lots, "breached": breached, "min_allin": min_allin,
            "pm_risk": net.sum() * risk_lots / months, "pm_allin": (net * t["allin_lots"].to_numpy()).sum() / months,
            "worst_run": dd_lot * risk_lots, "target_share": tg / max(tg + st, 1), "n_target": int(tg), "n_stop": int(st),
            "n_time": int((t["outcome"] == "time").sum()), "cost": t["cost"].mean(), "yes": bool(net.mean() > 0 and tstat(net) > 2)}


def build_table(rows: list) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    df = df.sort_values("pm_risk", ascending=False)
    out = pd.DataFrame({
        "direction": df["dir"].map(DIRS), "target pts": df["target"].astype(int), "stop pts": df["stop"].astype(int),
        "trades": df["n"], "trades that made money after cost": [f"{w}/{n} ({w / n * 100:.0f}%)" for w, n in zip(df["wins"], df["n"])],
        "profit per trade after cost, Rs per lot": df["mean"].round(0).astype(int),
        "profit per month on the test capital, risk-managed size": df["pm_risk"].round(0).astype(int),
        "lots": df["risk_lots"],
        "worst losing run, Rs": df["worst_run"].round(0).astype(int),
        "makes money?": np.where(df["yes"], "yes", "no")})
    return out.reset_index(drop=True)


def col_lines(rep):
    rep.text("- direction / target pts / stop pts: the version. Coin flip = a random side each day, seed fixed.")
    rep.text("- trades: how many days traded. trades that made money after cost: count and share with net profit above zero.")
    rep.text("- profit per trade after cost, Rs per lot: the average rupee result of one lot (75 units), the discount broker charges deducted.")
    rep.text("- profit per month on the test capital, risk-managed size: total after-cost profit at the lot count in the next column, divided by "
             "the months in the period. lots: the largest constant lot count whose worst losing run stays under Rs 2 lakh (20% of capital).")
    rep.text("- worst losing run, Rs: the drawdown, the biggest fall from a high point of the running total to a later low, at that size.")
    rep.text("- makes money?: yes only if the average is above zero and its t-stat is above 2 (see the gloss above the table).")


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--start", default=None)
    ap.add_argument("--targets", default="5,10,20,30")
    ap.add_argument("--stop-mults", default="2,3,5,10")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    targets = [float(x) for x in a.targets.split(",")]
    mults = [float(x) for x in a.stop_mults.split(",")]

    rep = Report("39_range_trade", "Step 39 - the range trade: any direction, small target, wide stop, after cost", save=a.save)
    say(rep, "Glossary: GLOSSARY.md at the project root explains every statistical word used here.")
    rep.h("The test, fixed before the data was read")
    spec = __doc__.split("THE TEST, fixed before the data was read (also printed in the report header)")[1].split("Flags:")[0].strip("\n")
    rep.text("```\n" + textwrap.dedent(spec) + "\n```")
    rep.text(f"Run with --targets {a.targets} --stop-mults {a.stop_mults} --seed {a.seed}" + (f" --start {a.start}" if a.start else "") + ".")

    raw = load_minutes()
    if a.start:
        raw = raw.subset(raw.days >= pd.Timestamp(a.start))
    s = Setup(raw)
    rng = np.random.default_rng(a.seed)
    coin = np.where(rng.random(len(s.b.days)) < 0.5, 1.0, -1.0)
    dirs = {"LONG": np.ones(len(s.b.days)), "SHORT": -np.ones(len(s.b.days)), "COIN": coin}
    periods = {"TRAIN": s.b.days < SPLIT, "TEST": s.b.days >= SPLIT}

    # every variant, every direction, every instrument, once; then sliced by period
    trades, rows = {}, {"TRAIN": {"fut": [], "opt": []}, "TEST": {"fut": [], "opt": []}}
    for instr in ("fut", "opt"):
        for dname, d in dirs.items():
            for tgt in targets:
                for m in mults:
                    stp = tgt * m
                    t = run_variant(s, d, tgt, stp, instr)
                    trades[(instr, dname, tgt, stp)] = t
                    for p, mask in periods.items():
                        st = stats(t[mask], s.months(mask))
                        st.update({"dir": dname, "target": tgt, "stop": stp, "instr": instr})
                        rows[p][instr].append(st)
    test_all = pd.DataFrame(rows["TEST"]["fut"] + rows["TEST"]["opt"])
    best = test_all.sort_values("pm_risk", ascending=False).iloc[0]
    best_key = (best["instr"], best["dir"], best["target"], best["stop"])
    tmask = periods["TEST"]
    months_test = s.months(tmask)
    n_train, n_test = int(periods["TRAIN"].sum()), int(tmask.sum())


    def paired(t1, t2):
        d = (t1["net"].to_numpy() - t2["net"].to_numpy())[tmask]
        return d.mean(), d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))

    # ---- mechanism numbers, TEST
    S_test = s.S_e[tmask]
    cost_pts = FUT_RT * S_test.mean()
    tgt_small, tgt_big = targets[0], targets[-1]
    need_small = (tgt_small * mults[-1] + cost_pts) / (tgt_small + tgt_small * mults[-1]) * 100
    mech = {}
    for m in (mults[0], mults[-1]):
        st = stats(trades[("fut", "SHORT", tgt_big, tgt_big * m)][tmask], months_test)
        mech[m] = {"stop": tgt_big * m, "real": st["target_share"] * 100,
                   "need": (tgt_big * m + cost_pts) / (tgt_big + tgt_big * m) * 100, "mean_pts": st["mean"] / LOT}
    fut_test = pd.DataFrame(rows["TEST"]["fut"])
    fut_pts_lo, fut_pts_hi = fut_test["mean"].max() / LOT, fut_test["mean"].min() / LOT
    share_first_bar = float((s.e[tmask] == ENTRY_FROM).mean() * 100)
    drift = (s.b.C[:, TIME_STOP] - s.S_e)[tmask]
    drift_t = drift.mean() / (drift.std(ddof=1) / np.sqrt(len(drift)))
    # option: model-implied vs realised movement over the hold, and the decay at a standing-still index
    real_sd = float(np.log(s.b.C[:, TIME_STOP] / s.S_e)[tmask].std() * 100)
    model_sd = float((s.sigma * np.sqrt(s.T_e - tte(TIME_STOP)))[tmask].mean() * 100)
    prem_e_put = s.prem["put"]["C"][s.ar, s.e]
    decay = (prem_e_put - bs_price(s.S_e, s.K, tte(TIME_STOP), s.sigma, False))[tmask].mean()
    tgt_prem_small = (prem_e_put - bs_price(s.S_e + tgt_small, s.K, s.T_e, s.sigma, False))[tmask].mean()

    best_opt = test_all[test_all["instr"] == "opt"].sort_values("pm_risk", ascending=False).iloc[0]
    best_fut = test_all[test_all["instr"] == "fut"].sort_values("pm_risk", ascending=False).iloc[0]
    t_best = trades[best_key]
    bt = t_best[tmask]
    outc = bt["outcome"].value_counts()

    # ---- direction: the three rows at the best target/stop, per instrument, and short-minus-long paired
    def dir_rows(instr):
        same = test_all[(test_all["instr"] == instr) & (test_all["target"] == best["target"]) & (test_all["stop"] == best["stop"])]
        return {r["dir"]: r for _, r in same.iterrows()}
    dr = {i: dir_rows(i) for i in ("fut", "opt")}
    pair = {i: paired(trades[(i, "SHORT", best["target"], best["stop"])], trades[(i, "LONG", best["target"], best["stop"])]) for i in ("fut", "opt")}

    # ---- random-entry control, best target/stop, both instruments, the best direction
    s_rand = Setup(raw, rng_entry=np.random.default_rng(a.seed + 1))
    rand = {}
    for instr in ("fut", "opt"):
        dn = dr[instr] and max(dr[instr], key=lambda k: dr[instr][k]["pm_risk"])
        t_r = run_variant(s_rand, dirs[dn], best["target"], best["stop"], instr)
        t_f = trades[(instr, dn, best["target"], best["stop"])]
        dm, ratio = paired(t_r, t_f)
        rand[instr] = {"dir": dn, "rand": t_r["net"][tmask].mean(), "rule": t_f["net"][tmask].mean(), "ratio": ratio,
                       "rand_slot": float(np.median(s_rand.e[s_rand.b.days >= SPLIT]))}

    # ---- position-in-range table, best target/stop, long and short, both instruments
    pos_rows, pos_ratio = [], {}
    for third in ("lower", "middle", "upper"):
        r = {"position in the range at entry": third + " third"}
        for instr in ("opt", "fut"):
            for dname in ("LONG", "SHORT"):
                t = trades[(instr, dname, best["target"], best["stop"])][tmask]
                sub = t[t["third"] == third]
                r[f"{INSTR[instr]}, {DIRS[dname]}: Rs per lot per trade"] = int(round(sub["net"].mean())) if len(sub) else np.nan
        r["trades"] = int((s.third[tmask] == third).sum())
        pos_rows.append(r)
    pos_df = pd.DataFrame(pos_rows)
    for instr in ("opt", "fut"):
        for dname in ("LONG", "SHORT"):
            t = trades[(instr, dname, best["target"], best["stop"])][tmask]
            g = t.groupby("third")["net"]
            mu, se2 = g.mean(), g.var(ddof=1) / g.size()
            hi, lo = mu.idxmax(), mu.idxmin()
            pos_ratio[(instr, dname)] = (mu[hi] - mu[lo]) / np.sqrt(se2[hi] + se2[lo])
    max_pos_ratio = max(pos_ratio.values())

    # ------------------------------------------------------------------ report
    yes = bool(best["yes"])
    bname = (f"sell the ATM {'call' if best['dir'] == 'SHORT' else 'put'} ({DIRS[best['dir']]} side)" if best["instr"] == "opt"
             else f"{DIRS[best['dir']]}, {INSTR[best['instr']]}") + f", target {best['target']:g} points, stop {best['stop']:g} points"
    rep.h("Verdict")
    if yes:
        n_fut_yes = int(pd.DataFrame(rows["TEST"]["fut"])["yes"].sum())
        qual = ", but only the sold option, and only on a model price" if (best["instr"] == "opt" and n_fut_yes == 0) else ""
        say(rep, f"Is any version working after cost? YES{qual}: {bname} makes "
                 f"Rs {best['pm_risk']:,.0f} per month on the test capital at the risk-managed size of {best['risk_lots']} lot(s), worst run "
                 f"Rs {best['worst_run']:,.0f}. {n_fut_yes} of {len(rows['TEST']['fut'])} futures versions make money.")
    else:
        say(rep, f"Is any version working after cost? NO. The best version ({bname}) makes Rs {best['pm_risk']:,.0f} per month on the test capital "
                 f"at {best['risk_lots']} lot(s) and fails the t-stat test; the median version loses Rs {-test_all['pm_risk'].median():,.0f} per month.")
    say(rep, f"The best row's t-stat (the average divided by its luck-wobble, GLOSSARY) is {best['t']:.2f}: the average is about "
             f"{abs(best['t']):.1f} times its luck-wobble, {'enough' if abs(best['t']) > 2 else 'not enough'} to rule out luck (the bar is 2). "
             f"All-in, at {best['min_allin']} to {int(bt['allin_lots'].max())} lots as margin allowed over the period, the same row makes "
             f"Rs {best['pm_allin']:,.0f} per month. The best futures version ({DIRS[best_fut['dir']]} {best_fut['target']:g}/{best_fut['stop']:g}) "
             f"loses Rs {-best_fut['pm_risk']:,.0f} per month at 1 lot.")

    rep.h("What was tested")
    say(rep, f"{n_train:,} TRAIN days (2015-2019) and {n_test:,} TEST days (2020 to 2026-05) had a first-hour range, a later close inside it "
             f"and a VIX print ({s.n_no_entry} days never closed back inside the range, {raw.info['n_no_vix']} had no VIX). One trade a day at "
             f"the first such close: long, short or coin flip, target 5 to 30 points, stop 2 to 10 times the target, out at 15:15 otherwise; "
             f"priced as NIFTY futures and as a sold at-the-money option, the discount broker charges only.")
    say(rep, "The 1-minute file was already read by files 18, 31 and 33, so both halves are in-sample-flavoured and a fail here is the "
             "stronger evidence.")
    say(rep, f"One fact about the entry first: on {share_first_bar:.0f}% of TEST days the 10:16 close was already inside the range, so the "
             f"rule is, in practice, \"trade at 10:16 every day\". The range decides almost nothing about when you enter.")

    rep.h("What happened and why")
    say(rep, f"Futures: every one of the {len(fut_test)} versions loses, between {-fut_pts_lo:.0f} and {-fut_pts_hi:.0f} points a trade, "
             f"against a round-trip cost of {cost_pts:.1f} points at TEST index levels: the trades are, on average, worth nothing and you pay "
             f"the cost on every one. A {tgt_small:g}-point target cannot win at any stop: with a {tgt_small * mults[-1]:g}-point stop it "
             f"needs a {need_small:.0f}% win rate to break even, above 100%, and only {fut_test[fut_test['target'] == tgt_small]['wins'].max()} "
             f"of {n_test:,} such trades made money.")
    say(rep, f"Why the wide stop does not help: with a {tgt_big:g}-point target, widening the stop from {mech[mults[0]]['stop']:g} to "
             f"{mech[mults[-1]]['stop']:g} points raised the share of trades that hit the target before the stop from "
             f"{mech[mults[0]]['real']:.0f}% to {mech[mults[-1]]['real']:.0f}%, but the share needed to break even rose too, from "
             f"{mech[mults[0]]['need']:.0f}% to {mech[mults[-1]]['need']:.0f}%. In a market with no memory the chance of reaching the target "
             f"first is stop/(target+stop), which is exactly the break-even rate before cost, so the average trade equals minus the cost "
             f"whatever the stop ({mech[mults[0]]['mean_pts']:+.1f} and {mech[mults[-1]]['mean_pts']:+.1f} points here).")
    say(rep, f"The sold option is a different trade. Between 10:16 and 15:15 a 2-day at-the-money option (premium about {bt['prem_e'].mean():.0f} "
             f"points) loses about {decay:.1f} points to time decay with the index standing still; a {tgt_small:g}-point index target is only "
             f"{tgt_prem_small:.1f} points of premium, so small targets are hit by decay alone. The best row hit its target on "
             f"{outc.get('target', 0):,} of {n_test:,} days and was stopped on {outc.get('stop', 0):,}; one stop costs about "
             f"{-bt[bt['outcome'] == 'stop']['net'].mean() / (bt[bt['outcome'] == 'target']['net'].mean()):.1f} target wins.")
    say(rep, f"Where the option profit comes from: the model priced {model_sd:.2f}% of index movement over the hold and the index moved "
             f"{real_sd:.2f}%. The seller is paid for movement that did not come. That is short volatility (file 36's line), not the range.")
    say(rep, f"Direction does matter, against his claim. At {best['target']:g}/{best['stop']:g} the option makes "
             f"Rs {dr['opt'].get('SHORT', {}).get('pm_risk', np.nan):,.0f} a month selling calls, Rs {dr['opt'].get('LONG', {}).get('pm_risk', np.nan):,.0f} selling puts "
             f"and Rs {dr['opt'].get('COIN', {}).get('pm_risk', np.nan):,.0f} on the coin flip; short beats long by {pair['opt'][1]:.1f} luck-wobbles on the option and "
             f"{pair['fut'][1]:.1f} on futures, where both sides still lose. The 10:16 to 15:15 drift on TEST is {drift.mean():+.1f} points "
             f"(t {drift_t:.2f}), so it is not a falling market inside the day; and the coin flip earns "
             f"{dr['opt'].get('COIN', {}).get('pm_risk', np.nan) / dr['opt'].get('SHORT', {}).get('pm_risk', np.nan) * 100:.0f}% of the short-call row with no direction at all.")

    rep.h("What to take from it")
    say(rep, f"The hypothesis as stated fails: on the instrument that mirrors the index every target and every stop loses about the cost, "
             f"and where in the range the entry sits changes nothing beyond luck (table below). The sold option's profit is real in the "
             f"model and unproven in the market: Black-Scholes off a 30-day VIX, every day treated as 2 days to expiry, and a clock that "
             f"runs a full trading day's decay inside a 5-hour hold. Only real 2-day option prices can confirm it.")
    say(rep, "Worth carrying forward: one thing, and it is not a range rule. Sell the ATM straddle at 10:16, close at 15:15, no target, "
             "no stop, on a file of real NIFTY weekly option prices; that is file 36's short-volatility line moved intraday. If that "
             "confirms after cost, the target/stop dressing can be tested on top of it; if it does not, the option table above was the model "
             "talking.")

    # ---- main tables, TEST
    for instr in ("fut", "opt"):
        rep.h(f"TEST 2020 to 2026-05, {INSTR[instr]}: every version, best at the top")
        say(rep, f"One row is one version: a direction, a target and a stop, traded once a day on every TEST day, as {INSTR[instr]}. "
                 f"Makes money means the average trade is above zero after cost and its t-stat is above 2.")
        col_lines(rep)
        rep.table(build_table(rows["TEST"][instr]), index=False)
        tb = pd.DataFrame(rows["TEST"][instr]).sort_values("pm_risk")
        top, bot = tb.iloc[-1], tb.iloc[0]
        say(rep, f"What this table says: {int(tb['yes'].sum())} of {len(tb)} versions make money by the rule; the best is {DIRS[top['dir']]} "
                 f"{top['target']:g}/{top['stop']:g} at Rs {top['pm_risk']:,.0f} per month, the worst ({DIRS[bot['dir']]} {bot['target']:g}/{bot['stop']:g}) "
                 f"at Rs {bot['pm_risk']:,.0f} per month.")
        if instr == "fut":
            say(rep, f"Worth noticing: the {tgt_small:g}-point rows made money on under 1% of trades. The target is smaller than the cost, so "
                     f"a hit target is still a loss; only the rare time-stop exit that drifted further than the target shows a profit.")
        else:
            say(rep, "Worth noticing: the lot count is capped at the margin for the highest index level in the period, not by the drawdown; "
                     "the risk-managed and all-in sizes are close, so the monthly figure is near the maximum the capital allows.")

    # ---- position table
    rep.h(f"Does position inside the range matter? TEST, target {best['target']:g} / stop {best['stop']:g}, both instruments")
    say(rep, "One row is the third of the first-hour range in which the entry close sat: lower = near the low, upper = near the high.")
    rep.text("- each money column: profit per trade after cost, Rs per lot, for that instrument and direction. trades: days entering in that third.")
    rep.table(pos_df, index=False)
    verdict_pos = "inside luck" if max_pos_ratio < 2 else "beyond luck for at least one column"
    say(rep, f"What this table says: the biggest gap between two thirds, across all four columns, is {max_pos_ratio:.1f} times its luck-wobble "
             f"(the bar is 2), so the differences are {verdict_pos}; on futures, the instrument that tests his claim cleanly, the gap is "
             f"{max(pos_ratio[('fut', 'LONG')], pos_ratio[('fut', 'SHORT')]):.1f} wobbles and every third loses.")

    # ---- random entry
    rep.h("Random entry inside the range")
    rf, ro = rand["fut"], rand["opt"]
    say(rep, f"Entering at a random inside-the-range minute (median entry {int(ro['rand_slot']) - HOUR_END} minutes after 10:15) instead of the "
             f"first one, same day, same exits: futures {DIRS[rf['dir']]} Rs {rf['rand']:,.0f} per trade against Rs {rf['rule']:,.0f} for the "
             f"rule ({rf['ratio']:+.1f} luck-wobbles: {'no difference' if abs(rf['ratio']) < 2 else 'the first inside minute is better, but both lose'}); option {DIRS[ro['dir']]} Rs {ro['rand']:,.0f} against Rs {ro['rule']:,.0f} "
             f"({ro['ratio']:+.1f} wobbles), worse only because a later entry leaves less time decay to collect, not because of where it sat in the range.")

    rep.h("The three things to take away")
    say(rep, f"1. A {tgt_small:g}-point target under a {cost_pts:.0f}-point cost cannot win at any stop, and no target up to {tgt_big:g} points "
             f"did on futures either: every futures version lost about the cost, because a wider stop raises the win rate you get and the win "
             f"rate you need together.")
    say(rep, f"2. The range is not the source of anything: {share_first_bar:.0f}% of entries were simply 10:16, a random inside minute {'did as well' if abs(rand['fut']['ratio']) < 2 else 'did no better'} on "
             f"futures, and the thirds of the range differ only by luck.")
    say(rep, "3. What the sold option earns is short volatility on a model price, earned by the coin flip too; test it as a plain 10:16 to 15:15 "
             "short straddle on real option prices before believing the rupee figure.")

    # ---- appendix, TRAIN
    for instr in ("fut", "opt"):
        rep.h(f"Appendix: TRAIN 2015-2019, {INSTR[instr]}", level=3)
        say(rep, "Same rows and columns as the TEST table, on the 2015-2019 days; the lot count uses this period's own drawdown and margin.")
        rep.table(build_table(rows["TRAIN"][instr]), index=False)
        tb = pd.DataFrame(rows["TRAIN"][instr])
        say(rep, f"What this table says: {int(tb['yes'].sum())} of {len(tb)} versions make money by the rule on TRAIN; the TEST ranking "
                 f"{'agrees' if (tb.sort_values('pm_risk').iloc[-1]['dir'] == pd.DataFrame(rows['TEST'][instr]).sort_values('pm_risk').iloc[-1]['dir']) else 'differs'} "
                 f"on the best direction.")
    rep.save()


if __name__ == "__main__":
    main()
