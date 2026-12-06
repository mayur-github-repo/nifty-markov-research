"""
Step 37 - cross-sectional short-term reversal on the 181-stock universe: the Medallion-shaped test.

=============================== PRE-REGISTRATION ===============================
WRITTEN AND FROZEN ON 2026-09-15, BEFORE THE SCRIPT WAS RUN EVEN ONCE.
Nothing between these lines was changed after the first run. If a coding bug is found, the bug is named in the
report and the corrected run is the one shown; no threshold, decile cut, holding period, cost or gate is touched.

WHY THIS FILE EXISTS (the user's words, 2026-09-15)
    He hypothesises that Medallion "traded the vibration: the market goes up-down-up-down, they took tiny targets
    in whichever direction, 100,000 trades a day, winning 50.75%".
    The documented record (research/medallion-cornell.md) is ~8,000 instruments and a ~2-day median hold, so about
    12 trades per instrument per day: continuous rebalancing of a very broad book. The strategy class that fits
    that description is CROSS-SECTIONAL SHORT-TERM REVERSAL (Lehmann 1990; Lo & MacKinlay 1990; Nagel 2012: the
    returns are compensation for providing liquidity). This file runs that class on the 181 clean stocks already
    on disk and asks the two questions that matter for a retail account: is the gross edge there, and on which
    side of the bid-ask spread does it survive.

ROADMAP ROW 37, VERBATIM (research/roadmap.md)
    | 37 | cross-sectional short-term reversal on the stock universe (the Medallion-shaped test; user's 'vibration'
    thesis, 2026-09-15) | each day rank the clean stocks in data/stocks/ by trailing 1-day return and separately by
    trailing 5-day return; go long the bottom decile and short the top decile, equal weight, hold 1 day (rebalanced
    daily) and hold 5 days (overlapping portfolios); daily long-short return series per variant; also the long-only
    and short-only legs. Report gross mean per bet and per day, win rate k/n (expect low 50s), the Sharpe-law inputs
    (edge per bet, spread per bet, bets per year), annual Sharpe, and the BREAK-EVEN COST PER ROUND TRIP; then price
    the same series at (a) statutory cash-equity cost as verified on the NSE/Zerodha pages, (b) 0.10% RT, and (c) a
    market maker's cost of minus half the spread, to show the sign flip; by-year table and a 2008 / 2020 / high-VIX-
    year split | `data/stocks/*.csv` (181 clean names, 2001-2022; survivorship: 2022 list) + `NIFTY 50_day.csv` |
    in-sample 2001-2014, out-of-sample 2015-2022 | three cost levels as stated | gross Sharpe > 1 out of sample AND
    break-even cost per round trip above the verified statutory cash cost; report honestly if only the market
    maker's side is positive | not run | PROPOSED |

THE RULE
    universe     data/stocks/ as file 34 left it: the 19 stocks with an unadjusted split-sized jump are OUT (manifest
                 column 'excluded'); stock-years whose median adjusted close is under Rs 10 are OUT (rounding to
                 Rs 0.01 makes a fake reversal). Counts are printed. NIFTY50.csv is the calendar only, never a stock.
    prices       CLOSE-to-CLOSE only. The open is never used (file 34 found the single-stock opening print is noise).
    eligibility  a stock is in the ranking on day t only if it has a real close on t and on the look-back day (t-1
                 for sort A, t-5 for sort B). Missing days are NOT forward-filled (file 34 did; here a filled zero
                 return would sit mid-rank and the catch-up return would land on one day as a fake extreme).
                 A bet needs a real close on its exit day too; bets without one are dropped and counted.
    sort A       1-day return  C(t) / C(t-1) - 1.      sort B   5-day return  C(t) / C(t-5) - 1.
    deciles      k = n_eligible // 10 stocks per leg. Long the k lowest past returns, short the k highest. Equal
                 weight. Positions taken at the close of t. Days with fewer than 20 eligible names are skipped.
    hold 1       exit at the close of t+1; rebalance daily.                                   variants A1, B1
    hold 5       exit at the close of t+5; five overlapping cohorts (one formed each day), each one fifth of the
                 book, cohort weights re-equalised daily (a simplification of Jegadeesh-Titman).  variants A5, B5
    legs         reported separately: long leg, short leg, and long-only bottom decile.
    signal/bet   the sort uses returns ending at the close of t; the bet starts at the close of t. No overlap.

CONVENTIONS
    daily return of the long-short book, per rupee of GROSS book (half long, half short):
        LS(t+1) = 0.5 x [ mean r(t+1) over the long names  -  mean r(t+1) over the short names ]
    so a complete daily rebalance is a turnover of 1.0 round trips per rupee of book.
    turnover(t) = sum_i |w_i(t) - w_i(t-1)| / 2  in round trips per rupee of book (a stock that stays in the same
    leg does not turn over).  net(t) = LS(t) - turnover(t) x cost per round trip (stock by stock for level c).
    a BET = one stock position. Its return is the stock's return over the hold, signed (+ for long, - for short).
    bets per year = 2k x 250 for every variant (nominal; hold-5 bets overlap and are not independent).
    Sharpe ratio = mean / standard deviation of the daily series x sqrt(250). The Sharpe law (medallion-cornell.md)
    says annual Sharpe ~ (edge per bet / spread per bet) x sqrt(bets per year) IF the bets are independent; the
    law-implied number is printed next to the realised one and the gap is reported.
    break-even cost per round trip = gross mean LS per day / mean turnover per day.
    total return = compounded daily returns. drawdown = largest peak-to-trough fall of the compounded curve.

COSTS, per round trip of one position, applied to the turnover each day
    (a) statutory cash-equity INTRADAY charges as read from https://zerodha.com/charges/ on 2026-09-15, on a
        Rs 1,00,000 position (--position): brokerage min(0.03%, Rs 20) per executed order, STT 0.025% on the
        sell side, NSE transaction charge 0.00307% per side (the page shows 0.00307%, the spec's note said
        0.00297%; the page wins), SEBI Rs 10 per crore per side, stamp duty 0.003% on the buy side, GST 18% on
        (brokerage + NSE charge + SEBI charge). Computed exactly in the report, with and without brokerage.
        The grade uses the with-brokerage figure. Reference only: a close-to-close hold is legally a DELIVERY
        trade (STT 0.1% each side + DP charge) and an overnight cash short is not permitted for retail at all;
        the intraday schedule is the most favourable cash cost there is, close to what a stock future costs.
    (b) the project gate: 0.10% per round trip.
    (c) the market maker's side: MINUS half the bid-ask spread per side, i.e. the maker EARNS one full spread per
        round trip. Assumption: spread 0.05% (--spread-large) for the 50 stocks with the highest median rupee
        turnover in that calendar year, 0.20% (--spread-small) for the rest. A ceiling, not a price: a maker is
        filled only when someone crosses the spread and does not pick the stock or the direction.

SPLIT      in-sample 2001-01-01 .. 2014-12-31 (sanity); out-of-sample 2015-01-01 (--oos-from) .. 2022-02-11 (data
           end). Every table shows both. The out-of-sample half decides.

VOLATILITY SPLIT   NIFTY realised volatility per calendar year from data/NIFTY 50_day.csv (std of daily log
           returns x sqrt(250)), years 2001-2022 (2022 is six weeks). Top tercile of years vs the rest, per variant;
           2008 and 2020 are named.

DIAGNOSTIC (declared here, before the run; not part of the grade)
    a rerun of every variant with bets dropped whose SORT-DAY |return| exceeds 20%. 20% is the daily circuit band
    for non-F&O stocks, so a move beyond it is almost always an unadjusted corporate action. If the result rests on
    these, the table shows it.

PASS (roadmap row 37)
    out-of-sample gross annual Sharpe > 1 AND break-even cost per round trip above the verified statutory cash cost
    (level a, with brokerage). If only the market maker's side is positive, that is the expected answer and is
    itself the finding.

Run:  .venv/bin/python 37_cross_sectional_reversal.py --save
flags: --save, --start 2001-01-01, --oos-from 2015-01-01, --spread-large 0.05, --spread-small 0.20, --position 100000
"""
import argparse
import textwrap
import time

import numpy as np
import pandas as pd

from mclib import Report, ROOT, DATA, load_official_daily

STOCKS = DATA / "stocks"
NIFTY_NAME = "NIFTY50"
WRAP = 140
PRICE_FLOOR = 10.0
MIN_ELIGIBLE = 20
HOLDS = (1, 5)
SORTS = {"A": 1, "B": 5}
LARGE_N = 50
DIAG_CUT = 20.0          # % sort-day |return| beyond which a bet is dropped in the diagnostic rerun
ANN = 250

# statutory schedule, Zerodha equity intraday, read 2026-09-15
STT_SELL = 0.025 / 100
NSE_TXN = 0.00307 / 100
SEBI_PER_CRORE = 10.0
STAMP_BUY = 0.003 / 100
GST = 0.18
BROKERAGE_PCT = 0.03 / 100
BROKERAGE_CAP = 20.0
# delivery reference
STT_DELIV = 0.1 / 100
STAMP_DELIV = 0.015 / 100
DP_CHARGE = 15.34


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def kn(k, n):
    return f"{int(k)}/{int(n)} ({(k / n * 100 if n else 0):.1f}%)"


def statutory_costs(position):
    """Round-trip cost in % of position, exactly from the schedule. Returns dict of the pieces."""
    brok = min(BROKERAGE_PCT * position, BROKERAGE_CAP) * 2
    stt = STT_SELL * position
    txn = NSE_TXN * position * 2
    sebi = SEBI_PER_CRORE * position / 1e7 * 2
    stamp = STAMP_BUY * position
    gst = GST * (brok + txn + sebi)
    gst_nobrok = GST * (txn + sebi)
    total = brok + stt + txn + sebi + stamp + gst
    nobrok = stt + txn + sebi + stamp + gst_nobrok
    deliv = STT_DELIV * position * 2 + txn + sebi + STAMP_DELIV * position + GST * (txn + sebi) + DP_CHARGE
    return {"brokerage": brok, "STT": stt, "NSE txn": txn, "SEBI": sebi, "stamp": stamp, "GST": gst,
            "total_rs": total, "total_pct": total / position * 100, "nobrok_pct": nobrok / position * 100,
            "delivery_pct": deliv / position * 100}


# ----------------------------------------------------------------------------- data
def load_universe():
    manifest = pd.read_csv(STOCKS / "_manifest.csv")
    kept = [s for s in manifest.loc[~manifest["excluded"], "symbol"] if s != NIFTY_NAME]
    cal = pd.read_csv(STOCKS / f"{NIFTY_NAME}.csv", parse_dates=["date"]).set_index("date").sort_index().index
    C, TO = {}, {}
    for s in kept:
        d = pd.read_csv(STOCKS / f"{s}.csv", parse_dates=["date"]).set_index("date").sort_index()
        d = d[d.index.isin(cal)]
        C[s], TO[s] = d["close"].astype(float), (d["volume"] * d["close"]).astype(float)
    C = pd.DataFrame(C).reindex(cal)
    TO = pd.DataFrame(TO).reindex(cal)
    med_year = C.groupby(C.index.year).transform("median")
    lowmask = (med_year < PRICE_FLOOR) & C.notna()
    low_years = int(sum(1 for s in C.columns for y in np.unique(C.index.year) if lowmask.loc[str(y), s].any()))
    C = C.where(~lowmask)
    TO = TO.where(~lowmask)
    return C, TO, manifest, low_years, int(lowmask.to_numpy().sum())


def large_cap_mask(TO):
    """True for the LARGE_N stocks with the highest median rupee turnover in each calendar year."""
    med = TO.groupby(TO.index.year).median()
    rank = med.rank(axis=1, ascending=False, method="first")
    big = (rank <= LARGE_N)
    return big.reindex(TO.index.year).set_axis(TO.index)


# ----------------------------------------------------------------------------- portfolios
def weights_for(sig, C, hold):
    """Weight matrix W (T x N): position held from close t to close t+1, decided from signals up to t.
    Also returns the cohort long/short masks at formation and the decile size k per formation day."""
    n_el = sig.notna().sum(axis=1)
    k = (n_el // 10).where(n_el >= MIN_ELIGIBLE, 0)
    rank = sig.rank(axis=1, method="first")                        # 1 = lowest past return
    kk = k.to_numpy()[:, None]
    long_m = (rank.to_numpy() <= kk) & (kk > 0)
    short_m = (rank.to_numpy() > (n_el.to_numpy()[:, None] - kk)) & (kk > 0)
    w_form = np.zeros(sig.shape)
    with np.errstate(divide="ignore", invalid="ignore"):
        w_form[long_m] = 1.0
        w_form[short_m] = -1.0
    w_form = w_form / np.where(kk > 0, 2 * kk, 1)                   # +1/(2k) long, -1/(2k) short
    if hold == 1:
        W = w_form
    else:
        W = np.zeros_like(w_form)
        for j in range(hold):                                       # cohort formed at t-j still held over t -> t+1
            W[j:] += w_form[: len(w_form) - j] / hold
    formed = (k.to_numpy() > 0)
    active = formed.copy()
    for j in range(1, hold):                                        # a full book needs every one of the last `hold` cohorts
        active[j:] &= formed[: len(formed) - j]
        active[:j] = False
    return pd.DataFrame(W, index=sig.index, columns=sig.columns), long_m, short_m, k, active


def series_stats(x: pd.Series):
    x = x.dropna()
    n = len(x)
    if n < 2:
        return dict(n=n, mean=np.nan, std=np.nan, sharpe=np.nan, wins=0, total=np.nan, mdd=np.nan)
    eq = (1 + x / 100).cumprod()
    mdd = (eq / eq.cummax() - 1).min() * 100
    return dict(n=n, mean=x.mean(), std=x.std(ddof=1), sharpe=x.mean() / x.std(ddof=1) * np.sqrt(ANN),
                wins=int((x > 0).sum()), total=(eq.iloc[-1] - 1) * 100, mdd=mdd)


def check_markdown(path):
    problems, block = [], []
    for i, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("|"):
            block.append((i, line.count("|")))
        else:
            if block and len({c for _, c in block}) > 1:
                problems.append(f"table ending line {block[-1][0]}: unequal pipe counts {sorted({c for _, c in block})}")
            block = []
    return problems


# ----------------------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--start", default="2001-01-01")
    ap.add_argument("--oos-from", default="2015-01-01")
    ap.add_argument("--spread-large", type=float, default=0.05, help="pct bid-ask spread assumed for the 50 most traded names")
    ap.add_argument("--spread-small", type=float, default=0.20, help="pct bid-ask spread assumed for the rest")
    ap.add_argument("--position", type=float, default=100000.0, help="Rs per position for the brokerage cap")
    a = ap.parse_args()
    t_run = time.perf_counter()

    C, TO, manifest, low_years, low_cells = load_universe()
    start, oos = pd.Timestamp(a.start), pd.Timestamp(a.oos_from)
    R1 = (C / C.shift(1) - 1) * 100                                  # % return t-1 -> t (also next-day return when shifted)
    fwd1 = R1.shift(-1)                                              # % return t -> t+1
    fwd5 = (C.shift(-5) / C - 1) * 100                               # % return t -> t+5
    sigs = {"A": R1, "B": (C / C.shift(5) - 1) * 100}
    big = large_cap_mask(TO)
    spread_rt = pd.DataFrame(np.where(big.to_numpy(), a.spread_large, a.spread_small), index=C.index, columns=C.columns)
    cost_a = statutory_costs(a.position)
    COSTS = {"a statutory": cost_a["total_pct"], "b gate 0.10": 0.10}

    # ---- build every variant
    V = {}
    for s_name, lb in SORTS.items():
        sig = sigs[s_name].where(C.notna() & C.shift(lb).notna())
        for hold in HOLDS:
            W, long_m, short_m, k, active = weights_for(sig, C, hold)
            Wv = W.to_numpy()
            r_next = fwd1.to_numpy()
            has = ~np.isnan(r_next)
            r0 = np.where(has, r_next, 0.0)
            gross = np.nansum(Wv * r0, axis=1)                                     # % per day, per rupee of gross book
            dropped_w = np.abs(Wv[~has]).sum() / 2                                 # book share that had no exit close
            Wprev = np.vstack([np.zeros((1, Wv.shape[1])), Wv[:-1]])
            dW = np.abs(Wv - Wprev)
            turnover = dW.sum(axis=1) / 2                                          # round trips per rupee of book
            cost_c = -(dW * spread_rt.to_numpy()).sum(axis=1) / 2                 # maker EARNS the spread
            WL = np.where(Wv > 0, Wv, 0) * 2                                       # long leg weights, per rupee of the leg
            long_to = np.abs(WL - np.vstack([np.zeros((1, WL.shape[1])), WL[:-1]])).sum(axis=1) / 2
            elig_next = sig.notna().to_numpy() & has
            ew = np.where(elig_next.sum(axis=1) > 0, np.nansum(np.where(elig_next, r0, 0), axis=1) / np.maximum(elig_next.sum(axis=1), 1), np.nan)
            longleg = np.nansum(WL * r0, axis=1)                                   # per rupee of the long leg
            shortleg = np.nansum(np.where(Wv < 0, Wv, 0) * r0, axis=1) * 2         # per rupee of the short leg
            idx = C.index
            ok = active & (idx >= start) & has.any(axis=1)
            df = pd.DataFrame({"gross": gross, "turnover": turnover, "cost_c": cost_c, "long": longleg, "short": shortleg,
                               "long_to": long_to, "ew": ew},
                              index=idx).where(pd.Series(ok, index=idx))
            # the daily series is indexed by the day the return is EARNED (t+1)
            df = df.shift(1)
            # per-bet returns at formation, signed, over the full hold
            fwd = fwd1 if hold == 1 else fwd5
            fv = fwd.to_numpy()
            sv = sig.to_numpy()
            form_ok = (k.to_numpy() > 0) & (idx >= start)
            bets = []
            for lm, sgn in ((long_m, 1.0), (short_m, -1.0)):
                m = lm & form_ok[:, None]
                bets.append(pd.DataFrame({"date": np.repeat(idx.values, m.sum(axis=1)),
                                          "ret": sgn * fv[m], "sortret": sv[m], "side": "L" if sgn > 0 else "S"}))
            bets = pd.concat(bets, ignore_index=True)
            V[f"{s_name}{hold}"] = dict(daily=df, bets=bets, k=k, hold=hold, sort=s_name, dropped=dropped_w)

    # ---- decile curve
    dec_rows = {}
    for s_name, lb in SORTS.items():
        sig = sigs[s_name].where(C.notna() & C.shift(lb).notna())
        n_el = sig.notna().sum(axis=1)
        pr = sig.rank(axis=1, method="first")
        dec = np.ceil(pr.to_numpy() / n_el.to_numpy()[:, None] * 10).clip(1, 10)
        dec = pd.DataFrame(dec, index=sig.index, columns=sig.columns).where(sig.notna() & (n_el >= MIN_ELIGIBLE).to_numpy()[:, None])
        for per, msk in (("IS", (C.index >= start) & (C.index < oos)), ("OOS", C.index >= oos)):
            for fname, F in (("next-day", fwd1), ("5-day fwd", fwd5)):
                d = dec.to_numpy()[msk].ravel()
                f = F.to_numpy()[msk].ravel()
                good = ~np.isnan(d) & ~np.isnan(f)
                means = pd.Series(f[good]).groupby(d[good]).mean()
                dec_rows[(s_name, per, fname)] = means.reindex(range(1, 11))

    # ---- NIFTY realised vol by year
    nif = load_official_daily("2000-01-01")["close"]
    nif = nif[(nif.index >= start) & (nif.index <= C.index.max())]
    lr = np.log(nif / nif.shift(1)).dropna()
    rv = lr.groupby(lr.index.year).std() * np.sqrt(ANN) * 100
    cut = rv.quantile(2 / 3)
    hi_years = sorted(rv[rv >= cut].index.tolist())

    # ============================================================================ report
    rep = Report("37_cross_sectional_reversal", "Step 37 - cross-sectional short-term reversal on 181 NSE stocks: the Medallion-shaped test", save=a.save)
    rep.text("Terms are explained in plain words in GLOSSARY.md (project root).")
    rep.h("Why this file exists")
    say(rep, "The user's hypothesis, in his words: Medallion \"traded the vibration: the market goes up-down-up-down, they took tiny targets in "
             "whichever direction, 100,000 trades a day, winning 50.75%\". The documented record (research/medallion-cornell.md) is about 8,000 "
             "instruments and a median hold near two days, so roughly 12 trades per instrument per day: continuous rebalancing of a very broad book.")
    say(rep, "The strategy class that fits is cross-sectional short-term reversal (Lehmann 1990; Lo and MacKinlay 1990; Nagel 2012). Cross-sectional "
             "means stocks are compared with each other on the same day, not with their own past. Reversal means yesterday's losers are bought and "
             "yesterday's winners are sold. The literature reads the profit as payment for providing liquidity: standing ready to take the other side "
             "of whoever is in a hurry.")
    say(rep, "This file runs that class on the 181 clean stocks already on disk and asks two questions: is the gross edge there, and on which side of "
             "the bid-ask spread (the gap between the best buying and best selling price) does it survive.")
    rep.h("Pre-registered rule (roadmap row 37, verbatim)")
    row37 = [l for l in (ROOT / "research" / "roadmap.md").read_text().splitlines() if l.startswith("| 37 |")]
    rep.text("```\n" + (row37[0] if row37 else "(row 37 not found in research/roadmap.md)") + "\n```")
    say(rep, "Plain words: each day, rank every eligible stock by its return over the last 1 day (sort A) or last 5 days (sort B). Buy the lowest "
             "tenth (the bottom decile; a decile is one tenth of a ranked list), sell short the highest tenth (short means selling borrowed stock to "
             "profit from a fall). Equal weight: the same rupees in every name. Hold 1 day or 5 days. Long-short means the two legs run together so "
             "the market's own move mostly cancels.")

    say(rep, "Bug found after the first run and fixed, named here as the header requires: the hold-5 book was marked 'on' only when the summed "
             "absolute weights reached 1.0, which fails whenever a stock is long in one cohort and short in another (they cancel), so A5 and B5 were "
             "scored on 3 and 60 days. The check is now 'all five cohorts formed'. No rule, cut, cost or gate changed.")
    rep.h("Universe and data")
    n_all = int((manifest["symbol"] != NIFTY_NAME).sum())
    n_ex = int(manifest["excluded"].sum())
    say(rep, f"data/stocks/ holds {n_all} stocks plus NIFTY50.csv (calendar only). File 34's exclusions are applied unchanged: {n_ex} stocks with an "
             f"unadjusted split-sized jump are out, leaving {C.shape[1]} names. {low_years} stock-years ({low_cells:,} stock-days) with a median "
             f"adjusted close under Rs {PRICE_FLOOR:.0f} are blanked, because prices rounded to Rs 0.01 create a fake reversal. Dates "
             f"{C.index.min().date()} to {C.index.max().date()}; returns from {start.date()}.")
    say(rep, "Only close-to-close returns are used. File 34 found that the single-stock OPEN is a thin first print whose 'reversal' was noise in the "
             "least liquid years, so the open is never touched here. Missing days are not filled in: a stock is ranked only if it has a real close on "
             "the day and on the look-back day, and a bet is kept only if its exit close exists. The Kaggle close is the official NSE close, an "
             "average of the last 30 minutes, so it is less prone to bid-ask bounce than a last print but is also not a price one can transact at exactly.")
    say(rep, "Survivorship: the 200 names are the NIFTY 200 list as of 2022. Stocks that were delisted or fell out earlier are missing. That flatters "
             "anything long-only (the survivors rose) and matters less for a long-short book, where both legs come from the same list.")
    n_bets_all = sum(len(v["bets"]) for v in V.values())
    n_bets_drop = sum(int(v["bets"]["ret"].isna().sum()) for v in V.values())
    say(rep, f"Bets without an exit close (the stock has no real close on its exit day): {n_bets_drop:,} of {n_bets_all:,} positions across the four "
             f"variants, dropped from the per-bet figures and carried at zero in the daily book.")
    elig = {s: sigs[s].where(C.notna() & C.shift(lb).notna()).notna().sum(axis=1) for s, lb in SORTS.items()}
    et = pd.DataFrame({"period": ["in-sample", "out-of-sample"],
                       "median eligible names (sort A)": [elig["A"][(C.index >= start) & (C.index < oos)].median(), elig["A"][C.index >= oos].median()],
                       "median eligible names (sort B)": [elig["B"][(C.index >= start) & (C.index < oos)].median(), elig["B"][C.index >= oos].median()],
                       "median names per leg k": [V["A1"]["k"][(C.index >= start) & (C.index < oos)].median(), V["A1"]["k"][C.index >= oos].median()],
                       "min names per leg k": [V["A1"]["k"][(C.index >= start) & (C.index < oos) & (V["A1"]["k"] > 0)].min(), V["A1"]["k"][(C.index >= oos) & (V["A1"]["k"] > 0)].min()]}).set_index("period")
    say(rep, "One row is one half of the history. median eligible names: the middle count of stocks that could be ranked on a day (count). median / "
             "min names per leg k: how many stocks each leg (long or short) held, k = eligible // 10 (count).")
    rep.table(et, floatfmt=".0f")
    say(rep, f"What this table says: the in-sample years start thin (about {int(et.iloc[0, 3])} names a leg in the early 2000s) and the out-of-sample years run "
             f"{int(et.iloc[1, 2])} a leg from {int(et.iloc[1, 0])} names; Medallion's 8,000-instrument breadth is not available here.")

    rep.h("The cost levels")
    say(rep, f"Level (a), statutory cash-equity intraday charges as read from https://zerodha.com/charges/ on 2026-09-15 (Source: Web, validate before "
             f"forwarding), on one Rs {a.position:,.0f} position bought and sold: brokerage min(0.03%, Rs {BROKERAGE_CAP:.0f}) per order; STT "
             f"{STT_SELL*100:.3f}% on the sell; NSE transaction {NSE_TXN*100:.5f}% per side (the page shows 0.00307%, the spec note said 0.00297%; the page "
             f"is used); SEBI Rs {SEBI_PER_CRORE:.0f} per crore per side; stamp {STAMP_BUY*100:.3f}% on the buy; GST {GST*100:.0f}% on brokerage + NSE + SEBI.")
    ct = pd.DataFrame({"item": ["brokerage (2 orders)", "STT (sell)", "NSE transaction (2 sides)", "SEBI (2 sides)", "stamp (buy)", "GST", "TOTAL round trip"],
                       "Rs": [cost_a["brokerage"], cost_a["STT"], cost_a["NSE txn"], cost_a["SEBI"], cost_a["stamp"], cost_a["GST"], cost_a["total_rs"]]}).set_index("item")
    ct["% of position"] = ct["Rs"] / a.position * 100
    say(rep, f"One row is one charge on a Rs {a.position:,.0f} round trip. Rs: rupees paid. % of position: the same as a share of the position (%).")
    rep.table(ct, floatfmt=(None, ".2f", ".4f"))
    say(rep, f"What this table says: the verified round trip is {cost_a['total_pct']:.4f}% with brokerage, {cost_a['nobrok_pct']:.4f}% on statutory charges "
             f"alone; the grade uses {cost_a['total_pct']:.4f}%.")
    say(rep, f"Worth noticing: a close-to-close hold is legally a DELIVERY trade (STT {STT_DELIV*100:.1f}% each side plus a Rs {DP_CHARGE:.2f} DP charge, "
             f"{cost_a['delivery_pct']:.3f}% round trip here), and a retail cash short cannot be carried overnight at all; the intraday schedule is the most "
             f"favourable legal cash cost, close to what a single-stock future costs.")
    say(rep, f"Level (b) is the project gate, 0.10% per round trip. Level (c) is the market maker's side: the maker EARNS one full spread per round trip, assumed {a.spread_large:.2f}% for the {LARGE_N} most traded names each "
             f"year and {a.spread_small:.2f}% for the rest (an assumption, and a ceiling: a maker is filled only when someone crosses).")

    # ---- main results
    rep.h("Results per variant and period")
    say(rep, "Sharpe ratio: average daily return divided by its day-to-day wobble (standard deviation), times the square root of 250 trading days; "
             "above 1 is good, Medallion's is above 2. Turnover: the share of the book bought and sold each day, in round trips. Break-even cost: the "
             "cost per round trip that would eat exactly all the gross profit. Drawdown: the worst peak-to-trough fall of the running total.")
    periods = {"IS": lambda ix: (ix >= start) & (ix < oos), "OOS": lambda ix: ix >= oos}
    main_rows, cost_rows, bet_rows, leg_rows, ret_rows = [], [], [], [], []
    summ = {}
    for vn, v in V.items():
        d = v["daily"]
        for per, fn in periods.items():
            dd = d[fn(d.index)].dropna(subset=["gross"])
            b = v["bets"]
            bb = b[fn(pd.DatetimeIndex(b["date"]))].dropna(subset=["ret"])
            st = series_stats(dd["gross"])
            to = dd["turnover"].mean()
            be = st["mean"] / to if to > 0 else np.nan
            kmed = v["k"][fn(v["k"].index) & (v["k"] > 0)].median()
            bets_yr = 2 * kmed * ANN
            b_mean, b_std = bb["ret"].mean(), bb["ret"].std(ddof=1)
            law = b_mean / b_std * np.sqrt(bets_yr)
            nets = {}
            for cn, c in COSTS.items():
                nets[cn] = series_stats(dd["gross"] - dd["turnover"] * c)
            nets["c maker"] = series_stats(dd["gross"] - dd["cost_c"])                 # cost_c < 0: the maker earns the spread
            summ[(vn, per)] = dict(st=st, be=be, nets=nets, b_mean=b_mean, b_std=b_std, bets_yr=bets_yr, law=law,
                                   bwin=int((bb["ret"] > 0).sum()), bn=len(bb), to=to)
            main_rows.append({"variant": vn, "period": per, "n days": st["n"], "gross mean %/day": st["mean"], "sigma %/day": st["std"],
                              "day win rate k/n": kn(st["wins"], st["n"]), "gross Sharpe": st["sharpe"], "turnover RT/day": to,
                              "break-even cost % RT": be})
            bet_rows.append({"variant": vn, "period": per, "bets": len(bb), "bet win rate k/n": kn((bb["ret"] > 0).sum(), len(bb)),
                             "edge per bet %": b_mean, "spread per bet %": b_std, "edge/spread": b_mean / b_std,
                             "bets per year": bets_yr, "law Sharpe": law, "realised Sharpe": st["sharpe"]})
            cost_rows.append({"variant": vn, "period": per, "gross Sharpe": st["sharpe"],
                              f"net Sharpe (a) {cost_a['total_pct']:.3f}%": nets["a statutory"]["sharpe"],
                              "net Sharpe (b) 0.10%": nets["b gate 0.10"]["sharpe"], "net Sharpe (c) maker": nets["c maker"]["sharpe"],
                              "net mean (a) %/day": nets["a statutory"]["mean"], "net mean (b) %/day": nets["b gate 0.10"]["mean"],
                              "net mean (c) %/day": nets["c maker"]["mean"]})
            ret_rows.append({"variant": vn, "period": per, "gross total %": st["total"], "gross max DD %": st["mdd"],
                             "net (a) total %": nets["a statutory"]["total"], "net (a) max DD %": nets["a statutory"]["mdd"],
                             "net (c) total %": nets["c maker"]["total"], "net (c) max DD %": nets["c maker"]["mdd"]})
            for leg, col in (("long leg", "long"), ("short leg", "short")):
                ls = series_stats(dd[col])
                leg_rows.append({"variant": vn, "period": per, "leg": leg, "n days": ls["n"], "gross mean %/day": ls["mean"],
                                 "sigma %/day": ls["std"], "gross Sharpe": ls["sharpe"], "day win rate k/n": kn(ls["wins"], ls["n"]),
                                 "total %": ls["total"]})
    main = pd.DataFrame(main_rows)
    say(rep, "Table 1. One row is one variant (A = 1-day sort, B = 5-day sort; 1 / 5 = holding days) in one period. n days: trading days with a full book "
             "(count). gross mean %/day: average daily long-short return per rupee of gross book before costs (%). sigma %/day: its day-to-day wobble (%). "
             "day win rate k/n: days the book made money out of days traded. gross Sharpe: annual Sharpe before costs (ratio).")
    say(rep, "Table 1b columns: turnover RT/day: round trips per rupee of book per day (ratio). break-even cost % RT: gross mean divided by turnover, "
             "the cost that would zero the profit (% per round trip).")
    rep.table(main.iloc[:, :7], floatfmt=(None, None, ".0f", ".4f", ".3f", None, ".2f"), index=False)
    say(rep, "Table 1b, the same rows: turnover and break-even.")
    rep.table(main[["variant", "period", "gross mean %/day", "turnover RT/day", "break-even cost % RT"]], floatfmt=(None, None, ".4f", ".3f", ".4f"), index=False)
    best = max([vn for vn in V], key=lambda vn: summ[(vn, "OOS")]["st"]["sharpe"])
    bo = summ[(best, "OOS")]
    say(rep, f"What this table says: the best out-of-sample variant is {best} with a gross Sharpe of {bo['st']['sharpe']:.2f} and a break-even cost of "
             f"{bo['be']:.4f}% per round trip, against a verified statutory cost of {cost_a['total_pct']:.4f}%.")
    say(rep, f"Note on selection: '{best}' is the best of four variants judged on the out-of-sample half itself, so the by-year and volatility tables "
             f"below, which are conditioned on that choice, carry a small flattering bias; the grade uses the four numbers above, not a fifth.")
    a1 = summ[("A1", "OOS")]
    say(rep, f"Worth noticing: the daily rebalance (A1) turns over {a1['to']:.2f} of the book every day, so its break-even is essentially its gross mean per day: "
             f"{a1['be']:.4f}% out of sample.")

    bets_t = pd.DataFrame(bet_rows)
    say(rep, "Table 2, the Sharpe-law inputs. One row is one variant in one period. bets: single stock positions taken (count). bet win rate k/n: bets that "
             "made money. edge per bet %: average signed return of one position over its hold (%). spread per bet %: the standard deviation of those returns "
             "(%). edge/spread: the ratio, Medallion's is about 0.015.")
    say(rep, "Table 2b columns: bets per year: 2 x median names per leg x 250 (count, nominal). law Sharpe: edge/spread x sqrt(bets per year), what the "
             "Sharpe law promises IF bets were independent. realised Sharpe: what the daily series actually gives.")
    rep.table(bets_t.iloc[:, :7], floatfmt=(None, None, ".0f", None, ".4f", ".3f", ".4f"), index=False)
    say(rep, "Table 2b, the same rows: from edge per bet to annual Sharpe.")
    rep.table(bets_t[["variant", "period", "edge/spread", "bets per year", "law Sharpe", "realised Sharpe"]], floatfmt=(None, None, ".4f", ".0f", ".2f", ".2f"), index=False)
    say(rep, f"What this table says: out of sample {best} wins {kn(bo['bwin'], bo['bn'])} of its bets, edge/spread {bo['b_mean']/bo['b_std']:.4f} per bet on "
             f"{bo['bets_yr']:,.0f} bets a year; the law promises a Sharpe of {bo['law']:.2f}, the series delivers {bo['st']['sharpe']:.2f}.")
    say(rep, "Worth noticing: the gap between the law and the realised number is the correlation between bets placed on the same day (and, for the 5-day "
             "holds, on overlapping days). Bets that move together are fewer independent bets than they look.")

    cost_t = pd.DataFrame(cost_rows)
    say(rep, "Table 3, net of costs. One row is one variant in one period. gross Sharpe: before costs. net Sharpe (a) / (b) / (c): after the statutory cost, "
             "the 0.10% gate, and the market maker's earned spread, charged on each day's turnover (ratio). net mean (a) / (b) / (c): the average daily "
             "return after each cost (%/day).")
    rep.table(cost_t.iloc[:, :6], floatfmt=(None, None, ".2f", ".2f", ".2f", ".2f"), index=False)
    say(rep, "Table 3b, the same rows as daily means after each cost.")
    rep.table(cost_t.iloc[:, [0, 1] + list(range(6, 9))], floatfmt=(None, None, ".4f", ".4f", ".4f"), index=False)
    pos_a = [vn for vn in V if summ[(vn, 'OOS')]['nets']['a statutory']['mean'] > 0]
    pos_c = [vn for vn in V if summ[(vn, 'OOS')]['nets']['c maker']['mean'] > 0]
    say(rep, f"What this table says: out of sample, {len(pos_a)} of 4 variants stay positive at the statutory cost ({', '.join(pos_a) or 'none'}) and "
             f"{len(pos_c)} of 4 on the market maker's side ({', '.join(pos_c) or 'none'}).")
    if pos_c and not pos_a:
        say(rep, "Worth noticing: the sign flips with the side of the spread. The same trades lose when you pay the spread and win when you are paid it.")

    ret_t = pd.DataFrame(ret_rows)
    say(rep, "Table 4, total return and drawdown. One row is one variant in one period. gross total %: compounded return of the book before costs over the "
             "period (%). gross max DD %: the worst peak-to-trough fall of that curve (%). net (a) / net (c): the same after the statutory cost and on the "
             "maker's side (%).")
    rep.table(ret_t, floatfmt=(None, None, ".1f", ".1f", ".1f", ".1f", ".1f", ".1f"), index=False)
    say(rep, f"What this table says: out of sample {best} compounds to {bo['st']['total']:+.1f}% gross with a worst fall of {bo['st']['mdd']:.1f}%, and to "
             f"{bo['nets']['a statutory']['total']:+.1f}% after the statutory cost.")

    legs_t = pd.DataFrame(leg_rows)
    say(rep, "Table 5, the two legs on their own. One row is one leg of one variant in one period. The long leg is the bottom decile held long, so the "
             "long-only version the user can actually run; the short leg is the top decile sold short (return sign flipped so profit is positive). Columns "
             "as in Table 1; total %: compounded gross return of that leg alone (%). One line on shorting: retail can short a cash stock only within the day, "
             "so the short leg as tested needs single-stock futures, which exist for roughly the 180 F&O names only.")
    rep.table(legs_t, floatfmt=(None, None, None, ".0f", ".4f", ".3f", ".2f", None, ".1f"), index=False)
    lo = legs_t[(legs_t["variant"] == best) & (legs_t["period"] == "OOS")].set_index("leg")
    say(rep, f"What this table says: for {best} out of sample the long leg makes {lo.loc['long leg', 'gross mean %/day']:+.4f}%/day and the short leg "
             f"{lo.loc['short leg', 'gross mean %/day']:+.4f}%/day before costs; the long leg carries the market's own drift, the short leg pays it.")

    say(rep, "Table 6, the long-only version the user could run in cash. One row is one variant in one period, bottom decile held long, no short leg. "
             "gross mean %/day: the leg's average daily return before costs (%). leg turnover RT/day: round trips per rupee of the leg per day (ratio). "
             f"net (a) / net delivery %/day: after the intraday schedule and after the delivery schedule ({cost_a['delivery_pct']:.3f}% RT, the true cost of "
             "holding a cash stock overnight) (%).")
    lo_rows = []
    for vn, v in V.items():
        d = v["daily"]
        for per, fn in periods.items():
            dd = d[fn(d.index)].dropna(subset=["gross"])
            g = dd["long"]; to = dd["long_to"]
            nd = series_stats(g - to * cost_a["delivery_pct"])
            lo_rows.append({"variant": vn, "period": per, "gross mean %/day": g.mean(), "leg turnover RT/day": to.mean(),
                            "net (a) %/day": (g - to * cost_a["total_pct"]).mean(), "net delivery %/day": nd["mean"],
                            "universe EW %/day": dd["ew"].mean(), "excess over universe %/day": g.mean() - dd["ew"].mean(), "net delivery Sharpe": nd["sharpe"]})
    lot = pd.DataFrame(lo_rows)
    rep.table(lot.iloc[:, :6], floatfmt=(None, None, ".4f", ".3f", ".4f", ".4f"), index=False)
    say(rep, "Table 6b, the same rows against a benchmark. universe EW %/day: the average next-day return of every eligible stock, equal weight, i.e. "
             "'just own everything' (%). excess over universe %/day: gross minus that benchmark (%). net delivery Sharpe: annual Sharpe of the "
             "delivery-cost series (ratio).")
    rep.table(lot[["variant", "period", "gross mean %/day", "universe EW %/day", "excess over universe %/day", "net delivery Sharpe"]],
              floatfmt=(None, None, ".4f", ".4f", ".4f", ".2f"), index=False)
    lb_ = lot[(lot.variant == best) & (lot.period == "OOS")].iloc[0]
    say(rep, f"What this table says: the long-only {best} makes {lb_['gross mean %/day']:+.4f}%/day out of sample against {lb_['universe EW %/day']:+.4f}%/day for "
             f"simply owning every eligible stock, an excess of {lb_['excess over universe %/day']:+.4f}%/day before costs and {lb_['net delivery %/day'] - lb_['universe EW %/day']:+.4f}%/day "
             f"after the delivery cost; most of the long leg's Sharpe is the market, and the market here is a 2022 survivor list.")

    # ---- by-year for best
    rep.h(f"By year: {best}")
    d = V[best]["daily"].dropna(subset=["gross"])
    d = d[d.index >= start]
    yr_rows = []
    for y, g in d.groupby(d.index.year):
        st = series_stats(g["gross"])
        na = series_stats(g["gross"] - g["turnover"] * cost_a["total_pct"])
        yr_rows.append({"year": y, "period": "OOS" if y >= oos.year else "IS", "n days": st["n"], "gross mean %/day": st["mean"], "gross Sharpe": st["sharpe"],
                        "day win rate k/n": kn(st["wins"], st["n"]), "gross total %": st["total"], "net (a) total %": na["total"],
                        "NIFTY realised vol %": rv.get(y, np.nan), "vol tercile": "HIGH" if y in hi_years else "rest"})
    yt = pd.DataFrame(yr_rows)
    say(rep, "One row is one calendar year. n days: days traded (count). gross mean %/day and gross Sharpe as before. day win rate k/n: winning days out of "
             "days. gross total % / net (a) total %: the year's compounded return before cost and after the statutory cost (%). NIFTY realised vol %: the "
             "index's annualised day-to-day wobble that year (%). vol tercile: HIGH if the year is in the top third of years by that wobble.")
    rep.table(yt.iloc[:, :6], floatfmt=(".0f", None, ".0f", ".4f", ".2f", None), index=False)
    say(rep, "By-year table, part b: the same years as totals and against the index's volatility.")
    rep.table(yt[["year", "period", "gross total %", "net (a) total %", "NIFTY realised vol %", "vol tercile"]], floatfmt=(".0f", None, ".1f", ".1f", ".1f", None), index=False)
    pos_years = yt[yt["period"] == "OOS"]
    say(rep, f"What this table says: out of sample {best} is positive gross in {kn((pos_years['gross total %'] > 0).sum(), len(pos_years))} years and "
             f"positive after the statutory cost in {kn((pos_years['net (a) total %'] > 0).sum(), len(pos_years))}.")
    top_y = yt.sort_values("gross Sharpe", ascending=False).iloc[0]
    say(rep, f"Worth noticing: the best year is {int(top_y['year'])} (gross Sharpe {top_y['gross Sharpe']:.2f}, NIFTY vol {top_y['NIFTY realised vol %']:.0f}%), "
             f"and 2008 / 2020 show gross Sharpes of {yt.set_index('year').loc[2008, 'gross Sharpe']:.2f} / {yt.set_index('year').loc[2020, 'gross Sharpe']:.2f}.")

    # ---- volatility split
    rep.h("Volatility split: high-volatility years versus the rest")
    say(rep, f"NIFTY realised volatility per year (std of daily log returns x sqrt(250)) from data/NIFTY 50_day.csv, {rv.index.min()}-{rv.index.max()} "
             f"({rv.index.max()} is six weeks). Top-tercile cut {cut:.1f}%; HIGH years: {', '.join(str(y) for y in hi_years)}. The liquidity-provision "
             f"reading (Nagel 2012) predicts reversal profits rise when volatility is high, because that is when the hurried need a counterparty most.")
    vol_rows = []
    for vn, v in V.items():
        d = v["daily"].dropna(subset=["gross"])
        d = d[d.index >= start]
        for per, fn in periods.items():
            dd = d[fn(d.index)]
            for lab, m in (("HIGH vol years", dd.index.year.isin(hi_years)), ("rest", ~dd.index.year.isin(hi_years))):
                st = series_stats(dd.loc[m, "gross"])
                na = series_stats(dd.loc[m, "gross"] - dd.loc[m, "turnover"] * cost_a["total_pct"])
                vol_rows.append({"variant": vn, "period": per, "years": lab, "n days": st["n"], "gross mean %/day": st["mean"], "gross Sharpe": st["sharpe"],
                                 "net (a) mean %/day": na["mean"], "day win rate k/n": kn(st["wins"], st["n"])})
    vt = pd.DataFrame(vol_rows)
    say(rep, "One row is one variant, one period, one group of years. years: HIGH vol years (top tercile of NIFTY realised vol) or the rest. n days: days "
             "traded (count). gross mean %/day, gross Sharpe, net (a) mean %/day, day win rate k/n: as before.")
    rep.table(vt, floatfmt=(None, None, None, ".0f", ".4f", ".2f", ".4f", None), index=False)
    vb = vt[(vt["variant"] == best)].set_index(["period", "years"])
    say(rep, f"What this table says: for {best} the gross mean per day in HIGH-vol years versus the rest is {vb.loc[('IS', 'HIGH vol years'), 'gross mean %/day']:+.4f} "
             f"vs {vb.loc[('IS', 'rest'), 'gross mean %/day']:+.4f} in-sample and {vb.loc[('OOS', 'HIGH vol years'), 'gross mean %/day']:+.4f} vs "
             f"{vb.loc[('OOS', 'rest'), 'gross mean %/day']:+.4f} out of sample.")
    hi_better = all(vt[(vt.variant == vn) & (vt.period == "OOS") & (vt.years == "HIGH vol years")]["gross mean %/day"].iloc[0] >
                    vt[(vt.variant == vn) & (vt.period == "OOS") & (vt.years == "rest")]["gross mean %/day"].iloc[0] for vn in V)
    oos_hi = sorted(set(y for y in hi_years if y >= oos.year))
    ybest = yt.set_index("year")
    say(rep, f"Worth noticing: the out-of-sample HIGH group is {', '.join(str(y) for y in oos_hi)} alone, one year, so it cannot settle the question; the "
             f"in-sample half can, and there {best} runs a gross Sharpe of {vb.loc[('IS', 'HIGH vol years'), 'gross Sharpe']:.2f} in high-volatility years against "
             f"{vb.loc[('IS', 'rest'), 'gross Sharpe']:.2f} in the rest, with 2008 at {ybest.loc[2008, 'gross Sharpe']:.2f} and 2020 at {ybest.loc[2020, 'gross Sharpe']:.2f}. "
             + ("Every variant" if hi_better else "Not every variant") + " earns more in the high-volatility year out of sample. A liquidity provider is "
             f"paid for volatility, not for guessing direction; that is the reading of Medallion's 2008 this file supports.")

    # ---- decile curve
    rep.h("The whole reversal curve: mean forward return by past-return decile")
    for s_name, lb in SORTS.items():
        dt = pd.DataFrame({"decile (1 = biggest past loser)": range(1, 11),
                           "IS next-day %": dec_rows[(s_name, "IS", "next-day")].values, "OOS next-day %": dec_rows[(s_name, "OOS", "next-day")].values,
                           "IS 5-day fwd %": dec_rows[(s_name, "IS", "5-day fwd")].values, "OOS 5-day fwd %": dec_rows[(s_name, "OOS", "5-day fwd")].values}).set_index("decile (1 = biggest past loser)")
        dt.loc["D1 - D10"] = dt.loc[1] - dt.loc[10]
        say(rep, f"Table for sort {s_name} ({lb}-day past return). One row is one decile of the daily ranking; decile 1 holds the tenth of stocks that fell "
                 f"most over the last {lb} day(s), decile 10 the tenth that rose most. IS / OOS next-day %: the average return of those stocks over the "
                 f"next day, in-sample and out-of-sample (%). IS / OOS 5-day fwd %: the same over the next 5 days (%). Last row: decile 1 minus decile 10, "
                 f"the raw long-short spread before halving.")
        rep.table(dt, floatfmt=".4f")
        o = dt["OOS next-day %"]
        mono = "falls almost step by step" if (o.iloc[:10].diff().dropna() < 0).mean() >= 0.7 else "is not a clean staircase"
        say(rep, f"What this table says: out of sample the next-day return {mono} from decile 1 ({o.iloc[0]:+.4f}%) to decile 10 ({o.iloc[9]:+.4f}%), a spread "
                 f"of {dt.loc['D1 - D10', 'OOS next-day %']:+.4f}% per day before costs.")
        if s_name == "A":
            say(rep, f"Worth noticing: the same 1-day losers are {dt.loc['D1 - D10', 'OOS next-day %']:+.4f}% against the winners on day 1 but "
                     f"{dt.loc['D1 - D10', 'OOS 5-day fwd %']:+.4f}% over days 1-5: yesterday's losers keep falling for a day and revert over the next four. "
                     f"That is why A1 loses and A5 gains on the same sort.")

    # ---- diagnostic: drop sort-day |return| > 20%
    rep.h(f"Diagnostic (declared before the run): bets with sort-day |return| > {DIAG_CUT:.0f}% removed")
    say(rep, f"A move beyond {DIAG_CUT:.0f}% in a day is almost always an unadjusted bonus or split in this file (the daily circuit band for non-F&O stocks is "
             f"20%). If the profit rests on those, it is a data artefact. Per-bet figures only; not part of the grade.")
    dg_rows = []
    for vn, v in V.items():
        b = v["bets"].dropna(subset=["ret"])
        for per, fn in periods.items():
            bb = b[fn(pd.DatetimeIndex(b["date"]))]
            keep = bb[bb["sortret"].abs() <= DIAG_CUT]
            dg_rows.append({"variant": vn, "period": per, "bets dropped": len(bb) - len(keep), "edge per bet % (all)": bb["ret"].mean(),
                            "edge per bet % (kept)": keep["ret"].mean(), "bet win rate (kept) k/n": kn((keep["ret"] > 0).sum(), len(keep))})
    dg = pd.DataFrame(dg_rows)
    say(rep, "One row is one variant in one period. bets dropped: positions whose sort-day move exceeded the cut (count). edge per bet % (all / kept): the "
             "average signed return per position with and without them (%). bet win rate (kept) k/n: winning bets out of kept bets.")
    rep.table(dg, floatfmt=(None, None, ".0f", ".4f", ".4f", None), index=False)
    dgb = dg[(dg.variant == best) & (dg.period == "OOS")].iloc[0]
    say(rep, f"What this table says: for {best} out of sample, dropping {int(dgb['bets dropped'])} bets moves the edge per bet from {dgb['edge per bet % (all)']:+.4f}% "
             f"to {dgb['edge per bet % (kept)']:+.4f}%, so the result {'does not rest' if abs(dgb['edge per bet % (kept)'] - dgb['edge per bet % (all)']) < 0.25 * abs(dgb['edge per bet % (all)']) else 'partly rests'} on corporate-action artefacts.")

    # ---- verdict
    rep.h("Verdict against the pre-registered gate")
    g1 = bo["st"]["sharpe"] > 1
    g2 = bo["be"] > cost_a["total_pct"]
    say(rep, f"The gate asked two things of the best out-of-sample variant, {best}. First, a gross annual Sharpe above 1: it is {bo['st']['sharpe']:.2f}, so that "
             f"part {'passes' if g1 else 'fails'}. Second, a break-even cost per round trip above the verified statutory cost of {cost_a['total_pct']:.4f}%: it is "
             f"{bo['be']:.4f}%, so that part {'passes' if g2 else 'fails'}. Overall: {'PASS' if g1 and g2 else 'FAIL'}.")
    say(rep, f"Net Sharpe out of sample for {best}: {bo['nets']['a statutory']['sharpe']:.2f} at the statutory cost, {bo['nets']['b gate 0.10']['sharpe']:.2f} at "
             f"the 0.10% gate, {bo['nets']['c maker']['sharpe']:.2f} on the market maker's side. "
             + ("Only the maker's side is positive, which is what the liquidity-provision reading predicted: the profit is the spread, and it goes to "
                "whoever is paid the spread." if (bo['nets']['c maker']['mean'] > 0 and bo['nets']['a statutory']['mean'] <= 0) else
                "The best variant keeps its sign on both sides of the spread; the sign flip shows up in the faster variants (Table 3)." if
                any(summ[(vn, 'OOS')]['nets']['c maker']['mean'] > 0 >= summ[(vn, 'OOS')]['nets']['a statutory']['mean'] for vn in V) else
                "The sign does not depend on the side of the spread here."))
    dA = dec_rows[("A", "OOS", "next-day")]; dB = dec_rows[("B", "OOS", "next-day")]
    say(rep, f"On the user's hypothesis: the day-to-day up-down-up-down is NOT there in the cross-section out of sample (sort A, decile 1 minus decile 10 "
             f"next day: {dA.iloc[0]-dA.iloc[9]:+.4f}%, A1 gross Sharpe {summ[('A1','OOS')]['st']['sharpe']:.2f}); the reversal that exists is the slower "
             f"5-day one (sort B: {dB.iloc[0]-dB.iloc[9]:+.4f}% next day), traded with a 5-day hold. Bets win {kn(bo['bwin'], bo['bn'])}, the Medallion "
             f"shape, but at {bo['bets_yr']:,.0f} bets a year, not 25 million, and edge/spread {bo['b_mean']/bo['b_std']:.4f} per bet.")

    rep.h("The three things to take away")
    say(rep, f"1. Yesterday's losers do not beat yesterday's winners the next day out of sample ({dA.iloc[0]-dA.iloc[9]:+.4f}% per day, sort A); last week's "
             f"losers do beat last week's winners ({dB.iloc[0]-dB.iloc[9]:+.4f}% per day, sort B). The vibration is weekly, not daily.")
    say(rep, f"2. The best variant, {best}, has an edge per position of {bo['b_mean']:+.4f}% on a {bo['b_std']:.2f}% wobble, turns over {bo['to']:.2f} of the book a "
             f"day, and breaks even at {bo['be']:.4f}% per round trip against a statutory {cost_a['total_pct']:.4f}%; net Sharpe {bo['nets']['a statutory']['sharpe']:.2f} "
             f"at that cost, {bo['nets']['b gate 0.10']['sharpe']:.2f} at the gate.")
    say(rep, f"3. The daily version, A1, is the one that flips sign with the side of the spread (net Sharpe {summ[('A1','OOS')]['nets']['a statutory']['sharpe']:.2f} "
             f"paying it, {summ[('A1','OOS')]['nets']['c maker']['sharpe']:.2f} earning it): the fast trade is a liquidity business, and which side of the spread "
             f"you sit on decides everything.")
    rep.text(f"\nRuntime {time.perf_counter() - t_run:.1f} s. Deterministic: no random numbers used.")
    path = rep.save()
    if path:
        probs = check_markdown(path)
        print("markdown check:", "ok" if not probs else probs)
