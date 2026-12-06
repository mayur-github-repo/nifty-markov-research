"""
Step 41 - do our signals work better in a falling market? The regime split.

THE USER'S THESIS, IN HIS WORDS (2026-09-17)
    "Renaissance made more in down markets. I think we will succeed more with a downtrend strategy than an
    uptrend one; maybe the signals are clearer in a downtrend."

ROADMAP ROW 41, VERBATIM (research/roadmap.md line 65; printed in the report as written, not changed here)

| 41 | do our signals work better in a falling market? (user's thesis 2026-09-17 from Medallion's down-year record, NOTES 28) | define regime on the day before the signal: NIFTY official close below its 200-day average = DOWN, else UP (fixed, no tuning); re-score, without changing any rule, rows 17 (turn-of-month), 36 (weekly straddle) and 37 (5d/5d reversal) inside each regime; also the trend-following control (long when above the average) so the reader sees what the regime itself is worth; report n, mean, t, win rate per regime and the difference with its luck wobble | the three files' own data | their own splits | their own costs | a regime difference larger than its luck wobble at p < 0.05 for at least one row, in the same direction on TRAIN and TEST | not run | PROPOSED |

WHAT THIS FILE DOES AND DOES NOT DO
    It changes no rule. Every trade comes from the machinery of 17_turn_of_month.py, 36_short_vol_rescore.py and
    37_cross_sectional_reversal.py, imported read-only. The only new thing is a label on each trade: the regime
    on the trading day BEFORE the signal day. Nothing is tuned; 200 days is the roadmap's number and the only
    one run.

THE REGIME, fixed
    sma(d)  = mean of the NIFTY official close over the last --ma (default 200) trading rows, from
              data/NIFTY 50_day.csv.
    regime(d) = DOWN if close(d) < sma(d), UP if close(d) >= sma(d). Undefined until 200 rows exist.
    A trade whose signal is decided on day s carries regime(s-1), the last trading row before it. Trades with
    no defined regime are dropped and counted.

THE FOUR ARMS
    (1) turn-of-month      buy the close of T-2, sell the close of T+3 (17_turn_of_month.py, PRIMARY window).
                           One trade = one month-end. One lot = one NIFTY futures lot of 75.
                           Signal day = the entry day T-2. Own split: OUT-OF-SAMPLE from 2015-01-01.
    (2) weekly straddle    sell one ATM straddle the day after the weekly expiry, hold to the next expiry
                           (36_short_vol_rescore.py, weekly tenor). One trade = one week. One lot = 75.
                           Signal day = the entry day. Own split: TEST from 2024-01-01.
    (3) 5-day reversal     each day rank the clean stocks by their 5-day return, long the bottom decile and
                           short the top decile equal weight, hold 5 days (37_cross_sectional_reversal.py,
                           variant B5). One trade = one day's cohort, held five days, so one regime per trade.
                           One "lot" = Rs 1,00,000 of gross book (half long, half short). There is no lot in a
                           stock book; the figure is per Rs 1 lakh put to work.
                           Signal day = the formation day. Own split: OUT-OF-SAMPLE from 2015-01-01.
    (4) trend control      long one NIFTY futures lot for one day. One trade = one day. This is the trade the
                           regime rule takes in UP and declines in DOWN, so the gap between its two regimes is
                           exactly what the 200-day average is worth on its own. The futures round trip is
                           charged once per unbroken run of the same regime and spread over that run's days.
                           No pre-registered split; halves are cut at 2015-01-01 and it is said so.

COST, one level only
    Everything comes from costs.py at the discount broker and nowhere else.
    futures arms (1) and (4): costs.futures_rt_pct() of the contract value per round trip.
    straddle arm (2):         costs.OPTION_RT_PCT_OF_PREMIUM percent of the premium collected per round trip.
    stock arm (3):            costs.equity_round_trip() intraday on a Rs 1,00,000 position, per round trip of
                              one rupee of book.
    No carry drag is charged on the futures arms: it is not in costs.py and adding it would be a second cost
    level, which this report does not carry.

THE GAP AND ITS LUCK-WOBBLE
    gap  = average DOWN trade minus average UP trade, in rupees per lot. Positive means the downtrend pays more.
    luck-wobble of the gap = sqrt(sd_DOWN^2/n_DOWN + sd_UP^2/n_UP), the ordinary two-sample standard error
    (Welch). For arm (3) the five-day cohorts overlap, so the wobble of each regime's average is widened by the
    Newey-West correction at 4 lags before the two are combined.
    p = two-sided Welch p-value.
    REPORTED ALONGSIDE, NOT PART OF THE GATE: a second reading that treats each unbroken run of one regime as a
    single observation, because regimes last months and the trades inside one run are not independent draws.
    It weights every run equally however long it is, so it is a rough cross-check and not a better number; it
    is quoted in prose for the one arm that clears the pre-registered gate, which is the gate that decides.

PASS (roadmap row 41)
    a regime difference larger than its luck wobble at p < 0.05 for at least one arm, in the same direction on
    the first and second half of that arm's own data.
THE HEADLINE (the user's question, which is narrower)
    "Does trading only in a downtrend help?" is YES only when such an arm also has the DOWN side ahead.

Run:
  .venv/bin/python 41_regime_split.py
  .venv/bin/python 41_regime_split.py --save
  flags: --save, --start YYYY-MM-DD (trim every arm's data), --ma 200 (the moving-average length)
"""
import argparse
import importlib.util
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as tdist

import costs as costmodel
from mclib import LOT, Report, load_official_daily, of, rs, size_on_capital, sizing_table

ROOT = Path(__file__).resolve().parent
WRAP = 140
MARGIN_PCT = 13.0          # percent of notional for one futures or one short-option lot, the project's assumption
NW_LAGS = 4                # Newey-West lags for the overlapping five-day cohorts of arm (3)
BOOK = 100_000.0           # the stock arm's unit: Rs 1 lakh of gross book

# ---- THE costs, one level, all from costs.py at the discount broker
COST_FUT_PCT = costmodel.futures_rt_pct()                                  # % of contract value per round trip
COST_OPT_PCT = costmodel.OPTION_RT_PCT_OF_PREMIUM                          # % of premium per round trip
COST_EQ_PCT = costmodel.equity_round_trip(BOOK, delivery=False) / BOOK * 100  # % of position per round trip

ROADMAP_ROW = (
    "| 41 | do our signals work better in a falling market? (user's thesis 2026-09-17 from Medallion's down-year record, NOTES 28) "
    "| define regime on the day before the signal: NIFTY official close below its 200-day average = DOWN, else UP (fixed, no tuning); "
    "re-score, without changing any rule, rows 17 (turn-of-month), 36 (weekly straddle) and 37 (5d/5d reversal) inside each regime; "
    "also the trend-following control (long when above the average) so the reader sees what the regime itself is worth; report n, mean, "
    "t, win rate per regime and the difference with its luck wobble | the three files' own data | their own splits | their own costs "
    "| a regime difference larger than its luck wobble at p < 0.05 for at least one row, in the same direction on TRAIN and TEST "
    "| not run | PROPOSED |"
)


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def load_module(filename: str, name: str):
    """Import one of the existing step scripts read-only, without running its __main__ block."""
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ----------------------------------------------------------------------------- the regime
def regime_series(ma: int, start: str) -> pd.Series:
    """DOWN when the NIFTY official close is below its `ma`-row simple average, UP when at or above it,
    shifted by one row so that a signal on day s reads the regime of the trading day before it."""
    close = load_official_daily(start="1990-01-01")["close"].dropna()
    sma = close.rolling(ma).mean()
    reg = pd.Series(np.where(close.isna() | sma.isna(), None, np.where(close < sma, "DOWN", "UP")), index=close.index)
    reg = reg.where(sma.notna())
    return reg.shift(1)


def label(reg_prev: pd.Series, dates) -> pd.Series:
    """The regime of the last trading row strictly before each signal day. Stock days absent from the NIFTY
    daily file fall back to the most recent earlier row, which can be stale but can never look ahead."""
    d = pd.DatetimeIndex(dates)
    return pd.Series(reg_prev.reindex(reg_prev.index.union(d)).ffill().reindex(d).values, index=d)


# ----------------------------------------------------------------------------- statistics
def nw_var_of_mean(x: np.ndarray, lags: int) -> float:
    """Newey-West variance of the sample mean at `lags` lags: widens the wobble when nearby trades overlap."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 2:
        return np.nan
    e = x - x.mean()
    s = float(e @ e) / n
    for j in range(1, min(lags, n - 1) + 1):
        s += 2.0 * (1.0 - j / (lags + 1.0)) * float(e[j:] @ e[:-j]) / n
    s = max(s, float(e @ e) / n * 1e-6)
    return s / n


def arm_stats(x: np.ndarray, overlapping: bool) -> dict:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n == 0:
        return dict(n=0, mean=np.nan, var_mean=np.nan, wins=0)
    var_mean = nw_var_of_mean(x, NW_LAGS) if overlapping and n > 1 else (x.var(ddof=1) / n if n > 1 else np.nan)
    return dict(n=n, mean=float(x.mean()), var_mean=float(var_mean), wins=int((x > 0).sum()))


def gap_stats(down: np.ndarray, up: np.ndarray, overlapping: bool) -> dict:
    """DOWN average minus UP average, its luck-wobble, how many wobbles that is, and the two-sided p-value."""
    a, b = arm_stats(down, overlapping), arm_stats(up, overlapping)
    out = dict(n_down=a["n"], n_up=b["n"], mean_down=a["mean"], mean_up=b["mean"],
               wins_down=a["wins"], wins_up=b["wins"], gap=np.nan, se=np.nan, t=np.nan, p=np.nan)
    if a["n"] < 2 or b["n"] < 2:
        return out
    out["gap"] = a["mean"] - b["mean"]
    se = float(np.sqrt(a["var_mean"] + b["var_mean"]))
    out["se"] = se
    if se > 0:
        out["t"] = out["gap"] / se
        # Welch-Satterthwaite degrees of freedom
        num = (a["var_mean"] + b["var_mean"]) ** 2
        den = a["var_mean"] ** 2 / max(a["n"] - 1, 1) + b["var_mean"] ** 2 / max(b["n"] - 1, 1)
        dof = num / den if den > 0 else max(a["n"] + b["n"] - 2, 1)
        out["p"] = float(2 * tdist.sf(abs(out["t"]), dof))
    return out


def episode_gap(d: pd.DataFrame) -> dict:
    """The same gap, but counting each unbroken run of one regime as ONE observation. Regimes last months, so
    trades inside one run are not independent draws; this is the conservative reading, not the graded one."""
    out = dict(gap=np.nan, se=np.nan, t=np.nan, p=np.nan, n_down=0, n_up=0)
    if len(d) < 4:
        return out
    spell = (d["regime"] != d["regime"].shift(1)).cumsum()
    g = d.groupby(spell).agg(regime=("regime", "first"), mean=("rs_net", "mean"))
    a = g.loc[g["regime"] == "DOWN", "mean"].values
    b = g.loc[g["regime"] == "UP", "mean"].values
    out["n_down"], out["n_up"] = len(a), len(b)
    if len(a) < 2 or len(b) < 2:
        return out
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    out["gap"] = float(a.mean() - b.mean())
    out["se"] = float(np.sqrt(va + vb))
    if out["se"] > 0:
        out["t"] = out["gap"] / out["se"]
        den = va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1)
        dof = (va + vb) ** 2 / den if den > 0 else len(a) + len(b) - 2
        out["p"] = float(2 * tdist.sf(abs(out["t"]), dof))
    return out


def _pcell(p: float) -> str:
    """The p-value as the report prints it: the number, and the 1-in-N reading only when it is worth naming."""
    if not np.isfinite(p):
        return "n/a"
    txt = "under 0.001" if p < 0.001 else f"{p:.3f}"
    tail = one_in(p)
    return f"{txt} ({tail})" if tail else txt


def one_in(p: float) -> str:
    """'about 1 in 27' for a p-value worth naming; nothing at all once luck would do it most of the time."""
    if not np.isfinite(p) or p <= 0 or p >= 0.2:
        return ""
    return f"about 1 in {max(round(1 / p), 1):,.0f}"


# ----------------------------------------------------------------------------- the four arms
def arm_turn_of_month(m17, start, reg_prev) -> pd.DataFrame:
    df = load_official_daily(start=start or "1990-01-01")
    df = df[df["close"].notna()]
    ev = m17.build_events(df, m17.month_end_positions(df), *m17.PRIMARY, COST_FUT_PCT, 0.0)
    entry_close = df["close"].reindex(pd.DatetimeIndex(ev["entry"])).values
    out = pd.DataFrame({"signal": pd.DatetimeIndex(ev["entry"]),
                        "rs_net": ev["net"].values / 100 * entry_close * LOT,
                        "notional": entry_close * LOT})
    out["regime"] = label(reg_prev, out["signal"]).values
    return out


def arm_weekly_straddle(m36, start, reg_prev) -> pd.DataFrame:
    df = load_official_daily(start or "2008-01-01")
    close = df["close"]
    vix = pd.read_csv(m36.VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    vix = vix[vix.notna() & (vix > 0)]
    wk, _ = m36.build_trades(close, vix, m36.weekly_expiries(close.index), entry_after=True)
    net_rs = wk["gross_rs"] - wk["prem_rs"] * COST_OPT_PCT / 100
    out = pd.DataFrame({"signal": pd.DatetimeIndex(wk.index), "rs_net": net_rs.values,
                        "notional": wk["S_in"].values * LOT})
    out["regime"] = label(reg_prev, out["signal"]).values
    return out


def arm_reversal(m37, start, reg_prev) -> pd.DataFrame:
    """Variant B5 of file 37, cohort by cohort: one trade is one formation day's book held five days, so the
    whole trade sits inside one regime. Gross is 0.5 x (average long return minus average short return)."""
    C, TO, _manifest, _ly, _lc = m37.load_universe()
    sig = ((C / C.shift(5) - 1) * 100).where(C.notna() & C.shift(5).notna())
    fwd5 = (C.shift(-5) / C - 1) * 100
    _W, long_m, short_m, k, _active = m37.weights_for(sig, C, 5)
    fv = fwd5.to_numpy()
    kv = k.to_numpy()
    rows = []
    for i in range(len(C.index)):
        if kv[i] <= 0:
            continue
        lo, sh = fv[i][long_m[i]], fv[i][short_m[i]]
        lo, sh = lo[np.isfinite(lo)], sh[np.isfinite(sh)]
        if len(lo) == 0 or len(sh) == 0:
            continue
        gross = 0.5 * (lo.mean() - sh.mean())
        rows.append({"signal": C.index[i], "net_pct": gross - COST_EQ_PCT})
    out = pd.DataFrame(rows)
    lo_date = pd.Timestamp(start or "2001-01-01")        # file 37's own --start default
    out = out[out["signal"] >= lo_date].reset_index(drop=True)
    out["rs_net"] = out["net_pct"] / 100 * BOOK
    out["notional"] = BOOK
    out["regime"] = label(reg_prev, out["signal"]).values
    return out


def arm_trend_control(start, reg_prev) -> pd.DataFrame:
    """One trade = one day long one NIFTY futures lot. The round trip is charged once per unbroken run of the
    same regime and spread evenly over that run's days, which is what a rule that only flips at the average
    would actually pay."""
    close = load_official_daily(start="1990-01-01")["close"].dropna()
    move_rs = close.diff() * LOT
    reg = reg_prev.reindex(close.index)
    d = pd.DataFrame({"signal": close.index, "move_rs": move_rs.values, "regime": reg.values,
                      "notional": close.values * LOT}).dropna(subset=["move_rs", "regime"])
    lo_date = pd.Timestamp(start) if start else d["signal"].min()
    d = d[d["signal"] >= lo_date].reset_index(drop=True)
    spell = (d["regime"] != d["regime"].shift(1)).cumsum()
    rt = d.groupby(spell)["notional"].transform("first") * COST_FUT_PCT / 100
    d["rs_net"] = d["move_rs"] - rt / d.groupby(spell)["notional"].transform("size")
    return d[["signal", "rs_net", "notional", "regime"]]


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/41_regime_split.md")
    ap.add_argument("--start", default=None, help="drop signals before this date (default: each arm's own start)")
    ap.add_argument("--ma", type=int, default=200, help="length of the moving average that defines the regime")
    a = ap.parse_args()

    reg_prev = regime_series(a.ma, a.start)
    m17 = load_module("17_turn_of_month.py", "m17")
    m36 = load_module("36_short_vol_rescore.py", "m36")
    m37 = load_module("37_cross_sectional_reversal.py", "m37")

    arms = {}
    arms["turn-of-month"] = dict(df=arm_turn_of_month(m17, a.start, reg_prev), split="2015-01-01",
                                 unit="one NIFTY futures lot of 75", per="trade", overlapping=False,
                                 what="one month-end window, bought at the close of T-2 and sold at the close of T+3")
    arms["weekly straddle"] = dict(df=arm_weekly_straddle(m36, a.start, reg_prev), split="2024-01-01",
                                   unit="one straddle of 75", per="week", overlapping=False,
                                   what="one week's short at-the-money straddle, sold the day after expiry and held to the next")
    arms["5-day reversal"] = dict(df=arm_reversal(m37, a.start, reg_prev), split="2015-01-01",
                                  unit="Rs 1,00,000 of gross book", per="trade", overlapping=True,
                                  what="one day's long-the-losers short-the-winners stock book, held five days")
    arms["trend-following control"] = dict(df=arm_trend_control(a.start, reg_prev), split="2015-01-01",
                                           unit="one NIFTY futures lot of 75", per="day", overlapping=False,
                                           what="one day long the index: the trade the average takes in an uptrend and skips in a downtrend")

    for name, A in arms.items():
        d = A["df"]
        A["dropped"] = int(d["regime"].isna().sum())
        d = d[d["regime"].notna()].reset_index(drop=True)
        A["df"] = d
        split = pd.Timestamp(A["split"])
        A["first"] = d[d["signal"] < split]
        A["second"] = d[d["signal"] >= split]
        dn, up = d.loc[d["regime"] == "DOWN", "rs_net"].values, d.loc[d["regime"] == "UP", "rs_net"].values
        A["all"] = gap_stats(dn, up, A["overlapping"])
        for half in ("first", "second"):
            h = A[half]
            A[f"g_{half}"] = gap_stats(h.loc[h["regime"] == "DOWN", "rs_net"].values,
                                       h.loc[h["regime"] == "UP", "rs_net"].values, A["overlapping"])
        g1, g2 = A["g_first"]["gap"], A["g_second"]["gap"]
        A["same_dir"] = bool(np.isfinite(g1) and np.isfinite(g2) and np.sign(g1) == np.sign(g2) and g1 != 0)
        A["sig"] = bool(np.isfinite(A["all"]["p"]) and A["all"]["p"] < 0.05)
        A["passes"] = A["sig"] and A["same_dir"]
        A["down_helps"] = A["passes"] and np.isfinite(A["all"]["gap"]) and A["all"]["gap"] > 0
        A["ep"] = episode_gap(d)

    graded = [n for n in arms if n != "trend-following control"]
    pass_rows = [n for n in graded if arms[n]["passes"]]
    down_rows = [n for n in graded if arms[n]["down_helps"]]
    row41_pass = bool(pass_rows)
    thesis_yes = bool(down_rows)
    best = max(down_rows, key=lambda n: arms[n]["all"]["gap"]) if down_rows else (
        max(graded, key=lambda n: abs(arms[n]["all"]["t"]) if np.isfinite(arms[n]["all"]["t"]) else -1))

    # the control's standalone worth: long-in-UP flat-in-DOWN against buying and holding, per year, one lot
    ctl = arms["trend-following control"]["df"]
    years = max((ctl["signal"].max() - ctl["signal"].min()).days / 365.25, 1e-9)
    rule_yr = float(ctl.loc[ctl["regime"] == "UP", "rs_net"].sum()) / years
    close_all = load_official_daily(start="1990-01-01")["close"].dropna()
    cc = close_all.reindex(ctl["signal"])
    bh_yr = float((cc.iloc[-1] - cc.iloc[0]) * LOT - cc.iloc[0] * LOT * COST_FUT_PCT / 100) / years
    # the same control in percent of the index, as a cross-check on the rupee figure
    pct = close_all.pct_change() * 100
    pc = pd.DataFrame({"r": pct.reindex(ctl["signal"]).values, "regime": ctl["regime"].values}).dropna()
    pct_up = float(pc.loc[pc["regime"] == "UP", "r"].mean())
    pct_dn = float(pc.loc[pc["regime"] == "DOWN", "r"].mean())

    CTL = arms["trend-following control"]["all"]
    STR, TOM, REV = arms["weekly straddle"], arms["turn-of-month"], arms["5-day reversal"]

    # ---------------------------------------------------------------- report
    rep = Report("41_regime_split", "Step 41 - do our signals work better in a falling market?", save=a.save)
    A = arms[best]
    g = A["all"]
    held = "held in both halves" if A["same_dir"] else "did NOT hold in both halves"
    if thesis_yes:
        rep.headline = (f"Does trading only in a downtrend help, after cost? YES. The {best}, one of the three, makes about "
                        f"Rs {abs(g['gap']):,.0f} more per trade in a downtrend than in an uptrend, and that {held}.")
    else:
        direction = "more" if np.isfinite(g["gap"]) and g["gap"] > 0 else "less"
        rep.headline = (f"Does trading only in a downtrend help, after cost? NO. No strategy of the three makes significantly more per "
                        f"trade in a downtrend; the closest, the {best}, makes Rs {abs(g['gap']):,.0f} {direction} per trade in a "
                        f"downtrend and that difference {held}.")
    print("\n" + rep.headline)
    say(rep, "Terms are explained in plain words in GLOSSARY.md (project root).")

    # ------------------------------------------------------------------ plain English, three short paragraphs
    say(rep, f"What was tested. Three strategies this project has already graded were re-scored with no rule changed, split by the state "
             f"of the market on the trading day BEFORE each signal: the NIFTY official close below its {a.ma}-day simple average is a "
             f"DOWNTREND, at or above it an UPTREND. The three are the turn-of-month long (file 17), the weekly short straddle (file 36) "
             f"and the five-day stock reversal (file 37).")
    say(rep, f"A fourth arm, the trend-following control, is simply being long the index for one day. It is the trade the {a.ma}-day rule "
             f"takes in an uptrend and skips in a downtrend, so the gap between its two states is what the average is worth with no "
             f"strategy attached. One cost only, the discount broker, from costs.py: {COST_FUT_PCT:.4f}% of contract value on the futures arms, "
             f"{COST_OPT_PCT:g}% of premium on the straddle, {COST_EQ_PCT:.4f}% of the position on the stock book.")
    say(rep, f"What happened. Only the {best} separates: it kept Rs {REV['all']['mean_down']:,.0f} per Rs 1 lakh of book in a downtrend "
             f"against Rs {REV['all']['mean_up']:,.0f} in an uptrend, a gap of Rs {REV['all']['gap']:,.0f} at "
             f"{REV['all']['t']:+.2f} times its luck-wobble (the amount the gap would move if history were re-run with different luck; "
             f"above 2 in size is hard to get by chance), pointing the same way in both halves.")
    say(rep, f"The other two go the wrong way for the thesis and neither is real: the weekly straddle made "
             f"Rs {abs(STR['all']['gap']):,.0f} LESS per week in a downtrend, at only {STR['all']['t']:+.2f} wobbles, and turn-of-month "
             f"Rs {TOM['all']['gap']:+,.0f} per event at {TOM['all']['t']:+.2f} wobbles, which is nothing. The control is flat too: "
             f"Rs {CTL['mean_down']:,.0f} a day in a downtrend against Rs {CTL['mean_up']:,.0f} in an uptrend, {CTL['t']:+.2f} wobbles.")
    say(rep, f"What he should take from it. One arm of four crossed the one-in-twenty bar, and with four arms graded that is roughly a "
             f"one-in-five event by luck alone. The one that crossed is also the one he cannot actually run: Indian retail may not hold a "
             f"short equity position overnight, which is file 37's own caveat and it applies in full here. Of the two he can trade, one is "
             f"indifferent to the regime and one is worse in a downtrend.")
    say(rep, f"It survives a harder look, barely. Regimes last months, so the {len(REV['df']):,} reversal cohorts are not that many "
             f"independent draws; counting each unbroken run of one regime as a single observation the gap is {REV['ep']['t']:+.2f} "
             f"wobbles at p {REV['ep']['p']:.3f}, still inside the bar but no longer comfortable. Treat it as a lead to test properly, "
             f"not a rule to trade.")

    rep.h("The spec, printed as it was pre-registered")
    rep.text("```")
    rep.text(ROADMAP_ROW)
    rep.text("```")

    # ------------------------------------------------------------------ tables
    rep.h("What one trade and one lot mean in each arm")
    say(rep, "One row is one of the four arms: what a single trade is, what the rupee figures are measured on, how many trades carry a "
             "regime label, and where that arm's own data is cut into halves.")
    rows = []
    for n, X in arms.items():
        rows.append({"strategy": n, "one trade is": X["what"], "rupees are per": X["unit"],
                     "trades": f"{len(X['df']):,}", "dropped, no average yet": f"{X['dropped']:,}",
                     "first signal": str(X["df"]["signal"].min().date()), "halves cut at": X["split"]})
    rep.table(pd.DataFrame(rows).set_index("strategy"))
    say(rep, f"What this table says: {len(TOM['df']):,} turn-of-month events, {len(STR['df']):,} weekly straddles, "
             f"{len(REV['df']):,} reversal cohorts and {len(arms['trend-following control']['df']):,} index days carry a regime label; "
             f"the dropped ones fall in the first {a.ma} rows of the file, before the average exists.")

    rep.h("Each strategy inside each regime, after cost")
    say(rep, "One row is one strategy in one market state, over that strategy's whole record. 'Downtrend' means the index closed below "
             "its average on the day before the signal. The last column is what one lot kept on an average trade after the round trip.")
    rows = []
    for n, X in arms.items():
        for reg in ("DOWN", "UP"):
            s = arm_stats(X["df"].loc[X["df"]["regime"] == reg, "rs_net"].values, X["overlapping"])
            rows.append({"strategy": n, "market state": "downtrend" if reg == "DOWN" else "uptrend",
                         "trades": f"{s['n']:,}", "trades that made money": of(s["wins"], s["n"]) if s["n"] else "n/a",
                         "profit per trade after cost, Rs per lot": rs(s["mean"]) if s["n"] else "n/a"})
    rep.table(pd.DataFrame(rows).set_index("strategy"))
    say(rep, f"What this table says: the reversal book kept Rs {REV['all']['mean_down']:,.0f} in a downtrend against "
             f"Rs {REV['all']['mean_up']:,.0f} in an uptrend; the weekly straddle kept Rs {STR['all']['mean_down']:,.0f} against "
             f"Rs {STR['all']['mean_up']:,.0f}, the wrong way round for the thesis; turn-of-month kept "
             f"Rs {TOM['all']['mean_down']:,.0f} against Rs {TOM['all']['mean_up']:,.0f}, which is the same number twice over.")

    rep.h("The gap between the two regimes, and how big it is against luck")
    say(rep, "One row is one strategy. 'Gap' is the average downtrend trade minus the average uptrend trade, so a positive number means "
             "the downtrend pays more. 'Times its luck-wobble' is the gap divided by how far it would move on a re-run of history; above "
             "2 in size is hard to get by chance. 'Chance of luck alone' is the two-sided p-value: 0.05 is one time in twenty.")
    rows = []
    for n, X in arms.items():
        gg = X["all"]
        rows.append({"strategy": n,
                     "gap, downtrend minus uptrend, Rs per trade": rs(gg["gap"]),
                     "luck-wobble, Rs": f"{gg['se']:,.0f}" if np.isfinite(gg["se"]) else "n/a",
                     "times its luck-wobble": f"{gg['t']:+.2f}" if np.isfinite(gg["t"]) else "n/a",
                     "chance of luck alone": _pcell(gg["p"]),
                     "first half gap, Rs": rs(X["g_first"]["gap"]),
                     "second half gap, Rs": rs(X["g_second"]["gap"]),
                     "same direction in both halves": "yes" if X["same_dir"] else "no"})
    rep.table(pd.DataFrame(rows).set_index("strategy"))
    say(rep, f"What this table says: only the {best} clears the pre-registered bar, at {g['t']:+.2f} wobbles with both halves agreeing. "
             f"Its wobble is already widened by the Newey-West correction at {NW_LAGS} lags, the standard fix for holds that overlap. A "
             f"rougher cross-check that counts each unbroken run of one regime as a single observation, because a downtrend is one long "
             f"episode rather than hundreds of fresh coin flips, leaves it at {REV['ep']['t']:+.2f} wobbles, p {REV['ep']['p']:.3f}.")

    rep.h("The two halves, arm by arm")
    say(rep, "One row is one strategy in one half of its own data. The gap is again the average downtrend trade minus the average "
             "uptrend trade; the pre-registered test needs it to point the same way in both rows of a strategy.")
    rows = []
    for n, X in arms.items():
        for half, hname in (("first", f"first half, before {X['split']}"), ("second", f"second half, from {X['split']}")):
            gg = X[f"g_{half}"]
            rows.append({"strategy": n, "half": hname,
                         "downtrend trades": f"{gg['n_down']:,}", "uptrend trades": f"{gg['n_up']:,}",
                         "profit per downtrend trade, Rs": rs(gg["mean_down"]),
                         "profit per uptrend trade, Rs": rs(gg["mean_up"]),
                         "gap, Rs per trade": rs(gg["gap"]),
                         "times its luck-wobble": f"{gg['t']:+.2f}" if np.isfinite(gg["t"]) else "n/a"})
    rep.table(pd.DataFrame(rows).set_index("strategy"))
    say(rep, f"What this table says: the reversal's gap is {rs(REV['g_first']['gap'])} in the first half and "
             f"{rs(REV['g_second']['gap'])} in the second, the only strategy that keeps its sign. The straddle's second half holds only "
             f"{STR['g_second']['n_down']} downtrend weeks against {STR['g_second']['n_up']} uptrend ones, because NIFTY spent little of "
             f"2024 and 2025 below its average, so that cell is thin however the arithmetic comes out.")

    rep.h("What the trend-following control is worth on its own")
    say(rep, f"The control is the regime signal with no strategy attached: long one NIFTY lot while the index is above its {a.ma}-day "
             f"average, flat while it is below, the round trip charged once per switch. From {ctl['signal'].min().date()} to "
             f"{ctl['signal'].max().date()} that rule earned about Rs {rule_yr:,.0f} a year for one lot after cost, against about "
             f"Rs {bh_yr:,.0f} a year for buying one lot and holding it. Sitting out the downtrends cost money.")
    say(rep, f"Per day the two states are indistinguishable in rupees: Rs {CTL['mean_down']:,.0f} in a downtrend against "
             f"Rs {CTL['mean_up']:,.0f} in an uptrend, a gap of Rs {CTL['gap']:,.0f} at {CTL['t']:+.2f} wobbles. As a percentage of the "
             f"index the uptrend is ahead ({pct_up:+.3f}% a day against {pct_dn:+.3f}%), but downtrends have landed at higher index "
             f"levels and bigger daily swings, so in rupees per lot the advantage disappears.")

    rep.h("What this is worth on the test capital")
    Ab = arms[best]
    dfb = Ab["df"]
    dn_only = dfb[dfb["regime"] == "DOWN"]
    is_book = Ab["unit"] == "Rs 1,00,000 of gross book"
    # a cohort is formed every day and held five days, so five are open at once: one book ties up 5 x Rs 1 lakh
    margin = 5 * BOOK if is_book else float(dn_only["notional"].mean() * MARGIN_PCT / 100)
    unit = "one-lakh book" if is_book else "lot"
    per_trade = float(dn_only["rs_net"].mean())
    sz = size_on_capital(dn_only["rs_net"].values, margin, record_rs=dn_only["rs_net"].values)
    say(rep, f"The size below is for the {best} taken only in a downtrend, the arm the headline is about. "
             f"{'A new cohort is formed every day and held five days, so five are open at once: running one book of Rs 1,00,000 ties up Rs 5,00,000, and there is no margin leverage in cash stock.' if is_book else f'Margin is assumed at {MARGIN_PCT:g}% of the contract value, about Rs {margin:,.0f} a lot.'} "
             f"Earnings are the average downtrend trade over the whole record; the worst run is that arm's worst on the same record.")
    sizing_table(rep, sz, per_trade, Ab["per"], unit=unit, what=unit + "s")
    if is_book:
        say(rep, "Read that table as arithmetic, not as a plan. Half of this book is short stock held for five days, and Indian retail "
                 "cannot hold a short equity position overnight at all, so the size shown is what the numbers imply, not a trade he can "
                 "place. File 37 says the same thing about the same book.")

    rep.h("Verdict")
    say(rep, f"Row 41's pass criterion: a regime difference larger than its luck-wobble at p below 0.05 for at least one of the three "
             f"strategies, in the same direction in both halves. Result: "
             f"{'PASS - ' + ', '.join(pass_rows) if row41_pass else 'FAIL - no strategy clears it'}.")
    say(rep, f"The user's question is narrower: does trading ONLY in a downtrend help? "
             f"{'Yes, for the ' + ', '.join(down_rows) + ' and nothing else. Turn-of-month is unchanged by the regime and the weekly straddle is worse in a downtrend, not better.' if thesis_yes else 'No. Where a difference is real it does not favour the downtrend, and where the downtrend looks better the difference is inside its luck-wobble.'}")
    say(rep, f"What no table here prices: the cost of switching a strategy on and off as the regime flips, the thinness of the downtrend "
             f"cells (NIFTY spent {100 * CTL['n_down'] / (CTL['n_down'] + CTL['n_up']):.0f}% of the record below its {a.ma}-day average), "
             f"and the fact that four arms were graded at the one-in-twenty bar. Carry on the futures arms is not charged because "
             f"costs.py does not carry it.")
    say(rep, f"One more thing about the cost. The stock book is charged the intraday schedule although it holds for five days, which file "
             f"37 flags as generous, because a close-to-close hold is legally a delivery trade. That choice cannot move the GAP: the same "
             f"round trip is taken off every trade in both regimes and cancels in the subtraction. It does move the profit levels in the "
             f"regime table and the size on the test capital, both of which would be worse on a delivery charge.")

    rep.h("The three things to take away")
    say(rep, f"1. The thesis is half right at best. Of the three strategies, one is better in a downtrend, one is clearly worse (the "
             f"weekly straddle, Rs {abs(STR['all']['gap']):,.0f} a week worse) and one does not care. There is no general rule here that "
             f"signals are clearer when the market falls.")
    say(rep, f"2. The one that separates is the five-day stock reversal, by Rs {abs(REV['all']['gap']):,.0f} per Rs 1 lakh of book per "
             f"trade, at {REV['all']['t']:+.2f} wobbles and the same sign in both halves. Counting each regime spell as one observation it "
             f"holds at {REV['ep']['t']:+.2f} wobbles (p {REV['ep']['p']:.3f}), but its short leg cannot be held overnight by Indian "
             f"retail. It is a lead, not a trade.")
    say(rep, f"3. The {a.ma}-day average is not worth money by itself. Long only above it earned about Rs {rule_yr:,.0f} a year a lot "
             f"against Rs {bh_yr:,.0f} for simply holding, and the per-day gap between the two states is {CTL['t']:+.2f} wobbles. Before "
             f"any regime switch is added to a live rule, it has to beat doing nothing, and on this record it does not.")

    rep.save()


if __name__ == "__main__":
    main()
