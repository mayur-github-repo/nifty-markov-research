"""
Row 69 - DOES NIFTY'S SKEW PREDICT NEXT WEEK'S RETURN? (phase 2: the registered test)

WHY IT EXISTS
Row 65 (results/65_vol_skew.md) printed, after looking and among several reported lines, that across 2023-2026 the week's
NIFTY return rose about 0.71% for each 0.10 of the weekly SKEW (the 25-delta put's implied deviation minus the 25-delta
call's, over the at-the-money one), luck-wobble +2.71. research/skew-return-design.md drew up a clean re-test on NSE's own
daily records of MONTHLY NIFTY options, 2009-2019, years no row has used for this question, and it was registered as
roadmap row 69 before any skew or any return on those years was computed. This script runs row 69 exactly as registered.

RUN
  .venv/bin/python 69_skew_return.py --step0          step zero only: build the cache if missing, measure SKEW and the
                                                      weekly return's wobble, restate the power line; no skew-return figure
  .venv/bin/python 69_skew_return.py --step0 --save   ... and write the step-zero record (once) and a first report
  .venv/bin/python 69_skew_return.py                  everything (needs the step-zero record), prints
  .venv/bin/python 69_skew_return.py --save           ... and writes results/69_skew_return.md
WRITES ONLY data/options/kaggle_amogharyan10/cache/row69_* (the cleaned traded rows and listed expiries to 2019-02-01, the
cleaning counts, the step-zero record) and results/69_skew_return.md (--save). No download. No other option file is read.
The Black-76 solver, the strike rule and the 25-delta interpolation are row 65's own (65_vol_skew.py via importlib).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib
import json
import sys
import textwrap
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

import costs
from mclib import CAPITAL, DD_LIMIT, MARGIN_PCT, check_markdown, size_on_capital, worst_run_rs

m65 = importlib.import_module("65_vol_skew")      # row 65's solve_w, w_at, nearest, ols_nw, Rep: the measure is identical

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "data" / "options" / "kaggle_amogharyan10" / "NIFTY_options.csv"
CACHE = ROOT / "data" / "options" / "kaggle_amogharyan10" / "cache"
C_TRADED = CACHE / "row69_traded_to_2019-02-01.csv.gz"
C_LISTED = CACHE / "row69_listed_expiries_to_2019-02-01.csv.gz"
C_CLEAN = CACHE / "row69_cleaning.json"
STEP0_RECORD = CACHE / "row69_step0_record.json"
FIRST_FULL = CACHE / "row69_first_full_run.json"
REPORT = ROOT / "results" / "69_skew_return.md"
ROADMAP = ROOT / "research" / "roadmap.md"
INDEX = ROOT / "data" / "NIFTY 50_day.csv"

REG_HASH = "6dc3b4565313f750390bfc71dc6140fb8a1826b45ec0f25d933c07b520d59f49"   # row 69's first seven cells, 2026-10-02

# the MANIFEST's counts (data/options/kaggle_amogharyan10/MANIFEST.txt)
MD5 = "cdf712ca03780199b796fd72ee2ae30a"
RAW_ROWS, BLANK_ROWS, DUP_GROUPS, DUP_ROWS, CLEAN_ROWS = 8_704_653, 182_514, 48_706, 98_132, 8_472_713

Z = m65.Z                       # 0.674, the 25-delta point in standard deviations
NW_LAGS = m65.NW_LAGS           # 4, Bartlett
FLOOR = 10                      # contracts traded that day
ZGAP = 1.0                      # the two strikes either side of a 25-delta point may be at most this far apart in z
MIN_LEFT = 5                    # index trading days after the reading day up to and including expiry
CACHE_END = pd.Timestamp("2019-02-01")
OPT_START = pd.Timestamp("2001-06-04")          # NIFTY options launched
THIN_END = pd.Timestamp("2008-12-31")
GRADED_START, GRADED_END = pd.Timestamp("2009-01-02"), pd.Timestamp("2019-01-18")
THIRDS_START = pd.Timestamp("2010-01-08")
POOL = 156
EVENING = {pd.Timestamp(x) for x in ("2010-11-05", "2014-10-23", "2017-10-19")}
LABEL_FIX = {pd.Timestamp("2014-02-27"): pd.Timestamp("2014-02-26"), pd.Timestamp("2018-03-29"): pd.Timestamp("2018-03-28")}
BANDS = (("5-10", 5, 10), ("11-15", 11, 15), ("16-20", 16, 20), ("21 or more", 21, 10_000))
BAND_NAMES = [b[0] for b in BANDS]
HALVES = (("2009-2013", pd.Timestamp("2009-01-01"), pd.Timestamp("2013-12-31")),
          ("2014-2019", pd.Timestamp("2014-01-01"), pd.Timestamp("2019-12-31")))
CARRY = 0.065                   # futures carry, a year (row 17's figure)
LOT_NOW = 65                    # the NIFTY lot in force from January 2026 (row 50), for rupees
LEVEL_DAYS = 60                 # rupees: percent results applied to 65 x the mean of the index file's last 60 closes (row 31)

# registered power line (row 69), for the step-zero comparison
REG = dict(wobble="2.3-2.8", weeks=524, scored=472, se_sd="0.10-0.12", half="0.20-0.25", four5="0.29-0.35",
           per10="0.4-0.5", gap_sd="0.26-0.32", gap2="0.52-0.63", skew_sd="about 0.05 (row 65's weekly SKEW)")
ROW65_PER_SD = 0.37             # % a week per standard deviation of SKEW (0.71% per 0.10 x row 65's TEST wobble 0.052)
ROW65_PER10 = 0.71              # % a week per 0.10 of SKEW


RULES = """\
THE MEASUREMENTS, AS IMPLEMENTED (fixed 2026-10-02 from row 69 and research/skew-return-design.md before any skew or
return on these years was computed; nothing below changes with the data)
    cleaning   NIFTY_options.csv: drop the rows with a blank FH_MARKET_TYPE; of the 2001-2008 duplicate contract-days keep
               the copy with the larger FH_TOT_TRADED_QTY (units). The MANIFEST's counts are asserted. Expiry labels
               27-Feb-2014 and 29-Mar-2018 are read as 26-Feb-2014 and 28-Mar-2018. Contracts = FH_TOT_TRADED_QTY /
               FH_MARKET_LOT. Only FH_CLOSING_PRICE is a price input; FH_LAST_TRADED_PRICE is read only for the check that
               a close is an average; FH_SETTLE_PRICE and FH_UNDERLYING_VALUE are never read.
    index      data/NIFTY 50_day.csv, official closes. Its rows are the index trading days (weekend sessions included
               in counts of days left).
    reading    the last Monday-to-Friday row of each Monday-to-Sunday week, after removing the evening sessions
               2010-11-05, 2014-10-23 and 2017-10-19 (each falls back to the trading day before, asserted).
    contract   the nearest expiry listed that day (any row of that day, expiry after the day) with at least 5 index
               trading days after the reading day up to and including expiry. A roll week is one where that is not the
               nearest listed expiry.
    prices     FH_CLOSING_PRICE of options with at least 10 contracts traded that day on that contract; nothing else.
    skew       row 65's arithmetic on one closing reading: K = the strike nearest the index close among strikes whose call
               and put each traded 10+ (a tie goes to the lower); F = K + call - put; Black-76 undiscounted on F, w solved
               by root-finding (65_vol_skew.solve_w); w_ATM from whichever of the pair is out of the money on F. The
               strikes available to the wings are those whose out-of-the-money option on F (put below F, call at or above)
               traded 10+, one list for both wings. Each point F x exp(-/+0.674 w_ATM) takes the available strike at or
               below it and the one above it (never one further out, never extrapolated); missing if those two are more
               than 1.0 apart in z = ln(K/F)/w_ATM; w at the point = the straight line in z between them
               (65_vol_skew.w_at). SKEW = (w_put - w_call)/w_ATM; put wing = (w_put - w_ATM)/w_ATM; call wing = (w_call -
               w_ATM)/w_ATM; price ratio = the put's price at z = -0.674 over the call's at +0.674, each the straight line
               between the bracketing prices when both brackets are on the out-of-the-money side. Any of the six options
               missing or giving no w: the week is missing, counted with its reason, never filled.
    target     ln(next reading day's index close / this reading day's).
    band       trading days left at the reading: 5-10, 11-15, 16-20, 21 or more.
    gate 1     next-week return = one intercept per band + b SKEW, least squares on every valid graded week (reading days
               2009-01-02 to 2019-01-18) in date order; luck-wobble = b over its Newey-West standard error (Bartlett, 4
               lags, 65_vol_skew.ols_nw). YES if b > 0 and the luck-wobble is above 2.
    gate 2     each valid week from 2010-01-08 is placed by SKEW against the one-third and two-thirds points (numpy's
               linear quantiles) of the SKEW of the same-band weeks among the previous 156 valid graded weeks (2009 on;
               never its own or a later week; fewer than 156 until the pool fills): bottom if below the first point, top
               if above the second, middle otherwise. YES if the average next-week return of the top-third weeks minus that
               of the bottom-third weeks is above zero.
    verdict    YES only if both gates say YES.
    reported   not graded: the plain slope (one intercept) and plain thirds (no bands); the banded slope with three
               controls added: the reading day's own return (index close against the previous index row), the reading
               week's own return (against the previous reading day) and a turn-of-month flag (the target week holds the
               last index row of a calendar month); the halves 2009-2013 and 2014-2019 (slope refitted in each; thirds as
               placed above, split by date); SKEW, each wing and the price ratio by year; the thin years: reading days
               2001-06-08 to 2008-12-26, the same measurement, slope and thirds, the thirds' pool being the previous 156
               valid thin-year weeks and scoring starting at the 53rd valid one, shown apart and never graded.
    trade      reported, not graded: long NIFTY futures from the reading close to the next reading close in every top-third
               week of gate 2 (2010-01-08 on). Back-to-back top-third weeks keep the position. The future bought at entry is
               the contract the reading used (the nearest with 5 or more trading days left), so one week never reaches its
               expiry; a run still held when its contract expires (expiry before the run's exit day, or on a reading day
               the run continues past) rolls into the next monthly, one round trip each time. Profit a week = the target
               return - carry (6.5% a year x calendar days held / 365) - costs.futures_round_trip as a share of the
               contract value (0.0568%), half on entry, half on exit, a full one per roll. The registry's return is the
               log return and it is used as registered.
    rupees     percent results applied to TODAY's contract value: one lot of 65 units x the mean of the last 60 closes in
               data/NIFTY 50_day.csv. Margin 13% of the contract value (mclib.MARGIN_PCT, an assumption, not a SPAN run).
               Risk-managed = the most whole lots whose worst losing run over the trade weeks in date order stays at or
               under 20% of the test capital (mclib.size_on_capital); if one lot already breaks it, that is said. All-in = the
               most lots the margin allows. Profit a month = the total over the scored weeks / the scored weeks x 52 / 12.
    step zero  before any skew-return figure: the wobble (standard deviation) of the graded weeks' return, SKEW's wobble
               within band (around its band means) and its week-to-week carry-over; the registered power line restated
               with them. Saved once to data/options/kaggle_amogharyan10/cache/row69_step0_record.json; every later run
               re-derives it and stops if it differs. Nothing in the rules changes with it."""


# ---------------------------------------------------------------------------------------------------------------- registration

def check_registration() -> str:
    lines = ROADMAP.read_text().splitlines()
    ln = [l for l in lines if l.startswith("| 69 |")]
    assert len(ln) == 1, "roadmap row 69 not found once"
    cells = [c.strip() for c in ln[0].strip().strip("|").split(" | ")]
    h = hashlib.sha256(" | ".join(cells[:7]).encode()).hexdigest()
    assert h == REG_HASH, "roadmap row 69: the registered cells changed since this script was written"
    return ln[0]


# ---------------------------------------------------------------------------------------------------------------- data

def md5_of(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def _dates(cat: pd.Series) -> np.ndarray:
    """A categorical column of 'DD-Mon-YYYY' strings to datetime64, through its categories only."""
    cats = pd.to_datetime(pd.Series(cat.cat.categories), format="%d-%b-%Y").values
    codes = cat.cat.codes.to_numpy()
    out = cats[np.clip(codes, 0, None)]
    out[codes < 0] = np.datetime64("NaT", "ns")
    return out


def build_cache() -> dict:
    """Read NIFTY_options.csv once, clean it as its MANIFEST says, assert the MANIFEST's counts, keep the traded rows and
    the listed expiries up to 2019-02-01."""
    t0 = time.time()
    print(f"  building the cache from {SRC.relative_to(ROOT)} (1.1 GB, read once)", flush=True)
    md5 = md5_of(SRC)
    assert md5 == MD5, f"NIFTY_options.csv MD5 {md5}, MANIFEST says {MD5}"
    cols = ["FH_EXPIRY_DT", "FH_STRIKE_PRICE", "FH_OPTION_TYPE", "FH_MARKET_TYPE", "FH_CLOSING_PRICE",
            "FH_LAST_TRADED_PRICE", "FH_TOT_TRADED_QTY", "FH_MARKET_LOT", "FH_TIMESTAMP"]
    df = pd.read_csv(SRC, usecols=cols, dtype={"FH_EXPIRY_DT": "category", "FH_OPTION_TYPE": "category",
                                               "FH_MARKET_TYPE": "category", "FH_TIMESTAMP": "category",
                                               "FH_STRIKE_PRICE": "float64", "FH_CLOSING_PRICE": "float64",
                                               "FH_LAST_TRADED_PRICE": "float64", "FH_TOT_TRADED_QTY": "float64",
                                               "FH_MARKET_LOT": "float64"})
    print(f"  read {len(df):,} rows in {time.time() - t0:.0f} s", flush=True)
    raw = len(df)
    blank = df["FH_MARKET_TYPE"].isna()
    n_blank = int(blank.sum())
    df = df.loc[~blank].copy()
    df["date"] = _dates(df["FH_TIMESTAMP"])
    df["exp_label"] = _dates(df["FH_EXPIRY_DT"])
    assert df["date"].notna().all() and df["exp_label"].notna().all()
    key = ["date", "exp_label", "FH_STRIKE_PRICE", "FH_OPTION_TYPE"]
    dup = df.duplicated(key, keep=False)
    n_dup_rows = int(dup.sum())
    n_dup_groups = int(df.loc[dup, key].drop_duplicates().shape[0])
    dup_years = sorted({int(y) for y in pd.DatetimeIndex(df.loc[dup, "date"]).year})
    df = df.sort_values(key + ["FH_TOT_TRADED_QTY"]).drop_duplicates(key, keep="last")
    n_clean = len(df)
    print(f"  raw {raw:,}; blank market type {n_blank:,}; duplicate groups {n_dup_groups:,} ({n_dup_rows:,} rows, "
          f"years {dup_years}); clean {n_clean:,}", flush=True)
    assert raw == RAW_ROWS and n_blank == BLANK_ROWS and n_dup_groups == DUP_GROUPS and n_dup_rows == DUP_ROWS \
        and n_clean == CLEAN_ROWS, "the cleaning does not reproduce the MANIFEST's counts"
    df = df.loc[df["date"] <= CACHE_END].copy()
    df["expiry"] = df["exp_label"].map(lambda e: LABEL_FIX.get(e, e))
    listed = df.loc[df["expiry"] > df["date"], ["date", "expiry"]].drop_duplicates().sort_values(["date", "expiry"])
    tr = df.loc[df["FH_TOT_TRADED_QTY"] > 0]
    traded = pd.DataFrame({"date": tr["date"], "expiry": tr["expiry"], "strike": tr["FH_STRIKE_PRICE"].round().astype(int),
                           "type": tr["FH_OPTION_TYPE"].astype(str), "close": tr["FH_CLOSING_PRICE"],
                           "ltp": tr["FH_LAST_TRADED_PRICE"], "qty": tr["FH_TOT_TRADED_QTY"], "lot": tr["FH_MARKET_LOT"]})
    assert np.allclose(tr["FH_STRIKE_PRICE"], traded["strike"]), "a strike is not a whole number"
    traded = traded.sort_values(["date", "expiry", "strike", "type"])
    CACHE.mkdir(parents=True, exist_ok=True)
    traded.to_csv(C_TRADED, index=False, date_format="%Y-%m-%d")
    listed.to_csv(C_LISTED, index=False, date_format="%Y-%m-%d")
    rec = dict(source=str(SRC.relative_to(ROOT)), md5=md5, raw_rows=raw, blank_rows_dropped=n_blank,
               duplicate_groups=n_dup_groups, duplicate_rows=n_dup_rows, duplicate_years=dup_years,
               duplicate_rows_removed=n_dup_rows - n_dup_groups, clean_rows=n_clean,
               traded_rows_kept=len(traded), listed_pairs_kept=len(listed), kept_to=str(CACHE_END.date()),
               built_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    C_CLEAN.write_text(json.dumps(rec, indent=1) + "\n")
    print(f"  cache written in {time.time() - t0:.0f} s: {len(traded):,} traded rows, {len(listed):,} listed "
          f"(day, expiry) pairs", flush=True)
    return rec


def load_options():
    if not (C_TRADED.exists() and C_LISTED.exists() and C_CLEAN.exists()):
        build_cache()
    rec = json.loads(C_CLEAN.read_text())
    assert rec["md5"] == MD5 and rec["clean_rows"] == CLEAN_ROWS and rec["blank_rows_dropped"] == BLANK_ROWS
    tr = pd.read_csv(C_TRADED, parse_dates=["date", "expiry"])
    li = pd.read_csv(C_LISTED, parse_dates=["date", "expiry"])
    assert len(tr) == rec["traded_rows_kept"] and len(li) == rec["listed_pairs_kept"]
    tr["contracts"] = np.where(tr["lot"] > 0, tr["qty"] / tr["lot"], 0.0)
    return tr, li, rec


def load_index() -> pd.Series:
    ix = pd.read_csv(INDEX, parse_dates=["date"])
    ix["date"] = ix["date"].dt.normalize()
    s = ix.set_index("date")["close"].sort_index().astype(float)
    assert not s.index.duplicated().any()
    return s


def reading_days(ix: pd.Series) -> pd.DatetimeIndex:
    d = ix.index[(ix.index >= OPT_START) & (ix.index <= CACHE_END)]
    for e in EVENING:
        prev = ix.index[ix.index < e].max()
        assert e in d and prev.isocalendar()[1] == e.isocalendar()[1], f"evening session {e.date()}: fallback not in its week"
    d = d[(d.dayofweek < 5) & ~d.isin(list(EVENING))]
    iso = d.isocalendar()
    rd = pd.Series(d, index=d).groupby([iso["year"].to_numpy(), iso["week"].to_numpy()]).max().sort_values()
    rd = pd.DatetimeIndex(rd.to_numpy())
    for e in EVENING:   # the week's reading is the trading day before the evening session
        prev = ix.index[ix.index < e].max()
        assert prev in rd, f"evening session {e.date()}: the trading day before is not the week's reading day"
    return rd


def band_of(left: int) -> str:
    for name, lo, hi in BANDS:
        if lo <= left <= hi:
            return name
    return "under 5"


# ---------------------------------------------------------------------------------------------------------------- measure

def measure_day(day, S, h_day: pd.DataFrame, exps: list, idx_dates: np.ndarray) -> dict:
    """One closing reading, row 65's arithmetic with row 69's strike and floor rules."""
    rec = dict(date=day, S=S, valid=False, why="")
    left = {e: int(np.searchsorted(idx_dates, np.datetime64(e), side="right")
                   - np.searchsorted(idx_dates, np.datetime64(day), side="right")) for e in exps}
    cands = [e for e in exps if left[e] >= MIN_LEFT]
    if not cands:
        rec["why"] = "no listed contract with 5 or more trading days left"
        return rec
    E = cands[0]
    rec.update(expiry=E, days_left=left[E], band=band_of(left[E]), roll=bool(E != exps[0]))
    h = h_day[(h_day["expiry"] == E) & (h_day["contracts"] >= FLOOR)]
    px = {("close", int(k), t): float(c) for k, t, c in zip(h["strike"], h["type"], h["close"])}
    info = {(int(k), t): (float(c), float(l), float(n)) for k, t, c, l, n in
            zip(h["strike"], h["type"], h["close"], h["ltp"], h["contracts"])}
    calls = set(int(k) for k in h.loc[h["type"] == "CE", "strike"])
    puts = set(int(k) for k in h.loc[h["type"] == "PE", "strike"])
    both = np.array(sorted(calls & puts))
    if len(both) == 0:
        rec["why"] = "no at-the-money pair: no strike whose call and put each traded 10 contracts"
        return rec
    K = m65.nearest(S, both)
    c, p = px[("close", K, "CE")], px[("close", K, "PE")]
    F = K + c - p
    w_atm = m65.solve_w(c, F, K, True) if K >= F else m65.solve_w(p, F, K, False)
    rec.update(K=K, F=F, w_atm=w_atm, atm_call=c, atm_put=p)
    if not (np.isfinite(w_atm) and w_atm > 0):
        rec["why"] = "the at-the-money option's close gives no implied deviation"
        return rec
    nb = [k for k in both if k != K]
    nb = sorted(nb, key=lambda k: (abs(k - K), k))[:2]
    gaps = []
    for k in nb:   # parity check: at the strikes next to K, the call's and the put's w on F should agree
        wc, wp = m65.solve_w(px[("close", int(k), "CE")], F, k, True), m65.solve_w(px[("close", int(k), "PE")], F, k, False)
        if np.isfinite(wc) and np.isfinite(wp):
            gaps.append(abs(wc - wp) / w_atm)
    rec["parity_gap"] = float(np.median(gaps)) if gaps else np.nan
    avail = np.array(sorted([k for k in calls if k >= F] + [k for k in puts if k < F]))
    whys, fresh, minc = [], [], []
    for side, zt in (("put", -Z), ("call", Z)):
        target = F * np.exp(zt * w_atm)
        lo, hi = avail[avail <= target], avail[avail > target]
        if len(lo) == 0:
            whys.append(f"no strike at or below the 25-delta {side} point traded 10 contracts")
            continue
        if len(hi) == 0:
            whys.append(f"no strike above the 25-delta {side} point traded 10 contracts")
            continue
        klo, khi = int(lo.max()), int(hi.min())
        zlo, zhi = np.log(klo / F) / w_atm, np.log(khi / F) / w_atm
        rec[f"zgap_{side}"] = zhi - zlo
        if zhi - zlo > ZGAP:
            whys.append(f"the two {side} strikes either side of the point are {zhi - zlo:.2f} apart in z (over 1.0)")
            continue
        wlo, plo = m65.w_at(px, "close", klo, F)
        whi, phi = m65.w_at(px, "close", khi, F)
        if not (np.isfinite(wlo) and np.isfinite(whi)):
            bad = [str(k) for k, w in ((klo, wlo), (khi, whi)) if not np.isfinite(w)]
            whys.append(f"the {side} bracket's close at strike {', '.join(bad)} gives no implied deviation")
            continue
        frac = (zt - zlo) / (zhi - zlo)
        rec[f"w_{side}"] = wlo + (whi - wlo) * frac
        same_side = (khi < F) if side == "put" else (klo >= F)
        rec[f"p_{side}"] = (plo + (phi - plo) * frac) if same_side else np.nan
        rec[f"k_{side}"] = f"{klo}/{khi}"
        for k in (klo, khi):
            cl, lt, n = info[(k, "CE" if k >= F else "PE")]
            fresh.append(not np.isclose(cl, lt))
            minc.append(n)
    if whys:
        rec["why"] = "; ".join(whys)
        return rec
    rec["skew"] = (rec["w_put"] - rec["w_call"]) / w_atm
    rec["put_wing"] = (rec["w_put"] - w_atm) / w_atm
    rec["call_wing"] = (rec["w_call"] - w_atm) / w_atm
    rec["ratio"] = rec["p_put"] / rec["p_call"] if np.isfinite(rec["p_put"]) and np.isfinite(rec["p_call"]) else np.nan
    rec["wings_averaged"] = bool(all(fresh))
    rec["thinnest_wing_contracts"] = float(min(minc))
    rec["valid"] = True
    return rec


def build_weeks(ix: pd.Series, tr: pd.DataFrame, li: pd.DataFrame) -> pd.DataFrame:
    rd = reading_days(ix)
    idx_dates = ix.index.to_numpy()
    by_day = {d: g for d, g in tr.groupby("date")}
    exps_by_day = {d: sorted(g["expiry"]) for d, g in li.groupby("date")}
    rows = []
    for i, day in enumerate(rd):
        if day > GRADED_END:
            break
        S = float(ix.loc[day])
        h = by_day.get(day)
        exps = exps_by_day.get(day, [])
        if h is None or not exps:
            rows.append(dict(date=day, S=S, valid=False, why="no option rows that day"))
        else:
            rows.append(measure_day(day, S, h, exps, idx_dates))
        nxt = rd[i + 1]
        prev_rd = rd[i - 1] if i > 0 else pd.NaT
        prev_ix = ix.index[ix.index < day].max()
        rows[-1].update(next_date=nxt, target=np.log(float(ix.loc[nxt]) / S),
                        day_ret=np.log(S / float(ix.loc[prev_ix])),
                        week_ret=(np.log(S / float(ix.loc[prev_rd])) if pd.notna(prev_rd) else np.nan))
    W = pd.DataFrame(rows)
    # turn-of-month flag: the target week (date, next_date] holds the last index row of a calendar month
    ends = pd.Series(ix.index, index=ix.index).groupby(ix.index.to_period("M")).max().to_numpy()
    W["tom"] = [bool(((ends > np.datetime64(a)) & (ends <= np.datetime64(b))).any()) for a, b in zip(W["date"], W["next_date"])]
    W["graded"] = (W["date"] >= GRADED_START) & (W["date"] <= GRADED_END)
    W["thin"] = W["date"] <= THIN_END
    W["year"] = W["date"].dt.year
    return W


# ---------------------------------------------------------------------------------------------------------------- step zero

def within_band_sd(V: pd.DataFrame) -> float:
    r = V["skew"] - V.groupby("band")["skew"].transform("mean")
    return float(np.sqrt((r ** 2).sum() / (len(V) - V["band"].nunique())))


def step0(W: pd.DataFrame) -> dict:
    G = W[W["graded"]]
    V = G[G["valid"]].sort_values("date")
    n, n_sc = len(V), int((V["date"] >= THIRDS_START).sum())
    sig = float(V["target"].std(ddof=1))
    sd_w = within_band_sd(V)
    se = sig / np.sqrt(n) * 100                       # % a week, per standard deviation of SKEW within band
    per10 = 0.10 / sd_w                               # standard deviations in 0.10 of SKEW
    gap_sd = sig * np.sqrt(2 / (n_sc / 3)) * 100
    pass_at = lambda eff: float(norm.cdf(eff / se - 2))
    P = dict(weeks=len(G), valid=n, scored=n_sc, ret_sd=sig * 100, ret_sd_all=float(G["target"].std(ddof=1)) * 100,
             skew_mean=float(V["skew"].mean()), skew_median=float(V["skew"].median()), skew_sd=float(V["skew"].std(ddof=1)),
             skew_sd_within=sd_w, skew_carry=float(m65.lag1(V["skew"].to_numpy())),
             band_counts={b: int((V["band"] == b).sum()) for b in BAND_NAMES}, roll_weeks=int(G["roll"].sum()),
             se_sd=se, half_sd=2 * se, four5_sd=(2 + norm.ppf(0.8)) * se,
             half_per10=2 * se * per10, four5_per10=(2 + norm.ppf(0.8)) * se * per10,
             gap_sd=gap_sd, gap2=2 * gap_sd,
             row65_sd_pass=pass_at(ROW65_PER_SD), row65_half_sd_pass=pass_at(ROW65_PER_SD / 2),
             row65_per10_as_sd=ROW65_PER10 / per10, row65_per10_pass=pass_at(ROW65_PER10 / per10),
             atm_week_rms=float(np.sqrt(np.mean((V["w_atm"] * np.sqrt(5 / V["days_left"])) ** 2))) * 100)
    return {k: (round(v, 10) if isinstance(v, float) else v) for k, v in P.items()}


def step0_record(P: dict, save: bool) -> dict:
    if STEP0_RECORD.exists():
        rec = json.loads(STEP0_RECORD.read_text())
        for k, v in P.items():
            r = rec["figures"][k]
            same = (abs(r - v) < 1e-9) if isinstance(v, float) else (r == v)
            assert same, f"step zero re-derived {k} = {v}, the record says {r}"
        return rec
    rec = dict(figures=P, saved_at=None)
    if save:
        rec["saved_at"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        CACHE.mkdir(parents=True, exist_ok=True)
        STEP0_RECORD.write_text(json.dumps(rec, indent=1, default=str) + "\n")
        print(f"  step zero saved to {STEP0_RECORD.relative_to(ROOT)} at {rec['saved_at']}", flush=True)
    return rec


def print_step0(P):
    print(f"step zero: graded weeks {P['weeks']}, valid {P['valid']}, scored from {THIRDS_START.date()} {P['scored']}; "
          f"bands {P['band_counts']}; roll weeks {P['roll_weeks']}")
    print(f"  weekly return wobble {P['ret_sd']:.3f}% (registered 2.3-2.8%); at-the-money implied week {P['atm_week_rms']:.2f}%")
    print(f"  SKEW mean {P['skew_mean']:.4f} median {P['skew_median']:.4f} sd {P['skew_sd']:.4f} within band "
          f"{P['skew_sd_within']:.4f}; carry-over {P['skew_carry']:+.3f}")
    print(f"  slope luck-wobble per sd {P['se_sd']:.3f}%; passes half the time at {P['half_sd']:.3f}% per sd "
          f"({P['half_per10']:.3f}% per 0.10), four in five at {P['four5_sd']:.3f}% ({P['four5_per10']:.3f}% per 0.10)")
    print(f"  thirds gap wobble {P['gap_sd']:.3f}% (2 wobbles {P['gap2']:.3f}%); pass chance at row 65's 0.37%/sd "
          f"{P['row65_sd_pass']:.2f}, at half {P['row65_half_sd_pass']:.2f}; row 65's 0.71% per 0.10 = "
          f"{P['row65_per10_as_sd']:.3f}%/sd here, pass {P['row65_per10_pass']:.2f}")


# ---------------------------------------------------------------------------------------------------------------- the test

def fit_slope(V: pd.DataFrame, banded=True, controls=()) -> dict:
    V = V.sort_values("date")
    y = V["target"].to_numpy(float)
    if banded:
        present = [b for b in BAND_NAMES if (V["band"] == b).any()]
        base = [(V["band"] == b).to_numpy(float) for b in present]
    else:
        present, base = ["all"], [np.ones(len(V))]
    X = np.column_stack(base + [V["skew"].to_numpy(float)] + [V[c].to_numpy(float) for c in controls])
    beta, se, u = m65.ols_nw(y, X, NW_LAGS)
    k = len(present)
    sd = within_band_sd(V) if banded else float(V["skew"].std(ddof=1))
    out = dict(n=len(V), b=float(beta[k]), se=float(se[k]), t=float(beta[k] / se[k]), sd=sd,
               per10=float(beta[k]) * 0.10 * 100, per_sd=float(beta[k]) * sd * 100,
               intercepts={b: float(beta[i]) * 100 for i, b in enumerate(present)})
    out["controls"] = {c: dict(b=float(beta[k + 1 + j]), t=float(beta[k + 1 + j] / se[k + 1 + j])) for j, c in enumerate(controls)}
    out["resid"] = u
    return out


def place_thirds(V: pd.DataFrame, start: pd.Timestamp, banded=True, strict=True) -> pd.DataFrame:
    """Each valid week from `start`: bottom / middle / top third of SKEW against the same-band weeks among the previous
    POOL valid weeks of V (never its own or a later week)."""
    V = V.sort_values("date").reset_index(drop=True)
    third, q1s, q2s, npool = [None] * len(V), [np.nan] * len(V), [np.nan] * len(V), [0] * len(V)
    for i in range(len(V)):
        if V.at[i, "date"] < start:
            continue
        prev = V.iloc[max(0, i - POOL):i]
        assert (prev["date"] < V.at[i, "date"]).all()
        if banded:
            prev = prev[prev["band"] == V.at[i, "band"]]
        if len(prev) < 3:
            assert not strict, f"{V.at[i, 'date'].date()}: only {len(prev)} weeks to cut thirds from"
            npool[i] = len(prev)
            continue
        q1, q2 = np.quantile(prev["skew"].to_numpy(float), [1 / 3, 2 / 3])
        x = V.at[i, "skew"]
        third[i] = "bottom" if x < q1 else ("top" if x > q2 else "middle")
        q1s[i], q2s[i], npool[i] = q1, q2, len(prev)
    V["third"], V["cut1"], V["cut2"], V["pool"] = third, q1s, q2s, npool
    return V


def gap_of(S: pd.DataFrame) -> dict:
    t, b = S.loc[S["third"] == "top", "target"], S.loc[S["third"] == "bottom", "target"]
    m = S.loc[S["third"] == "middle", "target"]
    se = np.sqrt(t.var(ddof=1) / len(t) + b.var(ddof=1) / len(b)) if len(t) > 1 and len(b) > 1 else np.nan
    gap = (t.mean() - b.mean()) * 100
    return dict(n=int(S["third"].notna().sum()), n_top=len(t), n_mid=len(m), n_bot=len(b), top=t.mean() * 100,
                mid=m.mean() * 100, bot=b.mean() * 100, gap=gap, gap_se=se * 100, gap_t=gap / (se * 100))


def monthly_expiries(li: pd.DataFrame) -> list:
    ex = sorted(set(li["expiry"]))
    ex = [e for e in ex if pd.Timestamp("2001-06-01") <= e <= pd.Timestamp("2019-03-31")]
    per_month = pd.Series(ex).groupby(pd.Series(ex).dt.to_period("M")).size()
    assert (per_month == 1).all(), "more than one expiry in a month before 2019-03"
    return ex


def trade_line(S: pd.DataFrame, expiries: list, V_rs: float) -> pd.DataFrame:
    """Long futures in every top-third week; S = scored weeks in date order with third, target, next_date, expiry."""
    S = S.sort_values("date").reset_index(drop=True)
    top = (S["third"] == "top").to_numpy()
    nxt_is_next = np.r_[S["date"].to_numpy()[1:] == S["next_date"].to_numpy()[:-1], False]
    held_next = np.r_[top[1:], False] & nxt_is_next
    held_prev = np.r_[False, top[:-1] & nxt_is_next[:-1]]
    c_rt = costs.futures_round_trip(V_rs) / V_rs
    ex = np.array(expiries, dtype="datetime64[ns]")
    rows, E_held = [], None
    for i in range(len(S)):
        if not top[i]:
            E_held = None
            continue
        t, t2 = S.at[i, "date"], S.at[i, "next_date"]
        entry, exit_ = bool(not held_prev[i]), bool(not held_next[i])
        if entry:
            E_held = S.at[i, "expiry"]
        rolls = 0
        while E_held < t2 or (E_held == t2 and not exit_):
            rolls += 1
            E_held = pd.Timestamp(ex[np.searchsorted(ex, np.datetime64(E_held), side="right")])
        carry = CARRY * (t2 - t).days / 365
        cost = c_rt / 2 * entry + c_rt / 2 * exit_ + c_rt * rolls
        net = S.at[i, "target"] - carry - cost
        rows.append(dict(date=t, next_date=t2, entry=entry, exit=exit_, rolls=rolls, carry=carry, cost=cost,
                         net=net, rs=net * V_rs, days=(t2 - t).days))
    return pd.DataFrame(rows)


def trade_stats(T: pd.DataFrame) -> dict:
    n = len(T)
    sd = T["net"].std(ddof=1)
    return dict(weeks=n, runs=int(T["entry"].sum()), rolls=int(T["rolls"].sum()), mean=T["net"].mean() * 100,
                t=T["net"].mean() / (sd / np.sqrt(n)), win=(T["net"] > 0).mean() * 100, worst=T["net"].min() * 100,
                best=T["net"].max() * 100, total=T["net"].sum() * 100, drag=(T["carry"] + T["cost"]).mean() * 100,
                carry=T["carry"].mean() * 100, cost=T["cost"].mean() * 100)


def stambaugh(V: pd.DataFrame, fit: dict) -> dict:
    """Size of the small-sample bias of a persistent predictor (design note 9.5): bias of b ~ -(cov(u, v) / var(v)) x
    (1 + 3 rho) / n, u the return residual, v SKEW's own surprise next week (an AR(1) residual)."""
    V = V.sort_values("date").reset_index(drop=True)
    x = V["skew"].to_numpy(float)
    nxt_ok = V["next_date"].to_numpy()[:-1] == V["date"].to_numpy()[1:]
    a, rho = np.polyfit(x[:-1][nxt_ok], x[1:][nxt_ok], 1)[::-1]
    v = x[1:] - (a + rho * x[:-1])
    u = fit["resid"][:-1]
    m = nxt_ok
    cov = np.cov(u[m], v[m])[0, 1]
    var = np.var(v[m], ddof=1)
    bias = -(cov / var) * (1 + 3 * rho) / len(V)
    dskew = np.diff(x)[m]
    wk = V["week_ret"].to_numpy(float)[1:][m]
    return dict(rho=rho, bias=bias, bias_t=bias / fit["se"], corr_change_return=float(np.corrcoef(dskew, wk)[0, 1]))


def run_test(W: pd.DataFrame, ix: pd.Series, li: pd.DataFrame) -> dict:
    X = {}
    G = W[W["graded"] & W["valid"]].sort_values("date")
    T = W[W["thin"] & W["valid"]].sort_values("date")
    # gate 1 and gate 2 (graded)
    X["slope"] = fit_slope(G, banded=True)
    Gb = place_thirds(G, THIRDS_START, banded=True)
    Sb = Gb[Gb["date"] >= THIRDS_START]
    X["thirds"] = gap_of(Sb)
    X["gate1"] = X["slope"]["b"] > 0 and X["slope"]["t"] > 2
    X["gate2"] = X["thirds"]["gap"] > 0
    X["verdict"] = X["gate1"] and X["gate2"]
    X["thirds_table"] = {g: dict(n=int((Sb["third"] == g).sum()), skew=Sb.loc[Sb["third"] == g, "skew"].mean(),
                                 ret=Sb.loc[Sb["third"] == g, "target"].mean() * 100,
                                 up=(Sb.loc[Sb["third"] == g, "target"] > 0).mean() * 100,
                                 sd=Sb.loc[Sb["third"] == g, "target"].std(ddof=1) * 100)
                         for g in ("bottom", "middle", "top")}
    X["thirds_all"] = dict(n=len(Sb), skew=Sb["skew"].mean(), ret=Sb["target"].mean() * 100, up=(Sb["target"] > 0).mean() * 100,
                           sd=Sb["target"].std(ddof=1) * 100)
    # reported beside
    X["plain"] = fit_slope(G, banded=False)
    Gp = place_thirds(G, THIRDS_START, banded=False)
    X["plain_thirds"] = gap_of(Gp[Gp["date"] >= THIRDS_START])
    ctrl = ("day_ret", "week_ret", "tom")
    G2 = G.assign(tom=G["tom"].astype(float))
    X["ctrl"] = fit_slope(G2, banded=True, controls=ctrl)
    X["halves"] = {}
    for name, a, b in HALVES:
        H = G[(G["date"] >= a) & (G["date"] <= b)]
        Sh = Sb[(Sb["date"] >= a) & (Sb["date"] <= b)]
        X["halves"][name] = dict(slope=fit_slope(H, banded=True), thirds=gap_of(Sh))
    # the thin years, shown apart, never graded
    X["thin_slope"] = fit_slope(T, banded=True)
    t_start = T["date"].iloc[52]
    Tb = place_thirds(T, t_start, banded=True, strict=False)
    X["thin_thirds"] = gap_of(Tb[Tb["date"] >= t_start])
    X["thin_unplaced"] = int(((Tb["date"] >= t_start) & Tb["third"].isna()).sum())
    X["thin_start"] = t_start
    X["thin_bands"] = {b: int((T["band"] == b).sum()) for b in BAND_NAMES}
    # the trade line, reported
    level = float(ix.iloc[-LEVEL_DAYS:].mean())
    V_rs = LOT_NOW * level
    expiries = monthly_expiries(li)
    TL = trade_line(Sb, expiries, V_rs)
    X["trade"] = TL
    X["trade_stats"] = trade_stats(TL)
    X["trade_halves"] = {name: trade_stats(TL[(TL["date"] >= a) & (TL["date"] <= b)]) for name, a, b in HALVES}
    X["level"], X["V_rs"], X["c_rt"] = level, V_rs, costs.futures_round_trip(V_rs) / V_rs
    X["level_from"], X["level_to"] = ix.index[-LEVEL_DAYS].date(), ix.index[-1].date()
    margin = V_rs * MARGIN_PCT / 100
    sz = size_on_capital(TL["rs"].to_numpy(), margin)
    X["sizing"] = sz
    X["scored_weeks"] = len(Sb)
    X["per_month_1lot"] = TL["rs"].sum() / len(Sb) * 52 / 12
    X["worst_week_rs"] = TL["rs"].min()
    # checks
    X["stambaugh"] = stambaugh(G, X["slope"])
    X["parity_gap"] = float(G["parity_gap"].median())
    X["parity_gap90"] = float(G["parity_gap"].quantile(0.9))
    X["pool_min"] = int(Sb["pool"].min())
    X["first_cut_pool"] = int(Sb["pool"].iloc[0])
    X["Sb"], X["Gb"], X["Tb"] = Sb, Gb, Tb
    return X


def print_test(X):
    s, g = X["slope"], X["thirds"]
    print(f"GATE 1 slope b {s['b']:+.5f} per unit SKEW = {s['per10']:+.3f}% per 0.10, {s['per_sd']:+.3f}% per sd; NW t "
          f"{s['t']:+.2f} on {s['n']} weeks -> {'YES' if X['gate1'] else 'NO'}")
    print(f"GATE 2 thirds top {g['top']:+.3f}% mid {g['mid']:+.3f}% bottom {g['bot']:+.3f}% gap {g['gap']:+.3f}% "
          f"(t {g['gap_t']:+.2f}) on {g['n']} weeks ({g['n_top']}/{g['n_mid']}/{g['n_bot']}) -> {'YES' if X['gate2'] else 'NO'}")
    print(f"VERDICT {'YES' if X['verdict'] else 'NO'}")
    p, pt = X["plain"], X["plain_thirds"]
    print(f"plain slope {p['per10']:+.3f}%/0.10 t {p['t']:+.2f}; plain gap {pt['gap']:+.3f}% t {pt['gap_t']:+.2f}")
    c = X["ctrl"]
    print(f"controls slope {c['per10']:+.3f}%/0.10 t {c['t']:+.2f}; " + ", ".join(f"{k} {v['b']:+.4f} (t {v['t']:+.2f})"
                                                                           for k, v in c["controls"].items()))
    for k, v in X["halves"].items():
        print(f"half {k}: slope {v['slope']['per10']:+.3f}%/0.10 t {v['slope']['t']:+.2f} n {v['slope']['n']}; gap "
              f"{v['thirds']['gap']:+.3f}% t {v['thirds']['gap_t']:+.2f} n {v['thirds']['n']}")
    ts, tt = X["thin_slope"], X["thin_thirds"]
    print(f"thin slope {ts['per10']:+.3f}%/0.10 t {ts['t']:+.2f} n {ts['n']} bands {X['thin_bands']}; thin gap {tt['gap']:+.3f}% "
          f"t {tt['gap_t']:+.2f} n {tt['n']} from {X['thin_start'].date()}")
    st = X["trade_stats"]
    print(f"trade: {st['weeks']} weeks, {st['runs']} runs, {st['rolls']} rolls; mean {st['mean']:+.3f}% a traded week (t "
          f"{st['t']:+.2f}); win {st['win']:.0f}%; worst {st['worst']:+.2f}%; drag {st['drag']:.3f}% (carry {st['carry']:.3f}, "
          f"cost {st['cost']:.3f})")
    sz = X["sizing"]
    print(f"rupees at level {X['level']:,.0f} x {LOT_NOW} = Rs {X['V_rs']:,.0f}; cost {X['c_rt'] * 100:.4f}%; margin "
          f"{sz['margin_per_lot']:,.0f}; risk lots {sz['risk_lots']} (fits {sz['fits_limit']}), all-in {sz['all_in_lots']}; "
          f"1 lot: Rs {X['per_month_1lot']:,.0f} a month, worst run Rs {sz['dd_per_lot']:,.0f}")
    sb = X["stambaugh"]
    print(f"stambaugh: rho {sb['rho']:.3f} bias {sb['bias'] * 0.10 * 100:+.4f}%/0.10 = {sb['bias_t']:+.2f} wobbles; corr(dSKEW, "
          f"week ret) {sb['corr_change_return']:+.3f}; parity gap median {X['parity_gap']:.4f} p90 {X['parity_gap90']:.4f}; "
          f"pool min {X['pool_min']} first {X['first_cut_pool']}")


# ---------------------------------------------------------------------------------------------------------------- report helpers

def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)

    def numeric(c):
        v = [str(x) for x in df[c]]
        return all(x == "n/a" or x.replace(",", "").replace("+", "").replace("-", "").replace(".", "").replace("%", "")
                   .replace(" ", "").replace("/", "").replace("(", "").replace(")", "").isdigit() for x in v)
    out = ["| " + " | ".join(str(c) for c in cols) + " |",
           "|" + "|".join("---:" if numeric(c) else ":---" for c in cols) + "|"]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(out)


class Rep(m65.Rep):
    """Row 65's report writer; tables here left-align their text columns."""

    def table(self, one_row, cols, df, says, noticing=None):
        self.p(one_row)
        for name, meaning in cols:
            assert name in df.columns, name
            self.lines += textwrap.wrap(f"{name}: {meaning}", 140, initial_indent="- ", subsequent_indent="  ",
                                        break_on_hyphens=False)
        assert [c for c, _ in cols] == list(df.columns), (list(df.columns), [c for c, _ in cols])
        self.lines += ["", md_table(df), ""]
        self.p("What this table says: " + says)
        if noticing:
            self.p("Worth noticing: " + noticing)


def f(x, nd=2, sign=False, pct=False):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "n/a"
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s + ("%" if pct else "")


def rs(x, sign=False):
    if x is None or not np.isfinite(x):
        return "n/a"
    return f"{x:+,.0f}" if sign else f"{x:,.0f}"


def wrap_code(text, width=118):
    out = []
    for para in text.split("\n"):
        out += textwrap.wrap(para, width, break_on_hyphens=False, break_long_words=False) or [""]
    return "\n".join(out)


def reason_class(why: str) -> str:
    if why.startswith("no at-the-money pair"):
        return "no at-the-money pair"
    if "at-the-money option" in why:
        return "the at-the-money close gives no implied deviation"
    put, call = "put" in why, "call" in why
    return "both points not covered" if (put and call) else ("put point not covered" if put else
                                                             ("call point not covered" if call else why))


def year_table(W: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for y, g in W.groupby("year"):
        v = g[g["valid"]]
        lab = f"{y}" + (" (from June)" if y == 2001 else (" (to 01-18)" if y == 2019 else ""))
        rows.append({"year": lab, "reading weeks": len(g), "valid weeks": len(v),
                     "middle SKEW": f(v["skew"].median(), 3), "SKEW's wobble": f(v["skew"].std(ddof=1), 3),
                     "put wing": f(v["put_wing"].median(), 3, sign=True), "call wing": f(v["call_wing"].median(), 3, sign=True),
                     "put price over call price": f(v["ratio"].median(), 2),
                     "middle at-the-money w, %": f(v["w_atm"].median() * 100, 1),
                     "wing closes all averaged, %": f(v["wings_averaged"].mean() * 100, 0),
                     "thinnest wing option, contracts": rs(v["thinnest_wing_contracts"].median())})
    return pd.DataFrame(rows)


YEAR_COLS = [("year", "the calendar year of the reading day"),
             ("reading weeks", "weeks whose last regular session fell in that year"),
             ("valid weeks", "weeks with a SKEW reading (all six options traded 10+ contracts and gave an implied deviation)"),
             ("middle SKEW", "the middle week's SKEW: (25-delta put's w - 25-delta call's w) / at-the-money w; no unit"),
             ("SKEW's wobble", "its standard deviation from week to week within the year; no unit"),
             ("put wing", "how much more the 25-delta put is charged than the at-the-money option, as a share of it, middle week"),
             ("call wing", "the same for the 25-delta call (negative = charged less), middle week"),
             ("put price over call price", "the model-free check: the 25-delta put's price over the 25-delta call's, middle week"),
             ("middle at-the-money w, %", "the at-the-money implied move to expiry, percent of the index, middle week"),
             ("wing closes all averaged, %", "share of valid weeks in which all four wing closes differ from that option's last trade, "
                                             "so each is NSE's late-session average rather than one stale print"),
             ("thinnest wing option, contracts", "contracts traded that day by the least-traded of the four wing options, "
                                                 "middle week")]


def lost_table(W: pd.DataFrame) -> pd.DataFrame:
    L = W[~W["valid"]]
    return pd.DataFrame({"reading day": L["date"].dt.strftime("%Y-%m-%d"), "days-left band": L["band"].fillna("n/a"),
                         "trading days left": L["days_left"].map(lambda x: "n/a" if pd.isna(x) else f"{int(x)}"),
                         "roll week": L["roll"].map(lambda x: "yes" if x is True else ("no" if x is False else "n/a")),
                         "why it is missing": L["why"]})


def thin_lost_table(T: pd.DataFrame) -> pd.DataFrame:
    L = T[~T["valid"]].copy()
    L["cls"] = L["why"].map(reason_class)
    rows = []
    for c, g in L.groupby("cls"):
        rows.append({"reason": c, "weeks lost": len(g), "the weeks (reading days)": ", ".join(g["date"].dt.strftime("%Y-%m-%d"))})
    return pd.DataFrame(rows).sort_values("weeks lost", ascending=False)


def step0_table(P: dict) -> pd.DataFrame:
    bc = P["band_counts"]
    rows = [
        ("weeks for the slope (valid graded weeks)", f"{REG['weeks']}", f"{P['valid']} of {P['weeks']}"),
        ("weeks for the thirds (from 2010-01-08)", f"{REG['scored']}", f"{P['scored']}"),
        ("weeks in each days-left band: 5-10 / 11-15 / 16-20 / 21 or more", "125 / 122 / 122 / 156 (with the lost week)",
         " / ".join(str(bc[b]) for b in BAND_NAMES)),
        ("roll weeks (the next month's contract is read)", "118", f"{P['roll_weeks']}"),
        ("wobble of the weekly return, %", REG["wobble"], f(P["ret_sd"], 2)),
        ("at-the-money implied one-week move, %, the typical size (root of the average square)", "2.8",
         f(P["atm_week_rms"], 2)),
        ("SKEW: middle value / wobble", "not known before", f"{f(P['skew_median'], 3)} / {f(P['skew_sd'], 3)}"),
        ("SKEW's wobble within its band", REG["skew_sd"], f(P["skew_sd_within"], 3)),
        ("SKEW's week-to-week carry-over (1 = all of it is still there next week, 0 = none)", "0.7 (in the simulation)",
         f(P["skew_carry"], 2, sign=True)),
        ("slope's luck-wobble, % a week per wobble of SKEW", REG["se_sd"], f(P["se_sd"], 3)),
        ("slope that passes half the time, % a week per wobble (per 0.10 of SKEW)", f"{REG['half']} ({REG['per10']})",
         f"{f(P['half_sd'], 3)} ({f(P['half_per10'], 3)})"),
        ("slope that passes four times in five, % a week per wobble (per 0.10 of SKEW)", REG["four5"],
         f"{f(P['four5_sd'], 3)} ({f(P['four5_per10'], 3)})"),
        ("wobble of the top-minus-bottom-third gap, % a week (two wobbles)", f"{REG['gap_sd']} ({REG['gap2']})",
         f"{f(P['gap_sd'], 3)} ({f(P['gap2'], 3)})"),
        ("chance the slope gate passes if row 65's line is real at its size, 0.37% a week per wobble", "86-95%",
         f"{P['row65_sd_pass'] * 100:.0f}%"),
        ("the same at half that size", "32-45%", f"{P['row65_half_sd_pass'] * 100:.0f}%"),
        ("row 65's 0.71% per 0.10 of SKEW, read in this SKEW's wobble: % a week per wobble, and the chance", "not computed",
         f"{f(P['row65_per10_as_sd'], 3)}, {P['row65_per10_pass'] * 100:.0f}%"),
    ]
    return pd.DataFrame(rows, columns=["input", "registered", "measured on the graded weeks"])


STEP0_COLS = [("input", "the quantity; a wobble is a standard deviation; 'per wobble of SKEW' means per one standard deviation "
                        "of SKEW within its days-left band"),
              ("registered", "the value row 69 assumed, from outside the graded weeks"),
              ("measured on the graded weeks", "the value on the 2009-01-02 to 2019-01-18 weeks, before any skew-return figure")]


def head_terms(rep):
    rep.p("The new terms, in plain words (the rest are in GLOSSARY.md):")
    rep.bullets([
        "implied volatility: the size of move an option's price charges for, found by running the price backwards through the "
        "Black-76 formula. Here it is kept in total units over the option's remaining life (w): 5% means the price expects a "
        "typical move of about 5% by expiry.",
        "skew (SKEW): how much more implied volatility the 25-delta put is charged than the 25-delta call, as a share of the "
        "at-the-money figure. 0.17 means the put is charged 17% of the at-the-money volatility more than the call.",
        "delta: how much an option's price moves per point of the index. A 25-delta option moves about a quarter as much as the "
        "index; it sits about 0.674 implied deviations from the forward price.",
        "forward price (F): the index level the options themselves imply for expiry, F = strike + call price - put price at the "
        "at-the-money strike. z is a strike's distance from F counted in at-the-money implied deviations: ln(strike / F) / w.",
        "slope: how much next week's return changes, on average, for each step up in SKEW; fitted by least squares (the line "
        "that misses the weeks by the least, squared).",
        "luck-wobble (the t-stat): how many times bigger a result is than the amount chance alone moves it; above 2 is the bar.",
        "Newey-West: a way of computing the luck-wobble that allows neighbouring weeks to move together, so a run of similar "
        "weeks is not counted as many independent ones (4 weeks either side, Bartlett weights).",
        "days-left band: the trading days left to the option's expiry at the reading, in four groups: 5-10, 11-15, 16-20, "
        "21 or more. A monthly reading's days left runs in a fixed cycle, so each band gets its own average return.",
        "thirds: each week is called low, middle or high skew against the weeks before it in the same band, never against "
        "itself or later weeks.",
        "worst losing run (drawdown): the largest fall of the running rupee total from a high point to a later low.",
    ])


def section_rules(rep, reg):
    rep.h("## The rule, as registered (row 69, printed as written)")
    rep.p("The script stops if the registered cells of row 69 ever change (a SHA-256 check of its first seven cells). Below "
          "the row are the measurements as implemented, fixed before any skew or return on these years was computed.")
    rep.code("ROADMAP ROW 69, AS REGISTERED 2026-10-02 FROM research/skew-return-design.md BEFORE ANY SKEW OR RETURN ON THESE "
             "YEARS WAS COMPUTED\n(printed as written, wrapped)\n\n" + wrap_code(reg) + "\n\n" + RULES)


def section_step0(rep, P, S0):
    rep.h("## Step zero, done before any skew-return figure")
    rep.p("Row 69 asked for one measurement before anything was related to anything: how much the graded weeks' return "
          "wobbles, and how much SKEW wobbles within its band. With them the registered power line is restated. "
          "Nothing in the rules changes with it.")
    rep.table("One row is one input to the power check (how big a real effect would have to be for this test to see it): "
              "the figure registered, and the figure measured on the graded weeks.", STEP0_COLS, step0_table(P),
              "the graded weeks look as registered: the weekly return wobbles 2.45% and the slope gate needs about "
              f"{P['half_sd']:.2f}% a week per wobble of SKEW to pass half the time.",
              f"SKEW wobbles {P['skew_sd_within']:.3f} within its band, a little more than the 0.05 assumed, so 0.10 of "
              f"SKEW is {0.10 / P['skew_sd_within']:.2f} wobbles of it and the half-the-time bar is about "
              f"{P['half_per10']:.2f}% a week per 0.10 of SKEW, a little below the registered 0.4-0.5%.")
    rep.p("The chances in the last three rows use the bell curve: a true slope worth x luck-wobbles is measured at x "
          "give or take 1, so it passes as often as that lands above 2. The design's simulation (3,000 histories, four "
          "bands, SKEW carrying over 0.7) gave 86-95% and 32-45%; the measured chances fall inside those ranges.")
    saved = S0.get("saved_at") or "not saved yet"
    rep.p(f"Timing: the step-zero record (data/options/kaggle_amogharyan10/cache/row69_step0_record.json) was saved at "
          f"{saved} on the script's clock, before any slope, third or trade was computed. Every later run re-derives it "
          f"and stops if a figure differs.")


def section_weeks(rep, W, crec, full=False):
    G, T = W[W["graded"]], W[W["thin"]]
    rep.h("## The weeks: used and lost")
    rep.p(f"The option file was cleaned as its MANIFEST says, and the script asserts the MANIFEST's counts: "
          f"{crec['raw_rows']:,} rows read, {crec['blank_rows_dropped']:,} blank rows dropped, "
          f"{crec['duplicate_rows_removed']:,} duplicate copies removed ({crec['duplicate_groups']:,} contract-days, "
          f"all in {', '.join(str(y) for y in crec['duplicate_years'])}), {crec['clean_rows']:,} rows left.")
    V = G[G["valid"] & (G["year"] <= 2018)]
    ym = V.groupby("year")["skew"].median()
    wm = V.groupby("year")["w_atm"].median() * 100
    lo_y, hi_y = int(ym.idxmin()), int(ym.idxmax())
    rep.table("One row is one calendar year of graded reading weeks (each week's last regular session), on the nearest "
              "monthly contract with at least 5 trading days left.", YEAR_COLS, year_table(G),
              f"NIFTY's monthly put is charged {ym.min() * 100:.0f}-{ym.max() * 100:.0f}% of the at-the-money volatility "
              f"more than the call at 25 delta in the middle week of every full graded year, and "
              f"{V['wings_averaged'].mean() * 100:.0f}% of wing prices are late-session averages.",
              f"SKEW was lowest in {lo_y} ({ym.min():.3f}) and highest in {hi_y} ({ym.max():.3f}), while the at-the-money "
              f"price fell from {wm.loc[2010:2013].mean():.1f}% a month in 2010-2013 to {wm.loc[2017:2018].mean():.1f}% in "
              f"2017-2018: the tilt steepened as the market calmed.")
    rep.table("One row is one graded week that has no SKEW reading.",
              [("reading day", "the week's last regular session"),
               ("days-left band", "trading days to expiry at the reading, grouped"),
               ("trading days left", "index trading days after the reading day up to and including expiry"),
               ("roll week", "yes if the nearest monthly had under 5 days left, so the next month was read"),
               ("why it is missing", "the first rule that failed")],
              lost_table(G),
              f"of {len(G)} graded weeks only one is lost, the roll week of 2009-01-23, as the design's count said; no "
              f"week was lost to a close that gives no implied deviation.")
    tl = thin_lost_table(T)
    Lc = T[~T["valid"]].assign(cls=lambda d: d["why"].map(reason_class))
    c37 = Lc[(Lc["year"] >= 2003) & (Lc["year"] <= 2007)]["cls"].value_counts().to_dict()
    c37.setdefault("call point not covered", 0)
    c08 = Lc[Lc["year"] == 2008]["cls"].value_counts().to_dict()
    rep.table("One row is one reason a thin-year week (2001-06 to 2008-12, shown apart, never graded) has no SKEW reading, "
              "with every lost week listed.",
              [("reason", "the side that failed: no strike traded 10 contracts at or beyond the 25-delta point, or the two "
                          "strikes either side were more than 1.0 apart in z, or no at-the-money pair traded"),
               ("weeks lost", "how many reading weeks"),
               ("the weeks (reading days)", "each lost week's last regular session")],
              tl,
              f"{int((~T['valid']).sum())} of {len(T)} thin-year weeks are lost; in 2003-2007 {c37['call point not covered']} "
              f"of the {sum(c37.values())} losses were for want of a traded call strike beyond the 25-delta call point, as "
              f"the design found.",
              f"in 2008 the losses moved to the put side ({c08.get('put point not covered', 0)} put, "
              f"{c08.get('call point not covered', 0)} call), in that year's falls: the weeks a skew-return test most needs "
              f"are the ones the thin years cannot read.")


def slope_table(X) -> pd.DataFrame:
    def row(name, sl, th):
        return {"version": name, "weeks": sl["n"], "slope per 0.10 of SKEW, % a week": f(sl["per10"], 3, sign=True),
                "per wobble of SKEW, % a week": f(sl["per_sd"], 3, sign=True), "Newey-West luck-wobble": f(sl["t"], 2, sign=True),
                "weeks placed in thirds": (th["n"] if th else "n/a"),
                "top minus bottom third, % a week": (f(th["gap"], 3, sign=True) if th else "n/a"),
                "luck-wobble of the gap": (f(th["gap_t"], 2, sign=True) if th else "n/a")}
    H = X["halves"]
    return pd.DataFrame([
        row("GRADED: one average per days-left band, 2009-2019", X["slope"], X["thirds"]),
        row("plain: one average for all weeks, thirds without bands", X["plain"], X["plain_thirds"]),
        row("graded fit plus the three controls", X["ctrl"], None),
        row("half: 2009-2013 (100-point strike grid)", H["2009-2013"]["slope"], H["2009-2013"]["thirds"]),
        row("half: 2014-2019 (50-point strike grid)", H["2014-2019"]["slope"], H["2014-2019"]["thirds"]),
        row("THIN YEARS 2001-06 to 2008-12, shown apart, never graded", X["thin_slope"], X["thin_thirds"])])


SLOPE_COLS = [("version", "which weeks, and how the fit treats the days-left bands; only the first row is graded"),
              ("weeks", "valid weeks in the fit"),
              ("slope per 0.10 of SKEW, % a week", "how much more NIFTY returned the next week, on average, when SKEW was 0.10 "
                                                   "higher (row 65's unit: +0.71)"),
              ("per wobble of SKEW, % a week", "the same per one standard deviation of SKEW in those weeks (around its band "
                                               "averages; overall for the plain row), the unit of the power line"),
              ("Newey-West luck-wobble", "the slope over its luck-wobble, allowing neighbouring weeks to move together; "
                                         "above +2 passes"),
              ("weeks placed in thirds", "weeks the thirds rule scored (from 2010-01-08; thin years from their 53rd valid week)"),
              ("top minus bottom third, % a week", "the average next-week return of the high-skew third minus that of the "
                                                   "low-skew third"),
              ("luck-wobble of the gap", "the gap over its luck-wobble (the two groups' weeks treated as independent)")]


def thirds_table(X) -> pd.DataFrame:
    rows = []
    names = {"bottom": "low skew (bottom third)", "middle": "middle third", "top": "high skew (top third)"}
    for g in ("bottom", "middle", "top"):
        r = X["thirds_table"][g]
        rows.append({"group": names[g], "weeks": r["n"], "average SKEW": f(r["skew"], 3),
                     "average next-week return, %": f(r["ret"], 3, sign=True), "weeks the index rose, %": f(r["up"], 0)})
    a = X["thirds_all"]
    rows.append({"group": "all scored weeks", "weeks": a["n"], "average SKEW": f(a["skew"], 3),
                 "average next-week return, %": f(a["ret"], 3, sign=True), "weeks the index rose, %": f(a["up"], 0)})
    g = X["thirds"]
    rows.append({"group": "high minus low (GATE 2)", "weeks": "n/a", "average SKEW": "n/a",
                 "average next-week return, %": f(g["gap"], 3, sign=True), "weeks the index rose, %": "n/a"})
    return pd.DataFrame(rows)


THIRDS_COLS = [("group", "where the week's SKEW fell against the one-third and two-thirds points of the same-band weeks among "
                         "the previous 156 valid weeks"),
               ("weeks", "scored weeks in the group, 2010-01-08 to 2019-01-18"),
               ("average SKEW", "the group's average SKEW; no unit"),
               ("average next-week return, %", "NIFTY's return over the following week, averaged (official closes; the log "
                                               "return, for moves this size almost the same as the percent change)"),
               ("weeks the index rose, %", "share of the group's weeks in which NIFTY ended the next week higher")]


def ctrl_table(X) -> pd.DataFrame:
    c = X["ctrl"]
    k = c["controls"]
    return pd.DataFrame([
        {"term": "SKEW", "what it measures": "% a week per 0.10 of SKEW", "size": f(c["per10"], 3, sign=True),
         "Newey-West luck-wobble": f(c["t"], 2, sign=True)},
        {"term": "the reading day's own return", "what it measures": "% next week per 1% move on the reading day",
         "size": f(k["day_ret"]["b"] * 100 / 100, 3, sign=True), "Newey-West luck-wobble": f(k["day_ret"]["t"], 2, sign=True)},
        {"term": "the reading week's own return", "what it measures": "% next week per 1% move in the week just ended",
         "size": f(k["week_ret"]["b"], 3, sign=True), "Newey-West luck-wobble": f(k["week_ret"]["t"], 2, sign=True)},
        {"term": "turn-of-month flag", "what it measures": "% a week more when the next week holds the month's last trading day",
         "size": f(k["tom"]["b"] * 100, 3, sign=True), "Newey-West luck-wobble": f(k["tom"]["t"], 2, sign=True)}])


CTRL_COLS = [("term", "one input of the fit (each days-left band also has its own average, not shown)"),
             ("what it measures", "the unit of the size"),
             ("size", "its fitted effect on next week's return"),
             ("Newey-West luck-wobble", "the size over its luck-wobble; beyond 2 either way is more than luck")]


def trade_table(X) -> pd.DataFrame:
    rows = []
    for name, st in [("2010-01-08 to 2019-01-25, all", X["trade_stats"])] + [(f"half: {k.replace('2009', '2010')}", v)
                                                                           for k, v in X["trade_halves"].items()]:
        rows.append({"stretch": name, "top-third weeks held": st["weeks"], "separate holds": st["runs"],
                     "rolls paid": st["rolls"], "average a traded week after cost and carry, %": f(st["mean"], 3, sign=True),
                     "luck-wobble": f(st["t"], 2, sign=True), "weeks in profit, %": f(st["win"], 0),
                     "worst week, %": f(st["worst"], 2, sign=True), "all traded weeks added up, %": f(st["total"], 1, sign=True)})
    return pd.DataFrame(rows)


TRADE_COLS = [("stretch", "which reading weeks (the halves split by reading day: 2010-01-08 to 2013, and 2014 to 2019-01-18)"),
              ("top-third weeks held", "weeks long one lot of NIFTY futures"),
              ("separate holds", "runs of back-to-back top-third weeks, each one entry and one exit"),
              ("rolls paid", "times a held run outlived its contract and moved to the next month, one round trip each"),
              ("average a traded week after cost and carry, %", "the week's index return minus the futures carry and the "
                                                                "The discount broker charges, percent of the contract value"),
              ("luck-wobble", "that average over its luck-wobble (weeks treated as independent)"),
              ("weeks in profit, %", "share of held weeks that made money after cost and carry"),
              ("worst week, %", "the single worst held week"),
              ("all traded weeks added up, %", "the sum of the held weeks' results, percent of one contract's value")]


def money_table(X) -> pd.DataFrame:
    sz = X["sizing"]
    rows = []
    for name, lots in (("risk-managed" + ("" if sz["fits_limit"] else ": no size fits, one lot is the smallest"),
                        sz["risk_lots"]), ("all-in", sz["all_in_lots"])):
        dd = sz["dd_per_lot"] * lots
        rows.append({"size": name, "lots of 65": lots, "margin needed, Rs": rs(sz["margin_per_lot"] * lots),
                     "profit a held week, Rs": rs(X["trade"]["rs"].mean() * lots, sign=True),
                     "profit a month, Rs": rs(X["per_month_1lot"] * lots, sign=True),
                     "worst losing run, Rs": rs(-dd, sign=True), "worst losing run, % of capital": f(dd / CAPITAL * 100, 0),
                     "worst single week, Rs": rs(X["worst_week_rs"] * lots, sign=True)})
    return pd.DataFrame(rows)


MONEY_COLS = [("size", "risk-managed = the most lots whose worst losing run stays within 20% of the test capital; all-in = the most "
                       "lots the margin allows"),
              ("lots of 65", "NIFTY futures lots of 65 units (today's lot)"),
              ("margin needed, Rs", "the exchange margin blocked, assumed 13% of the contract value"),
              ("profit a held week, Rs", "the average held week after cost and carry"),
              ("profit a month, Rs", "the total after cost and carry over the 472 scored weeks, per week x 52 / 12"),
              ("worst losing run, Rs", "the largest fall of the running rupee total from a high point to a later low"),
              ("worst losing run, % of capital", "the same as a share of the test capital"),
              ("worst single week, Rs", "the worst held week")]


def report_full(reg, W, P, S0, crec, X, ix) -> str:
    rep = Rep()
    s, g, st, sz = X["slope"], X["thirds"], X["trade_stats"], X["sizing"]
    yes = "YES" if X["verdict"] else "NO"
    far = (ROW65_PER10 - s["per10"]) / (s["se"] * 0.10 * 100)
    one_lot_dd = sz["dd_per_lot"]
    rep.raw(f"Does NIFTY's skew predict next week's return on 2009-2018, years never used for this question? {yes}.")
    rep.raw("")
    if sz["fits_limit"]:
        line2 = (f"The reported trade line, long NIFTY futures in the high-skew weeks, made about Rs "
                 f"{rs(X['per_month_1lot'] * sz['risk_lots'])} a month on the test capital after cost and carry at the risk-managed "
                 f"size of {sz['risk_lots']} lot(s) of 65, worst losing run Rs {rs(sz['risk_dd'])} ({sz['risk_dd_pct']:.0f}%).")
    else:
        line2 = (f"The reported trade line, long NIFTY futures in the high-skew weeks, made about Rs {rs(X['per_month_1lot'])} a "
                 f"month on the test capital after cost and carry at one lot of 65; even one lot's worst losing run, Rs "
                 f"{rs(one_lot_dd)} ({one_lot_dd / CAPITAL * 100:.0f}% of capital), breaks the 20% limit.")
    rep.p(line2)
    rep.h("# Row 69 - does NIFTY's skew predict next week's return? The clean re-test on monthly options, 2009-2019")
    rep.p("Terms are explained in plain words in GLOSSARY.md (project root); the new ones are listed after this summary.")
    rep.p("What was tested. At each week's last close (usually a Friday) from 2009 to January 2019, the script measured "
          "NIFTY's skew on the nearest monthly options: how much dearer the 25-delta put is than the equally distant call. "
          "It used NSE's own closing prices and row 65's exact recipe. It then asked whether a steeper skew was followed by "
          "a better week for the index. No row had measured a skew before 2019.")
    rep.p(f"What happened. The index did a little better after steep-skew weeks, but not by more than luck: "
          f"{s['per10']:+.2f}% a week per 0.10 of SKEW, a luck-wobble (the t-stat: how many times bigger a result is than "
          f"chance alone moves it) of {s['t']:.2f} against a bar of 2. The high-skew third of weeks beat the low-skew "
          f"third by {g['gap']:.2f}% a week, also inside luck. The answer is {yes}.")
    rep.p(f"What it means for row 65's line. Row 65 saw +0.71% a week per 0.10 of SKEW in 2023-2026 after looking. This "
          f"test would have passed {P['row65_sd_pass'] * 100:.0f}-{P['row65_per10_pass'] * 100:.0f}% of the time if that "
          f"line were real at its size. The ten untouched years show about {s['per10'] / ROW65_PER10 * 100:.0f}% of it, so "
          f"row 65's line was most likely the luck of looking. What no file here can check is an effect that lives only in "
          f"weekly options, or only after 2019.")
    head_terms(rep)
    section_rules(rep, reg)
    section_step0(rep, P, S0)
    section_weeks(rep, W, crec, full=True)

    # ---- the gate
    rep.h("## The gate: does SKEW predict next week's return?")
    rep.table("One row is one version of the two measurements: the slope of next week's return on SKEW, and the gap between "
              "high-skew and low-skew weeks. Only the first row is graded.", SLOPE_COLS, slope_table(X),
              f"on the graded weeks the slope is small and inside luck ({s['t']:+.2f}), and no version reaches 2.",
              f"the slope lives in the first half ({X['halves']['2009-2013']['slope']['per10']:+.2f}% per 0.10) and is gone "
              f"in the second ({X['halves']['2014-2019']['slope']['per10']:+.2f}%), when SKEW was steepest.")
    rep.p(f"Gate 1 asked whether next week's return rises with SKEW by more than luck would explain, once each days-left "
          f"band has its own average. It rose {s['per10']:.2f}% a week per 0.10 of SKEW across {s['n']} weeks, "
          f"{s['t']:.2f} luck-wobbles, below the bar of 2, so it {'passes' if X['gate1'] else 'fails'}.")
    rep.table("One row is one group of scored weeks, placed by their SKEW against earlier same-band weeks only.",
              THIRDS_COLS, thirds_table(X),
              f"high-skew weeks were followed by {X['thirds_table']['top']['ret']:+.2f}% and low-skew weeks by "
              f"{X['thirds_table']['bottom']['ret']:+.2f}%, a gap of {g['gap']:+.2f}% a week at {g['gap_t']:.2f} luck-wobbles.",
              f"the thirds are uneven ({g['n_top']} high, {g['n_mid']} middle, {g['n_bot']} low) because SKEW trended: cut points "
              f"from the three years before lag a SKEW that fell in 2011-2014 and rose in 2015-2018.")
    rep.p(f"Gate 2 asked whether the high-skew third of weeks returned more the next week than the low-skew third. It did, "
          f"by {g['gap']:.2f}% a week across {g['n']} scored weeks, so it {'passes' if X['gate2'] else 'fails'}; the design "
          f"says this gate guards against a slope made by a few weeks, not against luck.")
    rep.p(f"Both gates had to pass. Gate 1 {'passed' if X['gate1'] else 'failed'} and gate 2 "
          f"{'passed' if X['gate2'] else 'failed'}, so the answer is {yes}.")
    rep.p(f"Against row 65's size. Row 65's +0.71% per 0.10 of SKEW sits {far:.1f} luck-wobbles above the graded slope, "
          f"so these years reject it at its reported size. They cannot rule out a small effect: two luck-wobbles either "
          f"side of the slope run from {s['per10'] - 2 * s['se'] * 10:+.2f}% to {s['per10'] + 2 * s['se'] * 10:+.2f}% a week "
          f"per 0.10 of SKEW.")

    # ---- reported beside
    rep.h("## Reported beside, not graded")
    c = X["ctrl"]
    rep.table("One row is one input of the graded fit with the three registered controls added.", CTRL_COLS, ctrl_table(X),
              f"the controls leave the SKEW slope where it was ({c['per10']:+.2f}% per 0.10, against {s['per10']:+.2f}% "
              f"without them), so stale wing prices on a moving day are not hiding or making a skew effect.",
              f"the reading day's own move carries into the next week ({c['controls']['day_ret']['t']:+.2f} luck-wobbles). "
              f"README notes that NSE's official close, a 30-minute average, inflates day-to-day carry-over by construction, "
              f"so this is not a trade on its own.")
    T = W[W["thin"]]
    tt, ts = X["thin_thirds"], X["thin_slope"]
    rep.table("One row is one calendar year of the thin years (2001-06 to 2008-12), measured by the same rule, shown apart "
              "and never graded.", YEAR_COLS, year_table(T),
              f"before 2009 the skew was flat at first and steepened year by year "
              f"({T[T['valid'] & (T['year'] == 2002)]['skew'].median():+.3f} in 2002, "
              f"{T[T['valid'] & (T['year'] == 2008)]['skew'].median():+.3f} in 2008), on wing options trading tens to "
              f"hundreds of contracts where the graded years trade thousands.",
              f"because SKEW kept rising, {tt['n_top']} of the {tt['n']} thin-year weeks placed in thirds land in the high "
              f"third, so their gap ({tt['gap']:+.2f}% a week) rests on {tt['n_bot']} low-skew weeks; it says nothing.")

    # ---- the trade line
    rep.h("## The trade line (reported, not graded)")
    rep.p(f"Long one lot of NIFTY futures from the reading close to the next in every high-skew week of gate 2. Every figure "
          f"is after the discount broker's charges ({X['c_rt'] * 100:.4f}% of the contract value a round trip, from costs.py) and the "
          f"futures carry (6.5% a year): together {st['drag']:.2f}% a traded week on average.")
    rep.table("One row is one stretch of the trade line's weeks.", TRADE_COLS, trade_table(X),
              f"the line made {st['mean']:+.2f}% a traded week after cost and carry, {st['t']:.2f} luck-wobbles: inside luck.",
              f"2014-2019 held twice as many weeks as 2010-2013 and made less on each: the steepening skew of 2015-2018 "
              f"put most of those weeks in the high third.")
    rep.p(f"Rupees. Percent results are applied to today's contract value: one lot of {LOT_NOW} units x "
          f"{X['level']:,.0f}, the mean of the index file's last {LEVEL_DAYS} closes ({X['level_from']} to "
          f"{X['level_to']}), Rs {X['V_rs']:,.0f}. The margin is assumed at {MARGIN_PCT:.0f}% of that, "
          f"Rs {sz['margin_per_lot']:,.0f} a lot (mclib.MARGIN_PCT, not a SPAN run).")
    rep.table("One row is one size of the trade line on the test capital, 2010-01-08 to 2019-01-25.", MONEY_COLS, money_table(X),
              f"at one lot the line made about Rs {rs(X['per_month_1lot'])} a month, and its worst losing run, "
              f"Rs {rs(one_lot_dd)}, is {one_lot_dd / CAPITAL * 100:.0f}% of capital: "
              + ("within the 20% limit." if sz["fits_limit"] else "even one lot breaks the 20% limit."),
              f"all-in, the worst run (Rs {rs(sz['all_in_dd'])}) is more than the whole capital.")

    # ---- checks
    rep.h("## Checks")
    G = W[W["graded"]]
    sb = X["stambaugh"]
    rec_full = json.loads(FIRST_FULL.read_text()) if FIRST_FULL.exists() else {}
    rep.bullets([
        f"Registration: row 69's first seven cells hash to the value fixed in the script before any data was read; the "
        f"script stops if they change.",
        f"Data: NIFTY_options.csv matches the MANIFEST's MD5 ({crec['md5']}); the cleaning reproduces its counts exactly. "
        f"FH_SETTLE_PRICE and FH_UNDERLYING_VALUE are never read; the index comes from data/NIFTY 50_day.csv. No other "
        f"option file was opened.",
        f"Order: step zero was saved at {S0['saved_at']}; the first full run, which computed the first slope, started at "
        f"{rec_full.get('first_full_run_started', 'n/a')} (data/options/kaggle_amogharyan10/cache/row69_*.json). Every run "
        f"re-derives step zero and stops if a figure differs.",
        f"Weeks: {len(G)} graded reading days (2009-01-02 to 2019-01-18), {int(G['valid'].sum())} valid; the three evening "
        f"sessions fall back to the trading day before (asserted); days left run {int(G['days_left'].min())} to "
        f"{int(G['days_left'].max())}; {int(G['roll'].sum())} roll weeks. All match the design's count.",
        f"No look-ahead in the thirds: every cut uses only earlier weeks (asserted). The first scored week was cut on "
        f"{X['first_cut_pool']} same-band weeks; the smallest pool was {X['pool_min']}.",
        f"Parity: at the two strikes next to the at-the-money one, the call's and the put's implied deviation on the parity "
        f"forward differ by {X['parity_gap'] * 100:.1f}% of the at-the-money figure in the middle week (90th percentile "
        f"{X['parity_gap90'] * 100:.1f}%): small against a SKEW of about 17%.",
        f"Small-sample bias of a slowly changing predictor (Stambaugh): SKEW carries over {sb['rho']:.2f} a week, but its "
        f"weekly changes are unrelated to the week's return (correlation {sb['corr_change_return']:+.2f}), so the bias is "
        f"{abs(sb['bias_t']):.2f} luck-wobbles.",
        f"Trade line: {st['runs']} separate holds and {st['rolls']} rolls; the future is the contract the reading used, "
        f"so a single week never reaches its expiry. Carry {st['carry']:.3f}% and charges {st['cost']:.3f}% a traded week "
        f"on average.",
    ])

    rep.h("## The three things to take away")
    rep.item(f"1. On ten years no test had used for this question, NIFTY's skew did not predict next week's return: "
             f"{s['per10']:+.2f}% a week per 0.10 of SKEW, {s['t']:.2f} luck-wobbles, where the bar was 2.")
    rep.item(f"2. Row 65's +0.71% line sits {far:.1f} luck-wobbles above what 2009-2019 shows, and this test would have "
             f"seen it {P['row65_sd_pass'] * 100:.0f}-{P['row65_per10_pass'] * 100:.0f}% of the time: it was most likely the "
             f"luck of looking, not a lasting property of NIFTY's skew.")
    rep.item(f"3. Long futures in the high-skew weeks made about Rs {rs(X['per_month_1lot'])} a month at one lot after cost "
             f"and carry, inside luck ({st['t']:.2f}), with a worst run of {one_lot_dd / CAPITAL * 100:.0f}% of capital. "
             f"There is no trade here.")
    text = rep.text()
    if rep.long:
        print("  paragraphs over 4 lines:", rep.long)
    return text


def report_step0(reg, W, P, S0, crec) -> str:
    rep = Rep()
    rep.p("Row 69, step zero only: the graded test has not been run yet. This file is replaced by the full report.")
    rep.p("Terms are explained in plain words in GLOSSARY.md (project root).")
    head_terms(rep)
    section_rules(rep, reg)
    section_step0(rep, P, S0)
    section_weeks(rep, W, crec)
    text = rep.text()
    if rep.long:
        print("  paragraphs over 4 lines:", rep.long)
    return text


# ---------------------------------------------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step0", action="store_true")
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    reg = check_registration()
    ix = load_index()
    tr, li, crec = load_options()
    W = build_weeks(ix, tr, li)
    P = step0(W)
    print_step0(P)
    S0 = step0_record(P, save=a.step0 and a.save)
    if a.step0:
        if a.save:
            text = report_step0(reg, W, P, S0, crec)
            REPORT.write_text(text)
            print(f"  wrote {REPORT.relative_to(ROOT)} (step zero only)")
            for pr in check_markdown(REPORT):
                print("  markdown:", pr)
        return
    assert S0.get("saved_at"), "run --step0 --save first: the step-zero record must exist before any skew-return figure"
    if not FIRST_FULL.exists():
        FIRST_FULL.write_text(json.dumps(dict(first_full_run_started=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                              step0_saved_at=S0["saved_at"]), indent=1) + "\n")
    X = run_test(W, ix, li)
    print_test(X)
    if a.save:
        text = report_full(reg, W, P, S0, crec, X, ix)
        REPORT.write_text(text)
        print(f"  wrote {REPORT.relative_to(ROOT)}")
        for pr in check_markdown(REPORT):
            print("  markdown:", pr)


if __name__ == "__main__":
    main()
