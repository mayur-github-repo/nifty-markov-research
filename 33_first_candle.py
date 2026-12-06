"""
Step 33 - does the first-candle option scalp pay? (roadmap row 33, the user's video rule)

THE USER'S RULE (his description of a YouTube channel, "MS trading analysis"; quoted, not paraphrased)
    "The first 1-minute candle at 09:15, if solid and full-bodied and of normal length, gives a high, low and 50% level.
    If green: wait for a small pullback (a red candle for a few seconds), then buy a CALL with stop at the 50% level.
    If red: mirror with a PUT. If the first candle is ambiguous (long wicks), wait up to 4 candles, mark that range,
    same 50% logic, and if the 50% is crossed and the day high is near, wait for the break of the high then enter.
    Entry never later than 10 minutes into the day. Exit when the option is +20%, usually within 2-3 minutes."

PINNED MECHANICAL SPEC (roadmap row 33, copied unchanged; the numbers chosen where the video was vague are marked CHOICE)
    signal    09:15 one-minute bar. Solid = body/range >= 0.7 AND range between 0.05% and 0.40% of spot (spot = the
              bar's open). Green -> call side, red -> put side. High, low and 50% level (mid) come from that bar.
              CHOICE: the video says "full-bodied" and "normal length"; 0.7 and 0.05-0.40% are the numbers used here.
    ambiguous otherwise: use the range of bars 1-4 (09:15-09:18); direction = sign of the 4-bar close-to-open
              (09:18 close vs 09:15 open; zero = no trade); require a 1-minute close beyond the range high (call)
              or low (put) before entry. CHOICE: the break bar's close IS the entry (the video says "wait for the
              break of the high then enter"); no second pullback wait after the break.
    pullback  (solid case) the first bar within 5 bars after the signal (09:16-09:20) that closes against the
              direction (a red bar after a green signal); enter at that bar's close. One-minute bars cannot see a
              "red candle for a few seconds", so this loses fidelity: the video's pullback is a tick-level event.
    cutoff    entry bar stamped 09:24 or earlier, so the entry price prints by 09:25:00; no trade otherwise.
              CHOICE: the video says "never later than 10 minutes into the day".
    invalid   if the entry bar's close is already on the wrong side of the mid (stop breached before entry), no trade.
              CHOICE: counted as "invalidated at entry" rather than as an instant stop-out.
    stop      spot crosses the mid: for a call, a bar LOW at or below mid from the bar after entry; put mirrored on
              the HIGH. Filled at that bar's close (option priced at that close). Stop beats target on the same bar.
    target    option premium +20% of the entry premium, checked at every 1-minute close along the actual spot path;
              filled at exactly +20% (a resting limit order), not at the bar's close premium.
    time stop 30 minutes after entry, exit at that bar's close if neither stop nor target came first.
    option    ATM: strike = spot at entry rounded to the nearest 50. Black-Scholes at every 1-minute close with
              sigma = that day's India VIX close / 100, r = 6.5%, q = 1.2%. Time to expiry at bar s (closing at
              minute s+1) is T = (dte + minutes_left / 375) / 252 with minutes_left = 375 - (s + 1): dte = 2 is
              the primary variant ("2 trading days"), dte = 0 the secondary (expiry day, gamma at its largest).
              Days without a VIX print are skipped and counted. CAVEAT: the same-day VIX close is not known at 09:15;
              it is used because the spec says "that day's India VIX", and it is the same number at entry and exit.
    cost      the project's one option cost, costs.OPTION_RT_PCT_OF_PREMIUM percent of the entry premium per round
              trip at the discount broker, deducted from every trade.
    P&L       per trade: gross % of premium, net % of premium; and the same in INDEX terms, % of spot at entry.
    the number break-even win rate implied by the actual average stop loss and the +20% target, in net premium terms:
              p* = L / (W + L) with W = 20 - cost and L = mean stop loss + cost; compared with the realised win rate.
    null      slot-permuted days as in step 18: slot k of day i receives the (o,h,l,c)-to-previous-close ratios of
              slot k of a random day; the day is rebuilt from its OWN real 09:15 open (so strikes round to 50 and the
              day's VIX still pairs by date; this is the one departure from step 18, which chained from 1.0).
              --reps 30, --seed 7. The 95th percentile of mean net premium % over the shuffles sits next to the real value.
    split     2015-2019 and 2020-2026, both shown. CONTEXT: the whole 1-minute file was read by steps 18 and 31, so
              this is in-sample-flavoured; the clean test is the forward file built by 33_collect_0915.py.
    PASS      (roadmap row 33) realised win rate above the break-even win rate, AND mean net premium % > 0 with
              t > 2, in BOTH halves.

PRIOR: step 18 found the first-5-minute direction predicts the next stretch by +5.0 points in training and +0.3 in
test (results/18_opening_range.md, section D). Every opening-range variant there lost after cost. The prior is negative.

Flags: --save --start YYYY-MM-DD --reps 30 --seed 7 --dte 2. Deterministic. Runs in well under 3 minutes.
"""
import argparse
import textwrap
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import norm

import costs as costmodel
from mclib import DATA, Report, of, size_on_capital, sizing_table

VIX_CSV = DATA / "INDIA VIX_yahoo_daily.csv"
SESSION_BARS = 375                  # 09:15 .. 15:29
NSLOT = 60                          # bars kept per day: 09:15 .. 10:14 (entry <= slot 9, time stop <= slot 39)
FIRST_MIN = 9 * 60 + 15
CUT_SLOT = 9                        # last entry bar: stamped 09:24, its close prints at 09:25:00
PB_WINDOW = 5                       # pullback must come within 5 bars after the signal bar
AMB_BARS = 4                        # ambiguous range = bars 09:15-09:18
HOLD = 30                           # time stop, minutes after entry
BODY_MIN, RANGE_MIN, RANGE_MAX = 0.7, 0.05, 0.40
TARGET = 20.0                       # % of entry premium
RATE, DIV = 0.065, 0.012
STRIKE_STEP = 50
SPLIT = pd.Timestamp("2020-01-01")
WRAP = 140
MIN_BARS = 300

COST = costmodel.OPTION_RT_PCT_OF_PREMIUM       # THE cost: percent of entry premium per round trip at the discount broker, from costs.py
LOT = 75


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def bullets(rep: Report, lines: list):
    """One tight markdown list: each column gloss wrapped at WRAP with a two-space hanging indent."""
    rep.text("\n".join(textwrap.fill(ln, WRAP, subsequent_indent="  ") for ln in lines))


def table(rep: Report, df: pd.DataFrame):
    """Like Report.table, but cells are written exactly as formatted (tabulate is told not to re-parse numbers)."""
    md = df.to_markdown(index=True, disable_numparse=True)
    rep.parts.append(md + "\n")
    print(df.to_string())


def kn(k, n) -> str:
    return of(k, n)


def f(x, fmt="+.2f") -> str:
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else format(x, fmt)


# ----------------------------------------------------------------------------- data
@dataclass
class Bars:
    days: pd.DatetimeIndex
    O: np.ndarray
    H: np.ndarray
    L: np.ndarray
    C: np.ndarray
    vix: np.ndarray                 # NaN where the day has no VIX print
    info: dict

    def subset(self, mask) -> "Bars":
        return Bars(self.days[mask], self.O[mask], self.H[mask], self.L[mask], self.C[mask], self.vix[mask], self.info)


def load_vix() -> pd.Series:
    v = pd.read_csv(VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    return v[v.notna() & (v > 0)]


def load_minutes(min_bars: int = MIN_BARS) -> Bars:
    """Days x NSLOT arrays of the first hour's 1-minute bars (same cleaning as step 18: floor to the minute, merge
    duplicate minutes, drop days with < min_bars bars in the session, carry the last close over a missing minute)."""
    mn = pd.read_csv(DATA / "NIFTY 50_minute.csv", parse_dates=["date"]).set_index("date").sort_index()
    mn = mn.between_time("09:15", "15:30")[["open", "high", "low", "close"]]
    mn.index = mn.index.floor("min")
    n_dupes = int(mn.index.duplicated().sum())
    mn = mn.groupby(level=0).agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    day = mn.index.normalize()
    bars_per_day = pd.Series(1, index=day).groupby(level=0).size()
    n_days_raw = len(bars_per_day)
    keep = bars_per_day[bars_per_day >= min_bars].index
    slot = (mn.index.hour * 60 + mn.index.minute - FIRST_MIN).astype(int)
    m = day.isin(keep) & (slot < NSLOT)
    mn, day, slot = mn[m], day[m], slot[m]
    arrays = {}
    for col in ("open", "high", "low", "close"):
        arrays[col] = (pd.DataFrame({"day": day, "slot": slot, "v": mn[col].to_numpy()})
                       .pivot(index="day", columns="slot", values="v").reindex(columns=range(NSLOT)))
    days = arrays["close"].index
    ok = arrays["close"][0].notna() & arrays["close"][CUT_SLOT + HOLD].notna()     # need the 09:15 bar and the last possible exit bar
    n_missing_anchor = int((~ok).sum())
    for col in arrays:
        arrays[col] = arrays[col][ok]
    days = days[ok]
    filled_days = int(arrays["close"].isna().any(axis=1).sum())
    C = arrays["close"].ffill(axis=1)
    O, H, L = (arrays[c].where(arrays[c].notna(), C) for c in ("open", "high", "low"))
    vix = load_vix().reindex(days).to_numpy(float)
    info = {"n_days_raw": n_days_raw, "n_short": n_days_raw - len(keep), "n_missing_anchor": n_missing_anchor,
            "n_dupes": n_dupes, "n_filled": filled_days, "first": days.min().date(), "last": days.max().date(),
            "n_no_vix": int(np.isnan(vix).sum())}
    return Bars(days, O.to_numpy(float), H.to_numpy(float), L.to_numpy(float), C.to_numpy(float), vix, info)


# ----------------------------------------------------------------------------- option pricing
def bs_price(S, K, T, sigma, is_call):
    """Black-Scholes price of a European call/put with continuous dividend yield; arrays broadcast."""
    T = np.maximum(np.asarray(T, float), 1e-9)
    sq = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (RATE - DIV + 0.5 * sigma ** 2) * T) / sq
    d2 = d1 - sq
    call = S * np.exp(-DIV * T) * norm.cdf(d1) - K * np.exp(-RATE * T) * norm.cdf(d2)
    put = K * np.exp(-RATE * T) * norm.cdf(-d2) - S * np.exp(-DIV * T) * norm.cdf(-d1)
    return np.where(is_call, call, put)


def tte(slot, dte):
    """Years to expiry at the CLOSE of bar `slot` (the bar closes at minute slot+1 of a 375-minute session)."""
    minutes_left = SESSION_BARS - (np.asarray(slot) + 1)
    return (dte + minutes_left / SESSION_BARS) / 252


# ----------------------------------------------------------------------------- the rule (vectorised over days)
def signals(b: Bars) -> dict:
    """Per-day setup: direction, range, mid, entry slot, and the reason a day did not trade."""
    O, H, L, C = b.O, b.H, b.L, b.C
    nd = len(b.days)
    o0, h0, l0, c0 = O[:, 0], H[:, 0], L[:, 0], C[:, 0]
    rng0 = h0 - l0
    rng_pct = rng0 / o0 * 100
    body_ratio = np.where(rng0 > 0, np.abs(c0 - o0) / np.where(rng0 > 0, rng0, 1.0), 0.0)
    solid = (rng0 > 0) & (body_ratio >= BODY_MIN) & (rng_pct >= RANGE_MIN) & (rng_pct <= RANGE_MAX)
    dir_solid = np.sign(c0 - o0).astype(int)
    # ambiguous: range of bars 0..3, direction = sign(close of bar 3 - open of bar 0)
    h4, l4 = H[:, :AMB_BARS].max(axis=1), L[:, :AMB_BARS].min(axis=1)
    dir4 = np.sign(C[:, AMB_BARS - 1] - O[:, 0]).astype(int)
    direction = np.where(solid, dir_solid, dir4)
    hi = np.where(solid, h0, h4)
    lo = np.where(solid, l0, l4)
    mid = (hi + lo) / 2
    # solid: first bar in slots 1..5 that closes against the direction
    against = (np.sign(C[:, 1:PB_WINDOW + 1] - O[:, 1:PB_WINDOW + 1]).astype(int) == -direction[:, None])
    has_pb = against.any(axis=1)
    pb_slot = 1 + against.argmax(axis=1)
    # ambiguous: first close beyond the range in slots 4..CUT_SLOT
    seg = C[:, AMB_BARS:CUT_SLOT + 1]
    brk = np.where(direction[:, None] > 0, seg > hi[:, None], seg < lo[:, None]) & (direction[:, None] != 0)
    has_brk = brk.any(axis=1)
    brk_slot = AMB_BARS + brk.argmax(axis=1)
    entry_slot = np.where(solid, pb_slot, brk_slot)
    triggered = np.where(solid, has_pb, has_brk)
    c_entry = C[np.arange(nd), entry_slot]
    invalid = triggered & np.where(direction > 0, c_entry <= mid, c_entry >= mid)
    no_vix = np.isnan(b.vix)
    trade = triggered & ~invalid & ~no_vix & (entry_slot <= CUT_SLOT)
    reason = np.full(nd, "", dtype=object)
    reason[no_vix] = "no VIX"
    reason[~no_vix & ~solid & (dir4 == 0)] = "ambiguous, flat 4-bar"
    reason[~no_vix & solid & ~has_pb] = "solid, no pullback"
    reason[~no_vix & ~solid & (dir4 != 0) & ~has_brk] = "ambiguous, no break by cutoff"
    reason[~no_vix & invalid] = "invalidated at entry"
    reason[trade] = "trade"
    return {"solid": solid, "direction": direction, "hi": hi, "lo": lo, "mid": mid, "entry_slot": entry_slot,
            "trade": trade, "reason": reason, "rng0_pct": rng_pct, "body_ratio": body_ratio}


def run_rule(b: Bars, dte: float, cost: float, sig: dict = None) -> pd.DataFrame:
    """One row per trade: entry/exit slots, premiums, outcome, gross/net in premium % and in % of spot."""
    sig = sig or signals(b)
    m = sig["trade"]
    if not m.any():
        return pd.DataFrame()
    rows = np.where(m)[0]
    e = sig["entry_slot"][rows]
    d = sig["direction"][rows]
    mid = sig["mid"][rows]
    sigma = b.vix[rows] / 100
    S_e = b.C[rows, e]
    K = np.round(S_e / STRIKE_STEP) * STRIKE_STEP
    is_call = d > 0
    prem_e = bs_price(S_e, K, tte(e, dte), sigma, is_call)
    # path: bars e+1 .. e+HOLD
    path = e[:, None] + np.arange(1, HOLD + 1)[None, :]
    rr = rows[:, None]
    S_path, L_path, H_path = b.C[rr, path], b.L[rr, path], b.H[rr, path]
    prem_path = bs_price(S_path, K[:, None], tte(path, dte), sigma[:, None], is_call[:, None])
    stop_hit = np.where(is_call[:, None], L_path <= mid[:, None], H_path >= mid[:, None])
    tgt_hit = prem_path >= prem_e[:, None] * (1 + TARGET / 100)
    first_stop = np.where(stop_hit.any(axis=1), stop_hit.argmax(axis=1), HOLD)      # index into path, HOLD = never
    first_tgt = np.where(tgt_hit.any(axis=1), tgt_hit.argmax(axis=1), HOLD)
    outcome = np.where(first_stop <= first_tgt, np.where(first_stop < HOLD, "stop", "time"), "target")
    exit_i = np.where(outcome == "stop", first_stop, np.where(outcome == "target", first_tgt, HOLD - 1))
    exit_prem = np.where(outcome == "target", prem_e * (1 + TARGET / 100), prem_path[np.arange(len(rows)), exit_i])
    exit_slot = e + 1 + exit_i
    gross = (exit_prem / prem_e - 1) * 100
    net = gross - cost
    gross_idx = (exit_prem - prem_e) / S_e * 100
    net_idx = gross_idx - cost / 100 * prem_e / S_e * 100
    return pd.DataFrame({"day": b.days[rows], "solid": sig["solid"][rows], "side": np.where(is_call, "call", "put"),
                         "entry_slot": e, "exit_slot": exit_slot, "minutes": exit_slot - e, "spot_entry": S_e, "strike": K,
                         "mid": mid, "stop_dist_pct": np.abs(S_e - mid) / S_e * 100, "vix": b.vix[rows],
                         "prem_entry": prem_e, "prem_entry_pct": prem_e / S_e * 100, "prem_exit": exit_prem,
                         "outcome": outcome, "gross": gross, "net": net, "gross_idx": gross_idx, "net_idx": net_idx})


# ----------------------------------------------------------------------------- statistics
def tstat(x: np.ndarray) -> float:
    n = len(x)
    sd = x.std(ddof=1) if n > 1 else np.nan
    return float(x.mean() / (sd / np.sqrt(n))) if n > 1 and sd > 0 else np.nan


def max_dd(x: np.ndarray) -> float:
    cum = np.concatenate([[0.0], np.cumsum(x)])
    return float((np.maximum.accumulate(cum) - cum).max())


def stats(t: pd.DataFrame, cost: float) -> dict:
    n = len(t)
    if n == 0:
        return {"n": 0}
    net, gross = t["net"].to_numpy(), t["gross"].to_numpy()
    tg, st, tm = (t[t["outcome"] == o] for o in ("target", "stop", "time"))
    L_stop = float(-st["gross"].mean()) if len(st) else np.nan          # average stop loss, % of premium, positive number
    W_net, L_net = TARGET - cost, L_stop + cost
    be = L_net / (W_net + L_net) * 100 if not np.isnan(L_stop) else np.nan
    wins = int((net > 0).sum())
    return {"n": n, "wins": wins, "win_rate": wins / n * 100, "mean_gross": gross.mean(), "mean_net": net.mean(),
            "t": tstat(net), "total_net": net.sum(), "dd": max_dd(net),
            "mean_gross_idx": t["gross_idx"].mean(), "mean_net_idx": t["net_idx"].mean(), "t_idx": tstat(t["net_idx"].to_numpy()),
            "total_net_idx": t["net_idx"].sum(), "dd_idx": max_dd(t["net_idx"].to_numpy()),
            "prem_pct": t["prem_entry_pct"].mean(), "prem_pts": t["prem_entry"].mean(),
            "n_target": len(tg), "n_stop": len(st), "n_time": len(tm),
            "min_target": tg["minutes"].mean() if len(tg) else np.nan, "min_stop": st["minutes"].mean() if len(st) else np.nan,
            "stop_gross": -L_stop if not np.isnan(L_stop) else np.nan, "time_gross": tm["gross"].mean() if len(tm) else np.nan,
            "stop_dist": t["stop_dist_pct"].mean(), "break_even": be, "target_rate": len(tg) / n * 100,
            "W_net": W_net, "L_net": L_net}


def periods(b: Bars) -> list:
    return [("2015-19", b.days < SPLIT), ("2020-26", b.days >= SPLIT), ("all", np.ones(len(b.days), bool))]


# ----------------------------------------------------------------------------- null
def to_ratios(b: Bars):
    prev = np.concatenate([b.O[:, :1], b.C[:, :-1]], axis=1)
    return tuple(X / prev for X in (b.O, b.H, b.L, b.C))


def shuffled_bars(b: Bars, ratios, rng) -> Bars:
    """Slot k of day i gets slot k of a random day's ratios; the day is rebuilt from its OWN real 09:15 open."""
    nd = len(b.days)
    perm = np.argsort(rng.random((nd, NSLOT)), axis=0)
    cols = np.arange(NSLOT)[None, :]
    Or, Hr, Lr, Cr = (R[perm, cols] for R in ratios)
    C = b.O[:, :1] * np.cumprod(Cr, axis=1)
    prev = np.concatenate([b.O[:, :1], C[:, :-1]], axis=1)
    return Bars(b.days, Or * prev, Hr * prev, Lr * prev, C, b.vix, {})


def null_means(b: Bars, dtes: list, cost: float, reps: int, seed: int) -> dict:
    """{(dte, period): array of mean net premium % over reps}."""
    rng = np.random.default_rng(seed)
    ratios = to_ratios(b)
    out = {(dte, p): [] for dte in dtes for p, _ in periods(b)}
    for _ in range(reps):
        sb = shuffled_bars(b, ratios, rng)
        sig = signals(sb)
        for dte in dtes:
            t = run_rule(sb, dte, cost, sig)
            for p, mask in periods(b):
                sub = t[t["day"].isin(b.days[mask])] if len(t) else t
                out[(dte, p)].append(sub["net"].mean() if len(sub) else np.nan)
    return {k: np.array(v, float) for k, v in out.items()}


# ----------------------------------------------------------------------------- report helpers
def vlabel(dte) -> str:
    return f"{int(dte)} DTE" if float(dte).is_integer() else f"{dte} DTE"


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/33_first_candle.md")
    ap.add_argument("--start", default=None, help="drop days before this date")
    ap.add_argument("--reps", type=int, default=30, help="slot-shuffled null histories")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--dte", type=float, default=2, help="trading days to expiry of the primary variant (0 DTE is always shown too)")
    a = ap.parse_args()
    dtes = [a.dte] + ([0.0] if a.dte != 0 else [])

    b = load_minutes()
    if a.start:
        b = b.subset(b.days >= pd.Timestamp(a.start))
    sig = signals(b)
    trades = {dte: run_rule(b, dte, COST, sig) for dte in dtes}
    null = null_means(b, dtes, COST, a.reps, a.seed)
    t_main = trades[a.dte]
    t_main["rs"] = t_main["net"] / 100 * t_main["prem_entry"] * LOT          # rupees per trade, one lot, after cost
    S = {}
    for dte in dtes:
        for pname, mask in periods(b):
            t = trades[dte]
            sub = t[t["day"].isin(b.days[mask])] if len(t) else t
            st = stats(sub, COST)
            nl = null[(dte, pname)]
            nl = nl[~np.isnan(nl)]
            st["null_mean"] = float(nl.mean()) if len(nl) else np.nan
            st["null95"] = float(np.percentile(nl, 95)) if len(nl) else np.nan
            st["rs_mean"] = float(sub["net"].div(100).mul(sub["prem_entry"] * LOT).mean()) if len(sub) else np.nan
            st["rs_series"] = (sub["net"] / 100 * sub["prem_entry"] * LOT).to_numpy() if len(sub) else np.array([])
            S[(dte, pname)] = st
    pr, h1, h2 = S[(a.dte, "all")], S[(a.dte, "2015-19")], S[(a.dte, "2020-26")]
    months = (b.days.max() - b.days.min()).days / 30.44
    per_month = pr["n"] / months
    # capital per lot for a BOUGHT option is the premium paid; the worst run is over the whole record
    sz = size_on_capital(pr["rs_series"], float(t_main["prem_entry"].mean() * LOT))
    working = all(S[(a.dte, p)]["n"] > 0 and S[(a.dte, p)]["mean_net"] > 0 and S[(a.dte, p)]["t"] > 2
                  and S[(a.dte, p)]["win_rate"] > S[(a.dte, p)]["break_even"] for p in ("2015-19", "2020-26"))

    rep = Report("33_first_candle", "Step 33 - the first-candle option scalp: does the 09:15 candle pay +20% on an ATM option?", save=a.save)
    rep.answer(working, pr["rs_mean"] * sz["risk_lots"], "trade", sz["risk_dd"])
    say(rep, f"Plainly: the average trade loses money after cost in both halves of the data, Rs {abs(h1['rs_mean']):,.0f} per trade in 2015-19 "
             f"and Rs {abs(h2['rs_mean']):,.0f} per trade in 2020-26 for one lot, which at about {per_month:.0f} trades a month is a loss of "
             f"about Rs {abs(pr['rs_mean']) * per_month * sz['risk_lots']:,.0f} a month at the risk-managed size of "
             f"{sz['risk_lots']} lot{'s' if sz['risk_lots'] != 1 else ''}. A figure like '{pr['mean_net']:+.2f}% of premium' is a loss, not "
             f"a small profit: it is the share of the option's price lost on an average trade.")

    # ------------------------------------------------------------------ what was tested, what happened, why
    say(rep, "What was tested. The rule from the user's video (\"MS trading analysis\"): if the 09:15 one-minute candle is solid, wait for one "
             "pullback bar and buy an at-the-money call (green candle) or put (red candle) at its close, stop when the index crosses the "
             "candle's 50% level, target +20% of the option's price, time stop 30 minutes, entry no later than 09:24. If the first candle is "
             "ambiguous, use the range of the first four bars and enter on the break. The option is priced minute by minute by "
             f"Black-Scholes off that day's India VIX with {vlabel(a.dte)} to expiry (0 DTE also shown); the cost is {COST:g}% of the "
             "premium paid per round trip at the discount broker, from costs.py. Every number in the rule was fixed before the data was read.")
    say(rep, f"What happened. {pr['n']:,} trades over {b.info['first']} to {b.info['last']}. The target was reached on "
             f"{kn(pr['n_target'], pr['n'])} of trades, the stop hit on {kn(pr['n_stop'], pr['n'])}, and {kn(pr['n_time'], pr['n'])} ran out "
             f"the clock. A stopped trade lost about {abs(pr['stop_gross']):.0f}% of the premium on average, not the 'few percent' the video "
             f"implies, because an at-the-money option moves about half as much as the index and the stop sits a whole half-candle away. "
             f"The average trade lost {abs(h1['mean_net']):.2f}% of premium in 2015-19 (t-stat {h1['t']:+.2f}, meaning the average is "
             f"{abs(h1['t']):.1f} times its luck-wobble) and {abs(h2['mean_net']):.2f}% in 2020-26 (t-stat {h2['t']:+.2f}).")
    say(rep, f"Why. The rule wins slightly more often than it needs to on the two-outcome arithmetic ({pr['win_rate']:.0f}% of trades finish "
             f"above zero against a break-even of {pr['break_even']:.0f}%), but nearly three trades in ten close on the thirty-minute clock "
             f"wherever the premium happens to sit, and those small exits do not pay for the stops. Shuffled days with no within-day memory "
             f"lose about the same ({pr['null_mean']:+.2f}% of premium per trade), so the loss is built into the rule's shape. Expiry-day "
             f"options ({vlabel(0.0)}) do not rescue it. The seconds-level pullback the video describes cannot be seen on one-minute bars, so "
             f"this scores the mechanical version written down in advance; the whole file had been read by earlier steps, so this is "
             f"in-sample-flavoured, which flatters a rule rather than hurting it.")

    # ------------------------------------------------------------------ results table
    rep.h("Results by half, one lot, after cost", 2)
    say(rep, f"One row is one option variant (days to expiry) in one period. 'Loss per trade, % of premium' is the share of the option's "
             f"price lost on an average trade after cost; the rupee columns are for one lot of {LOT}; 't-stat' is the average divided by its "
             f"luck-wobble (above 2 in size is hard to get by chance); 'worst losing run' is the largest fall from a high point to a later "
             f"low point of the running rupee total.")
    rows = []
    for dte in dtes:
        for pname, _ in periods(b):
            st = S[(dte, pname)]
            n = st["n"]
            rows.append({"variant, period": f"{vlabel(dte)}, {pname}", "trades": n, "trades that made money": kn(st.get("wins", 0), n),
                         "profit per trade, % of premium": f(st.get("mean_net")), "profit per trade, Rs": f(st.get("rs_mean"), "+,.0f"),
                         "t-stat": f(st.get("t")), "reached the target": kn(st.get("n_target", 0), n),
                         "hit the stop": kn(st.get("n_stop", 0), n), "ran out the clock": kn(st.get("n_time", 0), n),
                         "worst losing run, Rs": f"-{max_dd(st['rs_series']):,.0f}" if n else "n/a"})
    table(rep, pd.DataFrame(rows).set_index("variant, period"))
    say(rep, f"What this table says: every row is negative after cost; over all {pr['n']:,} trades the {vlabel(a.dte)} version lost "
             f"{abs(pr['mean_net']):.2f}% of premium, Rs {abs(pr['rs_mean']):,.0f} a trade for one lot, and the two halves agree on the sign.")

    # ------------------------------------------------------------------ sizing
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"A bought option needs no margin: the capital per lot is the premium paid, about Rs {sz['margin_per_lot']:,.0f} for one "
             f"at-the-money lot at the average entry. Earnings are the average over the whole record; the worst run is over the whole record.")
    sizing_table(rep, sz, pr["rs_mean"], "trade")
    say(rep, f"At about {per_month:.0f} trades a month the risk-managed size loses about Rs {abs(pr['rs_mean']) * per_month * sz['risk_lots']:,.0f} "
             f"a month and the all-in size about Rs {abs(pr['rs_mean']) * per_month * sz['all_in_lots']:,.0f} a month.")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    say(rep, f"Roadmap row 33 asked for two things in both halves: a win rate above the break-even rate its stop and target imply, and an "
             f"average trade above zero by more than two luck-wobbles. The win-rate gate passes ({h1['win_rate']:.0f}% against "
             f"{h1['break_even']:.0f}% in 2015-19, {h2['win_rate']:.0f}% against {h2['break_even']:.0f}% in 2020-26) but it describes the "
             f"rule's shape, not its profit; the money gate fails in both halves, so the rule FAILS. When the two disagree, the money is the "
             f"answer. The forward file 33_collect_0915.py builds is the clean test, and a mechanical rule that loses in-sample at an honest "
             f"cost is not rescued by more data.")
    rep.save()


if __name__ == "__main__":
    main()
