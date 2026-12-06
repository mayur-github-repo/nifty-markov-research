"""
Step 85 - the Medallion-shaped weekly reversal in single-stock futures, concentrated to a retail size.

ROADMAP ROW 85, AS REGISTERED 2026-10-15 (held verbatim in ROW85 below; the report prints it and checks it against
research/roadmap.md)

THE RULE AS CODED (this header and the code were written before any stock return was ranked for row 85)
    calendar    NIFTY 50's trading days from 76_weekly_otm_selling.load_close() (the Kaggle daily file to 2026-05-19,
                Yahoo after; identical to eod2's market tracker on every common day), cut at 2026-09-25, the last eod2 day.
    signal day  the week's last trading day: in every Monday-to-Friday week, Friday, or the last earlier weekday that
                traded when Friday was a holiday. The 19 weekend special sessions since 2010 (muhurat, budget day, the
                2024 disaster-recovery sessions) are trading days inside look-backs and holds but never signal days.
    universe    TEST: the symbols on data/options/fo_stock_symbols_by_date.csv for the signal day (the nearest earlier
                listed date within 10 days if the day has no rows; all 400 TEST signal days have rows, so it never
                applies). Each symbol is matched to its eod2 file through eod2's ISIN history (isin_symbol_map.json) as
                row 20 did, but on the signal day: the ISIN carrying that symbol that day (30 days' tolerance, as row
                23), then that ISIN's latest symbol, which names the file; a name with no file is counted, not replaced.
                TRAIN: the names with futures on 2021-12-31 (data/fo_stocks_2021-12-31.csv) through row 20's own
                resolve_universe(); SURVIVORSHIP-BIASED: it is a list of names that survived to 2021.
    eligible    a name is ranked on signal day t only if it has a close on t and on t-5 (five trading days earlier on
                the calendar), at least 260 closes on or before t in its eod2 file, and no move between consecutive
                closes inside (t-5, t] above +100% or below -50%.
    rank        by the 5-day return close(t) / close(t-5) - 1; ties broken by file name. BUY the 3 lowest, SELL the
                3 highest; reported only: BUY 10 / SELL 10. A week with fewer than 6 (20) eligible names is skipped.
    hold        from the close of t to the close of the next signal day t'. If a held name has no close on t', the
                last close in (t, t'] is used (a contract on a stock that stopped trading settles at its last price);
                with no close at all in (t, t'], the leg is dropped. Both are counted.
    book        equal rupee notional in every leg; a long leg earns the stock's simple return, a short leg minus it;
                the book's return is the average over its legs minus the cost, as a percent of the gross notional
                (the sum of the legs). Rupees are quoted for Rs 1 lakh in each leg (a Rs 6 lakh book).
    cost        costs.futures_round_trip(notional) on every leg every week (The discount broker, brokerage nil, so the percent does
                not depend on size), plus a STATED 0.05% of notional per leg round trip for the bid-ask spread. A name
                kept from one week to the next still pays a full round trip (the registered rule rebuilds the book each
                week). No roll cost: a book opened in expiry week is opened in the next month's contract.
    carry       not charged. A futures price drifts down towards the share price by about the interest rate over a
                week; the long legs lose that and the short legs gain it, so on equal notional it cancels.
    gate        TEST (signal days 2019-02-01 to 2026-09-30) weekly book return after cost above zero with t above 2,
                AND TRAIN (signal days 2012-01-01 to 2018-12-31) above zero. t = mean / (sd / sqrt(n)) over the weeks,
                which do not overlap. Signal weeks in January 2019 belong to neither period.
    regime      reported only, row 41's split: DOWN when NIFTY's official close on the trading day before t is below
                its 200-day average, UP when at or above it.
    break-even  the cost per leg round trip, in percent of notional, at which TEST's average after cost would be zero.

DATA HYGIENE (row 20's, applied before ranking)  a day with zero volume, a non-positive price, a high below the low, or
    an open or close outside the day's range is blanked. Row 20's Rs 10 price floor is NOT applied (row 85 does not
    register it); low-priced names are named as a limit in the report instead.

HOLD-WEEK JUMPS  a held name's move beyond +100% / -50% inside its hold is kept (a collapse is a real futures loss)
    and listed in the report.

KNOWN LIMITS  eod2 closes are not adjusted for dividends; a future does not fall on the ex-date, so a leg's return is
    off by the dividend in a week a held name goes ex-dividend (small, and roughly cancelling between the two sides).
    The official close is NSE's last-30-minute average, not a price one can trade at exactly. Some symbols on the
    per-date list have no eod2 file (merged or delisted); they are counted and named in the report.

AMENDED AT REVIEW (after the first run, 2026-10-15; the pre-commitment above is left as written)
    The first run kept every move inside a hold, as pre-committed for collapses. Two held legs then carried a one-day fall
    that is not a price move at all but a demerger that eod2 did not adjust, although the registered data cell says
    "adjusted closes" and the exchange adjusts open futures for a demerger: ADANIENT 2015-06-03 (-82.8%; row 20 already
    found it unadjusted; ADANITRANS, a new ISIN, lists in eod2 from 2015-07-31) and TMPV (Tata Motors) 2025-10-14 (-40.2%;
    TMCV, a new ISIN, lists from 2025-11-12). CRITERION: a single-day fall that is an unadjusted demerger in eod2, shown on
    disk by a new company under a new ISIN listing within weeks of the ex-date, or already found unadjusted by row 20.
    FIX: each such file's closes before the ex-date are multiplied by that day's close ratio, as an adjusted close would
    be, so the day reads as a zero move; this also clears the fake fall from the next weeks' five-day ranking (TMPV would
    otherwise be bought again on 2025-10-17) and lets ADANIENT be ranked on 2015-06-05 and 2015-06-12 (the split check had
    skipped it). Graded figures use the fix; the figures as first computed are printed beside them. Smaller unadjusted
    demergers or special dividends may remain (two ambiguous gap-downs, PFIZER 2013-12-05 and NAVINFLUOR 2012-06-07, sit in
    the 10-name book only and are left in and named).

Run:
  .venv/bin/python 85_stock_futures_reversal.py --check   (counts only: calendar, list, mapping, eligibility; no return)
  .venv/bin/python 85_stock_futures_reversal.py           (prints the report)
  .venv/bin/python 85_stock_futures_reversal.py --save    (also writes results/85_stock_futures_reversal.md and
                                                           results/85_weeks.csv)
"""
import argparse
import importlib.util
import json
import textwrap
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from scipy.stats import t as tdist

import costs
from mclib import CAPITAL, DD_LIMIT, MARGIN_PCT, Report, of, worst_run_rs

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
DAILY = DATA / "eod2_data" / "daily"
ISIN_MAP = DATA / "eod2_data" / "isin_symbol_map.json"
FO_BY_DATE = DATA / "options" / "fo_stock_symbols_by_date.csv"
NAME = "85_stock_futures_reversal"
WEEKS_CSV = RESULTS / "85_weeks.csv"

DATA_END = pd.Timestamp("2026-09-25")
TRAIN_FROM, TRAIN_TO = pd.Timestamp("2012-01-01"), pd.Timestamp("2018-12-31")
TEST_FROM, TEST_TO = pd.Timestamp("2019-02-01"), pd.Timestamp("2026-09-30")
SINCE = pd.Timestamp("2024-01-01")
LOOKBACK = 5
MIN_HISTORY = 260
UP_LIMIT, DOWN_LIMIT = 1.00, -0.50          # simple daily moves: over +100% or under -50%
K_MAIN, K_WIDE = 3, 10
SPREAD_PCT = 0.05                           # STATED bid-ask spread, % of notional per leg round trip
# AMENDED AT REVIEW: unadjusted demergers in eod2 (file, ex-date, evidence on disk)
DEMERGERS = [("adanient.csv", "2015-06-03", "row 20 found it unadjusted; ADANITRANS (new ISIN) lists from 2015-07-31"),
             ("tmpv.csv", "2025-10-14", "Tata Motors' demerger; TMCV (new ISIN) lists from 2025-11-12")]
AMBIGUOUS = {("PFIZER", "2013-12-05"), ("NAVINFLUOR", "2012-06-07")}
LAKH = 100_000
LIST_TOLERANCE = pd.Timedelta(days=10)
SYMBOL_TOLERANCE = pd.Timedelta(days=30)
MA = 200
MIN_CONTRACT_RS = 1_500_000                 # web-reported minimum contract value of a stock future since late 2024
WRAP = 140
STAT_PCT = costs.futures_round_trip(LAKH) / LAKH * 100
LEG_COST_PCT = STAT_PCT + SPREAD_PCT        # % of notional per leg round trip, every leg, every week

ROW85 = ("| 85 | THE MEDALLION-SHAPED WEEKLY REVERSAL IN SINGLE-STOCK FUTURES, concentrated to a retail size (row 38 "
         "adapted; registered 2026-10-15 at the owner's request, before any stock return was ranked for it) | every Friday "
         "close (the week's last trading day): rank the stocks that have NSE futures that day by their return over the "
         "previous 5 trading days; BUY the 3 worst and SELL the 3 best through futures, equal rupee notional, hold to the "
         "next week's last trading day close; skip a stock with fewer than 260 days of history or a split-sized move (over "
         "+100% or under -50% in a day) in the 5 days. Reported, not graded: the same with the 10 worst and best; NIFTY "
         "below its 200-day average against above (row 41's split) | data/eod2_data/daily (adjusted closes, to "
         "2026-09-25); universe from data/options/fo_stock_symbols_by_date.csv where it has the date, else the F&O list "
         "of 2021-12-31 (row 20, survivorship-biased, labelled) | TRAIN 2012-2018 (2021-12-31 list), TEST 2019-02 to "
         "2026-09 (per-date list) | costs.futures_round_trip on each leg plus a STATED 0.05% of notional spread per leg "
         "round trip, break-even reported | TEST weekly book return after cost above zero with t above 2 AND TRAIN above "
         "zero; the test capital feasibility (stock futures' minimum contract value against margin) reported plainly | not "
         "run | REGISTERED (2026-10-15), running |")


# ----------------------------------------------------------------------------- small helpers
def load_mod(name, fname):
    """Import one of the existing step scripts read-only (their file names start with a digit)."""
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def registered_row_check() -> str:
    line = next((l for l in (ROOT / "research" / "roadmap.md").read_text().splitlines() if l.startswith("| 85 |")), None)
    if line is None:
        return "roadmap row 85 was not found in research/roadmap.md"
    return ("it matches the roadmap's row 85 word for word" if line.strip() == ROW85.strip()
            else "it DIFFERS from the roadmap's current row 85 (the roadmap may have been updated after this run)")


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def rsf(x) -> str:
    return f"{x:+,.0f}" if np.isfinite(x) else "n/a"


def pct(x, d=3) -> str:
    return f"{x:+.{d}f}%" if np.isfinite(x) else "n/a"


def pfmt(p) -> str:
    if not np.isfinite(p):
        return "n/a"
    return "below 0.001" if p < 0.001 else f"{p:.3f}"


# ----------------------------------------------------------------------------- calendar and regime
def calendar_and_regime(m76):
    close = m76.load_close()
    cal = close.index[close.index <= DATA_END]
    sma = close.rolling(MA).mean()
    reg = pd.Series(np.where(close < sma, "DOWN", "UP"), index=close.index).where(sma.notna())
    return cal, reg.shift(1)          # a signal on day t reads the regime of the trading day before it (row 41)


def signal_days(cal: pd.DatetimeIndex) -> pd.DatetimeIndex:
    wk = cal[cal.weekday < 5]
    s = pd.Series(wk, index=wk)
    return pd.DatetimeIndex(s.groupby(wk.to_period("W-FRI")).max().values)


# ----------------------------------------------------------------------------- universe
class Mapper:
    """A list symbol on a date -> its eod2 file, through eod2's ISIN history (symbol names only, never a price)."""
    def __init__(self):
        hist = json.loads(ISIN_MAP.read_text())["isin2hist"]
        self.by_sym = defaultdict(list)
        for isin, h in hist.items():
            for e in h:
                self.by_sym[e["symbol"]].append((isin, pd.Timestamp(e["from_date"]), pd.Timestamp(e["to_date"]),
                                                 h[-1]["symbol"]))
        self.cache = {}

    def file_for(self, sym: str, d: pd.Timestamp):
        key = (sym, d)
        if key in self.cache:
            return self.cache[key]
        ent = self.by_sym.get(sym, [])
        act = [x for x in ent if x[1] <= d <= x[2]]
        if not act:
            act = [x for x in ent if x[1] - SYMBOL_TOLERANCE <= d <= x[2] + SYMBOL_TOLERANCE]
            act.sort(key=lambda x: min(abs((d - x[1]).days), abs((d - x[2]).days)))
        out = None
        if act:
            for _, _, _, last in act:
                p = DAILY / f"{last.lower()}.csv"
                if p.exists():
                    out = p.name
                    break
        else:
            p = DAILY / f"{sym.lower()}.csv"
            if p.exists():
                out = p.name
        self.cache[key] = out
        return out


def test_lists():
    fo = pd.read_csv(FO_BY_DATE)
    fo["date"] = pd.to_datetime(fo["date"])
    by_date = {d: sorted(set(g)) for d, g in fo.groupby("date")["symbol"]}
    return by_date, pd.DatetimeIndex(sorted(by_date))


# ----------------------------------------------------------------------------- prices
def load_file(fname: str, cal: pd.DatetimeIndex):
    df = pd.read_csv(DAILY / fname, usecols=["Date", "Open", "High", "Low", "Close", "Volume"])
    df["Date"] = pd.to_datetime(df["Date"].astype(str).str[:10])
    dup = int(df["Date"].duplicated().sum())
    df = df.drop_duplicates("Date", keep="last").set_index("Date").sort_index()
    df = df[df.index <= DATA_END]
    px = df[["Open", "High", "Low", "Close"]].astype(float)
    bad = ((df["Volume"].fillna(0) <= 0) | (px <= 0).any(axis=1) | (px["High"] < px["Low"])
           | (px["Open"] > px["High"] * (1 + 1e-9)) | (px["Open"] < px["Low"] * (1 - 1e-9))
           | (px["Close"] > px["High"] * (1 + 1e-9)) | (px["Close"] < px["Low"] * (1 - 1e-9)))
    c = px["Close"].where(~bad)
    off = ~c.index.isin(cal)
    info = {"blanked": int(bad.sum()), "off_calendar": int(off.sum()), "duplicates": dup}
    return c[~off].reindex(cal).to_numpy(), info


# ----------------------------------------------------------------------------- the build
def build(amend: bool = True):
    m76 = load_mod("m76", "76_weekly_otm_selling.py")
    m20 = load_mod("m20", "20_stock_screen.py")
    cal, reg_prev = calendar_and_regime(m76)
    sig = signal_days(cal)
    pos = {d: i for i, d in enumerate(cal)}

    # TRAIN universe: the 2021-12-31 list through row 20's matching
    fo21 = m20.load_fo_list()
    u21 = m20.resolve_universe(fo21)
    train_files = sorted(set(u21.loc[u21["eod2_file"] != "", "eod2_file"]))
    train_missing = u21.loc[u21["eod2_file"] == "", ["symbol", "match"]]

    # TEST universe: the per-date list on each signal day
    by_date, ldates = test_lists()
    mapper = Mapper()
    weeks = []
    for k, t in enumerate(sig[:-1]):
        t2 = sig[k + 1]
        if TRAIN_FROM <= t <= TRAIN_TO:
            period = "TRAIN"
        elif TEST_FROM <= t <= TEST_TO:
            period = "TEST"
        else:
            continue
        w = {"period": period, "signal": t, "exit": t2, "regime": reg_prev.get(t, None)}
        if period == "TRAIN":
            w.update(list_date=pd.Timestamp("2021-12-31"), list_source="2021-12-31 list (survivorship-biased)",
                     listed=len(fo21), files=train_files, missing=list(train_missing["symbol"]))
        else:
            p = ldates.searchsorted(t, side="right") - 1
            if p < 0 or t - ldates[p] > LIST_TOLERANCE:
                w.update(list_date=None, list_source="none within 10 days", listed=0, files=[], missing=[])
            else:
                syms = by_date[ldates[p]]
                files, missing = [], []
                for s in syms:
                    f = mapper.file_for(s, t)
                    (files.append(f) if f else missing.append(s))
                w.update(list_date=ldates[p], list_source="per-date list" + ("" if ldates[p] == t else " (earlier date)"),
                         listed=len(syms), files=sorted(set(files)), missing=missing)
        weeks.append(w)
    last_signal_untraded = sig[-1]

    files = sorted({f for w in weeks for f in w["files"]})
    col = {f: j for j, f in enumerate(files)}
    C = np.full((len(cal), len(files)), np.nan)
    hyg = {}
    for f in files:
        C[:, col[f]], hyg[f] = load_file(f, cal)
    adjusted = []
    if amend:                                          # AMENDED AT REVIEW: back-adjust unadjusted demergers
        for f, day, _ in DEMERGERS:
            if f not in col:
                continue
            j, i = col[f], pos[pd.Timestamp(day)]
            prev = np.flatnonzero(np.isfinite(C[:i, j]))
            assert np.isfinite(C[i, j]) and len(prev), f"{f} {day}: no closes to adjust"
            ratio = C[i, j] / C[prev[-1], j]
            C[:i, j] *= ratio
            adjusted.append((f[:-4].upper(), day, (ratio - 1) * 100))
    valid = np.isfinite(C)
    H = np.cumsum(valid, axis=0)
    M = np.full(C.shape, np.nan)                       # move since the previous valid close
    for j in range(C.shape[1]):
        idx = np.flatnonzero(valid[:, j])
        if len(idx) > 1:
            M[idx[1:], j] = C[idx[1:], j] / C[idx[:-1], j] - 1
    J = np.nan_to_num((M > UP_LIMIT) | (M < DOWN_LIMIT), nan=False).astype(int)
    CJ = np.cumsum(J, axis=0)
    names = np.array([f[:-4].upper() for f in files])
    return dict(cal=cal, pos=pos, sig=sig, weeks=weeks, files=files, col=col, C=C, valid=valid, H=H, M=M, J=J, CJ=CJ,
                names=names, hyg=hyg, train_missing=train_missing, last_signal_untraded=last_signal_untraded,
                fo21=fo21, u21=u21, adjusted=adjusted)


def eligibility(B, w):
    """The registered filters on signal day t. Returns the eligible column indices, their 5-day returns, and counts."""
    i = B["pos"][w["signal"]]
    i5 = i - LOOKBACK
    cols = np.array([B["col"][f] for f in w["files"]], dtype=int)
    v, H, CJ, C = B["valid"], B["H"], B["CJ"], B["C"]
    no_t = ~v[i, cols]
    no_t5 = ~no_t & ~v[i5, cols]
    short = ~no_t & ~no_t5 & (H[i, cols] < MIN_HISTORY)
    jump = ~no_t & ~no_t5 & ~short & ((CJ[i, cols] - CJ[i5, cols]) > 0)
    ok = ~(no_t | no_t5 | short | jump)
    e = cols[ok]
    r5 = C[i, e] / C[i5, e] - 1
    counts = {"no_close_t": int(no_t.sum()), "no_close_t5": int(no_t5.sum()), "short_history": int(short.sum()),
              "split_sized_move": int(jump.sum()), "eligible": int(ok.sum())}
    return e, r5, counts


def pick(B, e, r5, k):
    order = np.lexsort((B["names"][e], r5))
    return e[order[:k]], e[order[-k:]]


def hold_leg(B, j, i, ie):
    """Exit price of column j for a hold from row i to row ie, and how it was found."""
    C, v = B["C"], B["valid"]
    if v[ie, j]:
        return C[ie, j], "normal"
    idx = np.flatnonzero(v[i + 1:ie + 1, j])
    if len(idx):
        return C[i + 1 + idx[-1], j], "fallback"
    return np.nan, "dropped"


def run_book(B, k):
    rows, jumps, legs_info = [], [], {"normal": 0, "fallback": 0, "dropped": 0}
    fallback_list, dropped_list = [], []
    for w in B["weeks"]:
        e, r5, cnt = eligibility(B, w)
        base = {"period": w["period"], "signal": w["signal"].date(), "exit": w["exit"].date(), "regime": w["regime"],
                "list_date": w["list_date"].date() if w["list_date"] is not None else None, "listed": w["listed"],
                "with_data": len(w["files"]), **cnt}
        if len(e) < 2 * k:
            rows.append({**base, "traded": False})
            continue
        i, ie = B["pos"][w["signal"]], B["pos"][w["exit"]]
        lo, hi = pick(B, e, r5, k)
        contrib, desc_long, desc_short = [], [], []
        for side, group, sign in (("BUY", lo, 1.0), ("SELL", hi, -1.0)):
            for j in group:
                px, how = hold_leg(B, j, i, ie)
                legs_info[how] += 1
                nm = B["names"][j]
                if how == "fallback":
                    fallback_list.append((w["signal"].date(), nm, side))
                if how == "dropped":
                    dropped_list.append((w["signal"].date(), nm, side))
                r = px / B["C"][i, j] - 1 if np.isfinite(px) else np.nan
                if np.isfinite(r):
                    contrib.append(sign * r)
                if B["CJ"][ie, j] - B["CJ"][i, j] > 0:
                    for jj in np.flatnonzero(B["J"][i + 1:ie + 1, j]):
                        jumps.append((w["signal"].date(), nm, side, B["cal"][i + 1 + jj].date(),
                                      B["M"][i + 1 + jj, j] * 100))
                txt = f"{nm} {r * 100:+.2f}" if np.isfinite(r) else f"{nm} n/a"
                (desc_long if side == "BUY" else desc_short).append(txt)
        n_valid = len(contrib)
        net_pct = (np.mean(contrib) * 100 - LEG_COST_PCT) if n_valid else np.nan
        rows.append({**base, "traded": True, "legs": n_valid, "book_after_cost_pct": net_pct,
                     "rs_week_1lakh_a_leg": net_pct / 100 * n_valid * LAKH if n_valid else np.nan,
                     "buy_legs_stock_return_pct": "; ".join(desc_long),
                     "sell_legs_stock_return_pct": "; ".join(desc_short)})
    df = pd.DataFrame(rows)
    return df, jumps, legs_info, fallback_list, dropped_list


# ----------------------------------------------------------------------------- statistics
def stats(df) -> dict:
    x = df["book_after_cost_pct"].to_numpy(float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 2:
        return {"n": n, "mean": np.nan, "sd": np.nan, "t": np.nan, "p": np.nan, "win": 0, "rs_mean": np.nan,
                "rs_total": np.nan, "worst_rs": np.nan, "worst_date": None, "worst_run": np.nan, "best_rs": np.nan}
    m, sd = x.mean(), x.std(ddof=1)
    t = m / (sd / np.sqrt(n)) if sd > 0 else np.nan
    rsw = df["rs_week_1lakh_a_leg"].to_numpy(float)
    rsw = rsw[np.isfinite(rsw)]
    wi = int(np.argmin(df["rs_week_1lakh_a_leg"].to_numpy(float)))
    return {"n": n, "mean": m, "sd": sd, "t": t, "p": 2 * tdist.sf(abs(t), n - 1), "win": int((x > 0).sum()),
            "rs_mean": rsw.mean(), "rs_total": rsw.sum(), "worst_rs": rsw.min(),
            "worst_date": df.iloc[wi]["signal"], "worst_run": worst_run_rs(rsw), "best_rs": rsw.max()}


def gap(down, up) -> dict:
    a, b = down.to_numpy(float), up.to_numpy(float)
    if len(a) < 2 or len(b) < 2:
        return {"gap": np.nan, "se": np.nan, "z": np.nan, "p": np.nan}
    g = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    z = g / se
    return {"gap": g, "se": se, "z": z, "p": 2 * norm.sf(abs(z))}


# ----------------------------------------------------------------------------- the --check mode
def check(B):
    print(f"calendar {B['cal'][0].date()} .. {B['cal'][-1].date()} ({len(B['cal'])} days); signal days {len(B['sig'])}; "
          f"last signal (untraded, no exit) {B['last_signal_untraded'].date()}")
    wk = pd.DataFrame([{k: w[k] for k in ("period", "signal", "list_source", "listed")} | {"with_data": len(w["files"]),
                        "missing": len(w["missing"])} for w in B["weeks"]])
    print(wk.groupby("period").agg(weeks=("signal", "size"), first=("signal", "min"), last=("signal", "max"),
                                   listed=("listed", "mean"), with_data=("with_data", "mean"), missing=("missing", "mean")))
    print(wk.groupby(["period", "list_source"]).size())
    print("weekday of signal days:", wk["signal"].dt.weekday.value_counts().sort_index().to_dict())
    print("TRAIN list names with no eod2 file:", list(B["train_missing"]["symbol"]))
    miss = sorted({s for w in B["weeks"] if w["period"] == "TEST" for s in w["missing"]})
    print("TEST list symbols with no eod2 file:", miss)
    hy = pd.DataFrame(B["hyg"]).T
    print("files loaded", len(B["files"]), "| days blanked by hygiene", int(hy["blanked"].sum()),
          "| eod2 rows off the NIFTY calendar", int(hy["off_calendar"].sum()), "| duplicate dates", int(hy["duplicates"].sum()))
    rows = []
    for w in B["weeks"]:
        e, r5, cnt = eligibility(B, w)
        rows.append({"period": w["period"], **cnt})
    print(pd.DataFrame(rows).groupby("period").mean().round(2))
    print(pd.DataFrame(rows).groupby("period")["eligible"].agg(["min", "max"]))
    for k in (K_MAIN, K_WIDE):
        legs = {"normal": 0, "fallback": 0, "dropped": 0}
        skipped = 0
        for w in B["weeks"]:
            e, r5, cnt = eligibility(B, w)
            if len(e) < 2 * k:
                skipped += 1
                continue
            i, ie = B["pos"][w["signal"]], B["pos"][w["exit"]]
            lo, hi = pick(B, e, r5, k)
            for j in np.r_[lo, hi]:
                legs[hold_leg(B, j, i, ie)[1]] += 1
        print(f"book {k}+{k}: weeks skipped for too few names {skipped}; legs {legs}")
    print(f"cost per leg round trip: statutory {STAT_PCT:.4f}% + stated spread {SPREAD_PCT:.2f}% = {LEG_COST_PCT:.4f}%")
    print("registered row:", registered_row_check())


# ----------------------------------------------------------------------------- the report
def year_table(df):
    out = []
    t = df[df["traded"]]
    for y, g in t.groupby(pd.to_datetime(t["signal"]).dt.year):
        s = stats(g)
        out.append({"year": int(y), "period": g["period"].iloc[0], "weeks": s["n"],
                    "names ranked, average": f"{g['eligible'].mean():.0f}",
                    "after cost, % a week": pct(s["mean"]), "t": f"{s['t']:+.2f}", "weeks won": of(s["win"], s["n"]),
                    "Rs for the year": rsf(s["rs_total"]), "worst week, Rs": rsf(s["worst_rs"])})
    return pd.DataFrame(out)


def large_moves(B) -> pd.DataFrame:
    """Every single-day move at or beyond -20% / +50% inside a held leg of either book (a scan for unadjusted actions)."""
    found = {}
    for k in (K_MAIN, K_WIDE):
        for w in B["weeks"]:
            e, r5, _ = eligibility(B, w)
            if len(e) < 2 * k:
                continue
            i, ie = B["pos"][w["signal"]], B["pos"][w["exit"]]
            lo, hi = pick(B, e, r5, k)
            for side, g in (("BUY", lo), ("SELL", hi)):
                for j in g:
                    for jj in range(i + 1, ie + 1):
                        mv = B["M"][jj, j]
                        if np.isfinite(mv) and (mv <= -0.20 or mv >= 0.50):
                            key = (B["names"][j], B["cal"][jj].date().isoformat())
                            r = found.setdefault(key, {"name": key[0], "day": key[1], "move": mv * 100, "books": set(),
                                                       "sides": set()})
                            r["books"].add(f"{k}+{k}")
                            r["sides"].add(side)
    return pd.DataFrame(sorted(found.values(), key=lambda r: r["day"]))


def diff_weeks(A, R) -> int:
    a = A.set_index("signal")["book_after_cost_pct"]
    r = R.set_index("signal")["book_after_cost_pct"]
    both = a.index.intersection(r.index)
    d = (a.loc[both] - r.loc[both]).abs()
    return int((d > 1e-9).sum() + (a.loc[both].isna() != r.loc[both].isna()).sum())


def line_row(label, g):
    s = stats(g)
    return {"window": label, "weeks": s["n"], "after cost, % a week": pct(s["mean"]), "t": f"{s['t']:+.2f}",
            "p": pfmt(s["p"]), "weeks won": of(s["win"], s["n"]), "Rs a week": rsf(s["rs_mean"]),
            "worst week, Rs": rsf(s["worst_rs"]), "worst run, Rs": f"-{s['worst_run']:,.0f}"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/85_stock_futures_reversal.md and 85_weeks.csv")
    ap.add_argument("--check", action="store_true", help="counts only: calendar, list, mapping, eligibility; no return")
    args = ap.parse_args()
    B = build(amend=True)
    if args.check:
        check(B)
        return

    D3, J3, L3, F3, X3 = run_book(B, K_MAIN)
    D10, J10, L10, F10, X10 = run_book(B, K_WIDE)
    B0 = build(amend=False)                          # the figures as first computed, before the review amendment
    R3, R10 = run_book(B0, K_MAIN)[0], run_book(B0, K_WIDE)[0]
    big = large_moves(B0)
    T3 = D3[D3["traded"]]
    T10 = D10[D10["traded"]]
    tr3, te3 = T3[T3["period"] == "TRAIN"], T3[T3["period"] == "TEST"]
    tr10, te10 = T10[T10["period"] == "TRAIN"], T10[T10["period"] == "TEST"]
    s_tr, s_te = stats(tr3), stats(te3)
    s_since = stats(te3[pd.to_datetime(te3["signal"]) >= SINCE])
    gate_test = s_te["mean"] > 0 and s_te["t"] > 2
    gate_train = s_tr["mean"] > 0
    passed = gate_test and gate_train
    be_test = s_te["mean"] + LEG_COST_PCT          # every week pays the same cost percent, so this is exact
    be_train = s_tr["mean"] + LEG_COST_PCT

    rep = Report(NAME, "Step 85 - the Medallion-shaped weekly reversal in single-stock futures, concentrated to six names",
                 save=args.save)
    scale = MIN_CONTRACT_RS / LAKH
    margin6 = 2 * K_MAIN * MIN_CONTRACT_RS * MARGIN_PCT / 100
    margin20 = 2 * K_WIDE * MIN_CONTRACT_RS * MARGIN_PCT / 100
    verb = "earns" if s_te["rs_mean"] >= 0 else "loses"
    rep.headline = (f"Is it working after cost? {'YES' if passed else 'NO'}. On TEST the six-name book {verb} about "
                    f"Rs {abs(s_te['rs_mean']):,.0f} a week with Rs 1 lakh a leg (t {s_te['t']:+.2f}), worst run "
                    f"Rs {s_te['worst_run']:,.0f}; six legs need about Rs {margin6 / LAKH:.1f} lakh of margin, more than the test capital.")
    print("\n" + rep.headline)
    rep.text("Terms are explained in plain words in GLOSSARY.md (project root). Every figure here is after cost.")

    # ---- the answer
    rep.h("The answer in plain words")
    why = []
    if not gate_test:
        why.append(f"on TEST the average week is {pct(s_te['mean'])} after cost with t {s_te['t']:+.2f}, "
                   + ("below zero" if s_te["mean"] <= 0 else "above zero but not above the bar of t = 2"))
    if not gate_train:
        why.append(f"on TRAIN the average week is {pct(s_tr['mean'])} after cost, not above zero")
    if passed:
        say(rep, f"The gate is met: TEST {pct(s_te['mean'])} a week after cost with t {s_te['t']:+.2f} (above 2), and TRAIN "
                 f"{pct(s_tr['mean'])} (above zero).")
    else:
        say(rep, "The gate is not met: " + "; and ".join(why) + ".")
    say(rep, "Two held legs whose one-day falls were demergers left unadjusted in the price data were corrected after the first "
             "run (see AMENDED AT REVIEW below); the verdict is the same with or without the correction.")
    say(rep, f"t is how many 'luck wobbles' the average is away from zero (the average divided by its standard error); above 2 "
             f"means luck alone would rarely produce it. Weeks won: TEST {of(s_te['win'], s_te['n'])}, TRAIN "
             f"{of(s_tr['win'], s_tr['n'])}. Since 2024: {pct(s_since['mean'])} a week, t {s_since['t']:+.2f}, "
             f"{of(s_since['win'], s_since['n'])} weeks won.")
    say(rep, f"Even if it worked, the test capital cannot carry it: six stock-futures legs at the minimum contract size of about Rs 15 "
             f"lakh each (web-reported, not checked in this project's data) are about Rs 90 lakh of positions, and at this "
             f"project's margin assumption of {MARGIN_PCT:.0f}% of contract value that is Rs {margin6 / LAKH:.1f} lakh of margin "
             f"before any loss. Both sizes the owner's rules ask for, risk-managed and all-in, are zero books.")

    # ---- the registered row
    rep.h("Pre-registered rule (roadmap row 85, verbatim)")
    rep.text("```\n" + ROW85 + "\n```")
    say(rep, f"Check: the copy above is the one held in 85_stock_futures_reversal.py, and {registered_row_check()}.")
    say(rep, "Plain words. A future is a contract to buy or sell a share later at a price fixed now; it moves rupee for rupee "
             "with the share, so buying one is like owning the share and selling one is like being short the share (gaining "
             "when it falls). Every Friday at the close, the stocks that have futures are ranked by how much they moved over "
             "the last five trading days. The rule buys the three that fell most and sells the three that rose most, the "
             "same rupees in each (equal notional; notional is the full value of the position), and closes all six a week "
             "later. This is short-term reversal: last week's losers tend to bounce and last week's winners tend to give "
             "some back. Holding both sides at once means a market-wide rise or fall mostly cancels out.")

    # ---- choices
    rep.h("Choices the row does not settle, fixed in the script before any return was ranked")
    for t in (
        "Signal day: Friday, or the last earlier weekday that traded when Friday was a holiday. The 19 weekend special "
        "sessions since 2010 (muhurat, budget day, the 2024 back-up-site sessions) count as trading days inside a look-back "
        "or a hold but are never signal days.",
        "Five trading days back means five rows back on NIFTY's trading calendar. A stock needs a close on both days; a "
        "missing close in between is skipped over, and the split check looks at every move between consecutive closes.",
        "260 days of history means 260 closes on or before the signal day in the stock's eod2 file.",
        "Ties in the ranking are broken by name. A week with fewer than 6 eligible names (20 for the 10-name book) is skipped. "
        "The five signal weeks of January 2019 belong to neither period (TRAIN ends 2018-12-31, TEST starts 2019-02-01).",
        "Exit at the next signal day's close. If a held stock has no close that day, its last close inside the week is used "
        "(a contract on a stock that stops trading settles at its last price); with no close at all, the leg is dropped. "
        "A held stock's move beyond +100% or -50% inside the week is kept, because a collapse is a real loss, and listed.",
        "Every leg pays a full round trip every week, even a name that stays in the book; the registered rule rebuilds the "
        "book weekly. No roll cost: in expiry week the book is opened in the next month's contract.",
        "Carry (a future sits above the share price by about the interest rate and drifts down to it) is not charged: on equal "
        "notional the long legs lose it and the short legs gain it, so it cancels.",
        "Data hygiene from row 20: a day with zero volume, a non-positive price, or an open or close outside the day's range "
        "is blanked. Row 20's Rs 10 price floor is not applied, because row 85 does not register it.",
        "Regime, as row 41: DOWN when NIFTY's official close on the trading day before the signal is below its 200-day "
        "average, UP otherwise; NIFTY closes from 76_weekly_otm_selling.load_close().",
    ):
        say(rep, "- " + t)
    RT3 = R3[R3["traded"]]
    r_tr, r_te = stats(RT3[RT3["period"] == "TRAIN"]), stats(RT3[RT3["period"] == "TEST"])
    n_diff3, n_diff10 = diff_weeks(D3, R3), diff_weeks(D10, R10)
    rep.h("AMENDED AT REVIEW (after the first run)")
    say(rep, "The first run kept every move inside a hold, as pre-committed above, because a collapse is a real loss. Two held "
             "legs then turned out to carry a one-day fall that is not a price move but a demerger (a company splitting off a "
             "business into a new listed company, with shareholders receiving its shares) that eod2 did not adjust, although "
             "the registered data cell says 'adjusted closes' and the exchange adjusts open futures for a demerger, so no "
             "futures holder lost that money:")
    for name, day, move in B["adjusted"]:
        ev = next(e for f, d, e in DEMERGERS if d == day)
        say(rep, f"- {name} {day}: {move:+.1f}% in one day; {ev}.")
    say(rep, "Criterion: a single-day fall that is an unadjusted demerger in eod2, shown on disk by a new company under a new "
             "ISIN (the share's ID number) listing within weeks of the ex-date, or already found unadjusted by row 20. Fix: "
             "that stock's closes before the ex-date are multiplied by the day's close ratio, as an adjusted close would be, so "
             "the day reads as a zero move. This also removes the fake fall from the next weeks' five-day ranking (TMPV would "
             "otherwise have been bought again on 2025-10-17) and lets ADANIENT be ranked on 2015-06-05 and 2015-06-12, which "
             "the split check had skipped. Graded figures below use the fix.")
    say(rep, f"As first computed: TRAIN {pct(r_tr['mean'])} a week (t {r_tr['t']:+.2f}), TEST {pct(r_te['mean'])} a week "
             f"(t {r_te['t']:+.2f}, Rs {r_te['rs_mean']:+,.0f} a week with Rs 1 lakh a leg). Amended: TRAIN {pct(s_tr['mean'])} "
             f"(t {s_tr['t']:+.2f}), TEST {pct(s_te['mean'])} (t {s_te['t']:+.2f}, Rs {s_te['rs_mean']:+,.0f}). The amendment "
             f"changed {n_diff3} weekly books of the six-name book and {n_diff10} of the twenty-name book; the verdict is "
             f"{'the same' if ((r_te['mean'] > 0 and r_te['t'] > 2 and r_tr['mean'] > 0) == passed) else 'DIFFERENT'} "
             f"under both. eod2 does not adjust demergers, so smaller ones may remain uncorrected; on a three-name book that "
             f"touches at most a few legs. The scan of large moves is in the data notes at the end.")

    # ---- cost
    rep.h("Cost")
    say(rep, f"costs.futures_round_trip charges {STAT_PCT:.4f}% of the contract value to open and close one stock-futures leg "
             f"at the discount broker (statutory charges; brokerage is nil, so the percent is the same at any size). The row adds a stated "
             f"{SPREAD_PCT:.2f}% of notional per leg round trip for the bid-ask spread (the gap between the best buying and "
             f"selling price). Total: {LEG_COST_PCT:.4f}% of each leg's value every week. On a Rs 1 lakh leg that is "
             f"Rs {LEG_COST_PCT * 1000:.2f}; on the six-leg book Rs {6 * LEG_COST_PCT * 1000:,.0f} a week.")

    # ---- universe
    rep.h("Universe and data")
    wk = pd.DataFrame([{"period": w["period"], "listed": w["listed"], "with_data": len(w["files"]),
                        "missing": len(w["missing"]), "exact": w["list_date"] is not None and w["list_date"] == w["signal"]}
                       for w in B["weeks"]])
    rows = []
    for per, D in (("TRAIN", D3), ("TEST", D3)):
        d = D[D["period"] == per]
        w = wk[wk["period"] == per]
        rows.append({"period": per, "signal weeks": len(d), "weeks traded (3+3)": int(d["traded"].sum()),
                     "weeks traded (10+10)": int(D10[(D10["period"] == per)]["traded"].sum()),
                     "names on the list, average": f"{w['listed'].mean():.0f}",
                     "names with eod2 prices, average": f"{w['with_data'].mean():.0f}",
                     "names ranked, average": f"{d['eligible'].mean():.0f}",
                     "names ranked, fewest": int(d["eligible"].min()),
                     "list": "2021-12-31 list" if per == "TRAIN" else "per-date list"})
    say(rep, "One row is one period. The columns count signal weeks, weeks the book was traded, and the names behind each week: "
             "on the F&O list (the stocks with futures), with prices in eod2, and finally ranked after the registered filters.")
    rep.table(pd.DataFrame(rows), index=False)
    n_exact = int(wk.loc[wk["period"] == "TEST", "exact"].sum())
    sk3 = D3[~D3["traded"]]
    sk10 = D10[~D10["traded"]]
    skipped_txt = []
    for r in sk3.itertuples():
        i = B["pos"][pd.Timestamp(r.signal)]
        d5 = B["cal"][i - LOOKBACK]
        why5 = (f"its look-back start, {d5.date()}, was a weekend special session that NIFTY's file has and eod2 does not, "
                f"so no stock had a close five trading days back" if d5.weekday() >= 5 and r.no_close_t5 > 0
                else f"{r.eligible} names passed the filters")
        skipped_txt.append(f"{r.signal} ({r.period}): {why5}")
    say(rep, f"What this table says: apart from {len(sk3)} skipped week(s), every week had far more than the six (or twenty) "
             f"names the book needs. On TEST {n_exact} of {int((wk['period'] == 'TEST').sum())} signal days had their own rows "
             f"in the per-date list, so 0 weeks used the 10-day fallback to an earlier list date.")
    if skipped_txt:
        say(rep, "Skipped week(s), six-name book: " + "; ".join(skipped_txt) + f". The twenty-name book skipped {len(sk10)} "
                 f"week(s): {', '.join(str(s) for s in sk10['signal'])}. eod2 also lacks the muhurat sessions of 2019-10-27 "
                 f"and 2020-11-14; where such a day falls inside a look-back the five-day return simply spans it.")
    cnt = D3.groupby("period")[["no_close_t", "no_close_t5", "short_history", "split_sized_move"]].mean()
    say(rep, "Names with prices but not ranked, average per week (TRAIN / TEST): no close on the signal day "
             f"{cnt.loc['TRAIN', 'no_close_t']:.1f} / {cnt.loc['TEST', 'no_close_t']:.1f}; no close five days earlier "
             f"{cnt.loc['TRAIN', 'no_close_t5']:.1f} / {cnt.loc['TEST', 'no_close_t5']:.1f}; under 260 days of history "
             f"{cnt.loc['TRAIN', 'short_history']:.1f} / {cnt.loc['TEST', 'short_history']:.1f}; a split-sized move in the "
             f"five days {cnt.loc['TRAIN', 'split_sized_move']:.2f} / {cnt.loc['TEST', 'split_sized_move']:.2f}.")
    miss = sorted({s for w in B["weeks"] if w["period"] == "TEST" for s in w["missing"]})
    slots = sum(len(w["missing"]) for w in B["weeks"] if w["period"] == "TEST")
    say(rep, f"Survivorship. TRAIN uses the 197 names that had futures on 2021-12-31 for every week from 2012 to 2018. That list "
             f"is SURVIVORSHIP-BIASED: names that left the F&O list or collapsed before 2021 are not in it, and some names in it "
             f"had no futures yet in 2012. {len(B['train_missing'])} of the 197 have no eod2 file "
             f"({', '.join(B['train_missing']['symbol'])}). TEST uses the list for each day, which is survivorship-free, but "
             f"{len(miss)} of its symbols have no eod2 file, mostly merged or delisted names: {', '.join(miss)}. They fill "
             f"{slots:,} name-weeks of TEST ({slots / max(1, int((wk['period'] == 'TEST').sum())):.1f} a week on average). "
             f"DHFL, JETAIRWAYS and RELCAPITAL are among them; they were well-known collapses of 2019 (general knowledge, not "
             f"checked against data on disk), so the BUY side misses some of the worst losers it would have picked that year.")
    hy = pd.DataFrame(B["hyg"]).T
    say(rep, f"Data: {len(B['files'])} eod2 files; {int(hy['blanked'].sum()):,} stock-days blanked by the hygiene rule across "
             f"their whole history; {int(hy['off_calendar'].sum()):,} eod2 rows fall on days NIFTY did not trade and are "
             f"ignored. Closes are adjusted for splits and bonuses, not for dividends.")

    # ---- the gate
    rep.h("The gate: weekly book return after cost")
    say(rep, "One row is one window of signal weeks for the six-name book (3 bought, 3 sold). Columns: weeks traded; the average "
             "week after cost as a percent of the book's gross notional; t (luck wobbles from zero); p (the chance luck alone "
             "gives a result this far from zero, either way); weeks won k of n; the average week in rupees with Rs 1 lakh in "
             "each leg (a Rs 6 lakh book); the worst single week; and the worst run (the largest fall from a high point of the "
             "running rupee total to a later low). The last two rows are the figures as first computed, before the review "
             "amendment, shown for comparison; they are not graded.")
    g_rows = [line_row("TRAIN 2012-2018", tr3), line_row("TEST 2019-02 to 2026-09", te3),
              line_row("TEST since 2024", te3[pd.to_datetime(te3["signal"]) >= SINCE]),
              line_row("whole record", T3),
              line_row("TRAIN as first computed", RT3[RT3["period"] == "TRAIN"]),
              line_row("TEST as first computed", RT3[RT3["period"] == "TEST"])]
    rep.table(pd.DataFrame(g_rows), index=False)
    say(rep, f"What this table says: TEST {pct(s_te['mean'])} a week with t {s_te['t']:+.2f} "
             f"({'above' if s_te['t'] > 2 else 'not above'} 2) and TRAIN {pct(s_tr['mean'])} "
             f"({'above' if s_tr['mean'] > 0 else 'not above'} zero), so the gate is {'MET' if passed else 'NOT MET'}. In "
             f"rupees that is about Rs {s_te['rs_mean']:+,.0f} a week on TEST for a Rs 6 lakh book"
             f"{', no different from zero (t between -1 and +1)' if abs(s_te['t']) < 1 else ''}. The figures as first "
             f"computed {'also fail' if not (r_te['mean'] > 0 and r_te['t'] > 2 and r_tr['mean'] > 0) else 'PASS'} the gate.")

    # ---- break-even
    rep.h("Break-even cost")
    say(rep, f"Break-even is the cost per leg round trip at which the average week would be exactly zero. TEST: "
             f"{be_test:.3f}% of notional per leg; TRAIN: {be_train:.3f}%. This book pays {LEG_COST_PCT:.3f}% "
             f"({STAT_PCT:.3f}% statutory + {SPREAD_PCT:.2f}% stated spread). "
             + (f"On TEST the break-even is {'above' if be_test > LEG_COST_PCT else 'below'} the cost paid, "
                f"by {abs(be_test - LEG_COST_PCT):.3f} points. ")
             + "For comparison, row 37's five-day reversal on cash stocks broke even at 0.143% per round trip.")

    # ---- by year
    rep.h("By year (the six-name book)")
    say(rep, "One row is one calendar year of signal weeks. Columns: the period it belongs to; weeks traded; the average number "
             "of names ranked; the average week after cost; its t; weeks won; the year's total in rupees with Rs 1 lakh in "
             "each leg; and the worst single week.")
    yt = year_table(D3)
    rep.table(yt, index=False)
    pos_years = int((yt["Rs for the year"].str.replace(",", "").astype(float) > 0).sum())
    say(rep, f"What this table says: {pos_years} of {len(yt)} years ended positive after cost. "
             f"Since 2024 the book made {rsf(s_since['rs_total'])} over {s_since['n']} weeks "
             f"({pct(s_since['mean'])} a week, t {s_since['t']:+.2f}).")

    # ---- worst
    rep.h("Worst week and worst run")
    s_all = stats(T3)
    say(rep, f"Worst single week on TEST: Rs {s_te['worst_rs']:+,.0f} with Rs 1 lakh a leg (signal {s_te['worst_date']}); "
             f"on TRAIN Rs {s_tr['worst_rs']:+,.0f} (signal {s_tr['worst_date']}). Best week on TEST Rs {s_te['best_rs']:+,.0f}. "
             f"Worst run: TEST Rs {s_te['worst_run']:,.0f}, TRAIN Rs {s_tr['worst_run']:,.0f}, whole record "
             f"Rs {s_all['worst_run']:,.0f}, all with Rs 1 lakh a leg. At about Rs 15 lakh a leg the TEST worst week is "
             f"Rs {s_te['worst_rs'] * scale:+,.0f} ({abs(s_te['worst_rs']) * scale / CAPITAL * 100:.0f}% of the test capital) and "
             f"the TEST worst run Rs {s_te['worst_run'] * scale:,.0f} ({s_te['worst_run'] * scale / CAPITAL * 100:.0f}%).")
    wl = te3.sort_values("rs_week_1lakh_a_leg").head(3)
    say(rep, "The three worst TEST weeks, with each leg's stock return over the week in percent: "
             + " | ".join(f"{r.signal}: Rs {r.rs_week_1lakh_a_leg:+,.0f}; bought {r.buy_legs_stock_return_pct}; sold "
                          f"{r.sell_legs_stock_return_pct}" for r in wl.itertuples()) + ".")

    # ---- 10 names
    rep.h("The 10 worst and best (reported, not graded)")
    s10_tr, s10_te = stats(tr10), stats(te10)
    s10_since = stats(te10[pd.to_datetime(te10["signal"]) >= SINCE])
    say(rep, "One row is one window for the twenty-name book (10 bought, 10 sold), with the same columns as the gate table. "
             "Rupees are for Rs 1 lakh in each of the 20 legs, a Rs 20 lakh book, so compare percents, not rupees, with the "
             "six-name book.")
    rep.table(pd.DataFrame([line_row("TRAIN 2012-2018", tr10), line_row("TEST 2019-02 to 2026-09", te10),
                            line_row("TEST since 2024", te10[pd.to_datetime(te10["signal"]) >= SINCE]),
                            line_row("whole record", T10)]), index=False)
    say(rep, f"What this table says: the wider book averages {pct(s10_te['mean'])} a week on TEST (t {s10_te['t']:+.2f}) "
             f"and {pct(s10_tr['mean'])} on TRAIN (t {s10_tr['t']:+.2f}), against {pct(s_te['mean'])} and {pct(s_tr['mean'])} "
             f"for the six-name book; since 2024 {pct(s10_since['mean'])} (t {s10_since['t']:+.2f}). Being reported only, it "
             f"cannot change the verdict.")
    say(rep, "One row is one calendar year for the twenty-name book, with the same columns as the six-name year table.")
    rep.table(year_table(D10), index=False)
    say(rep, "What this table says: it shows in which years the wider book made or lost money after cost; it is reported for "
             "comparison only.")

    # ---- regime
    rep.h("Downtrend against uptrend (row 41's split; reported, not graded)")
    say(rep, "One row is one book in one period and one regime. DOWN means NIFTY closed below its 200-day average (the average "
             "of the last 200 closes) on the trading day before the signal; UP means at or above it. Columns: weeks; the "
             "average week after cost; t; weeks won; the average week in rupees with Rs 1 lakh a leg.")
    s_dn = stats(te3[te3["regime"] == "DOWN"])
    rrows, grows = [], []
    for label, D in (("3+3", T3), ("10+10", T10)):
        for per in ("TRAIN", "TEST"):
            d = D[D["period"] == per]
            for regime in ("DOWN", "UP"):
                s = stats(d[d["regime"] == regime])
                rrows.append({"book": label, "period": per, "regime": regime, "weeks": s["n"],
                              "after cost, % a week": pct(s["mean"]), "t": f"{s['t']:+.2f}",
                              "weeks won": of(s["win"], s["n"]), "Rs a week": rsf(s["rs_mean"])})
            gg = gap(d.loc[d["regime"] == "DOWN", "book_after_cost_pct"], d.loc[d["regime"] == "UP", "book_after_cost_pct"])
            grows.append({"book": label, "period": per, "DOWN minus UP, % a week": pct(gg["gap"]),
                          "luck wobble of the gap": f"{gg['se']:.3f}%", "wobbles": f"{gg['z']:+.2f}", "p": pfmt(gg["p"])})
    rr = pd.DataFrame(rrows)
    rep.table(rr, index=False)
    dn_pos = int((rr.loc[rr["regime"] == "DOWN", "after cost, % a week"].str.startswith("+")).sum())
    up_neg = int((rr.loc[rr["regime"] == "UP", "after cost, % a week"].str.startswith("-")).sum())
    say(rep, f"What this table says: the downtrend weeks are positive after cost in {dn_pos} of 4 rows and the uptrend weeks are "
             f"negative in {up_neg} of 4; for the six-name book on TEST that is {pct(s_dn['mean'])} a week in a downtrend "
             f"(t {s_dn['t']:+.2f}) against {pct(stats(te3[te3['regime'] == 'UP'])['mean'])} in an uptrend.")
    say(rep, "One row is one book in one period. The gap is the DOWN average minus the UP average; its luck wobble is the "
             "ordinary two-sample standard error (Welch, as row 41); wobbles = gap / luck wobble; p is two-sided.")
    gdf = pd.DataFrame(grows)
    rep.table(gdf, index=False)
    g3 = {r["period"]: r for r in grows if r["book"] == "3+3"}
    gn = {per: gap(T3.loc[(T3["period"] == per) & (T3["regime"] == "DOWN"), "book_after_cost_pct"],
                   T3.loc[(T3["period"] == per) & (T3["regime"] == "UP"), "book_after_cost_pct"])["gap"]
          for per in ("TRAIN", "TEST")}
    same_dir = np.sign(gn["TRAIN"]) == np.sign(gn["TEST"])
    s_dn = stats(te3[te3["regime"] == "DOWN"])
    say(rep, f"What this table says: for the six-name book the downtrend weeks differ from the uptrend weeks by "
             f"{g3['TRAIN']['DOWN minus UP, % a week']} a week on TRAIN (p {g3['TRAIN']['p']}) and "
             f"{g3['TEST']['DOWN minus UP, % a week']} on TEST (p {g3['TEST']['p']}); "
             f"{'both periods point the same way' if same_dir else 'the two periods point opposite ways'}, and the downtrend "
             f"weeks alone are {pct(s_dn['mean'])} a week on TEST (t {s_dn['t']:+.2f}). Four gaps were looked at, so one of them "
             f"reaching p below 0.05 by luck is not rare. Row 41 found the cash version stronger "
             f"in downtrends; a split found here is reported only and would need its own registered row before anyone acts "
             f"on it.")

    # ---- feasibility
    rep.h("Can the test capital run it? (feasibility; reported, not graded)")
    say(rep, "Minimum size. Since late 2024 a single-stock futures contract must be worth at least about Rs 15 lakh (SEBI's rule "
             "as reported on the web: web-reported, not verified here, as no recent stock F&O bhavcopy is on disk; check it before acting). Lot sizes "
             "are fixed by the exchange for months at a time, so real contracts are usually worth more than the minimum, and "
             "equal rupees in every leg can only be approximated with whole lots.")
    say(rep, f"One row is one book at the minimum contract size of about Rs 15 lakh a leg. Columns: legs; total position value; "
             f"margin at this project's assumption of {MARGIN_PCT:.0f}% of contract value (mclib.MARGIN_PCT); that margin as a "
             f"share of the test capital; and the TEST average week, worst week and worst run at that size.")
    frows = []
    for label, k, s in (("3+3 (registered)", K_MAIN, s_te), ("10+10 (reported only)", K_WIDE, s10_te)):
        legs = 2 * k
        mg = legs * MIN_CONTRACT_RS * MARGIN_PCT / 100
        frows.append({"book": label, "legs": legs, "positions, Rs lakh": f"{legs * MIN_CONTRACT_RS / LAKH:,.0f}",
                      "margin at 13%, Rs lakh": f"{mg / LAKH:.1f}", "margin, % of the test capital": f"{mg / CAPITAL * 100:.0f}",
                      "TEST Rs a week": rsf(s["rs_mean"] * scale), "TEST worst week, Rs": rsf(s["worst_rs"] * scale),
                      "TEST worst run, Rs": f"-{s['worst_run'] * scale:,.0f}",
                      "worst run, % of the test capital": f"{s['worst_run'] * scale / CAPITAL * 100:.0f}"})
    rep.table(pd.DataFrame(frows), index=False)
    say(rep, f"What this table says: the registered six-leg book needs about Rs 90 lakh of positions and Rs {margin6 / LAKH:.1f} "
             f"lakh of margin at {MARGIN_PCT:.0f}%, already more than the whole the test capital before any loss or any buffer; the "
             f"twenty-leg book needs Rs {margin20 / LAKH:.0f} lakh. So the risk-managed size (the most books whose worst run "
             f"stays within {DD_LIMIT * 100:.0f}% of capital) and the all-in size (the most books the margin allows) are both "
             f"zero books on the test capital.")
    say(rep, f"Margin note. The brief for this run put the six legs at roughly Rs 18-20 lakh of margin. At the project's {MARGIN_PCT:.0f}% "
             f"the arithmetic at the minimum contract size is Rs {margin6 / LAKH:.1f} lakh; Rs 18-20 lakh corresponds to about "
             f"20-22% of Rs 90 lakh, or to legs worth about Rs 23-26 lakh each at {MARGIN_PCT:.0f}%. Single-stock margins are "
             f"set stock by stock and were not checked here. Either way the book does not fit the test capital. A smaller book "
             f"(fewer legs, or options instead of futures) would be a different rule and is not tested here.")

    # ---- notes
    rep.h("Data notes")
    say(rep, f"Legs (six-name book): {L3['normal']:,} closed at the next signal day's close, {L3['fallback']} at the stock's last "
             f"close inside the week, {L3['dropped']} dropped for having no close at all after entry."
             + (f" Fallbacks: {', '.join(f'{d} {n} ({s})' for d, n, s in F3)}." if F3 else "")
             + (f" Dropped: {', '.join(f'{d} {n} ({s})' for d, n, s in X3)}." if X3 else ""))
    if J3:
        say(rep, "After the amendment, held stocks that moved beyond +100% or -50% in one day inside their week (kept, as "
                 "pre-committed): " + "; ".join(f"signal {d}, {n} ({s}) {dd} {m:+.1f}%" for d, n, s, dd, m in J3) + ".")
    else:
        say(rep, "After the amendment, no held stock in the six-name book moved beyond +100% or -50% in one day inside its week.")
    if J10:
        say(rep, f"In the twenty-name book {len(J10)} such move(s) occurred inside a hold, kept: "
                 + "; ".join(f"signal {d}, {n} ({s}) {dd} {m:+.1f}%" for d, n, s, dd, m in J10[:10])
                 + ("; and more in 85_weeks.csv" if len(J10) > 10 else "") + ".")
    if len(big):
        corrected = {(n, d) for n, d, _ in B["adjusted"]}

        def verdict(r):
            if (r["name"], r["day"]) in corrected:
                return "unadjusted demerger, corrected"
            if (r["name"], r["day"]) in AMBIGUOUS:
                return "opened far below the previous close on a day NIFTY rose; possibly an unadjusted corporate action; left in"
            return "taken as a real move"
        say(rep, f"Scan for unadjusted corporate actions (as first computed): every one-day move at or beyond -20% or +50% inside a "
                 f"held leg of either book, {len(big)} in all. "
                 + "; ".join(f"{r['name']} {r['day']} {r['move']:+.1f}% ({'/'.join(sorted(r['books']))}, "
                             f"{'/'.join(sorted(r['sides']))}): {verdict(r)}" for _, r in big.iterrows())
                 + ". The moves taken as real are mostly the March 2020 crash days and company news (for example YESBANK, IDEA, "
                   "the 2023 Adani fall); this sorting was done by eye from each day's prices, volume and NIFTY's move, and was "
                   "not checked against exchange notices.")
    say(rep, "Names in this report and the CSV are eod2 file names, which carry each company's latest symbol, so a 2012 week can "
             "show TMPV for the old TATAMOTORS or SHRIRAMFIN for the old SRTRANSFIN (eod2's ISIN history).")
    say(rep, "Limits. The official close is NSE's average of the last 30 minutes, not a price one can trade at exactly. eod2's "
             "closes are not adjusted for dividends, while a future does not fall on the ex-dividend date, so a leg is off by "
             "the dividend in a week its stock goes ex-dividend (small, and it roughly cancels between the bought and sold "
             "sides). Low-priced stocks (a few rupees a share) move in 5-paisa steps that add noise to a five-day return; "
             "row 20's Rs 10 price floor was not applied because row 85 does not register it. The TRAIN list is "
             "survivorship-biased, as labelled above.")

    # ---- files
    rep.h("Files")
    say(rep, "85_stock_futures_reversal.py (this test; --check prints the counts without any return). "
             "results/85_stock_futures_reversal.md (this report). results/85_weeks.csv (one row per signal week and book: "
             "period, regime, names listed, with prices and ranked, the filters' counts, each leg's stock return over the "
             "week, and the book's return after cost in percent and in rupees with Rs 1 lakh a leg; the column run marks the graded "
             "figures and the figures as first computed).")

    path = rep.save()
    if args.save:
        out = pd.concat([D3.assign(book="3+3", run="graded (amended at review)"),
                         D10.assign(book="10+10", run="graded (amended at review)"),
                         R3.assign(book="3+3", run="as first computed"),
                         R10.assign(book="10+10", run="as first computed")], ignore_index=True)
        first = ["run", "book", "period", "signal", "exit", "regime", "traded"]
        out = out[first + [c for c in out.columns if c not in first]]
        out.to_csv(WEEKS_CSV, index=False, float_format="%.6f")
        print(f"[saved {WEEKS_CSV.relative_to(ROOT)}] {len(out)} rows")
    return path


if __name__ == "__main__":
    main()
