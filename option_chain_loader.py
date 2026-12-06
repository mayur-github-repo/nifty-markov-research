"""
option_chain_loader.py - read the NIFTY 1-minute option chains downloaded from Kaggle.

SOURCE
    Kaggle ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024, version 1 (2024-11-23), licence "Unknown".
    Only its NIFTY options folder was downloaded (1,203 files, 2.958 GB); BANKNIFTY and the spot/futures
    folders were left behind. Findings: research/kaggle-option-chains.md.

WHAT IS ON DISK
    data/options/kaggle_ayushsacri/nifty_options/{YYYY}/{M}/nifty_options_{DD}_{MM}_{YYYY}.csv
    One file per trading day, 2020-01-01 to 2024-10-31. Columns: date, time, symbol, open, high, low, close, oi, volume.
    symbol = NIFTY + expiry (DDMONYY) + strike + CE/PE, for example NIFTY04APR2422450CE.
    Each file holds the NEAREST weekly expiry only (on expiry day, the contract expiring that day) and every strike
    that traded that day. A row exists only for a minute in which the contract traded. Times are India wall-clock
    (IST) start-of-minute labels, normally 09:15 to 15:30; the files carry no time-zone marker, so timestamps are
    returned naive, as in data/NIFTY 50_minute.csv. There is no bid or ask in this data, so none is returned.

USE
    from option_chain_loader import load_chain
    df = load_chain("2024-04-01")                        # one day, raw traded-minute bars
    df = load_chain("2023-01-01", "2023-03-31")          # a date range (both ends included)
    df = load_chain("2024-04-01", fill=True)             # every contract on every minute of that day's session
    Columns: timestamp, expiry, strike, type, open, high, low, close, volume, oi
    fill=True adds `traded` (False = no trade that minute: open=high=low=close carried forward, volume 0) and drops
    each contract's minutes before its first trade of the day, when it has no price yet. The minute grid is the
    set of minutes in which ANY contract traded that day, so closed stretches of special sessions are not invented.

SELF-TEST (one day: ATM straddle path, and a check against the NSE bhavcopy extracts already on disk)
    .venv/bin/python option_chain_loader.py              # 2024-04-01
    .venv/bin/python option_chain_loader.py 2024-04-04
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
CHAIN_DIR = ROOT / "data" / "options" / "kaggle_ayushsacri" / "nifty_options"
INDEX_MINUTE = ROOT / "data" / "NIFTY 50_minute.csv"
BHAV_FILES = [ROOT / "data" / "options" / "nifty_weekly_entry_chains.csv",
              ROOT / "data" / "options" / "nifty_expiry_day_chains.csv"]
WORKBOOK_FIRST_DAY = pd.Timestamp("2025-07-03")      # data/options/nifty_1y_1min.xlsx runs 2025-07-03 to 2026-06-30
SYMBOL_RE = r"^NIFTY(\d{2}[A-Z]{3}\d{2})(\d+)(CE|PE)$"
KEY = ["expiry", "strike", "type"]
COLUMNS = ["timestamp", "expiry", "strike", "type", "open", "high", "low", "close", "volume", "oi"]
STRIKE_STEP = 50


def day_path(day) -> Path:
    d = pd.Timestamp(day)
    return CHAIN_DIR / f"{d.year}" / f"{d.month}" / f"nifty_options_{d.day:02d}_{d.month:02d}_{d.year}.csv"


def available_days(start=None, end=None) -> list[pd.Timestamp]:
    """Trading days that have a file on disk, sorted, optionally limited to [start, end]."""
    days = []
    for p in CHAIN_DIR.glob("*/*/nifty_options_*.csv"):
        dd, mm, yyyy = p.stem.split("_")[-3:]
        days.append(pd.Timestamp(int(yyyy), int(mm), int(dd)))
    days.sort()
    lo = pd.Timestamp(start) if start is not None else None
    hi = pd.Timestamp(end) if end is not None else None
    return [d for d in days if (lo is None or d >= lo) and (hi is None or d <= hi)]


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


def _fill_day(d: pd.DataFrame) -> pd.DataFrame:
    grid = pd.DataFrame({"timestamp": np.sort(d["timestamp"].unique())})
    full = d[KEY].drop_duplicates().merge(grid, how="cross").merge(d, on=KEY + ["timestamp"], how="left")
    full = full.sort_values(KEY + ["timestamp"], kind="stable").reset_index(drop=True)
    full["traded"] = full["close"].notna()
    g = full.groupby(KEY, sort=False)
    full["close"] = g["close"].ffill()
    full["oi"] = g["oi"].ffill()
    for c in ["open", "high", "low"]:
        full[c] = full[c].fillna(full["close"])
    full = full[full["close"].notna()].copy()
    full["volume"] = full["volume"].fillna(0).astype("int64")
    full["oi"] = full["oi"].astype("int64")
    return full[COLUMNS + ["traded"]]


def load_chain(start, end=None, fill: bool = False) -> pd.DataFrame:
    """Tidy 1-minute NIFTY option bars for every trading day in [start, end] (end defaults to start).

    Returns timestamp, expiry, strike, type ('CE'/'PE'), open, high, low, close, volume, oi,
    plus `traded` when fill=True. Sorted by timestamp, then expiry, strike, type."""
    end = start if end is None else end
    days = available_days(start, end)
    if not days:
        raise FileNotFoundError(f"no option-chain file between {pd.Timestamp(start).date()} and "
                                f"{pd.Timestamp(end).date()} under {CHAIN_DIR}")
    frames = []
    for day in days:
        d = _read_day(day_path(day))
        frames.append(_fill_day(d) if fill else d)
    out = pd.concat(frames, ignore_index=True)
    return out.sort_values(["timestamp"] + KEY, kind="stable").reset_index(drop=True)


# ----------------------------------------------------------------------------------------------- self-test
def _index_bars(day: pd.Timestamp) -> pd.DataFrame:
    idx = pd.read_csv(INDEX_MINUTE)
    idx["date"] = pd.to_datetime(idx["date"])
    return idx[idx["date"].dt.normalize() == day].set_index("date")


def _straddle_path(chain: pd.DataFrame, strike: int) -> pd.DataFrame:
    atm = chain[chain["strike"] == strike].pivot(index="timestamp", columns="type", values=["close", "traded"])
    path = pd.DataFrame({"call": atm[("close", "CE")], "put": atm[("close", "PE")]})
    path["straddle"] = path["call"] + path["put"]
    path["call_traded"] = atm[("traded", "CE")].astype("boolean")
    path["put_traded"] = atm[("traded", "PE")].astype("boolean")
    return path


def _bhavcopy_check(raw: pd.DataFrame, day: pd.Timestamp) -> None:
    bhav = pd.concat([pd.read_csv(f) for f in BHAV_FILES if f.exists()], ignore_index=True)
    bhav["date"] = pd.to_datetime(bhav["date"])
    bhav["expiry"] = pd.to_datetime(bhav["expiry"])
    expiry = raw["expiry"].iloc[0]
    b = bhav[(bhav["date"] == day) & (bhav["expiry"] == expiry) & (bhav["contracts"] > 0)].drop_duplicates(
        ["strike", "type"])
    if b.empty:
        print(f"\nNSE bhavcopy check: {day.date()} / expiry {expiry.date()} is not in the on-disk bhavcopy extracts "
              "(they hold expiry days and weekly entry days only); skipped.")
        return
    day_bars = raw.sort_values("timestamp").groupby(["strike", "type"]).agg(
        open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"),
        volume=("volume", "sum"))
    b = b.assign(strike=b["strike"].astype("int64")).set_index(["strike", "type"])
    both = day_bars.join(b[["open", "high", "low", "close", "contracts"]], rsuffix="_nse", how="inner")
    lot = (both["volume"] / both["contracts"]).median()
    print(f"\nNSE bhavcopy check ({day.date()}, expiry {expiry.date()}): {len(both)} contracts traded in both.")
    print("One row is one daily price field. Columns: how many of those contracts the 1-minute data (rolled up to the"
          " day) matches NSE's official daily figure exactly, and the median and worst gap in rupees.")
    rows = []
    for c in ["open", "high", "low", "close"]:
        gap = (both[c] - both[f"{c}_nse"]).abs()
        rows.append({"field": c, "exact match": f"{(gap < 0.001).sum()}/{len(both)}",
                     "median gap Rs": round(gap.median(), 2), "worst gap Rs": round(gap.max(), 2)})
    print(pd.DataFrame(rows).set_index("field").to_string())
    print(f"Units traded / NSE contracts traded, median over contracts: {lot:.2f} (= the lot size if volumes agree).")


def _self_test(day_str: str) -> None:
    day = pd.Timestamp(day_str)
    chain = load_chain(day, fill=True)
    raw = load_chain(day)
    expiry = chain["expiry"].unique()
    print(f"Day {day.date()}: {len(raw):,} traded-minute bars; {len(chain):,} after fill; "
          f"expiries {[str(pd.Timestamp(e).date()) for e in expiry]}; strikes {chain['strike'].nunique()} "
          f"({chain['strike'].min()}-{chain['strike'].max()}); minutes {chain['timestamp'].nunique()} "
          f"({chain['timestamp'].min().strftime('%H:%M')}-{chain['timestamp'].max().strftime('%H:%M')}).")
    idx = _index_bars(day)
    if idx.empty:
        raise SystemExit(f"no index bars for {day.date()} in {INDEX_MINUTE.name}")
    first = idx.index.min()
    spot = float(idx.loc[first, "close"])
    strike = int(round(spot / STRIKE_STEP) * STRIKE_STEP)
    print(f"ATM strike = the {first.strftime('%H:%M')} index close {spot:,.2f} rounded to {STRIKE_STEP} = {strike} "
          "(the rule file 43 uses for the 242-day workbook).")
    path = _straddle_path(chain, strike)
    marks = [t for t in path.index if t.minute % 15 == 0 or t.strftime("%H:%M") in ("10:16", "15:29", "15:30")]
    show = path.loc[marks].copy()
    show["index"] = idx["close"].reindex(show.index)
    show["note"] = np.where(~(show["call_traded"] & show["put_traded"]).fillna(False), "a leg carried forward", "")
    show.index = show.index.strftime("%H:%M")
    print(f"\nATM {strike} straddle premium, 09:15 to close. One row is one minute's CLOSE; call + put = straddle, "
          "in index points (rupees per unit). The index close is shown for reference.")
    print(show[["index", "call", "put", "straddle", "note"]].round(2).to_string())
    s = path["straddle"].dropna()
    print(f"Whole day: straddle open {s.iloc[0]:.2f}, high {s.max():.2f}, low {s.min():.2f}, last {s.iloc[-1]:.2f}; "
          f"minutes with both legs traded {int((path['call_traded'] & path['put_traded']).sum())}/{len(path)}.")
    _bhavcopy_check(raw, day)
    if day < WORKBOOK_FIRST_DAY:
        print(f"\n242-day workbook check: not possible. The workbook starts {WORKBOOK_FIRST_DAY.date()}; this data "
              "ends 2024-10-31, so the two share no day.")


if __name__ == "__main__":
    _self_test(sys.argv[1] if len(sys.argv) > 1 else "2024-04-01")
