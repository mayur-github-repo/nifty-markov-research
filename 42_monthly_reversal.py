"""
Step 42 - monthly reversal on the 181-stock universe: Jegadeesh (1990) priced at Indian delivery cost.

=============================== PRE-REGISTRATION ===============================
WRITTEN AND FROZEN ON 2026-09-17, BEFORE THE SCRIPT WAS RUN EVEN ONCE.
Nothing between these lines was changed after the first run. If a coding bug is found, the bug is named in the
report and the corrected run is the one shown; no decile cut, holding period, cost, split or gate is touched.

WHY THIS FILE EXISTS (the user's question, 2026-09-17)
    Jegadeesh 1990, Journal of Finance 45(3) 881-898, "Evidence of predictable behavior of security returns".
    Abstract as read on ideas.repec.org on 2026-09-17: monthly stock returns have significant NEGATIVE first-order
    serial correlation (last month's losers tend to win next month) and significant POSITIVE correlation at longer
    lags, strongest at twelve months; one-step-ahead forecasts from those lags sort stocks into ten portfolios,
    and the difference in abnormal return between the extreme deciles is 2.49% per month over 1934-1987, US stocks.
    Only the abstract was read, so the 2.49% is *unverified* beyond it. Two cautions for the comparison: (i) his
    sort is a regression forecast that uses lags 1 to 12 together, not the raw past-one-month return used here, so
    our variant A is the one-lag cousin and variant C picks up the 12-month lag he also reports; (ii) his figure is
    the long-minus-short SPREAD per rupee of one leg, which is twice the per-rupee-of-book number this file prints
    as the book return; the decile table shows the spread directly so the two are compared like with like.
    The user asked whether this survives on Indian stocks when the hold is a month, i.e. at DELIVERY cost.

ROADMAP ROW 42, VERBATIM (research/roadmap.md, read again at run time and printed in the report)
    | 42 | monthly reversal, Jegadeesh 1990 (user asked 2026-09-17; the paper reports about 2.49% a month gross on
    US stocks 1934-1987 for a long-short of last-month losers minus winners) | on the 181 clean stocks in
    data/stocks/: at each month end rank by the past one-month return; long the bottom decile, short the top
    decile, equal weight, hold one month; also the bottom-decile long-only leg (implementable in cash delivery) and
    the 12-1 momentum version for contrast; DELIVERY cost 0.238% RT since the hold is a month, plus the 0.10% gate
    for reference | `data/stocks/*.csv` | in-sample 2001-2014 / out-of-sample 2015-2022 | 0.238% RT delivery
    (cash), 0.059% + spread (futures) | OOS long-short gross > 0 with t > 2 AND the long-only leg beats owning all
    stocks equal-weight after delivery cost | not run | PROPOSED |

THE RULE
    universe     data/stocks/ exactly as file 37 loads it (its load_universe is imported, not copied): the 19 stocks
                 with an unadjusted split-sized jump are OUT (manifest column 'excluded'); stock-years whose median
                 close is under Rs 10 are OUT. Counts are printed. NIFTY50.csv is the calendar only, never a stock.
    prices       CLOSE-to-CLOSE only; the open is never used. Missing days are NOT forward-filled.
    calendar     a month end t is the last trading day of a calendar month in NIFTY50.csv. The file ends on
                 2022-02-11; a final month that does not run to its last business day is a partial month and is
                 never a formation or an exit date. So the last exit is the January-2022 month end.
    signals      M(t) = close at month end t.
                 A   past-1-month return   M(t) / M(t-1) - 1
                 C   12-1 momentum         M(t-1) / M(t-12) - 1   (skips the most recent month, the usual form)
    eligibility  a stock is ranked at t only if it has a real close at t and at every close its signal needs.
                 k = n_eligible // 10 per leg. A month with fewer than 20 eligible names is skipped and counted.
    A  long-short reversal   long the k lowest past-1-month returns, short the k highest; equal weight; hold to t+1.
    B  long-only             the long leg of A alone (the version a cash delivery account can hold).
    C  12-1 momentum         long the k highest 12-1 returns, short the k lowest; equal weight; hold to t+1. Contrast.
    D  own everything        every stock eligible for A, equal weight, hold to t+1; the benchmark for B.
    exit         the close at month end t+1. A position whose stock has no close there is carried at ZERO in the
                 book and counted; it is dropped from the per-position (per-bet) figures.
    rebalance    at every month end; positions are rebuilt from the new ranking.

CONVENTIONS
    return per rupee of GROSS book.  A and C: 0.5 x [mean r(t+1) over long names - mean r(t+1) over short names].
                                     B and D: mean r(t+1) over the names held.
    Jegadeesh's 2.49% is the spread, long minus short, = 2 x the A book return; the decile table prints D1 - D10.
    turnover(t) = sum_i |w_i(t) - w_i(t-1)| / 2 in round trips per rupee of gross book, target weights against
                  target weights (price drift inside the month is ignored). The first month's entry counts half a
                  round trip (a buy with no sell); the final exit is not charged. A name that stays in the same leg
                  does not turn over. net(t) = gross(t) - turnover(t) x cost per round trip.
    a BET = one stock position; its return is the stock's month return, signed (+ long, - short).
    bets per year = 12 x 2k (median k). Sharpe law (medallion-cornell.md): annual Sharpe ~ (edge per bet / spread
                  per bet) x sqrt(bets per year) if bets were independent; printed next to the realised number.
    Sharpe ratio = mean / std of the MONTHLY series x sqrt(12). t-stat = mean / (std / sqrt(n)).
    annualised = mean x 12 (arithmetic) and the compounded total over the period; drawdown on the compounded curve.
    break-even cost per round trip = gross mean per month / mean turnover per month.

COSTS, per round trip of one position, charged on each month's turnover
    delivery   cash DELIVERY schedule from file 37's statutory_costs (STT 0.1% each side, NSE 0.00307% per side,
               SEBI Rs 10/crore per side, stamp 0.015% on the buy, GST on NSE+SEBI, Rs 15.34 DP charge) on a
               Rs 1,00,000 position: 0.238% RT. Verified 2026-09-15 on zerodha.com/charges (Source: Web). The grade uses this.
    gate       0.10% RT, the project's reference gate.
    futures    0.059% statutory + brokerage (re-verified 2026-09-15, NSE levies page) + 0.05% assumed spread =
               0.109% RT. HYPOTHETICAL: whether each name had a liquid single-stock future on each date is not
               checked here, carry (about 0.5% a month at 6.5%/yr on the long leg, earned on the short) is not
               charged, and lot rounding is ignored.
    A and C are NOT implementable in cash: a retail account cannot carry a cash short overnight (file 37). B is.

SPLIT      in-sample: exits before 2015-01-01 (--oos-from). out-of-sample: exits from 2015-01-01 to the last exit,
           2022-01-31. Every table shows both. The out-of-sample half decides. --start 2001-01-01 is the first
           formation date allowed.

VOLATILITY SPLIT   NIFTY realised volatility per calendar year from data/NIFTY 50_day.csv (std of daily log
           returns x sqrt(250)), years 2001-2022; top tercile of years vs the rest, per variant and period.

PASS (roadmap row 42; graded in prose in the report)
    gate 1: out-of-sample A gross mean > 0 with t > 2.
    gate 2: out-of-sample B net of delivery cost beats D net of delivery cost (mean per month), D charged its own
            small rebalancing turnover at the same delivery cost.

Run:  .venv/bin/python 42_monthly_reversal.py --save
flags: --save, --start 2001-01-01, --oos-from 2015-01-01
"""
import argparse
import importlib.util
import time

import numpy as np
import pandas as pd

from mclib import Report, ROOT, load_official_daily


def _load37():
    spec = importlib.util.spec_from_file_location("cs37", ROOT / "37_cross_sectional_reversal.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cs37 = _load37()
load_universe, statutory_costs, check_markdown, say, kn = (cs37.load_universe, cs37.statutory_costs,
                                                           cs37.check_markdown, cs37.say, cs37.kn)
MIN_ELIGIBLE = cs37.MIN_ELIGIBLE
PRICE_FLOOR = cs37.PRICE_FLOOR
NIFTY_NAME = cs37.NIFTY_NAME
POSITION = 100000.0
ANN_M = 12
ANN_D = 250
GATE_RT = 0.10
FUT_STAT, FUT_SPREAD = 0.059, 0.05
MOM_LB = 12


# ----------------------------------------------------------------------------- calendar and signals
def month_ends(cal: pd.DatetimeIndex):
    """Last trading day of each calendar month. A final month that does not reach its last business day is dropped."""
    s = pd.Series(cal, index=cal)
    me = pd.DatetimeIndex(sorted(s.groupby([cal.year, cal.month]).max().values))
    last = me[-1]
    complete = (last + pd.offsets.BDay(1)).month != last.month
    return (me if complete else me[:-1]), complete


def mstats(x: pd.Series):
    x = x.dropna()
    n = len(x)
    if n == 0:
        return dict(n=0, mean=np.nan, sd=np.nan, t=np.nan, wins=0, sharpe=np.nan, ann=np.nan, total=np.nan, mdd=np.nan)
    eq = (1 + x / 100).cumprod()
    out = dict(n=n, mean=x.mean(), sd=np.nan, t=np.nan, wins=int((x > 0).sum()), sharpe=np.nan, ann=x.mean() * ANN_M,
               total=(eq.iloc[-1] - 1) * 100, mdd=(eq / eq.cummax() - 1).min() * 100)
    if n >= 2:                                   # wobble, t and Sharpe need at least two months
        out["sd"] = x.std(ddof=1)
        out["t"] = out["mean"] / (out["sd"] / np.sqrt(n))
        out["sharpe"] = out["mean"] / out["sd"] * np.sqrt(ANN_M)
    return out


def decile_masks(sig: pd.DataFrame, k: pd.Series):
    """low = the k lowest signals per row, high = the k highest. rank 1 = lowest."""
    n_el = sig.notna().sum(axis=1)
    rank = sig.rank(axis=1, method="first").to_numpy()
    kk, nn = k.to_numpy()[:, None], n_el.to_numpy()[:, None]
    low = (rank <= kk) & (kk > 0)
    high = (rank > nn - kk) & (kk > 0)
    return low, high


def book(W: np.ndarray, F: np.ndarray):
    """W target weights at formation (months x N), F forward % return to the next month end (NaN = no exit close).
    Returns gross % per rupee of book, turnover in round trips per rupee, and the count of positions carried at zero."""
    has = ~np.isnan(F)
    r0 = np.where(has, F, 0.0)
    gross = (W * r0).sum(axis=1)
    prevW = np.vstack([np.zeros((1, W.shape[1])), W[:-1]])
    turnover = np.abs(W - prevW).sum(axis=1) / 2
    missing = ((W != 0) & ~has).sum(axis=1)
    return gross, turnover, missing


# ----------------------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--start", default="2001-01-01")
    ap.add_argument("--oos-from", default="2015-01-01")
    a = ap.parse_args()
    t_run = time.perf_counter()
    start, oos = pd.Timestamp(a.start), pd.Timestamp(a.oos_from)

    C, TO, manifest, low_years, low_cells = load_universe()
    me, cal_complete = month_ends(C.index)
    M = C.loc[me]                                                        # month-end closes (months x stocks)
    F = (M.shift(-1) / M - 1) * 100                                      # forward return to the next month end (%)
    sigA = (M / M.shift(1) - 1) * 100                                    # past-1-month return (%)
    sigC = ((M.shift(1) / M.shift(MOM_LB) - 1) * 100).where(M.notna())  # 12-1 momentum (%), needs a close at t to enter
    n_months = len(me)
    form_ok = np.zeros(n_months, dtype=bool)
    form_ok[:-1] = True                                                  # the last month end has no exit
    form_ok &= np.asarray(me >= start)

    costs = statutory_costs(POSITION)
    DELIV_RT = costs["delivery_pct"]
    FUT_RT = FUT_STAT + FUT_SPREAD
    COSTS = {"delivery": DELIV_RT, "gate": GATE_RT, "futures (hyp.)": FUT_RT}

    # ---- weights
    V = {}
    nA = sigA.notna().sum(axis=1)
    kA = (nA // 10).where(nA >= MIN_ELIGIBLE, 0).where(pd.Series(form_ok, index=me), 0).astype(int)
    lowA, highA = decile_masks(sigA, kA)
    kkA = kA.to_numpy()[:, None]
    WA = np.where(lowA, 1.0, 0.0) - np.where(highA, 1.0, 0.0)
    WA = WA / np.where(kkA > 0, 2 * kkA, 1)
    WB = np.where(WA > 0, WA, 0.0) * 2                                   # per rupee of the long leg
    eligD = sigA.notna().to_numpy() & (kkA > 0)
    WD = eligD / np.maximum(eligD.sum(axis=1, keepdims=True), 1)

    nC = sigC.notna().sum(axis=1)
    kC = (nC // 10).where(nC >= MIN_ELIGIBLE, 0).where(pd.Series(form_ok, index=me), 0).astype(int)
    lowC, highC = decile_masks(sigC, kC)
    kkC = kC.to_numpy()[:, None]
    WC = np.where(highC, 1.0, 0.0) - np.where(lowC, 1.0, 0.0)
    WC = WC / np.where(kkC > 0, 2 * kkC, 1)

    Fv = F.to_numpy()
    exit_dates = pd.DatetimeIndex(list(me[1:]) + [pd.NaT])
    for name, W, k, long_m, short_m in (("A", WA, kA, lowA, highA), ("B", WB, kA, lowA, None),
                                        ("C", WC, kC, highC, lowC), ("D", WD, kA, eligD, None)):
        gross, to, miss = book(W, Fv)
        active = (k.to_numpy() > 0)
        df = pd.DataFrame({"gross": gross, "turnover": to, "missing": miss, "k": k.to_numpy(),
                           "n_el": (nA if name != "C" else nC).to_numpy(), "formed": me},
                          index=exit_dates).loc[active]
        df = df[df.index.notna()]
        for cn, c in COSTS.items():
            df[f"net {cn}"] = df["gross"] - df["turnover"] * c
        bets = []
        for m, sgn in ((long_m, 1.0), (short_m, -1.0)):
            if m is None:
                continue
            mm = m & active[:, None]
            bets.append(pd.DataFrame({"exit": np.repeat(exit_dates.values, mm.sum(axis=1)), "ret": sgn * Fv[mm],
                                      "side": "L" if sgn > 0 else "S"}))
        V[name] = dict(daily=df, bets=pd.concat(bets, ignore_index=True))

    periods = {"IS": lambda ix: ix < oos, "OOS": lambda ix: ix >= oos}

    # ---- decile curves
    dec_rows, spread_series = {}, {}
    for sname, sig, k in (("A", sigA, kA), ("C", sigC, kC)):
        n_el = sig.notna().sum(axis=1)
        pr = sig.rank(axis=1, method="first")
        dec = np.ceil(pr.to_numpy() / np.maximum(n_el.to_numpy()[:, None], 1) * 10).clip(1, 10)
        dec = pd.DataFrame(dec, index=me, columns=sig.columns).where(sig.notna() & (k > 0).to_numpy()[:, None])
        dv = dec.to_numpy()
        per_month = pd.DataFrame({d: np.array([np.nanmean(np.where(dv[i] == d, Fv[i], np.nan)) if ((dv[i] == d) & ~np.isnan(Fv[i])).any() else np.nan
                                               for i in range(n_months)]) for d in range(1, 11)}, index=exit_dates)
        per_month = per_month[per_month.index.notna()].dropna(how="all")
        for per, fn in periods.items():
            pm = per_month[fn(per_month.index)]
            dec_rows[(sname, per)] = pm.mean()
            spread_series[(sname, per)] = (pm[1] - pm[10]) if sname == "A" else (pm[10] - pm[1])

    # ---- NIFTY realised vol by year
    nif = load_official_daily("2000-01-01")["close"]
    nif = nif[(nif.index >= start) & (nif.index <= C.index.max())]
    lr = np.log(nif / nif.shift(1)).dropna()
    rv = lr.groupby(lr.index.year).std() * np.sqrt(ANN_D) * 100
    cut = rv.quantile(2 / 3)
    hi_years = sorted(rv[rv >= cut].index.tolist())

    # ============================================================================ report
    rep = Report("42_monthly_reversal", "Step 42 - monthly reversal on 181 NSE stocks: Jegadeesh (1990) at Indian delivery cost", save=a.save)
    rep.text("Terms are explained in plain words in GLOSSARY.md (project root).")

    rep.h("Why this file exists")
    say(rep, "Jegadeesh 1990 (Journal of Finance 45(3), 'Evidence of predictable behavior of security returns') reports that on US stocks 1934-1987 "
             "a long-short portfolio of last month's losers against last month's winners earned about 2.49% a month before costs. That is the "
             "abstract-level figure (ideas.repec.org, read 2026-09-17; Source: Web); the paper itself was not read, so the number is *unverified* beyond it.")
    say(rep, "Two cautions before comparing: his ten portfolios come from a forecast that uses the last twelve monthly lags together, not from the raw "
             "past-one-month return used here; and his 2.49% is the SPREAD between the extreme deciles, long minus short per rupee of one leg, which is "
             "twice this file's per-rupee-of-book number. The decile table below prints the spread so the comparison is like with like.")
    say(rep, "The user asked whether this survives on Indian stocks when each position is held a month, which makes every trade a DELIVERY trade "
             "(delivery: the shares actually move into your demat account, so STT is charged on both sides; the round trip costs 0.238% here, "
             "against 0.083% for a trade closed the same day).")

    rep.h("Pre-registered rule (roadmap row 42, verbatim)")
    row42 = [l for l in (ROOT / "research" / "roadmap.md").read_text().splitlines() if l.startswith("| 42 |")]
    rep.text("```\n" + (row42[0] if row42 else "(row 42 not found in research/roadmap.md)") + "\n```")
    say(rep, "Plain words: at each month end, rank every eligible stock by its return over the month just ended. A decile is one tenth of that ranked "
             "list. Variant A buys the bottom decile (the biggest losers) and sells short the top decile (short: selling borrowed stock to profit from "
             "a fall), equal weight (the same rupees in every name), holds one month, then rebuilds. Long-short means the two legs run together so "
             "the market's own move mostly cancels.")
    say(rep, "Variant B is A's long leg alone: the only version a cash account can hold, since retail cannot carry a cash short overnight. Variant C "
             "is 12-1 momentum, the opposite bet: rank by the return from twelve months ago to one month ago (skipping the latest month), buy the "
             "top decile, short the bottom. Variant D owns every eligible stock equal weight and is the benchmark B must beat.")
    say(rep, f"Cost levels: DELIVERY {DELIV_RT:.3f}% per round trip (the grade); the project's 0.10% gate for reference; and a HYPOTHETICAL "
             f"single-stock-futures column at {FUT_STAT:.3f}% statutory + {FUT_SPREAD:.2f}% assumed spread = {FUT_RT:.3f}%, hypothetical because the "
             f"overlap of this universe with the F&O list on each date, the carry and lot rounding are not checked here. A and C are not implementable "
             f"in cash at any cost; B is.")

    rep.h("Universe and data")
    n_all = int((manifest["symbol"] != NIFTY_NAME).sum())
    n_ex = int(manifest["excluded"].sum())
    say(rep, f"data/stocks/ holds {n_all} stocks plus NIFTY50.csv (calendar only). File 37's loader is imported unchanged: {n_ex} stocks with an "
             f"unadjusted split-sized jump are out, leaving {C.shape[1]} names; {low_years} stock-years ({low_cells:,} stock-days) with a median close "
             f"under Rs {PRICE_FLOOR:.0f} are blanked. Dates {C.index.min().date()} to {C.index.max().date()}. Adjusted means the Kaggle file has "
             f"already rescaled old prices for splits and bonuses; the 19 excluded names are the ones where that adjustment is missing.")
    say(rep, f"Month ends: {n_months} complete calendar months from {me[0].date()} to {me[-1].date()}; the final partial month in the file "
             f"({C.index.max().date()}) is {'complete and kept' if cal_complete else 'partial and never used as a formation or exit date'}. "
             f"Formations from {start.date()}; the last exit is {me[-1].date()}. Only close-to-close returns; missing days are not filled in, so a "
             f"stock is ranked only if it has a real close on every date its signal needs, and a position with no close on its exit date is carried "
             f"at zero and counted.")
    say(rep, "Survivorship: the 200 names are the NIFTY 200 list as of 2022. Stocks that were delisted, merged or fell out before 2022 are missing, "
             "and those are disproportionately the stocks that kept falling. That flatters anything long-only (B and D both), flatters a loser-buying "
             "rule most of all (the losers that never recovered are not in the file), and matters less for the long-short A and C, whose two legs "
             "come from the same list.")
    u_rows = []
    for per, fn in periods.items():
        dA = V["A"]["daily"]
        dd = dA[fn(dA.index)]
        dC = V["C"]["daily"]
        dc = dC[fn(dC.index)]
        skip_mask = form_ok & (nA.to_numpy() < MIN_ELIGIBLE) & np.asarray(fn(me))
        skippedA = int(skip_mask.sum())
        u_rows.append({"period": per, "months (A)": len(dd), "months (C)": len(dc), "median eligible (A)": dd["n_el"].median(),
                       "median k per leg (A)": dd["k"].median(), "min k (A)": dd["k"].min(), "median k (C)": dc["k"].median(),
                       "positions w/o exit close (A)": int(dd["missing"].sum()), "months skipped (<20 names)": skippedA})
    ut = pd.DataFrame(u_rows)
    say(rep, "One row is one half of the history. months: month-long holds scored (count). median eligible: middle count of stocks that could be ranked "
             "(count). median / min k per leg: stocks in each leg, k = eligible // 10 (count). positions w/o exit close: positions carried at zero "
             "(count). months skipped: months with fewer than 20 eligible names (count).")
    rep.table(ut, floatfmt=(None, ".0f", ".0f", ".0f", ".0f", ".0f", ".0f", ".0f", ".0f"), index=False)
    say(rep, f"What this table says: A holds {int(ut.iloc[0, 4])} names a leg in the in-sample years and {int(ut.iloc[1, 4])} out of sample, about "
             f"{int(2 * ut.iloc[1, 4])} positions a month; C starts a year later than A because it needs thirteen month-end closes.")

    # ---- main results
    rep.h("Results per variant and period")
    say(rep, "Sharpe ratio here: average MONTHLY return divided by its month-to-month wobble (standard deviation), times the square root of 12; above 1 "
             "is good. t-stat: the mean divided by its luck wobble (standard error); above 2 means luck alone would rarely produce it. Drawdown: the "
             "worst peak-to-trough fall of the compounded curve. Turnover: the share of the book bought and sold each month, in round trips.")
    main_rows, cost_rows, ret_rows = [], [], []
    S = {}
    for vn, v in V.items():
        d = v["daily"]
        for per, fn in periods.items():
            dd = d[fn(d.index)]
            st = mstats(dd["gross"])
            to = dd["turnover"].mean()
            nets = {cn: mstats(dd[f"net {cn}"]) for cn in COSTS}
            S[(vn, per)] = dict(st=st, to=to, be=(st["mean"] / to if to > 0 else np.nan), nets=nets)
            main_rows.append({"variant": vn, "period": per, "n months": st["n"], "gross mean %/mo": st["mean"], "sigma %/mo": st["sd"],
                              "t-stat": st["t"], "month win rate k/n": kn(st["wins"], st["n"]), "gross Sharpe": st["sharpe"]})
            cost_rows.append({"variant": vn, "period": per, "turnover RT/mo": to, "break-even % RT": S[(vn, per)]["be"],
                              f"net delivery {DELIV_RT:.3f}% %/mo": nets["delivery"]["mean"], "net gate 0.10% %/mo": nets["gate"]["mean"],
                              f"net futures {FUT_RT:.3f}% %/mo (hyp.)": nets["futures (hyp.)"]["mean"], "net delivery t-stat": nets["delivery"]["t"]})
            ret_rows.append({"variant": vn, "period": per, "gross ann % (x12)": st["ann"], "net delivery ann % (x12)": nets["delivery"]["ann"],
                             "gross Sharpe": st["sharpe"], "net delivery Sharpe": nets["delivery"]["sharpe"], "gross total %": st["total"],
                             "net delivery total %": nets["delivery"]["total"], "gross max DD %": st["mdd"], "net delivery max DD %": nets["delivery"]["mdd"]})
    main = pd.DataFrame(main_rows)
    say(rep, "Table 1. One row is one variant (A long-short reversal, B long-only losers, C 12-1 momentum, D own everything) in one period. n months: "
             "month-long holds scored (count). gross mean %/mo: average monthly return per rupee of gross book before costs (%). sigma %/mo: its "
             "month-to-month wobble (%). t-stat: mean over its luck wobble (ratio). month win rate k/n: months the book made money out of months held. "
             "gross Sharpe: annual Sharpe before costs (ratio).")
    rep.table(main, floatfmt=(None, None, ".0f", ".3f", ".3f", ".2f", None, ".2f"), index=False)
    sA, sB, sC, sD = S[("A", "OOS")], S[("B", "OOS")], S[("C", "OOS")], S[("D", "OOS")]
    say(rep, f"What this table says: out of sample the long-short reversal A makes {sA['st']['mean']:+.3f}% a month gross with t = {sA['st']['t']:.2f} "
             f"(in-sample {S[('A','IS')]['st']['mean']:+.3f}%, t {S[('A','IS')]['st']['t']:.2f}); the momentum contrast C makes {sC['st']['mean']:+.3f}% "
             f"(t {sC['st']['t']:.2f}); the long-only B makes {sB['st']['mean']:+.3f}% against {sD['st']['mean']:+.3f}% for owning everything.")

    cost_t = pd.DataFrame(cost_rows)
    say(rep, f"Table 2, costs. One row is one variant in one period. turnover RT/mo: round trips per rupee of book per month (ratio; 1.0 = the whole "
             f"book replaced). break-even % RT: gross mean divided by turnover, the cost per round trip that would eat all the profit (%). net "
             f"delivery / gate / futures %/mo: the average monthly return after each cost (%); futures is hypothetical. net delivery t-stat: t of the "
             f"delivery-cost series (ratio).")
    rep.table(cost_t, floatfmt=(None, None, ".3f", ".4f", ".3f", ".3f", ".3f", ".2f"), index=False)
    say(rep, f"What this table says: A turns over {sA['to']:.2f} of its book a month out of sample and breaks even at {sA['be']:.3f}% per round trip "
             f"against a delivery cost of {DELIV_RT:.3f}%; after delivery cost it makes {sA['nets']['delivery']['mean']:+.3f}% a month, after the 0.10% "
             f"gate {sA['nets']['gate']['mean']:+.3f}%, on hypothetical futures {sA['nets']['futures (hyp.)']['mean']:+.3f}%. B turns over "
             f"{sB['to']:.2f} a month and D {sD['to']:.3f}.")

    ret_t = pd.DataFrame(ret_rows)
    say(rep, "Table 3, annualised and compounded. One row is one variant in one period. gross / net delivery ann % (x12): the monthly mean times 12, "
             "an arithmetic annual rate (%). gross / net delivery Sharpe: annual Sharpe before and after delivery cost (ratio). gross / net delivery "
             "total %: the compounded return over the whole period (%). gross / net delivery max DD %: worst peak-to-trough fall of that curve (%).")
    rep.table(ret_t.iloc[:, :6], floatfmt=(None, None, ".1f", ".1f", ".2f", ".2f"), index=False)
    say(rep, "Table 3b, the same rows: compounded totals and drawdowns.")
    rep.table(ret_t[["variant", "period", "gross total %", "net delivery total %", "gross max DD %", "net delivery max DD %"]],
              floatfmt=(None, None, ".1f", ".1f", ".1f", ".1f"), index=False)
    say(rep, f"What this table says: out of sample A compounds to {sA['st']['total']:+.1f}% gross and {sA['nets']['delivery']['total']:+.1f}% after "
             f"delivery cost (Sharpe {sA['st']['sharpe']:.2f} / {sA['nets']['delivery']['sharpe']:.2f}); B compounds to "
             f"{sB['nets']['delivery']['total']:+.1f}% after delivery cost against {sD['nets']['delivery']['total']:+.1f}% for D, with worst falls of "
             f"{sB['nets']['delivery']['mdd']:.1f}% and {sD['nets']['delivery']['mdd']:.1f}%.")

    # ---- B vs D, gate 2
    rep.h("Gate 2: does buying last month's losers beat owning everything, after delivery cost?")
    bd_rows, BD = [], {}
    for per, fn in periods.items():
        b = V["B"]["daily"]; dd = V["D"]["daily"]
        b, dd = b[fn(b.index)], dd[fn(dd.index)]
        both = b.index.intersection(dd.index)
        diff_g = b.loc[both, "gross"] - dd.loc[both, "gross"]
        diff_n = b.loc[both, "net delivery"] - dd.loc[both, "net delivery"]
        sg, sn = mstats(diff_g), mstats(diff_n)
        BD[per] = dict(sg=sg, sn=sn)
        bd_rows.append({"period": per, "n months": sn["n"], "B gross %/mo": b.loc[both, "gross"].mean(), "D gross %/mo": dd.loc[both, "gross"].mean(),
                        "B net delivery %/mo": b.loc[both, "net delivery"].mean(), "D net delivery %/mo": dd.loc[both, "net delivery"].mean(),
                        "B - D net %/mo": sn["mean"], "t of B - D net": sn["t"], "months B beat D k/n": kn(sn["wins"], sn["n"])})
    bdt = pd.DataFrame(bd_rows)
    say(rep, "One row is one period. B gross / D gross %/mo: average monthly return of the losers-only book and of owning every eligible stock, before "
             "costs (%). B / D net delivery %/mo: the same after each book's own turnover at delivery cost (%). B - D net %/mo: the monthly difference "
             "(%). t of B - D net: that difference over its luck wobble (ratio). months B beat D k/n: months the losers book did better.")
    rep.table(bdt, floatfmt=(None, ".0f", ".3f", ".3f", ".3f", ".3f", ".3f", ".2f", None), index=False)
    g2 = BD["OOS"]["sn"]["mean"] > 0
    say(rep, f"What this table says: out of sample the losers-only book {'beats' if g2 else 'does not beat'} owning everything after delivery cost, by "
             f"{BD['OOS']['sn']['mean']:+.3f}% a month with t = {BD['OOS']['sn']['t']:.2f} (before costs {BD['OOS']['sg']['mean']:+.3f}%); in-sample the "
             f"difference was {BD['IS']['sn']['mean']:+.3f}% (t {BD['IS']['sn']['t']:.2f}). Gate 2 asks only for the sign of the out-of-sample net difference.")
    say(rep, "Worth noticing: both B and D ride the same 2022 survivor list, so their difference is the cleaner number; their levels are not.")

    # ---- Sharpe law
    rep.h("The Sharpe-law inputs for A")
    say(rep, "The Sharpe law (research/medallion-cornell.md): annual Sharpe is about (edge per bet / spread per bet) x sqrt(bets per year), IF the bets "
             "are independent. A bet here is one stock position held one month; edge is its average signed return, spread its standard deviation.")
    law_rows = []
    for per, fn in periods.items():
        b = V["A"]["bets"]
        bb = b[fn(pd.DatetimeIndex(b["exit"]))].dropna(subset=["ret"])
        kmed = V["A"]["daily"].loc[fn(V["A"]["daily"].index), "k"].median()
        bets_yr = ANN_M * 2 * kmed
        e, s_ = bb["ret"].mean(), bb["ret"].std(ddof=1)
        law_rows.append({"period": per, "bets": len(bb), "bet win rate k/n": kn((bb["ret"] > 0).sum(), len(bb)), "edge per bet %": e,
                         "spread per bet %": s_, "edge/spread": e / s_, "bets per year": bets_yr, "law Sharpe": e / s_ * np.sqrt(bets_yr),
                         "realised Sharpe": S[("A", per)]["st"]["sharpe"]})
    lt = pd.DataFrame(law_rows)
    say(rep, "One row is one period. bets: single-stock month-long positions (count). bet win rate k/n: bets that made money. edge per bet %: average "
             "signed return of one position over its month (%). spread per bet %: the standard deviation of those returns (%). edge/spread: the ratio "
             "(Medallion's is about 0.015). bets per year: 12 x 2 x median k (count). law Sharpe: what the law promises if bets were independent. "
             "realised Sharpe: what the monthly series gives.")
    rep.table(lt, floatfmt=(None, ".0f", None, ".3f", ".2f", ".4f", ".0f", ".2f", ".2f"), index=False)
    lo = lt.set_index("period").loc["OOS"]
    say(rep, f"What this table says: out of sample A wins {lo['bet win rate k/n']} of its bets with an edge of {lo['edge per bet %']:+.3f}% on a "
             f"{lo['spread per bet %']:.2f}% wobble (edge/spread {lo['edge/spread']:.4f}) at about {lo['bets per year']:.0f} bets a year; the law "
             f"promises a Sharpe of {lo['law Sharpe']:.2f}, the series delivers {lo['realised Sharpe']:.2f}. The gap is the correlation between "
             f"positions opened the same month; {lo['bets per year']:.0f} bets a year is a fraction of file 37's 8,500 and a rounding error against Medallion.")

    # ---- decile curve
    rep.h("The whole curve: mean next-month return by past-return decile")
    say(rep, "If last month's losers really beat last month's winners, the mean next-month return should fall as the decile number rises. Decile 1 is the "
             "tenth of stocks with the lowest past return, decile 10 the highest. The spread D1 - D10 is Jegadeesh's own number (long minus short per "
             "rupee of one leg, twice the A book return).")
    for sname, label, spread_name in (("A", "past-1-month return (reversal sort)", "D1 - D10"), ("C", "12-1 momentum (momentum sort)", "D10 - D1")):
        dt = pd.DataFrame({"decile (1 = lowest past return)": range(1, 11),
                           "IS mean next-month %": dec_rows[(sname, "IS")].values, "OOS mean next-month %": dec_rows[(sname, "OOS")].values})
        say(rep, f"Sort by {label}. One row is one decile. IS / OOS mean next-month %: average return over the following month of the stocks in that "
                 f"decile, equal weight, in-sample and out-of-sample (%).")
        rep.table(dt, floatfmt=(".0f", ".3f", ".3f"), index=False)
        si, so = mstats(spread_series[(sname, "IS")]), mstats(spread_series[(sname, "OOS")])
        say(rep, f"What this table says: the {spread_name} spread is {si['mean']:+.3f}% a month in-sample (t {si['t']:.2f}, n {si['n']}) and "
                 f"{so['mean']:+.3f}% out of sample (t {so['t']:.2f}, n {so['n']}); "
                 + ("the curve slopes the reversal way out of sample (decile 1 above decile 10)." if (sname == "A" and so["mean"] > 0)
                    else "the curve slopes the momentum way out of sample (decile 10 above decile 1)." if (sname == "C" and so["mean"] > 0)
                    else "out of sample the curve does not slope the way the sort predicts."))
    soA = mstats(spread_series[("A", "OOS")])
    siA = mstats(spread_series[("A", "IS")])

    # ---- by year for A
    rep.h("By year: A, the long-short reversal")
    d = V["A"]["daily"]
    yr_rows = []
    for y, g in d.groupby(d.index.year):
        st = mstats(g["gross"]); nd = mstats(g["net delivery"])
        yr_rows.append({"year": y, "period": "OOS" if y >= oos.year else "IS", "n months": st["n"], "gross mean %/mo": st["mean"],
                        "t-stat": st["t"] if st["n"] >= 2 else np.nan, "month win rate k/n": kn(st["wins"], st["n"]), "gross total %": st["total"],
                        "net delivery total %": nd["total"], "NIFTY realised vol %": rv.get(y, np.nan), "vol tercile": "HIGH" if y in hi_years else "rest"})
    yt = pd.DataFrame(yr_rows)
    say(rep, "One row is one calendar year (by exit date). n months: holds scored (count). gross mean %/mo and t-stat as before. month win rate k/n: "
             "winning months out of months. gross total % / net delivery total %: the year's compounded return before and after delivery cost (%). "
             "NIFTY realised vol %: the index's annualised day-to-day wobble that year (%). vol tercile: HIGH if in the top third of years.")
    rep.table(yt.iloc[:, :6], floatfmt=(".0f", None, ".0f", ".3f", ".2f", None), index=False)
    say(rep, "By-year table, part b: the same years as totals and against the index's volatility.")
    rep.table(yt[["year", "period", "gross total %", "net delivery total %", "NIFTY realised vol %", "vol tercile"]],
              floatfmt=(".0f", None, ".1f", ".1f", ".1f", None), index=False)
    oy = yt[yt["period"] == "OOS"]
    say(rep, f"What this table says: out of sample A is positive gross in {kn((oy['gross total %'] > 0).sum(), len(oy))} years and positive after "
             f"delivery cost in {kn((oy['net delivery total %'] > 0).sum(), len(oy))}; 2008 made {yt.set_index('year').loc[2008, 'gross total %']:+.1f}% gross "
             f"and 2020 {yt.set_index('year').loc[2020, 'gross total %']:+.1f}%.")
    say(rep, "Worth noticing: 2022 is one month, the January-2022 exit, so its t-stat is blank (a t needs two months) and it is not a year.")
    say(rep, "A CORRECTION, named as the pre-registration requires. The report first saved to results/ predated this script's last edit: "
             "there the 2022 row printed blank with 0/1 wins, against +5.975% and 1/1 now, and positive out-of-sample years read 4/8 not 5/8. "
             "The +5.975% was re-derived by hand from the two legs. The change is confined to this table: no rule, cut, cost or gate moved, "
             "and the results, decile, Sharpe-law, gate and verdict sections are unchanged.")

    # ---- volatility split
    rep.h("Volatility split: high-volatility years versus the rest")
    say(rep, f"NIFTY realised volatility per year from data/NIFTY 50_day.csv, {rv.index.min()}-{rv.index.max()} ({rv.index.max()} is six weeks). Top-tercile "
             f"cut {cut:.1f}%; HIGH years: {', '.join(str(y) for y in hi_years)}. Reversal read as payment for liquidity (Nagel 2012) predicts more profit "
             f"in wild years.")
    vol_rows = []
    for vn, v in V.items():
        d = v["daily"]
        for per, fn in periods.items():
            dd = d[fn(d.index)]
            for lab, m in (("HIGH vol years", dd.index.year.isin(hi_years)), ("rest", ~dd.index.year.isin(hi_years))):
                st = mstats(dd.loc[m, "gross"]); nd = mstats(dd.loc[m, "net delivery"])
                vol_rows.append({"variant": vn, "period": per, "years": lab, "n months": st["n"], "gross mean %/mo": st["mean"], "t-stat": st["t"],
                                 "net delivery %/mo": nd["mean"], "month win rate k/n": kn(st["wins"], st["n"])})
    vt = pd.DataFrame(vol_rows)
    say(rep, "One row is one variant, one period, one group of years. years: HIGH vol years (top tercile of NIFTY realised vol) or the rest. n months: "
             "holds scored (count). gross mean %/mo, t-stat, net delivery %/mo, month win rate k/n: as before.")
    rep.table(vt, floatfmt=(None, None, None, ".0f", ".3f", ".2f", ".3f", None), index=False)
    vb = vt[vt["variant"] == "A"].set_index(["period", "years"])
    oos_hi = sorted(set(y for y in hi_years if y >= oos.year))
    say(rep, f"What this table says: A's gross mean in HIGH-vol years versus the rest is {vb.loc[('IS', 'HIGH vol years'), 'gross mean %/mo']:+.3f} vs "
             f"{vb.loc[('IS', 'rest'), 'gross mean %/mo']:+.3f}% a month in-sample and {vb.loc[('OOS', 'HIGH vol years'), 'gross mean %/mo']:+.3f} vs "
             f"{vb.loc[('OOS', 'rest'), 'gross mean %/mo']:+.3f}% out of sample. The out-of-sample HIGH group is {', '.join(str(y) for y in oos_hi) or 'empty'}"
             f"{' alone, one year' if len(oos_hi) == 1 else ''}, so it cannot settle the question; the in-sample split can only suggest.")

    # ---- Jegadeesh comparison and verdict
    rep.h("Against Jegadeesh's 2.49%")
    say(rep, f"Jegadeesh's extreme-decile spread was about 2.49% a month gross on US stocks 1934-1987 (abstract, *unverified*); the same spread here, D1 minus "
             f"D10 on the raw past-one-month sort, is {siA['mean']:+.3f}% a month in-sample 2001-2014 and {soA['mean']:+.3f}% out of sample 2015-2022 on 181 "
             f"large Indian names, so the Indian large-cap version is a fraction of his figure "
             + ("and of the same sign." if soA["mean"] > 0 else "and out of sample not even of the same sign."))

    rep.h("Verdict against the pre-registered gate")
    g1 = (sA["st"]["mean"] > 0) and (sA["st"]["t"] > 2)
    say(rep, f"Gate 1 asked for an out-of-sample long-short gross mean above zero with t above 2: A gives {sA['st']['mean']:+.3f}% a month with "
             f"t = {sA['st']['t']:.2f}, so gate 1 {'passes' if g1 else 'fails'}.")
    say(rep, f"Gate 2 asked for the long-only losers book to beat owning all stocks equal weight after delivery cost, out of sample: B minus D is "
             f"{BD['OOS']['sn']['mean']:+.3f}% a month (t {BD['OOS']['sn']['t']:.2f}), so gate 2 {'passes' if g2 else 'fails'}.")
    verdict = "PASS" if (g1 and g2) else "FAIL"
    say(rep, f"Overall: {verdict}. " + ("Both gates hold." if verdict == "PASS" else
             "The rule needed both; " + ("only gate 2 holds." if g2 and not g1 else "only gate 1 holds." if g1 and not g2 else "neither holds.")))
    say(rep, f"For the record: A after delivery cost makes {sA['nets']['delivery']['mean']:+.3f}% a month out of sample (t {sA['nets']['delivery']['t']:.2f}), "
             f"break-even {sA['be']:.3f}% per round trip against {DELIV_RT:.3f}% payable; and a cash account cannot run A or C at all because the short leg "
             f"cannot be held overnight. C, the momentum contrast, makes {sC['st']['mean']:+.3f}% gross a month out of sample (t {sC['st']['t']:.2f}).")

    rep.h("The three things to take away")
    say(rep, f"1. Last month's losers minus last month's winners on 181 Indian large caps: {sA['st']['mean']:+.3f}% a month gross out of sample "
             f"(t {sA['st']['t']:.2f}, {kn(sA['st']['wins'], sA['st']['n'])} months up), a D1 - D10 spread of {soA['mean']:+.3f}% against Jegadeesh's 2.49%.")
    say(rep, f"2. At delivery cost ({DELIV_RT:.3f}% a round trip) on {sA['to']:.2f} turnover a month, A nets {sA['nets']['delivery']['mean']:+.3f}% a month "
             f"out of sample; break-even {sA['be']:.3f}%. The long-only losers book nets {sB['nets']['delivery']['mean']:+.3f}% against "
             f"{sD['nets']['delivery']['mean']:+.3f}% for owning everything, a difference of {BD['OOS']['sn']['mean']:+.3f}% (t {BD['OOS']['sn']['t']:.2f}).")
    say(rep, f"3. About {lo['bets per year']:.0f} bets a year with edge/spread {lo['edge/spread']:.4f} per bet: the Sharpe law promises {lo['law Sharpe']:.2f}, "
             f"the series delivers {lo['realised Sharpe']:.2f}. Monthly rebalancing is the low-turnover end of reversal, and even there the Indian edge "
             f"is {'thinner than' if soA['mean'] < 2.49 else 'comparable to'} the US paper's; the verdict is {verdict}.")

    rep.text(f"\nRuntime {time.perf_counter() - t_run:.1f} s. Deterministic: no random numbers used.")
    path = rep.save()
    if path:
        probs = check_markdown(path)
        print("markdown check:", "OK, every table has equal pipe counts" if not probs else probs)
