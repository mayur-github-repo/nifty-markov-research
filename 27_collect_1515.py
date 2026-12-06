"""
Step 27 collector - build the forward series of NIFTY 50 prints at 15:15 IST (roadmap row 27).

WHAT IT DOES
Yahoo Finance keeps 1-minute bars for ^NSEI for about the last 7 calendar days. This script downloads those bars,
takes each finished trading day's bar stamped 15:15 IST (bars are stamped by their OPEN minute, same as the Kaggle
minute file, and the last bar of a session is 15:29), and appends one row per NEW date to

    data/NIFTY 50_1515.csv     columns: date, price_1515, source_bar_time, fetched_at_ist, open_0915, prev_close_1529

    price_1515       close of the 15:15 bar (the price the rule is decided at, and the entry price)
    source_bar_time  "15:15" normally; if that minute is missing, the last bar at or before 15:15 is used and its
                     time is stored here, which is the flag
    fetched_at_ist   when this row was written (IST)
    open_0915        open of that day's 09:15 bar (the EXIT price for the previous night's position); NaN if absent
    prev_close_1529  close of the previous trading day's 15:29 bar from the same download (yesterday's close, the
                     reference for D(t) > 0); NaN when the previous day is not in the 7-day window (first row only).
                     An empty prev_close_1529 is therefore the SENTINEL for "the row above is not the prior session":
                     a scorer must not pair the row above with this one as an overnight

So one file scores the whole forward test: state(t) = price_1515(t) > prev_close_1529(t); return(t) =
open_0915(t+1) / price_1515(t) - 1; every night is a control; D(t) <= 0 nights are the other control.

WHEN TO RUN                                run once a day after 16:00 IST:   .venv/bin/python 27_collect_1515.py
It does not have to run at 15:15, and it must not: a bar from a still-open session can be revised. Guards:
  - a date equal to today's IST date is skipped when the clock is before 16:00 IST
  - a day with fewer than 300 bars in the download is skipped (partial feed / special session), reported, not stored
  - a day with no bar at or before 15:15 is skipped
Idempotent: only dates not already in the CSV are appended; running twice adds nothing and rewrites nothing.
Missing a day: Yahoo's window is ~7 calendar days, so a run at least once a week is enough to lose nothing;
a longer gap loses those days for good (no other source of 15:15 prints exists in this project).
NEVER writes to data/NIFTY 50_yahoo_daily.csv (that file is the daily snapshot of 11_forward_test.py / 15_today.py).
No scheduled task is created by this project; the user runs the command by hand or in their own scheduler.

Flags:  --dry-run   fetch and print what would be appended, write nothing
"""
import argparse
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from mclib import DATA

IST = ZoneInfo("Asia/Kolkata")
OUT = DATA / "NIFTY 50_1515.csv"
TICKER = "^NSEI"
SETTLED_HOUR = 16          # a day counts as finished only from 16:00 IST
MIN_BARS = 300             # same rule as mclib.load_tradeable_daily
COLUMNS = ["date", "price_1515", "source_bar_time", "fetched_at_ist", "open_0915", "prev_close_1529"]


def fetch_minute_bars() -> pd.DataFrame:
    """Last ~7 days of 1-minute ^NSEI bars, index converted to IST, columns open/high/low/close."""
    try:
        import yfinance as yf
    except ImportError:
        sys.exit("yfinance is not installed in .venv; run: .venv/bin/python -m pip install yfinance")
    raw = yf.download(TICKER, period="7d", interval="1m", auto_adjust=False, progress=False)
    if raw is None or len(raw) == 0:
        sys.exit(f"ERROR: yfinance returned no 1-minute bars for {TICKER}. Yahoo may have withdrawn 1m history for this "
                 f"index, or the network is down. Nothing was written. Try again later; if it persists, the 15:15 series "
                 f"needs another source.")
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)
    raw = raw[["Open", "High", "Low", "Close"]].rename(columns=str.lower)
    idx = pd.DatetimeIndex(raw.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx
    raw.index = idx.tz_convert(IST)
    raw = raw.dropna(subset=["close"]).sort_index()
    raw = raw.between_time("09:15", "15:30")
    return raw


def rows_from_bars(bars: pd.DataFrame, now_ist: datetime) -> tuple[list, list]:
    """One candidate row per finished day in the download. Returns (rows, notes)."""
    rows, notes = [], []
    prev_close = None
    for day, b in bars.groupby(bars.index.normalize()):
        d = day.date()
        if d == now_ist.date() and now_ist.hour < SETTLED_HOUR:
            notes.append(f"{d}: today, clock reads {now_ist:%H:%M} IST < {SETTLED_HOUR:02d}:00, session not finished - skipped")
            prev_close = None                       # tomorrow's run will see this day complete
            continue
        if len(b) < MIN_BARS:
            notes.append(f"{d}: only {len(b)} bars (< {MIN_BARS}) - skipped, not stored")
            prev_close = None
            continue
        upto = b.between_time("09:15", "15:15")
        if len(upto) == 0:
            notes.append(f"{d}: no bar at or before 15:15 - skipped")
            prev_close = None
            continue
        bar_time = upto.index[-1].strftime("%H:%M")
        if bar_time != "15:15":
            notes.append(f"{d}: no 15:15 bar, used the {bar_time} bar instead (flagged in source_bar_time)")
        o = b.between_time("09:15", "09:15")
        open_0915 = float(o["open"].iloc[0]) if len(o) else float("nan")
        if not len(o):
            notes.append(f"{d}: no 09:15 bar, open_0915 left empty")
        if prev_close is None:
            notes.append(f"{d}: previous trading day not in this download, prev_close_1529 left empty")
        rows.append({"date": str(d), "price_1515": round(float(upto["close"].iloc[-1]), 2), "source_bar_time": bar_time,
                     "fetched_at_ist": now_ist.strftime("%Y-%m-%d %H:%M"), "open_0915": round(open_0915, 2),
                     "prev_close_1529": round(prev_close, 2) if prev_close is not None else float("nan")})
        prev_close = float(b["close"].iloc[-1])
    return rows, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="fetch and show what would be appended; write nothing")
    a = ap.parse_args()
    now_ist = datetime.now(IST)

    bars = fetch_minute_bars()
    days = sorted({d.date() for d in bars.index.normalize()})
    print(f"[fetched {len(bars):,} one-minute bars for {TICKER}, {days[0]} to {days[-1]}, {len(days)} day(s), at {now_ist:%Y-%m-%d %H:%M} IST]")
    rows, notes = rows_from_bars(bars, now_ist)
    for n in notes:
        print("  note:", n)

    existing = pd.read_csv(OUT, dtype={"date": str}) if OUT.exists() else pd.DataFrame(columns=COLUMNS)
    have = set(existing["date"])
    new = [r for r in rows if r["date"] not in have]
    for r in rows:
        tag = "NEW " if r["date"] not in have else "have"
        print(f"  {tag} {r['date']}  15:15 bar={r['source_bar_time']} close={r['price_1515']:.2f}  "
              f"open_0915={r['open_0915']:.2f}  prev_close_1529={r['prev_close_1529']:.2f}")
    if a.dry_run:
        print(f"[dry run: {len(new)} row(s) would be appended to {OUT.relative_to(DATA.parent)}; nothing written]")
        return
    if not new:
        print(f"[0 rows added; {OUT.relative_to(DATA.parent)} unchanged with {len(existing)} row(s)]")
        return
    out = pd.concat([existing, pd.DataFrame(new)], ignore_index=True)[COLUMNS].sort_values("date")
    out.to_csv(OUT, index=False)
    print(f"[{len(new)} row(s) added; {OUT.relative_to(DATA.parent)} now has {len(out)} row(s), "
          f"{out['date'].iloc[0]} to {out['date'].iloc[-1]}]")


if __name__ == "__main__":
    main()
