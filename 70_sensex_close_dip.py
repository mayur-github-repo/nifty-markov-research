"""
Row 70 - THE CLOSING DIP ON SENSEX WEEKLY OPTIONS, a third instrument and one that still has weekly expiries.

WHY IT EXISTS
Selling the at-the-money straddle (the call plus the put at the strike nearest the index) at the 15:00 close and buying it
back at the 15:29 close made money after cost on NIFTY on months no test had read (row 60) and on BANKNIFTY (row 64, t
7.66). BANKNIFTY has had no weekly options since November 2024; SENSEX (BSE) still has them. If SENSEX shows the same dip,
the owner has a second market for the same trade. ONE graded cell: ordinary days, 15:00 to 15:29, after the discount broker's
charges at BSE's rate (costs.option_round_trip_bse) and a stated half-spread of 0.10% of each leg's price per side.

RUN
  .venv/bin/python 70_sensex_close_dip.py --stage-a      the source checks and the choice (reads no bar stamped 15:00+)
  .venv/bin/python 70_sensex_close_dip.py                everything, printed
  .venv/bin/python 70_sensex_close_dip.py --save         ... and write results/70_sensex_close_dip.md
  --cache DIR     keep per-day extractions in DIR (pickles named row70_*.pkl); a re-run reuses them
  --workers N     processes for the per-day extraction (default: CPU count)
READS ONLY data/options/sensex/ (the two Hugging Face datasets as csv.gz, made by sensex_loader.py --convert, and BSE's
daily records, made by sensex_loader.py --download-bse, each listed in a manifest), data/options/sensex/independent/ (the
Kaggle SENSEX minute file), data/SENSEX_yahoo_daily.csv, the NIFTY chains (option_chain_loader, dhan_loader) and
research/roadmap.md. WRITES ONLY results/70_sensex_close_dip.md (--save) and DIR (--cache).
"""
from __future__ import annotations

import argparse
import importlib
import os
import pickle
import sys
import textwrap
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import sensex_loader as sxl
from costs import option_round_trip, option_round_trip_bse

peek = importlib.import_module("60_peek_close_dip")     # the NIFTY method, imported unchanged (nearest_pair)
nearest_pair = peek.nearest_pair

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "results" / "70_sensex_close_dip.md"
ROADMAP = ROOT / "research" / "roadmap.md"
YAHOO = ROOT / "data" / "SENSEX_yahoo_daily.csv"

LOT = 20                       # units per SENSEX lot used in every table (see RULES, "lot")
NIFTY_LOT = 75                 # the peek's lot, used only for the NIFTY tie-out
CELLS = [("15:00", "15:29"), ("15:00", "15:15"), ("10:30", "10:59"), ("13:00", "13:29")]
GRADED = "15:00->15:29"
MARKS = ["15:00"] + [f"15:{m:02d}" for m in range(1, 30)]          # every minute, 15:00 to 15:29
PEEK_MARKS = ["15:00", "15:05", "15:10", "15:15", "15:20", "15:25", "15:27", "15:28", "15:29"]
HALF_PCT = 0.0010              # the stated half-spread: 0.10% of each leg's price, per side
GATE_T = 2.0
CAPITAL = 1_000_000
RISK_LIMIT = 0.20
MARGIN_PCT = 0.13              # see RULES, "sizing"
LAGS = (-1, 0, 1)
OPEN_BAR, SPOT_BAR, SPOT_PTS = 0.90, 0.90, 1.0                     # the stage-A qualifying bars
HL_BAR = 0.90                                                      # the stage-B validation bar

REGISTRATION = (
    '| 70 | THE CLOSING DIP ON SENSEX WEEKLY OPTIONS, a third instrument and one that still has weekly expiries '
    "(registered 2026-10-02 at the owner's request, before any SENSEX option price was read) | sell the at-the-money "
    'SENSEX call and put (BSE, nearest weekly expiry, strike nearest the index at 15:00) at the 15:00 close and buy '
    'both back at the 15:29 close; ordinary days and expiry days apart; the ONE graded cell is ordinary days; '
    'descriptive beside it: expiry days, the 15:00-to-15:15 sale, the same 29-minute sale at 10:30 and at 13:00, the '
    'median path of the 15:00 straddle minute by minute to 15:29, and each year | the first SENSEX weekly-option '
    'one-minute source found and validated, chosen on coverage and validation ONLY, before any price stamped 15:00 to'
    " 15:29 is read (search order: the Dhan file's expiry codes 2 and 3, which row 60 found hold another index; then "
    "Kaggle datasets); validated against BSE's daily option records for open, high, low and close; the index from the"
    " same source's spot or a SENSEX minute file | the whole window the source covers decides (SENSEX weekly options "
    "relaunched in May 2023) | The discount broker charges at BSE's own exchange rate (a new costs.option_round_trip_bse, "
    "sourced) plus a STATED half-spread of 0.10% of each leg's price per side, NIFTY's measured share of price (row "
    '62), since no SENSEX quote data exists in the project; the break-even half-spread reported | ordinary days make '
    'money after cost with t above 2 | not run | PROPOSED |')

RULES = """\
THE MEASUREMENTS AND DECISION RULES (fixed 2026-10-02 after the downloads, before any bar of either candidate source was
read; printed in the report as written)
    search     in the registered order: the Dhan file's expiry codes 2 and 3 (no SENSEX: NIFTY's later weeklies and
               stray BANKNIFTY-level rows); Kaggle (no SENSEX option minute data); then other free sources: two Hugging
               Face datasets hold SENSEX weekly options at one minute, codepyx23/india-index-options-1m (CANDIDATE C:
               one file per expiry, 2023-08-11 to 2026-07-30, with its own SENSEX index file) and
               rissin/nse-options-intraday (CANDIDATE R: Upstox's expired-contract candles from 2024-10, no index file).
               Both downloaded whole for SENSEX; every file matches the SHA-256 and size Hugging Face lists for it
               (data/options/sensex/manifest.csv). BSE's daily records: bseindia.com's equity-derivatives bhavcopy, every
               weekday 2023-08-01 to 2026-07-31 (data/options/sensex/bse/bse_manifest.csv).
    nearest    a day's contract is the earliest SENSEX expiry on or after the day in BSE's daily record for that day; a
               source day is used only if the source's own nearest expiry that day is that one (else dropped, counted).
               An expiry day is a day on which that contract expires; every other day is ordinary.
    stage A    THE CHOICE, before any bar stamped 15:00 or later is read (every check reads only bars stamped 09:15 to
               14:59; BSE's daily record is used for its open, its list of expiries and its lot only). For each
               candidate:
               (a) coverage: the days used under "nearest"; and the ordinary days on which the strike nearest the 14:59
                   index has a traded call and put in the 14:59 bar;
               (b) open: each contract-day's first traded bar's open against BSE's open, every contract of the day's
                   nearest expiry traded that day in both: the share equal to the paisa, and within 1%;
               (c) spot: the index the candidate would use (C's index file; R has none and would use C's) against an
                   independent SENSEX minute file (Kaggle sandeepkapri/sensex-minute-data-08-mar-2018-to-22-mar-2024) on
                   the minutes both hold before 15:00, at the same stamp and one minute either side; and the 09:15 open
                   against Yahoo's daily open (data/SENSEX_yahoo_daily.csv);
               (d) stamps: the first bar of each day is stamped 09:15; the index the options imply (strike + call - put
                   at the listed strike nearest the 14:00 index, every minute 14:00-14:59 in which both traded, less that
                   day's median gap) tracks the index file most closely at the same stamp, not one minute either side;
               (e) zero-volume bars: their share, and whether they copy an earlier price;
               (f) provenance, reported only: each candidate's NIFTY bars (its sampled NIFTY expiries) against the
                   project's validated NIFTY minute files (the Kaggle chains to 2024-10-31, the Dhan file from
                   2025-01-01), each minute's close before 15:00: the share equal to the paisa.
    CHOICE     a candidate QUALIFIES if its open equals BSE's to the paisa on at least 90% of the contract-days compared
               (b) and the index it would use is within 1 point of the independent file at the same stamp on at least 90%
               of the shared minutes (c). Of those that qualify, the one with more ordinary days with an at-the-money
               pair at 14:59 (a) is chosen; a tie goes to C (the longer calendar). If none qualifies, the row STOPS:
               there is no validated SENSEX minute source.
    stage B    after the choice and before any trade: the chosen source's day high, low and close per contract-day
               against BSE's (the close against BSE's close and, from 2024, its last traded price), the share equal to
               the paisa and within 1%. The source is VALIDATED if its high and its low each equal BSE's to the paisa on
               at least 90% of contract-days; if not, the other qualifying candidate goes through stage B; if none is
               validated, the row STOPS. The close is reported, not graded (row 60: a minute file's 15:29 close equals
               the exchange's last trade about half the time).
    clock      bars stamped at the START of their minute, India time (checked in stage A): "the HH:MM close" is the last
               trade of the bar stamped HH:MM.
    strike     60_peek_close_dip.nearest_pair, imported unchanged: of the strikes within 100 points of the index close
               at the entry minute (one SENSEX strike step either way), the nearest whose call and put both traded in the
               entry minute and in the exit minute; a tie goes to the lower strike; traded bars only (volume above 0). A
               day with no such strike is dropped, counted.
    trade      SELL the call and the put at the entry close, BUY both back at the exit close, one lot of 20 units each.
               Cells, entry to exit: 15:00 to 15:29 (ordinary days: THE ONE GRADED CELL; expiry days: descriptive),
               15:00 to 15:15, 10:30 to 10:59 and 13:00 to 13:29 (descriptive; the last two are the time-of-day control).
    lot        20 units on every day: SENSEX's lot from the first weekly expiry after 3 January 2025 to today (10 units
               before). Charges and the half-spread are proportional to units, so the 10-unit lot of 2023-2024 earns
               exactly half of every rupee figure; each result is also shown as a percent of that day's entry straddle
               value (20 x the call's plus the put's sale price), averaged over days.
    cost       costs.option_round_trip_bse(20 x sale price, 20 x buy-back price) on each leg, sold to open (The discount broker, at
               BSE's own exchange charge), plus the STATED half-spread: 0.10% of each leg's price on entry and on exit,
               20 x 0.001 x (call in + put in + call out + put out) a straddle. Break-even half-spread = the average after
               charges and before any spread, divided by the average of 20 x (call in + put in + call out + put out): the
               one share of each leg's price at which the average profit is zero; also in rupees a unit (the average
               divided by 4 x 20), for comparison with rows 60-64.
    t          the luck-wobble: mean / (sd / sqrt(days)), one trade a day per cell.
    GATE       LINE 1 is YES if the 15:00-to-15:29 sale on ordinary days makes money after cost with t above 2 over the
               whole window the chosen source covers; otherwise NO.
    calmer     descriptive: the graded cell on the calmer and the wilder half of its days, split at the median of the
               index's range so far that day (highest high minus lowest low over the 09:15 to 15:00 bars, as a percent of
               the 15:00 close: known at the moment of sale); a day at the median counts as calmer. And each calendar year.
    path       descriptive: the 15:00 straddle's value at every minute 15:01 to 15:29 minus its 15:00 value, per lot of 20
               and as a percent of its 15:00 value, median over days, ordinary and expiry days apart, all years and each
               year; carried prices allowed (each contract's last trade, the peek's part 2), strike from nearest_pair with
               a price at every minute. "The drop sits in the last minute": the median step 15:28 to 15:29, and the
               average change over 15:00-15:15, 15:15-15:28 and 15:28-15:29 as shares of the average change 15:00-15:29.
    NIFTY      the same extraction and arithmetic run on the NIFTY chains (option_chain_loader.py, data/NIFTY
               50_minute.csv, lot 75) must reproduce the peek's 20 printed figures (row 64's tie-out list) before any
               SENSEX trade is computed.
    sizing     the test capital. Margin for a short at-the-money straddle: SENSEX's own if a page read gives it; otherwise 13% of
               the contract value (20 x the median 15:00 index of the graded days), NIFTY's SPAN-plus-exposure ratio
               verified for 18 Sep 2026 (row 50), borrowed and said so. All-in = the most lots the margin allows;
               risk-managed = the most lots whose worst losing run on the graded record, in date order, stays at or under
               20% of capital. Profit per month = the total over the graded days / the months from the first to the last
               graded day."""

SEEN_BEFORE = """\
WHAT WAS SEEN BEFORE THESE RULES WERE FIXED (2026-10-02; stated so the reader can judge)
    The Dhan file's codes 2 and 3: spot and strike levels only, every bar stamped 15:00-15:29 dropped before looking.
    Dataset listings, READMEs, file names, sizes and schemas (column names and types, row counts) of the two Hugging Face
    datasets, a GitHub repository's file names, and the schemas of four parquet files: no row of any of them. While
    finding BSE's file formats, the first rows of BSE's daily records for two days: 2025-08-05 (one SENSEX call far out of
    the money, 84900 for 12 August, at Rs 4-8) and 2023-10-16 (five SENSEX options of the 20 October expiry near the
    money, their day open, high, low and close). These are whole-day prices from BSE, not one-minute bars; no 15:00 or
    15:29 price, and no change between them, of any SENSEX option had been seen. NIFTY's and BANKNIFTY's results (rows
    56, 60, 62, 64) are known: they are why this row exists."""

STAGE_A_NOTE = """\
AFTER THE RULES WERE FIXED AND BEFORE THE CHOICE (2026-10-02; nothing stamped 15:00 or later was read)
    Stage A was first run on candidate C with the BSE days downloaded by then (to 2025-04, then to 2025-09). C's open fell
    short of its bar, so the open was examined further, on day opens and bars before 15:00 only: C equals BSE's open on
    every contract-day of every month from 2023-10 to 2024-12 and on about half from 2025-01 on, worst on the busiest
    contracts; R equals BSE's open on 94-100% in every quarter from 2024-10; C and R agree on 92% of bars in 2024-Q4 and
    on 73-78% of bar opens from 2025; C's raw files hold no duplicate bars, so the change is in C, not in the conversion.
    (These were scratch checks, not reproduced by this file; the by-month open match it does compute is in the table.)
    The rule was then applied as written, on all of BSE's days, and chose R. The NIFTY tie-out ran before any SENSEX
    trade was computed."""

LIMITS = """\
KNOWN LIMITS, stated up front
    The sources hold last trades, not quotes: a minute close is the last deal, not a fill. No SENSEX bid or ask exists in
    the project, so the half-spread is a stated 0.10% of price (NIFTY's measured share, row 62), not measured. Neither
    source names its upstream feed for certain (C powers a backtester; R says Upstox's expired-contract service). R has
    no index file, so the index comes from C's SENSEX minute file, checked in stages A and B; it ends 2026-07-02. The
    window shares its days with NIFTY's graded and partly-seen months (rows 60-62), so SENSEX is a second market on the
    same days, not an independent sample of days. SENSEX's weekly expiry moved from Friday to Tuesday (January 2025) and
    to Thursday (September 2025). Licences: C is CC BY-NC 4.0, R "other": private research only, never republish."""

# The peek's printed NIFTY figures (NOTES.md 2026-10-01 entry; results/64_banknifty_close_dip.md's tie-out table).
TIEOUT = [("15:00 to 15:29, ordinary days: days", 943, 0),
          ("15:00 to 15:29, expiry days: days", 252, 0),
          ("15:00 to 15:29, ordinary days: break-even half-spread, Rs", 0.69, 2),
          ("15:00 to 15:15, ordinary days: break-even half-spread, Rs", 0.10, 2),
          ("path, ordinary days: median change by 15:05, Rs a lot of 75", -71, 0),
          ("path, ordinary days: median change by 15:10, Rs a lot of 75", -82, 0),
          ("path, ordinary days: median change by 15:15, Rs a lot of 75", -86, 0),
          ("path, ordinary days: median change by 15:20, Rs a lot of 75", -75, 0),
          ("path, ordinary days: median change by 15:25, Rs a lot of 75", -169, 0),
          ("path, ordinary days: median change by 15:27, Rs a lot of 75", -131, 0),
          ("path, ordinary days: median change by 15:28, Rs a lot of 75", -176, 0),
          ("path, ordinary days: median change by 15:29, Rs a lot of 75", -240, 0),
          ("path, ordinary days: median last-minute step, 15:28 to 15:29, Rs a lot of 75", -64, 0),
          ("path, ordinary days: median straddle at 15:00, Rs a lot of 75", 13489, 0),
          ("path, ordinary days: median change 15:00 to 15:29, % of the straddle", -1.9, 1),
          ("path, ordinary days: average fall 15:00 to 15:29 in 2020, Rs a lot of 75", 209, 0),
          ("path, ordinary days: average fall 15:00 to 15:29 in 2021, Rs a lot of 75", 165, 0),
          ("path, ordinary days: average fall 15:00 to 15:29 in 2022, Rs a lot of 75", 239, 0),
          ("path, ordinary days: average fall 15:00 to 15:29 in 2023, Rs a lot of 75", 132, 0),
          ("path, ordinary days: average fall 15:00 to 15:29 in 2024, Rs a lot of 75", 509, 0)]


# ------------------------------------------------------------------------------------------------------------ helpers

def stat(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    n = len(v)
    if n < 2:
        return n, (v.mean() if n else np.nan), np.nan, np.nan
    m, sd = v.mean(), v.std(ddof=1)
    return n, m, sd, (m / (sd / np.sqrt(n)) if sd > 0 else np.nan)


def worst_run(x) -> float:
    """Largest fall from a high point of the running total (starting at zero) to a later low; a positive number."""
    eq = np.concatenate([[0.0], np.cumsum(np.asarray(x, float))])
    return float((np.maximum.accumulate(eq) - eq).max())


def d8(x) -> str:
    return pd.Timestamp(x).strftime("%Y-%m-%d")


def hm(ts: pd.Series) -> pd.Series:
    return ts.dt.strftime("%H:%M")


# ------------------------------------------------------------------------------------- 1. BSE's calendar of contracts

def bse_calendar(pan: pd.DataFrame) -> pd.DataFrame:
    """Per BSE trading day: the nearest SENSEX expiry on or after it (BSE's own list), how many expiries are listed, and
    the lot BSE gives for that contract (the common format only, 2024 on)."""
    p = pan[pan["expiry"] >= pan["date"]]
    near = p.groupby("date")["expiry"].min().rename("nearest")
    n_exp = p.groupby("date")["expiry"].nunique().rename("n_expiries")
    q = p.join(near, on="date")
    q = q[q["expiry"] == q["nearest"]]
    lot = q.groupby("date")["lot"].agg(lambda s: s.mode().iloc[0] if s.notna().any() else np.nan).rename("lot")
    fmt = q.groupby("date")["format"].first()
    cal = pd.concat([near, n_exp, lot, fmt], axis=1).reset_index()
    cal["expiry_day"] = cal["date"] == cal["nearest"]
    return cal


def source_days(src: str, cal: pd.DataFrame) -> pd.DataFrame:
    """Each BSE day against the source's own nearest expiry that day; used = they agree."""
    ex = sxl.expiries(src)
    sn = ex.groupby("date")["expiry"].min().rename("src_nearest")
    out = cal.join(sn, on="date")
    out["used"] = out["src_nearest"] == out["nearest"]
    out["why"] = np.where(out["src_nearest"].isna(), "no bars that day",
                          np.where(out["used"], "used", "source's nearest expiry is not BSE's"))
    return out


# --------------------------------------------------------------------------------------- 2. stage A (before 15:00)

def stage_a(src: str, pan: pd.DataFrame, cal: pd.DataFrame, ix: pd.DataFrame, indep: pd.DataFrame,
            yahoo: pd.DataFrame) -> dict:
    sd = source_days(src, cal)
    use = sd[sd["used"]]
    if use.empty:
        return dict(src=src, days=0, sd=sd)
    lo, hi = use["date"].min(), use["date"].max()
    raw = sxl.load_near(src, lo, hi, before="15:00", raw=True)
    raw = raw[raw["timestamp"].dt.normalize().isin(set(use["date"]))]
    raw = raw.assign(date=raw["timestamp"].dt.normalize())
    tr = raw[raw["volume"] > 0]
    # (e) zero-volume bars
    z = raw["volume"] == 0
    flat = (raw["open"] == raw["high"]) & (raw["high"] == raw["low"]) & (raw["low"] == raw["close"])
    zero = dict(bars=len(raw), zero_share=float(z.mean()), zero_flat=float(flat[z].mean()) if z.any() else np.nan)
    if z.any():
        r2 = raw.sort_values(["expiry", "strike", "type", "timestamp"], kind="stable")
        prev = r2.groupby(["date", "expiry", "strike", "type"])["close"].shift()
        zz = r2["volume"] == 0
        zero["zero_copies_prev"] = float((r2.loc[zz, "close"] == prev[zz]).mean())
    # (b) open against BSE
    first = tr.sort_values("timestamp", kind="stable").groupby(["date", "expiry", "strike", "type"]).agg(
        src_open=("open", "first")).reset_index()
    b = pan[pan["contracts"] > 0][["date", "expiry", "strike", "type", "open", "format"]]
    m = first.merge(b, on=["date", "expiry", "strike", "type"])
    diff = (m["src_open"] - m["open"]).abs()
    opens = dict(compared=len(m), days=m["date"].nunique(), equal=float((diff < 0.005).mean()) if len(m) else np.nan,
                 within1=float((diff <= 0.01 * m["open"].abs()).mean()) if len(m) else np.nan,
                 src_only=len(first) - len(m),
                 bse_only=int(len(b[b["date"].isin(set(use["date"])) & b["expiry"].isin(set(use["nearest"]))]) - len(m)),
                 by_format={f: float((diff[m["format"] == f] < 0.005).mean()) for f in m["format"].unique()},
                 by_month={str(k): (float(v.mean()), int(len(v))) for k, v in
                           (diff < 0.005).groupby(m["date"].dt.to_period("M"))})
    # (a) the at-the-money pair at 14:59, on ordinary days
    t59 = tr[hm(tr["timestamp"]) == "14:59"]
    pair_days = []
    for d, g in t59.groupby("date"):
        ts = d + pd.Timedelta("14:59:00")
        if ts not in ix.index:
            continue
        px = g.assign(hm="14:59").pivot_table(index=["strike", "type"], columns="hm", values="close", aggfunc="last")
        if nearest_pair(px, float(ix.loc[ts, "close"]), ["14:59"]) is not None:
            pair_days.append(d)
    ordd = set(use.loc[~use["expiry_day"], "date"])
    cov = dict(days=len(use), first=lo, last=hi, ordinary=len(ordd), expiry=int(use["expiry_day"].sum()),
               pair_ordinary=len(ordd & set(pair_days)), pair_expiry=len(set(pair_days) - ordd),
               minutes=float(raw.groupby("date")["timestamp"].nunique().median()),
               strikes=float(raw.groupby("date")["strike"].nunique().median()),
               dropped=sd[~sd["used"]].groupby("why").size().to_dict())
    # (d) stamps: the first bar, and the option-implied index against the index file
    first_bar = raw.groupby("date")["timestamp"].min()
    stamps = dict(first_0915=int((hm(first_bar) == "09:15").sum()), days=len(first_bar),
                  first_other=sorted({t for t in hm(first_bar) if t != "09:15"})[:6])
    resid = {lag: [] for lag in LAGS}
    best0 = ndays = 0
    for d, g in tr[(hm(tr["timestamp"]) >= "14:00")].groupby("date"):
        t0 = d + pd.Timedelta("14:00:00")
        if t0 not in ix.index:
            continue
        strikes = np.sort(g["strike"].unique())
        k0 = int(strikes[np.argmin(np.abs(strikes - ix.loc[t0, "close"]))])
        p = g[g["strike"] == k0].pivot_table(index="timestamp", columns="type", values="close", aggfunc="last")
        if not {"CE", "PE"} <= set(p.columns):
            continue
        p = p.dropna()
        if len(p) < 10:
            continue
        imp = (k0 + p["CE"] - p["PE"]).to_numpy()
        meds = {}
        for lag in LAGS:
            gap = imp - ix["close"].reindex(p.index + pd.Timedelta(minutes=lag)).to_numpy()
            gap = gap[np.isfinite(gap)]
            meds[lag] = np.abs(gap - np.median(gap)) if len(gap) >= 10 else None
        if any(v is None for v in meds.values()):
            continue
        ndays += 1
        for lag in LAGS:
            resid[lag].append(meds[lag])
        best0 += np.median(meds[0]) <= min(np.median(meds[-1]), np.median(meds[1]))
    stamps.update(parity={lag: float(np.median(np.concatenate(resid[lag]))) if resid[lag] else np.nan for lag in LAGS},
                  parity_best0=int(best0), parity_days=ndays)
    return dict(src=src, sd=sd, coverage=cov, opens=opens, zero=zero, stamps=stamps)


def spot_check(ix: pd.DataFrame, indep: pd.DataFrame, yahoo: pd.DataFrame, days) -> dict:
    """C's index file against the independent minute file (minutes before 15:00 both hold) and Yahoo's daily open."""
    days = set(pd.DatetimeIndex(days))
    a = ix[(ix.index.normalize().isin(days)) & (ix.index.strftime("%H:%M") < "15:00")]
    out = {}
    for lag in LAGS:
        b = indep["close"].reindex(a.index + pd.Timedelta(minutes=lag))
        ok = b.notna().to_numpy()
        dif = np.abs(a["close"].to_numpy()[ok] - b.to_numpy()[ok])
        out[lag] = dict(minutes=int(ok.sum()), within1=float((dif <= SPOT_PTS).mean()) if ok.any() else np.nan,
                        median=float(np.median(dif)) if ok.any() else np.nan)
    shared_days = sorted(set(a.index.normalize()) & set(indep.index.normalize()))
    o915 = ix[ix.index.strftime("%H:%M") == "09:15"]["open"]
    o915.index = o915.index.normalize()
    o915 = o915[o915.index.isin(days)]
    y = yahoo["open"].reindex(o915.index)
    ok = y.notna()
    dy = (o915[ok] - y[ok]).abs()
    return dict(lags=out, shared_days=len(shared_days), first=shared_days[0] if shared_days else None,
                last=shared_days[-1] if shared_days else None, yahoo_days=int(ok.sum()),
                yahoo_within1=float((dy <= SPOT_PTS).mean()), yahoo_within10=float((dy <= 10).mean()),
                yahoo_median=float(dy.median()))


def nifty_provenance(src: str) -> dict:
    """The candidate's NIFTY bars against the project's validated NIFTY minute files, closes before 15:00."""
    import dhan_loader as dl
    import option_chain_loader as ocl
    ex = sxl.expiries(src, "NIFTY")
    days = sorted(ex["date"].unique())
    rows = []
    for d in days:
        d = pd.Timestamp(d)
        s = sxl.load_near(src, d, und="NIFTY", before="15:00")
        if s.empty:
            continue
        try:
            if d <= pd.Timestamp("2024-10-31"):
                ref = ocl.load_chain(d)
            elif d >= pd.Timestamp("2025-01-01"):
                ref = dl.load_dhan(d)
            else:
                continue
        except FileNotFoundError:
            continue
        ref = ref[hm(ref["timestamp"]) < "15:00"]
        m = s.merge(ref[["timestamp", "expiry", "strike", "type", "close"]], on=["timestamp", "expiry", "strike", "type"],
                    suffixes=("", "_ref"))
        if len(m):
            rows.append(dict(day=d, n=len(m), eq=int(((m["close"] - m["close_ref"]).abs() < 0.005).sum()),
                             ref="Kaggle chains" if d <= pd.Timestamp("2024-10-31") else "Dhan file"))
    r = pd.DataFrame(rows)
    if r.empty:
        return dict(days=0)
    by = {k: dict(days=len(g), minutes=int(g["n"].sum()), equal=float(g["eq"].sum() / g["n"].sum()))
          for k, g in r.groupby("ref")}
    return dict(days=len(r), minutes=int(r["n"].sum()), equal=float(r["eq"].sum() / r["n"].sum()), by=by,
                first=r["day"].min(), last=r["day"].max())


def choose(A: dict, spot: dict) -> tuple[str | None, dict]:
    qual = {}
    for src, a in A.items():
        ok_open = a.get("opens", {}).get("equal", 0) >= OPEN_BAR
        ok_spot = spot["lags"][0]["within1"] >= SPOT_BAR
        qual[src] = dict(open_ok=bool(ok_open), spot_ok=bool(ok_spot), qualifies=bool(ok_open and ok_spot),
                         pair_ordinary=a.get("coverage", {}).get("pair_ordinary", 0))
    q = [s for s in qual if qual[s]["qualifies"]]
    if not q:
        return None, qual
    best = max(q, key=lambda s: (qual[s]["pair_ordinary"], s == "codepyx23"))
    return best, qual


# ------------------------------------------------------------------------------- 3. stage B (after the choice)

def stage_b(src: str, pan: pd.DataFrame, sd: pd.DataFrame) -> dict:
    """The chosen source's day high, low and close per contract-day against BSE's daily record."""
    use = sd[sd["used"]]
    tr = sxl.load_near(src, use["date"].min(), use["date"].max())
    tr = tr[tr["timestamp"].dt.normalize().isin(set(use["date"]))]
    tr = tr.assign(date=tr["timestamp"].dt.normalize()).sort_values("timestamp", kind="stable")
    day = tr.groupby(["date", "expiry", "strike", "type"]).agg(s_open=("open", "first"), s_high=("high", "max"),
                                                                 s_low=("low", "min"), s_close=("close", "last"),
                                                                 last_bar=("timestamp", "max")).reset_index()
    b = pan[pan["contracts"] > 0]
    m = day.merge(b, on=["date", "expiry", "strike", "type"])
    m["exp_day"] = m["date"] == m["expiry"]

    def share(a, c, sel=None):
        x = m if sel is None else m[sel]
        d = (x[a] - x[c]).abs()
        ok = x[c].notna()
        return dict(n=int(ok.sum()), equal=float((d[ok] < 0.005).mean()) if ok.any() else np.nan,
                    within1=float((d[ok] <= 0.01 * x.loc[ok, c].abs()).mean()) if ok.any() else np.nan)
    new = m["format"] == "new"
    old_ok = (m["format"] == "old") & ~m["exp_day"]
    out = dict(compared=len(m), days=m["date"].nunique(), open=share("s_open", "open"), high=share("s_high", "high"),
               low=share("s_low", "low"), close_new=share("s_close", "close", new), last_new=share("s_close", "last", new),
               close_old=share("s_close", "close", old_ok), last_bar_1529=float((hm(m["last_bar"]) >= "15:29").mean()),
               by_year={y: dict(high=float(((g["s_high"] - g["high"]).abs() < 0.005).mean()),
                                low=float(((g["s_low"] - g["low"]).abs() < 0.005).mean()), n=len(g))
                        for y, g in m.groupby(m["date"].dt.year)})
    out["validated"] = bool(out["high"]["equal"] >= HL_BAR and out["low"]["equal"] >= HL_BAR)
    # the index file's last bar against BSE's underlying close (common format) and Yahoo's close
    ix = sxl.load_index()
    last = ix[ix.index.strftime("%H:%M") <= "15:30"].groupby(ix.index[ix.index.strftime("%H:%M") <= "15:30"]
                                                             .normalize())["close"].last()
    und = pan[pan["format"] == "new"].groupby("date")["underlying"].median()
    j = pd.concat([last.rename("ix"), und.rename("bse")], axis=1).dropna()
    out["index_close"] = dict(days=len(j), within1=float(((j["ix"] - j["bse"]).abs() <= 1).mean()) if len(j) else np.nan,
                              median=float((j["ix"] - j["bse"]).abs().median()) if len(j) else np.nan)
    y = load_yahoo()["close"]
    j2 = pd.concat([last.rename("ix"), y.rename("y")], axis=1).dropna()
    j2 = j2[j2.index.isin(set(use["date"]))]
    out["index_close_yahoo"] = dict(days=len(j2), within1=float(((j2["ix"] - j2["y"]).abs() <= 1).mean()),
                                    median=float((j2["ix"] - j2["y"]).abs().median()))
    return out


# --------------------------------------------------------------------------------------- 4. per-day extraction

def _pivot(ch: pd.DataFrame, minutes):
    """The peek's own selection: bars at the listed minutes, closes pivoted to (strike, type) x minute."""
    ch = ch[ch["timestamp"].dt.strftime("%H:%M").isin(minutes)]
    if ch.empty:
        return None, ch
    ch = ch.assign(hm=ch["timestamp"].dt.strftime("%H:%M"))
    return ch.pivot_table(index=["strike", "type"], columns="hm", values="close", aggfunc="last"), ch


def extract_day(job):
    """One trading day of one instrument: the checks, the trades of every cell, the 15:00 path, the day's calm.
    job = (inst, day, raw traded bars of the day's nearest expiry or None to read them here, index bars of the day)."""
    import option_chain_loader as ocl
    inst, src, day, ixd = job
    if inst == "NIFTY":
        d = ocl._read_day(ocl.day_path(day))                               # file order, as load_chain passes it
        marks = PEEK_MARKS
    else:
        d = sxl.load_near(src, day)                                        # traded bars only
        marks = MARKS
    raw = d.sort_values(["timestamp"] + ocl.KEY, kind="stable").reset_index(drop=True)
    fil = ocl._fill_day(d).sort_values(["timestamp"] + ocl.KEY, kind="stable").reset_index(drop=True)
    ixc = ixd["close"]
    t1500 = pd.Timestamp(f"{day.date()} 15:00:00")
    out = dict(inst=inst, day=day, trades=[], skips=[], path=None)
    strikes = np.sort(raw["strike"].unique()) if len(raw) else np.array([], dtype=int)
    ref = float(ixc.loc[t1500]) if t1500 in ixc.index else (float(ixc.iloc[-1]) if len(ixc) else np.nan)
    near = strikes[np.abs(strikes - ref) <= 1000] if np.isfinite(ref) else strikes[:0]
    step = float(pd.Series(np.diff(near)).mode().iloc[0]) if len(near) > 2 else np.nan
    vol = raw.loc[raw["volume"] > 0, "volume"].to_numpy()
    lot = np.nan
    for L in range(5, 101, 5):
        if len(vol) and np.mean(vol % L == 0) >= 0.98:
            lot = L
    w = ixd[(ixd.index >= day + pd.Timedelta("09:15:00")) & (ixd.index <= t1500)]
    calm = float((w["high"].max() - w["low"].min()) / ixc.loc[t1500] * 100) if t1500 in ixc.index and len(w) else np.nan
    out["check"] = dict(expiries=sorted(pd.Timestamp(e) for e in raw["expiry"].unique()), n_bars=len(raw),
                        n_strikes=len(strikes), ref=ref, step=step, lot=lot, calm=calm,
                        minutes=int(raw["timestamp"].nunique()) if len(raw) else 0, index_bars=len(ixd),
                        first_bar=raw["timestamp"].min().strftime("%H:%M") if len(raw) else "",
                        last_bar=raw["timestamp"].max().strftime("%H:%M") if len(raw) else "")
    # ---- trades (the peek's part 1, traded bars only)
    px, ch = _pivot(raw, sorted({t for c in CELLS for t in c})) if len(raw) else (None, raw)
    if px is not None:
        is_exp = day.normalize() == pd.Timestamp(ch["expiry"].iloc[0]).normalize()
        for e, x in CELLS:
            ts = pd.Timestamp(f"{day.date()} {e}:00")
            if ts not in ixc.index or e not in px.columns or x not in px.columns:
                out["skips"].append((f"{e}->{x}", "no index or option bar at a needed minute"))
                continue
            spot = float(ixc.loc[ts])
            got = nearest_pair(px, spot, [e, x])
            if got is None:
                out["skips"].append((f"{e}->{x}", "no strike within 100 points with both legs traded"))
                continue
            s, ce, pe = got
            nl = int(strikes[np.argmin(np.abs(strikes - spot))])
            out["trades"].append(dict(day=day, year=day.year, cell=f"{e}->{x}", entry=e, expiry_day=bool(is_exp),
                                      strike=int(s), spot=spot, nearest=bool(int(s) == nl), ce_in=float(ce[e]),
                                      pe_in=float(pe[e]), ce_out=float(ce[x]), pe_out=float(pe[x]), calm=calm))
    else:
        out["skips"] += [(f"{e}->{x}", "no option bar at any needed minute") for e, x in CELLS]
    # ---- path (the peek's part 2, carried prices)
    px2, ch2 = _pivot(fil, marks) if len(fil) else (None, fil)
    if px2 is not None and t1500 in ixc.index:
        got = nearest_pair(px2, float(ixc.loc[t1500]), marks)
        if got is not None:
            s, ce, pe = got
            is_exp2 = day.normalize() == pd.Timestamp(ch2["expiry"].iloc[0]).normalize()
            out["path"] = dict(day=day, year=day.year, expiry_day=bool(is_exp2), strike=int(s),
                               **{m: float(ce[m] + pe[m]) for m in marks})
    # ---- descriptive (SENSEX only): the straddle at the strike nearest the 13:00 index, every minute 13:00-15:29,
    # carried prices, to see whether the five-minute pattern of the path belongs to the close or to the whole afternoon
    t1300 = pd.Timestamp(f"{day.date()} 13:00:00")
    if inst == "SENSEX" and len(fil) and t1300 in ixc.index:
        aft = [f"{h:02d}:{m:02d}" for h in (13, 14, 15) for m in range(60) if f"{h:02d}:{m:02d}" <= "15:29"]
        px3, ch3 = _pivot(fil, aft)
        if px3 is not None:
            got = nearest_pair(px3, float(ixc.loc[t1300]), aft)
            if got is not None:
                s, ce, pe = got
                out["saw"] = dict(day=day, expiry_day=bool(day.normalize() == pd.Timestamp(ch3["expiry"].iloc[0])),
                                  **{m: float(ce[m] + pe[m]) for m in aft})
    return out


def sawtooth(res: list) -> dict:
    """Descriptive: the median one-minute change of the 13:00 straddle (percent of its value a minute earlier) at the
    five-minute marks against the other minutes, before 15:00 and after it, ordinary days."""
    sw = pd.DataFrame([r["saw"] for r in res if r.get("saw")])
    sw = sw[~sw["expiry_day"]]
    mins = [c for c in sw.columns if len(c) == 5 and c[2] == ":"]
    step = sw[mins].pct_change(axis=1) * 100
    med = step.median()
    mark = [m for m in mins[1:] if int(m[3:]) % 5 == 0]
    other = [m for m in mins[1:] if int(m[3:]) % 5 != 0]
    pre = lambda xs: [m for m in xs if m < "15:00"]
    post = lambda xs: [m for m in xs if m > "15:00"]
    return dict(days=len(sw), pre_mark=float(med[pre(mark)].mean()), pre_other=float(med[pre(other)].mean()),
                post_mark=float(med[post(mark)].mean()), post_other=float(med[post(other)].mean()),
                step_1500=float(med["15:00"]), step_1459=float(med["14:59"]))


def extract(inst: str, src: str | None, days, index: pd.DataFrame, cache: Path | None, workers: int) -> list:
    f = cache / f"row70_extract_{inst}_{src}.pkl" if cache else None
    if f is not None and f.exists():
        with open(f, "rb") as fh:
            return pickle.load(fh)
    days = [pd.Timestamp(d) for d in days]
    lo, hi = min(days), max(days) + pd.Timedelta(days=1)
    ix = index[(index.index >= lo) & (index.index < hi)]
    by_day = {d: g for d, g in ix.groupby(ix.index.normalize())}
    jobs = [(inst, src, d, by_day.get(d, ix.iloc[:0])) for d in days]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(extract_day, jobs, chunksize=8))
    print(f"  {inst}: {len(res)} days extracted in {time.time() - t0:.0f}s", flush=True)
    if f is not None:
        cache.mkdir(parents=True, exist_ok=True)
        with open(f, "wb") as fh:
            pickle.dump(res, fh)
    return res


def frames(res: list):
    tr = pd.DataFrame([t for r in res for t in r["trades"]])
    pa = pd.DataFrame([r["path"] for r in res if r["path"] is not None])
    ck = pd.DataFrame([dict(day=r["day"], **r["check"]) for r in res])
    sk = pd.DataFrame([dict(day=r["day"], cell=c, why=w) for r in res for c, w in r["skips"]])
    return tr, pa, ck, sk


def price(tr: pd.DataFrame, lot: int, cost_fn, half_pct: float | None) -> pd.DataFrame:
    """Charges on each leg (sold to open) and, if half_pct is given, the stated half-spread: half_pct of each leg's
    price on entry and on exit."""
    tr = tr.copy()
    tr["charges"] = [cost_fn(lot * a, lot * b) + cost_fn(lot * c, lot * e)
                     for a, b, c, e in zip(tr["ce_in"], tr["ce_out"], tr["pe_in"], tr["pe_out"])]
    tr["gross"] = lot * ((tr["ce_in"] + tr["pe_in"]) - (tr["ce_out"] + tr["pe_out"]))
    tr["pre"] = tr["gross"] - tr["charges"]                       # after charges, before any spread
    tr["turn"] = lot * (tr["ce_in"] + tr["pe_in"] + tr["ce_out"] + tr["pe_out"])
    tr["spread"] = half_pct * tr["turn"] if half_pct else 0.0
    tr["net"] = tr["pre"] - tr["spread"]
    tr["prem"] = lot * (tr["ce_in"] + tr["pe_in"])
    tr["net_pct"] = tr["net"] / tr["prem"] * 100
    return tr


def path_change(pa: pd.DataFrame, lot: int, marks) -> pd.DataFrame:
    return pa[marks[1:]].sub(pa["15:00"], axis=0) * lot


def tieout(res_nf: list) -> pd.DataFrame:
    tr, pa, _, _ = frames(res_nf)
    tr = price(tr, NIFTY_LOT, option_round_trip, None)
    o = tr[~tr["expiry_day"]]
    c29, c15 = o[o["cell"] == "15:00->15:29"], o[o["cell"] == "15:00->15:15"]
    e29 = tr[(tr["cell"] == "15:00->15:29") & tr["expiry_day"]]
    po = pa[~pa["expiry_day"]]
    d = path_change(po, NIFTY_LOT, PEEK_MARKS)
    got = [len(c29), len(e29), c29["pre"].mean() / 300, c15["pre"].mean() / 300]
    got += [d[m].median() for m in PEEK_MARKS[1:]]
    got += [((po["15:29"] - po["15:28"]) * NIFTY_LOT).median(), (po["15:00"] * NIFTY_LOT).median(),
            ((po["15:29"] / po["15:00"] - 1) * 100).median()]
    fall = (po["15:00"] - po["15:29"]) * NIFTY_LOT
    got += [fall[po["year"] == y].mean() for y in range(2020, 2025)]
    rows = []
    for (lab, target, nd), g in zip(TIEOUT, got):
        mine = round(float(g), nd)
        rows.append({"figure": lab, "the peek (NOTES.md)": f"{target:,.{nd}f}", "this file": f"{mine:,.{nd}f}",
                     "same": "yes" if abs(mine - target) < 10 ** (-nd) / 2 + 1e-9 else "NO"})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------- 5. the results

def cell_table(tr: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for e, x in CELLS:
        for exp in (False, True):
            g = tr[(tr["cell"] == f"{e}->{x}") & (tr["expiry_day"] == exp)]
            n, m, sd, t = stat(g["net"])
            graded = (f"{e}->{x}" == GRADED) and not exp
            rows.append(dict(cell=f"{e}->{x}", expiry_day=exp, days=n, mean=m, sd=sd, t=t,
                             pct=g["net_pct"].mean() if n else np.nan,
                             be_pct=g["pre"].mean() / g["turn"].mean() * 100 if n else np.nan,
                             be_rs=g["pre"].mean() / (4 * LOT) if n else np.nan,
                             spread=g["spread"].mean() if n else np.nan, charges=g["charges"].mean() if n else np.nan,
                             won=int((g["net"] > 0).sum()), graded=graded,
                             gate=("PASS" if (m > 0 and t > GATE_T) else "fail") if graded else "not graded"))
    return pd.DataFrame(rows)


def split_table(g: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    med = g["calm"].median()
    parts = [("all graded days", g), ("calmer half (range to 15:00 at or below the median)", g[g["calm"] <= med]),
             ("wilder half (range to 15:00 above the median)", g[g["calm"] > med])]
    parts += [(str(y), g[g["year"] == y]) for y in sorted(g["year"].unique())]
    rows = []
    for lab, x in parts:
        n, m, sd, t = stat(x["net"])
        rows.append(dict(group=lab, days=n, mean=m, t=t, pct=x["net_pct"].mean(), won=int((x["net"] > 0).sum()),
                         prem=x["prem"].median(), calm=x["calm"].median(), spot=x["spot"].median(),
                         be_pct=x["pre"].mean() / x["turn"].mean() * 100))
    return pd.DataFrame(rows), med


def path_tables(pa: pd.DataFrame, pa_nf: pd.DataFrame) -> dict:
    o, e = pa[~pa["expiry_day"]], pa[pa["expiry_day"]]
    mk = MARKS[1:]

    def med_pct(x, marks=mk):
        return (x[marks].div(x["15:00"], axis=0) - 1).mul(100).median()
    out = dict(o_rs=path_change(o, LOT, MARKS).median(), o_pct=med_pct(o), e_pct=med_pct(e), e_rs=path_change(e, LOT,
               MARKS).median(), n_o=len(o), n_e=len(e), prem_o=(o["15:00"] * LOT).median(),
               prem_e=(e["15:00"] * LOT).median())
    for lab, x in (("o", o), ("e", e)):
        out[f"step_{lab}_rs"] = ((x["15:29"] - x["15:28"]) * LOT).median()
        out[f"step_{lab}_pct"] = ((x["15:29"] - x["15:28"]) / x["15:00"] * 100).median()
    nfo = pa_nf[~pa_nf["expiry_day"]]
    out["nf_pct"] = med_pct(nfo, PEEK_MARKS[1:])
    out["nf_step_pct"] = ((nfo["15:29"] - nfo["15:28"]) / nfo["15:00"] * 100).median()
    segs = [("15:00 to 15:15", "15:00", "15:15"), ("15:15 to 15:28", "15:15", "15:28"),
            ("15:28 to 15:29, the last minute", "15:28", "15:29"), ("15:00 to 15:29, all of it", "15:00", "15:29")]
    seg = {}
    for lab, x in (("o", o), ("e", e), ("nf", nfo)):
        tot = ((x["15:29"] - x["15:00"]) / x["15:00"] * 100).mean()
        seg[lab] = [(name, *stat((x[b] - x[a]) / x["15:00"] * 100)[1:4:2],
                     ((x[b] - x[a]) / x["15:00"] * 100).mean() / tot * 100) for name, a, b in segs]
    out["seg"] = seg
    years = {}
    for y, g in o.groupby("year"):
        years[y] = dict(pct=med_pct(g), n=len(g), step_pct=((g["15:29"] - g["15:28"]) / g["15:00"] * 100).median(),
                        prem=(g["15:00"] * LOT).median())
    out["years"] = years
    return out


def sizing(g: pd.DataFrame, margin_pct: float) -> dict:
    g = g.sort_values("day")
    run = worst_run(g["net"])
    spot = g["spot"].median()
    margin = margin_pct * LOT * spot
    months = ((g["day"].max() - g["day"].min()).days + 1) / (365.25 / 12)
    allin = int(CAPITAL // margin)
    risk = min(allin, int((RISK_LIMIT * CAPITAL) // run)) if run > 0 else allin
    rows = []
    for lab, n in (("risk-managed", risk), ("all-in", allin)):
        rows.append(dict(size=lab, lots=n, margin=n * margin, month=n * g["net"].sum() / months, run=n * run,
                         run_pct=n * run / CAPITAL * 100, worst_day=n * g["net"].min(),
                         worst_day_pct=n * g["net"].min() / CAPITAL * 100))
    return dict(rows=pd.DataFrame(rows), run_lot=run, margin_lot=margin, spot=spot, months=months,
                total_lot=g["net"].sum(), first=g["day"].min(), last=g["day"].max())


def days_used(res: list) -> dict:
    tr, pa, ck, sk = frames(res)
    g = tr[tr["cell"] == GRADED] if len(tr) else tr
    s = sk[sk["cell"] == GRADED] if len(sk) else sk
    nostrike = "no strike within 100 points with both legs traded"
    return dict(days=len(res), ordinary=int((~g["expiry_day"]).sum()), expiry=int(g["expiry_day"].sum()),
                no_bar=int((s["why"] != nostrike).sum()) if len(s) else 0,
                no_strike=int((s["why"] == nostrike).sum()) if len(s) else 0,
                nearest=float(g["nearest"].mean() * 100) if len(g) else np.nan,
                path_o=int((~pa["expiry_day"]).sum()) if len(pa) else 0, path_e=int(pa["expiry_day"].sum()) if len(pa) else 0,
                no_bar_days=sorted(s.loc[s["why"] != nostrike, "day"]) if len(s) else [],
                no_strike_days=sorted(s.loc[s["why"] == nostrike, "day"]) if len(s) else [])


# ------------------------------------------------------------------------------------------------------- 6. report

LONG_PARAS = []


def para(text: str, width=140) -> str:
    lines = textwrap.wrap(" ".join(text.split()), width=width, break_long_words=False, break_on_hyphens=False)
    if len(lines) > 4:
        LONG_PARAS.append(f"{len(lines)} lines: {text[:70]}")
    return "\n".join(lines)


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


def pipe_check(text: str):
    bad, blk = [], []
    for ln in text.splitlines() + [""]:
        if ln.startswith("|"):
            blk.append(ln)
            continue
        if blk:
            n0 = blk[0].count("|")
            bad += [b for b in blk if b.count("|") != n0]
            blk = []
    return bad


def wrap_code(text: str, width=118) -> str:
    return "\n".join(textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False))


def rs(x, nd=0, sign=True):
    if x is None or not np.isfinite(x):
        return "n/a"
    return f"{x:+,.{nd}f}" if sign else f"{x:,.{nd}f}"


def pc(x, nd=2, sign=True):
    return "n/a" if x is None or not np.isfinite(x) else (f"{x:+.{nd}f}%" if sign else f"{x:.{nd}f}%")


def sh(x, nd=1):
    """A share (0-1) as a percent."""
    return "n/a" if x is None or not np.isfinite(x) else f"{x * 100:.{nd}f}%"


def tv(t):
    return "n/a" if t is None or not np.isfinite(t) else f"{t:+.2f}"


def cell_name(cell: str, exp: bool) -> str:
    e, x = cell.split("->")
    return f"straddle {e} to {x}, {'expiry' if exp else 'ordinary'} days"


SRC_NAME = {"codepyx23": "C (codepyx23)", "rissin": "R (rissin, Upstox)"}

SEARCH = [("Dhan file (rahultr1), expiry codes 2 and 3", "NIFTY's second and third weekly expiries on all 387 days, matched "
           "to NSE's NIFTY records; 1,572 stray code-2 rows and 36,272 stray code-3 rows at BANKNIFTY's level (spot 47,988 "
           "to 68,102) or near 12,000; no row with a spot or strike from 70,000 to 90,000", "no", "none"),
          ("Kaggle, 25 searches (sensex options, sensex minute, bse options, bankex, sensex intraday and others)",
           "SENSEX index minute files (sandeepkapri, 2018-03 to 2024-03), daily index files, one BANKNIFTY vendor sample",
           "no", "none"),
          ("GitHub AbhishekKoshta/download-free-data", "Upstox pulls of SENSEX at-the-money strikes on expiry days only",
           "yes, 3 expiry days", "2026-09-17, 09-24, 10-01"),
          ("Hugging Face codepyx23/india-index-options-1m (C)", "one file per SENSEX expiry: 1-minute OHLC, volume, open "
           "interest; a SENSEX index minute file; CC BY-NC 4.0", "yes", "148 expiries, 2023-08-11 to 2026-07-30"),
          ("Hugging Face rissin/nse-options-intraday (R)", "Upstox expired-contract 1-minute candles, one file per year; "
           "no index file; licence \"other\"", "yes", "from October 2024")]


def cost_rows(g: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """The charges on one straddle lot of 20 at the graded days' median prices, item by item."""
    ci, pi, co, po = (g[c].median() for c in ("ce_in", "pe_in", "ce_out", "pe_out"))
    pin, pout = LOT * (ci + pi), LOT * (co + po)
    txn = 0.000325 * (pin + pout)
    stt = 0.0015 * pin
    stamp = 0.00003 * pout
    sebi = 0.000001 * (pin + pout)
    gst = 0.18 * (txn + sebi)
    tot = option_round_trip_bse(LOT * ci, LOT * co) + option_round_trip_bse(LOT * pi, LOT * po)
    assert abs(tot - (txn + stt + stamp + sebi + gst)) < 1e-6
    spread = HALF_PCT * LOT * (ci + pi + co + po)
    nse = option_round_trip(LOT * ci, LOT * co) + option_round_trip(LOT * pi, LOT * po)
    rows = [("BSE exchange charge", "0.0325% of premium, both sides", txn), ("STT", "0.15% of the sell premium", stt),
            ("stamp duty", "0.003% of the buy premium", stamp), ("SEBI fee", "Rs 10 a crore, both sides", sebi),
            ("GST", "18% of exchange charge and SEBI fee", gst),
            ("all charges, costs.option_round_trip_bse", "the sum, as charged in every table", tot),
            ("the stated half-spread", "0.10% of each leg's price, on entry and on exit", spread),
            ("everything charged", "charges plus the half-spread", tot + spread),
            ("beside: the same at NSE's rates (costs.option_round_trip)", "not charged", nse)]
    df = pd.DataFrame([(a, b, f"{c:,.2f}", f"{c / pin * 100:.3f}%") for a, b, c in rows],
                      columns=["item", "rate", "Rs a straddle lot of 20", "% of the straddle's sale value"])
    return df, dict(pin=pin, pout=pout, tot=tot, spread=spread, nse=nse, ci=ci, pi=pi, co=co, po=po)


def build_text(R):
    S, B, C, SP, P, Z, U = R["stageA"], R["stageB"], R["cells"], R["split"], R["path"], R["size"], R["used"]
    src = R["chosen"]
    A = S["A"]
    cell = {(r.cell, r.expiry_day): r for r in C.itertuples()}
    gr = cell[(GRADED, False)]
    passed = gr.gate == "PASS"
    zr = Z["rows"].set_index("size")
    rm = zr.loc["risk-managed"]
    sp = SP.set_index("group")
    win = f"{d8(Z['first'])} to {d8(Z['last'])}"
    seg_o = {n: (m, t, s) for n, m, t, s in P["seg"]["o"]}
    seg_e = {n: (m, t, s) for n, m, t, s in P["seg"]["e"]}
    seg_n = {n: (m, t, s) for n, m, t, s in P["seg"]["nf"]}
    last = "15:28 to 15:29, the last minute"
    c15, c1030, c1300 = cell[("15:00->15:15", False)], cell[("10:30->10:59", False)], cell[("13:00->13:29", False)]
    ex29 = cell[(GRADED, True)]
    yrs = [str(y) for y in sorted(P["years"])]
    by_year = SP[SP["group"].isin(yrs)]

    prose = [
        para("What was tested. Selling SENSEX's at-the-money straddle (its call plus its put at the strike nearest the "
             "index) at the 15:00 close and buying it back at the 15:29 close, on every ordinary trading day (not a "
             f"weekly expiry day) from {d8(Z['first'])} to {d8(Z['last'])}, the 21 months of the one source that passed its "
             "checks. NIFTY's and BANKNIFTY's straddles fall into the close this way (rows 60 and 64); SENSEX, on BSE, still "
             "has weekly options."),
        "",
        para(f"What happened. On {gr.days} ordinary days the sale made Rs {gr.mean:+,.0f} a lot of 20 a day after "
             f"The discount broker's charges at BSE's rate and a stated half-spread (half the gap between the best buying and "
             f"selling quotes, paid on every order) of 0.10% of each leg's price: {gr.pct:+.2f}% of the straddle. Its "
             f"t-stat, the luck-wobble (how many times bigger the result is than chance alone moves it), is {gr.t:+.2f}."),
        "",
        para(R["meaning"]),
    ]

    sec = []
    # ---- the search
    t0 = pd.DataFrame(SEARCH, columns=["place searched", "what it holds", "SENSEX weekly options, one-minute?",
                                       "coverage"])
    sec += ["## Step 1: finding a SENSEX one-minute option source", "",
            block("One row is one place searched, in the registered order, with what it holds for SENSEX weekly options.",
                  [("place searched", "the file, dataset or repository"), ("what it holds", "what its bytes or listing show"),
                   ("SENSEX weekly options, one-minute?", "yes or no"), ("coverage", "the dates it would give")], t0,
                  "the Dhan file holds no SENSEX, and Kaggle has none, but two free Hugging Face datasets hold SENSEX "
                  "weekly options at one minute, so the row can be run.",
                  "both Hugging Face datasets were found by a web search, not by Kaggle's: they were made public in "
                  "September 2026."),
            "",
            para("Sources: Web - huggingface.co/datasets/codepyx23/india-index-options-1m; Web - "
                 "huggingface.co/datasets/rissin/nse-options-intraday; Web - github.com/AbhishekKoshta/download-free-data; "
                 "Web - kaggle.com public dataset listing. Validate before quoting."),
            ""]

    # ---- stage A and B
    sp_ = S["spot"]
    cov = {s_: A[s_]["coverage"] for s_ in A}
    rows = []

    def two(fn):
        return [fn("codepyx23"), fn("rissin")]
    rows.append(("days whose contract is BSE's nearest expiry", *two(lambda s_: f"{cov[s_]['days']:,} "
                 f"({d8(cov[s_]['first'])} to {d8(cov[s_]['last'])})"), "reported"))
    rows.append(("ordinary days with an at-the-money pair traded at 14:59", *two(lambda s_: f"{cov[s_]['pair_ordinary']:,} "
                 f"of {cov[s_]['ordinary']:,}"), "the more wins, of those that qualify"))
    rows.append(("day open equal to BSE's, to the paisa", *two(lambda s_: f"{sh(A[s_]['opens']['equal'])} of "
                 f"{A[s_]['opens']['compared']:,} contract-days"), "at least 90%"))
    rows.append(("day open within 1% of BSE's", *two(lambda s_: sh(A[s_]["opens"]["within1"])), "reported"))
    rows.append(("the index file within 1 point of the independent minute file, same stamp",
                 f"{sh(sp_['lags'][0]['within1'])} of {sp_['lags'][0]['minutes']:,} minutes on {sp_['shared_days']} days",
                 "uses C's index file", "at least 90%"))
    rows.append(("the same, one minute earlier / later", f"{sh(sp_['lags'][-1]['within1'])} / "
                 f"{sh(sp_['lags'][1]['within1'])}", "uses C's index file", "below the same stamp"))
    rows.append(("09:15 index open within 10 points of Yahoo's daily open", f"{sh(sp_['yahoo_within10'])} of "
                 f"{sp_['yahoo_days']} days (median gap {sp_['yahoo_median']:.1f} points)", "uses C's index file", "reported"))
    rows.append(("first bar of the day stamped 09:15", *two(lambda s_: f"{A[s_]['stamps']['first_0915']:,} of "
                 f"{A[s_]['stamps']['days']:,} days"), "every day"))
    rows.append(("option-implied index closest to the index file at the same stamp", *two(
        lambda s_: f"{A[s_]['stamps']['parity_best0']:,} of {A[s_]['stamps']['parity_days']:,} days; median gap "
                   f"{A[s_]['stamps']['parity'][0]:.1f} points (a minute off: {A[s_]['stamps']['parity'][-1]:.1f}, "
                   f"{A[s_]['stamps']['parity'][1]:.1f})"), "same stamp closest"))
    rows.append(("zero-volume bars (before 15:00)", *two(lambda s_: f"{sh(A[s_]['zero']['zero_share'], 2)} of bars"),
                 "reported"))
    rows.append(("NIFTY bars equal to the project's NIFTY files, to the paisa", *two(
        lambda s_: (f"{sh(S['prov'][s_]['equal'])} of {S['prov'][s_]['minutes']:,} minutes on {S['prov'][s_]['days']} "
                    f"days" if S["prov"][s_].get("days") else "none shared")), "reported"))
    rows.append(("QUALIFIES (open and index bars)", *two(lambda s_: "yes" if S["qual"][s_]["qualifies"] else "no"),
                 "both bars"))
    rows.append(("CHOSEN", *two(lambda s_: "yes" if s_ == src else "no"), "the rule"))
    rows.append(("stage B: day high equal to BSE's, to the paisa", *two(
        lambda s_: f"{sh(B['high']['equal'])} of {B['high']['n']:,}" if s_ == src else "not run (not chosen)"),
        "at least 90%"))
    rows.append(("stage B: day low equal to BSE's, to the paisa", *two(
        lambda s_: f"{sh(B['low']['equal'])} of {B['low']['n']:,}" if s_ == src else "not run (not chosen)"),
        "at least 90%"))
    rows.append(("stage B: last bar's close equal to BSE's last trade (2024 on) / within 1%", *two(
        lambda s_: f"{sh(B['last_new']['equal'])} / {sh(B['last_new']['within1'])} of {B['last_new']['n']:,}"
        if s_ == src else "not run (not chosen)"), "reported"))
    rows.append(("stage B: last bar's close equal to BSE's close / within 1%", *two(
        lambda s_: (f"{sh(B['close_new']['equal'])} / {sh(B['close_new']['within1'])} of {B['close_new']['n']:,}"
                    + (f"; 2023: {sh(B['close_old']['equal'])} / {sh(B['close_old']['within1'])}"
                       if B["close_old"]["n"] else "")) if s_ == src else "not run (not chosen)"), "reported"))
    rows.append(("stage B: VALIDATED", *two(lambda s_: ("yes" if B["validated"] else "NO") if s_ == src else "n/a"),
                 "high and low"))
    t1 = pd.DataFrame(rows, columns=["check", SRC_NAME["codepyx23"], SRC_NAME["rissin"], "bar"])
    sec += ["## Steps 1 and 2: choosing and validating the source against BSE's own records", "",
            para(f"BSE's daily records: {S['cal']['date'].nunique()} trading days, {d8(S['cal']['date'].min())} to "
                 f"{d8(S['cal']['date'].max())}, read from bseindia.com's equity-derivatives bhavcopy (the day's official "
                 "file of every contract's open, high, low and close) at one request every 1.2 seconds. Stage A ran first "
                 "and read no bar stamped 15:00 or later; stage B ran on the chosen source only."),
            "",
            block("One row is one check of the registered rules, run on each candidate before any trade was computed.",
                  [("check", "the question asked of the source"),
                   (SRC_NAME["codepyx23"], "the result for candidate C, Hugging Face codepyx23/india-index-options-1m"),
                   (SRC_NAME["rissin"], "the result for candidate R, Hugging Face rissin/nse-options-intraday"),
                   ("bar", "the mark it had to reach, or reported if it only describes")], t1,
                  f"{SRC_NAME[src]} is chosen and validated: its day open, high and low equal BSE's own records on "
                  f"{sh(A[src]['opens']['equal'])}, {sh(B['high']['equal'])} and {sh(B['low']['equal'])} of contract-days, "
                  "and its bars are stamped the way every other file here is.",
                  R["noticing_checks"]),
            ""]

    # ---- costs
    t2, ci = R["cost_table"]
    sec += ["## Step 3: the cost", "",
            para("BSE charges SENSEX options Rs 3,250 a crore of premium turnover, 0.0325% (BSE notice 20240927-37 of 27 "
                 "September 2024, effective 1 October 2024); the discount broker's charge page, read 2026-10-02, shows \"BSE: "
                 "0.0325% (on premium)\" beside NSE's 0.03553%. costs.option_round_trip_bse is new; nothing else in "
                 "costs.py changed."),
            "",
            para("Sources: Web - the broker's published charges page; Web - zerodha.com/charges; Web - "
                 "nsearchives.nseindia.com/corporate/BSE_27092024184037_NSEintimation.pdf (BSE's notice as filed). "
                 "Validate before quoting."),
            "",
            block("One row is one item of what a SENSEX straddle round trip costs: one lot of 20 units of the call and of "
                  "the put, sold at 15:00 and bought back at 15:29, at the graded days' median prices.",
                  [("item", "the charge"), ("rate", "how it is set"),
                   ("Rs a straddle lot of 20", "rupees on one straddle round trip at the median prices"),
                   ("% of the straddle's sale value", "the same as a percent of the straddle's 15:00 sale value")], t2,
                  f"charges take {ci['tot'] / ci['pin'] * 100:.3f}% of the straddle and the stated half-spread "
                  f"{ci['spread'] / ci['pin'] * 100:.3f}%, Rs {ci['tot'] + ci['spread']:,.0f} a round trip in all on a "
                  f"Rs {ci['pin']:,.0f} straddle.",
                  f"BSE's lower exchange charge saves only Rs {ci['nse'] - ci['tot']:,.2f} a straddle against NSE's rates; "
                  f"the stated spread, which no SENSEX quote here measures, is {ci['spread'] / (ci['tot'] + ci['spread']) * 100:.0f}% "
                  "of everything charged."),
            ""]

    # ---- tie-out and days used
    T = R["tie"]
    UN = R["used_nf"]
    sec += ["## The NIFTY tie-out and the days used", "",
            para(f"Before any SENSEX trade was computed, this file's extraction and arithmetic were run on the NIFTY "
                 f"chains of the discovery peek (60_peek_close_dip.py, 2020-01 to 2024-10). They reproduced "
                 f"{int((T['same'] == 'yes').sum())} of the peek's {len(T)} printed figures exactly (day counts, "
                 "break-even half-spreads, path medians, yearly falls), so the SENSEX numbers below come from the code "
                 "that found NIFTY's dip."),
            "",
            para(f"SENSEX days: {U['days']} trading days in the chosen source, giving {U['ordinary']} ordinary and "
                 f"{U['expiry']} expiry days traded at 15:00 and 15:29; {U['no_strike']} dropped for want of a strike "
                 f"within 100 points with both legs traded; the strike was the listed one nearest the index on "
                 f"{U['nearest']:.1f}% of trades."),
            "",
            para(R["dropped_text"]),
            ""]

    # ---- the grade
    def crow(c, exp):
        r = cell[(c, exp)]
        lab = cell_name(c, exp) + (" (THE GRADED CELL)" if r.graded else "")
        be = (f"{r.be_pct:.2f}%" if r.be_pct > 0 else "none: loses with no spread")
        ber = (f"{r.be_rs:.2f}" if r.be_rs > 0 else "none")
        return (lab, r.days, rs(r.mean), pc(r.pct), tv(r.t), f"{r.won} of {r.days}", be, ber, r.gate)
    order = [(GRADED, False), (GRADED, True), ("15:00->15:15", False), ("15:00->15:15", True),
             ("10:30->10:59", False), ("10:30->10:59", True), ("13:00->13:29", False), ("13:00->13:29", True)]
    t5 = pd.DataFrame([crow(c, e) for c, e in order],
                      columns=["trade", "days", "Rs a lot of 20 a day after cost", "% of the straddle after cost",
                               "luck-wobbles", "days that made money", "break-even half-spread, % of each leg's price",
                               "break-even half-spread, Rs a unit", "gate"])
    sec += ["## Step 4: the grade, and the same sale at other times", "",
            para(R["lot_text"]),
            "",
            para(R["lot_text2"]),
            "",
            block("One row is one trade, a lot of 20 units of the call and of the put, after the discount broker's charges at BSE's "
                  "rate and the stated half-spread of 0.10% of each leg's price on every leg each way; only the first row "
                  "is graded.",
                  [("trade", "which sale, entry and exit closes, and which days"), ("days", "days traded"),
                   ("Rs a lot of 20 a day after cost", "average profit a day after charges and the half-spread, rupees a "
                    "lot of 20"),
                   ("% of the straddle after cost", "the same as a percent of the straddle's sale value, averaged over "
                    "days"),
                   ("luck-wobbles", "its t-stat; the gate needs above 2 on the graded row"),
                   ("days that made money", "days with a profit after cost"),
                   ("break-even half-spread, % of each leg's price", "the break-even spread: the one half-spread, as a "
                    "share of each leg's price and paid on every leg in and out, at which the average profit would be "
                    "zero; the charged figure is 0.10%"),
                   ("break-even half-spread, Rs a unit", "the same as one flat rupee figure a unit, as rows 60-64 gave it"),
                   ("gate", "PASS or fail on the registered gate; the other rows are not graded")], t5,
                  (f"the 15:00-to-15:29 sale on ordinary days clears the gate: Rs {gr.mean:+,.0f} a lot a day after cost "
                   f"({gr.t:+.2f} luck-wobbles), and it would still break even at a half-spread of {gr.be_pct:.2f}% of each "
                   "leg's price, against the 0.10% charged." if passed else
                   f"the 15:00-to-15:29 sale on ordinary days misses the gate: Rs {gr.mean:+,.0f} a lot a day after cost "
                   f"({gr.t:+.2f} luck-wobbles)."),
                  R["noticing_cells"]),
            ""]

    # ---- halves and years
    t6 = pd.DataFrame([(r.group, r.days, rs(r.mean), pc(r.pct), tv(r.t), f"{r.won} of {r.days}", f"{r.prem:,.0f}",
                        f"{r.calm:.2f}%", f"{r.spot:,.0f}") for r in SP.itertuples()],
                      columns=["group of days", "days", "Rs a lot of 20 a day after cost", "% of the straddle after cost",
                               "luck-wobbles", "days that made money", "straddle at 15:00, Rs a lot",
                               "index range to 15:00", "index at 15:00"])
    yb = by_year.sort_values("t")
    sec += ["## Is it luck? The calmer half of days, and each year", "",
            block("One row is one group of the graded days (ordinary days, sold at 15:00, bought back at 15:29), after "
                  "cost; the calmer half is the days whose index range up to 15:00 was at or below the middle day's.",
                  [("group of days", "which days"), ("days", "how many days"),
                   ("Rs a lot of 20 a day after cost", "average profit a day, rupees a lot of 20"),
                   ("% of the straddle after cost", "the same as a percent of the straddle's sale value"),
                   ("luck-wobbles", "its t-stat"), ("days that made money", "days with a profit after cost"),
                   ("straddle at 15:00, Rs a lot", "median sale value of the straddle, rupees a lot of 20"),
                   ("index range to 15:00", "median of the day's high minus low from 09:15 to 15:00, as a percent of the "
                    "15:00 index, known at the moment of sale"),
                   ("index at 15:00", "median SENSEX level at 15:00, points")], t6,
                  R["says_years"], R["noticing_years"]),
            ""]

    # ---- the path, minute by minute
    rows = [(m, rs(P["o_rs"][m]), pc(P["o_pct"][m]), rs(P["e_rs"][m]), pc(P["e_pct"][m])) for m in MARKS[1:]]
    rows.append(("step 15:28 to 15:29 (the last minute)", rs(P["step_o_rs"]), pc(P["step_o_pct"]), rs(P["step_e_rs"]),
                 pc(P["step_e_pct"])))
    rows.append(("straddle at 15:00, Rs a lot of 20 (median)", f"{P['prem_o']:,.0f}", "", f"{P['prem_e']:,.0f}", ""))
    rows.append(("days with a price at every minute", P["n_o"], P["n_o"], P["n_e"], P["n_e"]))
    t7 = pd.DataFrame(rows, columns=["minute", "ordinary days, Rs a lot of 20", "ordinary days, %",
                                     "expiry days, Rs a lot of 20", "expiry days, %"])
    segs = ["15:00 to 15:15", "15:15 to 15:28", last, "15:00 to 15:29, all of it"]
    t8 = pd.DataFrame([(s_, pc(seg_o[s_][0]), tv(seg_o[s_][1]), f"{seg_o[s_][2]:.0f}%", pc(seg_e[s_][0]),
                        f"{seg_e[s_][2]:.0f}%", pc(seg_n[s_][0]), f"{seg_n[s_][2]:.0f}%") for s_ in segs],
                      columns=["stretch", "SENSEX ordinary days: average change", "SENSEX ordinary days: luck-wobbles",
                               "SENSEX ordinary days: share of the fall", "SENSEX expiry days: average change",
                               "SENSEX expiry days: share of the fall", "NIFTY ordinary days 2020-24: average change",
                               "NIFTY ordinary days 2020-24: share of the fall"])
    rows = [(m, *[pc(P["years"][int(y)]["pct"][m]) for y in yrs]) for m in PEEK_MARKS[1:]]
    rows.append(("step 15:28 to 15:29 (the last minute)", *[pc(P["years"][int(y)]["step_pct"]) for y in yrs]))
    rows.append(("straddle at 15:00, Rs a lot of 20", *[f"{P['years'][int(y)]['prem']:,.0f}" for y in yrs]))
    rows.append(("days", *[P["years"][int(y)]["n"] for y in yrs]))
    t9 = pd.DataFrame(rows, columns=["minute"] + yrs)
    falls_y = [P["years"][int(y)]["pct"]["15:29"] for y in yrs]
    steps_y = [P["years"][int(y)]["step_pct"] for y in yrs]
    sec += ["## The minute path of the 15:00 straddle (descriptive, a price path, not a trade)", "",
            block("One row is one minute after 15:00 (or the step between the last two minutes); the strike is fixed at "
                  "15:00, and each figure is the middle day's change in the straddle's value since 15:00.",
                  [("minute", "the minute whose close is compared with the 15:00 close"),
                   ("ordinary days, Rs a lot of 20", "median (the middle day's value) change since 15:00, rupees a lot of "
                    "20; a price path, so no cost"),
                   ("ordinary days, %", "the same as a percent of the 15:00 value"),
                   ("expiry days, Rs a lot of 20", "the same on expiry days, rupees a lot of 20"),
                   ("expiry days, %", "the same on expiry days, percent")], t7,
                  R["says_path"], R["noticing_path"]),
            "",
            block("One row is one stretch of the half-hour after 15:00; the change is the straddle's, as a percent of its "
                  "15:00 value, averaged over days, so the first three stretches add up to the last row.",
                  [("stretch", "from which minute's close to which"),
                   ("SENSEX ordinary days: average change", "average change over the stretch, percent of the 15:00 "
                    "straddle"),
                   ("SENSEX ordinary days: luck-wobbles", "that average's t-stat"),
                   ("SENSEX ordinary days: share of the fall", "that stretch's part of the whole 15:00-to-15:29 change"),
                   ("SENSEX expiry days: average change", "the same on expiry days"),
                   ("SENSEX expiry days: share of the fall", "its share"),
                   ("NIFTY ordinary days 2020-24: average change", "NIFTY's straddle in the tie-out run, the same code"),
                   ("NIFTY ordinary days 2020-24: share of the fall", "its share")], t8,
                  f"on SENSEX's ordinary days the last minute alone carries {seg_o[last][2]:.0f}% of the average fall "
                  f"({seg_o[last][1]:+.2f} luck-wobbles); NIFTY's last minute carries {seg_n[last][2]:.0f}%.",
                  R["noticing_seg"]),
            "",
            block("One row is one minute after 15:00 on SENSEX's ordinary days; each column is one year.",
                  [("minute", "the minute whose close is compared with the 15:00 close, or the last-minute step"),
                   *[(y, f"{y}'s median change from 15:00, percent of the straddle; then its median 15:00 straddle, "
                     "rupees a lot of 20, and its days") for y in yrs]], t9,
                  (f"in every year the median straddle ends the half-hour {-max(falls_y):.2f}% to {-min(falls_y):.2f}% "
                   f"below its 15:00 value, and every year's last minute takes {-max(steps_y):.2f}% to {-min(steps_y):.2f}% "
                   "off it." if max(falls_y) < 0 and max(steps_y) < 0 else
                   "not every year's median straddle falls by 15:29, or not every year's last minute: see the columns."),
                  None),
            ""]

    # ---- sizing
    t10 = pd.DataFrame([(f"straddle 15:00 to 15:29, ordinary days, {k}", int(r["lots"]), f"{r['margin']:,.0f}",
                         rs(r["month"]), f"{-r['run']:,.0f}", f"{r['run_pct']:.1f}%", f"{r['worst_day']:,.0f}")
                        for k, r in zr.iterrows()],
                       columns=["trade and size", "lots of 20", "margin needed, Rs", "profit per month, Rs",
                                "worst losing run, Rs", "worst losing run, % of capital", "worst single day, Rs"])
    sec += ["## What this would have been worth on the test capital", "",
            block("One row is the graded trade at one position size on the test capital, in lots of 20 units. Risk-managed is the "
                  "most lots whose worst losing run stays at or under 20% of capital; all-in is the most the margin allows.",
                  [("trade and size", "which trade, at which of the two sizes"), ("lots of 20", "how many lots"),
                   ("margin needed, Rs", f"the deposit blocked for that many lots, at {R['margin_pct'] * 100:.0f}% of the "
                    "contract value"),
                   ("profit per month, Rs", f"total profit after cost over {win}, divided by its {Z['months']:.1f} months"),
                   ("worst losing run, Rs", f"the drawdown: the largest fall from a high point of the running total to a "
                    f"later low, {win} in date order"),
                   ("worst losing run, % of capital", "the same as a share of the test capital"),
                   ("worst single day, Rs", "the largest one-day loss at that size")], t10,
                  f"at {int(rm['lots'])} lots the sale would have made about Rs {rm['month']:,.0f} a month, with a worst "
                  f"losing run of Rs {rm['run']:,.0f} ({rm['run_pct']:.0f}% of capital)." if passed else
                  "the trade fails its gate; the sizes are shown only to complete the record.",
                  "the margin binds first, so the two sizes are the same number of lots." if
                  zr.loc["risk-managed", "lots"] == zr.loc["all-in", "lots"] else None),
            "",
            para(R["margin_text"]),
            ""]

    # ---- verdict
    sec += ["## Verdict", "",
            para(f"Row 70 asked whether selling SENSEX's at-the-money straddle at the 15:00 close and buying it back at the "
                 f"15:29 close made money on ordinary days after cost by more than 2 luck-wobbles. It made Rs "
                 f"{gr.mean:+,.0f} a lot of 20 a day over {gr.days} days, {gr.t:+.2f} luck-wobbles, so it "
                 f"{'passes' if passed else 'fails'}."),
            "",
            para(R["verdict_two"]),
            "",
            "## The three things to take away", "",
            para(R["take1"]), "", para(R["take2"]), "", para(R["take3"])]
    return prose, sec


def lot_runs(ck: pd.DataFrame, cal: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The lot in force, read two ways: from the source's traded minute volumes (if they are in units) and from BSE's
    daily record (its lot column, 2024 on). Runs of the same value, in date order."""
    def runs(df, col):
        x = df[["day", col]].dropna().sort_values("day")
        x["run"] = (x[col] != x[col].shift()).cumsum()
        return x.groupby("run").agg(lot=(col, "first"), first=("day", "min"), last=("day", "max"), days=("day", "size"))
    a = runs(ck.rename(columns={"lot": "lot_v"}), "lot_v")
    b = runs(cal.rename(columns={"date": "day", "lot": "lot_b"}), "lot_b")
    return a, b


def compose(R) -> None:
    """The result-dependent sentences of the report, written from the figures."""
    S, B, C, SP, P, Z, U, W = (R["stageA"], R["stageB"], R["cells"], R["split"], R["path"], R["size"], R["used"],
                               R["saw"])
    src = R["chosen"]
    A = S["A"]
    cell = {(r.cell, r.expiry_day): r for r in C.itertuples()}
    gr = cell[(GRADED, False)]
    passed = gr.gate == "PASS"
    c15, c1030, c1300 = cell[("15:00->15:15", False)], cell[("10:30->10:59", False)], cell[("13:00->13:29", False)]
    ex29 = cell[(GRADED, True)]
    seg_o = {n: (m, t, s) for n, m, t, s in P["seg"]["o"]}
    seg_e = {n: (m, t, s) for n, m, t, s in P["seg"]["e"]}
    seg_n = {n: (m, t, s) for n, m, t, s in P["seg"]["nf"]}
    last = "15:28 to 15:29, the last minute"
    other = [s for s in A if s != src][0]
    sp = SP.set_index("group")
    calm_lab = "calmer half (range to 15:00 at or below the median)"
    wild_lab = "wilder half (range to 15:00 above the median)"
    yrs = SP[SP["group"].str.fullmatch(r"\d{4}")]
    n_needed = 2 * gr.sd / np.sqrt(gr.days)
    R["meaning"] = (
        f"What it means. Row 70 PASSES its gate of 2: the owner has a second market for the closing dip, on NIFTY's "
        f"days, with the last minute still unseen in quotes." if passed else
        f"What it means. Row 70 FAILS its gate of 2. SENSEX's straddle does fall into the close, a median (the middle "
        f"day's) {-P['o_pct']['15:29']:.2f}% by 15:29 with {seg_o[last][2]:.0f}% of the average fall in the last minute, but "
        f"after cost that leaves too little: Rs {gr.mean:+,.0f} a lot a day, where Rs {n_needed:+,.0f} was needed to "
        "clear 2 luck-wobbles. So SENSEX is not yet a proven second market for the trade.")
    bm = A["codepyx23"]["opens"]["by_month"]
    early = {k: v for k, v in bm.items() if "2023-10" <= k <= "2024-12"}
    late = {k: v for k, v in bm.items() if k >= "2025-01"}
    share = lambda d: sum(a * n for a, n in d.values()) / sum(n for _, n in d.values())
    R["noticing_checks"] = (
        f"{SRC_NAME['codepyx23']} {'qualifies' if S['qual']['codepyx23']['qualifies'] else 'fails the open bar'}: its "
        f"open equals BSE's on {sh(share(early))} of contract-days from October 2023 to December 2024 (no month below "
        f"{sh(min(a for a, _ in early.values()))}) but on {sh(share(late))} from January 2025 (months "
        f"{sh(min(a for a, _ in late.values()))} to {sh(max(a for a, _ in late.values()))}), so its longer calendar could "
        "not be used.")
    va, vb = lot_runs(R["ck"], S["cal"])
    w0, w1 = A[src]["coverage"]["first"], A[src]["coverage"]["last"]
    vb = vb[(vb["last"] >= w0) & (vb["first"] <= w1)].copy()
    vb["first"] = vb["first"].clip(lower=w0)
    vb["last"] = vb["last"].clip(upper=w1)
    R["lot_text"] = (
        "Why a lot of 20: it is SENSEX's lot from the first weekly expiry after 3 January 2025 to today (10 units "
        "before), the lot the owner would trade. BSE's daily records give "
        + "; ".join(f"{int(r.lot)} units {d8(r.first)} to {d8(r.last)}" for r in vb.itertuples())
        + ". Charges and the spread scale with units, so a 10-unit day earns exactly half of every rupee figure.")
    R["lot_text2"] = ("Source: Web - zerodha.com/z-connect/updates/revision-in-lot-size-for-bse-index-fo-contracts; Web - "
                      "sahi.com/blogs/nifty-lot-size-2026-bank-nifty-sensex (\"remains 20 in 2026\"). Validate before "
                      "quoting.")
    R["noticing_cells"] = (
        f"only the hold to 15:29 gains on ordinary days: bought back at 15:15 the sale makes Rs {c15.mean:+,.0f} "
        f"({c15.t:+.2f} luck-wobbles), and the same 29 minutes from 10:30 or 13:00 make Rs {c1030.mean:+,.0f} and Rs "
        f"{c1300.mean:+,.0f}; on expiry days, not graded, the 15:00-to-15:29 sale makes Rs {ex29.mean:+,.0f} "
        f"({ex29.t:+.2f}).")
    ty = yrs.sort_values("t")
    R["says_years"] = (
        (f"the sale gains after cost in every year, but by more than 2 luck-wobbles in none (the best is "
         f"{ty.iloc[-1]['group']}, {ty.iloc[-1]['t']:+.2f}); all of the gain comes from the wilder half of days."
         if (yrs["mean"] > 0).all() and (yrs["t"] < 2).all() and sp.loc[calm_lab, "mean"] <= 0 else
         f"the sale gains after cost in every year; the weakest is {ty.iloc[0]['group']} ({ty.iloc[0]['t']:+.2f}), the "
         f"strongest {ty.iloc[-1]['group']} ({ty.iloc[-1]['t']:+.2f})." if (yrs["mean"] > 0).all() else
         f"the sale does not gain in every year: {', '.join(yrs.loc[yrs['mean'] <= 0, 'group'])} lose after cost."))
    R["noticing_years"] = (
        f"the wilder half makes Rs {sp.loc[wild_lab, 'mean']:+,.0f} ({sp.loc[wild_lab, 't']:+.2f}) and the calmer half "
        f"Rs {sp.loc[calm_lab, 'mean']:+,.0f} ({sp.loc[calm_lab, 't']:+.2f}). That split was looked at after the grade, "
        f"so it would need its own registered test before anyone traded on it; {yrs.iloc[0]['group']} and "
        f"{yrs.iloc[-1]['group']} are part-years.")
    R["says_path"] = (f"on ordinary days the median straddle is {P['o_pct']['15:29']:+.2f}% from its 15:00 value by 15:29 "
                      f"(NIFTY in 2020-24: {P['nf_pct']['15:29']:+.2f}%), and the last minute's median step is "
                      f"{P['step_o_pct']:+.2f}%.")
    R["noticing_path"] = (
        f"the path is saw-toothed: after 15:00 the straddle's median one-minute change is {W['post_mark']:+.2f}% into "
        f"each five-minute mark (15:05, 15:10 and so on) and {W['post_other']:+.2f}% in the other minutes; before 15:00 "
        f"it is {W['pre_mark']:+.3f}% against {W['pre_other']:+.3f}% ({W['days']} ordinary days, 13:00 strike); whether "
        f"the rhythm is the market's or the feed's bar-building is not tested here. A 15:15 buy-back lands on a bump, "
        f"while the 15:00 close sits a median {abs(W['step_1500']):.2f}% "
        f"{'below' if W['step_1500'] < 0 else 'above'} 14:59's.")
    q_s, q_n = seg_o["15:00 to 15:15"][0], seg_n["15:00 to 15:15"][0]
    R["noticing_seg"] = (f"SENSEX's straddle {'rises' if q_s > 0 else 'falls'} {abs(q_s):.2f}% on average in the first "
                         f"quarter-hour, where NIFTY's {'rose' if q_n > 0 else 'fell'} {abs(q_n):.2f}%; on expiry days it "
                         f"falls {abs(seg_e['15:00 to 15:29, all of it'][0]):.2f}% on average, nearly all before 15:28.")
    special = [d for d in U["no_bar_days"] if R["ck"].set_index("day").loc[d, "first_bar"] >= "13:00"]
    ixgap = [d for d in U["no_bar_days"] if d not in special]
    R["dropped_text"] = (
        f"{U['no_bar']} days are dropped: {len(special)} Diwali (Muhurat) sessions held after 13:00 "
        f"({', '.join(d8(x) for x in special)}) and {len(ixgap)} days on which the index file has no 15:00 or 15:29 bar "
        f"({', '.join(d8(x) for x in ixgap[:3])}, and {d8(ixgap[3])} to {d8(ixgap[-1])} after the file ends)."
        if len(ixgap) > 3 else f"{U['no_bar']} days are dropped for a missing bar at a needed minute.")
    w = R["sd"]
    w = w[(w["date"] >= A[src]["coverage"]["first"]) & (w["date"] <= A[src]["coverage"]["last"]) & ~w["used"]]
    if len(w):
        parts = []
        for (bn, rn), gg in w.groupby(["nearest", "src_nearest"], dropna=False):
            dd = sorted(gg["date"])
            when = d8(dd[0]) if len(dd) == 1 else f"{len(dd)} days, {d8(dd[0])} to {d8(dd[-1])}"
            parts.append(f"{when} (BSE's nearest contract {d8(bn)}, R's {d8(rn) if pd.notna(rn) else 'none'})")
        R["dropped_text"] += (f" Before that, {len(w)} of BSE's days in R's window were not used because R's nearest "
                              "contract differs: " + "; ".join(parts) + ".")
    R["margin_text"] = (
        f"The margin is an assumption: {R['margin_pct'] * 100:.0f}% of the contract value (20 units x the median 15:00 "
        f"index, {Z['spot']:,.0f}, so Rs {Z['margin_lot']:,.0f} a lot), NIFTY's ratio for a short at-the-money straddle "
        "on 18 September 2026 (row 50's report, Source: Web - marketcalls.in, validate before quoting). No page read gave "
        "SENSEX's own short-straddle margin (broker calculators need a form or a login; BSE's clearing house serves its "
        "risk files only through a form), so it is borrowed, and a broker can block more.")
    R["verdict_two"] = (
        ("Does SENSEX give the owner a second market for the closing dip? On this record, yes: a third option market "
         "falls into the close by enough to pay a seller after cost. It is the same days as NIFTY's, the spread is "
         "stated, not measured, and no quote shows the last minute." if passed else
         f"Does SENSEX give the owner a second market for the closing dip? Not yet. The dip is there, smaller than "
         f"NIFTY's, and its gain of Rs {gr.mean:+,.0f} a lot a day after cost is {gr.t:.2f} luck-wobbles from zero, short "
         f"of 2 on {gr.days} days. It breaks even at a half-spread of {gr.be_pct:.2f}% of price, so it gains at the stated "
         "0.10%, but not by enough to rule out luck; a measured SENSEX spread, which the project does not have, could "
         "move the grade either way."))
    R["take1"] = (f"1. SENSEX's straddle {'falls into the close too' if passed else 'falls into the close, but not by enough'}. "
                  f"Sold at 15:00 and bought back at 15:29 on ordinary days it made Rs {gr.mean:+,.0f} a lot of 20 a day "
                  f"after cost ({gr.t:+.2f} luck-wobbles, {gr.pct:+.2f}% of the straddle) over {gr.days} days, "
                  f"{d8(Z['first'])} to {d8(Z['last'])}, {'a pass' if passed else 'short of the gate of 2'}.")
    R["take2"] = (f"2. The shape is NIFTY's, smaller: the median straddle is {P['o_pct']['15:29']:+.2f}% by 15:29 (NIFTY "
                  f"{P['nf_pct']['15:29']:+.2f}% in 2020-24), the last minute carries {seg_o[last][2]:.0f}% of the average "
                  f"fall, and bought back at 15:15 the sale loses (Rs {c15.mean:+,.0f} a lot).")
    R["take3"] = ("3. The limits: the only validated source covers 21 months (R, from October 2024), SENSEX trades on "
                  "NIFTY's days, and the half-spread is a stated 0.10% of price. A measured SENSEX bid-ask, or more months, "
                  "could turn this either way; a one-lot SENSEX trial is not justified by this record.")


def report(R) -> str:
    C, Z = R["cells"], R["size"]
    gr = C[C["graded"]].iloc[0]
    passed = gr["gate"] == "PASS"
    zr = Z["rows"].set_index("size")
    L = [f"Does SENSEX's at-the-money straddle also fall into the close enough to pay a seller after cost? "
         f"{'YES' if passed else 'NO'}.", ""]
    if passed:
        rm = zr.loc["risk-managed"]
        L.append(f"On the test capital at the risk-managed size, {int(rm['lots'])} lots of 20, the 15:00-to-15:29 ordinary-day "
                 f"sale would have made about Rs {rm['month']:,.0f} a month from {d8(Z['first'])} to {d8(Z['last'])} "
                 f"(worst losing run Rs {rm['run']:,.0f}, {rm['run_pct']:.0f}% of capital).")
    else:
        L.append("Nothing: the graded sale fails its gate, so no monthly figure is claimed.")
    L += ["", "# Row 70 - the closing dip on SENSEX weekly options", "",
          para("Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first "
               "appear. Every rupee figure is after the discount broker's charges at BSE's rate and a stated half-spread of 0.10% "
               "of each leg's price, per lot of 20 units unless it says otherwise."), ""]
    L += R["prose"]
    L += ["", "## The rule, as registered (row 70, printed as written)", "", "```",
          "ROADMAP ROW 70, AS REGISTERED 2026-10-02 BEFORE ANY SENSEX OPTION PRICE WAS READ (printed as written)",
          wrap_code(REGISTRATION), "", RULES, "", SEEN_BEFORE, "", STAGE_A_NOTE, "", LIMITS]
    if R.get("amendment"):
        L += ["", R["amendment"]]
    L += ["```", ""]
    L += R["sections"]
    return "\n".join(L)


def check_registration() -> None:
    line = [ln for ln in ROADMAP.read_text().splitlines() if ln.startswith("| 70 |")]
    registered = lambda x: x.strip().split(" | ")[:-2]            # every column but the result and the status
    assert line and registered(line[0]) == registered(REGISTRATION), "roadmap row 70's registration has changed"


def load_yahoo() -> pd.DataFrame:
    y = pd.read_csv(YAHOO, parse_dates=["date"])
    return y.drop_duplicates("date").set_index("date").astype(float)


def run_stage_a(cache: Path | None) -> dict:
    f = cache / "row70_stage_a.pkl" if cache else None
    if f is not None and f.exists():
        with open(f, "rb") as fh:
            return pickle.load(fh)
    t0 = time.time()
    pan = sxl.bse_panel()
    cal = bse_calendar(pan)
    ix, indep, yahoo = sxl.load_index(), sxl.load_independent(), load_yahoo()
    A = {src: stage_a(src, pan, cal, ix, indep, yahoo) for src in ("codepyx23", "rissin")}
    spot = spot_check(ix, indep, yahoo, cal["date"])
    prov = {src: nifty_provenance(src) for src in A}
    chosen, qual = choose(A, spot)
    S = dict(pan=pan, cal=cal, A=A, spot=spot, prov=prov, chosen=chosen, qual=qual, secs=time.time() - t0)
    if f is not None:
        cache.mkdir(parents=True, exist_ok=True)
        with open(f, "wb") as fh:
            pickle.dump(S, fh)
    return S


def print_stage_a(S: dict) -> None:
    cal = S["cal"]
    print(f"BSE calendar: {len(cal)} days {d8(cal['date'].min())} to {d8(cal['date'].max())}; expiry days "
          f"{int(cal['expiry_day'].sum())}; lot values {cal['lot'].value_counts(dropna=False).to_dict()}")
    for src, a in S["A"].items():
        print(f"\n== {src}")
        for k in ("coverage", "opens", "zero", "stamps"):
            print(f"  {k}: {a.get(k)}")
        print(f"  provenance (NIFTY): {S['prov'][src]}")
    print(f"\nspot: {S['spot']}")
    print(f"\nqualifying: {S['qual']}\nCHOSEN: {S['chosen']}   [{S['secs']:.0f}s]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--stage-a", action="store_true")
    ap.add_argument("--cache", type=str, default=None)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    a = ap.parse_args()
    cache = Path(a.cache) if a.cache else None
    check_registration()
    S = run_stage_a(cache)
    print_stage_a(S)
    if a.stage_a:
        return 0
    if S["chosen"] is None:
        print("NO CANDIDATE QUALIFIES: there is no validated SENSEX minute source; the row stops here.")
        return 1
    src = S["chosen"]
    B = stage_b(src, S["pan"], S["A"][src]["sd"])
    print(f"\nstage B ({src}): {B}")
    if not B["validated"]:
        other = [s for s in S["qual"] if s != src and S["qual"][s]["qualifies"]]
        if not other:
            print("THE CHOSEN SOURCE FAILS STAGE B and no other candidate qualifies: the row stops here.")
            return 1
        src = other[0]
        B = stage_b(src, S["pan"], S["A"][src]["sd"])
        print(f"stage B ({src}): {B}")
        if not B["validated"]:
            print("NO CANDIDATE IS VALIDATED: the row stops here.")
            return 1

    print("\nNIFTY tie-out (the peek's method on the NIFTY chains, through this file's extraction)", flush=True)
    import option_chain_loader as ocl
    nf_ix = pd.read_csv(ocl.INDEX_MINUTE, usecols=["date", "high", "low", "close"])
    nf_ix["date"] = pd.to_datetime(nf_ix["date"])
    nf_ix = nf_ix.drop_duplicates("date").sort_values("date").set_index("date").astype(float)
    res_nf = extract("NIFTY", None, ocl.available_days("2020-01-01", "2024-10-31"), nf_ix, cache, a.workers)
    T = tieout(res_nf)
    print(T.to_string(index=False))
    if (T["same"] != "yes").any():
        print("TIE-OUT FAILED: the code does not reproduce the peek; stopping before any SENSEX trade is computed.")
        return 1

    print("\nSENSEX: the per-day extraction", flush=True)
    sd = S["A"][src]["sd"]
    days = list(sd.loc[sd["used"], "date"])
    res = extract("SENSEX", src, days, sxl.load_index(), cache, a.workers)
    tr0, pa, ck, sk = frames(res)
    tr = price(tr0, LOT, option_round_trip_bse, HALF_PCT)
    C = cell_table(tr)
    print(C.to_string())
    g = tr[(tr["cell"] == GRADED) & ~tr["expiry_day"]]
    SP, calm_med = split_table(g)
    print(SP.to_string())
    _, pa_nf, _, _ = frames(res_nf)
    P = path_tables(pa, pa_nf)
    print({k: (v.round(2).to_dict() if hasattr(v, "round") and hasattr(v, "to_dict") else v) for k, v in P.items()
           if k not in ("years", "seg")})
    print(P["seg"])
    for y, v in P["years"].items():
        print(y, v["n"], v["pct"][["15:15", "15:25", "15:28", "15:29"]].round(2).to_dict(), round(v["step_pct"], 3))
    Z = sizing(g, MARGIN_PCT)
    print(Z["rows"].to_string(), Z["run_lot"], Z["margin_lot"], Z["spot"], Z["months"])
    R = dict(stageA=S, stageB=B, chosen=src, tie=T, cells=C, trades=tr, split=SP, calm_med=calm_med, path=P, size=Z,
             used=days_used(res), used_nf=days_used(res_nf), ck=ck, skips=sk, pa=pa, margin_pct=MARGIN_PCT,
             cost_table=cost_rows(g), sd=sd, saw=sawtooth(res))
    print(f"   five-minute pattern: {R['saw']}")
    print(f"   days used: {R['used']}")
    if cache is not None:
        with open(cache / "row70_results.pkl", "wb") as fh:
            pickle.dump(R, fh)
    compose(R)
    R["prose"], R["sections"] = build_text(R)
    text = report(R)
    bad = pipe_check(text)
    print(f"\nCHECKS: table rows with a wrong pipe count: {len(bad)}; paragraphs over 4 lines: {len(LONG_PARAS)}")
    for x in bad[:5] + LONG_PARAS:
        print("   ", x)
    if a.save:
        assert not bad and not LONG_PARAS, "report breaks the template; not saved"
        REPORT.write_text(text + "\n")
        print(f"\nwrote {REPORT}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
