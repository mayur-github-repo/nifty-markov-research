"""
Step 33 collector - build the forward set of NIFTY 50 opening bars, 09:15-09:30 IST (roadmap row 33).

WHAT IT DOES
Yahoo Finance keeps 1-minute bars for ^NSEI for about the last 7 calendar days. This script downloads those bars and,
for each FINISHED trading day not yet stored, appends the first 16 one-minute bars (stamped 09:15 .. 09:30, by open
minute, same convention as the Kaggle minute file) to

    data/NIFTY 50_0915.csv     columns: date, time, open, high, low, close     (16 rows per day)

so a clean forward set for 33_first_candle.py accumulates that no earlier step has read. The rule in step 33 needs
the 09:15 bar (signal), bars up to 09:24 (entry) and the spot path to the 30-minute time stop (up to 09:54). The 16
stored bars cover the signal, the pullback, the break and the entry, which is what roadmap row 33 asked for. LIMIT:
the exit path (09:31-09:54) is NOT stored, and no other 1-minute source exists in this project once a day leaves
Yahoo's ~7-day window, so a forward P&L cannot be scored from this file alone. If the user wants the forward set to
score stop/target/time-stop as well: 40 bars (09:15-09:54) are stored, which covers a 09:25 entry plus the 30-min time stop.

WHEN TO RUN                                run once a day after 16:00 IST:   .venv/bin/python 33_collect_0915.py
It does not have to run at 09:30, and it must not run during the session: a bar from a still-open session can be
revised by the feed. Guards:
  - a date equal to today's IST date is skipped when the clock is before 16:00 IST
  - a day with fewer than 300 bars in the download is skipped (partial feed / special session), reported, not stored
  - a day missing any of the 16 bars 09:15-09:30 is skipped whole (all-or-nothing, so every stored day is scorable)
Idempotent: only dates not already in the CSV are appended; running twice adds nothing and rewrites nothing.
Missing a day: Yahoo's window is ~7 calendar days, so a run at least once a week is enough to lose nothing; a longer
gap loses those days for good. NEVER writes to any other file in data/.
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
OUT = DATA / "NIFTY 50_0915.csv"
TICKER = "^NSEI"
SETTLED_HOUR = 16          # a day counts as finished only from 16:00 IST
MIN_BARS = 300             # same rule as mclib.load_tradeable_daily
FIRST, LAST = "09:15", "09:54"   # widened 2026-09-12: 40 bars cover signal, entry and the 30-min time stop
N_BARS = 40
COLUMNS = ["date", "time", "open", "high", "low", "close"]


def fetch_minute_bars() -> pd.DataFrame:
    """Last ~7 days of 1-minute ^NSEI bars, index converted to IST, columns open/high/low/close."""
    try:
        import yfinance as yf
    except ImportError:
        sys.exit("yfinance is not installed in .venv; run: .venv/bin/python -m pip install yfinance")
    raw = yf.download(TICKER, period="7d", interval="1m", auto_adjust=False, progress=False)
    if raw is None or len(raw) == 0:
        sys.exit(f"ERROR: yfinance returned no 1-minute bars for {TICKER}. Yahoo may have withdrawn 1m history for this "
                 f"index, or the network is down. Nothing was written. Try again later; if it persists, the 09:15 series "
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


def rows_from_bars(bars: pd.DataFrame, now_ist: datetime) -> tuple[dict, list]:
    """{date: DataFrame of 16 rows} for every finished, complete day in the download, plus notes on skipped days."""
    days, notes = {}, []
    for day, b in bars.groupby(bars.index.normalize()):
        d = str(day.date())
        if day.date() == now_ist.date() and now_ist.hour < SETTLED_HOUR:
            notes.append(f"{d}: today, clock reads {now_ist:%H:%M} IST < {SETTLED_HOUR:02d}:00, session not finished - skipped")
            continue
        if len(b) < MIN_BARS:
            notes.append(f"{d}: only {len(b)} bars (< {MIN_BARS}) - skipped, not stored")
            continue
        m = b.between_time(FIRST, LAST)
        m = m[~m.index.duplicated(keep="first")]
        times = [t.strftime("%H:%M") for t in m.index]
        expected = [f"09:{k:02d}" for k in range(15, 15 + N_BARS)]
        if times != expected:
            missing = sorted(set(expected) - set(times))
            notes.append(f"{d}: bars {FIRST}-{LAST} incomplete (missing {', '.join(missing) or 'none, but extra/odd stamps'}) - skipped whole")
            continue
        days[d] = pd.DataFrame({"date": d, "time": times, "open": m["open"].round(2).to_numpy(),
                                "high": m["high"].round(2).to_numpy(), "low": m["low"].round(2).to_numpy(),
                                "close": m["close"].round(2).to_numpy()})
    return days, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="fetch and show what would be appended; write nothing")
    a = ap.parse_args()
    now_ist = datetime.now(IST)

    bars = fetch_minute_bars()
    dates = sorted({d.date() for d in bars.index.normalize()})
    print(f"[fetched {len(bars):,} one-minute bars for {TICKER}, {dates[0]} to {dates[-1]}, {len(dates)} day(s), at {now_ist:%Y-%m-%d %H:%M} IST]")
    days, notes = rows_from_bars(bars, now_ist)
    for n in notes:
        print("  note:", n)

    existing = pd.read_csv(OUT, dtype={"date": str, "time": str}) if OUT.exists() else pd.DataFrame(columns=COLUMNS)
    have = set(existing["date"])
    new = [df for d, df in days.items() if d not in have]
    for d, df in days.items():
        tag = "NEW " if d not in have else "have"
        f0 = df.iloc[0]
        print(f"  {tag} {d}  {N_BARS} bars  09:15 o={f0['open']:.2f} h={f0['high']:.2f} l={f0['low']:.2f} c={f0['close']:.2f}  "
              f"09:30 c={df.iloc[-1]['close']:.2f}")
    if a.dry_run:
        print(f"[dry run: {len(new)} day(s) = {N_BARS * len(new)} row(s) would be appended to {OUT.relative_to(DATA.parent)}; nothing written]")
        return
    if not new:
        print(f"[0 rows added; {OUT.relative_to(DATA.parent)} unchanged with {len(existing)} row(s), {len(have)} day(s)]")
        return
    out = pd.concat([existing, *new], ignore_index=True)[COLUMNS].sort_values(["date", "time"], kind="stable")
    out.to_csv(OUT, index=False)
    print(f"[{len(new)} day(s), {N_BARS * len(new)} row(s) added; {OUT.relative_to(DATA.parent)} now has {len(out)} row(s), "
          f"{out['date'].iloc[0]} to {out['date'].iloc[-1]}]")


if __name__ == "__main__":
    main()
