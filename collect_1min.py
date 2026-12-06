"""
Full-day 1-minute NIFTY 50 collector - builds a clean FORWARD minute set that no backtest in this project has read.

WHY IT EXISTS
The Kaggle minute file ends 2026-05-15 and the real-option workbook's spot sheet ends 2026-06-30; every intraday
backtest in this project has read those. Row 54 (the 15:00 late-day selling pattern) and any other intraday idea can
only be graded honestly on minutes nobody has looked at. The two older collectors keep slices only: 27 keeps the
15:15 print, 33 keeps 09:15-09:54. This one keeps the WHOLE session, 09:15 to 15:29, one row per minute.

    data/NIFTY 50_1min_forward.csv     columns: date, time, open, high, low, close

Bars are stamped by their opening minute, the same convention as the Kaggle file and the older collectors, so the
bar labelled 15:00 covers 15:00:00-15:00:59.

WHEN TO RUN      at least once a week, any time after 16:00 IST:     .venv/bin/python collect_1min.py
Yahoo keeps 1-minute bars for ^NSEI for only about the last 7 calendar days, so a gap longer than a week loses those
days for good. Running every evening is safest and costs nothing.
Guards: today is skipped before 16:00 IST (a live session's bars can still be revised); a day with fewer than 300
bars is skipped and reported (partial feed or special session); duplicate stamps keep the first. Idempotent: only
dates not already stored are appended. Source is Yahoo, never NSE. Writes no other file.

Flags:  --dry-run   fetch and print what would be appended, write nothing
"""
import argparse
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from mclib import DATA

IST = ZoneInfo("Asia/Kolkata")
OUT = DATA / "NIFTY 50_1min_forward.csv"
TICKER = "^NSEI"
SETTLED_HOUR = 16
MIN_BARS = 300
COLUMNS = ["date", "time", "open", "high", "low", "close"]


def fetch_minute_bars() -> pd.DataFrame:
    try:
        import yfinance as yf
    except ImportError:
        sys.exit("yfinance is not installed in .venv; run: .venv/bin/python -m pip install yfinance")
    raw = yf.download(TICKER, period="7d", interval="1m", auto_adjust=False, progress=False)
    if raw is None or len(raw) == 0:
        sys.exit(f"ERROR: Yahoo returned no 1-minute bars for {TICKER}. Nothing was written. Try again later.")
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)
    raw = raw[["Open", "High", "Low", "Close"]].rename(columns=str.lower)
    idx = pd.DatetimeIndex(raw.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx
    raw.index = idx.tz_convert(IST)
    return raw.dropna(subset=["close"]).sort_index().between_time("09:15", "15:29")


def finished_days(bars: pd.DataFrame, now_ist: datetime) -> tuple[dict, list]:
    days, notes = {}, []
    for day, b in bars.groupby(bars.index.normalize()):
        d = str(day.date())
        if day.date() == now_ist.date() and now_ist.hour < SETTLED_HOUR:
            notes.append(f"{d}: today, {now_ist:%H:%M} IST is before {SETTLED_HOUR:02d}:00, session not settled - skipped")
            continue
        b = b[~b.index.duplicated(keep="first")]
        if len(b) < MIN_BARS:
            notes.append(f"{d}: only {len(b)} bars (< {MIN_BARS}) - skipped, not stored")
            continue
        days[d] = pd.DataFrame({"date": d, "time": [t.strftime("%H:%M") for t in b.index],
                                "open": b["open"].round(2).to_numpy(), "high": b["high"].round(2).to_numpy(),
                                "low": b["low"].round(2).to_numpy(), "close": b["close"].round(2).to_numpy()})
    return days, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="fetch and show what would be appended; write nothing")
    a = ap.parse_args()
    now_ist = datetime.now(IST)
    bars = fetch_minute_bars()
    dates = sorted({d.date() for d in bars.index.normalize()})
    print(f"[fetched {len(bars):,} one-minute bars, {dates[0]} to {dates[-1]}, {len(dates)} day(s), at {now_ist:%Y-%m-%d %H:%M} IST]")
    days, notes = finished_days(bars, now_ist)
    for n in notes:
        print("  note:", n)
    existing = pd.read_csv(OUT, dtype={"date": str, "time": str}) if OUT.exists() else pd.DataFrame(columns=COLUMNS)
    have = set(existing["date"])
    new = [df for d, df in days.items() if d not in have]
    for d, df in days.items():
        print(f"  {'NEW ' if d not in have else 'have'} {d}  {len(df)} bars  first {df.iloc[0]['time']}  last {df.iloc[-1]['time']}")
    if a.dry_run:
        print(f"[dry run: {len(new)} day(s) would be appended; nothing written]")
        return
    if not new:
        print(f"[nothing new; {OUT.name} holds {len(have)} day(s)]")
        return
    out = pd.concat([existing, *new], ignore_index=True)[COLUMNS].sort_values(["date", "time"], kind="stable")
    out.to_csv(OUT, index=False)
    print(f"[{len(new)} day(s) added; {OUT.name} now holds {out['date'].nunique()} day(s), {out['date'].iloc[0]} to {out['date'].iloc[-1]}]")


if __name__ == "__main__":
    main()
