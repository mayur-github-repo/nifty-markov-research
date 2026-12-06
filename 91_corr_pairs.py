"""
Step 91 - the owner's correlation-matrix pairs idea as a proper test: pairs picked each month by a fixed rule from past
data only, traded with row 83's rule, sized for the test capital.

ROADMAP ROW 91 (research/roadmap.md, registered 2026-10-17 at the owner's request, before any price was read for it).
The report prints the row verbatim, read from the roadmap at run time. In short:
    FORMATION   at the close of the last NIFTY trading day of each month from 2019-02: the stocks on that day's F&O list
                with at least 230 closes in the 252 trading days ending that day and no corporate-action mark; the
                correlation of daily log returns over those days for every pair; the 10 most correlated pairs, no stock
                twice. GRADED: row 83's eight pairs are passed over (the next pair fills the slot); the version that
                keeps them is reported beside, not graded.
    TRADE       row 83's rule unchanged: z of ln(A/B) against the previous 20 pair-days; in at a close where the size
                of z is 2 or more (sell the rich leg, buy the cheap one, equal rupees), out at the first close where z
                has crossed 0 or at the 10th pair-day. New entries only in the pairs formed at the latest month-end,
                during the next month; open positions run to their own exit.
    BOOK        Rs 7.5 lakh a leg, at most 3 pairs open at once; exits first, then entries by the largest size of z;
                skipped signals counted.
    CORPORATE   a move of more than 25% between a stock's consecutive closes on a day NIFTY's close moves less than 5%
    ACTIONS     marks a corporate action: the stock is dropped from that day on; a position open in it is closed at
                the pair's last pair-day close before that day.
    COST        costs.futures_round_trip on each leg plus a stated 0.03% of notional per leg per round trip (cell 2:
                0.01%, row 83's index figure). Break-even reported.
    GATE        trades closed 2020-01 to 2026-09: profit after cost above zero with t above 2.0 on the monthly profit
                (2.24 for each cell if cell 2 is testable) AND profit on trades closed since 2024-01 above zero.
    CELL 2      BANKNIFTY / FINNIFTY on official daily closes from niftyindices.com or NSE only, testable only if both
                have a close on all but at most 5 of NIFTY's trading days 2021-01-01 to 2026-09-30 (a check on dates
                alone, before any ratio is computed); graded on trades entered from 2021-02-01.

HOW THE RULE IS CODED (choices the row left open, fixed here before any price was read for row 91)
    calendar    NIFTY's trading days from 76_weekly_otm_selling.load_close() (data/NIFTY 50_day.csv to 2026-05-19,
                data/NIFTY 50_yahoo_daily.csv after). Month-ends are taken on that calendar uncut, so September 2026's
                (2026-09-30, after the last eod2 day 2026-09-25) is not a formation. Stock closes come from
                85_stock_futures_reversal.load_file: row 85's hygiene (zero volume, non-positive price, high below low,
                open or close outside the day's range -> blank), eod2 rows off the calendar dropped, cut at
                2026-09-25; read from 2017-01-01 on.
    list, files the F&O list of the formation day, else the nearest earlier listed date within 10 days; each symbol to
                its eod2 file through 85_stock_futures_reversal.Mapper on the formation day; two symbols that resolve
                to one file count once. Names below are eod2 file names in capitals (M&M, BAJAJ-AUTO, ...).
    eligible    at least 230 valid closes in the 252 calendar rows ending on the formation day, and no corporate-action
                mark on or before it.
    returns     r(d) = ln(close(d) / close(d-1)), d-1 the previous NIFTY trading day; missing if either close is. The
                252-day window holds 251 returns (the first day's return would need a close from before the window).
                Correlation: Pearson on the days both returns exist (pandas DataFrame.corr, pairwise).
    selection   pairs with correlation above zero, sorted by correlation (highest first), then by the two names; a pair
                is taken when neither stock is taken yet; an excluded pair is passed over and does not use up its
                stocks. A = the name earlier in the alphabet (z is antisymmetric, so this only sets the labels).
    marks       a move between consecutive valid closes of more than 25% either way, on a calendar day whose NIFTY
                close-to-close move is under 5% either way, looked for from the first row of the first formation's
                252-day window on; the stock's closes from the mark day on are blanked for the rest of the test.
    z           83_pairs.zscores on the pair's own pair-days (both closes valid) from 2017-01-01, whether or not the pair
                is selected; selection only gates new entries.
    one day     in calendar order: (1) a position in a stock that has no close on or after today is closed at the
                pair's last pair-day close (reason "corporate action" if that stock was dropped by a mark, else
                "stopped trading"); the slot frees today. (2) Every open position whose pair has a close today moves
                one pair-day on and exits on row 83's test. (3) Signals: pairs of the governing formation with no
                open position, a close today and a z of size 2 or more. A pair that exited today is skipped and counted
                (row 83's re-entry rule). The others fill the free slots, largest size of z first, ties by pair name;
                the rest are skipped and counted for want of a slot.
    governs     a formation on month m's last trading day governs entries on the trading days of month m+1.
    windows     a trade belongs to the month of its exit. Warm-up = exits 2019-03 to 2019-12 (shown, not graded; no
                TRAIN window). TEST = exits 2020-01 to 2026-09, 81 months, a month with no closed trade counted as
                zero. Since 2024 = exits from 2024-01-01. Trades still open at the end of the data are dropped and
                counted.
    rupees      Rs 7.5 lakh notional a leg. Profit is row 83's formula: short ratio N(1 - A_exit/A_entry) +
                N(B_exit/B_entry - 1), long ratio the mirror; cost per trade 2 x (futures_round_trip(N) + spread x N).
                Cash closes stand in for futures; carry, dividends and rolls are not charged (row 83).
    t           83_pairs.tstat: mean / (sd / sqrt(n)), sd with ddof 1.
    sizes       all-in = the registered book (3 pairs at Rs 7.5 lakh a leg; margin 20% of each leg). Risk-managed =
                the same trades at the largest whole-lakh notional a leg, at most Rs 7.5 lakh, whose worst run on
                record (every closed trade in exit order) is within 20% of the test capital. The discount broker charges no
                brokerage, so cost is a fixed share of notional and rupees scale exactly.
    cell 2      83_pairs.simulate unchanged, with its N_LEG set to Rs 7.5 lakh, on the two official closes (pair-days =
                days both exist), data from 2019-01, entries from 2019-03-01; A = BANKNIFTY. Graded: trades entered
                from 2021-02-01 and closed by 2026-09-30, months 2021-02 to 2026-09 (68). Fetched once with --fetch
                from niftyindices.com's historical-data service, one request per index per calendar year; the raw
                answers are kept in data/row91_indices/raw/.

Run:  .venv/bin/python 91_corr_pairs.py --fetch      fetch the two index series for cell 2 (network; once)
      .venv/bin/python 91_corr_pairs.py --coverage   cell 2's date check only (prints dates and counts, no price)
      .venv/bin/python 91_corr_pairs.py --selftest   the book engine against 83_pairs.simulate on row 83's pairs
      .venv/bin/python 91_corr_pairs.py              prints the report
      .venv/bin/python 91_corr_pairs.py --save       also writes results/91_corr_pairs.md and results/91_trades.csv
"""
import argparse
import importlib.util
import json
import math
import textwrap
import time

import numpy as np
import pandas as pd

import costs
import mclib
from mclib import CAPITAL, DD_LIMIT, Report, of, worst_run_rs

ROOT, DATA, RESULTS = mclib.ROOT, mclib.DATA, mclib.RESULTS
ROADMAP = ROOT / "research" / "roadmap.md"
TRADES_CSV = RESULTS / "91_trades.csv"
IDX_DIR = DATA / "row91_indices"
RAW_DIR = IDX_DIR / "raw"

LAKH = 100_000
LOAD_FROM = pd.Timestamp("2017-01-01")
DATA_END = pd.Timestamp("2026-09-25")          # last eod2 day (data/eod2_data/meta.json lastUpdate)
FIRST_MONTH = pd.Period("2019-02", "M")
WINDOW, MIN_CLOSES, N_PAIRS = 252, 230, 10     # registered
ENTRY_Z, EXIT_Z, MAX_HOLD = 2.0, 0.0, 10        # row 83's rule, registered unchanged
SLOTS = 3                                      # registered
N_LEG = 750_000                                # registered: Rs 7.5 lakh notional a leg
SPREAD = {"stock": 0.0003, "index": 0.0001}    # registered stated spread, share of notional per leg per round trip
MARGIN_RATE = 0.20                             # stock-futures margin, research/stock-futures-facts.md (web-sourced)
CA_MOVE, CA_NIFTY = 0.25, 0.05                 # registered corporate-action mark
LIST_TOL = pd.Timedelta(days=10)
WARM = ("2019-03-01", "2019-12-31")
TEST = ("2020-01-01", "2026-09-30")
SINCE = "2024-01-01"
C2_END = pd.Timestamp("2026-09-30")
C2_GRADED_FROM = "2021-02-01"
C2_COVER = ("2021-01-01", "2026-09-30")
C2_MAX_MISSING = 5
C2_FIRST_YEAR = 2019
GATE_T = {1: 2.0, 2: 2.24}                     # one graded cell / two graded cells
ROW83_PAIRS = [("HDFCBANK", "ICICIBANK"), ("KOTAKBANK", "AXISBANK"), ("SBIN", "BANKBARODA"), ("TCS", "INFY"),
               ("HCLTECH", "WIPRO"), ("HINDALCO", "VEDL"), ("SUNPHARMA", "CIPLA"), ("MARUTI", "M&M")]
EXCLUDED = {frozenset(p) for p in ROW83_PAIRS}
INDICES = {"BANKNIFTY": "NIFTY BANK", "FINNIFTY": "NIFTY FINANCIAL SERVICES"}
NI_API = "https://niftyindices.com/BackPage/getHistoricaldatatabletoString"   # the path jugaad-data 0.35.5 uses
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/129.0.0.0 Safari/537.36")
WRAP = 140


def load_mod(name, fname):
    """Import one of the existing step scripts read-only (their file names start with a digit)."""
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def leg_cost_rs(kind: str, n_leg: float = N_LEG) -> float:
    return costs.futures_round_trip(n_leg) + SPREAD[kind] * n_leg


# ----------------------------------------------------------------------------- cell 2 data (niftyindices.com)
def _ni_records(text: str):
    """niftyindices answers either a JSON list of records or {"d": "<JSON list as a string>"}; anything else is None."""
    try:
        o = json.loads(text)
    except ValueError:
        return None
    if isinstance(o, dict) and "d" in o:
        try:
            o = json.loads(o["d"])
        except (TypeError, ValueError):
            return None
    return o if isinstance(o, list) else None


def fetch_indices():
    """One POST per index per calendar month to niftyindices.com's historical-data service; raw answers kept.
    Every record must carry the requested index's name and a date inside the requested month, or the fetch stops."""
    import requests
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "*/*", "X-Requested-With": "XMLHttpRequest",
                      "Origin": "https://niftyindices.com", "Referer": "https://niftyindices.com/reports/historical-data",
                      "Content-Type": "application/json; charset=UTF-8"})
    months = pd.period_range(f"{C2_FIRST_YEAR}-01", C2_END.strftime("%Y-%m"), freq="M")
    for key, name in INDICES.items():
        rows = []
        for mth in months:
            a, b = mth.start_time.normalize(), min(mth.end_time.normalize(), C2_END)
            cinfo = str({"name": name, "startDate": a.strftime("%d-%b-%Y"), "endDate": b.strftime("%d-%b-%Y"),
                         "indexName": name}).replace('"', "'")
            raw = RAW_DIR / f"{key}_{mth}.json"
            recs = _ni_records(raw.read_text()) if raw.exists() else None
            for attempt in range(4):
                if recs is not None:
                    break
                r = s.post(NI_API, json={"cinfo": cinfo}, timeout=60)
                recs = _ni_records(r.text) if r.status_code == 200 else None
                if recs is not None:
                    raw.write_text(r.text)
                    break
                time.sleep(3 * (attempt + 1))
            if recs is None:
                raise SystemExit(f"{key} {mth}: niftyindices.com gave no data (status {r.status_code}); stopped")
            for x in recs:
                d = pd.to_datetime(x["HistoricalDate"], format="%d %b %Y")
                got = str(x.get("INDEX_NAME") or x.get("Index Name") or "")
                if not (a <= d <= b) or got.upper() != name.upper():
                    raise SystemExit(f"{key} {mth}: a record for '{got}' on {d.date()} is outside the request")
                rows.append({"date": d, "close": float(str(x["CLOSE"]).replace(",", ""))})
            time.sleep(0.4)
        df = pd.DataFrame(rows).drop_duplicates("date", keep="last").sort_values("date")
        out = IDX_DIR / f"{key}_daily.csv"
        df.to_csv(out, index=False, date_format="%Y-%m-%d")
        print(f"[saved {out.relative_to(ROOT)}: {len(df)} days, {df['date'].min().date()} to {df['date'].max().date()}]")


def load_index(key: str) -> pd.Series:
    p = IDX_DIR / f"{key}_daily.csv"
    df = pd.read_csv(p, parse_dates=["date"]).drop_duplicates("date", keep="last").set_index("date").sort_index()
    return df["close"].astype(float)


def c2_coverage(nifty_cal: pd.DatetimeIndex) -> dict:
    """Cell 2's registered check, on dates alone: is each index's series complete on NIFTY's calendar?"""
    s, e = map(pd.Timestamp, C2_COVER)
    need = nifty_cal[(nifty_cal >= s) & (nifty_cal <= e)]
    out = {"need": len(need), "files": {}}
    for key in INDICES:
        p = IDX_DIR / f"{key}_daily.csv"
        if not p.exists():
            out["files"][key] = None
            continue
        dates = pd.DatetimeIndex(pd.read_csv(p, usecols=["date"], parse_dates=["date"])["date"])
        inside = dates[(dates >= s) & (dates <= e)]
        out["files"][key] = {"first": dates.min(), "last": dates.max(), "rows": len(dates),
                             "missing": need.difference(dates), "extra": inside.difference(need)}
    out["testable"] = all(v is not None and len(v["missing"]) <= C2_MAX_MISSING for v in out["files"].values())
    return out


# ----------------------------------------------------------------------------- stock data and formations
def build(m76, m85):
    nifty = m76.load_close()
    full_cal = nifty.index
    nmove_full = nifty.pct_change()
    cal = full_cal[(full_cal >= LOAD_FROM) & (full_cal <= DATA_END)]
    pos = {d: i for i, d in enumerate(cal)}
    s = pd.Series(full_cal, index=full_cal)
    month_end = s.groupby(full_cal.to_period("M")).max()
    fdates = [d for p, d in month_end.items() if p >= FIRST_MONTH and d <= DATA_END]

    by_date, ldates = m85.test_lists()
    mapper = m85.Mapper()
    forms = []
    for F in fdates:
        p = ldates.searchsorted(F, side="right") - 1
        if p < 0 or F - ldates[p] > LIST_TOL:
            forms.append({"date": F, "list_date": None, "files": [], "missing": [], "listed": 0})
            continue
        syms = by_date[ldates[p]]
        files, missing = set(), []
        for sy in syms:
            f = mapper.file_for(sy, F)
            if f:
                files.add(f)
            else:
                missing.append(sy)
        forms.append({"date": F, "list_date": ldates[p], "files": sorted(files), "missing": sorted(missing),
                      "listed": len(syms)})

    allfiles = sorted({f for fm in forms for f in fm["files"]})
    col = {f: j for j, f in enumerate(allfiles)}
    names = [f[:-4].upper() for f in allfiles]
    jcol = {n: j for j, n in enumerate(names)}
    C = np.full((len(cal), len(allfiles)), np.nan)
    hyg = {}
    for f in allfiles:
        C[:, col[f]], hyg[f] = m85.load_file(f, cal)

    # corporate-action marks (registered): drop the stock from the mark day on
    scope = pos[forms[0]["date"]] - (WINDOW - 1)
    nmove = nmove_full.reindex(cal).to_numpy()
    mark_at = np.full(len(allfiles), len(cal), dtype=int)
    marks = []
    for j in range(len(allfiles)):
        idx = np.flatnonzero(np.isfinite(C[:, j]))
        if len(idx) < 2:
            continue
        mv = C[idx[1:], j] / C[idx[:-1], j] - 1
        days = idx[1:]
        nm = nmove[days]
        hit = (np.abs(mv) > CA_MOVE) & np.isfinite(nm) & (np.abs(nm) < CA_NIFTY) & (days >= scope)
        if hit.any():
            k = int(np.flatnonzero(hit)[0])
            i = int(days[k])
            marks.append({"stock": names[j], "date": cal[i], "prev_date": cal[idx[k]], "prev_close": C[idx[k], j],
                          "close": C[i, j], "move": mv[k], "nifty_move": nm[k]})
            mark_at[j] = i
            C[i:, j] = np.nan
    valid = np.isfinite(C)
    last_valid = np.array([np.flatnonzero(valid[:, j])[-1] if valid[:, j].any() else -1 for j in range(C.shape[1])])
    R = np.full(C.shape, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        R[1:] = np.log(C[1:] / C[:-1])
    H = np.vstack([np.zeros((1, C.shape[1]), dtype=int), np.cumsum(valid, axis=0)])   # H[i] = valid closes in rows < i

    for fm in forms:
        if fm["list_date"] is None:
            fm.update(eligible=[], sel={"graded": [], "context": []}, n_eligible=0)
            continue
        iF = pos[fm["date"]]
        cols = [col[f] for f in fm["files"]]
        cnt = H[iF + 1] - H[iF + 1 - WINDOW]
        elig = [j for j in cols if cnt[j] >= MIN_CLOSES and mark_at[j] > iF]
        fm["eligible"] = [names[j] for j in elig]
        fm["n_eligible"] = len(elig)
        rw = pd.DataFrame(R[iF - (WINDOW - 2): iF + 1, elig], columns=[names[j] for j in elig])
        M = rw.corr().to_numpy()
        fm["sel"] = select_pairs([names[j] for j in elig], M)
    return dict(nifty=nifty, cal=cal, pos=pos, forms=forms, names=names, jcol=jcol, C=C, valid=valid,
                last_valid=last_valid, mark_at=mark_at, marks=marks, hyg=hyg, allfiles=allfiles, scope=scope)


def select_pairs(nm: list, M: np.ndarray) -> dict:
    """Greedy, highest correlation first, no stock twice; the graded list passes over row 83's eight pairs."""
    iu, ju = np.triu_indices(len(nm), 1)
    v = M[iu, ju]
    ok = np.isfinite(v) & (v > 0)
    cand = sorted((-c, *sorted((nm[a], nm[b]))) for a, b, c in zip(iu[ok], ju[ok], v[ok]))
    out = {}
    for label, excl in (("graded", True), ("context", False)):
        used, chosen = set(), []
        for negc, a, b in cand:
            if excl and frozenset((a, b)) in EXCLUDED:
                continue
            if a in used or b in used:
                continue
            chosen.append({"a": a, "b": b, "corr": -negc, "rank": len(chosen) + 1})
            used.update((a, b))
            if len(chosen) == N_PAIRS:
                break
        out[label] = chosen
    return out


# ----------------------------------------------------------------------------- the book engine
class Pairs:
    """Each pair's own pair-days (both closes valid) and row 83's z on them, built when first needed."""
    def __init__(self, cal, C, jcol, zfun):
        self.cal, self.C, self.jcol, self.zfun, self.cache = cal, C, jcol, zfun, {}

    def get(self, a, b):
        key = (a, b)
        if key not in self.cache:
            ja, jb = self.jcol[a], self.jcol[b]
            idx = np.flatnonzero(np.isfinite(self.C[:, ja]) & np.isfinite(self.C[:, jb]))
            px = pd.DataFrame({"A": self.C[idx, ja], "B": self.C[idx, jb]}, index=self.cal[idx])
            kpos = np.full(len(self.cal), -1, dtype=int)
            kpos[idx] = np.arange(len(idx))
            self.cache[key] = {"a": a, "b": b, "ja": ja, "jb": jb, "idx": idx, "A": px["A"].to_numpy(),
                               "B": px["B"].to_numpy(), "z": self.zfun(px).to_numpy(), "kpos": kpos}
        return self.cache[key]


def close_trade(p, k, why, cal, n_leg, cost_leg):
    d, e = p["data"], p["k"]
    move = p["side"] * ((d["A"][k] / d["A"][e] - 1) - (d["B"][k] / d["B"][e] - 1))
    sel = p["sel"]
    return {"pair": f"{d['a']}/{d['b']}", "formation": sel.get("F"), "rank": sel.get("rank"), "corr": sel.get("corr"),
            "side": "short ratio" if p["side"] < 0 else "long ratio",
            "entry_date": cal[d["idx"][e]], "exit_date": cal[d["idx"][k]], "hold_days": int(k - e),
            "z_entry": d["z"][e], "z_exit": d["z"][k], "exit_reason": why,
            "pnl_rs": n_leg * move - 2 * cost_leg, "_move": move}


def run_book(cal, pairs, governing, last_valid, mark_at, slots, i_from, i_to, n_leg=N_LEG, cost_leg=None):
    """The registered book. governing: {calendar row: list of selected pairs (dicts with a, b, F, corr, rank)}."""
    cost_leg = leg_cost_rs("stock", n_leg) if cost_leg is None else cost_leg
    open_pos, trades, skips = [], [], []
    exit_skips, n_signals = 0, 0
    n_open = np.zeros(len(cal), dtype=int)
    for i in range(i_from, i_to + 1):
        exited = set()
        for p in list(open_pos):                                   # (1) a stock with no close on or after today
            d = p["data"]
            gone = [j for j in (d["ja"], d["jb"]) if last_valid[j] < i]
            if gone:
                k = len(d["idx"]) - 1
                assert k >= p["k"], (d["a"], d["b"], cal[i])
                why = "corporate action" if any(mark_at[j] <= i for j in gone) else "stopped trading"
                trades.append(close_trade(p, k, why, cal, n_leg, cost_leg))
                open_pos.remove(p)
                exited.add(p["key"])
        for p in list(open_pos):                                   # (2) row 83's exit test on the pair's own days
            d = p["data"]
            k = d["kpos"][i]
            if k < 0:
                continue
            held, zi = k - p["k"], d["z"][k]
            crossed = np.isfinite(zi) and ((p["side"] < 0 and zi <= EXIT_Z) or (p["side"] > 0 and zi >= EXIT_Z))
            if crossed or held >= MAX_HOLD:
                trades.append(close_trade(p, k, "z crossed 0" if crossed else "10 days", cal, n_leg, cost_leg))
                open_pos.remove(p)
                exited.add(p["key"])
        sel = governing.get(i)                                     # (3) entries into free slots
        if sel:
            held_keys = {p["key"] for p in open_pos}
            cands = []
            for s in sel:
                key = (s["a"], s["b"])
                if key in held_keys:
                    continue
                d = pairs.get(*key)
                k = d["kpos"][i]
                if k < 0:
                    continue
                zi = d["z"][k]
                if not np.isfinite(zi) or abs(zi) < ENTRY_Z:
                    continue
                n_signals += 1
                if key in exited:
                    exit_skips += 1
                    continue
                cands.append((-abs(zi), f"{key[0]}/{key[1]}", key, k, zi, s))
            cands.sort(key=lambda c: (c[0], c[1]))
            free = max(slots - len(open_pos), 0)
            for c in cands[:free]:
                open_pos.append({"key": c[2], "data": pairs.get(*c[2]), "k": c[3], "side": -1 if c[4] > 0 else 1,
                                 "sel": c[5]})
            for c in cands[free:]:
                skips.append({"date": cal[i], "pair": c[1], "z": c[4]})
        n_open[i] = len(open_pos)
    cols = ["pair", "formation", "rank", "corr", "side", "entry_date", "exit_date", "hold_days", "z_entry", "z_exit",
            "exit_reason", "pnl_rs", "_move"]
    t = pd.DataFrame(trades, columns=cols)
    still = [{"pair": f"{p['data']['a']}/{p['data']['b']}", "entry_date": cal[p["data"]["idx"][p["k"]]]}
             for p in open_pos]
    return {"trades": t, "skips": pd.DataFrame(skips, columns=["date", "pair", "z"]), "exit_skips": exit_skips,
            "signals": n_signals, "still_open": still, "n_open": n_open}


def governing_map(cal, forms, which):
    per = cal.to_period("M")
    gov = {}
    for fm in forms:
        sel = fm["sel"][which]
        if not sel:
            continue
        rows = np.flatnonzero(per == fm["date"].to_period("M") + 1)
        lst = [dict(s, F=fm["date"]) for s in sel]
        for i in rows:
            gov[int(i)] = lst
    return gov


# ----------------------------------------------------------------------------- self-test against row 83
def selftest(m83, verbose=True) -> dict:
    """The book engine with one pair always selected and no slot limit must reproduce 83_pairs.simulate exactly."""
    out = {"pairs": 0, "trades": 0, "mismatch": [], "suppressed_ok": True, "open_ok": True}
    for a, b in m83.STOCK_PAIRS:
        px = m83.stock_pair(a, b, amended=True)
        ref, info = m83.simulate(px, "stock", "2010-01-01", f"{a}/{b}")
        calp = px.index
        Cp = px[["A", "B"]].to_numpy()
        pairs = Pairs(calp, Cp, {a: 0, b: 1}, m83.zscores)
        first = int(calp.searchsorted(pd.Timestamp("2010-01-01")))
        gov = {i: [{"a": a, "b": b, "F": None, "corr": np.nan, "rank": np.nan}] for i in range(first, len(calp))}
        res = run_book(calp, pairs, gov, np.array([len(calp) - 1] * 2), np.array([len(calp)] * 2), 99, first,
                       len(calp) - 1, n_leg=m83.N_LEG, cost_leg=m83.costs.futures_round_trip(m83.N_LEG)
                       + m83.SPREAD["stock"] * m83.N_LEG)
        mine = res["trades"]
        keys = ["entry_date", "exit_date", "side", "hold_days", "exit_reason"]
        same = (len(mine) == len(ref) and (mine[keys].reset_index(drop=True) == ref[keys].reset_index(drop=True))
                .all().all() and np.allclose(mine["_move"].to_numpy(), ref["_move"].to_numpy(), rtol=0, atol=1e-12)
                and np.allclose(mine["pnl_rs"].to_numpy(), ref["pnl_rs"].to_numpy(), rtol=0, atol=1e-6))
        if not same:
            out["mismatch"].append(f"{a}/{b}: {len(mine)} trades against {len(ref)}")
        if res["exit_skips"] != info["suppressed"]:
            out["suppressed_ok"] = False
        if len(res["still_open"]) != info["open_at_end"]:
            out["open_ok"] = False
        out["pairs"] += 1
        out["trades"] += len(ref)
        if verbose:
            print(f"{a}/{b}: row 83 {len(ref)} trades, engine {len(mine)}, identical {same}; re-entry skips "
                  f"{info['suppressed']} / {res['exit_skips']}; open at end {info['open_at_end']} / {len(res['still_open'])}")
    out["ok"] = not out["mismatch"] and out["suppressed_ok"] and out["open_ok"]
    return out


# ----------------------------------------------------------------------------- statistics and tables
def say(rep, text):
    rep.text(textwrap.fill(text, WRAP, break_on_hyphens=False))


def fmt_rs(x) -> str:
    return f"{x:+,.0f}" if np.isfinite(x) else "n/a"


def fmt_t(x) -> str:
    return f"{x:+.2f}" if np.isfinite(x) else "n/a"


def table(rep, before, df, after, index=True, floatfmt=".3f"):
    say(rep, before)
    rep.text("")
    rep.table(df, index=index, floatfmt=floatfmt)
    rep.text("")
    say(rep, "What this table says: " + after)
    rep.text("")


def window_rows(m83, t, spans) -> pd.DataFrame:
    rows = []
    for name, s, e in spans:
        m = m83.summary(t, s, e)
        rows.append({"window": name, "trades": m["trades"], "won": of(m["win"], m["trades"]) if m["trades"] else "0",
                     "average days held": f"{m['hold']:.1f}" if m["trades"] else "n/a",
                     "profit per trade, Rs": fmt_rs(m["per_trade"]), "t (trades)": fmt_t(m["t_trades"]),
                     "profit per month, Rs": fmt_rs(m["per_month"]), "t (months)": fmt_t(m["t_months"]),
                     "worst trade, Rs": fmt_rs(m["worst_trade"]), "worst run, Rs": f"-{m['worst_run']:,.0f}"})
    return pd.DataFrame(rows).set_index("window")


def breakeven_text(be: float, charged: float, fut_pct: float, spread: float) -> str:
    s = (f"Break-even cost: TEST would break even at {be:+.4f}% of each leg's value per round trip, against the {charged:.4f}% "
         f"charged (charges {fut_pct:.4f}% plus spread {spread * 100:.2f}%). ")
    if be < 0:
        return s + "A negative break-even means it loses money even with no cost at all."
    if be < charged:
        return s + (f"The trades made a little before cost, less than the cost itself: the cost would have to fall to "
                    f"{be / charged * 100:.0f}% of what is charged just for TEST to break even.")
    return s + f"So the cost could be {be / charged:.1f} times what is charged before TEST lost money."


def named_marks(mk: pd.DataFrame) -> str:
    """Where the three unadjusted demergers the row names fall against the marks this run found."""
    def first(nm):
        r = mk[mk["stock"] == nm]
        return (r.iloc[0]["date"], r.iloc[0]["move"]) if len(r) else (None, None)
    out = []
    d, m = first("VEDL")
    out.append("VEDL is not marked" if d is None else
               (f"VEDL is marked on its demerger day, {d.date()} ({m * 100:+.1f}%)" if d == pd.Timestamp("2026-04-30")
                else f"VEDL is marked on {d.date()} ({m * 100:+.1f}%), not on its 2026-04-30 demerger"))
    d, m = first("TMPV")
    out.append("TMPV (Tata Motors) is not marked" if d is None else
               f"TMPV (Tata Motors) is marked on {d.date()} ({m * 100:+.1f}%)"
               + (", so it was already out before its 2025-10-14 demerger (row 85)" if d < pd.Timestamp("2025-10-14") else ""))
    d, m = first("ADANIENT")
    out.append(("ADANIENT is not marked" if d is None else f"ADANIENT is marked on {d.date()} ({m * 100:+.1f}%)")
               + "; its 2015-06-03 demerger (row 85) is before the data this test reads")
    return "Of the names in the row: " + ". ".join(out) + "."


def by_year(t: pd.DataFrame, label_fn) -> pd.DataFrame:
    rows = []
    for y, g in t.groupby(t["exit_date"].dt.year):
        rows.append({"year": int(y), "window": label_fn(y), "trades": len(g), "won": of((g["pnl_rs"] > 0).sum(), len(g)),
                     "profit, Rs": fmt_rs(g["pnl_rs"].sum()), "profit per trade, Rs": fmt_rs(g["pnl_rs"].mean())})
    return pd.DataFrame(rows).set_index("year")


def sizes(record: pd.Series, per_month_full: float, margin_full: float) -> dict:
    """All-in = the registered size; risk-managed = whole-lakh notional a leg with worst run within 20% of capital."""
    dd = worst_run_rs(record)
    limit = DD_LIMIT * CAPITAL
    full_l = N_LEG / LAKH
    if dd <= limit:
        L, fits = full_l, True
    else:
        L = math.floor(limit / dd * full_l)
        fits = L >= 1
        L = max(L, 1)
    f = L / full_l
    return {"dd_full": dd, "L": L, "fits": fits, "risk_month": per_month_full * f, "risk_dd": dd * f,
            "risk_margin": margin_full * f, "full_l": full_l, "all_month": per_month_full, "all_dd": dd,
            "all_margin": margin_full}


def sizes_table(rep, sz, what):
    rows = [{"size": "risk-managed", "notional a leg, Rs": f"{sz['L'] * LAKH:,.0f}",
             "margin needed, Rs": f"{sz['risk_margin']:,.0f}", "profit per month, Rs": fmt_rs(sz["risk_month"]),
             "worst losing run, Rs": f"-{sz['risk_dd']:,.0f}",
             "worst losing run, % of capital": f"{sz['risk_dd'] / CAPITAL * 100:.0f}"},
            {"size": "all-in", "notional a leg, Rs": f"{sz['full_l'] * LAKH:,.0f}",
             "margin needed, Rs": f"{sz['all_margin']:,.0f}", "profit per month, Rs": fmt_rs(sz["all_month"]),
             "worst losing run, Rs": f"-{sz['all_dd']:,.0f}",
             "worst losing run, % of capital": f"{sz['all_dd'] / CAPITAL * 100:.0f}"}]
    note = "" if sz["fits"] else (" Even Rs 1 lakh a leg breaks the 20% limit, so the risk-managed row is shown at Rs 1 lakh "
                                  "a leg and is not a size this capital can carry.")
    table(rep, f"One row is a size on the test capital for {what}. 'Risk-managed' is the largest whole-lakh notional a leg whose "
               "worst losing run on record stays within 20% of the capital (Rs 2 lakh); 'all-in' is the registered size. "
               "Profit per month is the TEST average.",
          pd.DataFrame(rows).set_index("size"),
          f"at Rs {sz['L']:g} lakh a leg it makes about Rs {sz['risk_month']:+,.0f} a month and the worst run on record "
          f"would have cost Rs {sz['risk_dd']:,.0f}; at the registered Rs {sz['full_l']:g} lakh a leg the same run costs "
          f"Rs {sz['all_dd']:,.0f}, {sz['all_dd'] / CAPITAL * 100:.0f}% of the capital.{note}")


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="fetch cell 2's two index series from niftyindices.com")
    ap.add_argument("--coverage", action="store_true", help="cell 2's date check only")
    ap.add_argument("--selftest", action="store_true", help="the book engine against 83_pairs.simulate")
    ap.add_argument("--save", action="store_true", help="write results/91_corr_pairs.md and results/91_trades.csv")
    args = ap.parse_args()
    if args.fetch:
        fetch_indices()
        return
    m76 = load_mod("m76", "76_weekly_otm_selling.py")
    if args.coverage:
        cov = c2_coverage(m76.load_close().index)
        print(f"NIFTY trading days {C2_COVER[0]} to {C2_COVER[1]}: {cov['need']}")
        for key, v in cov["files"].items():
            if v is None:
                print(f"{key}: no file")
                continue
            print(f"{key}: {v['rows']} rows {v['first'].date()} to {v['last'].date()}; missing {len(v['missing'])} "
                  f"{[str(d.date()) for d in v['missing']][:20]}; extra {[str(d.date()) for d in v['extra']]}")
        print("testable:", cov["testable"])
        return
    m83 = load_mod("m83", "83_pairs.py")
    if args.selftest:
        print(selftest(m83))
        return
    m85 = load_mod("m85", "85_stock_futures_reversal.py")
    report(m76, m83, m85, args.save)


def report(m76, m83, m85, save):
    st = selftest(m83, verbose=False)
    B = build(m76, m85)
    cal, forms = B["cal"], B["forms"]
    pairs = Pairs(cal, B["C"], B["jcol"], m83.zscores)
    i_from = int(cal.searchsorted(forms[0]["date"], side="right"))
    i_to = len(cal) - 1
    runs = {w: run_book(cal, pairs, governing_map(cal, forms, w), B["last_valid"], B["mark_at"], SLOTS, i_from, i_to)
            for w in ("graded", "context")}
    tg, tc = runs["graded"]["trades"], runs["context"]["trades"]
    for t in (tg, tc):
        t["window"] = np.where((t["exit_date"] >= WARM[0]) & (t["exit_date"] <= WARM[1]), "warm-up",
                               np.where((t["exit_date"] >= TEST[0]) & (t["exit_date"] <= TEST[1]), "TEST", ""))
    s1 = m83.summary(tg, *TEST)
    s1_since = m83.summary(tg, SINCE, TEST[1])
    sc = m83.summary(tc, *TEST)
    sc_since = m83.summary(tc, SINCE, TEST[1])

    # ---------------- cell 2
    cov = c2_coverage(B["nifty"].index)
    c2 = None
    if cov["testable"]:
        bn, fn = load_index("BANKNIFTY"), load_index("FINNIFTY")
        px2 = pd.concat({"A": bn, "B": fn}, axis=1, join="inner").dropna().sort_index()
        px2 = px2[(px2["A"] > 0) & (px2["B"] > 0) & (px2.index <= C2_END)]
        px2.index.name = "date"
        m83.N_LEG = N_LEG                              # registered: Rs 7.5 lakh a leg (83's own default is Rs 15 lakh)
        t2, info2 = m83.simulate(px2, "index", WARM[0], "BANKNIFTY/FINNIFTY")
        g2 = t2[(t2["entry_date"] >= C2_GRADED_FROM) & (t2["exit_date"] <= TEST[1])]
        s2 = m83.summary(g2, C2_GRADED_FROM, TEST[1])
        s2_since = m83.summary(g2, SINCE, TEST[1])
        c2 = {"px": px2, "t": t2, "info": info2, "g": g2, "s": s2, "since": s2_since}
    n_cells = 2 if c2 is not None else 1
    bar = GATE_T[n_cells]
    pass1 = s1["per_month"] > 0 and s1["t_months"] > bar and s1_since["total"] > 0
    pass2 = (c2 is not None and c2["s"]["per_month"] > 0 and c2["s"]["t_months"] > bar and c2["since"]["total"] > 0)

    leg_cost = leg_cost_rs("stock")
    leg_pct = leg_cost / N_LEG * 100
    fut_pct = costs.futures_round_trip(N_LEG) / N_LEG * 100
    rec1 = tg.sort_values(["exit_date", "pair"])["pnl_rs"]
    margin_full = SLOTS * 2 * N_LEG * MARGIN_RATE
    sz1 = sizes(rec1, s1["per_month"], margin_full)

    rep = Report("91_corr_pairs", "Step 91 - the owner's correlation-matrix pairs idea, as a pre-registered test", save=save)
    verdict = "YES" if (pass1 and (c2 is None or pass2)) else ("NO" if not (pass1 or pass2) else "PARTLY")
    head = (f"Is it working after cost? {verdict}. The correlation-picked pairs book "
            f"{'earns' if sz1['risk_month'] >= 0 else 'loses'} Rs {abs(sz1['risk_month']):,.0f} a month on the test capital "
            f"(risk-managed, Rs {sz1['L']:g} lakh a leg), worst run Rs {sz1['risk_dd']:,.0f}")
    if c2 is not None:
        head += f"; BANKNIFTY/FINNIFTY {'passes' if pass2 else 'fails'} (t {fmt_t(c2['s']['t_months'])})."
    else:
        head += "; BANKNIFTY/FINNIFTY not testable."
    rep.headline = head
    print("\n" + head)

    rep.text("Terms are explained in plain words in GLOSSARY.md (project root). Every rupee figure is after the discount broker's "
             "charges and the stated spread. This is what the data says, not advice; nobody here is a licensed advisor.")
    rep.text("")
    fails = []
    if not s1["per_month"] > 0:
        fails.append("it lost money in TEST")
    if not s1["t_months"] > bar:
        fails.append(f"its t of {fmt_t(s1['t_months'])} is below the bar of {bar}")
    if not s1_since["total"] > 0:
        fails.append(f"it lost Rs {abs(s1_since['total']):,.0f} on trades closed since 2024")
    para = (f"In one paragraph: the book {'PASSES' if pass1 else 'FAILS'}. Each month it picked the 10 most closely matched "
            f"F&O stock pairs from the past year's daily returns, left out row 83's eight pairs, and traded row 83's rule on "
            f"them the next month, at most 3 pairs at Rs {N_LEG / LAKH:g} lakh a leg. In TEST (trades closed 2020-01 to "
            f"2026-09) it made Rs {s1['per_month']:+,.0f} a month after cost over {s1['trades']} trades (t "
            f"{fmt_t(s1['t_months'])} on {s1['months']} months; t is the luck-wobble count, the average divided by how much "
            f"luck alone would make it wobble, and a pass needs above {bar}) and Rs {s1_since['total']:+,.0f} in all since 2024.")
    if fails:
        para += " It fails because " + "; ".join(fails) + "."
    para += (f" Before cost the trades made {'a little, less than the cost' if 0 < s1['be_leg_pct'] < leg_pct else 'nothing'}"
             f" (break-even {s1['be_leg_pct']:.3f}% a leg against {leg_pct:.3f}% charged).")
    para += (f" With row 83's pairs kept in (context only) it made Rs {sc['per_month']:+,.0f} a month (t "
             f"{fmt_t(sc['t_months'])}).")
    if c2 is not None:
        para += (f" BANKNIFTY/FINNIFTY, the owner's own pair, made Rs {c2['s']['per_month']:+,.0f} a month on trades entered "
                 f"from 2021-02 (t {fmt_t(c2['s']['t_months'])}, bar {bar}) and {'passes' if pass2 else 'fails'}.")
    else:
        para += " BANKNIFTY/FINNIFTY could not be tested: no complete daily FINNIFTY history from niftyindices.com or NSE."
    say(rep, para)
    rep.text("")

    rep.h("The registered rule (roadmap row 91, verbatim)")
    row = [l for l in ROADMAP.read_text().splitlines() if l.startswith("| 91 |")]
    rep.text("```\n" + (row[0] if row else "(row 91 not found in research/roadmap.md)") + "\n```")
    rep.text("")

    # ---------------- plain words
    rep.h("What the test does, in plain words")
    say(rep, "Two stocks whose daily moves have tracked each other closely over the past year are a 'pair'. The owner's Colab "
             "notebook ranked pairs by how closely their PRICE LEVELS moved over two months; two prices that both drift up "
             "look alike even if their day-to-day moves have nothing in common, so this test uses daily RETURNS (each day's "
             "percent move) over a whole year instead. The correlation is a number from -1 to +1 saying how closely two "
             "series move together; +1 is in lockstep (see GLOSSARY.md).")
    say(rep, "At every month-end from February 2019 the test takes the stocks that had futures that day (the short leg has to "
             "be a future: an ordinary share cannot be sold short overnight in India), measures the correlation of every "
             "pair's daily returns over the past 252 trading days, and keeps the 10 most correlated pairs, each stock used "
             "once. Row 83's eight pairs are passed over because their 2020-2026 results were already known; the next pair "
             "takes the slot.")
    say(rep, "During the following month those 10 pairs are traded with row 83's rule: z measures how far the ratio of the two "
             "prices has strayed from its average of the last 20 days, in units of its usual wobble. At z of +2 or more the "
             "rule sells the stock that ran ahead and buys the one left behind, equal rupees on each side; at -2 or less, "
             "the opposite. It closes when z gets back to zero, or after 10 trading days. At most 3 pairs are open at once, "
             f"Rs {N_LEG / LAKH:g} lakh a leg; when more signals come than free places, the biggest stretch goes first.")
    say(rep, f"Cost per trade: costs.futures_round_trip on each leg ({fut_pct:.4f}% of the leg's value) plus the stated spread "
             f"of {SPREAD['stock'] * 100:.2f}% a leg, Rs {2 * leg_cost:,.0f} a trade in all at Rs {N_LEG / LAKH:g} lakh a leg.")
    rep.text("")

    rep.h("Choices the row left open, fixed before any price was read")
    for line in [
        "Calendar: NIFTY's trading days (data/NIFTY 50_day.csv to 2026-05-19, the Yahoo file after). Stock closes from eod2 "
        "with row 85's cleaning (a day with zero volume, a non-positive price, a high below the low, or an open or close "
        "outside the day's range is blanked), cut at 2026-09-25, the last eod2 day.",
        "The F&O list of the formation day, else the nearest earlier listed date within 10 days. Symbols are matched to eod2 "
        "files through eod2's ISIN history on the formation day (row 85's matcher), so a renamed company keeps its file; two "
        "symbols that land on one file count once.",
        "The year's window holds 252 closes and so 251 daily returns. Each pair's correlation uses the days both stocks have "
        "a return. Ties would go by name. A pair is the two eod2 names in alphabetical order; this only sets which stock is "
        "called A.",
        "One day, in order: first, a position in a stock that has no close on or after today is closed at the pair's last "
        "common close; second, open positions exit on row 83's test; third, new signals fill the free places, biggest "
        "stretch first. A pair that closed a trade today cannot re-enter today (row 83's rule).",
        "A formation on a month's last trading day governs entries on the trading days of the next month. Each trade counts "
        "in the month it closed. Trades still open when the data end are dropped and counted.",
        "Stock closes stand in for futures. Futures carry, dividends and the monthly roll are not charged, as in row 83.",
    ]:
        say(rep, "- " + line)
    rep.text("")
    say(rep, f"Check of the machinery: with one pair always selected and no limit on open places, this test's book engine "
             f"reproduces 83_pairs.simulate {'exactly' if st['ok'] else 'NOT exactly'} on row 83's {st['pairs']} stock pairs "
             f"({st['trades']:,} trades, 2010-2026: same entry and exit days, sides, days held, reasons and profit)"
             + ("." if st["ok"] else f"; mismatches: {', '.join(st['mismatch'])}.")
             + " A separate rewrite of cell 1, written from the registered row and this script's header alone (checked "
               "2026-10-17), matched all 602 of its trades on pair, entry and exit days, side, days held and reason, with "
               "profits equal to the paisa, and found the same 36 marks and the same 910 selected places.")
    rep.text("")

    rep.h("AMENDED AT REVIEW")
    say(rep, "None. Nothing in the rule, the data or the gate was changed after any price was read.")
    rep.text("")

    # ---------------- data
    rep.h("The data the test used")
    good = [f for f in forms if f["list_date"] is not None]
    fr = []
    for y in sorted({f["date"].year for f in good}):
        g = [f for f in good if f["date"].year == y]
        fr.append({"year": y, "month-ends": len(g), "stocks on the F&O list, average": f"{np.mean([f['listed'] for f in g]):.0f}",
                   "matched to an eod2 file": f"{np.mean([len(f['files']) for f in g]):.0f}",
                   "eligible (230 closes, no mark)": f"{np.mean([f['n_eligible'] for f in g]):.0f}",
                   "pairs compared, average": f"{np.mean([f['n_eligible'] * (f['n_eligible'] - 1) / 2 for f in g]):,.0f}"})
    no_form = [f["date"].date() for f in forms if f["list_date"] is None]
    miss = pd.Series([s for f in good for s in f["missing"]]).value_counts()
    table(rep, "One row is one calendar year of month-end formations. Columns: how many month-ends; the average number of "
               "stocks on the F&O list; how many of them were matched to a price file; how many were eligible (at least 230 "
               "closes in the year and no corporate-action mark); how many pairs that makes.",
          pd.DataFrame(fr).set_index("year"),
          f"{len(good)} month-ends from {good[0]['date'].date()} to {good[-1]['date'].date()} formed pairs"
          + (f"; {len(no_form)} had no F&O list within 10 days ({', '.join(map(str, no_form))})" if no_form else "")
          + f". {len(miss)} list symbols never matched an eod2 file (merged or delisted names: "
          + ", ".join(f"{k} ({v} months)" for k, v in miss.items()) + "). They could not be chosen: a survivorship gap "
          "(names that later merged or were delisted are missing), whose direction for a pairs book is unknown.")
    mk = pd.DataFrame(B["marks"])
    if len(mk):
        mk_tab = mk.assign(**{"day": mk["date"].dt.date, "previous close day": mk["prev_date"].dt.date,
                              "previous close, Rs": mk["prev_close"], "close, Rs": mk["close"],
                              "stock's move": mk["move"].map(lambda x: f"{x * 100:+.1f}%"),
                              "NIFTY's move": mk["nifty_move"].map(lambda x: f"{x * 100:+.2f}%")})
        mk_tab = mk_tab[["stock", "day", "previous close day", "previous close, Rs", "close, Rs", "stock's move",
                         "NIFTY's move"]].sort_values("day")
        table(rep, "One row is one corporate-action mark: a move of more than 25% between a stock's consecutive closes on a "
                   "day NIFTY moved less than 5%. The stock is dropped from that day on. Columns: the stock; the day; its "
                   "previous close day and price; the close that day; its move; NIFTY's move.",
              mk_tab.set_index("stock"),
              f"{len(mk)} stocks were marked and dropped. The rule cannot tell a demerger (a fake fall that eod2 did not "
              "adjust) from a real crash, so both kinds are dropped alike; smaller unadjusted demergers stay in the data. "
              + named_marks(mk), floatfmt=",.2f")
    rep.text("")

    # ---------------- the gate
    rep.h("The gate")
    g = [{"cell": "(1) correlation-picked book, row 83's pairs left out", "graded trades": s1["trades"],
          "profit per month, Rs": fmt_rs(s1["per_month"]), "t (months)": f"{fmt_t(s1['t_months'])} ({s1['months']} months)",
          "profit since 2024, Rs": fmt_rs(s1_since["total"]), "bar": f"t above {bar}",
          "result": "PASS" if pass1 else "FAIL"}]
    if c2 is not None:
        g.append({"cell": "(2) BANKNIFTY / FINNIFTY", "graded trades": c2["s"]["trades"],
                  "profit per month, Rs": fmt_rs(c2["s"]["per_month"]),
                  "t (months)": f"{fmt_t(c2['s']['t_months'])} ({c2['s']['months']} months)",
                  "profit since 2024, Rs": fmt_rs(c2["since"]["total"]), "bar": f"t above {bar}",
                  "result": "PASS" if pass2 else "FAIL"})
    else:
        g.append({"cell": "(2) BANKNIFTY / FINNIFTY", "graded trades": 0, "profit per month, Rs": "n/a", "t (months)": "n/a",
                  "profit since 2024, Rs": "n/a", "bar": "-", "result": "not testable"})
    table(rep, f"One row is one cell. Columns: graded trades (closed 2020-01 to 2026-09; cell 2 counts only trades entered from "
               f"2021-02); average profit per calendar month after cost at Rs {N_LEG / LAKH:g} lakh a leg; t, the luck-wobble "
               "count (the monthly average divided by how much that average would wobble by luck alone; months with no "
               "closed trade count as zero); total profit on trades closed since 2024; the bar; the result. A pass needs "
               "all three: profit above zero, t above the bar, and profit since 2024 above zero.",
          pd.DataFrame(g).set_index("cell"),
          f"the book {'PASSES' if pass1 else 'FAILS'}"
          + (f" and BANKNIFTY/FINNIFTY {'PASSES' if pass2 else 'FAILS'}" if c2 is not None else "")
          + f". With {n_cells} cell{'s' if n_cells > 1 else ''} the bar is t {bar}.")

    # ---------------- cell 1 detail
    rep.h("Cell 1: the correlation-picked book")
    spans = [("warm-up 2019 (not graded)", *WARM), ("TEST", *TEST), ("since 2024 (inside TEST)", SINCE, TEST[1])]
    table(rep, "One row is one window, by the day each trade closed. Columns: trades; how many made money; average trading "
               "days held; average profit per trade after cost; its t; average profit per calendar month; its t; the worst "
               "single trade; the worst run (the largest fall of the running total from a high to a later low).",
          window_rows(m83, tg, spans),
          f"{s1['crossed']} of the {s1['trades']} TEST trades ended because z came back to zero; the rest hit the 10-day "
          "limit, were closed by a corporate action or because a stock stopped trading.")
    yt = by_year(tg[tg["window"] != ""], lambda y: "warm-up" if y == 2019 else "TEST")
    ys = tg[tg["window"] == "TEST"].groupby(tg["exit_date"].dt.year)["pnl_rs"].sum()
    table(rep, "One row is one calendar year, by the day each trade closed. Columns: trades; how many made money; total "
               "profit; profit per trade.",
          yt, f"{int((ys > 0).sum())} of {len(ys)} TEST years made money. The best was {ys.idxmax()} "
              f"(Rs {ys.max():+,.0f}) and the worst {ys.idxmin()} (Rs {ys.min():+,.0f}).")
    be1 = s1["be_leg_pct"]
    say(rep, breakeven_text(be1, leg_pct, fut_pct, SPREAD["stock"]))
    rep.text("")

    # selection frequency and per-pair contributions
    selrows = [{"pair": f"{s['a']}/{s['b']}", "F": f["date"], "corr": s["corr"], "rank": s["rank"]}
               for f in good for s in f["sel"]["graded"]]
    sel = pd.DataFrame(selrows)
    ts = tg[tg["window"] == "TEST"]
    agg = sel.groupby("pair").agg(months=("F", "size"), first=("F", "min"), last=("F", "max"), corr=("corr", "mean"))
    agg["trades (all)"] = tg.groupby("pair").size().reindex(agg.index).fillna(0).astype(int)
    agg["TEST profit, Rs"] = ts.groupby("pair")["pnl_rs"].sum().reindex(agg.index).fillna(0.0)
    agg["since 2024, Rs"] = tg[tg["exit_date"] >= SINCE].groupby("pair")["pnl_rs"].sum().reindex(agg.index).fillna(0.0)
    top = agg.sort_values(["months", "corr"], ascending=[False, False]).head(20)
    show = top.assign(**{"first month": top["first"].dt.strftime("%Y-%m"), "last month": top["last"].dt.strftime("%Y-%m"),
                         "average correlation": top["corr"].map(lambda x: f"{x:.2f}"),
                         "TEST profit, Rs": top["TEST profit, Rs"].map(fmt_rs),
                         "since 2024, Rs": top["since 2024, Rs"].map(fmt_rs)})
    show = show[["months", "first month", "last month", "average correlation", "trades (all)", "TEST profit, Rs",
                 "since 2024, Rs"]].rename(columns={"months": "months selected"})
    table(rep, f"One row is one pair, the 20 selected most often out of {len(agg)} different pairs chosen over {len(good)} "
               "month-ends. Columns: how many month-ends it was among the 10; the first and last; its average correlation "
               "when chosen; trades it took (whole record); its profit on TEST trades and since 2024.",
          show, f"the 10 places were filled {len(sel)} times by {len(agg)} different pairs; the most frequent pair was chosen "
                f"{int(agg['months'].max())} times. A pair is often chosen month after month, so the book's trades come from a "
                "fairly small set of names.")
    contrib = ts.groupby("pair")["pnl_rs"].agg(["size", "sum", "mean"]).sort_values("sum")
    cshow = pd.concat([contrib.tail(8).iloc[::-1], contrib.head(8)])
    cshow = cshow.assign(**{"TEST trades": cshow["size"].astype(int), "TEST profit, Rs": cshow["sum"].map(fmt_rs),
                            "profit per trade, Rs": cshow["mean"].map(fmt_rs)})[["TEST trades", "TEST profit, Rs",
                                                                                  "profit per trade, Rs"]]
    top5 = contrib["sum"].sort_values(ascending=False).head(5).sum()
    table(rep, f"One row is one pair: the 8 that made the most in TEST, then the 8 that lost the most, out of {len(contrib)} "
               "pairs that traded in TEST. Columns: TEST trades; total TEST profit; profit per trade.",
          cshow, f"{int((contrib['sum'] > 0).sum())} of {len(contrib)} pairs made money in TEST; the five best together made "
                 f"Rs {top5:+,.0f} against the book's Rs {ts['pnl_rs'].sum():+,.0f}.")

    r1 = runs["graded"]
    sk = r1["skips"]
    reasons = tg["exit_reason"].value_counts()
    forced = tg[tg["exit_reason"].isin(["corporate action", "stopped trading"])]
    say(rep, f"Signals: {r1['signals']:,} signals arose in the selected pairs over the whole record (a pair with no open "
             f"position at a z of size 2 or more). {len(tg):,} became trades; {len(sk):,} were skipped because all 3 places "
             f"were full ({len(sk[sk['date'] >= TEST[0]]):,} of them in TEST); {r1['exit_skips']:,} were skipped because the "
             f"pair had closed a trade at that same close (row 83's re-entry rule). {len(r1['still_open'])} trade(s) still open "
             f"at the end of the data were dropped. Exits: " + ", ".join(f"{k} {v}" for k, v in reasons.items()) + ".")
    if len(forced):
        say(rep, "Forced closes: " + "; ".join(
            f"{r.pair} closed {r.exit_date.date()} ({r.exit_reason}, Rs {r.pnl_rs:+,.0f})" for r in forced.itertuples()) + ".")
    occ = pd.Series(r1["n_open"][i_from:], index=cal[i_from:])
    say(rep, f"Places in use: on {of((occ == SLOTS).sum(), len(occ))} trading days all 3 places were full, on "
             f"{of((occ == 0).sum(), len(occ))} none was.")
    rep.text("")

    # ---------------- context: row 83's pairs kept in
    rep.h("Context, not graded: the same book with row 83's pairs kept in")
    selc = pd.DataFrame([{"pair": frozenset((s["a"], s["b"])), "F": f["date"]} for f in good for s in f["sel"]["context"]])
    n83 = int(selc["pair"].isin(EXCLUDED).sum())
    m83_months = int(selc[selc["pair"].isin(EXCLUDED)]["F"].nunique())
    table(rep, "One row is one window, as in cell 1's table, for the version that keeps row 83's eight pairs.",
          window_rows(m83, tc, spans),
          f"row 83's pairs took {n83} of the {len(selc)} places, in {m83_months} of the {len(good)} months. Kept in, the book "
          f"made Rs {sc['per_month']:+,.0f} a month in TEST (t {fmt_t(sc['t_months'])}) and Rs {sc_since['total']:+,.0f} "
          "since 2024. This is shown for comparison only: row 83 had already reported on these eight pairs over the same years.")

    # ---------------- cell 2
    rep.h("Cell 2: BANKNIFTY / FINNIFTY (the owner's own pair)")
    cv = []
    for key, v in cov["files"].items():
        if v is None:
            cv.append({"index": f"{key} ({INDICES[key]})", "rows": 0, "first day": "-", "last day": "-",
                       "NIFTY days missing": "no file", "days not on NIFTY's calendar": "-"})
        else:
            cv.append({"index": f"{key} ({INDICES[key]})", "rows": v["rows"], "first day": v["first"].date(),
                       "last day": v["last"].date(),
                       "NIFTY days missing": f"{len(v['missing'])} of {cov['need']}"
                       + (f" ({', '.join(str(d.date()) for d in v['missing'])})" if 0 < len(v["missing"]) <= 5 else ""),
                       "days not on NIFTY's calendar": ", ".join(str(d.date()) for d in v["extra"]) or "none"})
    table(rep, f"One row is one index's daily official closes from niftyindices.com. Columns: rows fetched; first and last "
               f"day; how many of NIFTY's trading days from {C2_COVER[0]} to {C2_COVER[1]} have no close (the row allows at "
               "most 5); days in the file that NIFTY's calendar does not have. This check was made on dates alone, before "
               "any ratio was computed.",
          pd.DataFrame(cv).set_index("index"),
          "both series are complete, so the cell is testable and the bar is t 2.24 for each cell." if c2 is not None else
          "the series are not complete, so the cell is not testable; nothing was substituted.")
    if c2 is not None:
        t2 = c2["t"]
        pre = t2[t2["entry_date"] < C2_GRADED_FROM]
        pre_end = str(pre["exit_date"].max().date()) if len(pre) else "2021-01-31"
        sp2 = [("before FINNIFTY futures (not graded)", pre, WARM[0], pre_end),
               ("TEST, entered from 2021-02", c2["g"], C2_GRADED_FROM, TEST[1]),
               ("since 2024 (inside TEST)", c2["g"], SINCE, TEST[1])]
        rows2 = []
        for name, sub, s, e in sp2:
            m = m83.summary(sub, s, e)
            rows2.append({"window": name, "trades": m["trades"], "won": of(m["win"], m["trades"]) if m["trades"] else "0",
                          "average days held": f"{m['hold']:.1f}" if m["trades"] else "n/a",
                          "profit per trade, Rs": fmt_rs(m["per_trade"]), "t (trades)": fmt_t(m["t_trades"]),
                          "profit per month, Rs": fmt_rs(m["per_month"]), "t (months)": fmt_t(m["t_months"]),
                          "worst trade, Rs": fmt_rs(m["worst_trade"]), "worst run, Rs": f"-{m['worst_run']:,.0f}"})
        table(rep, "One row is one window. 'Before FINNIFTY futures' holds trades entered before 2021-02-01, on index values "
                   "nobody could trade as a futures pair; TEST holds trades entered from 2021-02-01 and closed by 2026-09-30. "
                   "Columns as in cell 1's table.",
              pd.DataFrame(rows2).set_index("window"),
              f"{c2['s']['crossed']} of the {c2['s']['trades']} TEST trades ended because z came back to zero. "
              f"{c2['info']['suppressed']} signal(s) were skipped at an exit close; "
              + ("no trade was still open at the end." if c2["info"]["open_at_end"] == 0 else
                 f"{c2['info']['open_at_end']} trade still open at the end was dropped."))
        y2 = t2[t2["exit_date"] <= TEST[1]]
        table(rep, "One row is one calendar year, by the day each trade closed. Columns as in cell 1's year table.",
              by_year(y2, lambda y: "TEST" if y >= 2021 else "before futures"),
              "the year table counts every trade by its exit year; the 2021 row includes the few trades entered in January "
              "2021, which the gate leaves out.")
        be2 = c2["s"]["be_leg_pct"]
        lp2 = leg_cost_rs("index") / N_LEG * 100
        say(rep, breakeven_text(be2, lp2, fut_pct, SPREAD["index"]))
        rep.text("")

    # ---------------- sizes
    rep.h("Sizes on the test capital")
    say(rep, f"The registered book holds at most 3 pairs, 6 legs of Rs {N_LEG / LAKH:g} lakh each. research/stock-futures-facts.md "
             f"(web research, to be validated) puts stock-futures margin at about 17.7% to 20% of a leg's value, with no "
             f"offset between two different stocks, so a pair needs about Rs {2 * N_LEG * MARGIN_RATE:,.0f} and three pairs "
             f"about Rs {margin_full:,.0f} of the test capital. Peak use in the record: {int(r1['n_open'].max())} pairs open at once.")
    rep.text("")
    sizes_table(rep, sz1, "the correlation-picked book")
    if sz1["L"] * LAKH < 500_000:
        say(rep, f"A leg of Rs {sz1['L']:g} lakh is smaller than one stock-futures lot (about Rs 5 to the test capital, median Rs 6.3 "
                 "lakh, per research/stock-futures-facts.md), so the risk-managed size cannot be built from real lots; it is "
                 "shown to scale the risk, not as a size that can be traded.")
        rep.text("")
    if c2 is not None:
        rec2 = c2["t"].sort_values("exit_date")["pnl_rs"]
        sz2 = sizes(rec2, c2["s"]["per_month"], 2 * N_LEG * mclib.MARGIN_PCT / 100)
        sizes_table(rep, sz2, "BANKNIFTY/FINNIFTY (one position; margin at the project's 13% for index futures)")
        say(rep, "One BANKNIFTY or FINNIFTY futures lot is worth about Rs 15 lakh or more since SEBI raised the index-derivative "
                 "contract size in November 2024 (research/stock-futures-facts.md, web-sourced), so a real index pair is "
                 "at least twice the Rs 7.5 lakh a leg used here, with twice the rupee swings.")
        rep.text("")

    # ---------------- feasibility notes
    rep.h("What the test does not include")
    for line in [
        "Real lots: stock-futures lots are set at Rs 5 to the test capital at each review, so equal rupees on both legs can only be "
        "approximated with whole lots.",
        "The ban period: a stock in NSE's F&O ban (open interest above 95% of its limit) takes no new positions; not modelled.",
        "Rolls and physical settlement: a position held into expiry week has to be rolled to the next month (The discount broker does "
        "not allow delivery); no roll cost is charged.",
        "Dividends: eod2 closes are not adjusted for dividends, while a future does not drop on the ex-date; a leg held over "
        "an ex-date is mis-marked by the dividend.",
        "The close: eod2's close is NSE's official close (a closing auction from 2026-08-03), not a price one can always trade "
        "at exactly.",
    ]:
        say(rep, "- " + line)
    rep.text("")

    # ---------------- verdict
    rep.h("Verdict")
    say(rep, f"- Cell (1), correlation-picked book: {'PASS' if pass1 else 'FAIL'}. TEST Rs {s1['per_month']:+,.0f} a month, t "
             f"{fmt_t(s1['t_months'])} on {s1['months']} months ({s1['trades']} trades); since 2024 Rs {s1_since['total']:+,.0f}.")
    if c2 is not None:
        say(rep, f"- Cell (2), BANKNIFTY/FINNIFTY: {'PASS' if pass2 else 'FAIL'}. TEST Rs {c2['s']['per_month']:+,.0f} a month, "
                 f"t {fmt_t(c2['s']['t_months'])} on {c2['s']['months']} months ({c2['s']['trades']} trades); since 2024 "
                 f"Rs {c2['since']['total']:+,.0f}.")
    else:
        say(rep, "- Cell (2), BANKNIFTY/FINNIFTY: not testable.")
    rep.text("")
    if not (pass1 and (c2 is None or pass2)):
        rep.h("Post-mortem (three lines)", level=3)
        pm = []
        if not pass1:
            pm.append(f"Book: TEST Rs {s1['per_month']:+,.0f} a month (t {fmt_t(s1['t_months'])}); break-even cost {be1:+.4f}% a "
                      f"leg against {leg_pct:.4f}% charged" + (", so the most correlated pairs' 2-sigma stretches did not "
                                                               "snap back within 10 days even before cost." if be1 <= 0 else
                                                               ", so the most correlated pairs' stretches closed a little, by "
                                                               "less than the round-trip cost (row 83's eight hand-picked pairs: "
                                                               "+0.2916%)." if be1 < leg_pct else
                                                               ", so it made money after cost, but too unevenly to clear the "
                                                               "gate."))
        if c2 is not None and not pass2:
            pm.append(f"BANKNIFTY/FINNIFTY: TEST Rs {c2['s']['per_month']:+,.0f} a month (t {fmt_t(c2['s']['t_months'])}); "
                      f"break-even {be2:+.4f}% a leg against {lp2:.4f}% charged"
                      + (", so the owner's own pair drifted apart more often than it snapped back, losing even before cost."
                         if be2 <= 0 else ", so what reversion there was did not cover the cost."))
        pm.append("Not tried and not to be tuned now: other windows, thresholds, numbers of pairs, look-backs or hedge ratios; "
                  "any of them needs its own registered row on data this run has not spent.")
        for l in pm[:3]:
            say(rep, "- " + l)
        rep.text("")

    rep.h("Files")
    say(rep, "91_corr_pairs.py (this test), results/91_corr_pairs.md (this report), results/91_trades.csv (one row per trade: "
             "cell, pair, the month-end it was chosen at, its rank and correlation then, side, entry and exit days, days held, "
             "z at entry and exit, why it ended, window, profit after cost in rupees at Rs 7.5 lakh a leg and as a percent of "
             "one leg), data/row91_indices/ (the two index series for cell 2 and the raw answers from niftyindices.com). "
             "Run: .venv/bin/python 91_corr_pairs.py --save")

    if save:
        parts = [tg.assign(cell="book (graded)"), tc.assign(cell="book with row 83's pairs (context)")]
        if c2 is not None:
            t2 = c2["t"].copy()
            t2["window"] = np.where(t2["entry_date"] < C2_GRADED_FROM, "before FINNIFTY futures",
                                    np.where(t2["exit_date"] <= TEST[1], "TEST", ""))
            parts.append(t2.assign(cell="BANKNIFTY/FINNIFTY", formation=pd.NaT, rank=np.nan, corr=np.nan))
        out = pd.concat(parts, ignore_index=True)
        out["pnl_pct_of_leg_after_cost"] = out["pnl_rs"] / N_LEG * 100
        out["formation"] = pd.to_datetime(out["formation"]).dt.date
        out["entry_date"] = out["entry_date"].dt.date
        out["exit_date"] = out["exit_date"].dt.date
        out = out[["cell", "pair", "formation", "rank", "corr", "side", "entry_date", "exit_date", "hold_days", "z_entry",
                   "z_exit", "exit_reason", "window", "pnl_rs", "pnl_pct_of_leg_after_cost"]]
        tmp = TRADES_CSV.with_suffix(".csv.tmp")
        out.round(4).to_csv(tmp, index=False)
        tmp.replace(TRADES_CSV)
        print(f"[saved {TRADES_CSV.relative_to(ROOT)}]")
    rep.save()


if __name__ == "__main__":
    main()
