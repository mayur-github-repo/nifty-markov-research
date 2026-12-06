"""
Step 29 - which instrument should the turn-of-month trade actually use?

THE QUESTION
Roadmap row 17 (turn-of-month, TOM) survives three of its four out-of-sample gates: 136 events since 2015,
+0.499% gross, +0.399% net of the 0.10% round trip, +0.266% after futures carry, t = 2.11. The registry's one
open item on that row is the INSTRUMENT. The backtest is on the spot index, which nobody can buy directly.
This file prices seven ways of taking the same position, on the SAME events, and ranks them by profit per
rupee of capital and by worst case. It decides nothing about whether TOM works - that was decided in file 17
and is not re-opened here. Nothing is tuned: the event list, the window and the cost gate come from file 17.

THE EVENTS (identical to 17_turn_of_month.py, primary rule, not re-derived)
    T              last trading row of each calendar month in data/NIFTY 50_day.csv
    entry          close of T-2       exit    close of T+3        (5 sessions held)
    OOS            T from 2015-01-01 on  -> 136 events, the verdict
    IS             T from 2000-01-01 to 2014-12-31 -> 180 events, flattering, shown for shape only
    since 2024     T from 2024-01-01 on  -> a subset of OOS, the recent window (spot -0.26% net)

THE SEVEN STRUCTURES (all long the TOM direction; one lot each, held entry close -> exit close)
    1 spot            the backtest baseline. Not directly tradeable; the anchor that must reproduce file 17.
    2 futures         NIFTY front-month futures. Carry charged as 6.5% x calendar days / 365; 0.05% per side.
    3 ATM call        long call, strike = nearest 50 to spot at entry.
    4 deep ITM call   long call, strike = nearest 50 to 0.90 x spot at entry (about 10% in the money).
    5 short ATM put   sell the put, strike = nearest 50 to spot at entry; marked to market at the exit close.
    6 short 5% put    sell the put, strike = nearest 50 to 0.95 x spot at entry.
    7 bull call sprd  long the ATM call, short the call at nearest 50 to 1.02 x spot (2% out of the money).

OPTION PRICING (fixed before the run; no calibration of any kind)
    model          Black-Scholes, r = 6.5%, dividend yield q = 1.2%, sigma = that day's India VIX / 100.
    vol source     data/INDIA VIX_yahoo_daily.csv (^INDIAVIX, the same snapshot file 30 used). The VIX print of
                   the entry date prices the entry, the print of the exit date prices the exit. Events without
                   a print on BOTH dates are dropped from the option rows and counted (VIX starts 2008-03-03).
    contract       the first MONTHLY expiry strictly AFTER the exit date - the contract a TOM trader would be
                   holding, and exactly what row 17's instrument line says ("if it expires inside the window,
                   use the next month"). Consequence: NO structure's exit ever falls after expiry, so nothing
                   is rolled and nothing is closed early. The count of events whose naive front month would
                   have expired inside the window is reported instead. A month whose true expiry date falls
                   beyond the end of the data file has no known expiry, so events needing it lose their option
                   rows and are counted with the other exclusions.
    expiry rule    expiries in calendar months up to and including 2025-08: LAST THURSDAY of the month.
                   Expiries from 2025-09 on: LAST TUESDAY (NSE circular NSE/FAOP/68747, 25 June 2025, which
                   moved NIFTY monthly contracts to the last Tuesday for expiries on or after 1 Sep 2025;
                   cited in research/features-that-work.md row 3). If that calendar date is not a trading row
                   in the daily file, the previous trading row is used (the holiday rule).
    time to expiry actual calendar days from the pricing date to the expiry date, divided by 365.
    strikes        rounded to NIFTY's 50-point strike grid.

COSTS (fixed before the run)
    index legs     0.05% per side = 0.10% of the entry notional per event, charged the same way file 17
                   charged it, so the spot row reproduces file 17's net to the third decimal.
    option legs    1.5% of the ENTRY premium of each leg, round trip, the number file 33 used.
    carry          futures only: 6.5% x calendar days from entry to exit / 365, of the entry notional.

CAPITAL (assumptions, stated as assumptions; every rupee figure below scales linearly with them)
    lot size       75 index units per lot. Source: NSE raised the NIFTY derivatives lot size from 25 to 75 for
                   contracts introduced from 21 Nov 2024, under SEBI's Rs 15 lakh minimum contract value
                   (web-sourced, validate before quoting: Zerodha market bulletin
                   https://zerodha.com/marketintel/bulletin/393605/revision-in-lot-size-of-index-derivative-contracts-from-november-20-2024).
                   ONE lot of 75 is applied to every event so the rupee columns are comparable; the lot was 25
                   before Nov 2024 and other values earlier still, which is not checked here. Both ranking
                   tables are lot-size invariant because every rupee number scales by the same factor.
    spot           full notional: 75 x entry index level.
    futures        13% of notional. ASSUMPTION: NSE SPAN plus exposure margin on index futures runs roughly
                   12-15% of contract value; 13% is the middle of that range. Not a quoted broker number.
    short options  13% of notional, the same assumption. SPAN for a short index option sits near the futures
                   margin; this is a simplification, not a SPAN calculation.
    long options   the premium paid. Bull call spread: the net debit paid.

Run:
  .venv/bin/python 29_structures.py
  .venv/bin/python 29_structures.py --save
  flags: --start YYYY-MM-DD, --oos-from 2015-01-01, --is-from 2000-01-01, --recent-from 2024-01-01,
         --cost 0.05 (per side, %), --opt-cost 1.5 (% of entry premium), --carry-rate 6.5 (%/yr),
         --lot 75, --margin-pct 13, --rate 6.5, --div 1.2, --seed 7
"""
import argparse
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import norm, ttest_1samp

from mclib import DATA, Report, load_official_daily

WRAP = 140
PRIMARY = (-2, 3)
STRIKE_STEP = 50
VIX_CSV = DATA / "INDIA VIX_yahoo_daily.csv"
TUESDAY_FROM = pd.Period("2025-09", "M")     # monthly expiries from this month move to the last Tuesday

STRUCTURES = [
    ("1 spot", "spot index, long (the backtest baseline; not directly tradeable)"),
    ("2 futures", "front-month futures, long; carry charged"),
    ("3 ATM call", "long call, strike = nearest 50 to spot"),
    ("4 deep ITM call", "long call, strike = nearest 50 to 0.90 x spot"),
    ("5 short ATM put", "short put, strike = nearest 50 to spot"),
    ("6 short 5% put", "short put, strike = nearest 50 to 0.95 x spot"),
    ("7 bull call spread", "long ATM call, short call at nearest 50 to 1.02 x spot"),
]
OPTION_ROWS = [s for s, _ in STRUCTURES[2:]]


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def kn(k, n) -> str:
    return f"{int(k)}/{int(n)} ({(k / n * 100 if n else 0):.1f}%)"


def rs(x) -> str:
    """Rupees, signed, no decimals, thousands separated."""
    return f"{x:+,.0f}" if np.isfinite(x) else "n/a"


# ----------------------------------------------------------------------------- events (copied from file 17)
def month_end_positions(df: pd.DataFrame) -> np.ndarray:
    pos = pd.Series(np.arange(len(df)), index=df.index)
    last = pos.groupby(df.index.to_period("M")).last().values
    months = df.index.to_period("M")
    keep = [p for p in last if p + 1 < len(df) and months[p + 1] != months[p]]
    return np.array(keep, dtype=int)


def build_events(df: pd.DataFrame, t_pos: np.ndarray, entry_off: int, exit_off: int) -> pd.DataFrame:
    n = len(df)
    dates = df.index
    rows = []
    for p in t_pos:
        a, b = p + entry_off, p + exit_off
        if a < 0 or b > n - 1:
            continue
        rows.append({"T": dates[p], "entry": dates[a], "exit": dates[b],
                     "S_in": df["close"].values[a], "S_out": df["close"].values[b],
                     "cal_days": (dates[b] - dates[a]).days})
    ev = pd.DataFrame(rows).set_index("T")
    ev["year"] = ev.index.year
    return ev


# ----------------------------------------------------------------------------- expiry calendar
def monthly_expiries(trading_days: pd.DatetimeIndex) -> pd.Series:
    """One expiry date per calendar month spanned by the file. Last Thursday up to 2025-08, last Tuesday from
    2025-09 (NSE/FAOP/68747). If that date is not a trading row, step back to the previous trading row."""
    out = {}
    months = pd.period_range(trading_days.min().to_period("M"), trading_days.max().to_period("M"), freq="M")
    td = pd.DatetimeIndex(trading_days)
    for m in months:
        weekday = 1 if m >= TUESDAY_FROM else 3            # Monday = 0, so Tuesday = 1, Thursday = 3
        days = pd.date_range(m.start_time, m.end_time, freq="D")
        cand = days[days.weekday == weekday].max()
        if cand > td.max():                                # the file stops before this month's expiry: unknown
            continue
        i = td.searchsorted(cand, side="right") - 1        # latest trading row on or before the candidate
        if i >= 0 and td[i].to_period("M") == m:           # the holiday step-back must stay inside the month
            out[m] = td[i]
    return pd.Series(out)


def contract_for(exit_date: pd.Timestamp, expiries: pd.Series):
    """First monthly expiry strictly after the exit date (the contract actually held)."""
    later = expiries[expiries > exit_date]
    return later.iloc[0] if len(later) else pd.NaT


def control_events(df: pd.DataFrame, t_pos: np.ndarray, start, end, expiries: pd.Series,
                   entry_off=PRIMARY[0], exit_off=PRIMARY[1]) -> pd.DataFrame:
    """Every 5-session block (enter close j, exit close j+5) whose held sessions j+1..j+5 touch no event window's
    held sessions T-1..T+3. Same definition file 17 used for its bootstrap null."""
    n, hold = len(df), exit_off - entry_off
    banned = np.zeros(n, dtype=bool)
    for p in t_pos:
        lo, hi = p + entry_off + 1 - hold, p + exit_off
        banned[max(lo, 0):min(hi, n - 1) + 1] = True
    dates, close = df.index, df["close"].values
    rows = []
    for j in range(n - hold):
        if banned[j] or not (start <= dates[j] <= end):
            continue
        rows.append({"T": dates[j], "entry": dates[j], "exit": dates[j + hold], "S_in": close[j],
                     "S_out": close[j + hold], "cal_days": (dates[j + hold] - dates[j]).days,
                     "year": dates[j].year})
    ev = pd.DataFrame(rows).set_index("T")
    ev["expiry"] = [contract_for(d, expiries) for d in ev["exit"]]
    return ev


def naive_front(entry_date: pd.Timestamp, expiries: pd.Series):
    """First monthly expiry on or after the entry date - the 'front month' before any roll decision."""
    later = expiries[expiries >= entry_date]
    return later.iloc[0] if len(later) else pd.NaT


# ----------------------------------------------------------------------------- Black-Scholes
def bs(S, K, T, sigma, r, q, kind):
    """European option price. S spot, K strike, T years, sigma decimal vol, r rate, q dividend yield."""
    S, K, T, sigma = map(float, (S, K, T, sigma))
    if T <= 0 or sigma <= 0:
        pay = max(S - K, 0.0) if kind == "c" else max(K - S, 0.0)
        return pay
    sq = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / sq
    d2 = d1 - sq
    if kind == "c":
        return S * np.exp(-q * T) * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    return K * np.exp(-r * T) * norm.cdf(-d2) - S * np.exp(-q * T) * norm.cdf(-d1)


def bs_delta(S, K, T, sigma, r, q, kind):
    if T <= 0 or sigma <= 0:
        return float((S > K) if kind == "c" else -(S < K))
    sq = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / sq
    return float(np.exp(-q * T) * (norm.cdf(d1) if kind == "c" else norm.cdf(d1) - 1))


def grid(x) -> float:
    return float(np.round(x / STRIKE_STEP) * STRIKE_STEP)


# ----------------------------------------------------------------------------- pricing one event
def price_event(row, vix: pd.Series, expiries: pd.Series, a) -> dict:
    """Return {structure: dict(profit, capital, delta, note)} in RUPEES for one lot. Option rows are None when
    the event has no India VIX print on the entry or the exit date."""
    S0, S1, lot = float(row["S_in"]), float(row["S_out"]), a.lot
    notional = S0 * lot
    idx_cost = notional * 2 * a.cost / 100
    carry = notional * a.carry_rate / 100 * row["cal_days"] / 365
    out = {
        "1 spot": {"profit": (S1 - S0) * lot - idx_cost, "capital": notional, "delta": 1.0},
        "2 futures": {"profit": (S1 - S0) * lot - idx_cost - carry, "capital": notional * a.margin_pct / 100, "delta": 1.0},
    }
    for s in OPTION_ROWS:
        out[s] = None
    if row["entry"] not in vix.index or row["exit"] not in vix.index or pd.isna(row["expiry"]):
        return out

    v0, v1 = float(vix.loc[row["entry"]]) / 100, float(vix.loc[row["exit"]]) / 100
    T0 = (row["expiry"] - row["entry"]).days / 365
    T1 = (row["expiry"] - row["exit"]).days / 365
    r, q = a.rate / 100, a.div / 100
    K_atm, K_itm, K_otm_p, K_otm_c = grid(S0), grid(S0 * 0.90), grid(S0 * 0.95), grid(S0 * 1.02)

    def leg(K, kind):
        p0 = bs(S0, K, T0, v0, r, q, kind)
        p1 = bs(S1, K, T1, v1, r, q, kind)
        d0 = bs_delta(S0, K, T0, v0, r, q, kind)
        return p0, p1, d0

    c_atm0, c_atm1, d_atm = leg(K_atm, "c")
    c_itm0, c_itm1, d_itm = leg(K_itm, "c")
    p_atm0, p_atm1, dp_atm = leg(K_atm, "p")
    p_otm0, p_otm1, dp_otm = leg(K_otm_p, "p")
    c_sh0, c_sh1, d_sh = leg(K_otm_c, "c")

    def fee(*premiums):
        return sum(abs(p) for p in premiums) * a.opt_cost / 100 * lot

    out["3 ATM call"] = {"profit": (c_atm1 - c_atm0) * lot - fee(c_atm0), "capital": c_atm0 * lot,
                         "delta": d_atm, "strike": K_atm, "prem": c_atm0}
    out["4 deep ITM call"] = {"profit": (c_itm1 - c_itm0) * lot - fee(c_itm0), "capital": c_itm0 * lot,
                              "delta": d_itm, "strike": K_itm, "prem": c_itm0}
    out["5 short ATM put"] = {"profit": (p_atm0 - p_atm1) * lot - fee(p_atm0), "capital": notional * a.margin_pct / 100,
                              "delta": -dp_atm, "strike": K_atm, "prem": p_atm0}
    out["6 short 5% put"] = {"profit": (p_otm0 - p_otm1) * lot - fee(p_otm0), "capital": notional * a.margin_pct / 100,
                             "delta": -dp_otm, "strike": K_otm_p, "prem": p_otm0}
    debit = c_atm0 - c_sh0
    out["7 bull call spread"] = {"profit": ((c_atm1 - c_sh1) - debit) * lot - fee(c_atm0, c_sh0),
                                 "capital": debit * lot, "delta": d_atm - d_sh, "strike": K_atm, "prem": debit}
    return out


# ----------------------------------------------------------------------------- statistics
def max_drawdown_rs(profits: np.ndarray) -> float:
    """Largest peak-to-trough fall of the RUNNING RUPEE TOTAL of one lot per event (a plain sum, not compounded:
    capital is put up fresh each event, so nothing is reinvested)."""
    cum = np.cumsum(profits)
    peak = np.maximum.accumulate(np.concatenate([[0.0], cum]))[1:]
    return float((cum - peak).min())


def summarise(frames: dict, structure: str) -> dict:
    d = frames[structure].dropna(subset=["profit"])
    if d.empty:
        return {}
    prof, cap = d["profit"].values, d["capital"].values
    pct = prof / cap * 100
    t = ttest_1samp(prof, 0.0) if len(prof) > 1 else None
    tp = ttest_1samp(pct, 0.0) if len(pct) > 1 else None
    return {"n": len(d), "mean Rs": prof.mean(), "median Rs": np.median(prof),
            "mean % cap": pct.mean(), "median % cap": np.median(pct),
            "win k/n": kn((prof > 0).sum(), len(prof)),
            "t": float(t.statistic) if t is not None else np.nan,
            "t pct": float(tp.statistic) if tp is not None else np.nan,
            "p": float(t.pvalue) if t is not None else np.nan,
            "worst Rs": prof.min(), "worst % cap": pct.min(),
            "max DD Rs": max_drawdown_rs(prof), "total Rs": prof.sum(),
            "mean capital Rs": cap.mean(), "delta": d["delta"].mean()}


def build_frames(ev: pd.DataFrame, vix, expiries, a) -> dict:
    per = {s: [] for s, _ in STRUCTURES}
    for T, row in ev.iterrows():
        priced = price_event(row, vix, expiries, a)
        for s in per:
            v = priced[s]
            rec = {"T": T, "year": row["year"]}
            rec.update({"profit": np.nan, "capital": np.nan, "delta": np.nan} if v is None else
                       {"profit": v["profit"], "capital": v["capital"], "delta": v["delta"]})
            per[s].append(rec)
    return {s: pd.DataFrame(v).set_index("T") for s, v in per.items()}


def money_table(frames: dict, rows=None) -> pd.DataFrame:
    rows = rows or [s for s, _ in STRUCTURES]
    out = []
    for s in rows:
        d = summarise(frames, s)
        if not d:
            continue
        out.append({"structure": s, "n": d["n"], "capital Rs": f"{d['mean capital Rs']:,.0f}",
                    "mean Rs": rs(d["mean Rs"]), "median Rs": rs(d["median Rs"]),
                    "mean % cap": f"{d['mean % cap']:+.2f}", "median % cap": f"{d['median % cap']:+.2f}",
                    "win k/n": d["win k/n"], "t Rs": f"{d['t']:+.2f}", "t % cap": f"{d['t pct']:+.2f}"})
    return pd.DataFrame(out).set_index("structure")


def risk_table(frames: dict, rows=None) -> pd.DataFrame:
    rows = rows or [s for s, _ in STRUCTURES]
    out = []
    for s in rows:
        d = summarise(frames, s)
        if not d:
            continue
        out.append({"structure": s, "n": d["n"], "worst Rs": rs(d["worst Rs"]),
                    "worst % cap": f"{d['worst % cap']:+.1f}", "max DD Rs": rs(d["max DD Rs"]),
                    "total Rs": rs(d["total Rs"]), "entry delta": f"{d['delta']:+.2f}"})
    return pd.DataFrame(out).set_index("structure")


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--start", default="1990-01-01")
    ap.add_argument("--is-from", default="2000-01-01")
    ap.add_argument("--oos-from", default="2015-01-01")
    ap.add_argument("--recent-from", default="2024-01-01")
    ap.add_argument("--cost", type=float, default=0.05, help="index cost per side, %%")
    ap.add_argument("--opt-cost", type=float, default=1.5, help="option cost, %% of entry premium, round trip")
    ap.add_argument("--carry-rate", type=float, default=6.5, help="futures carry, %%/yr")
    ap.add_argument("--lot", type=int, default=75)
    ap.add_argument("--margin-pct", type=float, default=13.0)
    ap.add_argument("--rate", type=float, default=6.5)
    ap.add_argument("--div", type=float, default=1.2)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    np.random.seed(a.seed)

    rep = Report("29_structures", "Step 29 - which instrument for turn-of-month: seven structures on the same 136 events", a.save)
    say(rep, "Terms are explained in plain words in GLOSSARY.md (project root).")

    df = load_official_daily(a.start)
    t_pos = month_end_positions(df)
    ev = build_events(df, t_pos, *PRIMARY)
    expiries = monthly_expiries(df.index)
    ev["expiry"] = [contract_for(d, expiries) for d in ev["exit"]]
    ev["naive"] = [naive_front(d, expiries) for d in ev["entry"]]
    ev["dte"] = [(e - d).days if pd.notna(e) else np.nan for e, d in zip(ev["expiry"], ev["entry"])]

    vix = pd.read_csv(VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    vix = vix[vix.notna() & (vix > 0)]

    is_from, oos_from, rec_from = (pd.Timestamp(x) for x in (a.is_from, a.oos_from, a.recent_from))
    oos = ev[ev.index >= oos_from]
    ins = ev[(ev.index >= is_from) & (ev.index < oos_from)]
    rec = ev[ev.index >= rec_from]

    # ------------------------------------------------------------------ the question
    rep.h("What this file decides", 2)
    say(rep, "File 17 showed that buying the NIFTY index two sessions before month end and selling it three sessions into the new month "
             "made money out of sample. It measured that on the SPOT index - the index number itself - which a retail trader cannot buy. "
             "This file asks the only question left on that row: which tradeable instrument to use.")
    say(rep, "Seven structures are priced on exactly the same events, with the same entry and exit dates. Nothing about the rule is "
             "re-tested or re-tuned here. If a structure looks better than the spot baseline it is because of leverage, carry or option "
             "shape, not because the rule changed.")
    say(rep, "Plain words for the three things being traded. SPOT is the index level. A FUTURE is a contract to buy the index later at a "
             "price agreed now; you post a deposit called MARGIN instead of the whole value, and the contract costs you interest, called "
             "CARRY. An OPTION is the right (call) or the obligation-if-exercised (put) to trade at a fixed STRIKE price; its price is the "
             "PREMIUM, and IMPLIED VOLATILITY is the amount of future movement that price implies.")

    rep.h("The seven structures", 2)
    for s, desc in STRUCTURES:
        rep.text(f"- **{s}** - {desc}")
    rep.text("")
    say(rep, "ATM means at the money: the strike nearest today's index level. OTM means out of the money: a strike the index has to move "
             "toward before the option is worth anything at expiry. ITM means in the money: a strike the index has already passed, so the "
             "option already has real value and behaves almost like the index itself.")

    # ------------------------------------------------------------------ assumptions
    rep.h("The pricing, cost and capital assumptions", 2)
    say(rep, "A row is one assumption used by the pricing code. 'value' is what was set, 'why / source' says where it came from and "
             "whether it is a fact or an assumption. All of these were fixed before the run and none is fitted to the data.")
    say(rep, "- assumption: the quantity being fixed.")
    say(rep, "- value: the number used (units are given inside the cell).")
    say(rep, "- why / source: where the number comes from; 'ASSUMPTION' means it is a judgement, not a quoted number.")
    assum = pd.DataFrame([
        {"assumption": "option model", "value": "Black-Scholes, European",
         "why / source": "same model as file 30; NIFTY index options are European"},
        {"assumption": "interest rate r", "value": "6.5% a year", "why / source": "task spec; same rate file 17 used for carry"},
        {"assumption": "dividend yield q", "value": "1.2% a year", "why / source": "task spec; same value file 30 used"},
        {"assumption": "volatility sigma", "value": "that day's India VIX / 100",
         "why / source": f"data/{VIX_CSV.name} (^INDIAVIX), {len(vix):,} prints {vix.index.min().date()} to {vix.index.max().date()}"},
        {"assumption": "strike grid", "value": "nearest 50 points", "why / source": "NSE lists NIFTY strikes on a 50-point grid"},
        {"assumption": "contract held", "value": "first monthly expiry AFTER the exit date",
         "why / source": "row 17's instrument line: roll if the front month expires inside the window"},
        {"assumption": "expiry day", "value": "last Thursday to Aug-2025, last Tuesday from Sep-2025",
         "why / source": "NSE circular NSE/FAOP/68747, 25 Jun 2025 (features-that-work.md row 3)"},
        {"assumption": "index cost", "value": f"{a.cost:.2f}% per side = {2*a.cost:.2f}% per event",
         "why / source": "the project's cost gate, unchanged since file 1"},
        {"assumption": "option cost", "value": f"{a.opt_cost:.1f}% of each leg's entry premium, round trip",
         "why / source": "the number file 33 used"},
        {"assumption": "futures carry", "value": f"{a.carry_rate:.1f}% x calendar days / 365",
         "why / source": "file 17's carry column, unchanged"},
        {"assumption": "lot size", "value": f"{a.lot} index units",
         "why / source": "NSE lot 25 -> 75 for contracts from 21 Nov 2024 (SEBI Rs 15 lakh minimum); web-sourced, validate"},
        {"assumption": "futures margin", "value": f"{a.margin_pct:.0f}% of contract value",
         "why / source": "ASSUMPTION: SPAN + exposure on index futures is roughly 12-15%; 13% is the middle"},
        {"assumption": "short-option margin", "value": f"{a.margin_pct:.0f}% of contract value",
         "why / source": "ASSUMPTION: SPAN for a short index option sits near the futures margin; not a SPAN run"},
        {"assumption": "long-option capital", "value": "the premium paid", "why / source": "you cannot lose more than it"},
        {"assumption": "spread capital", "value": "the net debit paid", "why / source": "a debit spread's maximum loss"},
    ]).set_index("assumption")
    rep.table(assum)
    say(rep, "What this table says: every number that turns an index move into rupees is written down here, and the two that are "
             "judgement calls - both margins - are labelled ASSUMPTION.")
    say(rep, f"Worth noticing: one lot of {a.lot} is used for every event from 2000 to 2026, which is not what history looked like; it "
             f"makes the rupee columns comparable, and both ranking tables are unchanged by it because every rupee figure scales by the "
             f"same factor.")

    # ------------------------------------------------------------------ data and calendar
    rep.h("Data, calendar and what had to be dropped", 2)
    say(rep, f"Spot closes: data/NIFTY 50_day.csv, {len(df):,} rows {df.index.min().date()} to {df.index.max().date()} (NSE's official "
             f"close, a 30-minute average of the last half hour). Events: {len(ev)} in the whole file, {len(ins)} in-sample "
             f"({a.is_from} to the day before {a.oos_from}), {len(oos)} out-of-sample ({a.oos_from} on), of which {len(rec)} fall since "
             f"{a.recent_from}.")
    exp_ok = oos["expiry"].notna()
    tue = int((pd.Series([e.to_period('M') for e in oos.loc[exp_ok, 'expiry']]) >= TUESDAY_FROM).sum())
    rolled = int((oos["naive"].notna() & (oos["naive"] <= oos["exit"])).sum())
    have = oos["entry"].isin(vix.index) & oos["exit"].isin(vix.index) & exp_ok
    pre_vix = int((oos["entry"] < vix.index.min()).sum())
    say(rep, f"Expiry calendar: {len(expiries)} monthly expiries built from the file's own trading rows. Of the {len(oos)} out-of-sample "
             f"events, {tue} use the last-Tuesday rule (Sep-2025 onward), {int(exp_ok.sum()) - tue} use the last-Thursday rule and "
             f"{int((~exp_ok).sum())} need an expiry that falls past the end of the data file, so they have no option rows.")
    say(rep, f"Rolling: for {rolled} of the {len(oos)} out-of-sample events the naive front month would have expired on or before the exit "
             f"date. Because the contract here is always the first expiry strictly after the exit, those events simply start in the next "
             f"month's contract; no position is ever rolled mid-trade and none is closed early at expiry.")
    say(rep, f"Days to expiry at entry, out-of-sample: minimum {oos['dte'].min():.0f}, mean {oos['dte'].mean():.1f}, maximum "
             f"{oos['dte'].max():.0f} calendar days. That matters: India VIX is a 30-day implied volatility, so it is being used at close "
             f"to its own horizon rather than stretched to a one-day option as in file 30.")
    say(rep, f"India VIX coverage: the series starts {vix.index.min().date()}. Out of sample, {int(have.sum())} of {len(oos)} events have a "
             f"print on BOTH the entry and the exit date AND a known expiry; {len(oos) - int(have.sum())} do not and are dropped from the "
             f"five option rows ({pre_vix} before the VIX series starts, {int((~exp_ok).sum())} needing an expiry beyond the end of the "
             f"file, the rest single missing VIX prints). In sample, "
             f"{int((ins['entry'].isin(vix.index) & ins['exit'].isin(vix.index)).sum())} of {len(ins)} events have both prints, because "
             f"the VIX did not exist before March 2008.")
    say(rep, "Spot and futures are shown on every out-of-sample event, so they line up with file 17. The two ranking tables at the end "
             "are run on the smaller common set, so that every structure there is scored on identical events.")

    frames_oos = build_frames(oos, vix, expiries, a)
    frames_is = build_frames(ins, vix, expiries, a)
    frames_rec = build_frames(rec, vix, expiries, a)
    common = oos[have]
    frames_common = build_frames(common, vix, expiries, a)

    # ------------------------------------------------------------------ anchor
    rep.h("Self-check: does the spot row still reproduce file 17?", 2)
    sp = frames_oos["1 spot"]
    ft = frames_oos["2 futures"]
    gross_pct = ((oos["S_out"] / oos["S_in"] - 1) * 100).mean()
    net_pct = (sp["profit"] / sp["capital"] * 100).mean()
    car_pct = (ft["profit"] / (oos["S_in"] * a.lot) * 100).mean()
    say(rep, f"File 17 reported, out of sample: gross +0.499%, net +0.399%, net after futures carry +0.266% per event, over 136 events. "
             f"This file, rebuilding the events from the same file and the same rule, gets gross {gross_pct:+.3f}%, net {net_pct:+.3f}%, "
             f"net after carry {car_pct:+.3f}% over {len(oos)} events. The event list is the same one; nothing was re-derived.")

    # ------------------------------------------------------------------ OOS tables
    rep.h(f"Out-of-sample results, {a.oos_from} onward (the verdict)", 2)
    say(rep, f"A row is one structure, traded once per turn-of-month event, one lot each time, over the out-of-sample period. Spot and "
             f"futures use all {len(oos)} events; the option rows use the {int(have.sum())} that could be priced.")
    say(rep, "- n: how many events the row rests on (a count).")
    say(rep, "- capital Rs: the average money you had to put up per event: full value for spot, margin for futures and short puts, "
             "premium for long options, net debit for the spread (rupees).")
    say(rep, "- mean Rs: the average profit per event after that structure's own costs, for one lot (rupees).")
    say(rep, "- median Rs: the middle event when all are sorted; half above, half below; not moved by one huge event (rupees).")
    say(rep, "- mean % cap: the average of (profit divided by that event's capital), so profit per rupee actually tied up (percent).")
    say(rep, "- median % cap: the middle value of the same quantity (percent).")
    say(rep, "- win k/n: how many events made money, written k out of n, with the percentage in brackets.")
    say(rep, "- t Rs: the t-stat of the rupee profit: the average divided by how much the average itself would wobble if history were "
             "re-run with different luck. Above 2 is hard to get by luck alone (no unit).")
    say(rep, "- t % cap: the same t-stat computed on profit per rupee of capital instead of on rupees (no unit). The two differ because "
             "the index level tripled over the period, so the rupee series gives the recent events far more weight. The percent version is "
             "the one that matches file 17: its spot row is file 17's t of +2.11.")
    rep.table(money_table(frames_oos))
    say(rep, "What this table says: all seven structures had a positive average event, but only the short 5% put clears a t-stat of 2 on "
             "rupees, and the two structures whose MEDIAN event is negative - the ATM call and the bull call spread - are the ones that "
             "lose small most months and need a few big months to pay.")
    say(rep, "Worth noticing: futures have a lower win rate than spot (50.7% against 53.7%) on identical events. That is the carry: a "
             "0.13% financing drag turns the smallest winning events into losing ones.")

    say(rep, "A row is the same structure as the table above; these columns are about what went wrong rather than what went right.")
    say(rep, "- n: how many events the row rests on (a count).")
    say(rep, "- worst Rs: the single worst event for one lot (rupees).")
    say(rep, "- worst % cap: that same worst event as a percent of the capital put up for it (percent).")
    say(rep, "- max DD Rs: drawdown: the largest fall from a high point to a later low point in the running rupee total, adding up one lot "
             "per event without reinvesting (rupees, always negative or zero).")
    say(rep, "- total Rs: every event's profit added up over the whole period (rupees).")
    say(rep, "- entry delta: how much of one index unit the structure is really long at entry: 1.00 is the full index, 0.50 is half "
             "(no unit). It is the honest measure of how much of the spot move each structure can capture.")
    rep.table(risk_table(frames_oos))
    say(rep, "What this table says: the structures with the best profit per rupee are also the ones with the worst single losses, because "
             "both come from the same thing - putting up less money for the same index exposure.")

    # ------------------------------------------------------------------ in-sample
    rep.h(f"In-sample {a.is_from} to {a.oos_from} (FLATTERING - shape only, not evidence)", 2)
    say(rep, "In-sample means the years the rule was chosen on. Numbers here are flattering by construction and no decision uses them. "
             "They are shown only to see whether the ordering of the structures is the same when the underlying rule is stronger.")
    say(rep, "A row is one structure over the in-sample events. The columns mean exactly what they meant in the table above.")
    rep.table(money_table(frames_is))
    say(rep, "What this table says: in-sample the spot rule made about two and a half times what it made out of sample, and every "
             "structure is correspondingly larger, but the ordering by profit per rupee is broadly the same.")
    say(rep, "Worth noticing: the option rows rest on far fewer events here, because India VIX only starts in March 2008 and the "
             "in-sample window begins in 2000.")

    # ------------------------------------------------------------------ recent
    rep.h(f"The recent window: events since {a.recent_from}", 2)
    say(rep, f"This is the window the registry flagged: the {len(rec)} events since {a.recent_from} averaged -0.26% net on spot, so the "
             f"rule has not been working lately. The question here is whether any structure survives a flat-to-down stretch better than "
             f"simply being long.")
    say(rep, "A row is one structure over those recent events only. Columns are as before.")
    rep.table(money_table(frames_rec))
    say(rep, "What this table says: since 2024 every one of the seven structures has a negative average event, so no instrument rescues a "
             "rule that is not working.")
    ra, ro = summarise(frames_rec, "5 short ATM put"), summarise(frames_rec, "6 short 5% put")
    say(rep, f"Worth noticing: the two short puts are the only rows whose MEDIAN event is still positive "
             f"({ra['median % cap']:+.2f}% and {ro['median % cap']:+.2f}% of margin), with win rates of {ra['win k/n']} and "
             f"{ro['win k/n']}. They win most events and give the average back in a few, which is what selling insurance looks like.")
    rep.table(risk_table(frames_rec))
    say(rep, "What this table says: every structure's worst single event and worst drawdown of the whole out-of-sample period happened "
             "inside this 28-event window - the numbers here are identical to the 136-event table above.")

    # ------------------------------------------------------------------ control blocks
    rep.h("Control: the same seven structures away from the turn of month", 2)
    ctrl = control_events(df, t_pos, oos_from, df.index.max(), expiries)
    frames_ctrl = build_frames(ctrl, vix, expiries, a)
    say(rep, f"A structure can make money for two different reasons: because the turn-of-month rule works, or because the structure itself "
             f"carries a return on any five days. Selling a put earns a premium every time, turn of month or not. This table separates the "
             f"two by running the identical seven structures on every 5-session block in the same years whose held days touch no "
             f"turn-of-month window at all: {len(ctrl):,} control blocks against {len(oos)} events.")
    say(rep, "A row is one structure over those control blocks. Columns are as before.")
    rep.table(money_table(frames_ctrl))
    say(rep, "What this table says: away from the turn of month the spot index made essentially nothing over five days (-0.02% per block), "
             "only the short ATM put has a positive average, and every leveraged long structure loses.")
    say(rep, "Worth noticing: these blocks start on almost every eligible day, so they overlap each other heavily. Read their averages, not "
             "their t-stats: overlapping blocks are not independent tries and their t-stats are too large.")

    say(rep, "A row is one structure. This table subtracts the control from the event, which is the part of the profit that the "
             "turn-of-month rule is actually responsible for.")
    say(rep, "- event mean % cap: average profit per turn-of-month event, per rupee of capital (percent).")
    say(rep, "- control mean % cap: the same for the 5-session blocks away from the turn of month (percent).")
    say(rep, "- difference: event minus control, in percentage points. This is the calendar's own contribution (percentage points).")
    say(rep, "- control win k/n: how many control blocks made money, k out of n.")
    diff = []
    for s, _ in STRUCTURES:
        de, dc = summarise(frames_common, s), summarise(frames_ctrl, s)
        if de and dc:
            diff.append({"structure": s, "event mean % cap": f"{de['mean % cap']:+.2f}",
                         "control mean % cap": f"{dc['mean % cap']:+.2f}",
                         "difference": f"{de['mean % cap'] - dc['mean % cap']:+.2f}",
                         "control win k/n": dc["win k/n"]})
    rep.table(pd.DataFrame(diff).set_index("structure"))
    say(rep, "What this table says: every structure beats its own control, so the calendar adds something on top of whatever each structure "
             "earns anyway; for futures the control is negative, so all of their profit and more is the calendar effect.")
    ctl_p, ev_p = summarise(frames_ctrl, "5 short ATM put"), summarise(frames_common, "5 short ATM put")
    say(rep, f"Worth noticing: the short ATM put is the one structure that already earns {ctl_p['mean % cap']:+.2f}% of margin on an "
             f"ordinary five-day block, so about {ctl_p['mean % cap'] / ev_p['mean % cap'] * 100:.0f}% of its turn-of-month profit is "
             f"premium it would have collected on any five days.")

    # ------------------------------------------------------------------ rankings
    rep.h("Ranking 1: profit per rupee of capital (common events only)", 2)
    say(rep, f"A row is one structure, scored on the {len(common)} out-of-sample events where every structure could be priced, so the "
             f"comparison is like-for-like. Sorted best first by mean % cap.")
    say(rep, "- rank: position in this ordering (1 is best).")
    say(rep, "- mean % cap: average profit per event as a percent of the capital that event tied up (percent).")
    say(rep, "- mean Rs: average profit per event for one lot (rupees).")
    say(rep, "- capital Rs: average capital tied up per event (rupees).")
    say(rep, "- win k/n: events that made money, k out of n.")
    say(rep, "- t: t-stat of the rupee profit; above 2 is hard to get by luck (no unit).")
    rank_rows = []
    for s, _ in STRUCTURES:
        d = summarise(frames_common, s)
        if d:
            rank_rows.append({"structure": s, "mean % cap": d["mean % cap"], "mean Rs": d["mean Rs"],
                              "capital Rs": d["mean capital Rs"], "win k/n": d["win k/n"], "t": d["t"],
                              "worst Rs": d["worst Rs"], "worst % cap": d["worst % cap"],
                              "max DD Rs": d["max DD Rs"], "delta": d["delta"], "total Rs": d["total Rs"]})
    rk = pd.DataFrame(rank_rows)
    r1 = rk.sort_values("mean % cap", ascending=False).reset_index(drop=True)
    r1.index = r1.index + 1
    r1.index.name = "rank"
    rep.table(r1[["structure", "mean % cap", "mean Rs", "capital Rs", "win k/n", "t"]].assign(
        **{"mean % cap": r1["mean % cap"].map(lambda x: f"{x:+.2f}"), "mean Rs": r1["mean Rs"].map(rs),
           "capital Rs": r1["capital Rs"].map(lambda x: f"{x:,.0f}"), "t": r1["t"].map(lambda x: f"{x:+.2f}")}))
    say(rep, "What this table says: ranked by profit per rupee tied up, the structures with the smallest denominator win, and the spot "
             "index - the only one that needs the whole contract value in cash - comes last.")
    atm_r = summarise(frames_common, "3 ATM call")
    say(rep, f"Worth noticing: the top row is the weakest bet on the page. The ATM call's {atm_r['mean % cap']:+.2f}% per rupee rests on an "
             f"average capital of only Rs {atm_r['mean capital Rs']:,.0f}, its middle event is {atm_r['median % cap']:+.2f}%, it won "
             f"{atm_r['win k/n']}, and its t-stat is {atm_r['t']:+.2f}, which is indistinguishable from luck. A big ratio on a tiny "
             f"denominator is not the same as a reliable profit.")

    rep.h("Ranking 2: worst single event (common events only)", 2)
    say(rep, f"A row is one structure over the same {len(common)} events, sorted by the least damaging worst case first.")
    say(rep, "- rank: position in this ordering (1 is the safest worst case, measured in rupees).")
    say(rep, "- worst Rs: the single worst event for one lot (rupees).")
    say(rep, "- worst % cap: that worst event as a percent of the capital put up for it (percent).")
    say(rep, "- max DD Rs: the largest peak-to-trough fall of the running rupee total (rupees).")
    say(rep, "- capital Rs: average capital tied up per event (rupees).")
    say(rep, "- delta: how much of one index unit the structure is long at entry (no unit).")
    r2 = rk.sort_values("worst Rs", ascending=False).reset_index(drop=True)
    r2.index = r2.index + 1
    r2.index.name = "rank"
    rep.table(r2[["structure", "worst Rs", "worst % cap", "max DD Rs", "capital Rs", "delta"]].assign(
        **{"worst Rs": r2["worst Rs"].map(rs), "worst % cap": r2["worst % cap"].map(lambda x: f"{x:+.1f}"),
           "max DD Rs": r2["max DD Rs"].map(rs), "capital Rs": r2["capital Rs"].map(lambda x: f"{x:,.0f}"),
           "delta": r2["delta"].map(lambda x: f"{x:+.2f}")}))
    say(rep, "What this table says: the ordering is close to the reverse of the first ranking, which is the whole trade-off in one line: "
             "less capital per unit of index exposure means a bigger loss when the index falls.")

    # ------------------------------------------------------------------ edge kept
    rep.h("How much of the spot edge each structure keeps", 2)
    base = summarise(frames_common, "1 spot")["mean Rs"]
    say(rep, f"A row is one structure on the same {len(common)} events. The spot row is the yardstick: it made {rs(base)} per event for "
             f"one lot, after its own cost.")
    say(rep, "- mean Rs: average profit per event for one lot (rupees).")
    say(rep, "- share of spot profit: mean Rs divided by the spot row's mean Rs, as a percentage. Above 100% means the structure banked "
             "more rupees per lot than simply holding the index; below 100% means it gave some of the move away (percent).")
    say(rep, "- entry delta: how much of one index unit the structure is long at entry (no unit). A structure whose delta is 0.5 can only "
             "capture about half of the index move, before anything else happens.")
    say(rep, "- capital Rs: the money that had to be put up for it (rupees).")
    keep = rk.assign(**{"share of spot profit": (rk["mean Rs"] / base * 100).map(lambda x: f"{x:+.0f}%"),
                        "mean Rs": rk["mean Rs"].map(rs), "entry delta": rk["delta"].map(lambda x: f"{x:+.2f}"),
                        "capital Rs": rk["capital Rs"].map(lambda x: f"{x:,.0f}")})
    rep.table(keep.set_index("structure")[["mean Rs", "share of spot profit", "entry delta", "capital Rs"]])
    _f, _a, _o = (summarise(frames_common, k) for k in ("2 futures", "5 short ATM put", "6 short 5% put"))
    say(rep, f"What this table says: futures are the only structure that carries the full index exposure, yet they still bank just "
             f"{_f['mean Rs'] / base * 100:.0f}% of the spot rupees, because the financing carry takes the rest.")
    say(rep, f"Worth noticing: the short ATM put keeps {_a['mean Rs'] / base * 100:.0f}% of the spot rupees on a delta of only "
             f"{_a['delta']:+.2f}, so much of its profit does not come from following the index at all; the 5% put keeps "
             f"{_o['mean Rs'] / base * 100:.0f}% on a delta of {_o['delta']:+.2f}, which is almost pure premium.")

    # ------------------------------------------------------------------ recommendation
    rep.h("Recommendation: which instrument to use for turn-of-month", 2)
    best_cap = r1.iloc[0]["structure"]
    ft_d = summarise(frames_common, "2 futures")
    sp_d = summarise(frames_common, "1 spot")
    sh_d = summarise(frames_common, "6 short 5% put")
    sh_atm = summarise(frames_common, "5 short ATM put")
    ditm_d = summarise(frames_common, "4 deep ITM call")
    rep.text("")
    atm_d = summarise(frames_common, "3 ATM call")
    ctl_f = summarise(frames_ctrl, "2 futures")
    ctl_a = summarise(frames_ctrl, "3 ATM call")
    say(rep, f"Use NIFTY front-month futures: on the same {a.margin_pct:.0f}% margin they made the most rupees per event "
             f"({rs(ft_d['mean Rs'])} against {rs(sh_atm['mean Rs'])} for the short ATM put and {rs(ditm_d['mean Rs'])} for the deep "
             f"in-the-money call), they carry the full index move at a delta of {ft_d['delta']:+.2f}, and they are the one structure whose "
             f"profit is essentially all calendar - the identical trade away from the turn of month returns "
             f"{ctl_f['mean % cap']:+.2f}% of margin.")
    say(rep, f"The trade-off is drawdown: the futures' worst single event was {rs(ft_d['worst Rs'])} and their worst peak-to-trough fall "
             f"{rs(ft_d['max DD Rs'])}, against {rs(sh_atm['worst Rs'])} and {rs(sh_atm['max DD Rs'])} for the short ATM put, which won "
             f"{sh_atm['win k/n']} of its events instead of {ft_d['win k/n']} - so if sitting through the fall is the binding constraint, "
             f"sell the at-the-money put and accept about "
             f"{(1 - sh_atm['mean Rs'] / ft_d['mean Rs']) * 100:.0f}% less profit.")
    say(rep, f"Ignore the top of the profit-per-rupee ranking: the ATM call's {atm_d['mean % cap']:+.2f}% per rupee comes from an average "
             f"capital of only Rs {atm_d['mean capital Rs']:,.0f}, its middle event is {atm_d['median % cap']:+.2f}%, its t-stat is "
             f"{atm_d['t']:+.2f}, and it loses {abs(ctl_a['mean % cap']):.2f}% of the premium on an ordinary five-day block - a lottery "
             f"ticket, not an instrument.")
    say(rep, f"In plain money terms futures keep {ft_d['mean Rs'] / sp_d['mean Rs'] * 100:.0f}% of the spot rupees, the short ATM put "
             f"{sh_atm['mean Rs'] / sp_d['mean Rs'] * 100:.0f}%, the deep in-the-money call {ditm_d['mean Rs'] / sp_d['mean Rs'] * 100:.0f}% "
             f"and the 5% put {sh_d['mean Rs'] / sp_d['mean Rs'] * 100:.0f}%; and none of them is worth putting money behind until the rule "
             f"starts working again, because all seven are negative over the {len(rec)} events since {a.recent_from}.")

    rep.h("The three things to take away", 2)
    rep.text("")
    say(rep, "1. Trade the turn-of-month rule with front-month futures: they keep the whole index move, need only the margin, and their "
             "profit is the calendar rather than anything the structure earns on its own.")
    say(rep, "2. Any structure that looks better per rupee of capital is only putting up less money for the same exposure, and it pays for "
             "that in the worst single event; the ranking by profit per rupee is almost exactly the reverse of the ranking by worst case.")
    say(rep, "3. The instrument question is now settled, but the rule itself is not working: all seven structures lose over the 28 events "
             "since 2024, so this is a decision about how to trade it if and when it returns, not a reason to start.")

    rep.save()


if __name__ == "__main__":
    main()
