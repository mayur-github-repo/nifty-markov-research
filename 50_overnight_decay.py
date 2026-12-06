"""
Step 50 - sell NIFTY options at the close, buy them back next morning: does the overnight decay pay, on REAL prices?

WHY THIS FILE EXISTS
The owner bought NIFTY calls that were in profit during the day. Next morning, with the index at the same level, the
premiums had fallen so far that his loss was five times the day's profit. His reading: the roughly 18 hours from the
close to the next open carry heavy time decay, so the trade is to SELL at the close, under some condition, and let the
premium fall; for example, if the last leg of the day was up, sell that up move (the call) at the close. The literature
says much the same about US options (sellers earn overnight, not intraday). This file measures it on NSE's own traded
prices for every trading day since February 2019, and builds the shared daily option panel other rows reuse.

ROADMAP ROW 50, AS REGISTERED 2026-10-01 BEFORE ITS DATA WAS READ (printed in the report as written)
| 50 | SELL OPTIONS AT THE CLOSE, BUY BACK NEXT MORNING (the user's own observation, 2026-10-01: a profitable call
lost five times as much overnight with the index unchanged) | at day t's close sell the at-the-money straddle, the
call alone and the put alone, strike nearest the 15:29 minute close (the official 30-minute average only where no
minute data exists, flagged); buy back at t+1's traded OPEN, which is conservative for a seller because the open can
be rich. HIS RULE: if the last hour rose (15:29 vs 14:29), sell the call; if it fell, sell the put; CONTROL: the
opposite. Nights kept separate: ordinary, weekend and holiday (more than one calendar day), and the night into expiry
day. Contrast arm: the same straddle sold at t's open and bought at t's close, to test the literature's claim that
option sellers earn overnight, not intraday | NSE F&O bhavcopy for every trading day since Feb 2019 (one fetcher
only; pre-expiry days fetched first), traded contracts only; 1-minute index for the strike and the last-hour rule to
2026-05-15; the 242-day one-minute option workbook for buybacks at 09:16, 09:20 and 09:30 and to measure how rich the
open is on ordinary days | TRAIN Feb 2019 to 2023, TEST 2024 on | The discount broker charges from costs.py plus a Rs 0.50 per
leg per side half-spread | TEST profit per night after cost above zero with t above 2 for the unconditional straddle
bought back at the open, OR his rule beating its control by more than 2 luck-wobbles; AND the worst night at the
risk-managed size no worse than 20% of the test capital | not run | PROPOSED |

THE RULE (expands row 50; written before any panel data was read; this block is printed in the report as written)
    panel      every NSE trading day from 2019-02-01 to the latest published day: the days of data/NIFTY 50_day.csv,
               then those of data/NIFTY 50_yahoo_daily.csv after it ends. NSE F&O bhavcopy for each, fetched with
               file 45's own functions (url_for, download, parse: legacy file before 2024-01-02, UDiFF from
               2024-01-02, browser User-Agent, a visit to www.nseindia.com for cookies, 1.5 to 3 seconds between days,
               up to three retries with longer pauses). Kept: NIFTY index options expiring 0 to 30 calendar days after
               the trade date, strike within 8% of that day's NIFTY close, traded or not, with the columns of the
               existing chain files. Stored as data/options/nifty_daily_panel.csv.gz (pyarrow is not installed). Raw
               zips deleted. Order: first every trading day before a weekly expiry (file 36's weekly calendar,
               corrected by the expiry dates NSE itself printed in the row 45 and 48 extracts), then the other days,
               test half first. The marker data/options/_panel_preexpiry_done is written when the pre-expiry days are
               on disk.
    nights     every pair of consecutive panel days (t, t+1). Three types, never pooled in a table without a row
               for each: INTO EXPIRY (the contract sold expires on t+1, whatever the calendar gap); WEEKEND/HOLIDAY
               (more than one calendar day from t to t+1, not into expiry); ORDINARY (the rest; a night that starts
               ON an expiry day sells next week's contract and is ordinary or weekend). A night touching a short
               special session (a day whose one-minute data, the minute file or the workbook where the file has
               ended, has fewer than 300 bars or no 15:29 bar: Muhurat and Saturday test sessions) is dropped and
               counted; the nights either side of it are both lost, never joined into one longer night. Nights
               entered before NIFTY weekly options began (2019-02-11) are dropped and counted.
    contract   the nearest weekly NIFTY expiry listed on day t that is not day t itself.
    strike     K0 = the strike of that expiry listed on day t nearest the index's 15:29 one-minute close: from
               data/NIFTY 50_minute.csv where it has a 15:29 bar (to 2026-05-14), else the Spot_1min sheet of
               data/options/nifty_1y_1min.xlsx (to 2026-06-30), else NSE's official close (the underlying price
               printed in the UDiFF file), flagged. Ties go to the lower strike.
    THE TRAP   NSE prints a theoretical price for untraded strikes. A leg qualifies only if it traded on BOTH days
               (contracts > 0 on t and on t+1) and shows a close above 0 on t and an open above 0 on t+1. A strike
               qualifies only if BOTH its call and its put qualify. ONE strike per night serves all three arms (the
               straddle, the call alone, the put alone), so his rule and its control are the two legs of the same
               straddle: K0 if it qualifies, else the nearest qualifying strike within 100 points of K0 (ties to the
               strike nearer the index), recorded; else the night is dropped for every arm and counted.
    entry      SELL at day t's bhavcopy CLOSE of that contract.
    exit       PRIMARY: buy back the SAME contract (expiry, strike, type) at day t+1's bhavcopy OPEN.
               SECONDARY, never the grade: (1) day t+1's bhavcopy CLOSE; (2) on nights where the workbook holds the
               same contract (strike and expiry) on day t+1, the close of its 09:16, 09:20 and 09:30 one-minute bars,
               compared with the open exit on exactly those nights.
    last hour  UP if the 15:29 one-minute close is above the 14:29 close, DOWN if below; a tie, or no minute data,
               gives no signal and the night is left out of the rule and counted.
    HIS RULE   UP: sell the call; DOWN: sell the put. CONTROL: the other leg on the same nights. Both are graded only
               on nights where the call arm and the put arm are both priced. The edge is his rule minus the control,
               night by night; its t-stat is the number of luck-wobbles.
    CONTRAST   the intraday version: sell the straddle at day t's bhavcopy OPEN and buy it back at day t's bhavcopy
               CLOSE, same expiry rule, strike nearest the index's 09:15 one-minute open (the official open where no
               minute data exists), both legs traded on day t with open and close above 0, same 100-point fallback.
               Graded on the same days and with the same cost as the overnight straddle, split the same way.
    richness   on every workbook day, the at-the-money straddle's 09:15 first print (the 09:15 bar's open, call plus
               put, the workbook's own strike) against its 09:16, 09:20 and 09:30 bar closes, as a percent of the
               first print, for ORDINARY (non-expiry) days and for expiry days separately.
    unit       one lot = LOT_UNITS units, the current NIFTY lot size verified in the report (the project's 75 if it
               cannot be verified); every rupee figure is for that many units on every date, so years compare.
    cost       costs.option_round_trip(premium in x units, premium out x units, legs) at the discount broker on the real
               premiums, PLUS an ASSUMED half-spread per unit per leg per side: Rs 0.50 (primary, graded) and Rs 0.25
               (secondary). Both sides are trades here, so the primary spread is 2 sides x 0.50 x units per leg. One
               cost basis per table; after cost only.
    split      TRAIN = nights entered 2019-02-01 to 2023-12-31; TEST = nights entered 2024-01-01 on. TEST decides.
    PASS       (a) TEST profit per night after cost (primary spread) above zero with t above 2 (t on rupees per lot
               per night) for the unconditional straddle bought back at the open, all night types together; OR
               (b) his rule beating its control on TEST by more than 2 luck-wobbles (t of the nightly difference
               above 2); AND (c) the worst single night on the whole record, at the risk-managed size, no worse than
               20% of the test capital, for the arm that passes (a) or (b). The first line of the report is about the
               unconditional straddle bought back at the open; if only (b) passes, it is about his rule instead, sized
               on the single-option margin. If (b) passes but his rule's own TEST profit after cost is not above zero,
               the report says he beats the control without making money, and the first-line answer is NO.
    sizing     the test capital. Margin: the NRML (overnight) margin verified in the report; if it cannot be verified, 13%
               of notional (0.13 x index x units) for the straddle and for a single short option. Risk-managed = the
               most lots whose worst losing run on the whole record stays at or under 20% of capital; all-in = the
               most lots the margin allows. Worst single night in rupees and percent of capital at both sizes; the
               ten worst nights with their dates and what the index did.

KNOWN LIMITS, stated up front
    A bhavcopy close is NSE's closing price, not a fill, and the file carries no bid-ask; this file measures how far
    the close sits from the 15:29 one-minute bar on every day the two sources share. A bhavcopy open is the first
    trade of the day, which on expiry mornings has been rich (file 48); for a buyer at the open that is the
    conservative side. The 15:29 strike comes from a one-minute close, so a few nights will pick the neighbour of the
    strike a trader watching the screen at 15:29:59 would pick. The Rs 0.50 half-spread is an assumption, and a
    short option's loss has no ceiling.

ADDED AFTER THE DATA CHECK, never the grade
    The one-minute workbook showed that NSE's closing price of an option is the volume-weighted average of its last
    30 minutes, not the 15:29 price. So three checks were added before the test half's results were read: the test
    half entered at NSE's last traded price (UDiFF LastPric, the 15:29 trade); NSE's open against the 09:15 first
    trade on every workbook morning; and the day contrast sold at the 09:16, 09:20 and 09:30 closes instead of the
    first trade. None changes the grade.
    Two more were added AFTER the test half's results were seen, and are labelled rough wherever they appear: the
    file-48-style carry-over of the first-minute richness onto every test night (the headline's second paragraph),
    and the note on freak first prints under the ten worst nights.

ADDED ON REQUEST 2026-10-01, never part of the grade
    While each bhavcopy is parsed, the distinct single-stock futures symbols of that day (legacy FUTSTK, UDiFF STF)
    are appended to data/options/fo_stock_symbols_by_date.csv for a separate survivorship-free stock screen. Days
    fetched before the request (the first 282) have no rows there; no file was fetched again for it.

Run:
  .venv/bin/python 50_overnight_decay.py --fetch-only      (builds or resumes the panel; run it in the background)
  .venv/bin/python 50_overnight_decay.py --save            (reports on what is on disk; never fetches)
  flags: --fetch-only, --scratch DIR (zips, part files and the fetch log, outside the project), --merge-every N

THE SPREAD: each leg pays costs.option_half_spread(its minute, its contract's days to expiry) on entry and on exit, row
62's measured medians (results/62_real_spread.md): NSE's close is charged at the 15:29 minute, a first-trade buyback at
09:15, where no quote exists and costs.py keeps Rs 0.50.
"""
import argparse
import importlib.util
import os
import random
import signal
import sys
import textwrap
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.stats import ttest_1samp

import costs
from mclib import CAPITAL, DATA, DD_LIMIT, ROOT, Report, load_official_daily, of, rs, size_on_capital, worst_run_rs

WRAP = 140
PANEL = DATA / "options" / "nifty_daily_panel.csv.gz"          # pyarrow is not installed in .venv: csv.gz, not parquet
MARKER = DATA / "options" / "_panel_preexpiry_done"
SYMBOLS = DATA / "options" / "fo_stock_symbols_by_date.csv"  # added on request: stock-futures symbols per date
EXTRACT45 = DATA / "options" / "nifty_weekly_entry_chains.csv"
EXTRACT48 = DATA / "options" / "nifty_expiry_day_chains.csv"
YAHOO = DATA / "NIFTY 50_yahoo_daily.csv"
MINUTE = DATA / "NIFTY 50_minute.csv"
XLSX = DATA / "options" / "nifty_1y_1min.xlsx"
SCRATCH = "scratch/nse_fo_bhav50"
PANEL_FROM = pd.Timestamp("2019-02-01")
TEST_FROM = pd.Timestamp("2024-01-01")
EXPIRY_WINDOW = 30             # calendar days
STRIKE_BAND = 0.08             # plus or minus 8% of the day's close
PAUSE_RANGE = (1.5, 3.0)       # seconds between days
MAX_DIST = 100
# THE SPREAD: each leg pays costs.option_half_spread(its minute, its contract's days to expiry) on entry and on exit
# (row 62's measured medians). The sale at NSE's close trades in the closing minute; a buyback at the first trade is the
# 09:15 minute, which no quote has measured (costs.py keeps Rs 0.50 there).
CLOSE_MINUTE, OPEN_MINUTE = "15:29", "09:15"
KEYS = ["date", "expiry", "strike", "type"]


def say(rep, text):
    lines = textwrap.wrap(text, WRAP)
    if len(lines) > 4:
        print(f"[style] paragraph of {len(lines)} lines: {text[:60]}...")
    rep.text("\n".join(lines))


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ----------------------------------------------------------------------------- calendar
def index_closes() -> pd.Series:
    """One official close per NSE trading day from 2019-02-01: the official daily file, then Yahoo after it ends."""
    off = load_official_daily("2019-01-01")["close"]
    yh = pd.read_csv(YAHOO, parse_dates=["date"]).set_index("date").sort_index()["close"]
    s = pd.concat([off, yh[yh.index > off.index.max()]])
    return s[s.index >= PANEL_FROM]


def weekly_expiry_dates(f36, td: pd.DatetimeIndex) -> list:
    """File 36's weekly calendar, plus the expiry dates NSE itself printed in the row 45 and 48 extracts (these catch
    the holiday moves, e.g. 2021-11-03, 2023-06-28/29, 2025-10-20)."""
    exp = set(f36.weekly_expiries(td)["expiry"])
    for f in (EXTRACT45, EXTRACT48):
        if f.exists():
            exp |= set(pd.read_csv(f, usecols=["expiry"], parse_dates=["expiry"])["expiry"].dropna())
    return sorted(e for e in exp if PANEL_FROM < e <= td.max())


def pre_expiry_days(f36, td: pd.DatetimeIndex) -> list:
    out = set()
    for e in weekly_expiry_dates(f36, td):
        i = td.searchsorted(e) - 1              # the last trading day strictly before the expiry date
        if i >= 0:
            out.add(td[i])
    return sorted(out)


# ----------------------------------------------------------------------------- the panel fetch
class CountingSession(requests.Session):
    """A requests session that counts its GETs, so retries can be reported without changing file 45's download()."""
    calls = 0

    def get(self, *a, **k):
        self.calls += 1
        return super().get(*a, **k)


def new_session(f45):
    s = CountingSession()
    s.headers.update({"User-Agent": f45.UA, "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9",
                      "Referer": "https://www.nseindia.com/"})
    try:                                   # cookies, if the home page gives any; the archive host serves without them
        s.get("https://www.nseindia.com", timeout=20)
    except Exception:
        pass
    s.calls = 0
    return s


def read_panel() -> pd.DataFrame:
    if not PANEL.exists():
        return pd.DataFrame(columns=None)
    return pd.read_csv(PANEL, parse_dates=["date", "expiry"], low_memory=False)


def write_panel(df: pd.DataFrame):
    tmp = PANEL.with_name(PANEL.name + ".writing")
    df.to_csv(tmp, index=False, date_format="%Y-%m-%d", compression={"method": "gzip", "compresslevel": 6, "mtime": 0})
    os.replace(tmp, PANEL)                 # atomic: a reader sees the old file or the new one, never half of one


def band(chain: pd.DataFrame, d: pd.Timestamp, close: float) -> pd.DataFrame:
    days = (chain["expiry"] - d).dt.days
    keep = chain[(days >= 0) & (days <= EXPIRY_WINDOW) & ((chain["strike"] / close - 1).abs() <= STRIKE_BAND)].copy()
    keep = keep.drop_duplicates(KEYS)
    keep["strike"] = keep["strike"].round(0).astype(int)
    return keep


def stock_futures_symbols(raw: pd.DataFrame, source: str) -> list:
    """The distinct single-stock futures symbols in one day's bhavcopy (legacy FUTSTK, UDiFF STF), for a separate
    survivorship-free stock screen. Read from the file already downloaded; never a reason to fetch."""
    if source == "legacy":
        s = raw.loc[raw["INSTRUMENT"].astype(str).str.strip() == "FUTSTK", "SYMBOL"]
    else:
        s = raw.loc[raw["FinInstrmTp"].astype(str).str.strip() == "STF", "TckrSymb"]
    return sorted(set(s.dropna().astype(str).str.strip()))


def write_marker(pre: list, on_disk: set, failed: dict):
    have = [d for d in pre if d in on_disk]
    miss = [d for d in pre if d not in on_disk]
    txt = (f"{len(have)} pre-expiry days on disk in data/options/nifty_daily_panel.csv.gz "
           f"(of {len(pre)} scheduled, {pre[0].date()} to {pre[-1].date()})\n"
           f"written {time.strftime('%Y-%m-%d %H:%M:%S')} IST by 50_overnight_decay.py\n")
    if miss:
        txt += "not on disk after retries: " + ", ".join(f"{d.date()} ({failed.get(d, 'not fetched')})" for d in miss) + "\n"
    MARKER.write_text(txt)
    log(f"[marker] {MARKER.name}: {len(have)} of {len(pre)} pre-expiry days on disk")


def fetch_panel(scratch: Path, merge_every: int, limit: int = 0):
    f36, f45 = load("f36", "36_short_vol_rescore.py"), load("f45", "45_real_price_check.py")
    COLS = f45.COLS
    closes = index_closes()
    td = closes.index
    pre = pre_expiry_days(f36, td)
    pre_set = set(pre)
    rest = [d for d in td if d not in pre_set]
    scratch.mkdir(parents=True, exist_ok=True)
    parts = scratch / "panel_parts"
    parts.mkdir(exist_ok=True)
    flog = scratch / "panel_fetch_log.csv"

    panel = read_panel()
    pieces = [panel] if len(panel) else []
    for p in sorted(parts.glob("*.csv")):  # parts left by a run that died before merging
        pieces.append(pd.read_csv(p, parse_dates=["date", "expiry"]))
    on_disk = set(pd.concat(pieces)["date"]) if pieces else set()
    todo_pre = [d for d in pre if d not in on_disk]
    todo_rest = [d for d in rest if d >= TEST_FROM and d not in on_disk] + [d for d in rest if d < TEST_FROM and d not in on_disk]
    if limit:
        todo_pre, todo_rest = todo_pre[:limit], todo_rest[:max(0, limit - len(todo_pre))]
    log(f"[panel] {len(td)} trading days {td.min().date()} to {td.max().date()}; {len(pre)} pre-expiry; "
        f"{len(on_disk)} already stored; {len(todo_pre)} pre-expiry and {len(todo_rest)} other days to fetch")

    state = {"pieces": pieces, "since": 0, "consecutive": 0, "sess": new_session(f45), "n": 0}
    sym_dates = set(pd.read_csv(SYMBOLS, usecols=["date"])["date"]) if SYMBOLS.exists() else set()
    failed = {}

    def merge(reason):
        new = sorted(parts.glob("*.csv"))
        if not new and PANEL.exists():
            return
        if not state["pieces"]:
            return
        allp = pd.concat(state["pieces"], ignore_index=True)
        allp = allp.drop_duplicates(KEYS, keep="last").sort_values(["date", "expiry", "type", "strike"])
        write_panel(allp[COLS])
        for p in new:
            p.unlink()
        state["pieces"], state["since"] = [allp], 0
        log(f"[panel] merged ({reason}): {allp['date'].nunique()} days, {len(allp):,} rows, "
            f"{PANEL.stat().st_size / 1e6:.1f} MB")

    def stored():
        return set(pd.concat(state["pieces"])["date"]) if state["pieces"] else set()

    def stop(*_):
        raise SystemExit("terminated")
    signal.signal(signal.SIGTERM, stop)

    def one(d, phase):
        time.sleep(random.uniform(*PAUSE_RANGE))
        sess = state["sess"]
        c0 = sess.calls
        raw, source = f45.download(sess, d, scratch)
        attempts = sess.calls - c0
        row = {"date": d.date(), "phase": phase, "attempts": attempts, "ts": time.strftime("%Y-%m-%d %H:%M:%S")}
        if raw is None:
            failed[d] = source
            state["consecutive"] += 1
            row.update(status="failed", detail=source, rows=0)
        else:
            state["consecutive"] = 0
            ds = f"{d:%Y-%m-%d}"
            if ds not in sym_dates:
                syms = stock_futures_symbols(raw, source)
                if syms:
                    pd.DataFrame({"date": ds, "symbol": syms}).to_csv(SYMBOLS, mode="a", header=not SYMBOLS.exists(), index=False)
                    sym_dates.add(ds)
                else:
                    log(f"[symbols] {ds}: no stock futures found in the file")
            keep = band(f45.parse(raw, d, source), d, float(closes.loc[d]))
            keep["fetched"] = pd.Timestamp.today().strftime("%Y-%m-%d")
            if keep.empty:
                failed[d] = "no NIFTY option rows in the band"
                row.update(status="empty", detail=source, rows=0)
            else:
                keep[COLS].to_csv(parts / f"{d:%Y%m%d}.csv", index=False, date_format="%Y-%m-%d")
                state["pieces"].append(keep[COLS])
                failed.pop(d, None)
                state["since"] += 1
                row.update(status="ok", detail=source, rows=len(keep))
        pd.DataFrame([row]).to_csv(flog, mode="a", header=not flog.exists(), index=False)
        state["n"] += 1
        if row["status"] != "ok":
            log(f"[fetch] {d.date()} {row['status']} ({row['detail']}, {attempts} requests)")
        if state["n"] % 25 == 0:
            log(f"[fetch] {state['n']} fetched this run ({phase}), last {d.date()} {row['detail']} {row['rows']} rows, "
                f"{len(failed)} failing")
        if state["n"] % 200 == 0:
            state["sess"] = new_session(f45)
        if state["consecutive"] and state["consecutive"] % 5 == 0:
            log(f"[fetch] {state['consecutive']} failures in a row; pausing 120 s and renewing the session")
            time.sleep(120)
            state["sess"] = new_session(f45)
        if state["since"] >= merge_every:
            merge(f"every {merge_every} days")
        return row

    try:
        # PHASE 1: every trading day before a weekly expiry, then one more try at any that failed
        for d in todo_pre:
            one(d, "pre-expiry")
            if state["consecutive"] >= 15:
                raise SystemExit("15 failures in a row: stopping; run again later to resume")
        for d in [x for x in pre if x in failed]:
            time.sleep(30)
            one(d, "pre-expiry retry")
        merge("pre-expiry days done")
        if todo_pre or not MARKER.exists():
            if not limit:
                write_marker(pre, stored(), failed)
        # PHASE 2: every other day, test half first
        for d in todo_rest:
            one(d, "test" if d >= TEST_FROM else "train")
            if state["consecutive"] >= 15:
                raise SystemExit("15 failures in a row: stopping; run again later to resume")
        retry = [d for d in list(failed) if d not in pre_set]
        if retry:
            log(f"[fetch] retrying {len(retry)} failed days after a 60 s pause")
            time.sleep(60)
            for d in retry:
                time.sleep(10)
                one(d, "final retry")
    finally:
        merge("end of run")
        have = stored()
        log(f"[panel] {len(have)} of {len(td)} trading days stored; failing now: "
            + (", ".join(f"{d.date()} ({why})" for d, why in sorted(failed.items())) if failed else "none"))


# ----------------------------------------------------------------------------- index and workbook data
def minute_marks(df: pd.DataFrame) -> pd.DataFrame:
    """Per day from one-minute index bars (columns day, mins, open, close): bar count in 09:15-15:29, the 09:15 open,
    the 14:29 close and the 15:29 close."""
    df = df[(df["mins"] >= 9 * 60 + 15) & (df["mins"] <= 15 * 60 + 29)]
    g = df.groupby("day")
    out = pd.DataFrame({"bars": g.size()})
    for name, m, col in (("o0915", 9 * 60 + 15, "open"), ("c1429", 14 * 60 + 29, "close"), ("c1529", 15 * 60 + 29, "close")):
        out[name] = df[df["mins"] == m].groupby("day")[col].last()
    return out


def load_minute_index() -> pd.DataFrame:
    mn = pd.read_csv(MINUTE, parse_dates=["date"])
    mn = mn[mn["date"] >= PANEL_FROM - pd.Timedelta(days=7)]
    mn["day"] = mn["date"].dt.normalize()
    mn["mins"] = mn["date"].dt.hour * 60 + mn["date"].dt.minute
    return minute_marks(mn)


def load_workbook(scratch: Path) -> tuple:
    """The two sheets of file 43's workbook, cached as pickles in the scratch folder after the first slow read."""
    scratch.mkdir(parents=True, exist_ok=True)
    cs, co = scratch / "wb_spot.pkl", scratch / "wb_opt.pkl"
    if cs.exists() and co.exists() and min(cs.stat().st_mtime, co.stat().st_mtime) > XLSX.stat().st_mtime:
        return pd.read_pickle(cs), pd.read_pickle(co)
    spot = pd.read_excel(XLSX, sheet_name="Spot_1min")
    opt = pd.read_excel(XLSX, sheet_name="ATM_Options_1min")
    for d in (spot, opt):
        d["day"] = pd.to_datetime(d["Date"])
        hm = d["Time"].astype(str).str.slice(0, 5)
        d["mins"] = hm.str.slice(0, 2).astype(int) * 60 + hm.str.slice(3, 5).astype(int)
    opt["Expiry"] = pd.to_datetime(opt["Expiry"])
    opt["Strike"] = opt["Strike"].astype(int)
    spot.to_pickle(cs)
    opt.to_pickle(co)
    return spot, opt


def index_marks(scratch: Path) -> tuple:
    """One row per trading day: the 15:29 close, 14:29 close and 09:15 open that set the strike and the last-hour
    signal, with their source; the official open and close; and whether the day is a short special session."""
    closes = index_closes()
    td = closes.index
    off = load_official_daily("2019-01-01")
    yh = pd.read_csv(YAHOO, parse_dates=["date"]).set_index("date").sort_index()
    daily = pd.concat([off[["open", "close"]], yh.loc[yh.index > off.index.max(), ["open", "close"]]])
    mf = load_minute_index()
    spot, _ = load_workbook(scratch)
    wb = minute_marks(spot.rename(columns={"Open": "open", "Close": "close"}))
    m = pd.DataFrame(index=td)
    m["off_open"], m["off_close"] = daily["open"].reindex(td), daily["close"].reindex(td)
    full_mf = mf[(mf["bars"] >= 300) & mf["c1529"].notna()]
    full_wb = wb[(wb["bars"] >= 300) & wb["c1529"].notna()]
    src = pd.Series("official close (no minute data)", index=td, dtype=object)
    for col in ("o0915", "c1429", "c1529"):
        m[col] = np.nan
    in_wb = td[td.isin(full_wb.index) & ~td.isin(full_mf.index)]
    in_mf = td[td.isin(full_mf.index)]
    m.loc[in_mf, ["o0915", "c1429", "c1529"]] = full_mf.loc[in_mf, ["o0915", "c1429", "c1529"]].values
    m.loc[in_wb, ["o0915", "c1429", "c1529"]] = full_wb.loc[in_wb, ["o0915", "c1429", "c1529"]].values
    src[in_mf], src[in_wb] = "minute file", "workbook"
    m["src"] = src
    minute_end = wb.index.max()
    covered = td[td <= minute_end]
    seen = set(mf.index) | set(wb.index)
    m["special"] = False
    for d in covered:           # a day inside the one-minute record with no full session in either source
        if d not in full_mf.index and d not in full_wb.index:
            m.loc[d, "special"] = True
    both = full_mf.index.intersection(full_wb.index)
    chk = {"n": len(both), "med": float((full_mf.loc[both, "c1529"] - full_wb.loc[both, "c1529"]).abs().median()) if len(both) else np.nan,
           "max": float((full_mf.loc[both, "c1529"] - full_wb.loc[both, "c1529"]).abs().max()) if len(both) else np.nan,
           "within1": int(((full_mf.loc[both, "c1529"] - full_wb.loc[both, "c1529"]).abs() <= 1).sum()) if len(both) else 0,
           "minute_end": minute_end, "mf_end": full_mf.index.max(), "not_seen": [d for d in covered if d not in seen]}
    return m, chk


# ----------------------------------------------------------------------------- pricing the nights
WEEKLY_FROM = pd.Timestamp("2019-02-11")      # NIFTY weekly options began trading
FIELDS = ["open", "close", "contracts", "oi", "last"]


def legs(g: pd.DataFrame, e: pd.Timestamp) -> pd.DataFrame:
    """One row per strike of expiry e on one day, call and put side by side (only strikes listing both)."""
    c = g[g["expiry"] == e]
    ce = c[c["type"] == "CE"].set_index("strike")[FIELDS].add_prefix("ce_")
    pe = c[c["type"] == "PE"].set_index("strike")[FIELDS].add_prefix("pe_")
    return ce.join(pe, how="inner")


def nearest(strikes, x, tie_ref=None):
    """The strike nearest x; ties go to the one nearer tie_ref (if given), then to the lower strike."""
    ref = x if tie_ref is None else tie_ref
    return min(strikes, key=lambda k: (abs(k - x), abs(k - ref), k))


def pick(q_index, k0, s_ref):
    if k0 in q_index:
        return k0
    near = [k for k in q_index if abs(k - k0) <= MAX_DIST]
    return nearest(near, k0, s_ref) if near else None


def hs(minute: str, dte) -> float:
    """The measured half-spread, Rs a unit, one leg, one side, for that clock minute and days to expiry (costs.py)."""
    return costs.option_half_spread(minute, int(dte))


def leg_pnl(p_in, p_out, legs_n, units, h_in, h_out):
    """Rupees for a position SOLD at p_in and bought back at p_out (prices per unit, summed over legs); each leg pays
    the half-spread h_in when sold and h_out when bought back, Rs a unit."""
    a, b = p_in * units, p_out * units
    return a - b - costs.option_round_trip(a, b, legs=legs_n) - legs_n * (h_in + h_out) * units


def trading_calendar(td):
    """Weekday trading days of the panel, then plain weekdays past its end, for counting days to an expiry."""
    days = [d for d in pd.DatetimeIndex(td) if d.weekday() < 5]
    days += list(pd.bdate_range(days[-1] + pd.Timedelta(days=1), days[-1] + pd.Timedelta(days=45)))
    return pd.DatetimeIndex(days).to_numpy()


def days_to(cal, day, expiry) -> int:
    """Trading days after `day` up to and including `expiry` (0 on expiry day)."""
    d, e = pd.Timestamp(day).to_datetime64(), pd.Timestamp(expiry).to_datetime64()
    return 0 if d >= e else int(np.searchsorted(cal, e, side="right") - np.searchsorted(cal, d, side="right"))


def price_nights(panel: pd.DataFrame, marks: pd.DataFrame, units: int) -> tuple:
    """Every night (t, t+1) of the trading calendar: its type, the shared strike and the two days' prices for the
    call and the put; also the intraday contrast on day t. Returns (all nights with a status, priced nights)."""
    by_date = {d: g for d, g in panel.groupby("date")}
    td = marks.index
    rows = []
    for t, t1 in zip(td[:-1], td[1:]):
        gap_days = (t1 - t).days
        base = {"t": t, "t1": t1, "gap_days": gap_days, "S1529": marks.loc[t, "c1529"], "S1429": marks.loc[t, "c1429"],
                "src": marks.loc[t, "src"], "off_close_t": marks.loc[t, "off_close"], "off_open_t1": marks.loc[t1, "off_open"],
                "off_close_t1": marks.loc[t1, "off_close"], "S0915_t": marks.loc[t, "o0915"], "off_open_t": marks.loc[t, "off_open"]}
        if t < WEEKLY_FROM:
            rows.append({**base, "status": "dropped: before NIFTY weekly options began"})
            continue
        if marks.loc[t, "special"] or marks.loc[t1, "special"]:
            rows.append({**base, "status": "dropped: touches a short special session"})
            continue
        g, g1 = by_date.get(t), by_date.get(t1)
        if g is None or g1 is None:
            rows.append({**base, "status": "dropped: NSE's file for a day is not on disk"})
            continue
        exps = sorted(e for e in g["expiry"].unique() if e > t)
        if not exps:
            rows.append({**base, "status": "dropped: no weekly contract listed"})
            continue
        e = exps[0]
        s_ref = base["S1529"] if np.isfinite(base["S1529"]) else float(g["underlying"].median())
        if not np.isfinite(base["S1529"]):
            base["S1529"] = s_ref
        e1s = set(g1["expiry"].unique())
        e1, relabelled = e, False
        if e not in e1s:        # NSE re-dated a holiday expiry between the two files: the same contract, new date
            cand = [x for x in e1s if abs((x - e).days) <= 2]
            if len(cand) == 1 and cand[0] >= t1:
                e1, relabelled = cand[0], True
            else:
                rows.append({**base, "status": "dropped: the contract is not listed next day", "expiry": e})
                continue
        kind = "into expiry" if e1 == t1 else ("weekend or holiday" if gap_days > 1 else "ordinary")
        A, B = legs(g, e), legs(g1, e1)
        k0 = nearest(A.index, s_ref) if len(A) else None
        J = A.join(B, how="inner", rsuffix="_1")
        q = J[(J["ce_contracts"] > 0) & (J["pe_contracts"] > 0) & (J["ce_close"] > 0) & (J["pe_close"] > 0)
              & (J["ce_contracts_1"] > 0) & (J["pe_contracts_1"] > 0) & (J["ce_open_1"] > 0) & (J["pe_open_1"] > 0)]
        k = pick(list(q.index), k0, s_ref) if k0 is not None else None
        # the intraday contrast on day t: strike nearest the 09:15 open, both legs traded on day t
        s_open = base["S0915_t"] if np.isfinite(base["S0915_t"]) else base["off_open_t"]
        qa = A[(A["ce_contracts"] > 0) & (A["pe_contracts"] > 0) & (A["ce_open"] > 0) & (A["pe_open"] > 0)
               & (A["ce_close"] > 0) & (A["pe_close"] > 0)]
        k0o = nearest(A.index, s_open) if len(A) else None
        ko = pick(list(qa.index), k0o, s_open) if k0o is not None else None
        intraday = {}
        if ko is not None:
            intraday = {"Ko": ko, "ko_dist": abs(ko - k0o), "io_ce_open": A.loc[ko, "ce_open"], "io_pe_open": A.loc[ko, "pe_open"],
                        "io_ce_close": A.loc[ko, "ce_close"], "io_pe_close": A.loc[ko, "pe_close"], "S_open_t": s_open}
        if k is None:
            rows.append({**base, **intraday, "status": "dropped: no strike within 100 points traded on both days",
                         "expiry": e1, "kind": kind, "K0": k0})
            continue
        r = J.loc[k]
        rows.append({**base, **intraday, "status": "priced at the strike nearest 15:29" if k == k0 else "priced at a nearby traded strike",
                     "expiry": e1, "expiry_t": e, "relabelled": relabelled, "kind": kind, "K0": k0, "K": k, "dist": abs(k - k0),
                     "ce_in": r["ce_close"], "pe_in": r["pe_close"], "ce_out": r["ce_open_1"], "pe_out": r["pe_open_1"],
                     "ce_out_close": r["ce_close_1"], "pe_out_close": r["pe_close_1"],
                     "ce_n_t": r["ce_contracts"], "pe_n_t": r["pe_contracts"], "ce_n_t1": r["ce_contracts_1"], "pe_n_t1": r["pe_contracts_1"],
                     "ce_oi": r["ce_oi"], "pe_oi": r["pe_oi"], "ce_last_t": r["ce_last"], "pe_last_t": r["pe_last"],
                     "underlying_t": float(g["underlying"].median()) if g["underlying"].notna().any() else np.nan})
    w = pd.DataFrame(rows).set_index("t")
    p = w[w["status"].str.startswith("priced")].copy()
    U = units
    cal = trading_calendar(td)
    p["dte_t"] = [days_to(cal, t, e) for t, e in zip(p.index, p["expiry"])]      # the contract sold, on day t
    p["dte_t1"] = [days_to(cal, t1, e) for t1, e in zip(p["t1"], p["expiry"])]   # the same contract, next morning
    p["h_in"] = [hs(CLOSE_MINUTE, k) for k in p["dte_t"]]                          # sold at NSE's close
    p["h_open1"] = [hs(OPEN_MINUTE, k) for k in p["dte_t1"]]                       # bought back at the next first trade
    p["h_close1"] = [hs(CLOSE_MINUTE, k) for k in p["dte_t1"]]                     # or at the next close
    p["h_open_t"] = [hs(OPEN_MINUTE, k) for k in p["dte_t"]]                       # the day contrast's sale at t's open
    p["straddle"] = [leg_pnl(a + b, c + d, 2, U, hi, ho) for a, b, c, d, hi, ho in
                     zip(p["ce_in"], p["pe_in"], p["ce_out"], p["pe_out"], p["h_in"], p["h_open1"])]
    p["call"] = [leg_pnl(a, c, 1, U, hi, ho) for a, c, hi, ho in zip(p["ce_in"], p["ce_out"], p["h_in"], p["h_open1"])]
    p["put"] = [leg_pnl(b, d, 1, U, hi, ho) for b, d, hi, ho in zip(p["pe_in"], p["pe_out"], p["h_in"], p["h_open1"])]
    p["straddle_nextclose"] = [leg_pnl(a + b, c + d, 2, U, hi, ho) for a, b, c, d, hi, ho in
                               zip(p["ce_in"], p["pe_in"], p["ce_out_close"], p["pe_out_close"], p["h_in"], p["h_close1"])]
    p["spread_straddle_rs"] = 2 * (p["h_in"] + p["h_open1"]) * U
    p["prem_rs"] = (p["ce_in"] + p["pe_in"]) * U
    p["hour"] = np.where(p["S1529"] > p["S1429"], "UP", np.where(p["S1529"] < p["S1429"], "DOWN", "none"))
    p.loc[~np.isfinite(p["S1429"].astype(float)) | (p["src"] == "official close (no minute data)"), "hour"] = "none"
    sig = p["hour"] != "none"
    p["rule"] = np.where(p["hour"] == "UP", p["call"], np.where(p["hour"] == "DOWN", p["put"], np.nan))
    p["control"] = np.where(p["hour"] == "UP", p["put"], np.where(p["hour"] == "DOWN", p["call"], np.nan))
    p["rule_minus_control"] = p["rule"] - p["control"]
    p["rule_prem_rs"] = np.where(p["hour"] == "UP", p["ce_in"], np.where(p["hour"] == "DOWN", p["pe_in"], np.nan)) * U
    ok_i = p["Ko"].notna() if "Ko" in p else pd.Series(False, index=p.index)
    p["intraday"] = np.nan
    if ok_i.any():
        i = p[ok_i]
        p.loc[ok_i, "intraday"] = [leg_pnl(a + b, c + d, 2, U, ho, hi) for a, b, c, d, ho, hi in
                                   zip(i["io_ce_open"], i["io_pe_open"], i["io_ce_close"], i["io_pe_close"], i["h_open_t"], i["h_in"])]
    p["gap_pct"] = (p["off_open_t1"] / p["S1529"] - 1) * 100
    p["day_pct_t1"] = (p["off_close_t1"] / p["S1529"] - 1) * 100
    p["signal"] = sig
    return w, p


# ----------------------------------------------------------------------------- statistics
KINDS = ["ordinary", "weekend or holiday", "into expiry"]


def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(ttest_1samp(x, 0.0).statistic) if len(x) > 2 else np.nan


def months_spanned(idx) -> int:
    return (idx.max().year - idx.min().year) * 12 + idx.max().month - idx.min().month + 1


def stats(x: pd.Series) -> dict:
    x = pd.Series(x).dropna()
    if len(x) == 0:
        return {"n": 0, "mean": np.nan, "t": np.nan, "win": 0, "total": 0.0, "worst": np.nan, "worst_date": None,
                "run": 0.0, "per_month": np.nan, "median": np.nan}
    return {"n": len(x), "mean": x.mean(), "t": tstat(x), "win": int((x > 0).sum()), "total": x.sum(), "worst": x.min(),
            "worst_date": x.idxmin(), "run": worst_run_rs(x.values), "per_month": x.sum() / months_spanned(x.index),
            "median": x.median()}


def cell(x: pd.Series) -> str:
    s = stats(x)
    if s["n"] < 3:
        return "too few" if s["n"] else "none"
    return f"{rs(s['mean'])} (t {s['t']:.2f})"


def by_kind_row(label: str, d: pd.DataFrame, col: str, first: str = "arm") -> dict:
    s = stats(d[col])
    row = {first: label, "nights": s["n"], "profit per night, Rs": rs(s["mean"]), "t-stat": f"{s['t']:.2f}",
           "nights that made money": of(s["win"], s["n"]) if s["n"] else "-"}
    for k in KINDS:
        row[f"{k}: Rs a night (t)"] = cell(d.loc[d["kind"] == k, col])
    return row


def calendar_kind(td: pd.DatetimeIndex, expiries: set) -> pd.Series:
    """For each trading day d, the kind of the night that STARTS at its close, from the calendar alone."""
    out = {}
    for d, d1 in zip(td[:-1], td[1:]):
        out[d] = "into expiry" if d1 in expiries else ("weekend or holiday" if (d1 - d).days > 1 else "ordinary")
    return pd.Series(out)


# ----------------------------------------------------------------------------- checks against the one-minute workbook
def close_definition(panel: pd.DataFrame, opt: pd.DataFrame, day_kind: pd.Series) -> pd.DataFrame:
    """Every contract-day both sources hold, traded that day: NSE's close against the 15:29 bar close, the
    volume-weighted average of the 15:00-15:29 bars (typical price), and the plain average of those closes; NSE's last
    traded price (UDiFF only) against the 15:29 bar close."""
    key = ["day", "Expiry", "Strike", "Type"]
    last = opt[opt["mins"] == 15 * 60 + 29].set_index(key)["Close"]
    w = opt[(opt["mins"] >= 15 * 60) & (opt["mins"] <= 15 * 60 + 29)].copy()
    w["tp"] = (w["High"] + w["Low"] + w["Close"]) / 3
    w["pv"] = w["tp"] * w["Volume"]
    g = w.groupby(key)
    vwap = g["pv"].sum() / g["Volume"].sum()
    mean30 = g["Close"].mean()
    b = panel[panel["date"] >= opt["day"].min()].set_index(["date", "expiry", "strike", "type"])
    b.index.names = key
    j = b[["close", "last", "contracts"]].join(pd.DataFrame({"bar1529": last, "vwap30": vwap, "mean30": mean30}), how="inner")
    j = j[j["contracts"] > 0].reset_index()
    j["group"] = np.where(j["day"] == j["Expiry"], "expiry day, the contract expiring that day",
                          j["day"].map(day_kind).map({"ordinary": "a day before an ordinary night",
                                                      "weekend or holiday": "a day before a weekend or holiday",
                                                      "into expiry": "the day before expiry"}))
    return j


def open_match(panel: pd.DataFrame, opt: pd.DataFrame, prev_kind: pd.Series) -> pd.DataFrame:
    """NSE's daily open of every workbook contract-day against the open of its 09:15 bar (the first trade)."""
    key = ["day", "Expiry", "Strike", "Type"]
    first = opt[opt["mins"] == 9 * 60 + 15].set_index(key)["Open"]
    b = panel[panel["date"] >= opt["day"].min()].set_index(["date", "expiry", "strike", "type"])
    b.index.names = key
    j = b[["open", "contracts"]].join(first.rename("bar0915"), how="inner")
    j = j[j["contracts"] > 0].reset_index()
    j["group"] = np.where(j["day"] == j["Expiry"], "expiry day",
                          np.where(j["day"].map(prev_kind) == "weekend or holiday", "after a weekend or holiday", "after an ordinary night"))
    j["match"] = np.isclose(j["open"], j["bar0915"], atol=0.051)
    return j


def richness(opt: pd.DataFrame, spot: pd.DataFrame, prev_kind: pd.Series) -> pd.DataFrame:
    """On each workbook day, the straddle at the workbook strike nearest the 09:15 index open: its 09:15 first print
    (the bar's open, call plus put) and its 09:16, 09:20 and 09:30 bar closes."""
    s0 = spot[spot["mins"] == 9 * 60 + 15].set_index("day")["Open"]
    rows = []
    for d, g in opt.groupby("day"):
        if d not in s0.index:
            continue
        ks = sorted(g["Strike"].unique())
        k = min(ks, key=lambda x: (abs(x - s0[d]), x))
        h = g[g["Strike"] == k].set_index(["Type", "mins"])
        try:
            first = h.loc[("CE", 555), "Open"] + h.loc[("PE", 555), "Open"]
            bars = {f"c{m}": h.loc[("CE", m), "Close"] + h.loc[("PE", m), "Close"] for m in (556, 560, 570)}
        except KeyError:
            continue
        e = g["Expiry"].iloc[0]
        rows.append({"day": d, "strike": k, "expiry": e, "first": first, **bars,
                     "group": "expiry day" if d == e else ("after a weekend or holiday" if prev_kind.get(d) == "weekend or holiday"
                                                          else "after an ordinary night")})
    return pd.DataFrame(rows).set_index("day")


def day_arm_minutes(p: pd.DataFrame, opt: pd.DataFrame, units: int) -> pd.DataFrame:
    """The contrast (day) straddle on workbook days whose contract (strike nearest 09:15, expiry) the workbook holds:
    sold at the 09:16, 09:20 or 09:30 bar close instead of the first trade, bought back at NSE's close as registered."""
    o = opt.set_index(["day", "Expiry", "Strike", "Type", "mins"])["Close"]
    idx = set(zip(opt["day"], opt["Expiry"], opt["Strike"]))
    rows = []
    q = p[p["Ko"].notna()] if "Ko" in p else p.iloc[0:0]
    for t, r in q.iterrows():
        key = (t, r["expiry_t"] if "expiry_t" in r and pd.notna(r.get("expiry_t")) else r["expiry"], int(r["Ko"]))
        if key not in idx:
            continue
        try:
            ent = {m: o[(*key, "CE", m)] + o[(*key, "PE", m)] for m in (556, 560, 570)}
        except KeyError:
            continue
        out = r["io_ce_close"] + r["io_pe_close"]
        rows.append({"t": t, "kind": r["kind"], "day open": r["intraday"],
                     **{f"day {m // 60:02d}:{m % 60:02d}": leg_pnl(v, out, 2, units, hs(f"{m // 60:02d}:{m % 60:02d}", r["dte_t"]),
                                                                 r["h_in"]) for m, v in ent.items()}})
    return pd.DataFrame(rows).set_index("t") if rows else pd.DataFrame()


def minute_exits(p: pd.DataFrame, opt: pd.DataFrame, units: int) -> pd.DataFrame:
    """Priced nights whose contract (strike and expiry) the workbook holds on the morning after: the straddle bought
    back at the 09:16, 09:20 and 09:30 bar closes, next to the registered open exit on the same nights."""
    o = opt.set_index(["day", "Expiry", "Strike", "Type", "mins"])["Close"]
    idx = set(zip(opt["day"], opt["Expiry"], opt["Strike"]))
    rows = []
    for t, r in p.iterrows():
        key = (r["t1"], r["expiry"], int(r["K"]))
        if key not in idx:
            continue
        try:
            ce = {m: o[(*key, "CE", m)] for m in (556, 560, 570)}
            pe = {m: o[(*key, "PE", m)] for m in (556, 560, 570)}
        except KeyError:
            continue
        rows.append({"t": t, **{f"x{m}": ce[m] + pe[m] for m in ce}, **{f"ce{m}": ce[m] for m in ce},
                     **{f"pe{m}": pe[m] for m in pe}})
    if not rows:
        return pd.DataFrame()
    x = pd.DataFrame(rows).set_index("t").join(p)
    prem = x["ce_in"] + x["pe_in"]
    x["exit open"] = x["straddle"]
    for m, lab in ((556, "exit 09:16"), (560, "exit 09:20"), (570, "exit 09:30")):
        x[lab] = [leg_pnl(a, b, 2, units, hi, hs(f"{m // 60:02d}:{m % 60:02d}", k1))
                  for a, b, hi, k1 in zip(prem, x[f"x{m}"], x["h_in"], x["dte_t1"])]
    x["exit next close"] = x["straddle_nextclose"]
    return x


# ----------------------------------------------------------------------------- facts checked on the web (Part 2)
# Filled from the verification pass; every claim carries the URL it was read on. Never from memory.
LIT = [
    ("Muravyev and Ni (Journal of Financial Economics, 2020).",
     "On US data for 2004-2013, a long S&P 500 index option hedged against small index moves lost about 1% of its value per night "
     "and gained about 0.3% per day, so the seller earns at night and gives some back by day. Their reading: option prices treat "
     "volatility as spread evenly over the calendar, while the index moves far more in trading hours. Selling overnight paid only at "
     "fast traders' costs.",
     ["https://econpapers.repec.org/RePEc:eee:jfinec:v:136:y:2020:i:1:p:219-238 (abstract)",
      "https://www.dmurav.com/MuravyevNi_WhyDoOptionReturnsChangeSign_IA.pdf (internet appendix)"]),
    ("Bhat, Pandey and Rao (Journal of Futures Markets 2024, 44(8), 1320-1337).",
     "'The asymmetry in day and night option returns', on NIFTY options: short option positions earned positive, significant "
     "returns overnight and negative ones intraday, so the variance premium is mainly a reward for overnight risk. Only the abstract "
     "was read, so their sizes are UNVERIFIED; a blog summary says the close-to-open sale paid before costs, not after (UNVERIFIED).",
     ["https://ideas.repec.org/a/wly/jfutmk/v44y2024i8p1320-1337.html (abstract)",
      "https://harbourfronts.com/volatility-risk-premium-reward-bearing-overnight-risk/ (blog summary)"]),
    ("NSE's closing price.",
     "NSE's own wording, seen only in search-result snippets, says a contract's close is the weighted average price of its last half "
     "hour of trades, its last trade if it traded earlier but not then, and a theoretical price if it never traded. From 3 August "
     "2026 F&O trades to 15:40 and that window is 15:10-15:40.",
     ["https://anandrathi.com/blog/nse-extends-trading-hours (the 15:40 change)"]),
]
LOT_URLS = ["the broker's published charges page (circular NSE/FAOP/70616)",
            "https://www.angelone.in/news/market-updates/nse-revises-lot-sizes-for-index-derivatives-from-december-2025-nifty-lot-size-to-reduce-to-65",
            "https://www.marketcalls.in/python/python-tutorial-on-span-margin-calculator-using-marginism.html (18-Sep-2026 margin file)"]
MARGIN_URLS = ["https://www.marketcalls.in/python/python-tutorial-on-span-margin-calculator-using-marginism.html",
               "https://zerodha.com/z-connect/business-updates/sebis-new-rules-for-index-derivatives-heres-whats-changing (expiry-day margin)"]
LOT_UNITS = 65
LOT_NOTE = ("65 units, since the January 2026 contracts (NSE circular NSE/FAOP/70616 of 3 October 2025), and 65 in the exchange's "
            "18 September 2026 margin file. It was 75, 50, 25, then 75 again between 2015 and 2025. Every rupee figure here is for 65 "
            "units on every date; rows 45 and 48 used 75, so multiply theirs by 65/75 to compare.")
MARGIN_STRADDLE_PCT, MARGIN_SINGLE_PCT = 13.0, 11.0
MARGIN_NOTE = ("Margin (the deposit a broker blocks to carry a short option overnight): on 18 September 2026, with NIFTY at 23,346 and "
               "a lot of 65, the exchange's SPAN-plus-exposure margin was Rs 1,97,612 for a short at-the-money weekly straddle (13.0% of "
               "the contract value) and Rs 1,66,935 for one short at-the-money call (11.0%), computed from NSE Clearing's file; a broker's "
               "NRML screen can ask more. Used: 13% and 11%. On expiry day an extra 2% per short leg applies.")


# The fetch log was written to the scratch folder of the session that built the panel (2026-10-01), since deleted; these
# are its figures exactly as the report built from it printed them, so a report re-run without the log says the same.
FETCH_LOG_2026_10_01 = {"requests": 1902, "days_ok": 1898, "days_failed": [pd.Timestamp("2021-03-30")], "retried": 2,
                        "first_ts": "2026-10-01 01:36:19", "last_ts": "2026-10-01 03:00:54",
                        "why_failed": {pd.Timestamp("2021-03-30"): "HTTP 404; jugaad BadZipFile"}}


def fetch_summary(scratch: Path) -> dict:
    f = scratch / "panel_fetch_log.csv"
    if not f.exists():
        return dict(FETCH_LOG_2026_10_01) if PANEL.exists() else {}
    lg = pd.read_csv(f, parse_dates=["date"])
    last = lg.sort_values("ts").groupby("date").last()
    return {"requests": int(lg["attempts"].sum()), "days_ok": int((last["status"] == "ok").sum()),
            "days_failed": sorted(last.index[last["status"] != "ok"]), "retried": int((lg["attempts"] > 1).sum()),
            "retried_days": sorted(lg.loc[lg["attempts"] > 1, "date"].unique()), "first_ts": lg["ts"].min(),
            "last_ts": lg["ts"].max(), "why_failed": last.loc[last["status"] != "ok", "detail"].to_dict()}


def below(x: float) -> str:
    """'4.2% below' for a fall, '1.3% above' for a rise: x is (before - after) / before in percent."""
    return f"{abs(x):.1f}% {'below' if x >= 0 else 'above'}"


def WHY_PARAGRAPHS(rep, v):
    """The third plain-English paragraph, written from the numbers: his observation, and where the night's decay goes."""
    T, rich, mx = v["T"], v["rich"], v["mx"]
    flat = T[(T["kind"] == "ordinary") & (T["gap_pct"].abs() < 0.1) & (T["ce_last_t"] > 0) & (T["pe_last_t"] > 0)]
    bits = []
    if len(flat) >= 10:
        s_drop = ((flat["ce_last_t"] + flat["pe_last_t"] - flat["ce_out"] - flat["pe_out"])
                  / (flat["ce_last_t"] + flat["pe_last_t"]) * 100).median()
        bits.append(f"What it means. On the {len(flat)} ordinary test nights when the index opened within 0.1% of its 15:29 level, the "
                    f"straddle's first trade next morning was a median {below(s_drop)} its 15:29 price.")
        fm = mx[mx.index.isin(flat.index)] if len(mx) else mx
        if len(fm) >= 8:
            d16 = ((fm["ce_last_t"] + fm["pe_last_t"] - fm["x556"]) / (fm["ce_last_t"] + fm["pe_last_t"]) * 100).median()
            d30 = ((fm["ce_last_t"] + fm["pe_last_t"] - fm["x570"]) / (fm["ce_last_t"] + fm["pe_last_t"]) * 100).median()
            bits.append(f"On the {len(fm)} of them in the workbook it was {below(d16)} by 09:16 and {below(d30)} by 09:30.")
            if s_drop < 1 and d16 > 2:
                bits.append("So the decay he saw is real, but it shows after the first minute, not in the opening tick.")
    if len(rich):
        o_ = rich[rich["group"] != "expiry day"]
        g16 = ((o_["first"] - o_["c556"]) / o_["first"] * 100).mean()
        bits.append(f"The first trade is rich: {g16:.1f}% above the price a minute later, on {len(o_)} non-expiry mornings.")
    if bits:
        say(rep, " ".join(bits))


def ab(x: float, unit: str = "") -> str:
    """'Rs 1.84 below' / 'Rs 5.37 a unit above' for a closing average minus a last trade."""
    return f"Rs {abs(x):.2f}{unit} {'above' if x >= 0 else 'below'}"


def CLOSE_DEF_EXTRA(rep, v):
    """What the averaging does to each arm's entry price, on the test half where NSE also prints the last trade."""
    T, units = v["T"], v["units"]
    u = T[(T["ce_last_t"] > 0) & (T["pe_last_t"] > 0)]
    if len(u) < 10:
        return
    up, dn = u[u["hour"] == "UP"], u[u["hour"] == "DOWN"]
    g_st = ((u["ce_in"] + u["pe_in"]) - (u["ce_last_t"] + u["pe_last_t"])).mean()
    g_cu = (up["ce_in"] - up["ce_last_t"]).mean() if len(up) else np.nan
    g_pu = (up["pe_in"] - up["pe_last_t"]).mean() if len(up) else np.nan
    g_pd = (dn["pe_in"] - dn["pe_last_t"]).mean() if len(dn) else np.nan
    g_cd = (dn["ce_in"] - dn["ce_last_t"]).mean() if len(dn) else np.nan
    say(rep, f"Why it matters here. On the {len(u)} test nights the straddle's closing average sat {ab(g_st, ' a unit')} its 15:29 "
             f"last trade, about Rs {g_st * units:,.0f} a lot a night in the seller's favour. After an up last hour the call's average was "
             f"{ab(g_cu)} its last trade and the put's {ab(g_pu)}; after a down hour the put's {ab(g_pd)} and the call's {ab(g_cd)}.")
    say(rep, "So the registered entry is a price a seller gets only by selling in slices from 15:00, before the 15:29 strike and the "
             "last-hour signal are known. The test half is therefore also shown entered at NSE's last traded price, below.")


def lead_numbers(v) -> dict:
    """The first-minute lead, from the workbook nights: open exit against the 09:16 exit, same nights, same entry."""
    mx, rich = v["mx"], v["rich"]
    out = {}
    if len(mx) >= 5:
        out.update(n=len(mx), x0=mx["exit open"].mean(), x16=mx["exit 09:16"].mean(), t16=tstat(mx["exit 09:16"]),
                   t0=tstat(mx["exit open"]), d=(mx["exit 09:16"] - mx["exit open"]).mean(),
                   td=tstat(mx["exit 09:16"] - mx["exit open"]), x30=mx["exit 09:30"].mean())
    if len(rich):
        o_ = rich[rich["group"] != "expiry day"]
        out.update(g16=((o_["first"] - o_["c556"]) / o_["first"] * 100).mean(), n_rich=len(o_))
    return out


def carry_over(T: pd.DataFrame, rich: pd.DataFrame, units: int) -> dict:
    """ROUGH, never evidence: every test night's open buyback reduced by the average first-minute richness of its kind of
    morning (measured at the workbook's 09:15 at-the-money strike), entered at the 15:29 last trade."""
    if not len(rich):
        return {}
    grp = {"ordinary": "after an ordinary night", "weekend or holiday": "after a weekend or holiday", "into expiry": "expiry day"}
    r = {k: ((rich.loc[rich["group"] == g, "first"] - rich.loc[rich["group"] == g, "c556"])
             / rich.loc[rich["group"] == g, "first"]).mean() for k, g in grp.items()}
    u = T[(T["ce_last_t"] > 0) & (T["pe_last_t"] > 0)].copy()
    if len(u) < 10 or any(not np.isfinite(x) for x in r.values()):
        return {}
    f = 1 - u["kind"].map(r)
    h16 = [hs("09:16", k1) for k1 in u["dte_t1"]]          # the buyback is carried to the 09:16 price, so that minute's spread
    u["co_last"] = [leg_pnl(a + b, (c + d) * k, 2, units, hi, ho)
                    for a, b, c, d, k, hi, ho in zip(u["ce_last_t"], u["pe_last_t"], u["ce_out"], u["pe_out"], f, u["h_in"], h16)]
    u["co_close"] = [leg_pnl(a + b, (c + d) * k, 2, units, hi, ho)
                     for a, b, c, d, k, hi, ho in zip(u["ce_in"], u["pe_in"], u["ce_out"], u["pe_out"], f, u["h_in"], h16)]
    # the richness is itself an estimate: count its uncertainty too (a shared shift across all nights of one kind)
    se_r = {k: (((rich.loc[rich["group"] == g, "first"] - rich.loc[rich["group"] == g, "c556"])
                 / rich.loc[rich["group"] == g, "first"]).std(ddof=1) / np.sqrt((rich["group"] == g).sum())) for k, g in grp.items()}
    buy = (u["ce_out"] + u["pe_out"]) * units
    var_mean = u["co_last"].var(ddof=1) / len(u) + sum((se_r[k] * buy[u["kind"] == k].sum() / len(u)) ** 2 for k in KINDS)
    out = {"r": {k: v * 100 for k, v in r.items()}, "n": len(u), "mean": u["co_last"].mean(), "t": tstat(u["co_last"]),
           "t_all": u["co_last"].mean() / np.sqrt(var_mean),
           "mean_close": u["co_close"].mean(), "t_close": tstat(u["co_close"])}
    for k in KINDS:
        x = u.loc[u["kind"] == k, "co_last"]
        out[k] = (x.mean(), tstat(x), len(x))
    return out


def VERDICT_EXTRA(rep, v):
    """What the verdict does and does not cover, from the numbers."""
    T, lt, s_st, s_ctl = v["T"], v["lt"], v["s_st"], v["s_ctl"]
    if len(lt):
        sL, sLc = stats(lt["L_straddle"]), stats(lt.loc[lt["signal"], "L_control"])
        say(rep, f"The registered entry flatters the seller. NSE's closing price is a 30-minute average; entered at the 15:29 last trade "
                 f"instead, the test straddle makes Rs {sL['mean']:+,.0f} a night (t {sL['t']:.2f}) rather than Rs {s_st['mean']:+,.0f}, "
                 f"and the control's Rs {s_ctl['mean']:+,.0f} shrinks to Rs {sLc['mean']:+,.0f} (t {sLc['t']:.2f}).")
    ld = lead_numbers(v)
    if "n" in ld:
        say(rep, f"The lead, not a pass: on the {ld['n']} workbook nights, buying back at the 09:16 close instead of the first trade "
                 f"added Rs {ld['d']:+,.0f} a night (t {ld['td']:.2f} on the difference). It rests on one year, on nights the index did "
                 f"not gap far, and on minute closes rather than fills; the richness was measured at each morning's at-the-money strike, "
                 f"while after a gap the strike sold the evening before is off the money. It needs its own pre-registered row.")
    say(rep, "Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been "
             "measured.")
    say(rep, "What no table here prices: the real bid-ask inside the 09:15 minute, which no quote has measured (it is charged a "
             "cautious Rs 0.50 a unit), and the tail. A short option's loss has no ceiling, and one gap night can undo months of "
             "small gains.")


def TAKEAWAYS(rep, v):
    s_st, s_diff, s_intra, R, RS = v["s_st"], v["s_diff"], v["s_intra"], v["R"], v["RS"]
    sR, sRd = stats(R["straddle"]), stats(RS["rule_minus_control"])
    ld = lead_numbers(v)
    say(rep, f"1. {'PASS' if v['gate'] else 'FAIL'}. Sold at the close and bought back at the next morning's first trade, the at-the-money "
             f"straddle made Rs {s_st['mean']:+,.0f} a lot a night on the test half (t {s_st['t']:.2f}) and Rs {sR['mean']:+,.0f} on the "
             f"train half (t {sR['t']:.2f}). After cost, the overnight decay he saw "
             + ("does not survive a buyback at the open." if s_st["mean"] <= 0 else
                "survives a buyback at the open only within luck." if not v["gate"] else "survives a buyback at the open."))
    worse = s_diff["mean"] < 0
    both = worse and sRd["n"] > 2 and sRd["t"] <= -1
    tail = ""
    lt = v["lt"]
    pts = ""
    if len(lt) and "L_diff" in lt:
        d_pts = abs(lt.loc[lt["signal"], "L_diff"].mean()) / v["units"]
        f_pts = costs.futures_rt_pct() / 100 * v["T"]["S1529"].mean()
        pts = (f" At the last-trade entry that is about {d_pts:.0f} index points a night, "
               f"{'less' if d_pts < f_pts else 'more'} than the {f_pts:.0f} a futures round trip costs.")
    if worse and s_diff["t"] < -2:
        tail = (f" The train half points the same way (t {sRd['t']:.2f}): the index tended to keep going overnight the way the last "
                f"hour went.{pts}" if both else
                f" On the test half the last hour's direction tended to carry on overnight; the train half shows almost nothing "
                f"(t {sRd['t']:.2f}), so it may belong to the recent market only.{pts}")
    say(rep, f"2. His rule is {'the wrong way round' if worse else 'not proven'}: selling the option on the side the last hour moved "
             f"{'lost to' if worse else 'beat'} selling the other side by Rs {abs(s_diff['mean']):,.0f} a night on test "
             f"({s_diff['t']:.2f} luck-wobbles; train Rs {sRd['mean']:+,.0f}, {sRd['t']:.2f}).{tail}")
    if "n" in ld:
        say(rep, f"3. The money is in the first minute. The next morning's first trade sits about {ld['g16']:.0f}% above where the "
                 f"straddle trades a minute later; buying back at 09:16 instead added Rs {ld['d']:+,.0f} a night on {ld['n']} nights, "
                 f"and the day contrast's Rs {s_intra['mean']:+,.0f} is that same first trade. That is the next row to register.")
    else:
        say(rep, f"3. The day contrast, sold at the open and bought back at the close, made Rs {s_intra['mean']:+,.0f} a night on test "
                 f"(t {s_intra['t']:.2f}).")


def report(a):
    scratch = Path(a.scratch)
    units = LOT_UNITS
    f45 = load("f45", "45_real_price_check.py")
    marks, chk = index_marks(scratch)
    spot, opt = load_workbook(scratch)
    panel = read_panel()
    td = marks.index
    w, p = price_nights(panel, marks, units)
    # the calendar kind of every night, from the expiry dates NSE itself printed (used for dropped nights and day groups)
    kind_cal = calendar_kind(td, set(panel.loc[panel["expiry"].isin(td), "expiry"].unique()))
    w["kind_cal"] = [kind_cal.get(t, "ordinary") for t in w.index]
    T, R = p[p.index >= TEST_FROM], p[p.index < TEST_FROM]
    TS, RS = T[T["signal"]], R[R["signal"]]
    s_st, s_rule, s_ctl, s_diff = stats(T["straddle"]), stats(TS["rule"]), stats(TS["control"]), stats(TS["rule_minus_control"])
    s_intra = stats(T["intraday"])
    gate_a = bool(s_st["mean"] > 0 and s_st["t"] > 2)
    gate_b = bool(s_diff["n"] > 2 and s_diff["t"] > 2)
    arm = "rule" if (gate_b and not gate_a) else "straddle"
    idx_T = T["S1529"].mean()
    m_str = MARGIN_STRADDLE_PCT / 100 * idx_T * units
    m_one = MARGIN_SINGLE_PCT / 100 * idx_T * units
    rec = p if arm == "straddle" else p[p["signal"]]
    Tarm = T if arm == "straddle" else TS
    sz = size_on_capital(Tarm[arm], m_str if arm == "straddle" else m_one, record_rs=rec[arm])
    L = sz["risk_lots"]
    s_arm, s_arm_full = stats(Tarm[arm]), stats(rec[arm])
    worst_full = s_arm_full["worst"]
    worst_pct = -worst_full * L / CAPITAL * 100
    gate_c = bool(sz["fits_limit"] and worst_pct <= DD_LIMIT * 100)
    gate = bool((gate_a or gate_b) and gate_c)
    money = s_arm["mean"] > 0
    answer = "YES" if (gate and money) else "NO"
    month_rs = s_arm["per_month"] * L
    fs = fetch_summary(scratch)
    n_days_panel = panel["date"].nunique()
    prev_kind = pd.Series({d1: kind_cal.get(d, "ordinary") for d, d1 in zip(td[:-1], td[1:])})
    rich = richness(opt, spot, prev_kind)
    om = open_match(panel, opt, prev_kind)
    mx = minute_exits(p, opt, units)
    da = day_arm_minutes(p, opt, units)
    co = carry_over(p[p.index >= TEST_FROM], rich, units)

    rep = Report("50_overnight_decay", "Step 50 - sell options at the close, buy back next morning, on real NSE prices, after cost", a.save)
    what = "The at-the-money straddle" if arm == "straddle" else "His rule (sell the call after an up last hour, the put after a down one)"
    verb = "earns" if month_rs >= 0 else "loses"
    luck = "" if (gate or month_rs < 0) else f", not proven at t {s_arm['t']:.2f}"
    rep.headline = (f"Does selling options at the close and buying back next morning make money on REAL prices, after cost? {answer}.\n"
                    + "\n".join(textwrap.wrap(
                        f"{what} {verb} about Rs {abs(month_rs):,.0f} a month on the test capital at {L} lot{'s' if L != 1 else ''}{luck}; "
                        f"worst night Rs {-worst_full * L:,.0f} ({worst_pct:.0f}% of capital), worst run Rs {sz['risk_dd']:,.0f} "
                        f"({sz['risk_dd_pct']:.0f}%" + ("" if sz["fits_limit"] else ", over the 20% limit even at one lot") + ").", WRAP)))
    if co:
        rep.headline += "\n\n" + "\n".join(textwrap.wrap(
            f"But the loss sits in the first minute. The next morning's first trade was {co['r']['ordinary']:.1f}% above the "
            f"straddle's price a minute later on ordinary mornings, {co['r']['weekend or holiday']:.1f}% after weekends and "
            f"{co['r']['into expiry']:.1f}% on expiry mornings. Taking that off every test night's buyback, entered at the 15:29 last "
            f"trade, leaves about Rs {co['mean']:+,.0f} a lot a night (t about {co['t_all']:.1f} once the richness's own uncertainty "
            f"is counted). That is a rough carry-over from one year of minute prices, not evidence: FAIL on the registered rule, and a "
            f"09:16 buyback is the lead for the next row.", WRAP))
    lost_for_good = set(fs.get("days_failed", [])) if fs else set()
    have_days = set(panel["date"].unique())
    untried = [d for d in td if d not in have_days and d not in lost_for_good]
    if untried:
        rep.headline += "\n\n" + "\n".join(textwrap.wrap(
            f"PRELIMINARY: the panel holds {n_days_panel:,} of {len(td):,} trading days (the fetch is still running); every number "
            f"below is on the nights already on disk and will change.", WRAP))
    print("\n" + rep.headline)

    # ------------------------------------------------------------------ the plain-English paragraphs
    prem_T = T["prem_rs"].mean()
    say(rep, f"What was tested. At each day's close, sell a NIFTY straddle (one call and one put at the same strike, so you collect both "
             f"premiums and lose if the index moves far either way) at the money (the strike nearest the index), and buy it back "
             f"at the next morning's first trade. Prices are NSE's bhavcopy (its official end-of-day file of every contract's real "
             f"trades), {len(p):,} nights since February 2019. One lot here is {units} units.")
    s_trn = stats(R["straddle"])
    say(rep, f"What happened. After the discount broker's charges and the bid-ask spread on each leg each way (row 62's measured Rs "
             f"{hs(CLOSE_MINUTE, 2):.2f} a unit at the close; the 09:15 first trade keeps a cautious Rs {hs(OPEN_MINUTE, 2):.2f}), the "
             f"straddle made Rs {s_st['mean']:+,.0f} a lot a night on the test half (2024 on, {s_st['n']} nights) at a t-stat of "
             f"{s_st['t']:.2f} (the average over its luck-wobble; above 2 is rarely luck), and Rs {s_trn['mean']:+,.0f} on the train "
             f"half (t {s_trn['t']:.2f}). His rule made Rs {s_rule['mean']:+,.0f} a night, the opposite leg Rs {s_ctl['mean']:+,.0f}. "
             f"Sold by day instead, open to close, the straddle made Rs {s_intra['mean']:+,.0f} (t {s_intra['t']:.2f}).")
    WHY_PARAGRAPHS(rep, locals())

    # ------------------------------------------------------------------ the rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    doc = __doc__
    rep.text("```\n" + doc[doc.index("ROADMAP ROW 50"):doc.index("Run:")].rstrip() + "\n```")

    # ------------------------------------------------------------------ the panel
    rep.h("The daily option panel: what was fetched from NSE", 2)
    fetched = pd.to_datetime(panel["fetched"])
    say(rep, f"Source: NSE's F&O bhavcopy, fetched with file 45's code on {fetched.min().date()}"
             + (f" to {fetched.max().date()}" if fetched.max() != fetched.min() else "")
             + ": the legacy file before 2024-01-02 and the UDiFF file from then, at these two addresses.")
    rep.text("\n".join(f"- {u}" for u in (f45.LEGACY_URL, f45.UDIFF_URL)))
    traded = (panel["contracts"] > 0).mean() * 100
    say(rep, f"Kept: data/options/nifty_daily_panel.csv.gz, {len(panel):,} contract rows on {n_days_panel:,} of the {len(td):,} "
             f"trading days from {td.min().date()} to {td.max().date()} ({PANEL.stat().st_size / 1e6:.1f} MB): every NIFTY option "
             f"expiring within 30 days, strikes within 8% of the close, with its open interest (contracts still open at the day's "
             f"end). {traded:.0f}% of rows traded that day; the rest carry NSE's theoretical price and are never used.")
    if fs:
        nf = len(fs["days_failed"])
        say(rep, f"The fetch log: {fs['days_ok']:,} days read in {fs['requests']:,} requests between {fs['first_ts']} and "
                 f"{fs['last_ts']} (IST), {fs['retried']} needing a retry"
                 + (f"; {nf} not on disk after every retry: " + ", ".join(f"{d.date()} ({fs['why_failed'][d]})" for d in fs["days_failed"][:8])
                    + ("" if nf <= 8 else ", ...") + "." if nf else "; none failed for good.")
                 + (f" The marker {MARKER.name} reads: {MARKER.read_text().splitlines()[0]}, {MARKER.read_text().splitlines()[1]}."
                    if MARKER.exists() else " The pre-expiry marker is not written yet."))

    # ------------------------------------------------------------------ coverage
    rep.h("Which nights were priced", 2)
    say(rep, "One row is one outcome for a night (a pair of back-to-back trading days); the columns split the nights by type. "
             "A night is priced only if one strike's call and put both traded on both days.")
    order = ["priced at the strike nearest 15:29", "priced at a nearby traded strike",
             "dropped: no strike within 100 points traded on both days", "dropped: the contract is not listed next day",
             "dropped: touches a short special session", "dropped: NSE's file for a day is not on disk",
             "dropped: before NIFTY weekly options began", "dropped: no weekly contract listed"]
    kcol = w["kind"].where(w["kind"].notna(), w["kind_cal"])
    crow = []
    for o in order:
        sub = w[w["status"] == o]
        if o.startswith("dropped") and len(sub) == 0:
            continue
        r = {"outcome": o}
        for k in KINDS:
            r[k] = int((kcol[sub.index] == k).sum())
        r["all nights"] = len(sub)
        crow.append(r)
    tot = {"outcome": "all nights in the calendar", **{k: int((kcol == k).sum()) for k in KINDS}, "all nights": len(w)}
    rep.table(pd.DataFrame(crow + [tot]).set_index("outcome"), floatfmt="g")
    n_rel = int(p["relabelled"].sum()) if "relabelled" in p else 0
    say(rep, f"What this table says: {of(len(p), len(w))} nights carry real traded prices on both days, "
             f"{int((p['dist'] > 0).sum())} of them at a strike next to the 15:29 one. The strike came from the minute file on "
             f"{int((p['src'] == 'minute file').sum())} nights, the workbook on {int((p['src'] == 'workbook').sum())}, and NSE's "
             f"official close (flagged) on {int((p['src'] == 'official close (no minute data)').sum())}"
             + (f"; {n_rel} night{'s' if n_rel != 1 else ''} matched a contract NSE re-dated for a holiday." if n_rel else "."))
    say(rep, f"The two minute sources agree: on the {chk['n']} days both hold, the 15:29 close is identical on {chk['within1']}; the "
             f"workbook's index sheet runs to {chk['minute_end'].date()}, two days past the date in the rule. The short special sessions "
             f"dropped are the Muhurat evenings, two Saturday test sessions and the 2021-02-24 outage day.")
    n_aug = int((p.index >= pd.Timestamp("2026-08-03")).sum())
    n_late = int((p.index > chk["minute_end"]).sum())
    say(rep, f"Two regime notes. The {n_late} priced nights after {chk['minute_end'].date()} have no minute data, so no last-hour "
             f"signal; {n_aug} of them start on or after 2026-08-03, when F&O began closing at 15:40 and NSE's close became the "
             f"15:10-15:40 average. The one-minute checks below use 2025-26 days only; the 2019-2023 files are assumed to follow the "
             f"same rules.")

    # ------------------------------------------------------------------ literature and facts (Part 2)
    rep.h("What the research and the exchange say (web sources, validate before quoting)", 2)
    for head, para, urls in LIT:
        say(rep, f"{head} {para}")
        rep.text("\n".join(f"Source: Web - {u}" for u in urls))
    say(rep, f"Lot size. {LOT_NOTE}")
    rep.text("\n".join(f"Source: Web - {u}" for u in LOT_URLS))
    say(rep, MARGIN_NOTE)
    rep.text("\n".join(f"Source: Web - {u}" for u in MARGIN_URLS))

    # ------------------------------------------------------------------ what the bhavcopy close is
    rep.h("What NSE's closing price for an option really is", 2)
    j = close_definition(panel, opt, kind_cal)
    if len(j):
        say(rep, "One row is one kind of day in the one-minute workbook's year; every contract both sources hold that traded that day is "
                 "compared. Each pair of columns sets NSE's close against one price from the minute bars: the 15:29 close, or the "
                 "volume-weighted average of the 15:00-15:29 bars. 'Within 1%' is the share of contract-days that agree to 1%.")
        crows = []
        groups = ["a day before an ordinary night", "a day before a weekend or holiday", "the day before expiry",
                  "expiry day, the contract expiring that day"]
        for gname in groups + ["every day"]:
            jj = j if gname == "every day" else j[j["group"] == gname]
            if not len(jj):
                continue
            r = {"kind of day": gname, "contract-days": len(jj)}
            for col, lab in (("bar1529", "15:29 close"), ("vwap30", "15:00-15:29 average")):
                d = jj["close"] - jj[col]
                r[f"{lab}: within 1%"] = f"{(d.abs() <= 0.01 * jj[col]).mean() * 100:.0f}%"
                r[f"{lab}: median gap, Rs"] = f"{d.abs().median():.2f}"
            ud = jj[jj["last"].notna()]
            d = ud["last"] - ud["bar1529"]
            r["NSE's last trade equals the 15:29 close"] = f"{(d.abs() <= 0.051).mean() * 100:.0f}%" if len(ud) else "-"
            crows.append(r)
        rep.table(pd.DataFrame(crows).set_index("kind of day"), floatfmt="g")
        ne = j[j["group"] != "expiry day, the contract expiring that day"]
        dd, dv = ne["close"] - ne["bar1529"], ne["close"] - ne["vwap30"]
        say(rep, f"What this table says: NSE's closing price of an option is the volume-weighted average of its last 30 minutes, not the "
                 f"last trade. Away from expiry day it sits within 1% of that average on {(dv.abs() <= 0.01 * ne['vwap30']).mean() * 100:.0f}% "
                 f"of {len(ne):,} contract-days but a median Rs {dd.abs().median():.2f} a unit from the 15:29 close. NSE's separate "
                 f"last-traded price is the 15:29 close. On expiry day the option is worth a few rupees by then, so 1% is a few paise.")
        CLOSE_DEF_EXTRA(rep, locals())

    # ------------------------------------------------------------------ the money: straddle, call, put, and the day contrast
    rep.h("The money, one lot, after cost: selling at the close and buying back at the next open", 2)
    say(rep, f"One row is one way of selling, on one half of the record. Every figure is after the exact the discount broker charge on that "
             f"night's real premiums plus the measured half-spread on each leg each way (about Rs {p['spread_straddle_rs'].mean():.0f} a "
             f"night for the straddle, Rs {p['spread_straddle_rs'].mean() / 2:.0f} for one leg; most of it is the 09:15 buyback's "
             f"Rs {hs(OPEN_MINUTE, 2):.2f} a unit). The last row of each half is the contrast: the same straddle sold at the day's open "
             f"and bought back at its close. "
             f"Test nights: {', '.join(f'{int((T.kind == k).sum())} {k}' for k in KINDS)}; train: "
             f"{', '.join(f'{int((R.kind == k).sum())} {k}' for k in KINDS)}.")
    mrows = []
    for lab, d in (("TEST 2024 on", T), ("TRAIN 2019-2023", R)):
        for col, name in (("straddle", "straddle"), ("call", "call alone"), ("put", "put alone"),
                          ("intraday", "straddle sold at the open, bought at the close (day, not night)")):
            mrows.append(by_kind_row(f"{lab}: {name}", d, col))
    head = {k: f"{k}: Rs a night (t)" for k in KINDS}
    mt = pd.DataFrame(mrows).set_index("arm")
    rep.table(mt, floatfmt="g")
    s_full = stats(p["straddle"])
    say(rep, f"What this table says: sold at the close and bought back at the open, the straddle made Rs {s_st['mean']:+,.0f} a night "
             f"on test (t {s_st['t']:.2f}) and Rs {stats(R['straddle'])['mean']:+,.0f} on train (t {stats(R['straddle'])['t']:.2f}); "
             f"across all {s_full['n']:,} nights Rs {s_full['mean']:+,.0f} (t {s_full['t']:.2f}). Sold during the day instead it made "
             f"Rs {s_intra['mean']:+,.0f} on test (t {s_intra['t']:.2f}).")
    s_nc = stats(T["straddle_nextclose"])
    say(rep, f"A sensitivity, never the grade: held to the next day's closing average instead of the open, the test straddle makes "
             f"Rs {s_nc['mean']:+,.0f} a night (t {s_nc['t']:.2f}).")

    # ------------------------------------------------------------------ his rule
    rep.h("His rule against its control", 2)
    say(rep, "One row is his rule, the opposite choice on the very same nights, or the difference between them, night by night. "
             "Only nights with a last-hour signal count: one-minute data to 2026-07-02, and a 15:29 close different from the 14:29 one. "
             f"Test nights: {', '.join(f'{int((TS.kind == k).sum())} {k}' for k in KINDS)}; train: "
             f"{', '.join(f'{int((RS.kind == k).sum())} {k}' for k in KINDS)}.")
    rrows = []
    for lab, d in (("TEST 2024 on", TS), ("TRAIN 2019-2023", RS)):
        rrows.append(by_kind_row(f"{lab}: his rule (up hour: sell the call; down: the put)", d, "rule"))
        rrows.append(by_kind_row(f"{lab}: control (up hour: sell the put; down: the call)", d, "control"))
        rrows.append(by_kind_row(f"{lab}: his rule minus control", d, "rule_minus_control"))
    rt = pd.DataFrame(rrows).set_index("arm")
    rt = rt.rename(columns={"nights that made money": "nights that made money (last row: nights the rule won)"})
    rep.table(rt, floatfmt="g")
    s_diff_R = stats(RS["rule_minus_control"])
    say(rep, f"What this table says: on test his rule made Rs {s_rule['mean']:+,.0f} a night and the control Rs {s_ctl['mean']:+,.0f}, "
             f"a gap of Rs {s_diff['mean']:+,.0f} at {s_diff['t']:.2f} luck-wobbles; on train the gap was Rs {s_diff_R['mean']:+,.0f} "
             f"at {s_diff_R['t']:.2f}. The last hour was up on {of((TS['hour'] == 'UP').sum(), len(TS))} test nights.")

    # ------------------------------------------------------------------ entry at the last trade (test half, UDiFF only)
    lt = T[(T["ce_last_t"] > 0) & (T["pe_last_t"] > 0)].copy()
    if len(lt) >= 10:
        rep.h("A check on the entry price: NSE's last trade at 15:29 instead of its closing average (test half)", 2)
        hi_, ho_ = lt["h_in"], lt["h_open1"]
        lt["L_straddle"] = [leg_pnl(a + b, c + d, 2, units, x, y) for a, b, c, d, x, y in
                            zip(lt["ce_last_t"], lt["pe_last_t"], lt["ce_out"], lt["pe_out"], hi_, ho_)]
        lt["L_call"] = [leg_pnl(a, c, 1, units, x, y) for a, c, x, y in zip(lt["ce_last_t"], lt["ce_out"], hi_, ho_)]
        lt["L_put"] = [leg_pnl(b, d, 1, units, x, y) for b, d, x, y in zip(lt["pe_last_t"], lt["pe_out"], hi_, ho_)]
        lt["L_rule"] = np.where(lt["hour"] == "UP", lt["L_call"], np.where(lt["hour"] == "DOWN", lt["L_put"], np.nan))
        lt["L_control"] = np.where(lt["hour"] == "UP", lt["L_put"], np.where(lt["hour"] == "DOWN", lt["L_call"], np.nan))
        lt["L_diff"] = lt["L_rule"] - lt["L_control"]
        say(rep, f"One row is one way of selling on the test half, entered at the last trade NSE printed for that contract (its 15:29 "
                 f"price) instead of the 30-minute closing average; the buyback is still the next open, with the same cost. This is a "
                 f"sensitivity, never the grade; {len(lt)} of {len(T)} test nights carry a last trade on both legs.")
        ltrows = [by_kind_row("straddle", lt, "L_straddle"), by_kind_row("call alone", lt, "L_call"), by_kind_row("put alone", lt, "L_put"),
                  by_kind_row("his rule", lt[lt["signal"]], "L_rule"), by_kind_row("control", lt[lt["signal"]], "L_control"),
                  by_kind_row("his rule minus control", lt[lt["signal"]], "L_diff")]
        rep.table(pd.DataFrame(ltrows).set_index("arm"), floatfmt="g")
        sL, sLd = stats(lt["L_straddle"]), stats(lt.loc[lt["signal"], "L_diff"])
        say(rep, f"What this table says: entered at the 15:29 last trade the test straddle makes Rs {sL['mean']:+,.0f} a night "
                 f"(t {sL['t']:.2f}) against Rs {s_st['mean']:+,.0f} at the closing average, and his rule "
                 f"{'trails' if sLd['mean'] < 0 else 'beats'} the control by Rs {abs(sLd['mean']):,.0f} (t {sLd['t']:.2f}) against "
                 f"Rs {abs(s_diff['mean']):,.0f} (t {s_diff['t']:.2f}) at the closing average.")
    else:
        lt = pd.DataFrame()

    # ------------------------------------------------------------------ when to buy back: the open against the first minutes
    rep.h("When to buy back: the first trade against the first minutes (one-minute workbook)", 2)
    if len(rich):
        say(rep, "One row is one kind of morning in the workbook's year, at the workbook's at-the-money strike: how far the straddle's "
                 "first trade at 09:15 sat above its price at the end of the 09:16, 09:20 and 09:30 minutes, as a percent of that "
                 "first trade. Plus means the first trade was rich, so a buyer does better by waiting.")
        rrows2 = []
        for gname in ["after an ordinary night", "after a weekend or holiday", "expiry day"]:
            rr = rich[rich["group"] == gname]
            if not len(rr):
                continue
            row = {"kind of morning": gname, "mornings": len(rr), "first trade, Rs a lot": f"{rr['first'].mean() * units:,.0f}"}
            for c, lab in (("c556", "09:16"), ("c560", "09:20"), ("c570", "09:30")):
                gp = (rr["first"] - rr[c]) / rr["first"] * 100
                row[f"first trade above {lab}, %"] = f"{gp.mean():+.1f} (t {tstat(gp):.1f})"
            row["mornings the first trade was above 09:16"] = of(((rr["first"] - rr["c556"]) > 0).sum(), len(rr))
            rrows2.append(row)
        for row in rrows2:
            oo = om[om["group"] == row["kind of morning"]]
            row["NSE's open equals the 09:15 first trade (contract-days)"] = of(oo["match"].sum(), len(oo)) if len(oo) else "-"
        rep.table(pd.DataFrame(rrows2).set_index("kind of morning"), floatfmt="g")
        o_ = rich[rich["group"] != "expiry day"]
        g16 = ((o_["first"] - o_["c556"]) / o_["first"] * 100).mean()
        g30 = ((o_["first"] - o_["c570"]) / o_["first"] * 100).mean()
        e_ = rich[rich["group"] == "expiry day"]
        e16 = ((e_["first"] - e_["c556"]) / e_["first"] * 100).mean() if len(e_) else np.nan
        say(rep, f"What this table says: on the {len(o_)} non-expiry mornings the first trade sat {g16:+.1f}% above the 09:16 price "
                 f"and {g30:+.1f}% above 09:30; on the {len(e_)} expiry mornings {e16:+.1f}% above 09:16 (the richness file 48 found).")
    if len(mx) >= 5:
        say(rep, "One row is one buyback time for the overnight straddle, on the nights where the workbook holds the very contract sold "
                 "(same strike and expiry) on the next morning; every row uses the same nights, entry and cost. Those are mostly "
                 "nights the index did not gap far, so compare the rows with each other, not with the tables above.")
        xrows = []
        for c, lab in (("exit open", "at the first trade (NSE's open, the registered exit)"), ("exit 09:16", "at the 09:16 close"),
                       ("exit 09:20", "at the 09:20 close"), ("exit 09:30", "at the 09:30 close"),
                       ("exit next close", "at the next day's closing average")):
            xrows.append(by_kind_row(lab, mx, c, first="buy back"))
        rep.table(pd.DataFrame(xrows).set_index("buy back"), floatfmt="g")
        best = max(("exit open", "exit 09:16", "exit 09:20", "exit 09:30"), key=lambda c: mx[c].mean())
        say(rep, f"What this table says: on these {len(mx)} nights ({mx.index.min().date()} to {mx.index.max().date()}) buying back at "
                 f"the open made Rs {mx['exit open'].mean():+,.0f} a night, at 09:16 Rs {mx['exit 09:16'].mean():+,.0f}, at 09:20 "
                 f"Rs {mx['exit 09:20'].mean():+,.0f} and at 09:30 Rs {mx['exit 09:30'].mean():+,.0f}; the best of the four was "
                 f"{best.replace('exit ', '')}.")
    if len(da) >= 5:
        say(rep, f"The same first-trade effect flatters the day contrast, which SELLS at the open. On the {len(da)} workbook days whose "
                 f"day straddle the workbook holds, it made Rs {da['day open'].mean():+,.0f} sold at the first trade, Rs "
                 f"{da['day 09:16'].mean():+,.0f} sold at the 09:16 close and Rs {da['day 09:30'].mean():+,.0f} at 09:30 (t "
                 f"{tstat(da['day open']):.2f}, {tstat(da['day 09:16']):.2f} and {tstat(da['day 09:30']):.2f}).")

    # ------------------------------------------------------------------ sizing on the test capital
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One row is a position size. Margin is the verified {MARGIN_STRADDLE_PCT:.0f}% of the contract value for the straddle and "
             f"{MARGIN_SINGLE_PCT:.0f}% for one option, about Rs {m_str:,.0f} and Rs {m_one:,.0f} a lot at test-period index levels. "
             f"Risk-managed is the most lots whose worst losing run since 2019 stays at or under {DD_LIMIT * 100:.0f}% of capital; "
             f"all-in is the most the margin allows. Profit is the test-half monthly average; each size trades every night type.")
    zrows = []
    for lab, col, marg, TT, full in (("straddle", "straddle", m_str, T, p), ("his rule", "rule", m_one, TS, p[p["signal"]])):
        z = size_on_capital(TT[col], marg, record_rs=full[col])
        sT, sF = stats(TT[col]), stats(full[col])
        for size, n in (("risk-managed", z["risk_lots"]), ("all-in", z["all_in_lots"])):
            zrows.append({"size": f"{lab}, {size}", "lots": n, "margin needed, Rs": f"{marg * n:,.0f}",
                          "profit per month, Rs": rs(sT["per_month"] * n), "worst single night, Rs": f"{sF['worst'] * n:,.0f}",
                          "worst single night, % of capital": f"{-sF['worst'] * n / CAPITAL * 100:.1f}",
                          "worst losing run, Rs": f"-{z['dd_per_lot'] * n:,.0f}",
                          "worst losing run, % of capital": f"{z['dd_per_lot'] * n / CAPITAL * 100:.0f}"})
    rep.table(pd.DataFrame(zrows).set_index("size"), floatfmt="g")
    say(rep, f"What this table says: at {L} lot{'s' if L != 1 else ''} the {'straddle' if arm == 'straddle' else 'rule'}'s worst single "
             f"night on record costs {worst_pct:.1f}% of capital and its worst run {sz['risk_dd_pct']:.0f}%. A losing run is a drawdown: "
             f"the largest fall from a high point of the running total to a later low."
             + ("" if sz["fits_limit"] else " Even one lot breaks the 20% limit, so the risk-managed row is shown at one lot."))

    # ------------------------------------------------------------------ ten worst nights
    rep.h("The ten worst nights for the straddle", 2)
    say(rep, "One row is one of the ten worst nights on record for one lot of the straddle: the index at 15:29, where it opened next "
             "morning, the strike sold, the premium collected, what buying back at the open cost, and the loss after cost.")
    wn = p.nsmallest(10, "straddle")
    wt = pd.DataFrame({"night": [f"{a:%Y-%m-%d} to {b:%Y-%m-%d}" for a, b in zip(wn.index, wn["t1"])], "type": wn["kind"].values,
                       "index at 15:29": wn["S1529"].map(lambda v: f"{v:,.0f}").values,
                       "index at the next open": wn["off_open_t1"].map(lambda v: f"{v:,.0f}").values,
                       "overnight move, %": wn["gap_pct"].map(lambda v: f"{v:+.2f}").values,
                       "strike sold": wn["K"].map(lambda v: f"{v:,.0f}").values,
                       "premium collected, Rs": (wn["prem_rs"]).map(lambda v: f"{v:,.0f}").values,
                       "paid to buy back, Rs": ((wn["ce_out"] + wn["pe_out"]) * units).map(lambda v: f"{v:,.0f}").values,
                       "loss after cost, Rs": wn["straddle"].map(rs).values,
                       f"at {L} lot{'s' if L != 1 else ''}, % of capital": (-wn["straddle"] * L / CAPITAL * 100).map(lambda v: f"{v:.1f}").values})
    rep.table(wt.set_index("night"), floatfmt="g")
    flat_w = wn[wn["gap_pct"].abs() < 0.5]
    say(rep, f"What this table says: the worst night lost {-wn['straddle'].iloc[0] / wn['prem_rs'].iloc[0]:.1f} times the premium "
             f"collected; {int((wn['kind'] != 'ordinary').sum())} of the ten were weekend, holiday or into-expiry nights, and the "
             f"index moved a median {wn['gap_pct'].abs().median():.1f}% overnight on them.")
    if len(flat_w):
        legs_ = [(r["t1"], leg, r["K"], r[f"{leg}_out"], r[f"{leg}_out_close"]) for _, r in flat_w.iterrows() for leg in ("ce", "pe")]
        d1, leg, k_, o_, c_ = max(legs_, key=lambda x: x[3] / max(x[4], 0.05))
        say(rep, f"{len(flat_w)} of the ten came with the index almost flat, when a leg's first trade printed far above its value: on "
                 f"{d1:%Y-%m-%d} the {k_:,.0f} {'call' if leg == 'ce' else 'put'} first traded at Rs {o_:,.2f} and closed that day at "
                 f"Rs {c_:,.2f}. A buyer at 09:15:00 can be filled at such a print.")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    fails = []
    if not gate_a:
        fails.append(f"the test straddle makes Rs {s_st['mean']:+,.0f} a night at t {s_st['t']:.2f}, not a profit with t above 2")
    if not gate_b:
        fails.append(f"his rule {'trails' if s_diff['t'] < 0 else 'beats'} its control by {abs(s_diff['t']):.2f} luck-wobbles, "
                     f"{'instead of beating it by' if s_diff['t'] < 0 else 'not'} more than 2")
    if (gate_a or gate_b) and not gate_c:
        fails.append(f"the worst night is {worst_pct:.0f}% of capital at the risk-managed size")
    say(rep, f"{'PASS' if gate else 'FAIL'}. Row 50 needs, on its test half, either the straddle bought back at the open to make a profit "
             f"after cost with t above 2, or his rule to beat its control by more than 2 luck-wobbles, and the worst night at the "
             f"risk-managed size no worse than 20% of capital. " + ("It holds." if gate else "It fails: " + "; and ".join(fails) + "."))
    VERDICT_EXTRA(rep, locals())

    rep.h("The three things to take away", 2)
    TAKEAWAYS(rep, locals())
    return rep, locals()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--fetch-only", action="store_true")
    ap.add_argument("--scratch", default=SCRATCH)
    ap.add_argument("--merge-every", type=int, default=40)
    ap.add_argument("--limit", type=int, default=0, help="fetch at most this many days (a test run)")
    a = ap.parse_args()
    if a.fetch_only:
        fetch_panel(Path(a.scratch), a.merge_every, a.limit)
        return
    rep, v = report(a)
    rep.save()


if __name__ == "__main__":
    main()
