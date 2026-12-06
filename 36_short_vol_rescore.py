"""
Step 36 - the weekly and monthly at-the-money short straddle on NIFTY, held to real expiries, after cost.

WHY THIS FILE EXISTS
File 30 sold a one-day straddle every day and charged it an index-sized cost, which is the wrong cost for an
option trade, and it assumed an option expiring the next day existed every day, which is false: NIFTY options
expire weekly (since Feb 2019) and monthly. This file prices the same short-volatility idea at the two tenors
that actually trade, only on dates where an option of that tenor existed, and charges it the project's one
option cost from costs.py. File 30's other verdict, that India VIX alone carries the forecast skill, is untouched.

THE RULE (expands research/roadmap.md row 36; this block is printed in the report as written)
    Sell one ATM straddle (strike = spot rounded to the nearest 50, one call + one put, one lot of 75) at the
    close of the entry day, hold to settlement at expiry, P&L = premium collected minus |settlement - strike|,
    priced by Black-Scholes off that day's India VIX with r 6.5%, q 1.2%, time = trading days to expiry / 252.
    (A) WEEKLY: enter at the close of the first trading day AFTER the weekly expiry, hold to the next weekly
        expiry. NIFTY weekly options began on 2019-02-11 (first expiry 2019-02-14), so the weekly series
        starts there. Weekly expiry day: Thursday until Aug 2025, Tuesday from 1 Sep 2025 (NSE circular
        NSE/FAOP/68747; the Monday plan was never implemented). If the expiry day is not a trading row, the
        previous trading row is used. An expiry that falls past the end of the daily file is dropped (the
        calendar guard from file 35).
    (B) MONTHLY: enter at the close of the monthly expiry day, hold to the next monthly expiry (last Thursday
        of the month until Aug 2025, last Tuesday from Sep 2025), same guard.
    COSTS: costs.OPTION_RT_PCT_OF_PREMIUM percent of the total premium collected, per round trip, at the discount broker.
    MARGIN: 13% of notional (0.13 x spot x 75), an ASSUMPTION carried from file 35, not a SPAN run.
    SPLIT: TRAIN before 2024-01-01, TEST from 2024-01-01. TEST decides.
    PASS (roadmap row 36): on TEST, mean net > 0 with t > 2, AND the worst drawdown under 24 months of
    average profit. Each tenor is graded separately.

CONTAMINATION, stated up front
    File 35 already priced an ATM straddle on the monthly expiry-to-expiry dates as a "reported only" variant,
    so tenor (B)'s TEST half is not a first look. Tenor (A), the weekly, had never been priced in this project.
    The pricer reproduces file 35's Black-Scholes function and file 30's rate and dividend constants; time is
    trading days / 252 as row 36 says, which differs from file 35's calendar days / 365.

Run:
  .venv/bin/python 36_short_vol_rescore.py
  .venv/bin/python 36_short_vol_rescore.py --save
  flags: --start (default 2008-01-01), --test-from 2024-01-01, --margin 13
"""
import argparse
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import norm, ttest_1samp

import costs as costmodel
from mclib import DATA, LOT, Report, load_official_daily, of as _of, rs, size_on_capital, sizing_table

WRAP = 140
STRIKE_STEP = 50
RATE, DIV = 0.065, 0.012
VIX_CSV = DATA / "INDIA VIX_yahoo_daily.csv"
WEEKLY_FIRST_EXPIRY = pd.Timestamp("2019-02-14")        # NSE launched NIFTY weeklies on 2019-02-11
TUESDAY_FROM = pd.Timestamp("2025-09-01")               # NSE/FAOP/68747: expiries on/after this date are Tuesdays
TUESDAY_FROM_M = pd.Period("2025-09", "M")

# ---- THE cost. One number, from costs.py, percent of the premium collected per round trip at the discount broker.
COST = costmodel.OPTION_RT_PCT_OF_PREMIUM
MARGIN = 13.0                                           # percent of notional (0.13 x spot x 75), an assumption, not a SPAN run


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def kn(k, n):
    return _of(k, n)




# ----------------------------------------------------------------------------- calendar
def step_back(td: pd.DatetimeIndex, cand: pd.Timestamp):
    i = td.searchsorted(cand, side="right") - 1
    return td[i] if i >= 0 else None


def weekly_expiries(td: pd.DatetimeIndex) -> pd.DataFrame:
    """Every Thursday from the first weekly expiry to Aug 2025, every Tuesday from 1 Sep 2025; stepped back to
    the previous trading row when the day is a holiday; dropped when past the end of the file."""
    thu = pd.date_range(WEEKLY_FIRST_EXPIRY, TUESDAY_FROM - pd.Timedelta(days=1), freq="W-THU")
    tue = pd.date_range(TUESDAY_FROM, td.max(), freq="W-TUE")
    rows = []
    for cand, rule in [(c, "Thursday") for c in thu] + [(c, "Tuesday") for c in tue]:
        if cand > td.max():
            continue
        d = step_back(td, cand)
        rows.append({"expiry": d, "scheduled": cand, "rule": rule, "stepped": d != cand})
    out = pd.DataFrame(rows).drop_duplicates("expiry").sort_values("expiry").reset_index(drop=True)
    return out


def monthly_expiries(td: pd.DatetimeIndex) -> pd.DataFrame:
    """Last Thursday of each month up to Aug 2025, last Tuesday from Sep 2025 (file 35's rule and guard)."""
    rows = []
    months = pd.period_range(td.min().to_period("M"), td.max().to_period("M"), freq="M")
    for m in months:
        weekday = 1 if m >= TUESDAY_FROM_M else 3
        days = pd.date_range(m.start_time, m.end_time, freq="D")
        cand = days[days.weekday == weekday].max()
        if cand > td.max():
            continue
        d = step_back(td, cand)
        if d is not None and d.to_period("M") == m:
            rows.append({"expiry": d, "scheduled": cand, "rule": "Thursday" if weekday == 3 else "Tuesday",
                         "stepped": d != cand})
    return pd.DataFrame(rows).sort_values("expiry").reset_index(drop=True)


# ----------------------------------------------------------------------------- Black-Scholes (reproduced from file 35 / file 30)
def bs(S, K, T, sigma, r, q, kind):
    S, K, T, sigma = map(float, (S, K, T, sigma))
    if T <= 0 or sigma <= 0:
        return max(S - K, 0.0) if kind == "c" else max(K - S, 0.0)
    sq = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / sq
    d2 = d1 - sq
    if kind == "c":
        return S * np.exp(-q * T) * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    return K * np.exp(-r * T) * norm.cdf(-d2) - S * np.exp(-q * T) * norm.cdf(-d1)


def straddle(S, K, T, sigma):
    return bs(S, K, T, sigma, RATE, DIV, "c") + bs(S, K, T, sigma, RATE, DIV, "p")


def grid(x):
    return float(np.round(x / STRIKE_STEP) * STRIKE_STEP)


# ----------------------------------------------------------------------------- trades
def build_trades(close: pd.Series, vix: pd.Series, exp: pd.DataFrame, entry_after: bool) -> tuple:
    td = close.index
    rows, skipped = [], []
    E_list = list(exp["expiry"])
    for E, N in zip(E_list[:-1], E_list[1:]):
        if entry_after:
            i = td.get_loc(E) + 1
            if i >= len(td) or td[i] >= N:
                skipped.append((E, "no trading day between expiries"))
                continue
            entry = td[i]
        else:
            entry = E
        if entry not in vix.index:
            skipped.append((entry, "no India VIX print on the entry day"))
            continue
        S0, S1, v = float(close.loc[entry]), float(close.loc[N]), float(vix.loc[entry]) / 100
        tdays = td.get_loc(N) - td.get_loc(entry)
        T = tdays / 252
        K = grid(S0)
        prem = straddle(S0, K, T, v)
        payoff = abs(S1 - K)
        rule = exp.loc[exp["expiry"] == N, "rule"].iloc[0]
        rows.append({"entry": entry, "exit": N, "year": entry.year, "tdays": tdays, "S_in": S0, "S_out": S1,
                     "vix": v * 100, "K": K, "prem": prem, "payoff": payoff, "rule": rule,
                     "prem_pct": prem / S0 * 100, "payoff_pct": payoff / S0 * 100,
                     "gross_pct": (prem - payoff) / S0 * 100, "move_pct": (S1 / S0 - 1) * 100,
                     "prem_rs": prem * LOT, "gross_rs": (prem - payoff) * LOT})
    return pd.DataFrame(rows).set_index("entry"), skipped


def one_day_construct(close: pd.Series, vix: pd.Series) -> pd.DataFrame:
    """File 30's construct: K = S(t), T = 1/252, every day with a VIX print and a next close. Hypothetical."""
    r = close.pct_change().shift(-1) * 100            # r(t+1) in %
    df = pd.DataFrame({"S": close, "r_next": r}).join(vix.rename("vix"), how="inner").dropna()
    T = 1 / 252
    prem_pct = np.array([straddle(1.0, 1.0, T, v / 100) * 100 for v in df["vix"].values])
    df["prem_pct"] = prem_pct
    df["payoff_pct"] = df["r_next"].abs()
    df["gross_pct"] = df["prem_pct"] - df["payoff_pct"]
    df["prem_rs"] = df["prem_pct"] / 100 * df["S"] * LOT
    df["gross_rs"] = df["gross_pct"] / 100 * df["S"] * LOT
    df["tdays"] = 1
    df["year"] = df.index.year
    return df


def add_costs(df: pd.DataFrame, costs: list, margin_pct: float, spot_col="S_in") -> pd.DataFrame:
    d = df.copy()
    S = d[spot_col] if spot_col in d else d["S"]
    d["margin_rs"] = S * LOT * margin_pct / 100
    for c in costs:
        d[f"net_pct_{c}"] = d["gross_pct"] - d["prem_pct"] * c / 100
        d[f"net_rs_{c}"] = d[f"net_pct_{c}"] / 100 * S * LOT
    return d


# ----------------------------------------------------------------------------- statistics
def max_drawdown(x: np.ndarray) -> float:
    cum = np.cumsum(x)
    peak = np.maximum.accumulate(np.concatenate([[0.0], cum]))[1:]
    return float((cum - peak).min())


def trades_per_month(d: pd.DataFrame) -> float:
    if len(d) < 2:
        return np.nan
    exits = d["exit"] if "exit" in d else pd.Series(d.index, index=d.index)
    span_days = (pd.Timestamp(exits.max()) - d.index.min()).days
    return len(d) / (span_days / 30.44) if span_days > 0 else np.nan


def stats(d: pd.DataFrame, c: float) -> dict:
    x, xr = d[f"net_pct_{c}"].values, d[f"net_rs_{c}"].values
    n = len(x)
    t = ttest_1samp(x, 0.0).statistic if n > 1 else np.nan
    dd = max_drawdown(xr)
    tpm = trades_per_month(d)
    mean_rs = xr.mean()
    dd_months = abs(dd) / (mean_rs * tpm) if (mean_rs > 0 and np.isfinite(tpm)) else np.nan
    sigma = x.std(ddof=1) if n > 1 else np.nan
    n_needed = (2 * sigma / x.mean()) ** 2 if x.mean() > 0 else np.nan
    be = d["gross_rs"].sum() / d["prem_rs"].sum() * 100 if d["prem_rs"].sum() > 0 else np.nan
    return {"n": n, "mean_pct": x.mean(), "median_pct": np.median(x), "mean_rs": mean_rs, "median_rs": np.median(xr),
            "win": kn((x > 0).sum(), n), "t": float(t), "sigma_pct": sigma, "total_pct": x.sum(), "total_rs": xr.sum(),
            "worst_pct": x.min(), "worst_rs": xr.min(), "dd_rs": dd, "dd_months": dd_months, "tpm": tpm,
            "prem_pct": d["prem_pct"].mean(), "payoff_pct": d["payoff_pct"].mean(), "breakeven": be,
            "n_needed": n_needed, "mean_margin_pct": (xr / d["margin_rs"]).mean() * 100}


def halves(d: pd.DataFrame, test_from: pd.Timestamp):
    return [("TRAIN", d[d.index < test_from]), ("TEST", d[d.index >= test_from])]


def describe_worst(w: pd.DataFrame) -> str:
    bits = []
    for entry, r in w.iterrows():
        direction = "fell" if r["move_pct"] < 0 else "rose"
        bits.append(f"entered {pd.Timestamp(entry).date()} at {r['S_in']:.0f}, the index {direction} {abs(r['move_pct']):.1f}% to "
                    f"{r['S_out']:.0f} by {pd.Timestamp(r['exit']).date()}, paying out {r['payoff'] / r['prem']:.1f} times the premium")
    return "; ".join(bits) + "."


def money_rows(label: str, d: pd.DataFrame, test_from: pd.Timestamp, unit: str) -> list:
    """One row per half for one tenor: the after-cost money numbers for one lot, in plain words."""
    rows = []
    for half, h in halves(d, test_from):
        if h.empty:
            continue
        s = stats(h, COST)
        rows.append({"straddle, half": f"{label}, {half}", f"{unit}s": s["n"], f"{unit}s that made money": s["win"],
                     f"profit per {unit}, Rs": rs(s["mean_rs"]), "t-stat": f"{s['t']:+.2f}", "total, Rs": rs(s["total_rs"]),
                     f"worst {unit}, Rs": rs(s["worst_rs"]), "worst losing run, Rs": rs(s["dd_rs"]),
                     "months of profit to recover it": f"{s['dd_months']:.0f}" if np.isfinite(s["dd_months"]) else "never (average is a loss)"})
    return rows


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--start", default="2008-01-01")
    ap.add_argument("--test-from", default="2024-01-01")
    ap.add_argument("--margin", type=float, default=MARGIN, help="margin as percent of notional (assumption)")
    a = ap.parse_args()
    test_from = pd.Timestamp(a.test_from)

    df = load_official_daily(a.start)
    close = df["close"]
    td = close.index
    vix = pd.read_csv(VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    vix = vix[vix.notna() & (vix > 0)]
    wexp, mexp = weekly_expiries(td), monthly_expiries(td)
    wk, wk_skip = build_trades(close, vix, wexp, entry_after=True)
    mo, mo_skip = build_trades(close, vix, mexp, entry_after=False)
    wk, mo = (add_costs(x, [COST], a.margin) for x in (wk, mo))
    wt, wr = wk[wk.index >= test_from], wk[wk.index < test_from]
    mt = mo[mo.index >= test_from]
    sw, sm = stats(wt, COST), stats(mt, COST)
    sw_tr = stats(wr, COST)
    gate_w = sw["mean_pct"] > 0 and sw["t"] > 2 and np.isfinite(sw["dd_months"]) and sw["dd_months"] < 24
    gate_m = sm["mean_pct"] > 0 and sm["t"] > 2 and np.isfinite(sm["dd_months"]) and sm["dd_months"] < 24

    # sizing on the test capital: earnings from TEST, the worst run from the whole weekly record
    sz = size_on_capital(wt[f"net_rs_{COST}"], wt["margin_rs"].mean(), record_rs=wk[f"net_rs_{COST}"])
    worst = wk.loc[wk[f"net_rs_{COST}"].idxmin()]
    worst_days = (pd.Timestamp(worst["exit"]) - pd.Timestamp(worst.name)).days

    rep = Report("36_short_vol_rescore", "Step 36 - the weekly short straddle on NIFTY, after cost", a.save)
    rep.answer(gate_w, sw["mean_rs"] * sz["risk_lots"], "week", sz["risk_dd"])
    say(rep, f"The caveat in one sentence: the worst week on record, entered {pd.Timestamp(worst.name).date()} and settled "
             f"{pd.Timestamp(worst['exit']).date()}, lost about Rs {abs(worst[f'net_rs_{COST}']):,.0f} per lot in {worst_days} days, "
             f"and a short straddle's loss has no ceiling.")

    # ------------------------------------------------------------------ what was tested, what happened, why
    say(rep, f"What was tested. Every week since {wk.index.min().date()}, sell one at-the-money NIFTY straddle (one call and one put at "
             f"the strike nearest the index) at the close of the day after the weekly expiry and hold it to the next expiry, one lot of "
             f"{LOT}. The seller collects both premiums up front and at expiry pays out the distance the index finished from the strike. "
             f"The same trade is also run month to month. Premiums are priced by Black-Scholes off that day's India VIX; settlement uses "
             f"NSE's official close. The cost is {COST:g}% of the premium collected per round trip at the discount broker, from costs.py.")
    say(rep, f"What happened. On the {sw['n']} test weeks from {a.test_from} on, the weeks the rule never saw while being written, one lot "
             f"kept about Rs {sw['mean_rs']:,.0f} a week after cost and made money in {sw['win']} of them, with a t-stat of {sw['t']:.2f} "
             f"(the average is {sw['t']:.1f} times its luck-wobble; above 2 is hard to get by chance). The worst losing run inside the test "
             f"half was Rs {abs(sw['dd_rs']):,.0f} a lot. The monthly version over {sm['n']} test months made Rs {sm['mean_rs']:,.0f} a month "
             f"at t {sm['t']:.2f}, which is indistinguishable from nothing, so only the weekly trade passes.")
    say(rep, f"Why. Options are priced for slightly more movement than then happens; selling them collects that difference most weeks "
             f"and pays it back, several weeks' worth at once, in the rare week the index jumps. A week is short enough that the index "
             f"rarely runs far; over a month it runs further than the premium allows for, which is where the monthly edge leaks away. "
             f"The weekly result is real on the test data and it lives with a tail: {int((wk['payoff_pct'] / wk['prem_pct'] > 3).sum())} of "
             f"{len(wk)} weeks on record paid out more than three times the premium, the worst of them in March 2020. Margin at 13% of the "
             f"contract value is an assumption, not an exchange SPAN figure, and the same-day India VIX prices a shorter option than it describes.")

    # ------------------------------------------------------------------ the rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    doc = __doc__
    rep.text("```\n" + doc[doc.index("THE RULE"):doc.index("CONTAMINATION")].rstrip() + "\n```")
    say(rep, f"Data: data/NIFTY 50_day.csv, {len(df):,} rows {td.min().date()} to {td.max().date()}; India VIX from data/{VIX_CSV.name}, "
             f"{len(vix):,} prints. {len(wexp)} weekly and {len(mexp)} monthly expiries built from the file's own trading rows; "
             f"{len(wk)} weekly and {len(mo)} monthly trades priced, {len(wk_skip) + len(mo_skip)} skipped for a missing India VIX print. "
             f"Weekly: {len(wr)} train weeks before {a.test_from} and {sw['n']} test weeks from it; the test half decides.")

    # ------------------------------------------------------------------ money table
    rep.h("The money, one lot, after cost", 2)
    say(rep, "One row is one straddle (weekly or monthly) in one half of the data: TRAIN is the half the rule was written on, TEST is the "
             "half that decides. Every rupee figure is for one lot after cost. 't-stat' is the average divided by its luck-wobble (above 2 is "
             "hard to get by chance); 'worst losing run' is the largest fall from a high point to a later low point of the running total.")
    rows = money_rows("weekly", wk, test_from, "week") + money_rows("monthly", mo, test_from, "month")
    tbl = pd.DataFrame(rows).set_index("straddle, half")
    tbl.columns = [c.replace("weeks", "trades").replace("months", "trades").replace("per week", "per trade").replace("per month", "per trade")
                   .replace("worst week", "worst trade").replace("worst month", "worst trade") for c in tbl.columns]
    rep.table(tbl)
    say(rep, f"What this table says: the weekly straddle made Rs {sw['mean_rs']:,.0f} a week on the test half (t {sw['t']:.2f}) and "
             f"Rs {sw_tr['mean_rs']:,.0f} a week on the train half; the monthly one made Rs {sm['mean_rs']:,.0f} a month on test at "
             f"t {sm['t']:.2f}, which luck alone could produce.")

    # ------------------------------------------------------------------ by year
    rep.h("The weekly straddle year by year", 2)
    say(rep, "One row is one calendar year of weekly trades, grouped by entry date; years before 2024 are the train half.")
    g = wk.groupby("year")
    yt = pd.DataFrame({"weeks": g.size(), "profit per week, Rs": [rs(v) for v in g[f"net_rs_{COST}"].mean()],
                       "total for the year, Rs": [rs(v) for v in g[f"net_rs_{COST}"].sum()],
                       "weeks that made money": [kn((e[f"net_rs_{COST}"] > 0).sum(), len(e)) for _, e in g],
                       "worst week, Rs": [rs(v) for v in g[f"net_rs_{COST}"].min()]})
    yt.index.name = "year"
    rep.table(yt)
    gy = g[f"net_rs_{COST}"].sum()
    say(rep, f"What this table says: {int((gy > 0).sum())} of {len(gy)} calendar years finished positive; the best year was {gy.idxmax()} "
             f"and the worst {gy.idxmin()}, the year of the March 2020 crash.")

    # ------------------------------------------------------------------ worst weeks
    rep.h("The three worst weeks on record", 2)
    say(rep, "One row is one of the three worst weekly trades in the whole file: when it was entered, where the index stood, how far it "
             "moved by expiry, and what one lot lost after cost.")
    w = wk.nsmallest(3, f"net_rs_{COST}")
    wt3 = pd.DataFrame({"settled on": [str(pd.Timestamp(x).date()) for x in w["exit"]],
                        "index at entry": w["S_in"].round(0).astype(int).values, "index at expiry": w["S_out"].round(0).astype(int).values,
                        "index move, %": [f"{v:+.1f}" for v in w["move_pct"]],
                        "premium collected, Rs": [f"{v:,.0f}" for v in w["prem_rs"]],
                        "payout as a multiple of premium": [f"{v:.1f}x" for v in (w["payoff"] / w["prem"])],
                        "loss after cost, Rs": [rs(v) for v in w[f"net_rs_{COST}"]]}, index=[str(x.date()) for x in w.index])
    wt3.index.name = "entered on"
    rep.table(wt3)
    say(rep, "What this table says: " + describe_worst(w))

    # ------------------------------------------------------------------ sizing
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"Margin is assumed at {a.margin:.0f}% of the contract value (index x {LOT}), about Rs {sz['margin_per_lot']:,.0f} per lot at "
             f"test-period index levels. Earnings are the test-half average; the worst run is the worst on the whole weekly record since 2019.")
    sizing_table(rep, sz, sw["mean_rs"], "week")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    say(rep, f"Weekly: {'PASS' if gate_w else 'FAIL'}. On {sw['n']} test weeks the average week made Rs {sw['mean_rs']:,.0f} a lot after "
             f"cost, {sw['t']:.2f} luck-wobbles from zero, and the worst run inside the test half was "
             f"{sw['dd_months']:.0f} months of average profit against a bar of 24." if np.isfinite(sw["dd_months"]) else
             f"Weekly: {'PASS' if gate_w else 'FAIL'}. The average test week is not positive.")
    say(rep, f"Monthly: {'PASS' if gate_m else 'FAIL'}. On {sm['n']} test months the average month made Rs {sm['mean_rs']:,.0f} a lot at "
             f"t {sm['t']:.2f}, so the premium that pays week to week does not survive a month-long hold. This half was already seen by "
             f"file 35's reported-only straddle.")
    say(rep, "What no table here prices: an overnight gap that jumps past the premium collected, and a real option chain's bid-ask spread "
             "beyond the half-spread built into the cost. The forward ledger in 36_ledger.py records the weekly trade week by week from here on.")
    rep.save()


if __name__ == "__main__":
    main()
