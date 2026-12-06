"""
Row 64 - THE CLOSING DIP ON BANKNIFTY, an independent instrument.

WHY IT EXISTS
On NIFTY, selling the at-the-money straddle (the call plus the put at the strike nearest the index) at the 15:00 close and
buying it back at the 15:29 close made money after cost (row 60, graded on months no test had read), and row 62 found the
fall in the bid and ask quotes, not only in trades. The suspected cause is intraday option buyers closing out before the
bell. If that is right, BANKNIFTY's weekly options, which retail traded just as heavily until BANKNIFTY's weekly expiries
ended in November 2024, should show the same dip. This file tests that on an instrument the project had never read: ONE
graded cell, ordinary days, 15:00 to 15:29, 2020-01 to 2024-10, charged BANKNIFTY's own measured bid-ask.

RUN
  .venv/bin/python 64_banknifty_close_dip.py                  verify, measure and print (a few minutes, all CPUs)
  .venv/bin/python 64_banknifty_close_dip.py --save           ... and write results/64_banknifty_close_dip.md
  --cache DIR     keep each instrument's per-day extraction in DIR (pickles named row64_*.pkl); a re-run reuses them
  --workers N     processes for the per-day extraction (default: CPU count)
  --tieout-only   stop after the NIFTY tie-out (development aid; prints only)
READS ONLY the Kaggle option chains (data/options/kaggle_ayushsacri/banknifty_options through banknifty_chain_loader.py,
nifty_options through option_chain_loader.py), data/NIFTY BANK_minute.csv, data/NIFTY 50_minute.csv,
data/options/gmshroff_banknifty_compact.csv.gz, the two gmshroff manifests and research/roadmap.md.
WRITES ONLY results/64_banknifty_close_dip.md (--save) and DIR (--cache). DOWNLOADS NOTHING: every file was fetched by
row 64's first run (stopped on purpose on 2026-10-02) and is re-used here after its MD5 is checked.
"""
from __future__ import annotations

import argparse
import hashlib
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

import banknifty_chain_loader as bnl
import option_chain_loader as ocl
from costs import option_round_trip

peek = importlib.import_module("60_peek_close_dip")     # the NIFTY method, imported unchanged (nearest_pair)
m62 = importlib.import_module("62_real_spread")         # row 62's snapshot code, imported unchanged
nearest_pair = peek.nearest_pair

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "results" / "64_banknifty_close_dip.md"
ROADMAP = ROOT / "research" / "roadmap.md"
BN_MD5 = bnl.CHAIN_DIR / "manifest_md5.csv"
BN_INDEX = ROOT / "data" / "NIFTY BANK_minute.csv"
NF_INDEX = ROOT / "data" / "NIFTY 50_minute.csv"
GM_COMPACT = ROOT / "data" / "options" / "gmshroff_banknifty_compact.csv.gz"
GM_MANIFEST_BN = ROOT / "data" / "options" / "gmshroff_banknifty_manifest.csv"
GM_MANIFEST_NF = ROOT / "data" / "options" / "gmshroff_manifest.csv"

START, END = "2020-01-01", "2024-10-31"
LOT = 15                       # units per BANKNIFTY lot used in every table (see RULES, "lot")
NIFTY_LOT = 75                 # the peek's lot, used only for the NIFTY tie-out
CELLS = [("15:00", "15:29"), ("15:00", "15:15"), ("10:30", "10:59"), ("13:00", "13:29")]
GRADED = "15:00->15:29"
MARKS = ["15:00", "15:05", "15:10", "15:15", "15:20", "15:25", "15:27", "15:28", "15:29"]
HALF_HOUR = {"15:00": ("15:00:00", "15:30:00"), "10:30": ("10:30:00", "11:00:00"), "13:00": ("13:00:00", "13:30:00")}
GATE_T = 2.0
CAPITAL = 1_000_000
RISK_LIMIT = 0.20
MARGIN_PCT = 0.13
MONTHS = ((pd.Timestamp(END) - pd.Timestamp(START)).days + 1) / (365.25 / 12)
LAGS = (-1, 0, 1)
KEY = ocl.KEY
INSTR = {"BANKNIFTY": dict(read=bnl._read_day, path=bnl.day_path, days=bnl.available_days, index=BN_INDEX, step=100),
         "NIFTY": dict(read=ocl._read_day, path=ocl.day_path, days=ocl.available_days, index=NF_INDEX, step=50)}

REGISTRATION = (
    "| 64 | THE CLOSING DIP ON BANKNIFTY, an independent instrument (registered 2026-10-02 before any BANKNIFTY option "
    "price or quote was read in this project) | sell the at-the-money BANKNIFTY call and put, nearest weekly expiry, "
    "strike nearest the index at 15:00, at the 15:00 close and buy both back at the 15:29 close; ordinary days and "
    "expiry days apart; the ONE graded cell is ordinary days, the rest descriptive; the 15:00-to-15:15 sale and the "
    "same 29-minute sale at 10:30 and 13:00 reported beside it | Kaggle "
    "ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024, its BANKNIFTY options folder (2020-01 to 2024-10, "
    "when BANKNIFTY had weekly expiries); BANKNIFTY's own half-spread measured from the BANKNIFTY files of the same "
    "gmshroff versions row 62 used | the whole 2020-01 to 2024-10 window decides: it is NIFTY's discovery window but a "
    "different instrument nobody has read | The discount broker charges from costs.py plus BANKNIFTY's measured median "
    "at-the-money half-spread at 15:00-15:30, with the break-even spread | ordinary days make money after cost with t "
    "above 2 | not run | PROPOSED |")

RULES = """\
THE MEASUREMENTS AND DECISION RULES (fixed 2026-10-02 on the restart, before any BANKNIFTY trade, path, spread or
at-the-money price was computed; printed in the report as written)
    data       Kaggle ayushsacri BANKNIFTY options, 2020-01-01 to 2024-10-31, read with banknifty_chain_loader.py (the
               NIFTY loader's reader with the BANKNIFTY symbol prefix; its fill code is imported unchanged). The index:
               data/NIFTY BANK_minute.csv. A file is used only if its MD5 and size match manifest_md5.csv.
    checks     before any trade, on every file: every symbol parses as BANKNIFTY + expiry + strike + CE/PE (the reader
               stops otherwise); the strike step near the money is 100 points; the file holds one expiry, on or after
               its date and at most 8 calendar days later, and it is the earliest expiry of the whole set on or after
               that date (the nearest weekly); every expiry appears on its own expiry day; on the dates the gmshroff
               snapshots share, the file's expiry equals the snapshots' nearest expiry; the index the options imply
               (strike + call - put at the listed strike nearest the 15:00 index, every minute 14:30-15:29 in which
               both legs traded, less that day's median gap) tracks the BANKNIFTY index file most closely at the same
               stamp, not one minute either side. The lot in force each day: the largest multiple of 5 up to 100 that
               divides at least 98% of the day's traded minute volumes (volumes are in units). The gmshroff BANKNIFTY
               manifest must hold every (version, date) of data/options/gmshroff_manifest.csv.
    clock      every file stamps a bar at the START of its minute, India time: "the HH:MM close" is the last trade of
               the bar stamped HH:MM.
    strike     60_peek_close_dip.nearest_pair, imported unchanged: of the strikes within 100 points of the index close
               at the entry minute (one BANKNIFTY strike step either way; two NIFTY steps), the nearest whose call and
               put both traded in the entry minute and in the exit minute; a tie goes to the lower strike; traded
               minutes only (fill=False). A day with no such strike is dropped, counted.
    trade      SELL the call and the put at the entry close, BUY both back at the exit close, one lot of 15 units each.
               Cells, entry to exit: 15:00 to 15:29 (ordinary days: THE ONE GRADED CELL; expiry days: descriptive),
               15:00 to 15:15, 10:30 to 10:59 and 13:00 to 13:29 (descriptive; the last two are the time-of-day
               control). An expiry day is a day on which the file's contract expires; every other day is ordinary.
    lot        15 units, the lot in force when BANKNIFTY's weekly expiries ended (checked against the traded
               quantities). The discount broker's charges and the half-spread are both proportional to units, so any other lot is
               an exact multiple. Each result is also shown as a percent of that day's entry straddle value (15 x the
               call's plus the put's sale price), averaged over days.
    cost       costs.option_round_trip(15 x sale price, 15 x buy-back price) on each leg, sold to open, the discount broker
               (costs.py, the only cost source), plus BANKNIFTY's measured half-spread h on each leg on entry and on
               exit: 2 legs x 2 sides x 15 units x h = 60h a straddle. h is the measured median at-the-money half-spread
               for the cell's own half-hour and kind of day: 15:00-15:30 for the 15:00 cells (on ordinary days the
               registered figure), 10:30-11:00 and 13:00-13:30 for the two controls. costs.option_half_spread is
               NIFTY's and is not used. Break-even half-spread = the average after charges and before any spread,
               divided by 60.
    spread     the BANKNIFTY gmshroff snapshots (data/options/gmshroff_banknifty_compact.csv.gz) measured with row 62's
               own code, imported unchanged (62_real_spread.prepare: snapshot_flags drops snapshots outside
               09:15-15:30, not-live pages, out-of-order and stale snapshots; a quote with a zero bid or ask, or a bid
               at or above the ask, is not valid), with the BANKNIFTY index file as the reference index; a day with
               fewer than 300 bars in that file (a special session) is dropped. At each kept snapshot the at-the-money
               strike is the strike of the nearest expiry nearest the reference index (a tie: the lower); its call and
               its put each give half-spread = (ask - bid) / 2. Days to expiry on the index file's calendar; ordinary
               days = 1 or more. ERA: the trade is on the nearest WEEKLY expiry, and BANKNIFTY's weeklies ended in
               November 2024; a snapshot file is weekly-era if the expiries it lists include two at most 8 calendar
               days apart. Only weekly-era snapshots set h; the monthly-era ones (nearest contract a monthly) are shown
               beside, never charged. h = the median over valid call and put quotes pooled, at kept snapshots stamped in
               the half-hour (from its first second up to, not including, its end), weekly era, that kind of day.
    t          the luck-wobble: mean / (sd / sqrt(days)), one trade a day per cell.
    GATE       LINE 1 is YES if the 15:00-to-15:29 sale on ordinary days makes money after cost (charges and h) with t
               above 2 over 2020-01 to 2024-10; otherwise NO.
    calmer     descriptive: the graded cell on the calmer and the wilder half of its days, split at the median of the
               BANKNIFTY index's range so far that day (highest high minus lowest low over the 09:15 to 15:00 bars, as a
               percent of the 15:00 close: known at the moment of sale); a day at the median counts as calmer. And the
               graded cell in each calendar year.
    path       descriptive: the 15:00 straddle's value at 15:05, 15:10, 15:15, 15:20, 15:25, 15:27, 15:28 and 15:29
               minus its 15:00 value, per lot of 15 and as a percent of its 15:00 value, median over days, ordinary and
               expiry days apart, all years and each year; carried prices allowed (fill=True, each contract's last
               trade, the peek's part 2), strike from nearest_pair with a price at every mark. "The drop sits in the
               last minute": the median step 15:28 to 15:29, and the average change over three stretches (15:00-15:15,
               15:15-15:28, 15:28-15:29) as shares of the average change 15:00-15:29.
    NIFTY      the same extraction and arithmetic run on the NIFTY chains (option_chain_loader.py, data/NIFTY
               50_minute.csv, lot 75) must reproduce the peek's printed figures (NOTES.md, 2026-10-01: day counts,
               break-even half-spreads, path medians) before any BANKNIFTY figure is read; NIFTY's path is then shown
               beside BANKNIFTY's as a percent of the straddle. These are NIFTY's discovery years, in-sample for NIFTY.
    sizing     the test capital. Margin for a short at-the-money straddle: 13% of the contract value, 15 x the median 15:00
               BANKNIFTY index of the graded days; 13% is NIFTY's SPAN-plus-exposure ratio verified for 18 Sep 2026
               (row 50), borrowed, because BANKNIFTY's own was not looked up (nothing may be downloaded). All-in = the
               most lots the margin allows; risk-managed = the most lots whose worst losing run on the graded cell's
               record, 2020-01 to 2024-10 in date order, stays at or under 20% of capital. Profit per month = the total
               over the graded days / 58.0 months (2020-01-01 to 2024-10-31)."""

SEEN_BEFORE = """\
WHAT WAS SEEN BEFORE THESE RULES WERE FIXED (2026-10-02, the restart; stated so the reader can judge)
    Row 64's first run downloaded every file used here, wrote the gmshroff BANKNIFTY compact file, its manifest and
    banknifty_chain_loader.py, and was stopped on purpose; its unfinished script and report were moved out of the
    project unread, so nothing it computed was seen. This run, before fixing the rules: the MD5 check (all 1,203 files
    match); the loader's code (read in full, its docstring corrected); the gmshroff BANKNIFTY manifest's metadata (file
    names, snapshot counts and times, and the expiries each file lists: weekly through v65, 2024-10, monthly only from
    v70, 2024-11-28); the first four rows of the compact file (2023-08-11 09:15:03, calls about 1,000 points in the
    money); the first two rows of the 2024-04-01 Kaggle file (a put far out of the money at Rs 1.40-1.45); the
    BANKNIFTY index file's first and last rows and its seven days with under 300 bars. No at-the-money price,
    straddle, spread or 15:00-to-15:29 change of BANKNIFTY had been seen. NIFTY's results (rows 56, 60, 62) are known:
    they are why this row exists."""

LIMITS = """\
KNOWN LIMITS, stated up front
    The Kaggle chains hold last trades, not quotes: a minute close is the last deal, not a fill. The spread is
    measured on the weekly-era snapshot days, 2023-08 to 2024-10, and charged on 2020-2024, which assumes spreads were
    no wider earlier. Snapshots lag their stamps about 1.5 minutes (row 62), so no quote sees the final minute. The
    window is NIFTY's discovery window: BANKNIFTY is a different option market but the same days, so the two are not
    independent samples of days. BANKNIFTY has had no weekly expiry since November 2024: this is a test of the
    mechanism, not a trade available today. Licence of both datasets unknown: private research only."""

AMENDMENT = """\
AMENDED AFTER THE FIRST FULL RUN (2026-10-02; it changes no trade, no day and no figure)
    The "earliest expiry" check flagged 5 of 1,203 files. They hold two contracts whose label changed: the June 2023
    monthly, labelled 29 June on 2023-06-23, 26 and 27 and 28 June on 2023-06-28, and a 7 September 2023 label on
    2023-09-01 that later files give as 6 September (which also made 2023-09-07 look as if it skipped an expiry). The
    check now matches a label never held on its own expiry day to the next day's label when each option's open interest
    carries over (median change under 5%, against over 20% across a real expiry, shown as a control). The trades use each
    file's own contract either way, and the expiry-day test (the file's label equals the date) classifies all 1,203
    days the same. That first run printed every result before this check was settled."""

# The peek's printed NIFTY figures (NOTES.md 2026-10-01 entry, and results/60_closing_dip.md's tie-out table).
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


def load_index(path: Path) -> pd.DataFrame:
    ix = pd.read_csv(path, usecols=["date", "high", "low", "close"])
    ix["date"] = pd.to_datetime(ix["date"])
    return ix.drop_duplicates("date").sort_values("date").set_index("date").astype(float)


# ------------------------------------------------------------------------------------------- 1. the downloads, checked

def verify_downloads() -> dict:
    man = pd.read_csv(BN_MD5)
    bad, nbytes = [], 0
    for r in man.itertuples():
        p = bnl.CHAIN_DIR.parent / r.file
        if not p.exists():
            bad.append((r.file, "missing"))
            continue
        h = hashlib.md5()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 22), b""):
                h.update(chunk)
        sz = p.stat().st_size
        nbytes += sz
        if sz != int(r.bytes) or h.hexdigest() != r.md5:
            bad.append((r.file, "md5 or size differs"))
    on_disk = {str(p.relative_to(bnl.CHAIN_DIR.parent)) for p in bnl.CHAIN_DIR.rglob("banknifty_options_*.csv")}
    listed = set(man["file"])
    gn, gb = pd.read_csv(GM_MANIFEST_NF), pd.read_csv(GM_MANIFEST_BN)
    want = set(zip(gn["version"].astype(int), pd.to_datetime(gn["date"])))
    have = set(zip(gb["version"].astype(int), pd.to_datetime(gb["date"])))
    return dict(md5_files=len(man), md5_bad=bad, md5_bytes=nbytes, extra_on_disk=sorted(on_disk - listed),
                missing_on_disk=sorted(listed - on_disk), gm_versions=sorted(gn["version"].astype(int).unique()),
                gm_missing=sorted(want - have), gm_extra=sorted(have - want), gm_files=len(gb),
                gm_used=int((gb["status"] == "used").sum()), gm_compact_bytes=GM_COMPACT.stat().st_size,
                gm_manifest_bytes=GM_MANIFEST_BN.stat().st_size)


# ------------------------------------------------------------------------------------------ 2. per-day extraction

def _pivot(ch: pd.DataFrame, minutes):
    """The peek's own selection: bars at the listed minutes, closes pivoted to (strike, type) x minute."""
    ch = ch[ch["timestamp"].dt.strftime("%H:%M").isin(minutes)]
    if ch.empty:
        return None, ch
    ch = ch.assign(hm=ch["timestamp"].dt.strftime("%H:%M"))
    return ch.pivot_table(index=["strike", "type"], columns="hm", values="close", aggfunc="last"), ch


def extract_day(job):
    """One trading day of one instrument: the checks, the trades of every cell, the 15:00 path, the day's calm."""
    inst, day, ixd = job
    cfg = INSTR[inst]
    d = cfg["read"](cfg["path"](day))                                      # file order, as load_chain passes it
    raw = d.sort_values(["timestamp"] + KEY, kind="stable").reset_index(drop=True)
    fil = ocl._fill_day(d).sort_values(["timestamp"] + KEY, kind="stable").reset_index(drop=True)
    ixc = ixd["close"]
    t1500 = pd.Timestamp(f"{day.date()} 15:00:00")
    out = dict(inst=inst, day=day, trades=[], skips=[], path=None)

    # ---- checks
    strikes = np.sort(raw["strike"].unique())
    ref = float(ixc.loc[t1500]) if t1500 in ixc.index else (float(ixc.iloc[-1]) if len(ixc) else np.nan)
    near = strikes[np.abs(strikes - ref) <= 10 * cfg["step"]] if np.isfinite(ref) else strikes[:0]
    step = float(pd.Series(np.diff(near)).mode().iloc[0]) if len(near) > 2 else np.nan
    vol = raw.loc[raw["volume"] > 0, "volume"].to_numpy()
    lot = np.nan
    for L in range(5, 101, 5):
        if len(vol) and np.mean(vol % L == 0) >= 0.98:
            lot = L
    k0 = int(strikes[np.argmin(np.abs(strikes - ref))]) if np.isfinite(ref) and len(strikes) else None
    gaps = {}
    if k0 is not None:
        p = raw[raw["strike"] == k0].pivot_table(index="timestamp", columns="type", values="close", aggfunc="last")
        if {"CE", "PE"} <= set(p.columns):
            p = p.dropna()
            p = p[(p.index >= day + pd.Timedelta("14:30:00")) & (p.index <= day + pd.Timedelta("15:29:00"))]
            imp = (k0 + p["CE"] - p["PE"]).to_numpy()
            for lag in LAGS:
                gaps[lag] = imp - ixc.reindex(p.index + pd.Timedelta(minutes=lag)).to_numpy()
    w = ixd[(ixd.index >= day + pd.Timedelta("09:15:00")) & (ixd.index <= t1500)]
    calm = float((w["high"].max() - w["low"].min()) / ixc.loc[t1500] * 100) if t1500 in ixc.index and len(w) else np.nan
    out["check"] = dict(expiries=sorted(pd.Timestamp(e) for e in raw["expiry"].unique()), n_bars=len(raw),
                        n_strikes=len(strikes), strike_lo=int(strikes.min()), strike_hi=int(strikes.max()), ref=ref,
                        step=step, lot=lot, k0=k0, parity=gaps, minutes=int(raw["timestamp"].nunique()), calm=calm,
                        index_bars=len(ixd), first_bar=raw["timestamp"].min().strftime("%H:%M"),
                        last_bar=raw["timestamp"].max().strftime("%H:%M"))

    # ---- trades (the peek's part 1, fill=False)
    px, ch = _pivot(raw, sorted({t for c in CELLS for t in c}))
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

    # ---- path (the peek's part 2, fill=True)
    px2, ch2 = _pivot(fil, MARKS)
    if px2 is not None and t1500 in ixc.index:
        got = nearest_pair(px2, float(ixc.loc[t1500]), MARKS)
        if got is not None:
            s, ce, pe = got
            is_exp2 = day.normalize() == pd.Timestamp(ch2["expiry"].iloc[0]).normalize()
            out["path"] = dict(day=day, year=day.year, expiry_day=bool(is_exp2), strike=int(s),
                               **{m: float(ce[m] + pe[m]) for m in MARKS})
    return out


def extract(inst: str, cache: Path | None, workers: int) -> list:
    f = cache / f"row64_extract_{inst}.pkl" if cache else None
    if f is not None and f.exists():
        with open(f, "rb") as fh:
            return pickle.load(fh)
    cfg = INSTR[inst]
    ix = load_index(cfg["index"])
    days = cfg["days"](START, END)
    lo, hi = pd.Timestamp(START), pd.Timestamp(END) + pd.Timedelta(days=1)
    ix = ix[(ix.index >= lo) & (ix.index < hi)]
    by_day = {d: g for d, g in ix.groupby(ix.index.normalize())}
    jobs = [(inst, d, by_day.get(d, ix.iloc[:0])) for d in days]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(extract_day, jobs, chunksize=6))
    print(f"  {inst}: {len(res)} days extracted in {time.time() - t0:.0f}s", flush=True)
    if f is not None:
        cache.mkdir(parents=True, exist_ok=True)
        with open(f, "wb") as fh:
            pickle.dump(res, fh)
    return res


def frames(res: list):
    tr = pd.DataFrame([t for r in res for t in r["trades"]])
    pa = pd.DataFrame([r["path"] for r in res if r["path"] is not None])
    ck = pd.DataFrame([dict(day=r["day"], **{k: v for k, v in r["check"].items() if k != "parity"}) for r in res])
    sk = pd.DataFrame([dict(day=r["day"], cell=c, why=w) for r in res for c, w in r["skips"]])
    return tr, pa, ck, sk


def price(tr: pd.DataFrame, lot: int, hmap: dict | None) -> pd.DataFrame:
    """Charges on each leg (sold to open) and, if hmap is given, the half-spread on each leg in and out."""
    tr = tr.copy()
    tr["charges"] = [option_round_trip(lot * a, lot * b) + option_round_trip(lot * c, lot * e)
                     for a, b, c, e in zip(tr["ce_in"], tr["ce_out"], tr["pe_in"], tr["pe_out"])]
    tr["gross"] = lot * ((tr["ce_in"] + tr["pe_in"]) - (tr["ce_out"] + tr["pe_out"]))
    tr["pre"] = tr["gross"] - tr["charges"]                       # after charges, before any spread
    tr["h"] = [hmap[(e, bool(x))] for e, x in zip(tr["entry"], tr["expiry_day"])] if hmap else 0.0
    tr["net"] = tr["pre"] - 4 * lot * tr["h"]
    tr["prem"] = lot * (tr["ce_in"] + tr["pe_in"])
    tr["net_pct"] = tr["net"] / tr["prem"] * 100
    return tr


# --------------------------------------------------------------------------------------------- 3. the NIFTY tie-out

def path_change(pa: pd.DataFrame, lot: int) -> pd.DataFrame:
    return pa[MARKS[1:]].sub(pa["15:00"], axis=0) * lot


def tieout(res_nf: list) -> pd.DataFrame:
    tr, pa, _, _ = frames(res_nf)
    tr = price(tr, NIFTY_LOT, None)
    o = tr[~tr["expiry_day"]]
    c29, c15 = o[o["cell"] == "15:00->15:29"], o[o["cell"] == "15:00->15:15"]
    e29 = tr[(tr["cell"] == "15:00->15:29") & tr["expiry_day"]]
    po = pa[~pa["expiry_day"]]
    d = path_change(po, NIFTY_LOT)
    got = [len(c29), len(e29), c29["pre"].mean() / 300, c15["pre"].mean() / 300]
    got += [d[m].median() for m in MARKS[1:]]
    got += [((po["15:29"] - po["15:28"]) * NIFTY_LOT).median(), (po["15:00"] * NIFTY_LOT).median(),
            ((po["15:29"] / po["15:00"] - 1) * 100).median()]
    fall = (po["15:00"] - po["15:29"]) * NIFTY_LOT
    got += [fall[po["year"] == y].mean() for y in range(2020, 2025)]
    rows = []
    for (lab, target, nd), g in zip(TIEOUT, got):
        mine = round(float(g), nd)
        rows.append({"figure": lab, "the peek (NOTES.md)": f"{target:,.{nd}f}", "this file": f"{mine:,.{nd}f}",
                     "same": "yes" if abs(mine - target) < 10 ** (-nd) / 2 + 1e-9 else "NO"})
    zs = [(lab, stat(g["pre"])) for lab, g in (("15:00->15:29 ordinary", c29), ("15:00->15:15 ordinary", c15),
                                               ("15:00->15:29 expiry", e29))]
    print("  NIFTY after charges, no spread (console only; the peek printed +207 t 8.62, +29 t 1.77, +373 t 4.69): "
          + "; ".join(f"{lab} Rs {s[1]:+.0f} (t {s[3]:.2f}, {s[0]} days)" for lab, s in zs))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------- 4. the checks

def oi_continuity(a: pd.Timestamp, b: pd.Timestamp) -> dict:
    """Each option's open interest at its last bar on day a against its first bar on day b (contracts with over 1,000
    open on day a): about the same if b's file holds the same contract, very different if a new contract began."""
    A, B = bnl._read_day(bnl.day_path(a)), bnl._read_day(bnl.day_path(b))
    la = A.sort_values("timestamp", kind="stable").groupby(["strike", "type"])["oi"].last()
    fb = B.sort_values("timestamp", kind="stable").groupby(["strike", "type"])["oi"].first()
    j = pd.concat([la, fb], axis=1, keys=["a", "b"]).dropna()
    j = j[j["a"] > 1000]
    return dict(a=a, b=b, label_a=pd.Timestamp(A["expiry"].iloc[0]), label_b=pd.Timestamp(B["expiry"].iloc[0]),
                n=len(j), med=float((j["b"] / j["a"] - 1).abs().median() * 100))


def expiry_runs(ck: pd.DataFrame):
    """Each file's expiry against the earliest expiry of the whole set on or after its date; labels never held on their
    own day are matched to the next day's label when open interest carries over (a relabelled contract)."""
    def earliest(exp_col, labels):
        arr = np.array(sorted(set(labels)), dtype="datetime64[ns]")
        pos = np.searchsorted(arr, ck["day"].values.astype("datetime64[ns]"), side="left")
        return pd.to_datetime([arr[i] if i < len(arr) else pd.NaT for i in pos])
    days = list(ck["day"])
    labels = sorted(ck["expiry"].dropna().unique())
    held = {e: ck.loc[ck["expiry"] == e, "day"] for e in labels}
    orphan = [pd.Timestamp(e) for e in labels if pd.Timestamp(e) <= pd.Timestamp(END)
              and not ((ck["day"] == e) & (ck["expiry"] == e)).any()]
    alias, cont = {}, []
    for e in orphan:
        last, first = held[e].max(), held[e].min()
        nxt, prv = days[days.index(last) + 1], days[days.index(first) - 1]
        c = oi_continuity(last, nxt)
        c["what"] = "relabel"
        cont.append(c)
        ctrl = oi_continuity(prv, first)
        ctrl["what"] = "control: a real expiry"
        cont.append(ctrl)
        if c["med"] < 5 and ctrl["med"] > 20:
            alias[e] = c["label_b"]
    ck["matched"] = ck["expiry"].map(lambda e: alias.get(pd.Timestamp(e), pd.Timestamp(e)))
    ck["earliest"] = earliest("expiry", labels)
    ck["earliest_matched"] = earliest("matched", ck["matched"])
    return orphan, alias, pd.DataFrame(cont)


def checks(res: list, ck: pd.DataFrame, gm_nearest: dict) -> dict:
    ck = ck.sort_values("day").reset_index(drop=True)
    one = ck["expiries"].map(len) == 1
    ck["expiry"] = ck["expiries"].map(lambda x: x[0] if len(x) else pd.NaT)
    all_exp = np.array(sorted(ck.loc[one, "expiry"].unique()), dtype="datetime64[ns]")
    orphan, alias, cont = expiry_runs(ck)
    ck["ahead"] = (ck["expiry"] - ck["day"]).dt.days
    exp_days = set(ck["day"])
    own_day = sorted({alias.get(pd.Timestamp(e), pd.Timestamp(e)) for e in all_exp if pd.Timestamp(e) <= pd.Timestamp(END)})
    own_ok = [e in exp_days and e in set(ck.loc[ck["matched"] == e, "day"]) for e in own_day]
    shared = [(d, e) for d, e in gm_nearest.items() if d in set(ck["day"])]
    kag = dict(zip(ck["day"], ck["expiry"]))
    gm_ok = [kag[d] == e for d, e in shared]
    # stamp alignment: the implied index against the index file at -1, 0, +1 minutes
    resid = {lag: [] for lag in LAGS}
    best0, ndays, carry = 0, 0, []
    for r in res:
        g = r["check"]["parity"]
        if not g:
            continue
        meds, ok = {}, True
        for lag in LAGS:
            x = g[lag][np.isfinite(g[lag])]
            if len(x) < 10:
                ok = False
                break
            meds[lag] = np.abs(x - np.median(x))
        if not ok:
            continue
        ndays += 1
        for lag in LAGS:
            resid[lag].append(meds[lag])
        best0 += np.median(meds[0]) <= min(np.median(meds[-1]), np.median(meds[1]))
        g0 = g[0][np.isfinite(g[0])]
        carry.append(np.median(g0) / r["check"]["ref"] * 100)
    stamp = {lag: float(np.median(np.concatenate(resid[lag]))) for lag in LAGS}
    # lot in force, by runs of the same value
    lots = ck[["day", "lot"]].copy()
    lots["run"] = (lots["lot"] != lots["lot"].shift()).cumsum()
    runs = lots.groupby("run").agg(lot=("lot", "first"), first=("day", "min"), last=("day", "max"), days=("day", "size"))
    return dict(n_files=len(ck), one_expiry=int(one.sum()), within8=int(((ck["ahead"] >= 0) & (ck["ahead"] <= 8)).sum()),
                is_earliest=int((ck["expiry"] == ck["earliest"]).sum()), n_expiries=len(all_exp),
                is_earliest_matched=int((ck["matched"] == ck["earliest_matched"]).sum()), orphan=orphan, alias=alias,
                cont=cont, not_earliest=list(ck.loc[ck["expiry"] != ck["earliest"], "day"]),
                own_day_ok=int(sum(own_ok)), own_day_n=len(own_ok), gm_shared=len(shared), gm_ok=int(sum(gm_ok)),
                gm_first=min(d for d, _ in shared) if shared else None, gm_last=max(d for d, _ in shared) if shared else None,
                step100=int((ck["step"] == 100).sum()), step_values=ck["step"].value_counts().to_dict(),
                stamp=stamp, stamp_best0=int(best0), stamp_days=ndays, carry_pct=float(np.median(carry)),
                strike_lo=float((ck["strike_lo"] / ck["ref"]).median()), strike_hi=float((ck["strike_hi"] / ck["ref"]).median()),
                n_strikes=float(ck["n_strikes"].median()), ref_lo=float(ck["ref"].min()), ref_hi=float(ck["ref"].max()),
                lot_runs=runs, ck=ck)


# ---------------------------------------------------------------------------------------- 5. BANKNIFTY's own spread

def measure_spread() -> dict:
    ixf = load_index(BN_INDEX)["close"]
    tdays = pd.DatetimeIndex(sorted(ixf.index.normalize().unique()))
    bars = ixf.groupby(ixf.index.normalize()).size()
    df = pd.read_csv(GM_COMPACT)
    df["ts"] = pd.to_datetime(df["ts"], format="%Y-%m-%d %H:%M:%S")
    df["expiry"] = pd.to_datetime(df["expiry"], format="%Y-%m-%d")
    n_rows, n_dup = len(df), int(df.duplicated(subset=["ts", "expiry", "strike", "type"]).sum())
    df = df.drop_duplicates(subset=["ts", "expiry", "strike", "type"], keep="first")
    df["date"] = df["ts"].dt.normalize()
    special = sorted(d for d in df["date"].unique() if bars.get(d, 0) < 300)
    df = df[~df["date"].isin(special)]
    df = m62.prepare(df, ixf, tdays)
    man = pd.read_csv(GM_MANIFEST_BN)
    used = man[man["status"] == "used"]
    era, gm_nearest = {}, {}
    for r in used.itertuples():
        ex = sorted(pd.Timestamp(x) for x in str(r.expiries_in_file).split())
        era[pd.Timestamp(r.date)] = "weekly" if any((b - a).days <= 8 for a, b in zip(ex, ex[1:])) else "monthly"
        later = [e for e in ex if e >= pd.Timestamp(r.date)]
        if later:
            gm_nearest[pd.Timestamp(r.date)] = later[0]
    df["era"] = df["date"].map(era)
    k = df[(df["flag"] == "kept") & df["nearest"] & df["ref"].notna()].copy()
    k["dist"] = (k["strike"] - k["ref"]).abs()
    atm = k.sort_values(["ts", "dist", "strike"]).groupby("ts")["strike"].first().rename("atm")
    k = k.join(atm, on="ts")
    a0 = k[k["strike"] == k["atm"]]
    v = a0[a0["valid"]].copy()
    v["kind"] = np.where(v["dte"] <= 0, "expiry", "ordinary")
    snaps = df.groupby("ts").agg(date=("date", "first"), flag=("flag", "first"), und=("underlying", "first"),
                                 ref=("ref", "first"))
    ks = snaps[(snaps["flag"] == "kept") & (snaps["und"] > 0) & snaps["ref"].notna()]
    near = df[(df["flag"] == "kept") & ((df["strike"] - df["ref"]).abs() <= 500)]
    steps = near.groupby("ts")["strike"].apply(lambda s: np.diff(np.sort(s.unique())).min() if s.nunique() > 1 else np.nan)

    def cut(era_, kind, a, b):
        return v[(v["era"] == era_) & (v["kind"] == kind) & (v["sec"] >= m62.secs(a)) & (v["sec"] < m62.secs(b))]

    def summ(x):
        h = x["half"].to_numpy(float)
        return dict(quotes=len(h), snapshots=x["ts"].nunique(), days=x["date"].nunique(),
                    med=float(np.median(h)) if len(h) else np.nan, mean=float(h.mean()) if len(h) else np.nan,
                    p90=float(np.quantile(h, 0.9)) if len(h) else np.nan,
                    pct=float(x["pct"].median()) if len(h) else np.nan,
                    call=float(x.loc[x["type"] == "CE", "half"].median()) if len(h) else np.nan,
                    put=float(x.loc[x["type"] == "PE", "half"].median()) if len(h) else np.nan,
                    mid=float(x["mid"].median()) if len(h) else np.nan)

    charged = {}
    for entry, (a, b) in HALF_HOUR.items():
        for kind in ("ordinary", "expiry"):
            charged[(entry, kind)] = summ(cut("weekly", kind, a, b))
    beside = {"monthly": summ(cut("monthly", "ordinary", "15:00:00", "15:30:00")),
              "pooled": summ(v[(v["kind"] == "ordinary") & (v["sec"] >= m62.secs("15:00:00"))
                               & (v["sec"] < m62.secs("15:30:00"))])}
    by_version = []
    for ver, g in v.groupby("version"):
        cl = g[(g["sec"] >= m62.secs("15:00:00")) & (g["sec"] < m62.secs("15:30:00"))]
        o, e = cl[cl["kind"] == "ordinary"], cl[cl["kind"] == "expiry"]
        by_version.append(dict(version=int(ver), era=g["era"].iloc[0], first=g["date"].min(), last=g["date"].max(),
                               days=g["date"].nunique(), exp_days=e["date"].nunique(),
                               ord_med=o["half"].median() if len(o) else np.nan,
                               exp_med=e["half"].median() if len(e) else np.nan,
                               mid=o["mid"].median() if len(o) else np.nan, ord_snaps=o["ts"].nunique()))
    hmap = {(entry, kind == "expiry"): charged[(entry, kind)]["med"] for (entry, kind) in charged}
    return dict(hmap=hmap, charged=charged, beside=beside, by_version=pd.DataFrame(by_version), special=special,
                n_rows=n_rows, n_dup=n_dup, days=sorted(df["date"].unique()), gm_nearest=gm_nearest,
                era_days={e: sorted(d for d in df["date"].unique() if era.get(pd.Timestamp(d)) == e)
                          for e in ("weekly", "monthly")},
                und_ratio=float((ks["und"] / ks["ref"]).median()), und_n=len(ks),
                step_mode=float(steps.mode().iloc[0]), flags=df.groupby("flag")["ts"].nunique().to_dict(),
                n_valid=len(v), n_atm=len(a0))


# ----------------------------------------------------------------------------------------------- 6. the results

def cell_table(tr: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for e, x in CELLS:
        for exp in (False, True):
            g = tr[(tr["cell"] == f"{e}->{x}") & (tr["expiry_day"] == exp)]
            n, m, sd, t = stat(g["net"])
            graded = (f"{e}->{x}" == GRADED) and not exp
            rows.append(dict(cell=f"{e}->{x}", expiry_day=exp, days=n, h=g["h"].mean() if n else np.nan, mean=m, sd=sd,
                             t=t, pct=g["net_pct"].mean() if n else np.nan, pct_t=stat(g["net_pct"])[3],
                             be=g["pre"].mean() / (4 * LOT) if n else np.nan, won=int((g["net"] > 0).sum()),
                             graded=graded,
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
                         prem=x["prem"].median(), calm=x["calm"].median(), spot=x["spot"].median()))
    return pd.DataFrame(rows), med


def path_tables(pa_bn: pd.DataFrame, pa_nf: pd.DataFrame):
    def med_rs(pa):
        return path_change(pa, LOT).median()

    def med_pct(pa):
        return (pa[MARKS[1:]].div(pa["15:00"], axis=0) - 1).mul(100).median()

    out = {}
    for lab, pa in (("bn_o", pa_bn[~pa_bn["expiry_day"]]), ("bn_e", pa_bn[pa_bn["expiry_day"]]),
                    ("nf_o", pa_nf[~pa_nf["expiry_day"]]), ("nf_e", pa_nf[pa_nf["expiry_day"]])):
        out[lab] = dict(rs=med_rs(pa), pct=med_pct(pa), n=len(pa),
                        step_rs=((pa["15:29"] - pa["15:28"]) * LOT).median(),
                        step_pct=((pa["15:29"] - pa["15:28"]) / pa["15:00"] * 100).median(),
                        step2025_rs=((pa["15:25"] - pa["15:20"]) * LOT).median(),
                        step2025_pct=((pa["15:25"] - pa["15:20"]) / pa["15:00"] * 100).median())
    years = {}
    o = pa_bn[~pa_bn["expiry_day"]]
    for y, g in o.groupby("year"):
        years[y] = dict(pct=med_pct(g), n=len(g), step_pct=((g["15:29"] - g["15:28"]) / g["15:00"] * 100).median(),
                        prem=(g["15:00"] * LOT).median())
    segs = [("15:00 to 15:15", "15:00", "15:15"), ("15:15 to 15:28", "15:15", "15:28"),
            ("15:28 to 15:29, the last minute", "15:28", "15:29"), ("15:00 to 15:29, all of it", "15:00", "15:29")]
    seg = {}
    for lab, pa in (("bn_o", pa_bn[~pa_bn["expiry_day"]]), ("nf_o", pa_nf[~pa_nf["expiry_day"]]),
                    ("bn_e", pa_bn[pa_bn["expiry_day"]]), ("nf_e", pa_nf[pa_nf["expiry_day"]])):
        tot = ((pa["15:29"] - pa["15:00"]) / pa["15:00"] * 100).mean()
        seg[lab] = [(name, *stat((pa[b] - pa[a]) / pa["15:00"] * 100)[1:4:2],
                     ((pa[b] - pa[a]) / pa["15:00"] * 100).mean() / tot * 100) for name, a, b in segs]
    both = pa_bn[~pa_bn["expiry_day"]].merge(pa_nf[~pa_nf["expiry_day"]], on="day", suffixes=("_b", "_n"))
    cb = (both["15:29_b"] / both["15:00_b"] - 1) * 100
    cn = (both["15:29_n"] / both["15:00_n"] - 1) * 100
    corr = dict(days=len(both), r=float(np.corrcoef(cb, cn)[0, 1]) if len(both) > 2 else np.nan,
                both_fell=int(((cb < 0) & (cn < 0)).sum()), bn_fell=int((cb < 0).sum()), nf_fell=int((cn < 0).sum()))
    return out, years, seg, corr


def sizing(g: pd.DataFrame) -> dict:
    g = g.sort_values("day")
    run = worst_run(g["net"])
    spot = g["spot"].median()
    margin = MARGIN_PCT * LOT * spot
    allin = int(CAPITAL // margin)
    risk = min(allin, int((RISK_LIMIT * CAPITAL) // run)) if run > 0 else allin
    rows = []
    for lab, n in (("risk-managed", risk), ("all-in", allin)):
        rows.append(dict(size=lab, lots=n, margin=n * margin, month=n * g["net"].sum() / MONTHS, run=n * run,
                         run_pct=n * run / CAPITAL * 100, worst_day=n * g["net"].min(),
                         worst_day_pct=n * g["net"].min() / CAPITAL * 100))
    return dict(rows=pd.DataFrame(rows), run_lot=run, margin_lot=margin, spot=spot, months=MONTHS,
                total_lot=g["net"].sum(), first=g["day"].min(), last=g["day"].max())


# ------------------------------------------------------------------------------------------------------- 7. report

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


def tv(t):
    return "n/a" if t is None or not np.isfinite(t) else f"{t:+.2f}"


def h3(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:.3f}"


def cell_name(cell: str, exp: bool) -> str:
    e, x = cell.split("->")
    return f"straddle {e} to {x}, {'expiry' if exp else 'ordinary'} days"


def report(R) -> str:
    C, S, K, V = R["cells"], R["spread"], R["checks"], R["verify"]
    gr = C[C["graded"]].iloc[0]
    passed = gr["gate"] == "PASS"
    Z = R["size"]
    zr = Z["rows"].set_index("size")
    P, PY, SEG, CORR = R["path"], R["path_years"], R["segments"], R["corr"]
    h_ord = S["hmap"][("15:00", False)]
    L = []
    L.append(f"Does BANKNIFTY's at-the-money straddle also fall into the close enough to pay a seller after cost? "
             f"{'YES' if passed else 'NO'}.")
    L.append("")
    if passed:
        rm = zr.loc["risk-managed"]
        L.append(f"On the test capital at the risk-managed size, {int(rm['lots'])} lots of 15, the 15:00-to-15:29 ordinary-day "
                 f"sale would have made about Rs {rm['month']:,.0f} a month in 2020-2024 (worst losing run Rs "
                 f"{rm['run']:,.0f}, {rm['run_pct']:.0f}% of capital); a test of the mechanism only, since BANKNIFTY has had "
                 "no weekly expiry since November 2024.")
    else:
        L.append("Nothing: the graded sale fails its gate, so no monthly figure is claimed; and BANKNIFTY has had no "
                 "weekly expiry since November 2024, so this was a test of the mechanism, not a trade available today.")
    L.append("")
    L.append("# Row 64 - the closing dip on BANKNIFTY, an independent instrument")
    L.append("")
    L.append(para("Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they "
                  "first appear. Every rupee figure is after the discount broker's charges and BANKNIFTY's own measured bid-ask, "
                  "per lot of 15 units unless it says otherwise."))
    L.append("")
    L += R["prose"]
    L.append("")
    L.append("## The rule, as registered (row 64, printed as written)")
    L.append("")
    L.append("```")
    L.append("ROADMAP ROW 64, AS REGISTERED 2026-10-02 BEFORE ANY BANKNIFTY OPTION PRICE OR QUOTE WAS READ (printed as written)")
    L.append(wrap_code(REGISTRATION))
    L.append("")
    L.append(RULES)
    L.append("")
    L.append(AMENDMENT)
    L.append("")
    L.append(SEEN_BEFORE)
    L.append("")
    L.append(LIMITS)
    L.append("```")
    L.append("")
    L += R["sections"]
    return "\n".join(L)


def days_used(res: list) -> dict:
    tr, pa, ck, sk = frames(res)
    g = tr[tr["cell"] == GRADED]
    s = sk[sk["cell"] == GRADED] if len(sk) else sk
    return dict(days=len(res), ordinary=int((~g["expiry_day"]).sum()), expiry=int(g["expiry_day"].sum()),
                no_bar=int((s["why"] != "no strike within 100 points with both legs traded").sum()) if len(s) else 0,
                no_strike=int((s["why"] == "no strike within 100 points with both legs traded").sum()) if len(s) else 0,
                nearest=float(g["nearest"].mean() * 100), path_o=int((~pa["expiry_day"]).sum()),
                path_e=int(pa["expiry_day"].sum()),
                no_bar_days=sorted(s.loc[s["why"] != "no strike within 100 points with both legs traded", "day"]) if len(s) else [])


def d8(x) -> str:
    return pd.Timestamp(x).strftime("%Y-%m-%d")


def why_dropped(days, ck: pd.DataFrame) -> str:
    """Group the dropped days by what the files show: an evening session (first option bar at or after 17:00), a short
    Saturday session, an index file with under 300 bars, or an option file with no bar at the needed minutes."""
    eve, sat, other = [], [], []
    for d in days:
        r = ck[ck["day"] == pd.Timestamp(d)].iloc[0]
        if str(r.get("first_bar", "")) >= "17:00":
            eve.append(d8(d))
        elif pd.Timestamp(d).day_name() == "Saturday" and r["index_bars"] < 300:
            sat.append(d8(d))
        elif r["index_bars"] < 300:
            other.append(f"{d8(d)} (the index file holds only {int(r['index_bars'])} bars that day)")
        else:
            other.append(f"{d8(d)} (its option file, as downloaded, holds only {int(r['minutes'])} minutes, "
                         f"{r.get('first_bar', '?')} to {r.get('last_bar', '?')})")
    out = other[:]
    if eve:
        out.append(f"{len(eve)} one-hour Diwali evening (Muhurat) sessions ({', '.join(eve)})")
    if sat:
        out.append(f"{len(sat)} short Saturday sessions ({', '.join(sat)})")
    return "; ".join(out)


def build_text(R):
    C, S, K, V, SP = R["cells"], R["spread"], R["checks"], R["verify"], R["split"]
    P, PY, SEG, CORR, Z = R["path"], R["path_years"], R["segments"], R["corr"], R["size"]
    U, UN = R["used_bn"], R["used_nf"]
    cell = {(r.cell, r.expiry_day): r for r in C.itertuples()}
    gr = cell[(GRADED, False)]
    passed = gr.gate == "PASS"
    h = S["hmap"]
    ch = S["charged"]
    zr = Z["rows"].set_index("size")
    rm = zr.loc["risk-managed"]
    sp = SP.set_index("group")
    yrs = [str(y) for y in sorted(PY)]
    seg_b = {n: (m, t, s) for n, m, t, s in SEG["bn_o"]}
    seg_n = {n: (m, t, s) for n, m, t, s in SEG["nf_o"]}
    seg_be = {n: (m, t, s) for n, m, t, s in SEG["bn_e"]}
    last = "15:28 to 15:29, the last minute"
    by_year = SP[SP["group"].isin(yrs)]
    calm_lab = "calmer half (range to 15:00 at or below the median)"
    wild_lab = "wilder half (range to 15:00 above the median)"

    prose = [
        para("What was tested. Selling BANKNIFTY's at-the-money straddle (its call plus its put at the strike nearest the "
             "index) at the 15:00 close and buying it back at the 15:29 close, on every ordinary trading day (not a weekly "
             "expiry day) from January 2020 to October 2024, when BANKNIFTY still had weekly expiries. NIFTY's straddle "
             "falls into the close this way (row 60); BANKNIFTY's options are a separate market no test here had used."),
        "",
        para(f"What happened. On {gr.days} ordinary days the sale made Rs {gr.mean:+,.0f} a lot of 15 a day after the discount broker's "
             f"charges and BANKNIFTY's own half-spread (half the gap between the best buying and selling quotes, paid on every "
             f"order; Rs {h[('15:00', False)]:.3f} a unit, measured here), {gr.pct:.2f}% of the straddle's price. Its t-stat, "
             f"the luck-wobble (how many times bigger the result is than the amount chance alone moves it), is {gr.t:+.2f}."),
        "",
        para(f"What it means. Row 64 {'PASSES' if passed else 'FAILS'} its gate of 2. The money has NIFTY's shape: none if "
             "the straddle is bought back at 15:15, none in the same half-hour at 10:30 or 13:00, a third of the fall in the "
             "last minute, every year. So the dip looks market-wide, not a NIFTY quirk; but it was measured on NIFTY's own "
             "days, and no quote yet shows the last minute."),
    ]

    sec = []
    # ---- the checks
    lr = K["lot_runs"]
    lots_txt = "; ".join(f"{int(r.lot)} units {d8(r.first)} to {d8(r.last)}" for r in lr.itertuples())
    rel = K["cont"]
    rl = rel[rel["what"] == "relabel"]["med"]
    ct = rel[rel["what"] != "relabel"]["med"]
    st = K["stamp"]
    rows = [
        ("the files are the ones downloaded", f"{V['md5_files']:,} daily files, {V['md5_bytes']:,} bytes, against "
         "manifest_md5.csv", f"all {V['md5_files'] - len(V['md5_bad']):,} MD5s (a fingerprint of a file's bytes) and "
         "sizes match; none missing, none extra",
         "every file", "yes" if not V["md5_bad"] and not V["missing_on_disk"] and not V["extra_on_disk"] else "NO"),
        ("the quote files cover row 62's versions", f"the {V['gm_files']} (version, date) pairs of row 62's manifest, "
         f"versions v{V['gm_versions'][0]} to v{V['gm_versions'][-1]}", f"all present in the BANKNIFTY manifest "
         f"({V['gm_used']} used, {V['gm_files'] - V['gm_used']} dated on no trading day)", "every pair",
         "yes" if not V["gm_missing"] else "NO"),
        ("BANKNIFTY options at BANKNIFTY's strikes", f"{K['n_files']:,} files", "every symbol is BANKNIFTY + expiry + strike "
         f"+ CE/PE; strike step near the money 100 points on {K['step100']:,}; a median (middle day) {K['n_strikes']:.0f} "
         f"strikes a day "
         f"from {K['strike_lo'] * 100:.0f}% to {K['strike_hi'] * 100:.0f}% of the index", "every symbol; 100-point step",
         "yes" if K["step100"] == K["n_files"] else "NO"),
        ("one expiry, the nearest weekly", f"{K['n_files']:,} files", f"one expiry in each, 0 to 8 days ahead in "
         f"{K['within8']:,}; the earliest expiry of the set in {K['is_earliest']:,}, and in all {K['is_earliest_matched']:,} "
         f"once {len(K['orphan'])} relabelled contracts are matched: their open interest (contracts still open) carries "
         f"over to the next day's label within {rl.max():.1f}%, against {ct.min():.0f}% or more across a real expiry",
         "every file", "yes" if K["is_earliest_matched"] == K["n_files"] and K["within8"] == K["n_files"] else "NO"),
        ("every expiry on its own day", f"{K['own_day_n']} expiries to 2024-10-31", f"{K['own_day_ok']} of "
         f"{K['own_day_n']} held on their own expiry day", "every expiry",
         "yes" if K["own_day_ok"] == K["own_day_n"] else "NO"),
        ("the same contract as the quotes", f"{K['gm_shared']} dates shared with the snapshots, {d8(K['gm_first'])} to "
         f"{d8(K['gm_last'])}", f"the file's expiry is the snapshots' nearest expiry on {K['gm_ok']} of {K['gm_shared']}",
         "every date", "yes" if K["gm_ok"] == K["gm_shared"] else "NO"),
        ("the stamps line up", f"{K['stamp_days']:,} days, each minute 14:30-15:29", f"the index implied by the at-the-money "
         f"pair is a median {st[0]:.1f} points from the index file at the same stamp, {st[-1]:.1f} a minute earlier, "
         f"{st[1]:.1f} a minute later; closest at the same stamp on {K['stamp_best0']:,} days; it sits "
         f"{K['carry_pct']:.2f}% above the index", "closest at the same stamp",
         "yes" if st[0] <= min(st[-1], st[1]) else "NO"),
        ("the lot in force", f"{K['n_files']:,} days of traded quantities", lots_txt, "readable every day",
         "yes" if lr["lot"].notna().all() else "NO"),
    ]
    t1 = pd.DataFrame(rows, columns=["check", "compared", "result", "bar", "passes"])
    sec += ["## The downloads and the checks, before any trade", "",
            para(f"Kept from the first run and re-used, nothing fetched again: the BANKNIFTY options folder "
                 f"(data/options/kaggle_ayushsacri/banknifty_options/, {V['md5_files']:,} files, {V['md5_bytes'] / 1e9:.2f} GB, "
                 f"with its MD5 list), data/options/gmshroff_banknifty_compact.csv.gz ({V['gm_compact_bytes'] / 1e6:.1f} MB, "
                 f"{S['n_rows']:,} quote rows) and data/options/gmshroff_banknifty_manifest.csv (one row per snapshot file)."),
            "",
            block("One row is one check the rules set, run on BANKNIFTY's files before any trade was computed.",
                  [("check", "the question asked of the files"), ("compared", "what was set against what, and how many"),
                   ("result", "what the comparison found"), ("bar", "the mark it had to reach"),
                   ("passes", "yes or NO")], t1,
                  "the files are the downloaded ones and hold BANKNIFTY's nearest weekly options at every minute the index "
                  "file has, stamped the same way; the lot was 20, then 25, then 15 units.",
                  "the five files that hold an older label are 2023-06-23, 06-26 and 06-27 (the June 2023 monthly, labelled "
                  "29 June, which the 28 June file labels 28 June) and 2023-09-01 and 09-07 (a 7 September label that later "
                  "files give as 6 September, the week the data's expiries move from Thursdays to Wednesdays)."),
            ""]

    # ---- the tie-out
    T = R["tie"]
    sec += ["## The NIFTY tie-out: is this the discovery peek's method?", "",
            block("One row is one number the discovery peek (60_peek_close_dip.py) printed on the NIFTY chains, 2020-01 to "
                  "2024-10, against the same number from this file's code on the same chains; path figures are price "
                  "changes, not trades.",
                  [("figure", "which number; ordinary days are days that are not a weekly expiry day"),
                   ("the peek (NOTES.md)", "the number as NOTES.md quotes it, rounded as printed"),
                   ("this file", "the same number from this file's code"),
                   ("same", "yes if the two agree to the printed rounding")], T,
                  f"all {int((T['same'] == 'yes').sum())} of {len(T)} figures are reproduced exactly, so the BANKNIFTY "
                  "numbers below come from the code that found NIFTY's dip, changed only in its folder, index and lot."),
            ""]

    # ---- the spread
    def srow(lab, d, charged):
        return (lab, d["days"], f"{d['snapshots']:,}", h3(d["med"]), h3(d["call"]), h3(d["put"]), h3(d["p90"]),
                f"{d['pct']:.2f}", f"{d['mid']:,.0f}", charged)
    wk, mo = S["era_days"]["weekly"], S["era_days"]["monthly"]
    rows = [srow("15:00-15:30, ordinary days (the registered figure)", ch[("15:00", "ordinary")], "yes, graded cell"),
            srow("15:00-15:30, expiry days", ch[("15:00", "expiry")], "yes"),
            srow("10:30-11:00, ordinary days", ch[("10:30", "ordinary")], "yes"),
            srow("10:30-11:00, expiry days", ch[("10:30", "expiry")], "yes"),
            srow("13:00-13:30, ordinary days", ch[("13:00", "ordinary")], "yes"),
            srow("13:00-13:30, expiry days", ch[("13:00", "expiry")], "yes"),
            srow("beside: 15:00-15:30, ordinary days, monthly era", S["beside"]["monthly"], "no"),
            srow("beside: 15:00-15:30, ordinary days, both eras pooled", S["beside"]["pooled"], "no")]
    t2 = pd.DataFrame(rows, columns=["half-hour and kind of day", "days", "snapshots", "median half-spread, Rs",
                                     "call, Rs", "put, Rs", "90th percentile, Rs", "spread, % of mid-quote",
                                     "at-the-money option's mid-quote, Rs", "charged"])
    fl = S["flags"]
    bv = S["by_version"]
    bvw = bv[bv["era"] == "weekly"]
    t3 = pd.DataFrame([(f"v{r.version}", f"{d8(r.first)} to {d8(r.last)}", r.era, r.days, h3(r.ord_med), r.exp_days,
                        h3(r.exp_med), f"{r.mid:,.0f}" if np.isfinite(r.mid) else "n/a") for r in bv.itertuples()],
                      columns=["version", "dates", "era", "days", "ordinary days, 15:00-15:30, Rs", "expiry days",
                               "expiry days, 15:00-15:30, Rs", "at-the-money option's mid-quote, Rs"])
    sec += ["## BANKNIFTY's own bid-ask, measured on NSE's quotes", "",
            para(f"The snapshots are NSE's option-chain page saved about once a minute (row 62's source), here its BANKNIFTY "
                 f"files: {len(S['days'])} trading days, {len(wk)} in the weekly era ({d8(wk[0])} to {d8(wk[-1])}) and "
                 f"{len(mo)} in the monthly era ({d8(mo[0])} to {d8(mo[-1])}), after dropping {', '.join(d8(x) for x in S['special'])} "
                 f"(a Diwali evening session). Of {sum(fl.values()):,} snapshots, {fl.get('kept', 0):,} were kept; "
                 f"{fl.get('stale', 0):,} repeated the one before, {fl.get('out of order', 0):,} carried older data, "
                 f"{fl.get('outside the session', 0) + fl.get('not live', 0):,} fell outside the session or were not live."),
            "",
            block("One row is one half-hour and kind of day; each cell pools the at-the-money call and put of the nearest "
                  "expiry over every kept snapshot in it. The first six rows are weekly-era days, the ones charged.",
                  [("half-hour and kind of day", "clock time on the snapshot's stamp, and ordinary (1 or more trading days "
                    "before expiry) or expiry day"),
                   ("days", "trading days with a snapshot in that half-hour"),
                   ("snapshots", "kept snapshots measured"),
                   ("median half-spread, Rs", "the middle half-spread, (ask - bid) / 2, call and put pooled, rupees a unit"),
                   ("call, Rs", "the call's median half-spread, rupees a unit"),
                   ("put, Rs", "the put's median half-spread, rupees a unit"),
                   ("90th percentile, Rs", "the half-spread only 1 quote in 10 exceeds, rupees a unit"),
                   ("spread, % of mid-quote", "the middle full spread as a percent of the mid-quote, the halfway price"),
                   ("at-the-money option's mid-quote, Rs", "the middle price of one at-the-money option, rupees a unit, "
                    "for scale"),
                   ("charged", "whether the trades below pay it")], t2,
                  f"BANKNIFTY's registered figure, at the money on ordinary days at 15:00-15:30, is Rs "
                  f"{ch[('15:00', 'ordinary')]['med']:.3f} a unit, more than twice NIFTY's Rs 0.10 in rupees (row 62) and "
                  f"about the same share of the price ({ch[('15:00', 'ordinary')]['pct']:.2f}% of the mid-quote, NIFTY "
                  "0.19-0.20%).",
                  f"the monthly-era options, after the weeklies ended, quote a median Rs {S['beside']['monthly']['med']:.3f}, "
                  f"but they are monthly contracts with weeks left to run, priced near Rs "
                  f"{S['beside']['monthly']['mid']:,.0f} a unit, not the weekly the trade sold, so they are shown and not "
                  "charged."),
            "",
            block("One row is one Kaggle version of the snapshots, about a week of files, in calendar order.",
                  [("version", "the Kaggle version"), ("dates", "its first and last trading day"),
                   ("era", "weekly if its files list two expiries at most 8 days apart, else monthly"),
                   ("days", "trading days in it"),
                   ("ordinary days, 15:00-15:30, Rs", "median at-the-money half-spread at the close on ordinary days, "
                    "rupees a unit"),
                   ("expiry days", "expiry days in it"),
                   ("expiry days, 15:00-15:30, Rs", "the same on expiry days, rupees a unit"),
                   ("at-the-money option's mid-quote, Rs", "middle price of one at-the-money option at the close on "
                    "ordinary days, rupees a unit")], t3,
                  f"in the weekly era the close's half-spread stays between Rs {bvw['ord_med'].min():.3f} and Rs "
                  f"{bvw['ord_med'].max():.3f} in every version, wider when the option is dearer.",
                  "on expiry days at the close the option is nearly worthless and the half-spread is one tick, Rs 0.025, "
                  "in most weeks."),
            ""]

    # ---- days used
    t4 = pd.DataFrame([("BANKNIFTY, 2020-01 to 2024-10 (graded)", U["days"], U["ordinary"], U["expiry"], U["no_bar"],
                        U["no_strike"], f"{U['nearest']:.1f}%"),
                       ("NIFTY, the same years (the tie-out, in-sample)", UN["days"], UN["ordinary"], UN["expiry"],
                        UN["no_bar"], UN["no_strike"], f"{UN['nearest']:.1f}%")],
                      columns=["sample", "trading days", "15:00 straddle sales: ordinary days",
                               "15:00 straddle sales: expiry days", "days dropped: no bar at 15:00 or 15:29",
                               "days dropped: no strike with both legs traded", "strike was the nearest listed"])
    sec += ["## The days used", "",
            block("One row is one instrument's sample, counted for the 15:00-to-15:29 sale.",
                  [("sample", "which instrument and years"), ("trading days", "days with an option-chain file"),
                   ("15:00 straddle sales: ordinary days", "days traded that are not a weekly expiry day"),
                   ("15:00 straddle sales: expiry days", "days on which the contract expired"),
                   ("days dropped: no bar at 15:00 or 15:29", "special sessions and short days with no index or option "
                    "bar at a needed minute"),
                   ("days dropped: no strike with both legs traded", "days with no strike within 100 points whose call and "
                    "put both traded at 15:00 and 15:29"),
                   ("strike was the nearest listed", "share of trades whose strike was the listed strike nearest the "
                    "index")], t4,
                  f"BANKNIFTY gives {U['ordinary']} ordinary and {U['expiry']} expiry days, the same counts as NIFTY, and "
                  f"its strike is the nearest listed one on {U['nearest']:.1f}% of trades.",
                  f"the {U['no_bar']} days dropped are {why_dropped(U['no_bar_days'], R['ck'])}."),
            ""]

    # ---- the grade
    def crow(c, exp):
        r = cell[(c, exp)]
        lab = cell_name(c, exp) + (" (THE GRADED CELL)" if r.graded else "")
        be = f"{r.be:.2f}" if r.be > 0 else "none: loses with no spread"
        return (lab, r.days, h3(r.h), rs(r.mean), pc(r.pct), tv(r.t), f"{r.won} of {r.days}", be, r.gate)
    order = [(GRADED, False), (GRADED, True), ("15:00->15:15", False), ("15:00->15:15", True),
             ("10:30->10:59", False), ("10:30->10:59", True), ("13:00->13:29", False), ("13:00->13:29", True)]
    t5 = pd.DataFrame([crow(c, e) for c, e in order],
                      columns=["trade", "days", "half-spread charged, Rs a unit", "Rs a lot of 15 a day after cost",
                               "% of the straddle after cost", "luck-wobbles", "days that made money",
                               "break-even half-spread, Rs", "gate"])
    c15, c1030, c1300 = cell[("15:00->15:15", False)], cell[("10:30->10:59", False)], cell[("13:00->13:29", False)]
    lr15 = K["lot_runs"].iloc[-1]
    sec += ["## The grade, and the same sale at other times", "",
            para(f"Why a lot of 15: it is the lot in force for the last stretch of weekly expiries in this data (from "
                 f"{d8(lr15['first'])}, read from the traded quantities). The discount broker's charges and the spread both scale "
                 "with units, so the 25-unit lot of 2020-2023 would earn exactly 25/15 of every rupee figure; the percent "
                 "column needs no lot at all."),
            "",
            block("One row is one trade, a lot of 15 units of the call and of the put, after the discount broker's charges and "
                  "BANKNIFTY's measured half-spread on every leg each way; only the first row is graded.",
                  [("trade", "which sale, entry and exit closes, and which days"),
                   ("days", "days traded"),
                   ("half-spread charged, Rs a unit", "BANKNIFTY's measured median for that half-hour and kind of day, "
                    "paid on each leg on entry and on exit"),
                   ("Rs a lot of 15 a day after cost", "average profit a day after charges and the half-spread, rupees a "
                    "lot of 15"),
                   ("% of the straddle after cost", "the same as a percent of the straddle's sale value, averaged over "
                    "days"),
                   ("luck-wobbles", "its t-stat; the gate needs above 2 on the graded row"),
                   ("days that made money", "days with a profit after cost"),
                   ("break-even half-spread, Rs", "the break-even spread: the one half-spread, paid on every leg in and "
                    "out, at which the average profit would be zero, rupees a unit"),
                   ("gate", "PASS or fail on the registered gate; the other rows are not graded")], t5,
                  f"the 15:00-to-15:29 sale on ordinary days clears the gate: Rs {gr.mean:+,.0f} a lot a day after cost "
                  f"({gr.t:+.2f} luck-wobbles), and it would still break even at a half-spread of Rs {gr.be:.2f}, against "
                  f"the Rs {gr.h:.3f} measured." if passed else
                  f"the 15:00-to-15:29 sale on ordinary days misses the gate: Rs {gr.mean:+,.0f} a lot a day after cost "
                  f"({gr.t:+.2f} luck-wobbles).",
                  f"on ordinary days only the sale held to 15:29 makes money: bought back at 15:15 it makes Rs "
                  f"{c15.mean:+,.0f} ({c15.t:+.2f}), and the same 29 minutes from 10:30 or 13:00 make Rs {c1030.mean:+,.0f} "
                  f"and Rs {c1300.mean:+,.0f}, so the fall belongs to the last quarter-hour, as on NIFTY."),
            ""]

    # ---- calmer half and by year
    t6 = pd.DataFrame([(r.group, r.days, rs(r.mean), pc(r.pct), tv(r.t), f"{r.won} of {r.days}", f"{r.prem:,.0f}",
                        f"{r.calm:.2f}%", f"{r.spot:,.0f}") for r in SP.itertuples()],
                      columns=["group of days", "days", "Rs a lot of 15 a day after cost", "% of the straddle after cost",
                               "luck-wobbles", "days that made money", "straddle at 15:00, Rs a lot",
                               "index range to 15:00", "index at 15:00"])
    yb = by_year.sort_values("t")
    sec += ["## Is it luck? The calmer half of days, and each year", "",
            block("One row is one group of the graded days (ordinary days, sold at 15:00, bought back at 15:29), after "
                  "cost; the calmer half is the days whose index range up to 15:00 was at or below the middle day's.",
                  [("group of days", "which days"), ("days", "how many days"),
                   ("Rs a lot of 15 a day after cost", "average profit a day, rupees a lot of 15"),
                   ("% of the straddle after cost", "the same as a percent of the straddle's sale value"),
                   ("luck-wobbles", "its t-stat"), ("days that made money", "days with a profit after cost"),
                   ("straddle at 15:00, Rs a lot", "median sale value of the straddle, rupees a lot of 15"),
                   ("index range to 15:00", "median of the day's high minus low from 09:15 to 15:00, as a percent of the "
                    "15:00 index, known at the moment of sale"),
                   ("index at 15:00", "median BANKNIFTY level at 15:00, points")], t6,
                  f"the sale makes money after cost in both halves and in every year, more than 2 luck-wobbles in each: "
                  f"the weakest year is {yb.iloc[0]['group']} ({yb.iloc[0]['t']:+.2f}), the strongest "
                  f"{yb.iloc[-1]['group']} ({yb.iloc[-1]['t']:+.2f})." if (SP["t"] > 2).all() else
                  "the luck-wobble is not above 2 in every group: see the rows.",
                  f"the rupee figures grow with BANKNIFTY's level (about {by_year['spot'].iloc[0]:,.0f} in "
                  f"{by_year['group'].iloc[0]}, {by_year['spot'].iloc[-1]:,.0f} in {by_year['group'].iloc[-1]}); as a percent "
                  f"of the straddle the years run from {by_year['pct'].min():.2f}% to {by_year['pct'].max():.2f}%, and the "
                  f"calmer half keeps {sp.loc[calm_lab, 'pct']:.2f}% against the wilder half's {sp.loc[wild_lab, 'pct']:.2f}%."),
            ""]

    # ---- the path
    def prow(m):
        return (m, rs(P["bn_o"]["rs"][m]), pc(P["bn_o"]["pct"][m]), pc(P["bn_e"]["pct"][m]), pc(P["nf_o"]["pct"][m]),
                pc(P["nf_e"]["pct"][m]))
    rows = [prow(m) for m in MARKS[1:]]
    rows.append(("step 15:20 to 15:25", rs(P["bn_o"]["step2025_rs"]), pc(P["bn_o"]["step2025_pct"]),
                 pc(P["bn_e"]["step2025_pct"]), pc(P["nf_o"]["step2025_pct"]), pc(P["nf_e"]["step2025_pct"])))
    rows.append(("step 15:28 to 15:29 (the last minute)", rs(P["bn_o"]["step_rs"]), pc(P["bn_o"]["step_pct"]),
                 pc(P["bn_e"]["step_pct"]), pc(P["nf_o"]["step_pct"]), pc(P["nf_e"]["step_pct"])))
    rows.append(("days with a price at every mark", P["bn_o"]["n"], P["bn_o"]["n"], P["bn_e"]["n"], P["nf_o"]["n"],
                 P["nf_e"]["n"]))
    t7 = pd.DataFrame(rows, columns=["minute", "BANKNIFTY, ordinary days, Rs a lot of 15", "BANKNIFTY, ordinary days, %",
                                     "BANKNIFTY, expiry days, %", "NIFTY, ordinary days, %", "NIFTY, expiry days, %"])
    segs = ["15:00 to 15:15", "15:15 to 15:28", last, "15:00 to 15:29, all of it"]
    t8 = pd.DataFrame([(s_, pc(seg_b[s_][0]), tv(seg_b[s_][1]), f"{seg_b[s_][2]:.0f}%", pc(seg_n[s_][0]),
                        tv(seg_n[s_][1]), f"{seg_n[s_][2]:.0f}%") for s_ in segs],
                      columns=["stretch", "BANKNIFTY: average change", "BANKNIFTY: luck-wobbles",
                               "BANKNIFTY: share of the fall", "NIFTY: average change", "NIFTY: luck-wobbles",
                               "NIFTY: share of the fall"])
    rows = [(m, *[pc(PY[int(y)]["pct"][m]) for y in yrs]) for m in MARKS[1:]]
    rows.append(("step 15:28 to 15:29 (the last minute)", *[pc(PY[int(y)]["step_pct"]) for y in yrs]))
    rows.append(("straddle at 15:00, Rs a lot of 15", *[f"{PY[int(y)]['prem']:,.0f}" for y in yrs]))
    rows.append(("days", *[PY[int(y)]["n"] for y in yrs]))
    t9 = pd.DataFrame(rows, columns=["minute"] + yrs)
    steps_y = [PY[int(y)]["step_pct"] for y in yrs]
    falls_y = [PY[int(y)]["pct"]["15:29"] for y in yrs]
    sec += ["## The minute path of the 15:00 straddle (descriptive, a price path, not a trade)", "",
            block("One row is one minute after 15:00 (or one step between two minutes); each column is one instrument and "
                  "kind of day, with the strike fixed at 15:00.",
                  [("minute", "the minute whose close is compared with the 15:00 close; the step rows compare two minutes"),
                   ("BANKNIFTY, ordinary days, Rs a lot of 15", "median (the middle day's value) change in the straddle's "
                    "value from 15:00, rupees a lot of 15; a price path, so no cost"),
                   ("BANKNIFTY, ordinary days, %", "the same as a percent of the 15:00 value, median"),
                   ("BANKNIFTY, expiry days, %", "the same on expiry days, percent"),
                   ("NIFTY, ordinary days, %", "NIFTY's straddle on the same years, the same code, percent"),
                   ("NIFTY, expiry days, %", "the same on NIFTY's expiry days, percent")], t7,
                  f"BANKNIFTY's straddle follows NIFTY's path: a median {P['bn_o']['pct']['15:29']:+.2f}% by 15:29 against "
                  f"NIFTY's {P['nf_o']['pct']['15:29']:+.2f}%, the same dip at 15:25 and partial rebound at 15:27, and a "
                  f"last-minute step of {P['bn_o']['step_pct']:+.2f}% against {P['nf_o']['step_pct']:+.2f}%.",
                  f"on expiry days the straddle loses a median {-P['bn_e']['pct']['15:29']:.0f}% of its value by 15:29 on "
                  f"BANKNIFTY and {-P['nf_e']['pct']['15:29']:.0f}% on NIFTY, nearly all of it before 15:25 and almost none "
                  "in the last minute."),
            "",
            block("One row is one stretch of the half-hour after 15:00 on ordinary days; the change is the straddle's, as "
                  "a percent of its 15:00 value, averaged over days, so the first three stretches add up to the last row.",
                  [("stretch", "from which minute's close to which"),
                   ("BANKNIFTY: average change", "average change over the stretch, percent of the 15:00 straddle"),
                   ("BANKNIFTY: luck-wobbles", "that average's t-stat"),
                   ("BANKNIFTY: share of the fall", "that stretch's part of the whole 15:00-to-15:29 average change"),
                   ("NIFTY: average change", "the same for NIFTY, the same years and code"),
                   ("NIFTY: luck-wobbles", "its t-stat"), ("NIFTY: share of the fall", "its share")], t8,
                  f"the drop sits in the last minute on both: the last minute alone carries {seg_b[last][2]:.0f}% of "
                  f"BANKNIFTY's average fall ({seg_b[last][1]:+.2f} luck-wobbles) and {seg_n[last][2]:.0f}% of NIFTY's.",
                  f"the first quarter-hour, half of the time, carries {seg_b['15:00 to 15:15'][2]:.0f}% of BANKNIFTY's fall "
                  f"and {seg_n['15:00 to 15:15'][2]:.0f}% of NIFTY's, while the last minute carries about a third; on "
                  f"BANKNIFTY's expiry days the last minute holds only {seg_be[last][2]:.1f}%."),
            "",
            block("One row is one minute after 15:00 on BANKNIFTY's ordinary days; each column is one year.",
                  [("minute", "the minute whose close is compared with the 15:00 close, or the last-minute step"),
                   *[(y, f"{y}'s median change from 15:00, percent of the straddle; then its median 15:00 straddle, "
                     "rupees a lot of 15, and its days") for y in yrs]], t9,
                  f"in every year the median straddle ends the half-hour {-max(falls_y):.2f}% to {-min(falls_y):.2f}% below "
                  f"its 15:00 value, and every year's last minute takes {-max(steps_y):.2f}% to {-min(steps_y):.2f}% off it."
                  if max(falls_y) < 0 and max(steps_y) < 0 else "not every year falls: see the columns.",
                  "2020's straddle stood above its 15:00 value as late as 15:20 and still ended the half-hour down." if
                  PY[2020]["pct"]["15:20"] > 0 else None),
            ""]

    # ---- worth on the test capital
    t10 = pd.DataFrame([(f"straddle 15:00 to 15:29, ordinary days, {k}", int(r["lots"]), f"{r['margin']:,.0f}",
                         rs(r["month"]), f"{-r['run']:,.0f}", f"{r['run_pct']:.1f}%", f"{r['worst_day']:,.0f}")
                        for k, r in zr.iterrows()],
                       columns=["trade and size", "lots of 15", "margin needed, Rs", "profit per month, Rs",
                                "worst losing run, Rs", "worst losing run, % of capital", "worst single day, Rs"])
    sec += ["## What this would have been worth on the test capital", "",
            block("One row is the graded trade at one position size on the test capital, in lots of 15 units. Risk-managed is the "
                  "most lots whose worst losing run stays at or under 20% of capital; all-in is the most the margin allows.",
                  [("trade and size", "which trade, at which of the two sizes"), ("lots of 15", "how many lots"),
                   ("margin needed, Rs", "the deposit blocked for that many lots, at 13% of the contract value"),
                   ("profit per month, Rs", "total profit after cost over 2020-01 to 2024-10, divided by its 58 months"),
                   ("worst losing run, Rs", "the drawdown: the largest fall from a high point of the running total to a "
                    "later low, 2020-01 to 2024-10 in date order"),
                   ("worst losing run, % of capital", "the same as a share of the test capital"),
                   ("worst single day, Rs", "the largest one-day loss at that size")], t10,
                  f"at {int(rm['lots'])} lots the sale would have made about Rs {rm['month']:,.0f} a month over 2020-2024, "
                  f"with a worst losing run of Rs {rm['run']:,.0f} ({rm['run_pct']:.0f}% of capital).",
                  "the margin binds first, so the two sizes are the same number of lots." if
                  zr.loc["risk-managed", "lots"] == zr.loc["all-in", "lots"] else None),
            "",
            para(f"The margin is an assumption: 13% of the contract value (15 units x the median 15:00 index, "
                 f"{Z['spot']:,.0f}, so Rs {Z['margin_lot']:,.0f} a lot), NIFTY's ratio for a short at-the-money straddle on "
                 "18 September 2026 (row 50's report, Source: Web - marketcalls.in, validate before quoting). BANKNIFTY's own "
                 "margin was not looked up, and a broker can block more."),
            "",
            para("BANKNIFTY has had no weekly expiry since November 2024, so none of this can be traded today. It is a test "
                 "of the mechanism behind NIFTY's closing dip, not a trade."),
            ""]

    # ---- verdict and take-aways
    sec += ["## Verdict", "",
            para(f"Row 64 asked whether selling BANKNIFTY's at-the-money straddle at the 15:00 close and buying it back at "
                 f"the 15:29 close made money on ordinary days after cost by more than 2 luck-wobbles. It made Rs "
                 f"{gr.mean:+,.0f} a lot of 15 a day over {gr.days} days, {gr.t:+.2f} luck-wobbles, so it "
                 f"{'passes' if passed else 'fails'}."),
            "",
            para("Is the closing dip market-wide or a NIFTY quirk? Market-wide, on this evidence: a separate option market "
                 "falls by the same share of its price, at the same minutes, every year. Two things it cannot say: the days "
                 f"are NIFTY's own (the two straddles' daily changes correlate {CORR['r']:.2f}, where 1 is lockstep and 0 is "
                 "unrelated), and no quote here shows the last minute."),
            "",
            para("One check NIFTY had and BANKNIFTY lacks: on the same Kaggle source, NIFTY's 15:29 close matched NSE's final "
                 "trade on 55% of 2024's contract-days and came within 1% on 79% (row 60). BANKNIFTY's could not be checked, "
                 "since no NSE file may be read here, and the pass leans on that 15:29 bar."),
            "",
            "## The three things to take away", "",
            para(f"1. BANKNIFTY's straddle falls into the close too. Sold at 15:00 and bought back at 15:29 on ordinary "
                 f"days it made Rs {gr.mean:+,.0f} a lot of 15 a day after cost ({gr.t:+.2f} luck-wobbles, {gr.pct:.2f}% of "
                 f"the straddle), in every year and on calm and wild days alike."),
            "",
            para(f"2. It is NIFTY's dip in shape: no money if bought back at 15:15 or in the same half-hour at 10:30 or "
                 f"13:00, a median "
                 f"{P['bn_o']['pct']['15:29']:+.1f}% by 15:29 against NIFTY's {P['nf_o']['pct']['15:29']:+.1f}%, about a third "
                 "of it in the last minute. That fits intraday positions closing before the bell; it does not prove it."),
            "",
            para("3. It is a test of the mechanism, not a trade: BANKNIFTY's weeklies ended in November 2024, both "
                 "instruments were measured on the same days, and the last minute's quotes are still unseen. The live "
                 "15:29 bid-ask log (results/close_spread_log.csv) remains the check for NIFTY."),
            ]
    return prose, sec


# --------------------------------------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--cache", type=str, default=None)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    ap.add_argument("--tieout-only", action="store_true")
    a = ap.parse_args()
    cache = Path(a.cache) if a.cache else None

    line = [ln for ln in ROADMAP.read_text().splitlines() if ln.startswith("| 64 |")]
    registered = lambda x: x.strip().split(" | ")[:-2]            # every column but the result and the status
    assert line and registered(line[0]) == registered(REGISTRATION), "roadmap row 64's registration has changed"

    t0 = time.time()
    V = verify_downloads()
    print(f"1. MD5: {V['md5_files']} files listed, {len(V['md5_bad'])} failing, {V['md5_bytes']:,} bytes; "
          f"on disk not listed {len(V['extra_on_disk'])}, listed not on disk {len(V['missing_on_disk'])}; gmshroff "
          f"BANKNIFTY manifest {V['gm_files']} files ({V['gm_used']} used), (version, date) of the NIFTY manifest "
          f"missing {len(V['gm_missing'])}, extra {len(V['gm_extra'])}  [{time.time() - t0:.0f}s]", flush=True)
    assert not V["md5_bad"] and not V["missing_on_disk"] and not V["gm_missing"], "a download check failed"

    print("2. NIFTY tie-out (the peek's method on the NIFTY chains)", flush=True)
    res_nf = extract("NIFTY", cache, a.workers)
    T = tieout(res_nf)
    print(T.to_string(index=False))
    if (T["same"] != "yes").any():
        print("TIE-OUT FAILED: the code does not reproduce the peek; stopping before any BANKNIFTY figure is read.")
        return 1
    if a.tieout_only:
        return 0

    print("3. BANKNIFTY: the per-day extraction, the quote measurement and the checks", flush=True)
    res_bn = extract("BANKNIFTY", cache, a.workers)
    S = measure_spread()
    tr_bn, pa_bn, ck_bn, sk_bn = frames(res_bn)
    K = checks(res_bn, ck_bn, S["gm_nearest"])
    print(f"   files {K['n_files']}: one expiry {K['one_expiry']}, within 8 days {K['within8']}, earliest expiry "
          f"{K['is_earliest']} (after matching relabels {K['is_earliest_matched']}; not earliest: "
          f"{[d8(x) for x in K['not_earliest']]}; matched {({d8(k_): d8(v_) for k_, v_ in K['alias'].items()})})\n"
          f"{K['cont'].to_string()}\n"
          f"   own expiry day {K['own_day_ok']}/{K['own_day_n']}, gmshroff nearest = file expiry "
          f"{K['gm_ok']}/{K['gm_shared']}, strike step 100 on {K['step100']} {K['step_values']}; stamp gaps "
          f"{ {k: round(v, 2) for k, v in K['stamp'].items()} } best at 0 on {K['stamp_best0']}/{K['stamp_days']}; "
          f"carry {K['carry_pct']:.3f}%; strikes {K['strike_lo']:.2f}-{K['strike_hi']:.2f} of the index", flush=True)
    print(K["lot_runs"].to_string())
    ok = (K["one_expiry"] == K["n_files"] and K["within8"] == K["n_files"] and K["is_earliest_matched"] == K["n_files"]
          and K["own_day_ok"] == K["own_day_n"] and K["gm_ok"] == K["gm_shared"] and K["step100"] == K["n_files"]
          and K["stamp"][0] <= min(K["stamp"][-1], K["stamp"][1]))
    print(f"   checks pass: {ok}")
    print(f"   spread: rows {S['n_rows']:,} (duplicates {S['n_dup']}), special sessions {S['special']}, flags "
          f"{S['flags']}, underlying/index {S['und_ratio']:.4f} on {S['und_n']:,} snapshots, strike step {S['step_mode']}")
    for key_, v in S["charged"].items():
        print(f"   h {key_}: {v}")
    for key_, v in S["beside"].items():
        print(f"   beside {key_}: {v}")
    print(S["by_version"].to_string())

    tr = price(tr_bn, LOT, S["hmap"])
    C = cell_table(tr)
    print(C.to_string())
    g = tr[(tr["cell"] == GRADED) & ~tr["expiry_day"]]
    SP, calm_med = split_table(g)
    print(SP.to_string())
    _, pa_nf, _, _ = frames(res_nf)
    P, PY, SEG, CORR = path_tables(pa_bn, pa_nf)
    for k_, v in P.items():
        print(k_, v["n"], v["rs"].round(0).to_dict(), v["pct"].round(2).to_dict(), round(v["step_rs"]), round(v["step_pct"], 3))
    for y, v in PY.items():
        print(y, v["n"], v["pct"].round(2).to_dict(), round(v["step_pct"], 3), round(v["prem"]))
    for k_, v in SEG.items():
        print(k_, [(n_, round(m_, 3), round(t_, 2), round(s_, 1)) for n_, m_, t_, s_ in v])
    print(CORR)
    Z = sizing(g)
    print(Z["rows"].to_string(), Z["run_lot"], Z["margin_lot"], Z["spot"], Z["total_lot"])
    R = dict(verify=V, tie=T, checks=K, spread=S, trades=tr, cells=C, split=SP, calm_med=calm_med, path=P,
             path_years=PY, segments=SEG, corr=CORR, size=Z, skips=sk_bn, ck=ck_bn, pa_bn=pa_bn, pa_nf=pa_nf,
             used_bn=days_used(res_bn), used_nf=days_used(res_nf), checks_ok=ok)
    print(f"   days used: BANKNIFTY {R['used_bn']}; NIFTY {R['used_nf']}")
    assert ok, "a check before the trades failed; see above"
    if cache is not None:
        with open(cache / "row64_results.pkl", "wb") as fh:
            pickle.dump(R, fh)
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
