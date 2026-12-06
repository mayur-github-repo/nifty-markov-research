"""
Step 44 - quarterly equal-weight top-10 momentum basket (Abhishek Basumallick's design) at the discount broker delivery cost.

=============================== PRE-REGISTRATION ===============================
ROW 44 WAS REGISTERED ON 2026-09-18. THIS SCRIPT'S CONVENTIONS WERE WRITTEN ON 2026-10-15, BEFORE ITS FIRST RUN.
Nothing between these lines was changed after the first run. If a coding bug is found, the bug is named in the report and
the corrected run is the one shown; no rule, cost, split or gate is touched.

ROADMAP ROW 44 (research/roadmap.md, read again at run time and printed verbatim in the report)
    quarterly equal-weight top-10 basket: at each quarter end rank the clean stocks in data/stocks/ by a SINGLE pre-named
    score (12-month return skipping the last month, the momentum measure already used in row 42's contrast arm); hold the
    top 10 equal weight for the quarter; cash delivery; compare with owning all stocks equal weight and with NIFTY; also
    his 200-day-average regime filter on top | data/stocks/*.csv (181 clean names, 2001-2022; survivorship: 2022 list) |
    in-sample 2001-2014 / out-of-sample 2015-2022 | The discount broker delivery cost from costs.py, after-cost only | out-of-sample
    return after cost above owning all stocks equal weight AND above NIFTY, with the difference more than 2 luck-wobbles,
    and drawdown no worse than NIFTY's

THE RULE (GRADED)
    universe    data/stocks/ exactly as row 42 loads it (42's load_universe, itself file 37's, imported unchanged): 19 names
                with an unadjusted split-sized jump are out, stock-years with a median close under Rs 10 are blanked.
    calendar    month ends = 42's month_ends() on data/stocks/NIFTY50.csv; a quarter end is the month end of March, June,
                September or December. The file ends 2022-02-11, a partial quarter, so the last exit is 2021-12-31 and the
                out-of-sample half is 2015-2021 (28 quarters).
    score       42's 12-1 momentum, unchanged: M(t-1) / M(t-12) - 1 on month-end closes, and a real close at t is needed.
    basket      at each quarter end t, the 10 names with the highest score, 0.1 of the book each; held to the next quarter
                end; then rebuilt. Ties are broken by column order (pandas rank 'first'). A quarter with fewer than 10
                ranked names is skipped (cash) and counted.
    all stocks  every name ranked at t, equal weight, held to the next quarter end: the equal-weight benchmark.
    NIFTY       the official NIFTY 50 close (76_weekly_otm_selling.load_close: the Kaggle file to 2026-05-19, Yahoo after),
                quarter end to quarter end, price index (no dividends; the stock files carry none either). A yardstick, no
                cost charged to it.
    exit        the close at the next quarter end. A position with no close there earns zero for the quarter (42's book(),
                imported unchanged) and is counted.
    cost        costs.equity_round_trip(Rs 1,00,000, delivery=True) at the discount broker = 0.2225% of value per round trip, the
                only cost. Charged on 42's turnover: target weights against target weights, the first entry half a round
                trip, the final exit not charged, price drift inside the quarter ignored (this slightly understates the
                cost of both books, the equal-weight one more). net = gross - turnover x cost.
    regime      (reported, NOT graded) row 41's definition: NIFTY's official close on the trading day before the
                formation below its 200-day average (mean of the last 200 closes to that day) = DOWN, else UP.
                'his filter': full basket when UP, HALF the basket and half cash when DOWN (research/community-and-code.md,
                his post 74). 'step-out': no basket when DOWN (row 41's control). Cash earns nothing.
                AMENDED AT REVIEW (forced): his filter averages Nifty, Next 50 and Nifty 500 and adds RSI bands; the project
                has no Next 50 or Nifty 500 history and no recorded RSI thresholds, so NIFTY 50 alone stands in.
    curve       the books are marked at every month end with the quarter's fixed weights (last close carried within the
                quarter); NIFTY is marked on the same month ends. Worst fall = largest peak-to-trough drop of that curve.
SPLIT       in-sample: exits before 2015-01-01; out-of-sample: exits from 2015-01-01. The out-of-sample half decides.
GATE (all three, out of sample, after cost)
    1  basket minus all stocks equal weight, per quarter: mean above zero AND mean / standard error above 2.
    2  basket minus NIFTY, per quarter: mean above zero AND mean / standard error above 2.
    3  the basket's worst fall no deeper than NIFTY's over the same months.
RUPEES      the test capital, long-only cash, so all of it is usable (Rs 1 lakh a name). 'Earns a year' = the test capital x the
            compound annual rate after cost out of sample. Risk-managed size = the amount whose worst fall on the whole
            record stays at or under 20% of capital, the rest in cash.

BESIDE IT (reported and labelled NOT GRADED)
    the same rule, 2019-02 to 2026-09, on a universe without the 2022 survivor list: at each quarter end the stocks on
    that date's NSE F&O list (data/options/fo_stock_symbols_by_date.csv, nearest earlier listed date), prices from
    data/eod2_data/daily/<symbol>.csv (adjusted for splits and bonuses). Symbol to file as file 20 maps it: the ISIN whose
    history carries that symbol within 30 days of the date (eod2's isin_symbol_map.json), then that ISIN's latest
    symbol; else the symbol's own file; else missing and counted (eod2 keeps no file for some delisted names, so this is
    survivorship-LIGHT, not survivorship-free). Rows with zero volume or a non-positive close are dropped. A name with a
    one-day move beyond +100% or -50% (an unadjusted split or demerger) inside its 12-month look-back is not ranked that
    quarter; such moves inside a holding quarter are listed. No Rs 10 floor: the F&O list is itself a size screen. eod2
    ends 2026-09-25, so the last complete exit is 2026-06-30; the quarter in progress is marked to 2026-09-25 and shown
    on its own line, never in a total.

Run:  .venv/bin/python 44_momentum_basket.py --save
flags: --save, --start 2001-01-01, --oos-from 2015-01-01, --skip-beside
"""
import argparse
import importlib.util
import json
import time
from collections import defaultdict

import numpy as np
import pandas as pd

import costs
from mclib import Report, ROOT, DATA, CAPITAL, DD_LIMIT


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cs42 = _load("cs42", "42_monthly_reversal.py")
m76 = _load("m76", "76_weekly_otm_selling.py")
load_universe, month_ends, book, say, kn, check_markdown = (cs42.load_universe, cs42.month_ends, cs42.book, cs42.say,
                                                           cs42.kn, cs42.check_markdown)
MOM_LB = cs42.MOM_LB                     # 12
TOP_N = 10
MIN_FORM = 10
POSITION = 100_000.0                     # The test capital over 10 names
COST_RT = costs.equity_round_trip(POSITION, delivery=True) / POSITION * 100     # % of value per round trip
SMA_N = 200
SPLIT_UP, SPLIT_DN = 100.0, -50.0
EOD2 = DATA / "eod2_data"
FO_BY_DATE = DATA / "options" / "fo_stock_symbols_by_date.csv"
ISIN_MAP = EOD2 / "isin_symbol_map.json"
SYMBOL_TOL = pd.Timedelta(days=30)
BESIDE_FROM = pd.Timestamp("2019-02-01")
SINCE = pd.Timestamp("2024-01-01")
BOOKS = ["top-10 basket", "all stocks equal weight", "NIFTY 50", "basket + his filter (half when DOWN)",
         "basket + step-out (none when DOWN)"]


# ----------------------------------------------------------------------------- statistics
def qstats(x: pd.Series):
    """x: quarterly % returns. Compound annual rate uses 4 quarters a year."""
    x = x.dropna()
    n = len(x)
    out = dict(n=n, mean=np.nan, sd=np.nan, se=np.nan, t=np.nan, wins=0, total=np.nan, cagr=np.nan)
    if n == 0:
        return out
    g = float(np.prod(1 + x / 100))
    out.update(mean=x.mean(), wins=int((x > 0).sum()), total=(g - 1) * 100, cagr=(g ** (4 / n) - 1) * 100)
    if n >= 2:
        out["sd"] = x.std(ddof=1)
        out["se"] = out["sd"] / np.sqrt(n)
        out["t"] = out["mean"] / out["se"]
    return out


def worst_fall(curve: pd.Series):
    """Largest peak-to-trough drop of a value curve, in %, with the peak and trough dates."""
    c = curve.dropna()
    if len(c) < 2:
        return np.nan, None, None
    dd = c / c.cummax() - 1
    tr = dd.idxmin()
    pk = c.loc[:tr].idxmax()
    return float(dd.min() * 100), pk, tr


DROP_DUPLICATES = ["HAL"]                 # see the AMENDED AT REVIEW note in main


def duplicate_pairs(C: pd.DataFrame, min_common=250, share=0.5):
    """Pairs of columns whose closes are identical on more than `share` of at least `min_common` shared days."""
    X, cols, out = C.to_numpy(), C.columns, []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            ok = ~np.isnan(X[:, i]) & ~np.isnan(X[:, j])
            n = int(ok.sum())
            if n >= min_common:
                same = float(np.isclose(X[ok, i], X[ok, j], rtol=1e-6).mean())
                if same > share:
                    out.append((cols[i], cols[j], n, same))
    return out


# ----------------------------------------------------------------------------- the engine
def regime_down(nifty: pd.Series, dates):
    """Row 41: NIFTY's close on the trading day before each date below its 200-day average -> True (DOWN)."""
    sma = nifty.rolling(SMA_N, min_periods=SMA_N).mean()
    out, unknown = [], 0
    for d in dates:
        i = nifty.index.searchsorted(d) - 1          # the last NIFTY day strictly before d
        if i < 0 or np.isnan(sma.iloc[i]):
            out.append(False)
            unknown += 1
        else:
            out.append(bool(nifty.iloc[i] < sma.iloc[i]))
    return np.array(out), unknown


def run_engine(C: pd.DataFrame, nifty: pd.Series, start: pd.Timestamp, member=None, flags=None, mark_open=False):
    """C: daily closes (calendar x names). member: optional bool DataFrame (quarter ends x names), True = on the list.
    flags: optional bool DataFrame (calendar x names), True = a split-sized one-day move that day.
    Returns a dict with the quarterly table, monthly value curves, and counts."""
    me, complete = month_ends(C.index)
    M = C.loc[me]
    sig = ((M.shift(1) / M.shift(MOM_LB) - 1) * 100).where(M.notna())             # 42's 12-1 momentum, unchanged
    isq = np.asarray([d.month in (3, 6, 9, 12) for d in me])
    Q, S = M.loc[isq], sig.loc[isq]
    qe = Q.index
    n_flag_blocked = 0
    if member is not None:
        S = S.where(member.reindex(index=qe, columns=Q.columns).fillna(False).astype(bool))
    if flags is not None:
        cum = flags.astype(int).cumsum()
        cum_me = cum.reindex(me, method="ffill")
        recent = (cum_me - cum_me.shift(MOM_LB)).fillna(cum_me) > 0             # a flag in (t-12 month end, t]
        recent = recent.loc[isq]
        n_flag_blocked = int((S.notna() & recent).to_numpy().sum())
        S = S.where(~recent)
    F = (Q.shift(-1) / Q - 1) * 100                                              # forward quarterly return, %
    form_ok = np.zeros(len(qe), dtype=bool)
    form_ok[:-1] = True
    form_ok &= np.asarray(qe >= start)
    n_el = S.notna().sum(axis=1).to_numpy()
    ok = form_ok & (n_el >= MIN_FORM)
    skipped = int((form_ok & (n_el < MIN_FORM)).sum())
    rank = S.rank(axis=1, ascending=False, method="first").to_numpy()
    top = (rank <= TOP_N) & ok[:, None]
    WB = top.astype(float) / TOP_N
    elig = S.notna().to_numpy() & ok[:, None]
    WE = elig.astype(float) / np.maximum(elig.sum(axis=1, keepdims=True), 1)
    down, unknown = regime_down(nifty, qe)
    WH = WB * np.where(down, 0.5, 1.0)[:, None]
    WZ = WB * np.where(down, 0.0, 1.0)[:, None]
    Fv = F.to_numpy()
    nq = nifty.asof(qe)
    nq.index = qe
    nret = (nq.shift(-1) / nq - 1) * 100
    res, Ws = {}, {"top-10 basket": WB, "all stocks equal weight": WE, "basket + his filter (half when DOWN)": WH,
                   "basket + step-out (none when DOWN)": WZ}
    for name, W in Ws.items():
        gross, to, miss = book(W, Fv)
        res[name] = dict(gross=gross, turnover=to, missing=miss, net=gross - to * COST_RT)
    exits = pd.DatetimeIndex(list(qe[1:]) + [pd.NaT])
    cols = Q.columns
    tab = pd.DataFrame({"formed": qe, "exit": exits, "n_ranked": n_el, "regime": np.where(down, "DOWN", "UP"),
                        "top-10 basket": res["top-10 basket"]["net"], "all stocks equal weight": res["all stocks equal weight"]["net"],
                        "NIFTY 50": nret.to_numpy(),
                        "basket + his filter (half when DOWN)": res["basket + his filter (half when DOWN)"]["net"],
                        "basket + step-out (none when DOWN)": res["basket + step-out (none when DOWN)"]["net"],
                        "basket turnover": res["top-10 basket"]["turnover"], "equal-weight turnover": res["all stocks equal weight"]["turnover"],
                        "basket positions without exit close": res["top-10 basket"]["missing"],
                        "names held": [";".join(cols[top[i]]) for i in range(len(qe))]})
    tab = tab.loc[ok].reset_index(drop=True)

    # ---- monthly value curves: the quarter's fixed weights marked at each month end; the cost leaves at formation
    Mff = M.ffill()
    first = np.flatnonzero(ok)
    curves = {k: [] for k in BOOKS}
    if len(first):
        i0, i_last = first[0], len(qe) - 2
        vals = {k: 1.0 for k in BOOKS}
        for k in BOOKS:
            curves[k].append((qe[i0], 1.0))
        for i in range(i0, i_last + 1):
            months = me[(me > qe[i]) & (me <= qe[i + 1])]
            base = Q.iloc[i].to_numpy()
            for m in months:
                at_exit = (m == qe[i + 1])
                for k in BOOKS:
                    if k == "NIFTY 50":
                        v = vals[k] * (nifty.asof(m) / nq.iloc[i])
                    elif not ok[i]:
                        v = vals[k]
                    else:
                        W = Ws[k][i]
                        if at_exit:
                            v = vals[k] * (1 + res[k]["net"][i] / 100)
                        else:
                            with np.errstate(invalid="ignore", divide="ignore"):
                                r = np.where(W > 0, Mff.loc[m].to_numpy() / base - 1, 0.0)
                            r = np.where(np.isfinite(r), r, 0.0)
                            v = vals[k] * (1 + (W * r).sum() - res[k]["turnover"][i] * COST_RT / 100)
                    curves[k].append((m, v))
                    if at_exit:
                        vals[k] = v
    curves = {k: pd.Series(dict(v)) for k, v in curves.items()}

    # ---- a CHECK, not the registered measure: the same books marked at every daily close
    Cff = C.ffill()
    DKEYS = ("top-10 basket", "all stocks equal weight", "NIFTY 50")
    dcurves = {k: [] for k in DKEYS}
    if len(first):
        dvals = {k: 1.0 for k in DKEYS}
        for k in DKEYS:
            dcurves[k].append((qe[i0], 1.0))
        for i in range(i0, i_last + 1):
            days = C.index[(C.index > qe[i]) & (C.index <= qe[i + 1])]
            base = Q.iloc[i].to_numpy()
            for k in DKEYS:
                if k == "NIFTY 50":
                    v = dvals[k] * (nifty.asof(days).to_numpy() / nq.iloc[i])
                elif not ok[i]:
                    v = np.full(len(days), dvals[k])
                else:
                    W = Ws[k][i]
                    sel = W > 0
                    with np.errstate(invalid="ignore", divide="ignore"):
                        R = Cff.loc[days].to_numpy()[:, sel] / base[sel] - 1
                    R = np.where(np.isfinite(R), R, 0.0)
                    v = dvals[k] * (1 + R @ W[sel] - res[k]["turnover"][i] * COST_RT / 100)
                    v[-1] = dvals[k] * (1 + res[k]["net"][i] / 100)            # exit day: book()'s own number
                dcurves[k] += list(zip(days, v))
                dvals[k] = float(v[-1])
    dcurves = {k: pd.Series(dict(v)) for k, v in dcurves.items()}

    out = dict(tab=tab, curves=curves, dcurves=dcurves, me=me, qe=qe, complete=complete, skipped=skipped,
               unknown_regime=unknown, n_flag_blocked=n_flag_blocked, n_names=C.shape[1])
    if mark_open:                                     # the quarter in progress: formed at the last quarter end
        j = len(qe) - 1
        last_day = C.index.max()
        Sj = S.iloc[j]
        okj = Sj.notna().sum() >= MIN_FORM
        if okj and qe[j] < last_day:
            rj = Sj.rank(ascending=False, method="first")
            wb = (rj <= TOP_N).to_numpy().astype(float) / TOP_N
            we = Sj.notna().to_numpy().astype(float) / Sj.notna().sum()
            px = C.loc[:last_day].ffill().iloc[-1].to_numpy()
            r = (px / Q.iloc[j].to_numpy() - 1) * 100
            r = np.where(np.isfinite(r), r, 0.0)
            dn, _ = regime_down(nifty, [qe[j]])
            prevB, prevE = (WB[j - 1], WE[j - 1]) if ok[j - 1] else (np.zeros_like(wb), np.zeros_like(we))
            ob = {}
            for k, w, pw in (("top-10 basket", wb, prevB), ("all stocks equal weight", we, prevE),
                             ("basket + his filter (half when DOWN)", wb * (0.5 if dn[0] else 1.0), WH[j - 1]),
                             ("basket + step-out (none when DOWN)", wb * (0.0 if dn[0] else 1.0), WZ[j - 1])):
                ob[k] = float((w * r).sum() - np.abs(w - pw).sum() / 2 * COST_RT)
            ob["NIFTY 50"] = float((nifty.asof(last_day) / nq.iloc[j] - 1) * 100)
            out["open"] = dict(formed=qe[j], marked=last_day, regime="DOWN" if dn[0] else "UP", ret=ob,
                               names=";".join(cols[(rj <= TOP_N).to_numpy()]))
    return out


# ----------------------------------------------------------------------------- the beside universe
def load_beside(nifty: pd.Series):
    fo = pd.read_csv(FO_BY_DATE, parse_dates=["date"])
    by_date = {d: sorted(set(g)) for d, g in fo.groupby("date")["symbol"]}
    fdates = pd.DatetimeIndex(sorted(by_date))
    hist = json.loads(ISIN_MAP.read_text())["isin2hist"]
    by_sym = defaultdict(list)
    for isin, h in hist.items():
        last = h[-1]["symbol"]
        for e in h:
            by_sym[e["symbol"]].append((pd.Timestamp(e["from_date"]) - SYMBOL_TOL, pd.Timestamp(e["to_date"]) + SYMBOL_TOL, last))
    exists = {}

    def has_file(s):
        if s not in exists:
            exists[s] = (EOD2 / "daily" / f"{s.lower()}.csv").exists()
        return exists[s]

    def resolve(sym, d):
        for a, b, last in by_sym.get(sym, []):
            if a <= d <= b and has_file(last):
                return last.lower(), ("same symbol" if last == sym else "renamed")
        if has_file(sym):
            return sym.lower(), "same symbol"
        return None, "missing"

    # the calendar: NIFTY's days up to the last eod2 day
    ref = pd.read_csv(EOD2 / "daily" / "reliance.csv", usecols=["Date"])
    eod_last = pd.Timestamp(str(ref["Date"].iloc[-1])[:10])
    cal = nifty.index[(nifty.index >= BESIDE_FROM - pd.DateOffset(months=15)) & (nifty.index <= eod_last)]
    me, _ = month_ends(cal)
    qe = [d for d in me if d.month in (3, 6, 9, 12) and d >= BESIDE_FROM]
    member_rows, cover, missing_names, renamed = {}, [], defaultdict(int), set()
    for q in qe:
        prior = fdates[fdates <= q]
        if len(prior) == 0:
            continue
        ld = prior[-1]
        files = set()
        n_miss = 0
        for s in by_date[ld]:
            f, how = resolve(s, ld)
            if f is None:
                n_miss += 1
                missing_names[s] += 1
            else:
                files.add(f)
                if how == "renamed":
                    renamed.add(f"{s}->{f.upper()}")
        member_rows[q] = files
        cover.append({"quarter end": q, "list date": ld, "on list": len(by_date[ld]), "with eod2 file": len(files), "no eod2 file": n_miss})
    allf = sorted(set().union(*member_rows.values()))
    C, FL = {}, {}
    for f in allf:
        d = pd.read_csv(EOD2 / "daily" / f"{f}.csv", usecols=["Date", "Close", "Volume"])
        d["Date"] = pd.to_datetime(d["Date"].astype(str).str[:10])
        d = d.drop_duplicates("Date", keep="last").set_index("Date").sort_index()
        d = d[(d["Volume"].fillna(0) > 0) & (d["Close"] > 0)]
        c = d["Close"].astype(float)
        c = c[c.index.isin(cal)]
        ch = (c / c.shift(1) - 1) * 100
        C[f] = c
        FL[f] = (ch > SPLIT_UP) | (ch < SPLIT_DN)
    C = pd.DataFrame(C).reindex(cal)
    FL = pd.DataFrame(FL).reindex(cal).fillna(False).astype(bool)
    member = pd.DataFrame(False, index=pd.DatetimeIndex(sorted(member_rows)), columns=C.columns)
    for q, fs in member_rows.items():
        member.loc[q, sorted(fs)] = True
    return dict(C=C, flags=FL, member=member, cover=pd.DataFrame(cover), missing=dict(missing_names), renamed=sorted(renamed),
                eod_last=eod_last, fo_first=fdates[0], fo_last=fdates[-1])


# ----------------------------------------------------------------------------- report helpers
def level_rows(tab, curves, periods):
    rows = []
    for plabel, (a, b) in periods.items():
        t = tab[(tab["exit"] >= a) & (tab["exit"] <= b)]
        if not len(t):
            continue
        f0 = t["formed"].iloc[0]
        for k in BOOKS:
            st = qstats(t[k])
            cv = curves[k]
            cv = cv[(cv.index >= f0) & (cv.index <= t["exit"].iloc[-1])]
            wf, _, _ = worst_fall(cv)
            rows.append({"book": k, "years": plabel, "quarters": st["n"], "average a quarter %": st["mean"],
                         "compound a year %": st["cagr"], "worst fall %": wf, "quarters up": kn(st["wins"], st["n"]),
                         "Rs a year on the test capital": f"{CAPITAL * st['cagr'] / 100:+,.0f}"})
    return pd.DataFrame(rows)


def gap_rows(t):
    rows, G = [], {}
    for other in ("all stocks equal weight", "NIFTY 50"):
        d = t["top-10 basket"] - t[other]
        st = qstats(d)
        G[other] = st
        rows.append({"comparison": f"basket minus {other}", "quarters": st["n"], "average gap a quarter %": st["mean"],
                     "luck-wobble a quarter %": st["se"], "gap in luck-wobbles": st["t"], "average gap a year % (x4)": st["mean"] * 4,
                     "quarters basket ahead": kn(int((d > 0).sum()), st["n"])})
    return pd.DataFrame(rows), G


def year_table(tab):
    rows = []
    for y, g in tab.groupby(tab["exit"].dt.year):
        r = {"year": int(y), "quarters": len(g)}
        for k in BOOKS:
            r[k + " %"] = (np.prod(1 + g[k] / 100) - 1) * 100
        r["DOWN quarters"] = int((g["regime"] == "DOWN").sum())
        rows.append(r)
    return pd.DataFrame(rows)


YEAR_FMT = (".0f", ".0f", ".1f", ".1f", ".1f", ".1f", ".1f", ".0f")
LEVEL_FMT = (None, None, ".0f", ".2f", ".1f", ".1f", None, None)
GAP_FMT = (None, ".0f", ".2f", ".2f", ".2f", ".1f", None)


def short_names(df):
    ren = {"top-10 basket %": "basket %", "all stocks equal weight %": "all stocks EW %", "NIFTY 50 %": "NIFTY %",
           "basket + his filter (half when DOWN) %": "his filter %", "basket + step-out (none when DOWN) %": "step-out %"}
    return df.rename(columns=ren)


# ----------------------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--start", default="2001-01-01")
    ap.add_argument("--oos-from", default="2015-01-01")
    ap.add_argument("--skip-beside", action="store_true")
    a = ap.parse_args()
    t_run = time.perf_counter()
    start, oos = pd.Timestamp(a.start), pd.Timestamp(a.oos_from)

    nifty = m76.load_close()
    C, TO, manifest, low_years, low_cells = load_universe()
    # AMENDED AT REVIEW (forced, found on the first run): HAL.csv is an exact copy of HINDALCO.csv. Hindustan Aeronautics
    # listed on 2018-03-28, yet HAL.csv starts 2008-01-02 and its close equals HINDALCO's on every shared day, so the series
    # is Hindalco's and the basket was holding Hindalco twice. HAL is dropped; the as-registered run is still printed.
    dup_pairs = duplicate_pairs(C)
    n_loaded = C.shape[1]
    G_reg = run_engine(C, nifty, start)
    C = C.drop(columns=[c for c in DROP_DUPLICATES if c in C.columns])
    G = run_engine(C, nifty, start)
    tab = G["tab"]
    is_end = oos - pd.Timedelta(days=1)
    last_exit = tab["exit"].max()
    periods = {f"{tab['exit'].min().year}-{is_end.year} in-sample": (tab["exit"].min(), is_end),
               f"{oos.year}-{last_exit.year} out-of-sample": (oos, last_exit)}
    P_IS, P_OOS = list(periods)
    lv = level_rows(tab, G["curves"], periods)
    toos = tab[tab["exit"] >= oos]
    gap_t, GAP = gap_rows(toos)
    gap_is, GAP_IS = gap_rows(tab[tab["exit"] < oos])
    f0 = toos["formed"].iloc[0]
    wf = {k: worst_fall(G["curves"][k][(G["curves"][k].index >= f0)]) for k in BOOKS}
    wf_all = {k: worst_fall(G["curves"][k]) for k in BOOKS}
    soos = {k: qstats(toos[k]) for k in BOOKS}
    sall = {k: qstats(tab[k]) for k in BOOKS}
    g1 = GAP["all stocks equal weight"]["mean"] > 0 and GAP["all stocks equal weight"]["t"] > 2
    g2 = GAP["NIFTY 50"]["mean"] > 0 and GAP["NIFTY 50"]["t"] > 2
    g3 = wf["top-10 basket"][0] >= wf["NIFTY 50"][0]
    verdict = "PASS" if (g1 and g2 and g3) else "FAIL"
    cagr = soos["top-10 basket"]["cagr"]
    rs_year = CAPITAL * cagr / 100
    fall_rs = -CAPITAL * wf["top-10 basket"][0] / 100
    fall_all_rs = -CAPITAL * wf_all["top-10 basket"][0] / 100
    dwf = {k: worst_fall(G["dcurves"][k][G["dcurves"][k].index >= f0]) for k in G["dcurves"]}
    treg = G_reg["tab"]
    treg_oos = treg[treg["exit"] >= oos]
    _, GAP_REG = gap_rows(treg_oos)
    wf_reg = {k: worst_fall(G_reg["curves"][k][G_reg["curves"][k].index >= f0]) for k in ("top-10 basket", "NIFTY 50")}
    pass_reg = (GAP_REG["all stocks equal weight"]["mean"] > 0 and GAP_REG["all stocks equal weight"]["t"] > 2
                and GAP_REG["NIFTY 50"]["mean"] > 0 and GAP_REG["NIFTY 50"]["t"] > 2
                and wf_reg["top-10 basket"][0] >= wf_reg["NIFTY 50"][0])
    both_held = int(sum(1 for nh in treg["names held"] if {"HAL", "HINDALCO"} <= set(nh.split(";"))))

    # ---- the beside universe is computed here, reported further down
    B = bz = None
    if not a.skip_beside:
        bz = load_beside(nifty)
        B = run_engine(bz["C"], nifty, BESIDE_FROM, member=bz["member"], flags=bz["flags"], mark_open=True)
        bt = B["tab"]
        b_last = bt["exit"].max()
        sbb = {k: qstats(bt[k]) for k in BOOKS}
        sb24 = {k: qstats(bt.loc[bt["exit"] >= SINCE, k]) for k in BOOKS}
        bgap, BG = gap_rows(bt)
        bf0 = bt["formed"].iloc[0]
        bwf = {k: worst_fall(B["curves"][k][B["curves"][k].index >= bf0]) for k in BOOKS}
        bdwf = {k: worst_fall(B["dcurves"][k][B["dcurves"][k].index >= bf0]) for k in B["dcurves"]}
        bdup = duplicate_pairs(bz["C"])
        ov_a, ov_b = bt["exit"].min(), last_exit                     # the exits both universes share
        ov_g = tab[(tab["exit"] >= ov_a) & (tab["exit"] <= ov_b)]
        ov_s = bt[(bt["exit"] >= ov_a) & (bt["exit"] <= ov_b)]
    cg = lambda t, k: (np.prod(1 + t[k] / 100) - 1) * 100

    rep = Report("44_momentum_basket", f"Step 44 - quarterly top-10 momentum basket on {C.shape[1]} NSE stocks at the discount broker delivery cost",
                 save=a.save)
    rep.headline = (f"Is it working after cost? {'YES' if verdict == 'PASS' else 'NO'}, {'earns' if rs_year >= 0 else 'loses'} "
                    f"Rs {abs(rs_year):,.0f} a year on the test capital, worst fall Rs {fall_rs:,.0f} (registered 2022-list test, "
                    f"{oos.year}-{last_exit.year}"
                    + ("; on each date's own F&O list it does not pass, see the warning below)." if (B is not None and not (
                        BG["all stocks equal weight"]["mean"] > 0 and BG["all stocks equal weight"]["t"] > 2 and BG["NIFTY 50"]["mean"] > 0
                        and BG["NIFTY 50"]["t"] > 2 and bwf["top-10 basket"][0] >= bwf["NIFTY 50"][0]))
                       else "; see the survivorship warning below)."))
    print(rep.headline)
    rep.text("Terms are explained in plain words in GLOSSARY.md (project root). Every return below is AFTER the discount broker delivery cost; "
             "NIFTY carries no cost.")

    # ---- the answer
    rep.h("The answer in plain words")
    ge, gn = GAP["all stocks equal weight"], GAP["NIFTY 50"]
    say(rep, f"Verdict on the registered gate: {verdict}. Out of sample ({oos.year}-{last_exit.year}, {soos['top-10 basket']['n']} quarters) "
             f"the top-10 basket grew {cagr:+.1f}% a year after cost. Owning all the stocks equal weight grew "
             f"{soos['all stocks equal weight']['cagr']:+.1f}% a year and NIFTY {soos['NIFTY 50']['cagr']:+.1f}% a year.")
    say(rep, f"Against owning all stocks, the basket was {ge['mean']:+.2f}% a quarter ahead on average, with a luck-wobble of "
             f"{ge['se']:.2f}% (that is {ge['t']:.2f} luck-wobbles; the gate needs more than 2). Against NIFTY it was {gn['mean']:+.2f}% a "
             f"quarter ahead, luck-wobble {gn['se']:.2f}% ({gn['t']:.2f} luck-wobbles). A luck-wobble (standard error) is how far the "
             f"average could move by chance alone.")
    say(rep, f"Worst fall out of sample: basket {wf['top-10 basket'][0]:.1f}%, NIFTY {wf['NIFTY 50'][0]:.1f}% over the same months. "
             f"Gate 1 (beat all stocks by 2 luck-wobbles) {'passes' if g1 else 'fails'}; gate 2 (beat NIFTY by 2 luck-wobbles) "
             f"{'passes' if g2 else 'fails'}; gate 3 (fall no worse than NIFTY's) {'passes' if g3 else 'fails'}.")
    say(rep, f"A check, not the registered measure: marked at every daily close instead of month ends, the worst fall out of sample "
             f"is basket {dwf['top-10 basket'][0]:.1f}% and NIFTY {dwf['NIFTY 50'][0]:.1f}%. Gate 3 is decided on month ends, as "
             f"declared before the first run. "
             + ("On daily marks the order is the same. " if (dwf['top-10 basket'][0] >= dwf['NIFTY 50'][0]) == g3 else
                "On daily marks the order FLIPS, so gate 3 hangs on how the fall is measured. ")
             + (f"On month ends the two falls are only {abs(wf['top-10 basket'][0] - wf['NIFTY 50'][0]):.1f} points apart: a near-tie."
                if abs(wf['top-10 basket'][0] - wf['NIFTY 50'][0]) < 2 else ""))
    if B is not None:
        say(rep, f"WARNING before acting. The registered data holds only the stocks that were still in the NIFTY 200 in 2022. A stock that "
                 f"rose, joined the momentum basket and then collapsed out of that list is simply not in the file, so this data flatters "
                 f"a momentum rule more than most. In the quarters both universes share ({ov_s['formed'].min().date()} to "
                 f"{ov_b.date()}), the same rule made {cg(ov_g, 'top-10 basket'):+.0f}% in total on the 2022 list but "
                 f"{cg(ov_s, 'top-10 basket'):+.0f}% on each date's own F&O list (NIFTY {cg(ov_g, 'NIFTY 50'):+.0f}%).")
        say(rep, f"On each date's own F&O list, {bt['formed'].min().year}-{b_last.year} (reported, not graded), the basket grew "
                 f"{sbb['top-10 basket']['cagr']:+.1f}% a year against {sbb['all stocks equal weight']['cagr']:+.1f}% for all listed "
                 f"stocks and {sbb['NIFTY 50']['cagr']:+.1f}% for NIFTY. Its lead was {BG['all stocks equal weight']['t']:.2f} and "
                 f"{BG['NIFTY 50']['t']:.2f} luck-wobbles, under the 2 the gate asks for. Since {SINCE.year} it grew "
                 f"{sb24['top-10 basket']['cagr']:+.1f}% a year, behind all listed stocks ({sb24['all stocks equal weight']['cagr']:+.1f}%) "
                 f"and ahead of NIFTY ({sb24['NIFTY 50']['cagr']:+.1f}%).")
    say(rep, "This is long-only cash: you buy ten shares outright and hold them in your demat account. There is no margin and no "
             "borrowing, so the whole the test capital is usable, Rs 1 lakh in each of the ten names.")

    # ---- the rule
    rep.h("Pre-registered rule (roadmap row 44, verbatim)")
    row = [l for l in (ROOT / "research" / "roadmap.md").read_text().splitlines() if l.startswith("| 44 |")]
    rep.text("```\n" + (row[0] if row else "(row 44 not found in research/roadmap.md)") + "\n```")
    say(rep, "Plain words: every three months (the last trading day of March, June, September and December) rank the stocks by how much "
             "they rose over the past year, leaving out the latest month. This is called 12-1 momentum. Buy the ten best, the same rupees in "
             "each. Hold them three months, then do it again. Names that stay in the top ten are simply kept.")
    say(rep, "The yardsticks: owning every ranked stock in equal rupees, rebuilt each quarter, and the NIFTY 50 index. The basket must "
             "beat both after cost, by more than 2 luck-wobbles, and must not fall further than NIFTY did.")
    say(rep, "The regime filter is reported beside, not graded. NIFTY below its 200-day average (the mean of its last 200 daily closes) "
             "on the day before a quarter starts = DOWN. 'His filter' then holds only half the basket and half cash; 'step-out' holds "
             "no basket at all (row 41's control). Cash earns nothing here.")

    # ---- how it was run
    rep.h("How it was run")
    n_ex = int(manifest["excluded"].sum())
    say(rep, f"Data: data/stocks/, loaded by row 42's loader unchanged. {n_ex} stocks with an unadjusted split-sized jump are out, "
             f"leaving {n_loaded} names ({C.shape[1]} after the correction below). {low_years} stock-years with a median close under Rs 10 are blanked. Dates "
             f"{C.index.min().date()} to {C.index.max().date()}.")
    say(rep, f"AMENDED AT REVIEW (forced, a data error found on the first run): data/stocks/HAL.csv is an exact copy of HINDALCO.csv. "
             f"A check of every pair of files found {len(dup_pairs)} such pair"
             f"{'' if len(dup_pairs) == 1 else 's'}: "
             f"{'; '.join(f'{x} = {y} on {n:,} of {n:,} shared days' if q == 1 else f'{x} ~ {y} ({q:.0%} of {n:,} days)' for x, y, n, q in dup_pairs)}. "
             f"Hindustan Aeronautics listed only on 2018-03-28, so the file's series from 2008 is Hindalco's, and the basket held Hindalco "
             f"twice in {both_held} quarters. HAL is dropped, leaving {C.shape[1]} names; every number in this report is from that "
             f"corrected run. As registered, with the copy in, out of sample the basket made {qstats(treg_oos['top-10 basket'])['cagr']:+.1f}% "
             f"a year, {GAP_REG['all stocks equal weight']['t']:.2f} and {GAP_REG['NIFTY 50']['t']:.2f} luck-wobbles ahead of all stocks and "
             f"NIFTY, worst fall {wf_reg['top-10 basket'][0]:.1f}% against NIFTY's {wf_reg['NIFTY 50'][0]:.1f}%: "
             f"{'PASS' if pass_reg else 'FAIL'}. Row 42 used the same file.")
    say(rep, f"Quarters: the first basket is formed on {tab['formed'].iloc[0].date()} and the last exit is {last_exit.date()}. The file "
             f"ends {C.index.max().date()}, part-way through a quarter, so that part is never used. The registered out-of-sample years "
             f"are 2015-2022; in practice they are {oos.year}-{last_exit.year}, {soos['top-10 basket']['n']} quarters.")
    say(rep, f"Ranked names per quarter: median {tab['n_ranked'].median():.0f} (fewest {tab['n_ranked'].min()}, most "
             f"{tab['n_ranked'].max()}). Quarters skipped for fewer than 10 ranked names: {G['skipped']}. Basket positions with no close "
             f"on the exit day (they earn zero that quarter, row 42's rule): {int(tab['basket positions without exit close'].sum())}.")
    say(rep, f"Cost: costs.equity_round_trip(Rs 1,00,000, delivery=True) = {COST_RT:.4f}% of value per round trip (a buy and a later "
             f"sell). It is mostly STT, 0.1% on each side. The basket replaces {toos['basket turnover'].mean():.2f} of itself a quarter "
             f"out of sample, so cost takes about {toos['basket turnover'].mean() * COST_RT * 4:.2f}% a year. The equal-weight book "
             f"replaces {toos['equal-weight turnover'].mean():.3f} a quarter. Turnover is counted target against target, so drift inside "
             f"a quarter is ignored; this slightly understates both books' cost. The Rs 20 + GST depository charge per stock sold is "
             f"not in costs.py's delivery function and is not charged.")
    say(rep, f"Regime: {int((tab['regime'] == 'DOWN').sum())} of {len(tab)} quarters started DOWN. AMENDED AT REVIEW (forced): his "
             f"filter uses the average of Nifty, Next 50 and Nifty 500 and adds RSI bands. The project has no Next 50 or Nifty 500 "
             f"history and no recorded RSI thresholds, so NIFTY 50 alone stands in.")
    say(rep, "Survivorship: the names are the 2022 list. Stocks that were delisted or shrank out of it before 2022 are missing. That "
             "flatters both long-only books, and a momentum basket can buy a stock that later collapsed only if it is in the file. The "
             "beside section below uses each date's own F&O list instead.")

    # ---- table 1
    rep.h("Table 1: each book in each half, after cost")
    say(rep, "One row is one book in one half of the history. quarters: three-month holds counted. average a quarter %: mean return "
             "per quarter. compound a year %: the steady yearly rate that gives the same end value. worst fall %: the biggest "
             "drop from a high to a later low, marked at month ends. quarters up: quarters that made money. Rs a year on the test capital: "
             "the compound rate in rupees.")
    rep.table(lv, floatfmt=LEVEL_FMT, index=False)
    sb_is = qstats(tab.loc[tab["exit"] < oos, "top-10 basket"])
    say(rep, f"What this table says: out of sample the basket compounds at {cagr:+.1f}% a year against "
             f"{soos['all stocks equal weight']['cagr']:+.1f}% for all stocks and {soos['NIFTY 50']['cagr']:+.1f}% for NIFTY. In-sample "
             f"({P_IS.split()[0]}) it compounded at {sb_is['cagr']:+.1f}% a year. His filter out of sample: "
             f"{soos['basket + his filter (half when DOWN)']['cagr']:+.1f}% a year; step-out: "
             f"{soos['basket + step-out (none when DOWN)']['cagr']:+.1f}%.")

    # ---- the gate
    rep.h("The gate, out of sample")
    say(rep, "One row is one comparison, quarter by quarter, out of sample. average gap a quarter %: how far the basket was ahead on "
             "average. luck-wobble a quarter %: the standard error of that average. gap in luck-wobbles: the average divided by its "
             "luck-wobble (the t-stat); the gate needs more than 2. average gap a year % (x4): the quarterly gap times four. quarters "
             "basket ahead: quarters the basket did better.")
    rep.table(gap_t, floatfmt=GAP_FMT, index=False)
    say(rep, f"What this table says: the basket was ahead of all stocks by {ge['mean'] * 4:+.1f}% a year on average "
             f"({ge['t']:.2f} luck-wobbles) and ahead of NIFTY by {gn['mean'] * 4:+.1f}% a year ({gn['t']:.2f} luck-wobbles), over "
             f"{ge['n']} quarters.")
    say(rep, "The same comparison in-sample, for reference only (the in-sample half does not decide).")
    rep.table(gap_is, floatfmt=GAP_FMT, index=False)
    say(rep, f"What this table says: in-sample the basket was {GAP_IS['all stocks equal weight']['mean'] * 4:+.1f}% a year ahead of all "
             f"stocks ({GAP_IS['all stocks equal weight']['t']:.2f} luck-wobbles) and {GAP_IS['NIFTY 50']['mean'] * 4:+.1f}% a year ahead of "
             f"NIFTY ({GAP_IS['NIFTY 50']['t']:.2f} luck-wobbles), over {GAP_IS['NIFTY 50']['n']} quarters. The lead over all stocks "
             f"was much smaller in-sample than out of sample.")
    dd_rows = []
    for k in ("top-10 basket", "NIFTY 50", "all stocks equal weight", "basket + his filter (half when DOWN)"):
        w, pk, tr = wf[k]
        dd_rows.append({"book": k, "worst fall out of sample %": w, "from (high)": pk.date() if pk is not None else "",
                        "to (low)": tr.date() if tr is not None else "", "Rs on the test capital": f"{CAPITAL * w / 100:,.0f}",
                        "worst fall whole record %": wf_all[k][0]})
    say(rep, "Worst falls. One row is one book. worst fall out of sample %: the biggest month-end high-to-low drop from "
             f"{f0.date()} on. from / to: the month ends of that high and low. Rs on the test capital: the same fall in rupees. worst fall "
             "whole record %: the same measure from the first basket.")
    rep.table(pd.DataFrame(dd_rows), floatfmt=(None, ".1f", None, None, None, ".1f"), index=False)
    say(rep, f"What this table says: out of sample the basket's worst fall was {wf['top-10 basket'][0]:.1f}% against NIFTY's "
             f"{wf['NIFTY 50'][0]:.1f}%, so gate 3 {'passes' if g3 else 'fails'}. Over the whole record the basket's worst fall was "
             f"{wf_all['top-10 basket'][0]:.1f}% against NIFTY's {wf_all['NIFTY 50'][0]:.1f}%.")
    say(rep, f"Verdict: {verdict}. Gate 1 {'passes' if g1 else 'fails'}, gate 2 {'passes' if g2 else 'fails'}, gate 3 "
             f"{'passes' if g3 else 'fails'}; the row needs all three.")

    # ---- by year
    rep.h("By year, after cost")
    yt = year_table(tab)
    yt.insert(1, "half", np.where(yt["year"] >= oos.year, "OOS", "IS"))
    say(rep, "One row is one calendar year, by the quarter's exit date. quarters: holds that ended that year. Each % column is that "
             "book's compounded return for the year after cost (NIFTY without cost). his filter / step-out: the basket with the "
             "regime filter. DOWN quarters: quarters that started with NIFTY below its 200-day average.")
    rep.table(short_names(yt), floatfmt=(".0f", None) + YEAR_FMT[1:], index=False)
    yo = yt[yt["half"] == "OOS"]
    say(rep, f"What this table says: out of sample the basket beat all stocks in {kn((yo['top-10 basket %'] > yo['all stocks equal weight %']).sum(), len(yo))} "
             f"years and beat NIFTY in {kn((yo['top-10 basket %'] > yo['NIFTY 50 %']).sum(), len(yo))} years. In-sample it beat all stocks in "
             f"{kn((yt.loc[yt['half'] == 'IS', 'top-10 basket %'] > yt.loc[yt['half'] == 'IS', 'all stocks equal weight %']).sum(), (yt['half'] == 'IS').sum())} years.")

    # ---- rupees
    rep.h("The test capital: the two sizes")
    risk_amt = CAPITAL if fall_all_rs <= CAPITAL * DD_LIMIT else np.floor(CAPITAL * DD_LIMIT / (fall_all_rs / CAPITAL) / 10000) * 10000
    sz = []
    for label, amt in (("risk-managed", risk_amt), ("all-in", CAPITAL)):
        sz.append({"size": label, "Rs in the basket": f"{amt:,.0f}", "Rs in cash": f"{CAPITAL - amt:,.0f}",
                   "Rs a year (out of sample)": f"{amt * cagr / 100:+,.0f}", "worst fall out of sample, Rs": f"{amt * fall_rs / CAPITAL:,.0f}",
                   "worst fall whole record, Rs": f"{amt * fall_all_rs / CAPITAL:,.0f}"})
    say(rep, "One row is one size on the test capital. Risk-managed: the most rupees whose worst fall on the whole record stays at or under "
             "20% of capital (Rs 2 lakh), the rest left in cash earning nothing. All-in: the whole the test capital, which a cash account allows.")
    rep.table(pd.DataFrame(sz), index=False)
    say(rep, f"What this table says: all-in, the basket earned about Rs {rs_year:,.0f} a year out of sample and its worst fall would have "
             f"cost Rs {fall_rs:,.0f}; over the whole record, which includes 2008, the worst fall was Rs {fall_all_rs:,.0f}. To keep that "
             f"record fall under Rs 2 lakh you could hold only Rs {risk_amt:,.0f} in it.")

    # ---- beside
    rep.h("Beside it, NOT GRADED: each date's own F&O list, 2019-2026")
    if B is None:
        say(rep, "Not run in this pass (--skip-beside).")
    else:
        cov = bz["cover"]
        say(rep, f"The same rule on a different universe: at each quarter end, the stocks on that day's NSE F&O list (the nearest earlier "
                 f"listed date in data/options/fo_stock_symbols_by_date.csv, which runs {bz['fo_first'].date()} to {bz['fo_last'].date()}). "
                 f"Prices from data/eod2_data/daily, adjusted for splits and bonuses, to {bz['eod_last'].date()}. NIFTY from 76's "
                 f"load_close(). This removes most of the 2022-survivor flattery. It is reported, not graded: no gate was registered for it.")
        top_missing = sorted(bz["missing"].items(), key=lambda kv: -kv[1])
        say(rep, f"Coverage: {len(cov)} quarter ends; median {cov['on list'].median():.0f} names on the list, {cov['with eod2 file'].median():.0f} "
                 f"with an eod2 price file. eod2 keeps no file for some names that later merged or delisted, so they cannot be ranked: "
                 f"{len(top_missing)} symbols, {int(cov['no eod2 file'].sum())} name-quarters in all. The most frequent: "
                 f"{', '.join(f'{s} ({n})' for s, n in top_missing[:12])}. So this universe is survivorship-light, not survivorship-free.")
        say(rep, f"Renamed symbols followed through eod2's ISIN history: {len(bz['renamed'])} (for example "
                 f"{', '.join(bz['renamed'][:6])}). Ranked names per quarter: median {bt['n_ranked'].median():.0f}. Name-quarters not ranked "
                 f"because of a one-day move beyond +100% or -50% in the look-back: {B['n_flag_blocked']}. Basket positions with no close "
                 f"on the exit day: {int(bt['basket positions without exit close'].sum())}. The last complete quarter ends {b_last.date()}. "
                 f"Pairs of eod2 files with identical closes: "
                 + ("none." if not bdup else "; ".join(f"{x} = {y} ({q:.0%} of {n:,} days)" for x, y, n, q in bdup) + "."))
        held_flags = []
        for fd, xd, nh in zip(bt["formed"], bt["exit"], bt["names held"]):
            for s in (nh.split(";") if isinstance(nh, str) and nh else []):
                fl = bz["flags"].loc[(bz["flags"].index > fd) & (bz["flags"].index <= xd), s]
                held_flags += [f"{s.upper()} {d.date()}" for d in fl.index[fl.to_numpy()]]
        say(rep, "Split-sized one-day moves inside a held quarter: " + (", ".join(held_flags) if held_flags else "none") + ".")
        bper = {f"{bt['formed'].min().year}-{b_last.year} all": (bt["exit"].min(), b_last),
                f"since {SINCE.year} (exits {SINCE.year} on)": (SINCE, b_last)}
        blv = level_rows(bt, B["curves"], bper)
        say(rep, f"Table B1. One row is one book over the whole beside window ({bt['formed'].min().date()} to {b_last.date()}) or since "
                 f"{SINCE.year}. Columns as in Table 1, all after cost.")
        rep.table(blv, floatfmt=LEVEL_FMT, index=False)
        say(rep, f"What this table says: on each date's own list the basket compounded {sbb['top-10 basket']['cagr']:+.1f}% a year against "
                 f"{sbb['all stocks equal weight']['cagr']:+.1f}% for all listed stocks and {sbb['NIFTY 50']['cagr']:+.1f}% for NIFTY. "
                 f"Since {SINCE.year}: basket {sb24['top-10 basket']['cagr']:+.1f}% a year, all stocks "
                 f"{sb24['all stocks equal weight']['cagr']:+.1f}%, NIFTY {sb24['NIFTY 50']['cagr']:+.1f}%.")
        say(rep, "Table B2, the gaps over the whole beside window. One row is one comparison; columns as in the gate table. NOT GRADED.")
        rep.table(bgap, floatfmt=GAP_FMT, index=False)
        say(rep, f"What this table says: the basket was {BG['all stocks equal weight']['mean'] * 4:+.1f}% a year ahead of all listed stocks "
                 f"({BG['all stocks equal weight']['t']:.2f} luck-wobbles) and {BG['NIFTY 50']['mean'] * 4:+.1f}% a year ahead of NIFTY "
                 f"({BG['NIFTY 50']['t']:.2f} luck-wobbles), over {BG['NIFTY 50']['n']} quarters. Worst fall on month ends: basket "
                 f"{bwf['top-10 basket'][0]:.1f}% ({bwf['top-10 basket'][1].date()} to {bwf['top-10 basket'][2].date()}), NIFTY "
                 f"{bwf['NIFTY 50'][0]:.1f}% ({bwf['NIFTY 50'][1].date()} to {bwf['NIFTY 50'][2].date()}), all stocks "
                 f"{bwf['all stocks equal weight'][0]:.1f}%. On daily closes: basket {bdwf['top-10 basket'][0]:.1f}%, NIFTY "
                 f"{bdwf['NIFTY 50'][0]:.1f}%.")
        byt = year_table(bt)
        say(rep, "Table B3, by year. One row is one calendar year by exit date; columns as in the graded by-year table. "
                 f"{bt['exit'].min().year} starts with the first exit on {bt['exit'].min().date()}; {b_last.year} ends at the "
                 f"{b_last.date()} exit.")
        rep.table(short_names(byt), floatfmt=YEAR_FMT, index=False)
        say(rep, f"What this table says: the basket beat all listed stocks in "
                 f"{kn((byt['top-10 basket %'] > byt['all stocks equal weight %']).sum(), len(byt))} years and NIFTY in "
                 f"{kn((byt['top-10 basket %'] > byt['NIFTY 50 %']).sum(), len(byt))} years.")
        if "open" in B:
            op = B["open"]
            say(rep, f"The quarter in progress, never in any total: formed {op['formed'].date()} (regime {op['regime']}), marked at the "
                     f"{op['marked'].date()} close: basket {op['ret']['top-10 basket']:+.1f}% after its entry cost, all listed stocks "
                     f"{op['ret']['all stocks equal weight']:+.1f}%, NIFTY {op['ret']['NIFTY 50']:+.1f}%. Names: "
                     f"{op['names'].upper().replace(';', ', ')}.")

        rep.h("A check on the survivor list: the same quarters on both universes")
        ov_rows = []
        for y in sorted(set(ov_g["exit"].dt.year)):
            gg, ss = ov_g[ov_g["exit"].dt.year == y], ov_s[ov_s["exit"].dt.year == y]
            ov_rows.append({"year": y, "quarters": len(gg), "basket, 2022 list %": cg(gg, "top-10 basket"),
                            "basket, own F&O list %": cg(ss, "top-10 basket"), "all stocks, 2022 list %": cg(gg, "all stocks equal weight"),
                            "all stocks, own F&O list %": cg(ss, "all stocks equal weight"), "NIFTY %": cg(gg, "NIFTY 50")})
        say(rep, f"One row is one calendar year in which both universes have exits ({ov_a.date()} to {ov_b.date()}). Each % is that "
                 f"book's compounded return for the year after cost: the basket and all-stocks book on the registered 2022 list and on "
                 f"each date's own F&O list. This is a check on the data, not a new test.")
        rep.table(pd.DataFrame(ov_rows), floatfmt=(".0f", ".0f", ".1f", ".1f", ".1f", ".1f", ".1f"), index=False)
        not_listed, n_pos = [], 0
        for fd, nh in zip(ov_g["formed"], ov_g["names held"]):
            mem = bz["member"].loc[fd] if fd in bz["member"].index else pd.Series(dtype=bool)
            for s_ in nh.split(";"):
                n_pos += 1
                if not (s_.lower() in mem.index and bool(mem[s_.lower()])):
                    not_listed.append(s_)
        nl_count = pd.Series(not_listed).value_counts() if not_listed else pd.Series(dtype=int)
        say(rep, f"What this table says: in the same quarters the rule made {cg(ov_g, 'top-10 basket'):+.0f}% in total on the 2022 list and "
                 f"{cg(ov_s, 'top-10 basket'):+.0f}% on each date's own list. {len(not_listed)} of the {n_pos} positions the 2022-list "
                 f"basket held in these quarters were in stocks NOT on that date's F&O list (matched by symbol), most often "
                 f"{', '.join(f'{k} ({v})' for k, v in nl_count.head(8).items())}. Such a stock is in the registered file because it grew "
                 f"into the 2022 NIFTY 200, which nobody could know at the time. Part of the gap is also the universe itself: the F&O "
                 f"list leans to larger companies, and the two all-stocks columns differ too.")

    # ---- take-aways
    rep.h("The three things to take away")
    say(rep, f"1. On the registered data the quarterly top-10 momentum basket {'passes' if verdict == 'PASS' else 'fails'} its gate: "
             f"out of sample ({oos.year}-{last_exit.year}) it made {cagr:+.1f}% a year after cost, {ge['mean'] * 4:+.1f}% a year more than "
             f"owning all stocks ({ge['t']:.2f} luck-wobbles) and {gn['mean'] * 4:+.1f}% a year more than NIFTY ({gn['t']:.2f} luck-wobbles). "
             f"Its worst fall, {wf['top-10 basket'][0]:.1f}%, was a near-tie with NIFTY's {wf['NIFTY 50'][0]:.1f}%.")
    if B is not None:
        say(rep, f"2. That data is the 2022 survivor list, and it flatters momentum badly: in the same quarters the rule made "
                 f"{cg(ov_g, 'top-10 basket'):+.0f}% on it against {cg(ov_s, 'top-10 basket'):+.0f}% on each date's own F&O list. On the "
                 f"F&O list {bt['formed'].min().year}-{b_last.year} (not graded) the basket made {sbb['top-10 basket']['cagr']:+.1f}% a year, "
                 f"{BG['all stocks equal weight']['mean'] * 4:+.1f}% a year over all listed stocks ({BG['all stocks equal weight']['t']:.2f} "
                 f"luck-wobbles) and {BG['NIFTY 50']['mean'] * 4:+.1f}% over NIFTY ({BG['NIFTY 50']['t']:.2f}): not enough to pass the "
                 f"same gate. Since {SINCE.year}: {sb24['top-10 basket']['cagr']:+.1f}% a year against "
                 f"{sb24['all stocks equal weight']['cagr']:+.1f}% for all listed stocks and {sb24['NIFTY 50']['cagr']:+.1f}% for NIFTY.")
    else:
        say(rep, "2. The survivorship-light check on each date's F&O list was not run in this pass.")
    say(rep, f"3. A basket of ten stocks falls hard: {wf_all['top-10 basket'][0]:.1f}% over the whole record (2008), so the "
             f"risk-managed size on the test capital is Rs {risk_amt:,.0f}. The regime filter (not graded) gave "
             f"{soos['basket + his filter (half when DOWN)']['cagr']:+.1f}% a year out of sample (half when DOWN) and "
             f"{soos['basket + step-out (none when DOWN)']['cagr']:+.1f}% (step-out), against {cagr:+.1f}% without it.")
    say(rep, "Before any money goes in: the F&O-list version is now seen data, so the project's own rule asks for a registered re-test "
             "on data it has not seen, which in practice means paper-trading it forward from the next quarter end.")
    if verdict == "FAIL":
        rep.h("Post-mortem (three lines)")
        failed = [n for n, g in (("gate 1 (beat all stocks by 2 luck-wobbles)", g1), ("gate 2 (beat NIFTY by 2 luck-wobbles)", g2),
                                 ("gate 3 (fall no worse than NIFTY)", g3)) if not g]
        say(rep, f"Assumption tested: ranking {C.shape[1]} large Indian stocks by 12-1 momentum each quarter picks ten that beat the market after "
                 f"delivery cost. What failed: {'; '.join(failed)}.")
        say(rep, f"Data: survivor-list prices to {C.index.max().date()}, {soos['top-10 basket']['n']} out-of-sample quarters; 28 quarters "
                 f"is a short record, so a real but modest edge could hide inside the luck-wobble.")
        say(rep, "Nothing here was tuned. A new idea needs its own registered row on data it has not seen.")

    if a.save:
        both = [tab.assign(universe="graded: data/stocks 2001-2021")]
        if B is not None:
            both.append(B["tab"].assign(universe="beside, not graded: F&O list + eod2 2019-2026"))
        out = pd.concat(both, ignore_index=True)
        out.insert(0, "universe", out.pop("universe"))
        for c in BOOKS:
            out = out.rename(columns={c: f"{c} net %" if c != "NIFTY 50" else "NIFTY 50 % (no cost)"})
        p = ROOT / "results" / "44_quarters.csv"
        out.to_csv(p, index=False, float_format="%.4f")
        print(f"[saved {p.relative_to(ROOT)}]")
    rep.text(f"\nRuntime {time.perf_counter() - t_run:.1f} s. Deterministic: no random numbers used. Quarter-by-quarter books and the "
             f"names held: results/44_quarters.csv.")
    path = rep.save()
