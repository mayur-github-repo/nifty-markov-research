"""
Row 62 - THE REAL BID-ASK, AND WHETHER THE CLOSING DIP IS IN THE QUOTES.

WHY IT EXISTS
Every option test in this project charged an ASSUMED half-spread of Rs 0.50 per unit per leg per side (the gap between
the mid-price and the price an order really gets). This file measures the real one from NSE option-chain snapshots that
carry the best bid, the best ask, their quantities and the last trade, about one snapshot a minute (Kaggle
gmshroff/option-chains), and asks whether the at-the-money straddle's MID-QUOTE falls into the close the way its last
trade does (row 60's closing dip). Then it shows what the measured spread does to rows 48, 50, 56, 57 and 60.

RUN
  .venv/bin/python 62_real_spread.py --build [--versions 5 10 ...] [--raw-dir DIR]   download, extract, delete the raw
  .venv/bin/python 62_real_spread.py                                                 measure and print
  .venv/bin/python 62_real_spread.py --save                                          ... and write the report
  .venv/bin/python 62_real_spread.py --refresh-manifest     recount the manifest's snapshot columns from the compact file
                                                            with the snapshot rule as amended (the build does it too)
WRITES ONLY data/options/gmshroff_nifty_compact.csv.gz and data/options/gmshroff_manifest.csv (--build) and
results/62_real_spread.md (--save). Raw files go to --raw-dir (default: a new temporary folder) one at a time and are
deleted as soon as their compact rows are on disk. kagglehub's output_dir is used, so its cache is never written.
Never reads data/options/kaggle_rahultr1 (the months rows 60 and 61 are graded on).
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import shutil
import sys
import tempfile
import textwrap
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from costs import option_round_trip

ROOT = Path(__file__).resolve().parent
COMPACT = ROOT / "data" / "options" / "gmshroff_nifty_compact.csv.gz"
MANIFEST = ROOT / "data" / "options" / "gmshroff_manifest.csv"
REPORT = ROOT / "results" / "62_real_spread.md"
INDEX_MINUTE = ROOT / "data" / "NIFTY 50_minute.csv"
PANEL = ROOT / "data" / "options" / "nifty_daily_panel.csv.gz"
ROADMAP = ROOT / "research" / "roadmap.md"
NOTES = ROOT / "NOTES.md"
DATASET = "gmshroff/option-chains"
LIST_URL = "https://www.kaggle.com/api/v1/datasets/list/gmshroff/option-chains?datasetVersionNumber={v}"
FORBIDDEN = (pd.Timestamp("2025-01-01"), pd.Timestamp("2025-07-02"))
V1_NEIGHBOUR = 2                                                  # v1 holds BANKNIFTY only; see SEEN_BEFORE
PLAN = [V1_NEIGHBOUR] + list(range(5, 71, 5)) + [95, 100, 105, 110, 115, 117]
LOT = 75
ASSUMED_H = 0.50
WINDOW = 500                                                      # strikes kept: within 500 points of the index
STEP = 50

REGISTRATION = (
    "| 62 | THE REAL BID-ASK, AND WHETHER THE CLOSING DIP IS IN THE QUOTES (registered 2026-10-02 before any gmshroff "
    "snapshot was read) | from NSE option-chain snapshots with bid and ask, about one a minute: (a) for the "
    "nearest-weekly NIFTY at-the-money call and put, the quoted spread (ask minus bid, in rupees and as a percent of "
    "the mid-price) by time of day (09:15-09:20, 09:20-10:00, each hour from 10:00 to 15:00, 15:00-15:15, "
    "15:15-15:25, 15:25-15:30) and by days to expiry (0, 1, 2 or more); (b) the at-the-money straddle's MID-quote "
    "(the average of bid and ask) at the snapshots nearest 15:00, 15:15 and 15:25 and the last before 15:30, against "
    "its last-traded price at the same snapshots, ordinary days and expiry days apart, the strike fixed at 15:00 as "
    "in row 60 | gmshroff/option-chains on Kaggle: weekly versions chosen by date from 2022-04 to 2024-10 (the "
    "Kaggle chains' years, where the dip was found) and from 2025-07 to 2025-12 (the workbook's months), NEVER a "
    "version covering 2025-01-01 to 2025-07-02, the months rows 60 and 61 are graded on | descriptive; every date "
    "used is listed | none, this measures a cost | no pass or fail: it reports (a) the median at-the-money "
    "half-spread at 15:15-15:30 on ordinary days, the number every option row has assumed at Rs 0.50, and (b) the "
    "mid-quote straddle's average fall from 15:00 to the last snapshot before 15:30 on ordinary days, with its "
    "t-stat and the share of the last-trade fall it accounts for: if the mid falls too, a buyer can collect the "
    "dip; if only last trades fall, it is trades printing at the bid | not run | PROPOSED |")

RULES = """\
THE MEASUREMENTS AND DECISION RULES (fixed 2026-10-02 before the build ran; printed in the report as written)
    source     Kaggle gmshroff/option-chains, one CSV per day of NSE option-chain snapshots (every expiry and
               strike: best bid and ask with their quantities, last trade, cumulative volume, open interest, the
               underlying index), fetched one file at a time with kagglehub's `path` argument. Taken, as the brief
               lists them: the NIFTY files of every fifth version from v5 to v70 (2023-09 to 2024-12) and of v95,
               v100, v105, v110, v115 and v117 (2025-07 to 2025-12). v1 (2022) holds BANKNIFTY only, so it is
               replaced by its neighbour v2 (NIFTY, Aug 2023), as the brief says for a broken version.
    forbidden  never a file dated 2025-01-01 to 2025-07-02: each file's date is read from its name before the
               download, and its snapshot dates from its datetime column alone after it; a file with any snapshot
               in that window is deleted with no other column read, and logged.
    clock      snapshot stamps are India time (+05:30 stamps converted; unstamped ones taken as India time). A
               snapshot on a date that is not a trading day of data/NIFTY 50_minute.csv is dropped and counted.
    index      the reference index at a snapshot = the close of the one-minute bar of data/NIFTY 50_minute.csv
               labelled with the snapshot's minute (labels are the start of the minute), clipped to that day's
               09:15-15:29 bars. The snapshot's own underlying value is checked against it, not used.
    kept       per day: the two nearest expiries on or after the date (on expiry day, the contract expiring that
               day and the next); strikes within 500 points of the reference index at each snapshot; columns time,
               expiry, strike, type, last trade, cumulative volume, open interest, bid, bid quantity, ask, ask
               quantity, underlying value.
    stale      AMENDED 2026-10-02 after the build and before any spread or straddle figure was looked at (the
               first wording compared each snapshot with the last kept one, so on days whose 09:15 snapshot carried
               the previous session's figures it dropped the rest of the day). Within a day: a snapshot stamped
               before 09:15:00 or at or after 15:30:00 is outside the session and dropped. OUT OF ORDER: cumulative
               volume only grows through a session, so each contract whose volume changes at least 10 times that
               day ranks the day's snapshots by its volume; a snapshot's age is the median of those ranks over the
               contracts it holds; the largest set of snapshots whose age never falls in stamp order is kept and
               the rest are dropped as older data. STALE: a remaining snapshot whose bid, ask, last trade and
               cumulative volume equal the last kept snapshot's on every contract both hold (the page served again
               unchanged) is dropped. All three are counted.
    session    ADDED with that amendment: a day with fewer than 300 one-minute bars in the minute file is a special
               session (a Diwali Muhurat evening) and is dropped, counted.
    not live   AMENDED after the first full run, which showed the at-the-money rows of two kept snapshots
               (2023-08-11 09:16:07 and 2023-08-14 09:15:03) to be the page from before the session opened: an
               underlying value of 0, no volume, and quotes up to Rs 30 from the next snapshot's. A row whose
               underlying value is 0 is dropped as not live, and a snapshot with more than 10% such rows is dropped
               whole (six snapshots, all at a session's first minute); counted. It touches only the 09:15-09:20
               bucket, which the report shows with and without them.
    bad quote  a bid or ask of zero, or a bid at or above the ask (crossed or locked), is counted and dropped.
    days to    trading days after the date up to and including the expiry, on the minute file's calendar:
    expiry     0 = expiry day; groups 0, 1, 2 or more; "ordinary days" = 1 or more.
    (a)        at every kept snapshot, the at-the-money strike = the strike of the nearest expiry nearest the
               reference index (a tie goes to the lower strike); its call and its put each give spread = ask - bid
               in rupees and as a percent of the mid-quote (bid + ask) / 2; half-spread = spread / 2. By the
               snapshot's own clock time: 09:15-09:20, 09:20-10:00, 10-11, 11-12, 12-13, 13-14, 14-15,
               15:00-15:15, 15:15-15:25, 15:25-15:30 (from the first named minute up to, not including, the
               second); by days to expiry 0, 1, 2 or more; median, average and 90th percentile over snapshots.
    (b)        each day: the strike K nearest the reference index at 15:00 (the 15:00 bar's close, row 60's
               rule) in the nearest expiry. The marks: the kept snapshot nearest 15:00:00, 15:15:00 and 15:25:00,
               each within 90 seconds, and the last kept snapshot before 15:30:00, at or after 15:27:00; a day
               missing any mark is dropped from (b) and counted. K's call and put need a valid bid and ask and a
               last trade above zero at all four marks; if not, the nearest strike within 100 points that has
               them, counted; else the day is dropped, counted. Per lot of 75: mid-quote straddle = 75 x (call mid
               + put mid); last-trade straddle = 75 x (call last + put last); the change from 15:00 at each later
               mark; average and t-stat across days, ordinary and expiry days apart; share = the mid-quote's
               average change over the last trade's, at the same mark.
    buyer      the closing-dip trade on the real quotes: SELL the call and the put at their BIDS at the 15:00
               mark, BUY both back at their ASKS at the last mark, one lot of 75, less the discount broker's charges
               (costs.option_round_trip(sale, purchase, legs=2)); the same at the mid-quotes and at the last trades
               beside it.
    LINE 1     YES if the median at-the-money half-spread over the 15:15-15:25 and 15:25-15:30 snapshots on
               ordinary days, call and put together, is below Rs 0.50; otherwise NO.
    LINE 2     YES if the mid-quote straddle's average change from the 15:00 mark to the last mark on ordinary
               days is negative with a t-stat below -2; otherwise NO.
    collect    "a buyer could collect the dip" if the bid-to-ask trade above makes money after charges on
               ordinary days with a t-stat above 2; "it leans that way, within luck" if positive with t of 2 or
               less; "no" if zero or negative.
    re-price   rows 48, 50, 56, 57 and 60: each result's average after cost moves by the change in spread paid,
               delta = the sum over the legs and sides it trades of units x (0.50 - the measured median
               half-spread of that leg's type at that side's time of day and kind of day), weighted by the row's
               own mix of expiry and ordinary days; t_new = t_old + delta / SE, SE = mean_old / t_old (NOTES.md,
               THE COST MODEL). An exit at settlement pays no spread. Where no snapshot falls in a needed time
               bucket, the nearest later bucket with snapshots stands in, flagged as a lower bound.
    extras     descriptive, not registered: the half-spread at the strikes 50 and 100 points either side of the
               money; the first five minutes (09:15-09:20) if any snapshot falls there; the half-spread by version
               (by calendar), to show whether it is stable."""

SEEN_BEFORE = """\
WHAT WAS SEEN BEFORE THESE RULES WERE FIXED (2026-10-02, format checks; stated so the reader can judge)
    v1: four of its 50 files opened (2022-04-01, 2022-05-02, 2022-05-24, 2022-06-17): index 32,000-37,000, strikes
    25,500-46,500 at 100-point steps, that is BANKNIFTY; deleted; the other 46 were not fetched. Two NIFTY files
    were opened whole for their format: 2023-09-15 (v5) and 2025-12-04 (v117). On 2023-09-15 the first snapshot
    was 09:20:08 and the last 15:29:51, about 62 seconds apart; 38 of 339 repeated the one before; the underlying
    value changed less often than the quotes; the at-the-money call and put spread over the whole day was
    summarised once (a median of Rs 0.15 for the full spread). On 2025-12-04 the first snapshot was 10:20 and some
    carried an underlying value of 0. No straddle from 15:00 on was looked at, on any day."""

LIMITS = """\
KNOWN LIMITS, stated up front
    A snapshot is the exchange's option-chain page as fetched about once a minute, not the order book: it shows
    the best bid and ask at that moment and the last trade before it, so a quote inside a minute is unseen. The
    files cover about five trading days a version, so the days are a sample of weeks, not every day. Quantities
    at the best bid and ask are shown but not used: an order larger than them pays more. The measured spread
    comes from 2023-08 to 2025-12; rows 56, 57 and 60 traded 2020-2024, so applying it there assumes spreads then
    were no wider. Licence of the data unknown: private research only."""

SPREAD_ADVICE = ("From now on the project should charge the measured half-spread for the trade's own time of day, "
                 "about Rs {close_p90:.2f} a unit at the close and Rs {day_p90:.2f} during the session on ordinary "
                 "days and Rs {exp_p90:.2f} on expiry days (the 90th percentiles, a cautious figure; the medians are "
                 "Rs {close_med:.3f}, Rs {day_med:.3f} and Rs {exp_med:.3f}), and keep the old Rs 0.50 only for an "
                 "order in the first minute after 09:15, which no snapshot measures.")

# ---------------------------------------------------------------------------------------------------------------- helpers

NAME_RE = re.compile(r"^NIFTY_chain_(\d{2}-[A-Za-z]{3}-\d{4})\.csv$")
TICKER_RE = r"^(\d{2}-\d{2}-\d{4})(CE|PE)(\d+(?:\.\d+)?)$"
USECOLS = ["datetime", "ticker", "Close", "openInterest", "totalTradedVolume", "bidQty", "bidprice", "askQty",
           "askPrice", "underlyingValue"]
RENAME = {"Close": "last", "openInterest": "oi", "totalTradedVolume": "volume", "bidQty": "bid_qty",
          "bidprice": "bid", "askQty": "ask_qty", "askPrice": "ask", "underlyingValue": "underlying"}
OUTCOLS = ["ts", "version", "expiry", "strike", "type", "last", "volume", "oi", "bid", "bid_qty", "ask", "ask_qty",
           "underlying"]
KEY = ["expiry", "strike", "type"]
BUCKETS = [("09:15-09:20", "09:15", "09:20"), ("09:20-10:00", "09:20", "10:00"), ("10:00-11:00", "10:00", "11:00"),
           ("11:00-12:00", "11:00", "12:00"), ("12:00-13:00", "12:00", "13:00"), ("13:00-14:00", "13:00", "14:00"),
           ("14:00-15:00", "14:00", "15:00"), ("15:00-15:15", "15:00", "15:15"), ("15:15-15:25", "15:15", "15:25"),
           ("15:25-15:30", "15:25", "15:30")]
MARKS = [("15:00", "15:00:00"), ("15:15", "15:15:00"), ("15:25", "15:25:00")]
OFFSETS = (-4, -3, -2, -1, 0, 1)


def name_date(name: str):
    m = NAME_RE.match(os.path.basename(name))
    return pd.Timestamp(pd.to_datetime(m.group(1), format="%d-%b-%Y")) if m else None


def is_forbidden(d) -> bool:
    d = pd.Timestamp(d).normalize()
    return FORBIDDEN[0] <= d <= FORBIDDEN[1]


def stat(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    n = len(v)
    if n < 2:
        return n, (v.mean() if n else np.nan), np.nan, np.nan
    m, sd = v.mean(), v.std(ddof=1)
    return n, m, sd, (m / (sd / np.sqrt(n)) if sd > 0 else np.nan)


def secs(hhmmss: str) -> int:
    p = [int(x) for x in hhmmss.split(":")] + [0, 0]
    return p[0] * 3600 + p[1] * 60 + p[2]


def to_ist(s: pd.Series) -> pd.Series:
    """Snapshot stamps to naive India time; each distinct string is parsed once."""
    u = pd.Series(pd.unique(s.astype(str)))
    zoned = u.str.contains(r"(?:[+-]\d{2}:?\d{2}|Z)$", regex=True)
    out = pd.Series(pd.NaT, index=u.index, dtype="datetime64[ns]")
    if zoned.any():
        z = pd.to_datetime(u[zoned], utc=True, format="ISO8601", errors="coerce")
        out[zoned] = z.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None).astype("datetime64[ns]")
    if (~zoned).any():
        out[~zoned] = pd.to_datetime(u[~zoned], format="ISO8601", errors="coerce").astype("datetime64[ns]")
    out = out.dt.floor("s")
    return s.astype(str).map(dict(zip(u, out)))


def load_index():
    ix = pd.read_csv(INDEX_MINUTE, usecols=["date", "close"])
    ix["date"] = pd.to_datetime(ix["date"])
    ix = ix.drop_duplicates("date").sort_values("date").set_index("date")["close"].astype(float)
    tdays = pd.DatetimeIndex(sorted(ix.index.normalize().unique()))
    return ix, tdays


def ref_index(ts: pd.Series, ix: pd.Series) -> pd.Series:
    """Close of the minute bar labelled with each stamp's minute, clipped to 09:15-15:29 of that day; the nearest
    earlier bar of the same day if that minute is missing; NaN if the day is not in the minute file."""
    u = pd.Series(pd.unique(ts))
    key = u.dt.floor("min")
    day = key.dt.normalize()
    lo, hi = day + pd.Timedelta("09:15:00"), day + pd.Timedelta("15:29:00")
    key = key.where(key >= lo, lo).where(key <= hi, hi)
    pos = ix.index.searchsorted(key.values, side="right") - 1
    pos = np.clip(pos, 0, len(ix) - 1)
    found = ix.index[pos]
    val = np.where(found.normalize() == day.values, ix.values[pos], np.nan)
    return ts.map(dict(zip(u, val)))


def longest_nondecreasing(v: np.ndarray) -> np.ndarray:
    """Boolean mask of one longest non-decreasing subsequence of v (NaN never in it)."""
    import bisect
    idx = [i for i in range(len(v)) if np.isfinite(v[i])]
    tails, tails_i, prev = [], [], {}
    for i in idx:
        k = bisect.bisect_right(tails, v[i])
        prev[i] = tails_i[k - 1] if k > 0 else None
        if k == len(tails):
            tails.append(v[i])
            tails_i.append(i)
        else:
            tails[k], tails_i[k] = v[i], i
    keep = np.zeros(len(v), bool)
    i = tails_i[-1] if tails_i else None
    while i is not None:
        keep[i] = True
        i = prev[i]
    return keep


def snapshot_flags(day: pd.DataFrame) -> dict:
    """{ts: 'kept' | 'stale' | 'out of order' | 'outside the session' | 'not live'} for one day's rows (kept subset).
    1. a snapshot stamped before 09:15:00 or at or after 15:30:00 is outside the session; one whose underlying value
       is 0 on more than 10% of its rows is not a live page (the page from before the session opened).
    2. OUT OF ORDER: cumulative volume only grows through a session, so each contract whose volume changes at least
       10 times that day ranks the snapshots by its volume; a snapshot's age is the median rank over the contracts
       it holds; the largest set of snapshots whose age never falls in stamp order is in order, the rest carry older
       data (the previous session's figures at 09:15 on some days, or a page served again from a lagging server).
    3. STALE: an in-order snapshot whose bid, ask, last trade and cumulative volume equal those of the last kept
       snapshot on every contract both hold (the page served again unchanged)."""
    g = day[["ts"] + KEY + ["bid", "ask", "last", "volume", "underlying"]].drop_duplicates(subset=["ts"] + KEY)
    sec = (g["ts"] - g["ts"].dt.normalize()).dt.total_seconds()
    flags = {pd.Timestamp(t): "outside the session"
             for t in g.loc[(sec < secs("09:15:00")) | (sec >= secs("15:30:00")), "ts"].unique()}
    g = g[(sec >= secs("09:15:00")) & (sec < secs("15:30:00"))]
    dead = (~(g["underlying"] > 0)).groupby(g["ts"]).mean()
    dead = dead.index[dead > 0.10]
    flags.update({pd.Timestamp(t): "not live" for t in dead})
    g = g[~g["ts"].isin(dead)]
    if g.empty:
        return flags
    cid = g.groupby(KEY, sort=False).ngroup().to_numpy()
    tcode, tvals = pd.factorize(g["ts"], sort=True)
    arr = np.full((len(tvals), cid.max() + 1, 4), np.nan)
    pres = np.zeros((len(tvals), cid.max() + 1), bool)
    arr[tcode, cid] = g[["bid", "ask", "last", "volume"]].to_numpy(float)
    pres[tcode, cid] = True
    vol = pd.DataFrame(np.where(pres, arr[:, :, 3], np.nan))
    active = vol.nunique() >= 10
    age = vol.loc[:, active].rank(pct=True).median(axis=1).to_numpy() if active.any() else np.zeros(len(tvals))
    in_order = longest_nondecreasing(age) if active.any() else np.ones(len(tvals), bool)
    ref = None
    for i in range(len(tvals)):
        ts = pd.Timestamp(tvals[i])
        if not in_order[i]:
            flags[ts] = "out of order"
            continue
        common = pres[i] & pres[ref] if ref is not None else None
        if ref is not None and common.any() and np.array_equal(arr[i, common], arr[ref, common], equal_nan=True):
            flags[ts] = "stale"
            continue
        flags[ts], ref = "kept", i
    return flags


def dte(dates, expiries, tdays) -> np.ndarray:
    d = np.asarray(pd.DatetimeIndex(dates).normalize().values)
    e = np.asarray(pd.DatetimeIndex(expiries).normalize().values)
    return tdays.searchsorted(e, side="right") - tdays.searchsorted(d, side="right")


def dte_group(x):
    return np.where(x <= 0, "0", np.where(x == 1, "1", "2+"))


# ------------------------------------------------------------------------------------------------------------------ build

def list_files(v: int):
    out, tok = [], None
    while True:
        url = LIST_URL.format(v=v) + (f"&pageToken={tok}" if tok else "")
        for attempt in range(5):
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    d = json.load(r)
                break
            except Exception:
                if attempt == 4:
                    raise
                time.sleep(5 * (attempt + 1))
        out += [(f["name"], int(f.get("totalBytes") or 0)) for f in d.get("datasetFiles", [])]
        tok = d.get("nextPageToken") or None
        if not tok:
            return out


def process_file(path: Path, v: int, name: str, ix: pd.Series, tdays: pd.DatetimeIndex):
    """Returns (compact rows or None, manifest row)."""
    row = dict(version=v, file=name, date=str(name_date(name).date()))
    stamps = to_ist(pd.read_csv(path, usecols=["datetime"])["datetime"])      # the datetime column alone, first
    cdates = sorted(pd.DatetimeIndex(stamps.dropna().dt.normalize().unique()))
    row["content_dates"] = " ".join(str(d.date()) for d in cdates)
    if any(is_forbidden(d) for d in cdates):
        row["status"] = "DELETED UNREAD: a snapshot dated 2025-01-01 to 2025-07-02 in its content"
        return None, row
    df = pd.read_csv(path, usecols=USECOLS, low_memory=False).rename(columns=RENAME)
    df["ts"] = stamps.values
    row["rows_raw"] = len(df)
    row["rows_unparseable"] = int(df["ts"].isna().sum())                 # e.g. a header line repeated inside
    for c in ["last", "oi", "volume", "bid_qty", "bid", "ask_qty", "ask", "underlying"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    on_tday = df["ts"].dt.normalize().isin(tdays)
    row["snapshots_not_trading_day"] = int(df.loc[~on_tday, "ts"].nunique())
    df = df[on_tday & df["ts"].notna()].copy()
    if df.empty:
        row["status"] = "not used: no snapshot on a trading day"
        return None, row
    tk = pd.Series(pd.unique(df["ticker"].astype(str)))
    parts = tk.str.extract(TICKER_RE)
    m_exp = dict(zip(tk, pd.to_datetime(parts[0], format="%d-%m-%Y", errors="coerce")))
    m_typ = dict(zip(tk, parts[1]))
    m_str = dict(zip(tk, pd.to_numeric(parts[2], errors="coerce")))
    t = df["ticker"].astype(str)
    df["expiry"], df["type"], df["strike"] = t.map(m_exp), t.map(m_typ), t.map(m_str)
    df = df.dropna(subset=["expiry", "type", "strike"])
    df["ref"] = ref_index(df["ts"], ix)
    u = df.groupby("ts")[["underlying", "ref"]].first()
    ok = (u["underlying"] > 0) & u["ref"].notna()
    ratio = float((u.loc[ok, "underlying"] / u.loc[ok, "ref"]).median()) if ok.any() else np.nan
    near = df[(df["strike"] - df["ref"]).abs() <= 300]["strike"].drop_duplicates().sort_values()
    step = float(near.diff().mode().iloc[0]) if len(near) > 2 else np.nan
    row["underlying_over_index"] = round(ratio, 4) if np.isfinite(ratio) else np.nan
    row["strike_step_near_money"] = step
    if not (np.isfinite(ratio) and 0.97 < ratio < 1.03 and step == STEP):
        row["status"] = "not used: not NIFTY (underlying against the NIFTY minute index, or strike step)"
        return None, row
    keep = []
    for d, g in df.groupby(df["ts"].dt.normalize()):
        ex = sorted(e for e in g["expiry"].unique() if pd.Timestamp(e) >= d)[:2]
        keep.append(g[g["expiry"].isin(ex)])
    df = pd.concat(keep)
    df = df[(df["strike"] - df["ref"]).abs() <= WINDOW]
    df["version"] = v
    out = df[OUTCOLS].copy()
    out["strike"] = out["strike"].round().astype(int)
    flags = {}
    for _, g in out.groupby(out["ts"].dt.normalize()):
        flags.update(snapshot_flags(g))
    fl = pd.Series(flags)
    kept_ts = fl.index[fl == "kept"]
    row.update(snapshots=int(len(fl)), stale_snapshots=int((fl == "stale").sum()),
               out_of_order_snapshots=int((fl == "out of order").sum()),
               first_snapshot=str(min(fl.index).time()), last_snapshot=str(max(fl.index).time()),
               first_kept=str(min(kept_ts).time()) if len(kept_ts) else "", rows_kept=int(len(out)),
               expiries_kept=" ".join(sorted({str(pd.Timestamp(e).date()) for e in out["expiry"].unique()})),
               status="used")
    return out, row


def append_compact(df: pd.DataFrame):
    new = not COMPACT.exists()
    df = df.copy()
    df["ts"] = df["ts"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df["expiry"] = pd.to_datetime(df["expiry"]).dt.strftime("%Y-%m-%d")
    with gzip.open(COMPACT, "at", newline="") as f:
        df.to_csv(f, header=new, index=False)


def append_manifest(row: dict):
    cols = ["version", "file", "date", "content_dates", "status", "snapshots", "first_snapshot", "last_snapshot",
            "first_kept", "stale_snapshots", "out_of_order_snapshots", "snapshots_not_trading_day", "rows_raw", "rows_unparseable",
            "rows_kept", "expiries_kept", "underlying_over_index", "strike_step_near_money"]
    r = pd.DataFrame([{c: row.get(c, "") for c in cols}])
    r.to_csv(MANIFEST, mode="a", header=not MANIFEST.exists(), index=False)


def refresh_manifest():
    """Recount each used file's snapshots from the compact file with the snapshot rule as amended (the counts written
    during the download used the first wording). Rewrites data/options/gmshroff_manifest.csv in place."""
    ix, _ = load_index()
    bars = ix.groupby(ix.index.normalize()).size()
    m = pd.read_csv(MANIFEST)
    c = load_compact()
    for col in ("outside_session_snapshots", "not_live_snapshots"):
        if col not in m.columns:
            m[col] = np.nan
    m["note"] = m["note"].astype(object) if "note" in m.columns else pd.Series([""] * len(m), dtype=object)
    for col in ("snapshots", "stale_snapshots", "out_of_order_snapshots", "outside_session_snapshots",
                "not_live_snapshots", "rows_kept"):
        m[col] = pd.to_numeric(m[col], errors="coerce").astype(float)
    m["first_kept"] = m["first_kept"].astype(object)
    for i, r in m[m["status"] == "used"].iterrows():
        g = c[(c["version"] == r["version"]) & (c["date"] == pd.Timestamp(r["date"]))]
        fl = pd.Series(snapshot_flags(g))
        kept = fl.index[fl == "kept"]
        m.loc[i, "snapshots"] = len(fl)
        m.loc[i, "stale_snapshots"] = int((fl == "stale").sum())
        m.loc[i, "out_of_order_snapshots"] = int((fl == "out of order").sum())
        m.loc[i, "outside_session_snapshots"] = int((fl == "outside the session").sum())
        m.loc[i, "not_live_snapshots"] = int((fl == "not live").sum())
        m.loc[i, "first_kept"] = str(min(kept).time()) if len(kept) else ""
        m.loc[i, "rows_kept"] = len(g)
        if bars.get(pd.Timestamp(r["date"]), 0) < 300:
            m.loc[i, "note"] = "special session (fewer than 300 one-minute bars): dropped from the measurement"
    m.to_csv(MANIFEST, index=False)
    print(f"manifest refreshed: {len(m)} rows")


def raw_bytes(d: Path) -> int:
    return sum(p.stat().st_size for p in d.rglob("*") if p.is_file()) if d.exists() else 0


def build(versions, raw_dir: Path):
    import kagglehub
    ix, tdays = load_index()
    done = set()
    if MANIFEST.exists():
        m = pd.read_csv(MANIFEST)
        done = set(zip(m["version"].astype(int), m["file"].astype(str)))
    raw_dir.mkdir(parents=True, exist_ok=True)
    for v in versions:
        files = list_files(v)
        nifty = [(n, b) for n, b in files if NAME_RE.match(os.path.basename(n))]
        print(f"v{v}: {len(files)} files listed, {len(nifty)} NIFTY: "
              + ", ".join(os.path.basename(n) for n, _ in nifty), flush=True)
        for name, size in nifty:
            if (v, name) in done:
                print(f"  {name}: already in the manifest, skipped", flush=True)
                continue
            d = name_date(name)
            if is_forbidden(d):
                print(f"  {name}: FORBIDDEN by its name ({d.date()}), never downloaded", flush=True)
                continue
            vdir = raw_dir / f"v{v}"
            assert raw_bytes(raw_dir) < 3e9, "more than 3 GB of raw files on disk"
            t0 = time.time()
            for attempt in range(4):
                try:
                    p = Path(kagglehub.dataset_download(f"{DATASET}/versions/{v}", path=name, output_dir=str(vdir)))
                    break
                except Exception as e:                                   # noqa: BLE001
                    print(f"  {name}: download failed ({e!r}), retry {attempt + 1}", flush=True)
                    shutil.rmtree(vdir, ignore_errors=True)
                    time.sleep(10 * (attempt + 1))
            else:
                append_manifest(dict(version=v, file=name, date=str(d.date()), status="not used: download failed"))
                continue
            try:
                out, row = process_file(p, v, name, ix, tdays)
            finally:
                p.unlink(missing_ok=True)                                # raw file deleted whatever happened
                shutil.rmtree(vdir, ignore_errors=True)                  # and kagglehub's completion marker
            if out is not None:
                append_compact(out)
            append_manifest(row)
            print(f"  {name}: {row.get('status')}; {row.get('snapshots', 0)} snapshots "
                  f"{row.get('first_snapshot', '')}-{row.get('last_snapshot', '')}, stale {row.get('stale_snapshots', 0)}"
                  f", rows kept {row.get('rows_kept', 0):,} ({time.time() - t0:.0f}s)", flush=True)
    refresh_manifest()
    cache = Path.home() / ".cache" / "kagglehub" / "datasets" / "gmshroff"
    print(f"kagglehub cache folder for gmshroff present: {cache.exists()}")
    print(f"compact file: {COMPACT.stat().st_size / 1e6:.1f} MB" if COMPACT.exists() else "no compact file")


# --------------------------------------------------------------------------------------------------------------- measure

def load_compact():
    df = pd.read_csv(COMPACT)
    df["ts"] = pd.to_datetime(df["ts"], format="%Y-%m-%d %H:%M:%S")
    df["expiry"] = pd.to_datetime(df["expiry"], format="%Y-%m-%d")
    df = df.drop_duplicates(subset=["ts", "expiry", "strike", "type"], keep="first")
    df["date"] = df["ts"].dt.normalize()
    return df


def prepare(df, ix, tdays):
    """Flags, reference index, days to expiry, quote validity, time buckets."""
    flags = {}
    for _, g in df.groupby("date"):
        flags.update(snapshot_flags(g))
    df["flag"] = df["ts"].map(flags)
    df["ref"] = ref_index(df["ts"], ix)
    nearest = df[df["expiry"] >= df["date"]].groupby("date")["expiry"].min()
    df["nearest"] = df["expiry"] == df["date"].map(nearest)
    df["dte"] = dte(df["date"], df["expiry"], tdays)
    df["dte_grp"] = dte_group(df["dte"])
    df["valid"] = (df["bid"] > 0) & (df["ask"] > 0) & (df["bid"] < df["ask"]) & (df["underlying"] > 0)
    df["mid"] = (df["bid"] + df["ask"]) / 2
    df["half"] = (df["ask"] - df["bid"]) / 2
    df["pct"] = (df["ask"] - df["bid"]) / df["mid"] * 100
    sec = (df["ts"] - df["date"]).dt.total_seconds()
    df["sec"] = sec
    df["bucket"] = None
    for lab, a, b in BUCKETS:
        df.loc[(sec >= secs(a)) & (sec < secs(b)), "bucket"] = lab
    return df


def atm_rows(df, flags=("kept",)):
    """Nearest-expiry rows of kept snapshots at the at-the-money strike and at +-50 and +-100 points from it."""
    k = df[df["flag"].isin(flags) & df["nearest"] & df["ref"].notna()].copy()
    k["dist"] = (k["strike"] - k["ref"]).abs()
    atm = (k.sort_values(["ts", "dist", "strike"]).groupby("ts")["strike"].first()).rename("atm")
    k = k.join(atm, on="ts")
    k["offset"] = k["strike"] - k["atm"]
    return k[k["offset"].isin([-100, -50, 0, 50, 100])]


def qstats(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    return np.median(x), x.mean(), np.quantile(x, 0.9)


def straddle_days(df):
    """Part (b): one row per day with the four marks at the strike fixed at 15:00."""
    out, drops = [], {}
    kept = df[(df["flag"] == "kept") & df["nearest"]]
    for d, g in kept.groupby("date"):
        times = pd.Series(sorted(g["ts"].unique()))
        sec = (times - d).dt.total_seconds()
        mk = {}
        for lab, hhmmss in MARKS:
            dist = (sec - secs(hhmmss)).abs()
            j = dist.idxmin()
            if dist[j] <= 90:
                mk[lab] = times[j]
        before = times[(sec < secs("15:30:00")) & (sec >= secs("15:27:00"))]
        if len(before):
            mk["last"] = before.iloc[-1]
        if len(mk) < 4:
            k_ = "with a mark missing (no kept snapshot within 90 seconds of 15:00, 15:15 or 15:25, or none from " \
                 "15:27 to 15:30)"
            drops[k_] = drops.get(k_, 0) + 1
            continue
        ref15 = g.loc[g["ts"] == mk["15:00"], "ref"].iloc[0]
        if not np.isfinite(ref15):
            drops["no index at 15:00"] = drops.get("no index at 15:00", 0) + 1
            continue
        at = g[g["ts"].isin(mk.values())].set_index(["strike", "type", "ts"])
        strikes = sorted(g["strike"].unique(), key=lambda s: (abs(s - ref15), s))
        k0 = strikes[0]
        chosen = None
        for s in strikes:
            if abs(s - k0) > 100:
                break
            ok = True
            for typ in ("CE", "PE"):
                for ts in mk.values():
                    try:
                        r = at.loc[(s, typ, ts)]
                    except KeyError:
                        ok = False
                        break
                    if isinstance(r, pd.DataFrame):
                        r = r.iloc[0]
                    if not (r["valid"] and r["last"] > 0):
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                chosen = s
                break
        if chosen is None:
            k_ = "with no strike within 100 points quoted at all four marks"
            drops[k_] = drops.get(k_, 0) + 1
            continue
        rec = dict(date=d, dte=int(g["dte"].iloc[0]), strike=chosen, nearby=chosen != k0, ref1500=ref15,
                   version=int(g["version"].iloc[0]))
        for lab, ts in mk.items():
            rec[f"t_{lab}"] = ts
            for typ in ("CE", "PE"):
                r = at.loc[(chosen, typ, ts)]
                if isinstance(r, pd.DataFrame):
                    r = r.iloc[0]
                c = typ[0].lower()
                rec[f"{c}bid_{lab}"], rec[f"{c}ask_{lab}"], rec[f"{c}last_{lab}"] = r["bid"], r["ask"], r["last"]
            rec[f"mid_{lab}"] = LOT * ((rec[f"cbid_{lab}"] + rec[f"cask_{lab}"]) / 2 +
                                       (rec[f"pbid_{lab}"] + rec[f"pask_{lab}"]) / 2)
            rec[f"last_{lab}"] = LOT * (rec[f"clast_{lab}"] + rec[f"plast_{lab}"])
        out.append(rec)
    return pd.DataFrame(out), drops


# ----------------------------------------------------------------------------------------------------- earlier results

EARLIER = [
    dict(short="row 48", label="row 48: expiry-day straddle sold at the open, held to settlement (test, 2024 on)",
         src="results/48_expiry_day.md", pat=r"^\| TEST, 2024 on \(decides\)", occ=0, nums=["124", "+2,076", "2.79"],
         n=124, mean=2076, t=2.79, units=75, mix={"0": 1.0},
         sides=[("CE", "open"), ("PE", "open")], bar=2.0,
         used="table 'The money', row 'TEST, 2024 on (decides)'"),
    dict(short="row 50", label="row 50: straddle sold at NSE's close, bought back at the next open (test, 2024 on; lot of 65)",
         src="results/50_overnight_decay.md", pat=r"^\| TEST 2024 on: straddle\s+\|", occ=0,
         nums=["674", "-65", "-0.58"], n=674, mean=-65, t=-0.58, units=65,
         mix_by_side={"close1530": {"1+": 1.0}, "open": {"0": 144 / 674, "1+": 530 / 674}},
         sides=[("CE", "close1530"), ("PE", "close1530"), ("CE", "open"), ("PE", "open")], bar=2.0,
         used="table 'The money ... buying back at the next open', row 'TEST 2024 on: straddle' "
              "(144 of its 674 test nights run into expiry day: the night-type table)"),
    dict(short="row 56 at 15:00", label="row 56: put bought at the 15:00 close after a fall, out by 15:15",
         src="results/56_real_minute_options.md", pat=r"^\| bought put at the 15:00 close after a fall \(the rule\)",
         occ=0, nums=["554", "-48", "-1.47"], n=554, mean=-48, t=-1.47, units=75,
         mix={"0": 121 / 554, "1+": 433 / 554}, sides=[("PE", "1500"), ("PE", "1500")], bar=2.0,
         used="section (a) first table, row 'bought put at the 15:00 close after a fall (the rule)'; "
              "121 expiry-day trades from its days-to-expiry table"),
    dict(short="row 56 at 15:01", label="row 56: the same put bought at the 15:01 close",
         src="results/56_real_minute_options.md", pat=r"^\| the same, bought at the 15:01 close \(sensitivity\)",
         occ=0, nums=["554", "-114", "-3.67"], n=554, mean=-114, t=-3.67, units=75,
         mix={"0": 121 / 554, "1+": 433 / 554}, sides=[("PE", "1500"), ("PE", "1500")], bar=2.0,
         used="section (a) first table, row 'the same, bought at the 15:01 close (sensitivity)'"),
    dict(short="row 57 call", label="row 57: call sold at the 09:16 first trade, bought back at the 09:30 close",
         src="results/57_first_print.md", pat=r"^\| sold at the 09:16 first trade, 2020 to 2024-10 \(graded\)",
         occ=0, nums=["1192", "-43", "-1.06"], n=1192, mean=-43, t=-1.06, units=75,
         mix={"0": 250 / 1192, "1+": 942 / 1192}, sides=[("CE", "open"), ("CE", "0930")], bar=2.0,
         used="section 3 table (a), row 'sold at the 09:16 first trade, 2020 to 2024-10 (graded)'; "
              "250 of 1,192 days are expiry days"),
    dict(short="row 57 expiry straddle", label="row 57: expiry-day straddle sold at the 09:16 first trade, held to settlement",
         src="results/57_first_print.md", pat=r"^\| sold at the 09:16 first trade, 2020 to 2024-10 \(graded\)",
         occ=1, nums=["250", "+675", "+1.82"], n=250, mean=675, t=1.82, units=75, mix={"0": 1.0},
         sides=[("CE", "open"), ("PE", "open")], bar=2.0,
         used="section 3 table (b), row 'sold at the 09:16 first trade, 2020 to 2024-10 (graded)'"),
    dict(short="row 60 ordinary days", label="row 60 discovery cell: straddle sold at 15:00, bought back at 15:29, ordinary days (in-sample)",
         src="results/60_closing_dip.md", pat=r"^\| straddle 15:00 to 15:29, ordinary days\s+\|", occ=0,
         nums=["943", "+57", "+2.37"], n=943, mean=57, t=2.37, units=75, mix={"1+": 1.0},
         sides=[("CE", "1500"), ("PE", "1500"), ("CE", "close"), ("PE", "close")], bar=2.5,
         used="table 'Beside the grade', discovery columns only, row 'straddle 15:00 to 15:29, ordinary days' "
              "(943 days, Rs +57, t 2.37), which its tie-out table shows equal to the peek's figures in NOTES.md "
              "(2026-10-01, 'ROW 50 FAILS; THE CLOSING DIP')"),
    dict(short="row 60 expiry days", label="row 60 discovery cell, expiry days (in-sample)",
         src="results/60_closing_dip.md", pat=r"^\| straddle 15:00 to 15:29, expiry days\s+\|",
         occ=0, nums=["252", "+223", "+2.81"], n=252, mean=223, t=2.81, units=75, mix={"0": 1.0},
         sides=[("CE", "1500"), ("PE", "1500"), ("CE", "close"), ("PE", "close")], bar=2.5,
         used="the same table, row 'straddle 15:00 to 15:29, expiry days' (252 days, Rs +223, t 2.81)"),
]


def check_earlier():
    """Each figure must appear on the cited line of its own file; returns notes, raises if a file disagrees."""
    for e in EARLIER:
        lines = [ln for ln in (ROOT / e["src"]).read_text().splitlines() if re.search(e["pat"], ln)]
        assert len(lines) > e["occ"], f"{e['src']}: line for {e['label']} not found"
        ln = lines[e["occ"]]
        for x in e["nums"]:
            assert re.search(r"(?<![\d.,])" + re.escape(x) + r"(?![\d])", ln), f"{e['src']}: {x} not on '{ln[:90]}'"


# ------------------------------------------------------------------------------------------------------------- measure

def h_lookup(atm, typ, timekey, grp):
    """Median at-the-money half-spread (Rs per unit) of one leg type at one time of day and kind of day ('0' or
    '1+'), and whether a later bucket stood in. timekey: open, 0930, 1500, close, close1530."""
    a = atm[(atm["offset"] == 0) & (atm["type"] == typ) & atm["valid"]]
    a = a[a["dte"] == 0] if grp == "0" else a[a["dte"] >= 1]
    pick = {"open": ["09:15-09:20"], "0930": ["09:20-10:00"], "1500": ["15:00-15:15"], "close": ["15:25-15:30"],
            "close1530": ["15:00-15:15", "15:15-15:25", "15:25-15:30"]}[timekey]
    x = a[a["bucket"].isin(pick)]["half"]
    stand_in = None
    if len(x) == 0:
        order = [b for b, _, _ in BUCKETS]
        for b in order[order.index(pick[-1]) + 1:]:
            x = a[a["bucket"] == b]["half"]
            if len(x):
                stand_in = b
                break
    return float(np.median(x)) if len(x) else np.nan, stand_in, len(x)


def measure():
    t0 = time.time()
    ix, tdays = load_index()
    man = pd.read_csv(MANIFEST)
    raw = load_compact()
    bars = ix.groupby(ix.index.normalize()).size()
    special = sorted(d for d in raw["date"].unique() if bars.get(d, 0) < 300)
    raw = raw[~raw["date"].isin(special)]
    df = prepare(raw, ix, tdays)
    R = dict(man=man, n_rows=len(df), special=special)
    print(f"loaded and flagged {len(df):,} rows in {time.time() - t0:.0f}s", flush=True)

    # ---- files and days
    used = man[man["status"] == "used"]
    R["days"] = sorted(df["date"].unique())
    allc = sorted({d for s in man["content_dates"].dropna().astype(str) for d in s.split()})
    R["forbidden_seen"] = [d for d in allc if is_forbidden(d)]
    snap = df.groupby("ts").agg(date=("date", "first"), flag=("flag", "first"), version=("version", "first"),
                                und=("underlying", "first"), ref=("ref", "first"), sec=("sec", "first"))
    R["snap"] = snap
    # per day timing on kept snapshots
    rows = []
    for d, g in snap.groupby("date"):
        k = g[g["flag"] == "kept"].sort_index()
        gaps = np.diff(k.index.values).astype("timedelta64[s]").astype(float)
        exp_day = bool((df.loc[df["date"] == d, "dte"] == 0).any())
        rows.append(dict(date=d, version=int(g["version"].iloc[0]), snapshots=len(g), kept=len(k),
                         stale=int((g["flag"] == "stale").sum()), ooo=int((g["flag"] == "out of order").sum()),
                         first=k["sec"].min(), last=k["sec"].max(), gap_med=np.median(gaps) if len(gaps) else np.nan,
                         gap_max=gaps.max() if len(gaps) else np.nan, expiry_day=exp_day))
    R["per_day"] = pd.DataFrame(rows)

    # ---- validation: underlying against the minute index at offsets, and the quotes' own timing
    k = snap[(snap["flag"] == "kept")].copy()
    k["key"] = k.index.floor("min")
    val = []
    for off in OFFSETS:
        kk = k["key"] + pd.Timedelta(minutes=off)
        ref_off = pd.Series(ix.reindex(kk.values).values, index=k.index)
        same = kk.dt.normalize().values == k["date"].values
        u_ok = (k["und"] > 0) & ref_off.notna() & same
        gap = (k.loc[u_ok, "und"] - ref_off[u_ok]).abs()
        val.append(dict(offset=off, n=int(u_ok.sum()), med=gap.median(), within2=(gap <= 2).mean() * 100))
    R["und_offsets"] = pd.DataFrame(val)
    R["und_zero"] = int(((k["und"] <= 0) | k["und"].isna()).sum())
    R["und_kept"] = len(k)
    atm = atm_rows(df)
    R["atm"] = atm
    # implied index from the at-the-money pair: strike + call mid - put mid, against the index at offsets
    pair = atm[(atm["offset"] == 0) & atm["valid"]].pivot_table(index="ts", columns="type", values="mid",
                                                                   aggfunc="first")
    pair = pair.dropna().join(atm[atm["offset"] == 0].groupby("ts")[["atm", "date"]].first())
    pair["imp"] = pair["atm"] + pair["CE"] - pair["PE"]
    pv = []
    for off in OFFSETS:
        kk = pair.index.floor("min") + pd.Timedelta(minutes=off)
        r_off = pd.Series(ix.reindex(kk).values, index=pair.index)
        resid = pair["imp"] - r_off
        resid = resid - resid.groupby(pair["date"]).transform("median")      # take out each day's carry
        pv.append(dict(offset=off, n=int(resid.notna().sum()), med=resid.abs().median()))
    R["imp_offsets"] = pd.DataFrame(pv)

    # ---- validation: the day's last snapshot against NSE's daily record
    panel = pd.read_csv(PANEL, usecols=["date", "expiry", "strike", "type", "close", "last", "contracts"])
    panel["date"], panel["expiry"] = pd.to_datetime(panel["date"]), pd.to_datetime(panel["expiry"])
    panel = panel[panel["date"].isin(R["days"])]
    lastsnap = df[(df["flag"] == "kept") & df["nearest"] & (df["sec"] < secs("15:30:00"))]
    lastts = lastsnap.groupby("date")["ts"].max()
    ls = lastsnap[lastsnap["ts"].isin(lastts.values)]
    ls = ls[(ls["strike"] - ls["ref"]).abs() <= 300]
    panel = panel.rename(columns={"close": "close_nse", "last": "last_nse"})
    j = ls.merge(panel, on=["date", "expiry", "strike", "type"])
    j = j[(j["contracts"] > 0) & (j["volume"] > 0) & (j["last"] > 0)]
    comp = []
    for col, lab in (("last_nse", "NSE's last traded price"), ("close_nse", "NSE's closing price (a 30-minute average)")):
        x = j[j[col].notna() & (j[col] > 0)]
        g = (x["last"] - x[col]).abs()
        comp.append(dict(what=lab, n=len(x), eq=(g <= 0.05).mean() * 100, pct1=(g <= 0.01 * x[col]).mean() * 100,
                         med=g.median(), years=f"{x['date'].min().date()} to {x['date'].max().date()}" if len(x) else ""))
    R["vs_nse"] = pd.DataFrame(comp)
    R["last_time"] = lastts

    # ---- validation: crossed and zero quotes
    kr = df[df["flag"] == "kept"]
    a0 = atm[atm["offset"] == 0]
    bq = []
    for lab, f in (("zero bid", lambda x: x["bid"] <= 0), ("zero ask", lambda x: x["ask"] <= 0),
                   ("bid above ask (crossed)", lambda x: (x["bid"] > 0) & (x["ask"] > 0) & (x["bid"] > x["ask"])),
                   ("bid equal to ask (locked)", lambda x: (x["bid"] > 0) & (x["bid"] == x["ask"])),
                   ("underlying value 0 (not live)", lambda x: ~(x["underlying"] > 0)),
                   ("any of these, dropped", lambda x: ~x["valid"])):
        bq.append(dict(kind=lab, all_n=int(f(kr).sum()), all_pct=f(kr).mean() * 100, atm_n=int(f(a0).sum()),
                       atm_pct=f(a0).mean() * 100))
    R["bad"] = pd.DataFrame(bq)
    R["n_kept_rows"], R["n_atm_rows"] = len(kr), len(a0)

    # ---- (a) the at-the-money spread
    v0 = a0[a0["valid"] & a0["bucket"].notna()]
    R["a0"] = v0
    tab = []
    for lab, _, _ in BUCKETS:
        b = v0[v0["bucket"] == lab]
        r = dict(bucket=lab)
        for kind, sel in (("ord", b["dte"] >= 1), ("exp", b["dte"] == 0)):
            x = b[sel]
            md, mn, p9 = qstats(x["half"])
            r.update({f"{kind}_n": x["ts"].nunique(), f"{kind}_days": x["date"].nunique(), f"{kind}_med": md,
                      f"{kind}_mean": mn, f"{kind}_p90": p9, f"{kind}_pct": np.median(x["pct"]) if len(x) else np.nan})
        for typ in ("CE", "PE"):
            for g_ in ("0", "1", "2+"):
                x = b[(b["type"] == typ) & (b["dte_grp"] == g_)]
                r[f"{typ}_{g_}"] = np.median(x["half"]) if len(x) else np.nan
                r[f"{typ}_{g_}_pct"] = np.median(x["pct"]) if len(x) else np.nan
                r[f"{typ}_{g_}_n"] = len(x)
        tab.append(r)
    R["a_tab"] = pd.DataFrame(tab)
    R["dte_med"] = v0.groupby("dte_grp")["half"].median().to_dict()
    R["dte_stats"] = {g_: qstats(x["half"]) for g_, x in v0.groupby("dte_grp")}
    close = v0[v0["bucket"].isin(["15:15-15:25", "15:25-15:30"]) & (v0["dte"] >= 1)]
    R["line1_h"] = float(np.median(close["half"]))
    R["line1_n"], R["line1_days"] = close["ts"].nunique(), close["date"].nunique()
    R["line1_by_type"] = close.groupby("type")["half"].median().to_dict()
    R["line1_p90"] = float(np.quantile(close["half"], 0.9))
    R["line1_qty"] = (float(close["bid_qty"].median()), float(close["ask_qty"].median()))
    R["line1_tick"] = float((close["ask"] - close["bid"]).round(2).eq(0.05).mean() * 100)
    cl = v0[v0["bucket"].isin(["15:00-15:15", "15:15-15:25", "15:25-15:30"]) & (v0["dte"] >= 1)]["half"]
    dy = v0[v0["bucket"].isin([b_ for b_, _, _ in BUCKETS[1:7]]) & (v0["dte"] >= 1)]["half"]
    xp = v0[v0["dte"] == 0]["half"]
    R["advice"] = dict(close_med=np.median(cl), close_p90=np.quantile(cl, 0.9), day_med=np.median(dy),
                       day_p90=np.quantile(dy, 0.9), exp_med=np.median(xp) if len(xp) else np.nan,
                       exp_p90=np.quantile(xp, 0.9) if len(xp) else np.nan)

    # ---- extras: strikes around the money, by version
    av = atm[atm["valid"] & atm["bucket"].notna()]
    ex = []
    for off in (-100, -50, 0, 50, 100):
        r = dict(offset=off)
        for typ in ("CE", "PE"):
            x = av[(av["offset"] == off) & (av["type"] == typ)]
            r[f"{typ}_ord"] = np.median(x.loc[x["dte"] >= 1, "half"]) if (x["dte"] >= 1).any() else np.nan
            xc = x[(x["dte"] >= 1) & x["bucket"].isin(["15:15-15:25", "15:25-15:30"])]
            r[f"{typ}_close"] = np.median(xc["half"]) if len(xc) else np.nan
            r[f"{typ}_exp"] = np.median(x.loc[x["dte"] == 0, "half"]) if (x["dte"] == 0).any() else np.nan
        ex.append(r)
    R["around"] = pd.DataFrame(ex)
    bv = []
    for v, g in v0.groupby("version"):
        o = g[g["dte"] >= 1]
        oc = o[o["bucket"].isin(["15:15-15:25", "15:25-15:30"])]
        e = g[g["dte"] == 0]
        bv.append(dict(version=int(v), dates=f"{g['date'].min().date()} to {g['date'].max().date()}",
                       days=g["date"].nunique(), ord_all=np.median(o["half"]) if len(o) else np.nan,
                       ord_close=np.median(oc["half"]) if len(oc) else np.nan,
                       exp_days=e["date"].nunique(), exp_all=np.median(e["half"]) if len(e) else np.nan,
                       straddle=np.median(o["mid"]) if len(o) else np.nan))
    R["by_version"] = pd.DataFrame(bv)
    f5 = v0[v0["bucket"] == "09:15-09:20"]
    R["first5"] = f5
    w = atm_rows(df[df["bucket"] == "09:15-09:20"], flags=("kept", "not live"))
    w = w[(w["offset"] == 0) & (w["bid"] > 0) & (w["ask"] > 0) & (w["bid"] < w["ask"])]
    R["first5_with_notlive"] = w
    R["first5_minute"] = v0[(v0["sec"] >= secs("09:15:00")) & (v0["sec"] < secs("09:16:00"))]

    # ---- (b) the straddle from 15:00
    sd, drops = straddle_days(df)
    R["sd"], R["sd_drops"] = sd, drops
    blines = []
    for kind, sel in (("ordinary days", sd["dte"] >= 1), ("expiry days", sd["dte"] == 0)):
        g = sd[sel]
        for lab in ("15:15", "15:25", "last"):
            dm, dl = g[f"mid_{lab}"] - g["mid_15:00"], g[f"last_{lab}"] - g["last_15:00"]
            n, mm, _, tm = stat(dm)
            _, ml, _, tl = stat(dl)
            _, md_, _, td = stat(dm - dl)
            blines.append(dict(kind=kind, mark=lab, days=n, lvl=g["mid_15:00"].mean(), mid=mm, t_mid=tm, last=ml,
                               t_last=tl, share=(mm / ml * 100) if (np.isfinite(ml) and ml < 0) else np.nan,
                               fell=int((dm < 0).sum()), diff=md_, t_diff=td,
                               pct=(dm / g["mid_15:00"]).mean() * 100 if n else np.nan,
                               pct_last=(dl / g["last_15:00"]).mean() * 100 if n else np.nan))
    R["b"] = pd.DataFrame(blines)
    # the same days in the Kaggle one-minute chains (2020-01 to 2024-10): how old a snapshot's last trade is, and
    # the straddle's fall to the 15:27, 15:28 and 15:29 bar closes at the same strike
    from option_chain_loader import available_days, load_chain
    kdays = {pd.Timestamp(d) for d in available_days("2023-08-01", "2024-10-31")}
    ov = [pd.Timestamp(d) for d in R["days"] if pd.Timestamp(d) in kdays]
    a0l = atm[(atm["offset"] == 0) & (atm["last"] > 0)]
    match = {o: [0, 0, []] for o in OFFSETS}
    kpath = []
    for d in ov:
        ch = load_chain(d.strftime("%Y-%m-%d"), fill=True)
        ch = ch[ch["expiry"].dt.normalize() == ch["expiry"].dt.normalize().min()]
        px = ch.set_index(["strike", "type", "timestamp"])["close"]
        px = px[~px.index.duplicated()]
        g = a0l[a0l["date"] == d]
        for o in OFFSETS:
            key = list(zip(g["strike"].astype(int), g["type"], g["ts"].dt.floor("min") + pd.Timedelta(minutes=o)))
            v = px.reindex(key).to_numpy(float)
            ok = np.isfinite(v)
            gap = np.abs(v[ok] - g["last"].to_numpy(float)[ok])
            match[o][0] += int(ok.sum())
            match[o][1] += int((gap <= 0.05).sum())
            match[o][2].append(gap)
        r = sd[sd["date"] == d]
        if len(r):
            r = r.iloc[0]
            K = int(r["strike"])
            rec = dict(date=d, dte=int(r["dte"]), snap_mid=r["mid_last"] - r["mid_15:00"],
                       snap_last=r["last_last"] - r["last_15:00"])
            for hmm_ in ("15:00", "15:27", "15:28", "15:29"):
                t_ = pd.Timestamp(f"{d.date()} {hmm_}:00")
                try:
                    rec[hmm_] = LOT * (px.loc[(K, "CE", t_)] + px.loc[(K, "PE", t_)])
                except KeyError:
                    rec[hmm_] = np.nan
            kpath.append(rec)
    R["kag_match"] = pd.DataFrame([dict(offset=o, n=v[0], eq=v[1] / v[0] * 100 if v[0] else np.nan,
                                        med=np.median(np.concatenate(v[2])) if v[2] else np.nan)
                                   for o, v in match.items()])
    R["kag_days"] = len(ov)
    R["kag_path"] = pd.DataFrame(kpath)

    # the trade, three prices
    trades = []
    for kind, sel in (("ordinary days", sd["dte"] >= 1), ("expiry days", sd["dte"] == 0)):
        g = sd[sel]
        for lab, sell, buy in (
                ("at the last trades (row 60's prices)", g["clast_15:00"] + g["plast_15:00"],
                 g["clast_last"] + g["plast_last"]),
                ("at the mid-quotes", (g["cbid_15:00"] + g["cask_15:00"] + g["pbid_15:00"] + g["pask_15:00"]) / 2,
                 (g["cbid_last"] + g["cask_last"] + g["pbid_last"] + g["pask_last"]) / 2),
                ("sold at the bids, bought back at the asks", g["cbid_15:00"] + g["pbid_15:00"],
                 g["cask_last"] + g["pask_last"])):
            gross = LOT * (sell - buy)
            chg = np.array([option_round_trip(LOT * s, LOT * b_, legs=2) for s, b_ in zip(sell, buy)])
            net = gross - chg
            n, m, sdv, t = stat(net)
            trades.append(dict(kind=kind, how=lab, days=n, net=m, t=t, won=int((net > 0).sum()),
                               median=np.median(net) if n else np.nan, charges=chg.mean() if n else np.nan))
    R["trades"] = pd.DataFrame(trades)
    # where the last trade sits inside the quote at the marks (ordinary days)
    pos = []
    for lab in ("15:00", "15:15", "15:25", "last"):
        g = sd[sd["dte"] >= 1]
        for c in ("c", "p"):
            b_, a_, l_ = g[f"{c}bid_{lab}"], g[f"{c}ask_{lab}"], g[f"{c}last_{lab}"]
            pos.append(dict(mark=lab, leg=c, at_bid=(l_ <= b_).mean() * 100, at_ask=(l_ >= a_).mean() * 100,
                            gap_mid=((l_ - (b_ + a_) / 2)).mean()))
    R["lastpos"] = pd.DataFrame(pos)

    # ---- earlier results at the measured spread
    rep = []
    for e in EARLIER:
        delta, hs, flags_ = 0.0, [], set()
        for typ, tk in e["sides"]:
            mix = e.get("mix_by_side", {}).get(tk, e.get("mix"))
            h = 0.0
            for grp, w in mix.items():
                hv, stand, _ = h_lookup(atm, typ, tk, grp)
                if stand:
                    flags_.add(f"{tk}:{grp}->{stand}")
                h += w * hv
            hs.append((typ, tk, h))
            delta += e["units"] * (ASSUMED_H - h)
        se = e["mean"] / e["t"]
        new = e["mean"] + delta
        rep.append(dict(e, delta=delta, hs=hs, new=new, t_new=new / se, se=se, stand=sorted(flags_),
                        word="PASS" if (new > 0 and new / se > e["bar"]) else "FAIL"))
    R["rep"] = rep
    R["h_table"] = {(typ, tk, grp): h_lookup(atm, typ, tk, grp)
                    for typ in ("CE", "PE") for tk in ("open", "0930", "1500", "close", "close1530")
                    for grp in ("0", "1+")}
    print(f"measured in {time.time() - t0:.0f}s", flush=True)
    return R


# --------------------------------------------------------------------------------------------------------------- report

def md_table(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join([":---"] + ["---:"] * (len(cols) - 1)) + "|"]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(x) for x in r.values) + " |")
    return "\n".join(out)


def block(one_row: str, columns: list, df: pd.DataFrame, says: str, noticing: str | None = None) -> str:
    names = [c for c, _ in columns]
    assert names == [str(c) for c in df.columns], (names, list(df.columns))
    out = [para(one_row), ""] + [f"- {c}: {m}" for c, m in columns] + ["", md_table(df), "",
                                                                         para("What this table says: " + says)]
    if noticing:
        out += ["", para("Worth noticing: " + noticing)]
    return "\n".join(out)


def wrap_code(text: str, width=118) -> str:
    return "\n".join(textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False))


def rs(x, sign=True, nd=0):
    if x is None or not np.isfinite(x):
        return "n/a"
    s = f"{x:+,.{nd}f}" if sign else f"{x:,.{nd}f}"
    return s


def r2(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:.2f}"


def h3(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:.3f}"


def hm(sec):
    if sec is None or not np.isfinite(sec):
        return "n/a"
    sec = int(round(sec))
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


LONG_PARAS = []


def para(text: str, width=140) -> str:
    lines = textwrap.wrap(" ".join(text.split()), width=width, break_long_words=False, break_on_hyphens=False)
    if len(lines) > 4:
        LONG_PARAS.append(f"{len(lines)} lines: {text[:70]}")
    return "\n".join(lines)


def tval(t):
    return "n/a" if t is None or not np.isfinite(t) else f"{t:+.2f}"


def days_list(dates) -> str:
    """'2023-08: 11 14 16; 2023-09: 01' for a list of dates."""
    ds = sorted(pd.Timestamp(d) for d in dates)
    out, cur = [], None
    for d in ds:
        ym = f"{d.year}-{d.month:02d}"
        if ym != cur:
            out.append(f"{ym}: {d.day:02d}")
            cur = ym
        else:
            out[-1] += f" {d.day:02d}"
    return "; ".join(out)


def report(R) -> str:
    man, pdays, a_tab, b, tr, sd = R["man"], R["per_day"], R["a_tab"], R["b"], R["trades"], R["sd"]
    used = man[man["status"] == "used"]
    n_days, n_exp = len(R["days"]), int(pdays["expiry_day"].sum())
    line1 = "YES" if R["line1_h"] < ASSUMED_H else "NO"
    bo = b[(b["kind"] == "ordinary days") & (b["mark"] == "last")].iloc[0]
    be = b[(b["kind"] == "expiry days") & (b["mark"] == "last")].iloc[0]
    line2 = "YES" if (bo["mid"] < 0 and bo["t_mid"] < -2) else "NO"
    q2q = tr[(tr["kind"] == "ordinary days") & tr["how"].str.startswith("sold at the bids")].iloc[0]
    q2q_e = tr[(tr["kind"] == "expiry days") & tr["how"].str.startswith("sold at the bids")].iloc[0]
    collect = ("yes" if (q2q["net"] > 0 and q2q["t"] > 2) else
               "it leans that way, within luck" if q2q["net"] > 0 else "no")
    at = a_tab.set_index("bucket")
    adv = R["advice"]
    kp = R["kag_path"]
    kpo = kp[kp["dte"] >= 1]
    k_mid, k_last = stat(kpo["snap_mid"]), stat(kpo["snap_last"])
    k27, k28, k29 = (stat(kpo[h] - kpo["15:00"]) for h in ("15:27", "15:28", "15:29"))
    km = R["kag_match"]
    best_k = int(km.loc[km["med"].idxmin(), "offset"])
    uo, io_ = R["und_offsets"], R["imp_offsets"]
    best_u, best_i = int(uo.loc[uo["med"].idxmin(), "offset"]), int(io_.loc[io_["med"].idxmin(), "offset"])
    rep = {e["short"]: e for e in R["rep"]}
    dl = [e["delta"] for e in R["rep"]]
    graded = [e for e in R["rep"] if not e["short"].startswith("row 60")]
    flips = [e for e in graded if (e["word"] == "PASS") != (e["mean"] > 0 and e["t"] > e["bar"])]
    near = max((e for e in graded if e["word"] == "FAIL"), key=lambda e: e["t_new"])
    out = []

    # ------------------------------------------------------------------------------------------------ headline
    out.append("Is the real bid-ask on an at-the-money NIFTY option at the close smaller than the Rs 0.50 a side every "
               f"option test assumed? {line1}.")
    out.append("Does the at-the-money straddle's mid-quote fall from 15:00 to the close, as its last trade does? "
               f"{line2}.")
    out.append("")
    out.append("Terms are explained in plain words in GLOSSARY.md (project root); the new ones are glossed below where "
               "they first appear.")
    out.append("")
    out.append("# Step 62 - the real bid-ask, and whether the closing dip is in the quotes")
    out.append("")
    out.append(para(
        f"What was measured. On {n_days} trading days from 2023-08 to 2025-12, NSE's option-chain page, saved about "
        "once a minute, gives each option's bid (the best price a buyer offers), ask (the best price a seller takes) "
        "and last trade (the latest deal's price). The half-spread, half the gap from bid to ask, is what an order "
        "pays against the mid-quote, the halfway price. At the money (the strike nearest the index), 15:15-15:30, "
        f"on ordinary (non-expiry) days it was a median (middle value) Rs {R['line1_h']:.2f} a unit; every option test "
        "charged Rs 0.50."))
    out.append("")
    out.append(para(
        f"The closing dip. From 15:00 to the last snapshot before 15:30 the straddle's (call plus put) mid-quote fell Rs "
        f"{-bo['mid']:,.0f} a lot of 75 and its last trade Rs {-bo['last']:,.0f}: the fall is in the quotes, not in "
        f"trades at the bid. Line two is still NO: on {int(bo['days'])} ordinary days the t-stat (the luck-wobble: "
        f"how many times bigger a result is than chance alone moves it) is {bo['t_mid']:+.2f}, short of -2, and each "
        "snapshot's prices are about 1.5 minutes old, so the last one shows 15:28, not the close."))
    out.append("")
    out.append(para(
        f"What it means. Sold at the bids at 15:00 and bought back at the asks, the dip kept Rs {q2q['net']:+,.0f} a lot "
        f"a day after charges (t {q2q['t']:+.2f}): can a buyer collect it? {collect.capitalize()}. At the measured "
        "spread every "
        f"earlier result gains Rs {min(dl):,.0f} to Rs {max(dl):,.0f} a lot a trade and "
        + ("no graded verdict changes" if not flips else
           "the verdicts that change are " + ", ".join(f"{e['short']} ({e['word']})" for e in flips))
        + f"; the nearest miss is {near['short']}, now t {near['t_new']:+.2f}."))
    out.append("")

    # ------------------------------------------------------------------------------------------------ the rule
    out.append("## The rule, frozen in this file's header before the run")
    out.append("")
    out.append("```")
    out.append("ROADMAP ROW 62, AS REGISTERED 2026-10-02 BEFORE ANY gmshroff SNAPSHOT WAS READ (printed in the report as "
               "written)")
    out.append(wrap_code(REGISTRATION))
    out.append("")
    out.append(RULES)
    out.append("")
    out.append(SEEN_BEFORE)
    out.append("")
    out.append(LIMITS)
    out.append("```")
    out.append("")
    out.append(para(
        "Two departures from the registration, both forced by the source. gmshroff holds no NIFTY file before "
        "August 2023 (version 1 is BANKNIFTY), so the 2022-04 to 2024-10 span cannot be reached; the window measured "
        "is 2023-08 to 2024-12 and 2025-07 to 2025-12. Version 70 (2024-11-28 to 2024-12-04) lies past 2024-10 "
        "because the brief lists it."))
    out.append("")

    # ------------------------------------------------------------------------------------------------ data
    out.append("## The data, and which days it covers")
    out.append("")
    out.append(para(
        "Source: Web - kaggle.com/datasets/gmshroff/option-chains, read through kagglehub one file at a time with no "
        "login; licence unknown, private research only. Kept: data/options/gmshroff_nifty_compact.csv.gz "
        f"({COMPACT.stat().st_size / 1e6:.0f} MB, {R['n_rows']:,} rows) and one row per file in "
        "data/options/gmshroff_manifest.csv. Every raw file was deleted after extraction."))
    out.append("")
    vt = []
    for v, g in pdays.groupby("version"):
        vt.append({"version": f"v{v}", "trading days used": days_list(g["date"]), "days": len(g),
                   "expiry days": int(g["expiry_day"].sum()),
                   "snapshots a day, kept": int(np.median(g["kept"])),
                   "seconds between snapshots": int(np.nanmedian(g["gap_med"])),
                   "first snapshot, earliest to latest": f"{hm(g['first'].min())} to {hm(g['first'].max())}",
                   "last snapshot, earliest to latest": f"{hm(g['last'].min())} to {hm(g['last'].max())}",
                   "snapshots dropped, %": f"{(g['snapshots'] - g['kept']).sum() / g['snapshots'].sum() * 100:.0f}"})
    vt.append({"version": "all", "trading days used": f"{pd.Timestamp(R['days'][0]).date()} to "
                                                      f"{pd.Timestamp(R['days'][-1]).date()}",
               "days": n_days, "expiry days": n_exp, "snapshots a day, kept": int(np.median(pdays["kept"])),
               "seconds between snapshots": int(np.nanmedian(pdays["gap_med"])),
               "first snapshot, earliest to latest": f"{hm(pdays['first'].min())} to {hm(pdays['first'].max())}",
               "last snapshot, earliest to latest": f"{hm(pdays['last'].min())} to {hm(pdays['last'].max())}",
               "snapshots dropped, %":
                   f"{(pdays['snapshots'] - pdays['kept']).sum() / pdays['snapshots'].sum() * 100:.0f}"})
    vt = pd.DataFrame(vt)
    notused = man[man["status"] != "used"]
    reach = int((pdays["last"] >= secs("15:29:00")).sum())
    start16 = int((pdays["first"] < secs("09:16:00")).sum())
    start21 = int((pdays["first"] < secs("09:21:00")).sum())
    late = int((pdays["first"] >= secs("10:00:00")).sum())
    out.append(block(
        "One row is one Kaggle version, about a week of files; the last row is every day together. Times are India "
        "time on the snapshot's own stamp.",
        [("version", "the Kaggle version the files came from"),
         ("trading days used", "every day used, by year and month"),
         ("days", "trading days with at least one kept snapshot"),
         ("expiry days", "of those, days on which the nearest weekly contract expired"),
         ("snapshots a day, kept", "median count of snapshots kept per day"),
         ("seconds between snapshots", "the usual gap between kept snapshots, seconds"),
         ("first snapshot, earliest to latest", "the range of each day's first kept snapshot, clock time"),
         ("last snapshot, earliest to latest", "the range of each day's last kept snapshot, clock time"),
         ("snapshots dropped, %", "share of snapshots dropped as stale, out of order, not live or outside the "
                                  "session, percent")],
        vt,
        f"{n_days} trading days from {len(used)} files carry a snapshot about every "
        f"{int(np.nanmedian(pdays['gap_med']))} seconds; {reach} of {n_days} reach 15:29 on the stamp, only "
        f"{start16} start before 09:16 and {start21} before 09:21, and {late} start at 10:00 or later.",
        "four files hold no trading day and were not used: "
        + ", ".join(f"v{r.version} {str(r.content_dates)}" for r in notused.itertuples())
        + f" (a weekend and two exchange holidays); {', '.join(str(d.date()) for d in R['special'])}, a Diwali "
          "Muhurat evening, is dropped as a special session."))
    out.append("")
    fb = R["forbidden_seen"]
    out.append(para(
        "The forbidden months. No file dated 2025-01-01 to 2025-07-02 was downloaded: every file's name was checked "
        "before its download and every snapshot date after it, and "
        + ("none held a forbidden date." if not fb else f"FORBIDDEN DATES FOUND: {fb}; those files were deleted "
                                                        "unread.")
        + f" The last day used before the window is "
          f"{max(d for d in R['days'] if pd.Timestamp(d) < FORBIDDEN[0]).date()} and the first after it "
          f"{min(d for d in R['days'] if pd.Timestamp(d) > FORBIDDEN[1]).date()}."))
    out.append("")

    # ------------------------------------------------------------------------------------------------ checks
    out.append("## Checks before measuring")
    out.append("")
    lab = {-4: "4 minutes before", -3: "3 minutes before", -2: "2 minutes before", -1: "1 minute before",
           0: "the snapshot's own minute", 1: "1 minute after"}
    ct = pd.DataFrame({"bar compared": [lab[o] for o in uo["offset"]],
                       "underlying value: median gap, points": uo["med"].map("{:.2f}".format),
                       "underlying value within 2 points, %": uo["within2"].map("{:.0f}".format),
                       "index level the quotes imply: median gap, points": io_["med"].map("{:.2f}".format),
                       "last trade against the Kaggle bar: median gap, Rs": km["med"].map("{:.2f}".format),
                       "last trade equal to the Kaggle bar, %": km["eq"].map("{:.1f}".format)})
    out.append(block(
        "One row is a one-minute bar, counted from the bar labelled with the snapshot's own minute (labels mark the "
        f"start of the minute), set against every kept snapshot: {int(uo['n'].max()):,} snapshots for the index, and "
        f"{int(km['n'].max()):,} at-the-money call and put prices on the {R['kag_days']} days the Kaggle one-minute "
        "chains of 2020-2024 also hold.",
        [("bar compared", "which one-minute bar's close the snapshot is set against"),
         ("underlying value: median gap, points", "middle gap between the snapshot's underlying value and the "
                                                  "index bar's close, index points"),
         ("underlying value within 2 points, %", "share of snapshots within 2 points of it, percent"),
         ("index level the quotes imply: median gap, points", "the same gap for the strike plus the call's mid-quote "
                                                              "minus the put's, less that day's typical gap, points"),
         ("last trade against the Kaggle bar: median gap, Rs", "middle gap between the snapshot's last trade and the "
                                                               "same option's one-minute close, rupees a unit"),
         ("last trade equal to the Kaggle bar, %", "share equal to the tick, percent")],
        ct,
        f"all three line up best {abs(best_i)} to {abs(best_u)} bars back: a snapshot's prices are about 1.5 minutes "
        "older than its stamp (the bar labelled two minutes earlier closes one minute before the snapshot's minute "
        "begins), at every hour of the day.",
        f"so the snapshot stamped about 15:29 shows the market at about 15:28, and the one stamped 09:15-09:16 can "
        "still show the page from before the open; the snapshot's own underlying value lags a minute more."))
    out.append("")
    vn = R["vs_nse"]
    vt2 = pd.DataFrame({"compared with": vn["what"], "contract-days": vn["n"].map("{:,}".format),
                        "equal within Rs 0.05, %": vn["eq"].map("{:.0f}".format),
                        "within 1%, %": vn["pct1"].map("{:.0f}".format),
                        "median gap, Rs": vn["med"].map("{:.2f}".format), "dates": vn["years"]})
    out.append(block(
        "One row is one price in NSE's daily file (data/options/nifty_daily_panel.csv.gz) set against the last trade "
        "in each day's last kept snapshot before 15:30, for every nearest-expiry contract within 300 points of the "
        "index that traded that day.",
        [("compared with", "which NSE daily price"), ("contract-days", "contract and day pairs compared"),
         ("equal within Rs 0.05, %", "share agreeing to one tick, percent"),
         ("within 1%, %", "share agreeing within 1% of NSE's price, percent"),
         ("median gap, Rs", "middle size of the gap, rupees a unit"), ("dates", "first and last day compared")],
        vt2,
        f"the last snapshot's last trade agrees with NSE's final traded price to a tick on only {vn['eq'].iloc[0]:.0f}% "
        f"of contract-days (median gap Rs {vn['med'].iloc[0]:.2f}), as expected if it shows about 15:28, not the "
        "final trade.",
        "NSE's closing price, the 30-minute average row 50 described, sits further away still."))
    out.append("")
    bq = R["bad"]
    bt = pd.DataFrame({"kind of quote": bq["kind"], "all kept rows": bq["all_n"].map("{:,}".format),
                       "all kept rows, %": bq["all_pct"].map("{:.2f}".format),
                       "at-the-money call and put": bq["atm_n"].map("{:,}".format),
                       "at-the-money call and put, %": bq["atm_pct"].map("{:.2f}".format)})
    out.append(block(
        f"One row is one kind of unusable quote, counted over the {R['n_kept_rows']:,} rows of kept snapshots and "
        f"over the {R['n_atm_rows']:,} at-the-money call and put rows that part (a) measures.",
        [("kind of quote", "what is wrong with it"), ("all kept rows", "count among every kept row"),
         ("all kept rows, %", "the same as a percent"),
         ("at-the-money call and put", "count among the at-the-money rows"),
         ("at-the-money call and put, %", "the same as a percent")],
        bt,
        f"{bq['atm_pct'].iloc[-1]:.2f}% of at-the-money quotes are unusable and dropped; no quote anywhere had its "
        "bid at or above its ask."))
    out.append("")

    # ------------------------------------------------------------------------------------------------ (a)
    out.append("## (a) The at-the-money bid-ask by time of day")
    out.append("")
    ta = pd.DataFrame({"time of day": a_tab["bucket"],
                       "ordinary days: snapshots": a_tab["ord_n"].map("{:,}".format),
                       "ordinary: median half-spread, Rs": a_tab["ord_med"].map(h3),
                       "ordinary: average, Rs": a_tab["ord_mean"].map(h3),
                       "ordinary: 90th percentile, Rs": a_tab["ord_p90"].map(h3),
                       "ordinary: spread, % of mid-quote": a_tab["ord_pct"].map(r2),
                       "expiry days: snapshots": a_tab["exp_n"].map("{:,}".format),
                       "expiry: median half-spread, Rs": a_tab["exp_med"].map(h3),
                       "expiry: average, Rs": a_tab["exp_mean"].map(h3),
                       "expiry: 90th percentile, Rs": a_tab["exp_p90"].map(h3),
                       "expiry: spread, % of mid-quote": a_tab["exp_pct"].map(r2)})
    out.append(block(
        "One row is one stretch of the trading day by the snapshot's stamp; each cell pools the at-the-money call and "
        "put of the nearest weekly expiry over every kept snapshot in it. Ordinary days are 1 or more trading days "
        "before expiry.",
        [("time of day", "clock time on the stamp, from the first minute up to, not including, the second"),
         ("ordinary days: snapshots", "snapshots measured on ordinary days, each giving a call and a put"),
         ("ordinary: median half-spread, Rs", "the middle half-spread, (ask - bid) / 2, rupees a unit"),
         ("ordinary: average, Rs", "the average half-spread, rupees a unit"),
         ("ordinary: 90th percentile, Rs", "the half-spread only 1 quote in 10 exceeds, rupees a unit"),
         ("ordinary: spread, % of mid-quote", "the middle full spread as a percent of the mid-quote"),
         ("expiry days: snapshots", "the same count on expiry days"),
         ("expiry: median half-spread, Rs", "as above, on expiry days, rupees a unit"),
         ("expiry: average, Rs", "as above, rupees a unit"), ("expiry: 90th percentile, Rs", "as above, rupees a unit"),
         ("expiry: spread, % of mid-quote", "as above, percent")],
        ta,
        f"on ordinary days the at-the-money half-spread is a median Rs {at.loc['15:15-15:25', 'ord_med']:.2f} at "
        f"15:15-15:25 and Rs {at.loc['15:25-15:30', 'ord_med']:.2f} at 15:25-15:30, and the same through the session; "
        f"15:15-15:30 together, call and put pooled, Rs {R['line1_h']:.2f} (call Rs "
        f"{R['line1_by_type'].get('CE', np.nan):.3f}, put Rs {R['line1_by_type'].get('PE', np.nan):.3f}, 90th "
        f"percentile Rs {R['line1_p90']:.2f}), a fifth of the Rs 0.50 assumed.",
        f"the spread is a few ticks of Rs 0.05, and the median quantity on offer at the best bid and ask at the close "
        f"was {R['line1_qty'][0]:,.0f} and {R['line1_qty'][1]:,.0f} units, so a lot of 75 fills at the quote. On "
        "expiry afternoons the option is cheap, so the same one tick is a large percent of its price."))
    out.append("")
    tb = {"time of day": a_tab["bucket"]}
    for typ, nm in (("CE", "call"), ("PE", "put")):
        for g_, gn in (("0", "expiry day"), ("1", "1 day before"), ("2+", "2 or more days before")):
            tb[f"{nm}, {gn}, Rs"] = a_tab[f"{typ}_{g_}"].map(h3)
    for g_, gn in (("0", "expiry day"), ("1", "1 day before"), ("2+", "2 or more days before")):
        tb[f"spread, % of mid-quote, {gn}"] = ((a_tab[f"CE_{g_}_pct"] + a_tab[f"PE_{g_}_pct"]) / 2).map(r2)
    tb = pd.DataFrame(tb)
    nb = a_tab[[f"{t}_{g}_n" for t in ("CE", "PE") for g in ("0", "1", "2+")]].sum()
    cols_b = [("time of day", "clock time on the stamp, as above")]
    for c in list(tb.columns)[1:7]:
        cols_b.append((c, "median half-spread of that leg on days that many trading days before expiry, rupees a "
                          "unit"))
    for c in list(tb.columns)[7:]:
        cols_b.append((c, "median full spread as a percent of the mid-quote, the call's and put's medians averaged"))
    out.append(block(
        "One row is one stretch of the trading day; the cells split part (a) by leg and by trading days left before "
        f"the weekly expiry (0 = expiry day). Quotes: {int(nb[['CE_0_n', 'PE_0_n']].sum()):,} on expiry days, "
        f"{int(nb[['CE_1_n', 'PE_1_n']].sum()):,} one day before, {int(nb[['CE_2+_n', 'PE_2+_n']].sum()):,} two or "
        "more.",
        cols_b, tb,
        "over the whole day, call and put pooled, the half-spread's median, average and 90th percentile are "
        + "; ".join(f"Rs {R['dte_stats'][g_][0]:.3f}, {R['dte_stats'][g_][1]:.3f} and {R['dte_stats'][g_][2]:.3f} {gn}"
                    for g_, gn in (("2+", "two or more days out"), ("1", "the day before expiry"),
                                   ("0", "on expiry day")))
        + "; as a percent of the price it rises sharply on expiry afternoons."))
    out.append("")

    # ------------------------------------------------------------------------------------------------ (b)
    out.append("## (b) Does the closing dip show in the quotes?")
    out.append("")
    dr = R["sd_drops"]
    n_nearby = int(sd["nearby"].sum())
    out.append(para(
        f"Days in this part: {len(sd)}, {int((sd['dte'] >= 1).sum())} ordinary and {int((sd['dte'] == 0).sum())} "
        "expiry; dropped: " + " and ".join(f"{v} {k}" for k, v in dr.items())
        + f". The strike was the one nearest the index at 15:00 on {len(sd) - n_nearby} days and a neighbour within "
          "100 points on " + f"{n_nearby}. The four marks were stamped a median "
        + ", ".join(hm(np.median((sd[f"t_{m}"] - sd["date"]).dt.total_seconds()))
                    for m in ("15:00", "15:15", "15:25", "last")) + "."))
    out.append("")
    tbb = pd.DataFrame({
        "kind of day": b["kind"], "from 15:00 to": b["mark"].map({"15:15": "15:15", "15:25": "15:25",
                                                                  "last": "the last snapshot before 15:30"}),
        "days": b["days"].astype(int), "straddle mid-quote at 15:00, Rs a lot": b["lvl"].map(lambda x: rs(x, False)),
        "mid-quote change, Rs a lot": b["mid"].map(rs), "mid-quote t-stat": b["t_mid"].map(tval),
        "last-trade change, Rs a lot": b["last"].map(rs), "last-trade t-stat": b["t_last"].map(tval),
        "mid-quote change as a share of the last-trade change, %":
            b["share"].map(lambda x: "n/a" if not np.isfinite(x) else f"{x:.0f}"),
        "days the mid-quote fell": [f"{int(f)} of {int(n)}" for f, n in zip(b["fell"], b["days"])]})
    out.append(block(
        "One row is one kind of day and one later snapshot; each change is the at-the-money straddle (the call plus "
        "the put at the strike fixed at 15:00) at that snapshot minus at 15:00, for one lot of 75, before any cost.",
        [("kind of day", "ordinary (1 or more days to expiry) or expiry day"),
         ("from 15:00 to", "the later snapshot"), ("days", "days with all four snapshots"),
         ("straddle mid-quote at 15:00, Rs a lot", "average mid-quote value of the straddle at 15:00, rupees a lot"),
         ("mid-quote change, Rs a lot", "average change in the mid-quote straddle, rupees a lot; minus is a fall"),
         ("mid-quote t-stat", "that average in luck-wobbles; beyond 2 either way is rarely luck"),
         ("last-trade change, Rs a lot", "average change in the last-trade straddle, rupees a lot"),
         ("last-trade t-stat", "that average in luck-wobbles"),
         ("mid-quote change as a share of the last-trade change, %",
          "how much of the last trade's fall the mid-quote also shows, percent"),
         ("days the mid-quote fell", "days on which the mid-quote straddle was lower than at 15:00")],
        tbb,
        f"the mid-quote falls as far as the last trade at every mark: Rs {bo['mid']:+,.0f} against Rs "
        f"{bo['last']:+,.0f} a lot on ordinary days by the last snapshot (t {bo['t_mid']:+.2f}), and Rs "
        f"{be['mid']:+,.0f} against Rs {be['last']:+,.0f} on the {int(be['days'])} expiry days (t {be['t_mid']:+.2f}).",
        f"the gap between the two averages Rs {bo['diff']:+,.0f} a lot on ordinary days (t {bo['t_diff']:+.2f}). With "
        f"a half-spread of Rs {R['line1_h']:.2f}, a last trade can sit only about Rs 8 a lot a leg from the mid, so a "
        "fall of hundreds of rupees must be a fall in the quotes."))
    out.append("")
    tk = pd.DataFrame({
        "prices": ["snapshots: mid-quote, 15:00 mark to the last snapshot",
                   "snapshots: last trade, the same marks",
                   "Kaggle one-minute bars: 15:00 close to 15:27 close",
                   "Kaggle one-minute bars: 15:00 close to 15:28 close",
                   "Kaggle one-minute bars: 15:00 close to 15:29 close"],
        "days": [k_mid[0], k_last[0], k27[0], k28[0], k29[0]],
        "average change, Rs a lot": [rs(x[1]) for x in (k_mid, k_last, k27, k28, k29)],
        "t-stat": [tval(x[3]) for x in (k_mid, k_last, k27, k28, k29)]})
    out.append(block(
        f"One row is one way of pricing the at-the-money straddle's fall from 15:00 on the {len(kpo)} ordinary days "
        "that both these snapshots and the Kaggle one-minute chains of 2020-2024 hold, at the same strike, one lot of "
        "75, before any cost.",
        [("prices", "which prices, and from when to when"), ("days", "days compared"),
         ("average change, Rs a lot", "average change, rupees a lot; minus is a fall"),
         ("t-stat", "that average in luck-wobbles")],
        tk,
        f"the snapshots' fall (Rs {k_mid[1]:+,.0f}) sits between the bars' fall to 15:27 (Rs {k27[1]:+,.0f}) and to "
        f"15:28 (Rs {k28[1]:+,.0f}); by the 15:29 close the bars have fallen Rs {k29[1]:+,.0f}, a last stretch no "
        "snapshot shows.",
        "so the registered last snapshot measures the dip to about 15:28; whether the quotes also fall in the final "
        "90 seconds, or the spread widens there, is unmeasured. The owner's results/close_spread_log.csv, the 15:29 "
        "quotes copied by hand, is the way to see it."))
    out.append("")
    tt = pd.DataFrame({"kind of day": tr["kind"], "prices used": tr["how"], "days": tr["days"].astype(int),
                       "profit per day after charges, Rs a lot": tr["net"].map(rs), "t-stat": tr["t"].map(tval),
                       "days that made money": [f"{int(w)} of {int(n)}" for w, n in zip(tr["won"], tr["days"])],
                       "middle day, Rs a lot": tr["median"].map(rs),
                       "charges per day, Rs a lot": tr["charges"].map(lambda x: rs(x, False))})
    out.append(block(
        "One row is one way of pricing row 60's closing-dip trade on these days: sell the at-the-money call and put "
        "at the 15:00 snapshot, buy both back at the last snapshot before 15:30, one lot of 75, after the discount broker's "
        "charges. The bid-to-ask row is what a real order gets.",
        [("kind of day", "ordinary or expiry day"), ("prices used", "which prices the trade is filled at"),
         ("days", "days priced"), ("profit per day after charges, Rs a lot", "average profit, rupees a lot a day"),
         ("t-stat", "that average in luck-wobbles"), ("days that made money", "days with a profit"),
         ("middle day, Rs a lot", "the median day, rupees a lot"),
         ("charges per day, Rs a lot", "average the discount broker charges, rupees a lot a day")],
        tt,
        f"crossing the spread both ways costs only about Rs {tr.iloc[1]['net'] - q2q['net']:,.0f} a lot against the "
        f"mid-quotes, and the trade kept Rs {q2q['net']:+,.0f} a day on ordinary days (t {q2q['t']:+.2f}) and Rs "
        f"{q2q_e['net']:+,.0f} on the {int(q2q_e['days'])} expiry days (t {q2q_e['t']:+.2f}).",
        "on 2020-2024 minute prices row 60's peek found Rs +207 a day at no spread on ordinary days; these 2023-2025 "
        "days, read to about 15:28, show half of that."))
    out.append("")
    out.append(para(
        f"Could a buyer collect the dip? {collect.capitalize()}: up to the last snapshot the quotes fell as far as the "
        f"trades, so buying back at the ask costs only the Rs {R['line1_h']:.2f} half-spread, but on these "
        f"{int(q2q['days'])} ordinary days the bid-to-ask trade kept Rs {q2q['net']:+,.0f} a day at t "
        f"{q2q['t']:+.2f}, and the last 90 seconds are unseen."))
    out.append("")

    # ------------------------------------------------------------------------------------------------ extras
    out.append("## Descriptive extras (not registered)")
    out.append("")
    ar = R["around"]
    tf = pd.DataFrame({"strike": ar["offset"].map(lambda o: "at the money" if o == 0 else
                                                  f"{abs(o)} points {'above' if o > 0 else 'below'}"),
                       "call, ordinary days, all day, Rs": ar["CE_ord"].map(h3),
                       "put, ordinary days, all day, Rs": ar["PE_ord"].map(h3),
                       "call, ordinary days, 15:15-15:30, Rs": ar["CE_close"].map(h3),
                       "put, ordinary days, 15:15-15:30, Rs": ar["PE_close"].map(h3),
                       "call, expiry days, all day, Rs": ar["CE_exp"].map(h3),
                       "put, expiry days, all day, Rs": ar["PE_exp"].map(h3)})
    out.append(block(
        "One row is one strike relative to the at-the-money one at each snapshot (50 points is one strike step); "
        "each cell is the median half-spread over every kept snapshot, rupees a unit.",
        [("strike", "distance from the at-the-money strike, index points"),
         ("call, ordinary days, all day, Rs", "the call's median half-spread, rupees a unit"),
         ("put, ordinary days, all day, Rs", "the put's, rupees a unit"),
         ("call, ordinary days, 15:15-15:30, Rs", "the call's at the close only, rupees a unit"),
         ("put, ordinary days, 15:15-15:30, Rs", "the put's at the close only, rupees a unit"),
         ("call, expiry days, all day, Rs", "the call's on expiry days, rupees a unit"),
         ("put, expiry days, all day, Rs", "the put's on expiry days, rupees a unit")],
        tf,
        f"one and two strikes from the money the median half-spread stays between Rs "
        f"{np.nanmin(ar.drop(columns='offset').to_numpy()):.3f} and Rs {np.nanmax(ar.drop(columns='offset').to_numpy()):.3f}"
        "; the dearer leg, the one in the money, carries the wider spread."))
    out.append("")
    bv = R["by_version"]
    tg = pd.DataFrame({"version": bv["version"].map(lambda v: f"v{v}"), "dates": bv["dates"],
                       "days": bv["days"], "ordinary days, all day, Rs": bv["ord_all"].map(h3),
                       "ordinary days, 15:15-15:30, Rs": bv["ord_close"].map(h3),
                       "expiry days": bv["exp_days"], "expiry days, all day, Rs": bv["exp_all"].map(h3),
                       "at-the-money option's mid-quote, Rs": bv["straddle"].map(lambda x: rs(x, False, 0))})
    out.append(block(
        "One row is one Kaggle version, in calendar order; the cells are the median at-the-money half-spread, call "
        "and put pooled, rupees a unit.",
        [("version", "the Kaggle version"), ("dates", "its first and last day"), ("days", "trading days in it"),
         ("ordinary days, all day, Rs", "median half-spread over the whole day, rupees a unit"),
         ("ordinary days, 15:15-15:30, Rs", "the same at the close only, rupees a unit"),
         ("expiry days", "expiry days in it"), ("expiry days, all day, Rs", "median half-spread on those, rupees"),
         ("at-the-money option's mid-quote, Rs", "the typical price of one at-the-money option on ordinary days, "
                                                 "rupees a unit, for scale")],
        tg,
        f"the close's half-spread on ordinary days stays between Rs {np.nanmin(bv['ord_close']):.3f} and "
        f"Rs {np.nanmax(bv['ord_close']):.3f} in every version from 2023 to 2025, wider when the option is dearer.",
        "rows 56, 57 and 60 traded 2020-2024, when the at-the-money option cost about the same (row 57: a straddle of "
        "Rs 15,436 a lot, about Rs 103 an option), so the rupee spread should carry over."))
    out.append("")
    f5, w5, f1 = R["first5"], R["first5_with_notlive"], R["first5_minute"]
    if len(f5):
        md5, mn5, p95 = qstats(f5["half"])
        mdw, mnw, p9w = qstats(w5["half"])
        out.append(para(
            f"The first five minutes (rows 49 and 57). Only {f5['date'].nunique()} days, all ordinary, have kept "
            f"snapshots stamped 09:15-09:20: {len(f5)} at-the-money quotes, median half-spread Rs {md5:.3f}, average "
            f"Rs {mn5:.3f}, 90th percentile Rs {p95:.2f}; with the not-live snapshots kept, Rs {mdw:.3f}, Rs {mnw:.3f} "
            f"and Rs {p9w:.2f}. {len(f1)} quotes fall in the 09:15 minute, and with prices 1.5 minutes old none shows "
            "the 09:15:00 first print."))
    else:
        out.append(para("The first five minutes cannot be measured: no kept snapshot falls between 09:15 and 09:20."))
    out.append("")

    # ------------------------------------------------------------------------------------------------ re-pricing
    out.append("## What the measured spread does to earlier results")
    out.append("")
    rows = []
    for e in R["rep"]:
        rows.append({"result": e["label"], "trades or days": f"{e['n']:,}",
                     "profit per trade at Rs 0.50, Rs a lot": rs(e["mean"]), "t-stat at Rs 0.50": f"{e['t']:+.2f}",
                     "spread paid on": f"{len(e['sides'])} leg-sides x {e['units']} units",
                     "measured half-spread per leg-side, Rs": " / ".join(f"{h:.3f}" for _, _, h in e["hs"]),
                     "profit per trade at the measured spread, Rs a lot": rs(e["new"]),
                     "t-stat at the measured spread": f"{e['t_new']:+.2f}",
                     "the row's own gate at this spread (not a re-grade)": e["word"]})
    th = pd.DataFrame(rows)
    out.append(block(
        "One row is one earlier result, re-priced by the subtraction rule (NOTES.md, THE COST MODEL): a cost change "
        "moves the average by the cost difference and leaves the scatter alone, so t_new = t_old + delta / SE, where "
        "SE = mean_old / t_old is the luck-wobble of the average. Each Rs 0.10 of half-spread is Rs 15 a leg a lot of "
        "75 a round trip; an exit at settlement pays none.",
        [("result", "the earlier trade and its window; in-sample means the years the pattern was found in, which "
                    "flatter it"), ("trades or days", "how many it rests on"),
         ("profit per trade at Rs 0.50, Rs a lot", "its published average after cost with the assumed Rs 0.50"),
         ("t-stat at Rs 0.50", "its published luck-wobble"),
         ("spread paid on", "legs times sides that cross the spread, and the units in its lot"),
         ("measured half-spread per leg-side, Rs", "the measured median for each leg-side's own time and kind of "
                                                   "day, in the order traded, rupees a unit"),
         ("profit per trade at the measured spread, Rs a lot", "the average with the measured spread instead"),
         ("t-stat at the measured spread", "its luck-wobble"),
         ("the row's own gate at this spread (not a re-grade)", "what that row's registered pass rule would say")],
        th,
        f"every result gains Rs {min(dl):,.0f} to Rs {max(dl):,.0f} a lot a trade; row 56's 15:00 put "
        f"(Rs {rep['row 56 at 15:00']['new']:+,.0f}) and row 57's call (Rs {rep['row 57 call']['new']:+,.0f}) turn "
        "barely positive, and no graded row changes its word; "
        f"{near['short']} comes closest, t {near['t_new']:+.2f} against a bar of 2.",
        f"rows 48, 50 and 57 trade at the 09:15-09:16 open, which the snapshots barely cover ({int(at.loc['09:15-09:20', 'ord_n'])} "
        "ordinary-day snapshots stamped 09:15-09:20 and none on an expiry morning, where the 09:20-10:00 figure "
        "stands in); the open's spread is likely wider, so their gains here are upper bounds."))
    out.append("")
    out.append("Figures used, each read from its own file and checked against it by the script:")
    out.append("")
    for e in R["rep"]:
        out.append(f"- {e['label']}: {e['src']}, {e['used']}.")
    out.append("")
    out.append(para(
        "Gate notes. Row 48 also needs its worst day within 20% of capital at 4 lots; the spread change moves that "
        "day by a few hundred rupees, so that half stands. Row 50 also passes if his rule beats its control by more "
        "than 2 luck-wobbles; both are single legs paying nearly the same spread, so its -3.68 does not move."))
    out.append("")
    out.append(para(
        "Row 60's gate is t above 2.5 on months no test had read, graded in results/60_closing_dip.md; these are its "
        "in-sample discovery figures (the years the dip was found in), so PASS here is not its grade. Its ordinary-day cell "
        f"rises from Rs +57 (t 2.37) to Rs {rep['row 60 ordinary days']['new']:+,.0f} (t "
        f"{rep['row 60 ordinary days']['t_new']:+.2f}) once the spread is Rs 0.10, not Rs 0.50."))
    out.append("")

    # ------------------------------------------------------------------------------------------------ take-aways
    out.append("## The three things to take away")
    out.append("")
    out.append("1. " + para(
        f"The real bid-ask is a fifth of what every option test charged: at the money, 15:15-15:30, ordinary days, a "
        f"median half-spread of Rs {R['line1_h']:.2f} a unit (90th percentile Rs {R['line1_p90']:.2f}), the same "
        f"through the session, Rs {adv['exp_med']:.2f} on expiry days. Charge Rs {adv['day_med']:.2f} a side "
        f"from now on (Rs {adv['day_p90']:.2f} to be cautious), and keep Rs 0.50 only for the first minute after "
        "09:15, which no snapshot shows."))
    out.append("")
    out.append("2. " + para(
        f"As far as the snapshots reach, about 15:28, the closing dip is in the quotes: the mid-quote fell Rs "
        f"{-bo['mid']:,.0f} a lot against the last trade's Rs {-bo['last']:,.0f}, so a buyer at the ask pays only the "
        f"small spread. But the dip on these days is within luck (t {bo['t_mid']:+.2f}, line two NO), bid to ask it "
        f"kept Rs {q2q['net']:+,.0f} a day (t {q2q['t']:+.2f}), and the final 90 seconds are unmeasured."))
    out.append("")
    out.append("3. " + para(
        f"The measured spread changes no graded verdict: row 48 stays PASS (t {rep['row 48']['t_new']:+.2f}), rows "
        f"50, 56 and 57 stay FAIL, the nearest being {near['short']} at t {near['t_new']:+.2f}. Row 60's in-sample "
        f"cell rises to Rs {rep['row 60 ordinary days']['new']:+,.0f} a day (t "
        f"{rep['row 60 ordinary days']['t_new']:+.2f}), but its grade is row 60's own, on the untouched months."))
    return "\n".join(out)


def pipe_check(text: str):
    bad, block_ = [], []
    for ln in text.splitlines() + [""]:
        if ln.startswith("|"):
            block_.append(ln)
            continue
        if block_:
            n0 = block_[0].count("|")
            bad += [b for b in block_ if b.count("|") != n0]
            block_ = []
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--versions", type=int, nargs="*")
    ap.add_argument("--raw-dir", type=str, default=None)
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--refresh-manifest", action="store_true", help="recount the manifest from the compact file")
    a = ap.parse_args()

    line = [ln for ln in ROADMAP.read_text().splitlines() if ln.startswith("| 62 |")]
    registered = lambda x: x.strip().split(" | ")[:-2]            # every column but the result and the status
    assert line and registered(line[0]) == registered(REGISTRATION), "roadmap row 62's registration has changed"

    if a.refresh_manifest:
        refresh_manifest()
        return 0
    if a.build:
        raw = Path(a.raw_dir) if a.raw_dir else Path(tempfile.mkdtemp(prefix="gmshroff_raw_"))
        build(a.versions or PLAN, raw)
        return 0

    check_earlier()
    R = measure()
    text = report(R)
    bad = pipe_check(text)
    print(text)
    print(f"\nCHECKS: table rows with a wrong pipe count: {len(bad)}; paragraphs over 4 lines: {len(LONG_PARAS)}")
    for x in bad[:5] + LONG_PARAS:
        print("   ", x)
    if a.save:
        assert not bad and not LONG_PARAS, "report breaks the template; not saved"
        REPORT.write_text(text + "\n")
        print(f"\nwrote {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
