"""
Step 4: first backtest with costs - hold NIFTY overnight only.

Rules (all decided before looking at the backtest output):
  buy_and_hold        own the index every day (benchmark)
  overnight_all       buy at the last bar before 15:30, sell at the 09:15 open next day, every night
                      -> PRE-SPECIFIED hypothesis: the overnight-return anomaly is documented in the literature
  overnight_after_up  same, but only on nights that follow an UP day (close > previous close)
                      -> IN-SAMPLE choice: this filter was picked after seeing Table A of step 2, so treat with suspicion
  overnight_after_su  same, but only after a session-up day (close > open)             -> also in-sample
  session_only        buy the 09:15 open, sell the last bar, every day (the mirror image)

COST: the project's one figure, from costs.py: a NIFTY futures round trip at the discount broker, charged as half per side.
Rupees are for one NIFTY futures lot of 75 at the index level on the night; margin 13% of contract value.

Nights are skipped (position flat) when either the close or the next open is on an invalid day (<300 bars).
Caveats: entry "at the last bar" assumes you know the day's direction one minute before close (true in practice by 15:29,
but the fill is at 15:29-15:30 prices). Gaps are SPOT index gaps; a futures position also carries basis drift and rollover.

Run:  .venv/bin/python 04_overnight_backtest.py     (add --save to write results/04_overnight_backtest.md)
      flags: --start YYYY-MM-DD
"""
import argparse
import math
import textwrap

import numpy as np
import pandas as pd

import costs
from mclib import LOT, MARGIN_PCT, Report, load_tradeable_daily, add_legs, of, rs, size_on_capital, sizing_table, transition_report, worst_run_rs

COST_RT = costs.futures_rt_pct("discount")            # percent of contract value per round trip, THE cost
COST_SIDE = COST_RT / 2
OOS_START = "2022-01-01"                   # rules fixed on 2015-2021 data; 2022+ is the honest check
                                           # (if the window starts later than this, the last 30% of the window is used instead)
TRADING_DAYS = 252
WRAP = 140
STRATEGIES = ["overnight_all", "overnight_after_up", "overnight_after_su", "session_only", "buy_and_hold"]
NAMES = {"overnight_all": "hold every night", "overnight_after_up": "hold the night after an up day (chosen in-sample)",
         "overnight_after_su": "hold the night after a session-up day (chosen in-sample)",
         "session_only": "hold the session, 09:15 to 15:29 (the mirror)", "buy_and_hold": "own the index throughout"}


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def build_returns(d: pd.DataFrame):
    """% return per strategy per day before cost (0 = flat), whether it traded, and the index level the position was sized at.
    The gap on day t is earned by a position opened on day t-1, so its notional is the previous close."""
    r = pd.DataFrame(index=d.index)
    vc = d.loc[d["valid"], "close"]
    r["buy_and_hold"] = (vc.pct_change() * 100).reindex(d.index).fillna(0)
    gap = d["gap_pct"]                                     # NaN when yesterday or today is invalid
    prev_day = d["DAY"].shift(1)
    prev_sess = d["INTRA"].shift(1)
    r["overnight_all"] = gap.fillna(0)
    r["overnight_after_up"] = gap.where(prev_day == "UP").fillna(0)
    r["overnight_after_su"] = gap.where(prev_sess == "IU").fillna(0)
    r["session_only"] = d["sess_pct"].fillna(0)
    traded = pd.DataFrame(index=d.index)
    traded["buy_and_hold"] = False                          # one round trip in 11 years: cost ignored
    traded["overnight_all"] = gap.notna()
    traded["overnight_after_up"] = gap.notna() & (prev_day == "UP")
    traded["overnight_after_su"] = gap.notna() & (prev_sess == "IU")
    traded["session_only"] = d["sess_pct"].notna()
    base = pd.DataFrame({s: d["close"].shift(1) for s in STRATEGIES}, index=d.index)
    base["session_only"] = d["open"]
    return r, traded, base


def metrics(gross: pd.Series, traded: pd.Series, base: pd.Series) -> dict:
    """Everything after cost. Rupees are for one lot of LOT at the index level the position was opened at."""
    net = gross - traded * COST_RT
    eq = (1 + net / 100).cumprod()
    n = int(traded.sum())
    t_net = net[traded]
    rupees = (t_net / 100 * base[traded] * LOT)
    sigma = t_net.std(ddof=1) if n > 1 else np.nan
    se = sigma / math.sqrt(n) if n > 1 else np.nan
    return {"total_%": (eq.iloc[-1] - 1) * 100, "dd_%": (eq / eq.cummax() - 1).min() * 100, "n": n,
            "hits": int((t_net > 0).sum()) if n else 0, "mean_%": t_net.mean() if n else np.nan, "sigma_%": sigma, "se_%": se,
            "t": t_net.mean() / se if se and se > 0 else np.nan, "mean_rs": rupees.mean() if n else np.nan,
            "rupees": rupees, "dd_rs": worst_run_rs(rupees) if n else 0.0, "margin": float((base[traded] * LOT * MARGIN_PCT / 100).mean()) if n else np.nan}


def nights_for_t2(m: dict) -> str:
    """Nights needed for t = 2 at the observed net mean and spread: (2 sigma / mean)^2."""
    if not (m["mean_%"] > 0) or not (m["sigma_%"] > 0):
        return "not reachable (the average night is not positive)"
    return f"{math.ceil((2 * m['sigma_%'] / m['mean_%']) ** 2):,} nights"


def block(r, traded, base) -> pd.DataFrame:
    """One row per strategy, after cost, one lot."""
    out = {}
    for s in STRATEGIES:
        m = metrics(r[s], traded[s], base[s])
        if s == "buy_and_hold":
            out[NAMES[s]] = {"nights held": "every day", "nights that made money": "", "profit per night, % of index": "",
                             "profit per night, Rs (one lot)": "", "t-stat": "", "total over the window, %": f"{m['total_%']:+.0f}",
                             "worst fall of the running total, %": f"{m['dd_%']:.0f}", "worst losing run, Rs (one lot)": ""}
            continue
        out[NAMES[s]] = {"nights held": f"{m['n']:,}", "nights that made money": of(m["hits"], m["n"]),
                         "profit per night, % of index": f"{m['mean_%']:+.4f}", "profit per night, Rs (one lot)": rs(m["mean_rs"]),
                         "t-stat": f"{m['t']:+.2f}", "total over the window, %": f"{m['total_%']:+.0f}",
                         "worst fall of the running total, %": f"{m['dd_%']:.0f}", "worst losing run, Rs (one lot)": f"-{m['dd_rs']:,.0f}"}
    df = pd.DataFrame(out).T
    df.index.name = "strategy"
    return df


def main():
    global OOS_START
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/04_overnight_backtest.md")
    ap.add_argument("--start", default=None, help="first date to analyse, e.g. 2024-01-01 (default: whole file)")
    args = ap.parse_args()

    d = add_legs(load_tradeable_daily())
    if args.start:
        d = d.loc[args.start:]
    r, traded, base = build_returns(d)
    if d.index.min() >= pd.Timestamp(OOS_START):
        OOS_START = str(d.index[int(len(d) * 0.7)].date())
    m = r.index >= OOS_START
    full = {s: metrics(r[s], traded[s], base[s]) for s in STRATEGIES}
    oos = {s: metrics(r[m][s], traded[m][s], base[m][s]) for s in STRATEGIES}
    o, f = oos["overnight_all"], full["overnight_all"]
    ou = oos["overnight_after_up"]
    working = o["mean_%"] > 0 and o["t"] > 2
    sz = size_on_capital(o["rupees"], o["margin"], record_rs=f["rupees"])
    pre = d.loc[:OOS_START].iloc[:-1]
    tr = transition_report(pre["DAY"], pre["GAP"].shift(-1), "", "GU", ["UP", "DOWN"], ["GU", "GD"])
    visible = tr.p_value < 0.05 and tr.probs.loc["UP", "GU"] > tr.probs.loc["DOWN", "GU"]

    rep = Report("04_overnight_backtest", "Step 4 - holding NIFTY overnight only, after cost", save=args.save)
    rep.answer(working, o["mean_rs"] * sz["risk_lots"], "night", sz["risk_dd"])

    say(rep, f"What was tested. Buy one NIFTY futures lot at the last price before the 15:30 close and sell it at the 09:15 open the next "
             f"morning, every night, on tradeable minute-bar prices from {d.index.min().date()} to {d.index.max().date()}. The idea comes "
             f"from the literature (the index's drift is earned overnight, not during the session), so it was fixed before the data was "
             f"read. Two filtered versions, holding only after an up day or after a session-up day, were added after looking at step 2, "
             f"so they are in-sample and flattering. The cost is {COST_RT:.4f}% of the contract value per round trip at the discount broker, from "
             f"costs.py; rupees are for one lot of {LOT}, margin {MARGIN_PCT:.0f}% of the contract value.")
    say(rep, f"What happened. Over the whole file, holding every night made {f['mean_%']:+.4f}% of the index a night after cost, about "
             f"Rs {f['mean_rs']:,.0f} a lot, with a t-stat of {f['t']:.2f} (the average is {f['t']:.1f} times its luck-wobble; above 2 is "
             f"hard to get by chance). But the rules were fixed on 2015-2021 data, so only {OOS_START} onward counts as a test, and there "
             f"the same trade made {o['mean_%']:+.4f}% a night, Rs {o['mean_rs']:,.0f} a lot, on {o['n']:,} nights with a t-stat of "
             f"{o['t']:.2f}: indistinguishable from zero. At that average and spread it would take {nights_for_t2(o)} to reach a t-stat of 2, "
             f"against the {o['n']:,} the window holds.")
    say(rep, f"Why. The average night is worth a few hundredths of a percent of the index and the round trip eats most of it, so the answer "
             f"turns on the last two years, which were weak. The filtered version, holding only after an up day, shows "
             f"{ou['mean_%']:+.4f}% a night (t-stat {ou['t']:.2f}) since {OOS_START}, but that filter was chosen after seeing the data"
             + (" and was not visible before the split," if not visible else ",")
             + f" so the number is not evidence. Two things no table here prices: the same overnight gap that pays the trade can open far "
             f"against it with no chance to exit, and the bid-ask spread crossed at 15:29 and 09:15 is not in the cost. Step 27 re-runs this "
             f"with the decision taken at 15:15, the last time anyone can act, and runs the forward test.")

    rep.h(f"Every strategy, {OOS_START} onward: the test window", 2)
    say(rep, f"One row is one strategy over {d.loc[OOS_START:].index.min().date()} to {d.index.max().date()}, after cost, one lot. 'Profit "
             f"per night' is the average over the nights held; 't-stat' is that average divided by its luck-wobble; 'worst fall of the "
             f"running total' is the largest fall from a peak of the compounded total; 'worst losing run' is the same in rupees for one lot, "
             f"added up night by night. Owning the index throughout is the benchmark and pays no cost.")
    rep.table(block(r[m], traded[m], base[m]))
    say(rep, f"What this table says: holding every night since {OOS_START} made Rs {o['mean_rs']:,.0f} a night at a t-stat of {o['t']:.2f}; "
             f"the filtered rows look better but were chosen with hindsight; holding the session instead loses steadily.")

    rep.h(f"Every strategy, whole file {d.index.min().date()} to {d.index.max().date()}", 2)
    say(rep, "Same rows and columns over the whole file. The overnight rows before 2022 are the data the rules were read off, so they flatter.")
    rep.table(block(r, traded, base))
    say(rep, f"What this table says: over the whole file every overnight version is positive after cost and the session version is deeply "
             f"negative; the drift of the index is earned overnight. The strength is in the early years.")

    rep.h("Year by year, after cost", 2)
    say(rep, "One row is one calendar year. Each strategy column is that year's compounded result in percent; the last column counts the "
             "nights the up-day filter actually traded.")
    net = r - traded * COST_RT
    yearly = net.groupby(net.index.year).apply(lambda x: ((1 + x / 100).prod() - 1) * 100)
    yearly.columns = [NAMES[c] if c in NAMES else c for c in yearly.columns]
    yearly = yearly.round(1)
    yearly["nights traded after an up day"] = traded["overnight_after_up"].groupby(traded.index.year).sum().astype(int)
    yearly.index.name = "year"
    rep.table(yearly, floatfmt=("", ".1f", ".1f", ".1f", ".1f", ".1f", ".0f"))
    say(rep, "What this table says: the overnight profit is not spread evenly; a handful of years carry it and the recent years are the weak "
             "ones, which is why the test window cannot tell it from zero.")

    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One futures lot is about Rs {o['margin'] / MARGIN_PCT * 100:,.0f} of index at test-window levels and needs about "
             f"Rs {o['margin']:,.0f} of overnight margin at {MARGIN_PCT:.0f}%. Earnings are the average since {OOS_START}; the worst run is "
             f"the worst on the whole record for holding every night.")
    sizing_table(rep, sz, o["mean_rs"], "night")
    rep.save()


if __name__ == "__main__":
    main()
