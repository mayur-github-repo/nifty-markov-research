"""
Step 35 - monthly short 5% strangle on NIFTY: harvesting the variance risk premium at a wider strike.

=============================== PRE-REGISTRATION ===============================
WRITTEN AND FROZEN ON 2026-09-14, BEFORE THE SCRIPT WAS RUN EVEN ONCE.
Everything between these two lines was fixed before any number was produced. Nothing below was changed
after the first run. If a coding bug was found, the bug is named in the report and the corrected run is
the one shown; no threshold, window, strike, block length or gate was touched.

WHY THIS STRATEGY (three sentences, with the sources)
1. Garg and Vipul (Journal of Futures Markets 2015, 35(9):795-812) show the variance risk premium is priced
   in NIFTY options and that writing returns are "substantially reduced" by normal Indian transaction costs,
   benefiting "only those option writers who have sufficiently low transaction costs"; Bhat, Pandey and Rao
   (JFM 2024, 44:1320-1337) show the NIFTY premium is earned mainly overnight, which a hold-to-expiry
   position collects and an intraday one does not (both cited in research/features-that-work.md row 6).
2. Roadmap row 30 did not find the premium absent - it measured it at +0.107% of spot a day on 2024-26 - it
   killed a ONE-DAY AT-THE-MONEY straddle on a cost model sized for the index, not for an option; this file
   moves the same harvest to the strike and horizon where the cost is small against the premium (5% out of
   the money, one calendar month, an option-sized cost), which row 30 never tested and which is therefore
   not a re-run of anything graded FAIL.
3. Monthly and not weekly because NIFTY weekly options only exist from Feb 2019, which would leave about 70
   post-2024 weeks - far too few to grade a strategy whose whole risk is in the tail - and because the 28-35
   day hold matches India VIX's own 30-day horizon, so the volatility input is used where it is valid.

THE RULE (one rule, no variants, no filter, no sizing)
    calendar     monthly expiry = LAST THURSDAY of the calendar month for expiries up to and including
                 Aug-2025; LAST TUESDAY from Sep-2025 on (NSE circular NSE/FAOP/68747, 25 Jun 2025). If that
                 date is not a trading row in the daily file, the previous trading row in the SAME month is
                 used. A month whose expiry date falls past the end of the data file is not used at all.
    entry        at the CLOSE of each monthly expiry day E, sell one 5% out-of-the-money PUT at strike
                 = nearest 50 to 0.95 x S(E), and one 5% out-of-the-money CALL at strike = nearest 50 to
                 1.05 x S(E). Both expire at the NEXT monthly expiry, N.
    hold         to expiry N. No stop, no adjustment, no roll, no early exit.
    exit         cash settlement at the official close of N:
                 payoff = max(Kput - S(N), 0) + max(S(N) - Kcall, 0).
    size         exactly one lot of 75 index units every month; one position at a time; never doubled.
    P&L per month, per lot = [ (premium put + premium call) - payoff ] x 75 - cost.

PRICING
    model        Black-Scholes, European (NIFTY index options are European), r = 6.5%, dividend yield
                 q = 1.2%, sigma = India VIX(E) / 100, T = (N - E) calendar days / 365.
    data         data/NIFTY 50_day.csv (NSE official daily close) and data/INDIA VIX_yahoo_daily.csv
                 (^INDIAVIX). A month with no India VIX print on E is skipped and counted.
    settlement   the official close is a 30-minute average of the last half hour, which is what NSE uses to
                 settle index options; no separate settlement model is applied.

COST
    the project's one option cost, costs.OPTION_RT_PCT_OF_PREMIUM percent of the ENTRY premium, round trip,
    at the discount broker. No index-leg cost applies: the position is opened and settled in options only.

CAPITAL
    margin = 13% of contract value = 0.13 x S(E) x 75. ASSUMPTION, not a SPAN run: NSE SPAN plus exposure on
    index futures is roughly 12-15% of contract value and a short index option sits near it. Real SPAN gives
    a short strangle a margin benefit, so this is the conservative side.

SPLIT (chosen before the run, and why)
    IN-SAMPLE    entries from 2008-03-03 (the first India VIX print) to 2014-12-31. SANITY ONLY. No gate
                 uses it.
    OUT-OF-SAMPLE entries from 2015-01-01 on. THE VERDICT. This is file 17's split, chosen because a short
                 premium strategy lives and dies in its tail: the alternative split (before 2024 / 2024 on)
                 leaves about 28 test months, which cannot grade a tail at all. The 2024-onward window is
                 REPORTED as a column and grades nothing.
    CONTAMINATION, stated honestly: the India VIX file was read before, by file 30, for a different question
    (one-day move-size bands) at a different horizon. No strangle at any strike, and no hold-to-expiry
    position, was ever priced in this project. The strike (5%) and the horizon (one month) come from the task
    description, not from looking at this data.

PASS CRITERIA (all graded PASS or FAIL on the OUT-OF-SAMPLE months only)
    (i)   mean net rupee P&L per month > 0 with t > 2, plain t-test over non-overlapping months.
    (ii)  block bootstrap: 12-month blocks, 2,000 draws, seed 7; the share of resampled histories whose mean
          is <= 0 must be below 0.05. Blocks, not single months, so that volatile stretches stay together.
    (iii) net return on the margin capital, annualised (mean monthly percent of margin x 12), above 6.5% a
          year - the project's own interest rate. Below that, the margin is better left in cash.
    (iv)  the worst peak-to-trough fall of the cumulative rupee total is smaller than 24 x the mean monthly
          net rupee profit, i.e. under two years of average profit to dig out of. Set on principle, before
          any drawdown was seen.
    (v)   positive in at least 60% of out-of-sample calendar years (the gate file 17 used).

FAIL ACTION
    If (i) or (ii) fails, the monthly strangle harvest is dead at these costs and the premium-selling line
    closes with row 30. If (iii) or (iv) fails, the premium is real but is not worth the capital or the
    drawdown; say so and do NOT retune the strike, the horizon or the margin.

REPORTED ONLY, NEVER SWITCHED TO (robustness, exactly as file 17 treats its secondary rule)
    - the same trade AT THE MONEY (short straddle, both strikes = nearest 50 to spot), same dates, same cost;
    - a split of the out-of-sample months by India VIX tercile at entry;
    - the 2024-onward column.
    None of these can change the verdict.

KNOWN LIMITATIONS (stated before the run)
    - India VIX is ONE number: a roughly at-the-money 30-day implied volatility. Real 5% out-of-the-money
      NIFTY puts trade at a HIGHER implied volatility than the VIX and 5% out-of-the-money calls at a LOWER
      one (the volatility skew). So this backtest UNDERSTATES the put premium collected and OVERSTATES the
      call premium. The put is the leg the losses come from, so the understatement is on the conservative
      side and the overstatement on the optimistic side; the net direction is not known and is not modelled.
    - Securities transaction tax on in-the-money expiry settlement is not modelled separately; the percent of
      premium above is the only cost charged.
    - No bid-ask spread beyond that cost; no slippage on a gap-down settlement.
=============================== END PRE-REGISTRATION ===========================

Run:
  .venv/bin/python 35_monthly_strangle.py
  .venv/bin/python 35_monthly_strangle.py --save
  flags: --start YYYY-MM-DD, --is-from 2008-03-03, --oos-from 2015-01-01, --recent-from 2024-01-01,
         --draws 2000, --block 12, --seed 7,
         --lot 75, --margin-pct 13, --rate 6.5, --div 1.2, --otm 5.0
"""
import argparse
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import norm, ttest_1samp

import costs as costmodel
from mclib import DATA, Report, load_official_daily, of, size_on_capital, sizing_table

WRAP = 140
STRIKE_STEP = 50
VIX_CSV = DATA / "INDIA VIX_yahoo_daily.csv"
TUESDAY_FROM = pd.Period("2025-09", "M")
COST = costmodel.OPTION_RT_PCT_OF_PREMIUM       # THE cost: percent of entry premium per round trip at the discount broker, from costs.py

PREREG_START = "=============================== PRE-REGISTRATION ==============================="
PREREG_END = "=============================== END PRE-REGISTRATION ==========================="


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def kn(k, n) -> str:
    return of(k, n)


def rs(x) -> str:
    return f"{x:+,.0f}" if np.isfinite(x) else "n/a"


# ----------------------------------------------------------------------------- calendar
def monthly_expiries(trading_days: pd.DatetimeIndex) -> pd.Series:
    out = {}
    td = pd.DatetimeIndex(trading_days)
    months = pd.period_range(td.min().to_period("M"), td.max().to_period("M"), freq="M")
    for m in months:
        weekday = 1 if m >= TUESDAY_FROM else 3
        days = pd.date_range(m.start_time, m.end_time, freq="D")
        cand = days[days.weekday == weekday].max()
        if cand > td.max():
            continue
        i = td.searchsorted(cand, side="right") - 1
        if i >= 0 and td[i].to_period("M") == m:
            out[m] = td[i]
    return pd.Series(out).sort_values()


# ----------------------------------------------------------------------------- Black-Scholes
def bs(S, K, T, sigma, r, q, kind) -> float:
    S, K, T, sigma = map(float, (S, K, T, sigma))
    if T <= 0 or sigma <= 0:
        return max(S - K, 0.0) if kind == "c" else max(K - S, 0.0)
    sq = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / sq
    d2 = d1 - sq
    if kind == "c":
        return S * np.exp(-q * T) * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    return K * np.exp(-r * T) * norm.cdf(-d2) - S * np.exp(-q * T) * norm.cdf(-d1)


def grid(x) -> float:
    return float(np.round(x / STRIKE_STEP) * STRIKE_STEP)


# ----------------------------------------------------------------------------- the trades
def build_trades(close: pd.Series, vix: pd.Series, expiries: pd.Series, a, cost: float) -> tuple:
    """One row per month: sell the strangle at expiry E, settle at expiry N. 'atm' is the reported-only
    straddle variant priced on the identical dates."""
    rows, skipped = [], []
    dates = list(expiries.values)
    for E, N in zip(dates[:-1], dates[1:]):
        E, N = pd.Timestamp(E), pd.Timestamp(N)
        if E not in vix.index:
            skipped.append((E, "no India VIX print on the entry expiry"))
            continue
        S0, S1, v = float(close.loc[E]), float(close.loc[N]), float(vix.loc[E]) / 100
        T = (N - E).days / 365
        r, q, lot = a.rate / 100, a.div / 100, a.lot
        Kp, Kc = grid(S0 * (1 - a.otm / 100)), grid(S0 * (1 + a.otm / 100))
        Ka = grid(S0)

        def trade(kp, kc):
            prem = bs(S0, kp, T, v, r, q, "p") + bs(S0, kc, T, v, r, q, "c")
            payoff = max(kp - S1, 0.0) + max(S1 - kc, 0.0)
            fee = prem * cost / 100
            return prem, payoff, (prem - payoff - fee) * lot

        prem, payoff, pnl = trade(Kp, Kc)
        _, _, pnl_atm = trade(Ka, Ka)
        margin = S0 * lot * a.margin_pct / 100
        rows.append({"entry": E, "exit": N, "year": E.year, "days": (N - E).days, "S_in": S0, "S_out": S1,
                     "vix": float(vix.loc[E]), "Kput": Kp, "Kcall": Kc, "premium": prem, "payoff": payoff,
                     "pnl": pnl, "pnl_atm": pnl_atm, "margin": margin,
                     "pct": pnl / margin * 100, "pct_atm": pnl_atm / margin * 100,
                     "prem_pct": prem / S0 * 100, "move_pct": (S1 / S0 - 1) * 100})
    return pd.DataFrame(rows).set_index("entry"), skipped


# ----------------------------------------------------------------------------- statistics
def max_drawdown_rs(x: np.ndarray) -> float:
    cum = np.cumsum(x)
    peak = np.maximum.accumulate(np.concatenate([[0.0], cum]))[1:]
    return float((cum - peak).min())


def block_bootstrap_p(x: np.ndarray, block: int, draws: int, seed: int) -> tuple:
    """Resample whole blocks of consecutive months with replacement, rebuild a history of the same length,
    take its mean. p = share of those histories whose mean is <= 0."""
    rng = np.random.default_rng(seed)
    n = len(x)
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, max(n - block + 1, 1), size=(draws, nb))
    means = np.empty(draws)
    for i in range(draws):
        s = np.concatenate([x[j:j + block] for j in starts[i]])[:n]
        means[i] = s.mean()
    return float((means <= 0).mean()), means


def stat_block(d: pd.DataFrame, col="pnl", pct="pct") -> dict:
    x, p = d[col].values, d[pct].values
    t = ttest_1samp(x, 0.0)
    return {"n months": len(d), "mean Rs": x.mean(), "median Rs": np.median(x),
            "sigma Rs": x.std(ddof=1), "se Rs": x.std(ddof=1) / np.sqrt(len(x)),
            "t": float(t.statistic), "p (two-sided)": float(t.pvalue),
            "win k/n": kn((x > 0).sum(), len(x)), "mean % margin": p.mean(), "median % margin": np.median(p),
            "annualised % margin": p.mean() * 12, "worst Rs": x.min(), "best Rs": x.max(),
            "max DD Rs": max_drawdown_rs(x), "total Rs": x.sum()}


def period_table(tr: pd.DataFrame, cuts: list) -> pd.DataFrame:
    rows = []
    for label, d in cuts:
        if d.empty:
            continue
        s = stat_block(d)
        rows.append({"period": label, "months": s["n months"], "profit per month, Rs": rs(s["mean Rs"]),
                     "middle month, Rs": rs(s["median Rs"]), "profit per month, % of margin": f"{s['mean % margin']:+.2f}",
                     "months that made money": s["win k/n"], "t-stat": f"{s['t']:+.2f}", "worst month, Rs": rs(s["worst Rs"]),
                     "worst losing run, Rs": rs(s["max DD Rs"]), "total, Rs": rs(s["total Rs"])})
    return pd.DataFrame(rows).set_index("period")


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--start", default="2008-01-01")
    ap.add_argument("--is-from", default="2008-03-03")
    ap.add_argument("--oos-from", default="2015-01-01")
    ap.add_argument("--recent-from", default="2024-01-01")
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--block", type=int, default=12)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--lot", type=int, default=75)
    ap.add_argument("--margin-pct", type=float, default=13.0)
    ap.add_argument("--rate", type=float, default=6.5)
    ap.add_argument("--div", type=float, default=1.2)
    ap.add_argument("--otm", type=float, default=5.0)
    a = ap.parse_args()

    df = load_official_daily(a.start)
    vix = pd.read_csv(VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    vix = vix[vix.notna() & (vix > 0)]
    expiries = monthly_expiries(df.index)
    tr, skipped = build_trades(df["close"], vix, expiries, a, COST)
    is_from, oos_from, rec_from = (pd.Timestamp(x) for x in (a.is_from, a.oos_from, a.recent_from))
    ins = tr[(tr.index >= is_from) & (tr.index < oos_from)]
    oos = tr[tr.index >= oos_from]
    rec = tr[tr.index >= rec_from]
    s = stat_block(oos)
    x = oos["pnl"].values
    p_boot, _ = block_bootstrap_p(x, a.block, a.draws, a.seed)
    g = oos.groupby("year")
    pos_years, n_years = int((g["pnl"].sum() > 0).sum()), int(g.ngroups)
    g1 = (s["mean Rs"] > 0) and (s["t"] > 2)
    g2 = p_boot < 0.05
    g3 = s["annualised % margin"] > a.rate
    dd_months = abs(s["max DD Rs"]) / s["mean Rs"] if s["mean Rs"] > 0 else np.inf
    g4 = abs(s["max DD Rs"]) < 24 * s["mean Rs"] if s["mean Rs"] > 0 else False
    g5 = pos_years / n_years >= 0.60
    working = g1 and g2 and g3 and g4 and g5
    sz = size_on_capital(oos["pnl"], oos["margin"].mean(), record_rs=tr["pnl"])
    worst = oos.loc[oos["pnl"].idxmin()]

    rep = Report("35_monthly_strangle", "Step 35 - monthly short 5% strangle on NIFTY: a pre-registered variance-premium test", a.save)
    rep.answer(working, s["mean Rs"] * sz["risk_lots"], "month", sz["risk_dd"])

    # ------------------------------------------------------------------ what was tested, what happened, why
    say(rep, f"What was tested. On every monthly expiry day since {a.oos_from}, sell one NIFTY put 5% below the index and one call 5% above "
             f"it, one lot of {a.lot}, and hold both to the next monthly expiry. If the index finishes inside that 10%-wide band the seller "
             f"keeps the whole premium; outside it, the seller pays the distance. Premiums are priced by Black-Scholes off India VIX, "
             f"settlement uses NSE's official close, and the cost is {COST:g}% of the premium collected per round trip at the discount broker, from "
             f"costs.py. The rule, the split and the five pass marks were written down and frozen on 2026-09-14, before the first run.")
    say(rep, f"What happened. Over {s['n months']} out-of-sample months the trade made money in {s['win k/n']} of them and averaged "
             f"Rs {s['mean Rs']:,.0f} a month for one lot, but that average sits only {abs(s['t']):.2f} luck-wobbles from zero (t-stat; "
             f"above 2 is hard to get by chance), so it cannot be told apart from nothing. The worst single month, settled "
             f"{pd.Timestamp(worst['exit']).date()}, lost Rs {abs(worst['pnl']):,.0f} a lot, and the worst losing run cost "
             f"Rs {abs(s['max DD Rs']):,.0f} a lot: more than the Rs {s['total Rs']:,.0f} the whole {n_years} years added up to.")
    say(rep, f"Why. Selling far-out-of-the-money options is insurance: a small premium most months and a large claim in the rare month the "
             f"index moves more than 5%. 2020 and the months of 2026 in the file supplied the claims. The cost is not what decides this "
             f"trade; at Rs {(oos['premium'] * COST / 100 * a.lot).mean():,.0f} a month it is the smallest term in it. What decides it is that "
             f"the payouts, once counted, eat the premium, so {sum([g1, g2, g3, g4, g5])} of the five pre-registered gates pass and the trade "
             f"FAILS. Two limits stated before the run: India VIX is one at-the-money number, so the put premium is understated and the call "
             f"premium overstated (the volatility skew), and margin at 13% of the contract value is an assumption, not a SPAN run.")

    # ------------------------------------------------------------------ data
    rep.h("Data and calendar", 2)
    say(rep, f"Index: data/NIFTY 50_day.csv, {len(df):,} rows {df.index.min().date()} to {df.index.max().date()}, NSE's official close. "
             f"Volatility: data/{VIX_CSV.name}, {len(vix):,} prints. {len(expiries)} monthly expiries built from the file's own trading rows "
             f"(last Thursday of the month to August 2025, last Tuesday from September 2025), giving {len(tr)} expiry-to-expiry months; "
             f"{len(skipped)} skipped for a missing India VIX print. Split: {len(ins)} in-sample months ({a.is_from} to {a.oos_from}, sanity "
             f"only) and {len(oos)} out-of-sample months ({a.oos_from} on, the verdict), of which {len(rec)} fall from {a.recent_from}.")

    # ------------------------------------------------------------------ by period
    rep.h("Results by period, one lot, after cost", 2)
    say(rep, "One row is one stretch of history; its numbers are over the monthly trades whose entry falls in that stretch, for one lot after "
             "cost. 'Middle month' is the median (half the months did better, half worse); 't-stat' is the average divided by its luck-wobble; "
             "'worst losing run' is the largest fall from a high point to a later low point of the running total.")
    rep.table(period_table(tr, [(f"{a.is_from} to {a.oos_from} IN-SAMPLE (flattering)", ins),
                                (f"{a.oos_from} on OUT-OF-SAMPLE (the verdict)", oos),
                                (f"{a.recent_from} on (reported only)", rec)]))
    say(rep, f"What this table says: the trade collected a small profit in most months in every stretch, and its single worst month is "
             f"about {abs(s['worst Rs']) / s['mean Rs']:.0f} times the size of its average month.")

    # ------------------------------------------------------------------ per year
    rep.h("Out-of-sample year by year", 2)
    say(rep, "One row is one calendar year of out-of-sample months, grouped by the entry date, for one lot after cost.")
    yr = pd.DataFrame({"months": g.size(), "profit per month, Rs": [rs(v) for v in g["pnl"].mean()],
                       "total for the year, Rs": [rs(v) for v in g["pnl"].sum()],
                       "months that made money": [kn((e["pnl"] > 0).sum(), len(e)) for _, e in g],
                       "worst month, Rs": [rs(v) for v in g["pnl"].min()]})
    yr.index.name = "year"
    rep.table(yr)
    say(rep, f"What this table says: {pos_years} of the {n_years} out-of-sample years finished positive; 2020 and the months of 2026 in the "
             f"file account for the whole shortfall, which is the shape the gates were written to catch.")

    # ------------------------------------------------------------------ gates
    rep.h("The five pre-registered gates", 2)
    say(rep, f"Gate (i) asked whether the average month made money after cost by more than luck would explain: Rs {s['mean Rs']:,.0f} a "
             f"month across {s['n months']} months, {abs(s['t']):.2f} luck-wobbles from zero, so it {'PASSES' if g1 else 'FAILS'} the bar of two. "
             f"Gate (ii) asked the same a second way, re-drawing whole {a.block}-month blocks of the real months {a.draws:,} times: "
             f"{int(p_boot * a.draws)} of the {a.draws:,} fake histories came out at or below zero (a share of {p_boot:.3f}), so it "
             f"{'PASSES' if g2 else 'FAILS'} the bar of 0.05.")
    say(rep, f"Gate (iii) asked whether the margin is better used here than left in cash: {s['annualised % margin']:+.1f}% a year on the "
             f"deposit against the {a.rate:.1f}% cash earns, so it {'PASSES' if g3 else 'FAILS'}. Gate (iv) asked how long the worst stretch "
             f"takes to dig out of: Rs {abs(s['max DD Rs']):,.0f}, which is {dd_months:.1f} average months of profit against a bar of 24, so it "
             f"{'PASSES' if g4 else 'FAILS'}. Gate (v) asked whether the profit is spread across years: {pos_years} of {n_years} years positive "
             f"({pos_years / n_years * 100:.0f}%), so it {'PASSES' if g5 else 'FAILS'} the 60% bar.")
    say(rep, "One row is one pre-registered gate: what the out-of-sample months produced, the bar written down before the run, and the grade.")
    grades = pd.DataFrame([
        {"gate": "(i) average month positive, t-stat above 2", "measured": f"Rs {s['mean Rs']:+,.0f} a month, t-stat {s['t']:+.2f}", "bar": "t-stat above 2",
         "grade": "PASS" if g1 else "FAIL"},
        {"gate": "(ii) block-bootstrap share at or below zero", "measured": f"{p_boot:.4f} ({a.draws:,} draws, {a.block}-month blocks)",
         "bar": "below 0.05", "grade": "PASS" if g2 else "FAIL"},
        {"gate": "(iii) yearly return on margin", "measured": f"{s['annualised % margin']:+.1f}% a year", "bar": f"above {a.rate:.1f}%",
         "grade": "PASS" if g3 else "FAIL"},
        {"gate": "(iv) worst losing run in months of profit", "measured": f"Rs {s['max DD Rs']:+,.0f} = {dd_months:.1f} months", "bar": "under 24 months",
         "grade": "PASS" if g4 else "FAIL"},
        {"gate": "(v) share of years that made money", "measured": f"{pos_years} of {n_years} ({pos_years / n_years * 100:.0f}%)", "bar": "at least 60%",
         "grade": "PASS" if g5 else "FAIL"},
    ]).set_index("gate")
    rep.table(grades)
    n_pass = sum([g1, g2, g3, g4, g5])
    say(rep, f"What this table says: {n_pass} of the five gates pass, so the trade FAILS as pre-registered, and the fail action applies as "
             f"written: do not retune the strike, the horizon or the margin.")

    # ------------------------------------------------------------------ sizing
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"Margin is assumed at {a.margin_pct:.0f}% of the contract value (index x {a.lot}), about Rs {sz['margin_per_lot']:,.0f} per lot "
             f"at out-of-sample index levels. Earnings are the out-of-sample average; the worst run is the worst on the whole record since 2008.")
    sizing_table(rep, sz, s["mean Rs"], "month")
    rep.save()


if __name__ == "__main__":
    main()
