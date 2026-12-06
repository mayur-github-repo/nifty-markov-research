"""
banknifty_chain_loader.py - read the BANKNIFTY 1-minute option chains downloaded from Kaggle (row 64).

SOURCE
    Kaggle ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024, version 1 (2024-11-23), licence "Unknown":
    private research only, never republish. For row 64 only its BANKNIFTY options folder was downloaded, one file at
    a time with kagglehub, by row 64's first run (stopped on purpose on 2026-10-02 after the download had finished);
    the futures and spot folders were never fetched. The restarted 64_banknifty_close_dip.py re-uses the files after
    checking every MD5 against manifest_md5.csv and downloads nothing. The NIFTY folder is read by
    option_chain_loader.py, which this file mirrors and leaves unchanged (its _fill_day is imported, so the
    carried-forward grid is the same code).

WHAT IS ON DISK
    data/options/kaggle_ayushsacri/banknifty_options/{YYYY}/{M}/banknifty_options_{DD}_{MM}_{YYYY}.csv
    One file per trading day, 2020-01-01 to 2024-10-31, the NIFTY files' columns: date, time, symbol, open, high, low,
    close, oi, volume. symbol = BANKNIFTY + expiry (DDMONYY) + strike + CE/PE. Local MD5 of every file in
    banknifty_options/manifest_md5.csv. Times are India clock time, start-of-minute labels, no time-zone marker.
    No bid or ask.

USE
    from banknifty_chain_loader import load_chain, available_days, INDEX_MINUTE
    df = load_chain("2024-04-01")                 # one day, raw traded-minute bars
    df = load_chain("2024-04-01", fill=True)      # every contract on every minute of that day's session
    Columns: timestamp, expiry, strike, type, open, high, low, close, volume, oi (+ traded when fill=True),
    exactly as option_chain_loader.load_chain returns them.

SELF-TEST
    .venv/bin/python banknifty_chain_loader.py [day]     # one day's expiry, strikes and at-the-money straddle at marks
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from option_chain_loader import KEY, _fill_day

ROOT = Path(__file__).resolve().parent
CHAIN_DIR = ROOT / "data" / "options" / "kaggle_ayushsacri" / "banknifty_options"
INDEX_MINUTE = ROOT / "data" / "NIFTY BANK_minute.csv"
MANIFEST = CHAIN_DIR / "manifest_md5.csv"
SYMBOL_RE = r"^BANKNIFTY(\d{2}[A-Z]{3}\d{2})(\d+)(CE|PE)$"
STRIKE_STEP = 100


def day_path(day) -> Path:
    d = pd.Timestamp(day)
    return CHAIN_DIR / f"{d.year}" / f"{d.month}" / f"banknifty_options_{d.day:02d}_{d.month:02d}_{d.year}.csv"


def available_days(start=None, end=None) -> list[pd.Timestamp]:
    """Trading days that have a file on disk, sorted, optionally limited to [start, end]."""
    days = []
    for p in CHAIN_DIR.glob("*/*/banknifty_options_*.csv"):
        dd, mm, yyyy = p.stem.split("_")[-3:]
        days.append(pd.Timestamp(int(yyyy), int(mm), int(dd)))
    days.sort()
    lo = pd.Timestamp(start) if start is not None else None
    hi = pd.Timestamp(end) if end is not None else None
    return [d for d in days if (lo is None or d >= lo) and (hi is None or d <= hi)]


def read_symbols(path: Path) -> pd.Series:
    """The distinct symbols of one file (for the validation, without reading any price)."""
    return pd.Series(pd.read_csv(path, usecols=["symbol"], dtype=str)["symbol"].unique())


def _read_day(path: Path) -> pd.DataFrame:
    raw = pd.read_csv(path, dtype={"date": str, "time": str, "symbol": str, "open": "float64", "high": "float64",
                                   "low": "float64", "close": "float64", "oi": "float64", "volume": "int64"})
    sym = raw["symbol"].astype("category")
    parts = sym.cat.categories.to_series().str.extract(SYMBOL_RE)
    if parts.isna().any().any():
        bad = list(sym.cat.categories[parts[0].isna().to_numpy()])[:5]
        raise ValueError(f"{path.name}: symbols that do not parse: {bad}")
    codes = sym.cat.codes.to_numpy()
    return pd.DataFrame({
        "timestamp": pd.to_datetime(raw["date"] + " " + raw["time"], format="%Y-%m-%d %H:%M:%S"),
        "expiry": pd.to_datetime(parts[0], format="%d%b%y").to_numpy()[codes],
        "strike": parts[1].astype("int64").to_numpy()[codes],
        "type": parts[2].to_numpy()[codes],
        "open": raw["open"], "high": raw["high"], "low": raw["low"], "close": raw["close"],
        "volume": raw["volume"], "oi": raw["oi"].round().astype("int64"),
    })


def load_chain(start, end=None, fill: bool = False) -> pd.DataFrame:
    """Tidy 1-minute BANKNIFTY option bars for every trading day in [start, end] (end defaults to start)."""
    end = start if end is None else end
    days = available_days(start, end)
    if not days:
        raise FileNotFoundError(f"no BANKNIFTY option-chain file between {pd.Timestamp(start).date()} and "
                                f"{pd.Timestamp(end).date()} under {CHAIN_DIR}")
    frames = []
    for day in days:
        d = _read_day(day_path(day))
        frames.append(_fill_day(d) if fill else d)
    out = pd.concat(frames, ignore_index=True)
    return out.sort_values(["timestamp"] + KEY, kind="stable").reset_index(drop=True)


def _self_test(day_str: str) -> None:
    day = pd.Timestamp(day_str)
    raw = load_chain(day)
    ch = load_chain(day, fill=True)
    print(f"Day {day.date()}: {len(raw):,} traded-minute bars; expiries "
          f"{[str(pd.Timestamp(e).date()) for e in raw['expiry'].unique()]}; strikes {raw['strike'].nunique()} "
          f"({raw['strike'].min()}-{raw['strike'].max()}); minutes {raw['timestamp'].nunique()}")
    ix = pd.read_csv(INDEX_MINUTE, parse_dates=["date"]).set_index("date")["close"]
    ix = ix[ix.index.normalize() == day]
    t = pd.Timestamp(f"{day.date()} 15:00:00")
    spot = float(ix.loc[t])
    k = int(round(spot / STRIKE_STEP) * STRIKE_STEP)
    p = ch[ch["strike"] == k].pivot(index="timestamp", columns="type", values="close")
    p.index = p.index.strftime("%H:%M")
    print(f"15:00 index {spot:,.2f}; nearest strike {k}; call + put closes at marks (rupees a unit):")
    print(p.loc[[m for m in ("09:15", "10:30", "13:00", "15:00", "15:15", "15:28", "15:29") if m in p.index]]
          .assign(straddle=lambda x: x["CE"] + x["PE"]).round(2).to_string())


if __name__ == "__main__":
    _self_test(sys.argv[1] if len(sys.argv) > 1 else "2024-04-01")
