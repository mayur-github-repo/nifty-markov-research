"""
dhan_loader.py - read rahultr1's Dhan one-minute NIFTY option file (Kaggle), NEAREST weekly expiry only.

SOURCE
    Kaggle rahultr1/nifty-options-weekly-1min-2025-01-01-to-2026-07-25, version 1 (2026-07-25), licence "Unknown":
    private research only, never republish. One CSV pulled from the broker Dhan's "rolling option" data service:
    data/options/kaggle_rahultr1/dhan_historical_options_1min_20260725.csv (1.88 GB, 15,504,535 rows).
    Columns: timestamp (UTC: 03:45 = 09:15 India), expiry_code, strike_relative (ATM-10 .. ATM+10, re-picked every
    minute as the index moves), option_type, open, high, low, close, iv, volume, strike_price, oi, spot_price,
    from_date, to_date (the monthly request each row came from).

WHAT THE RAW FILE HOLDS (checked 2026-10-02 by build_cache; the numbers are saved in cache/dhan_profile.csv.gz)
    expiry_code 1, 2, 3 = the nearest, second and third weekly expiry on each day, by matching each contract-day's first
    and last trade to NSE's own daily records (data/options/nifty_daily_panel.csv.gz). Code 1 is the nearest weekly on
    every one of the 387 days, and on an expiry day it is that day's contract.
    ONLY CODE 1 IS KEPT. Codes 2 and 3 hold foreign rows: bars whose spot is about 51,000 (BANKNIFTY's level) or about
    12,000, strikes off the 50-point grid, the same strike under two labels in one minute, and from 2025-11-26 only 7 of
    the 21 labels. Code 1 has none of these.
    Bars are stamped at the START of the minute in India time once converted, as in every other file here: the bar
    stamped 15:00 covers 15:00:00-15:00:59, and spot_price at that stamp equals data/NIFTY 50_minute.csv's 15:00 close.
    A zero-volume bar (2% of code-1 bars) is a copy: open = high = low = close = an earlier trade, so it is not a price.
    It can also be a stale copy of a label whose strike has since moved, so a zero-volume bar is never used as a trade.

CACHE (built once from the raw file by build_cache, about 2 minutes; csv.gz because pyarrow is not installed)
    data/options/kaggle_rahultr1/cache/dhan_nifty_near_YYYY-MM.csv.gz   code-1 bars of that month, India time
    data/options/kaggle_rahultr1/cache/dhan_nifty_spot.csv.gz           one spot_price per minute (code-1 rows)
    data/options/kaggle_rahultr1/cache/dhan_expiry_codes.csv.gz         which NSE expiry each code matched, per day
    data/options/kaggle_rahultr1/cache/dhan_profile.csv.gz              raw-file counts quoted in the reports

USE
    from dhan_loader import load_dhan, load_spot, available_days
    df = load_dhan("2025-09-03")                         # one day, traded bars only (like option_chain_loader)
    df = load_dhan("2025-01-01", "2025-03-31")           # a date range (both ends included)
    df = load_dhan("2025-09-03", fill=True)              # every contract on every minute of the day's grid
    df = load_dhan("2025-09-03", raw=True)               # every code-1 row as Dhan wrote it, zero-volume copies too
    Columns, as option_chain_loader.load_chain returns them: timestamp, expiry, strike, type, open, high, low, close,
    volume, oi; plus iv, label (-10 .. +10, the ATM offset Dhan gave the row) and spot. fill=True adds `traded`
    (False = no trade that minute: price carried from the contract's last trade, volume 0) and drops each contract's
    minutes before its first trade of the day. The grid is the set of minutes in which any contract traded.
    NOTE: a strike is in the file only while it sits within 10 strikes of the money, so a carried price for a strike
    that has left that window is old. Near the money over half an hour this never matters.

SELF-TEST
    .venv/bin/python dhan_loader.py                      # builds the cache if missing, prints one day
    .venv/bin/python dhan_loader.py 2025-09-03
    .venv/bin/python dhan_loader.py --rebuild            # rebuild the cache from the raw file
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "options" / "kaggle_rahultr1" / "dhan_historical_options_1min_20260725.csv"
CACHE = ROOT / "data" / "options" / "kaggle_rahultr1" / "cache"
PANEL = ROOT / "data" / "options" / "nifty_daily_panel.csv.gz"
SPOT_FILE = CACHE / "dhan_nifty_spot.csv.gz"
CODES_FILE = CACHE / "dhan_expiry_codes.csv.gz"
PROFILE_FILE = CACHE / "dhan_profile.csv.gz"
COLUMNS = ["timestamp", "expiry", "strike", "type", "open", "high", "low", "close", "volume", "oi"]
EXTRA = ["iv", "label", "spot"]
KEY = ["expiry", "strike", "type"]


def month_path(period: pd.Period) -> Path:
    return CACHE / f"dhan_nifty_near_{period.year}-{period.month:02d}.csv.gz"


# ----------------------------------------------------------------------------------------------- build
def _read_raw() -> pd.DataFrame:
    df = pd.read_csv(RAW, dtype={"timestamp": "str", "expiry_code": "int8", "strike_relative": "category",
                                 "option_type": "category", "open": "float64", "high": "float64", "low": "float64",
                                 "close": "float64", "iv": "float64", "volume": "int64", "strike_price": "float64",
                                 "oi": "int64", "spot_price": "float64", "from_date": "category",
                                 "to_date": "category"})
    ts = pd.to_datetime(df.pop("timestamp"), format="%Y-%m-%dT%H:%M:%S%z")
    if str(ts.dt.tz) != "UTC":
        raise ValueError(f"expected UTC stamps, got {ts.dt.tz}")
    df["timestamp"] = ts.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    df["date"] = df["timestamp"].dt.normalize()
    lab = df["strike_relative"].astype(str).str.replace("ATM", "", regex=False)
    df["label"] = pd.to_numeric(lab.where(lab != "", "0")).astype("int8")
    return df


def _expiry_codes(df: pd.DataFrame) -> pd.DataFrame:
    """For each (day, expiry_code): the NSE expiry whose daily open and last trade best match the code's contracts."""
    tr = df[df["volume"] > 0].sort_values("timestamp", kind="stable")
    agg = tr.groupby(["date", "expiry_code", "strike_price", "option_type"], observed=True).agg(
        o=("open", "first"), c=("close", "last")).reset_index()
    pan = pd.read_csv(PANEL, usecols=["date", "expiry", "strike", "type", "open", "last", "contracts"],
                      parse_dates=["date", "expiry"])
    pan = pan[(pan["date"] >= df["date"].min()) & (pan["date"] <= df["date"].max())]
    m = agg.merge(pan, left_on=["date", "strike_price", "option_type"], right_on=["date", "strike", "type"])
    m = m[m["contracts"] > 0]
    m["score"] = (m["o"] - m["open"]).abs() + (m["c"] - m["last"]).abs()
    best = m.sort_values("score", kind="stable").groupby(["date", "expiry_code", "strike_price", "option_type"],
                                                         observed=True).head(1)
    best = best.assign(exact=(best["score"] < 0.001))
    vote = best.groupby(["date", "expiry_code", "expiry"], observed=True).agg(
        votes=("score", "size"), exact=("exact", "sum")).reset_index()
    tot = vote.groupby(["date", "expiry_code"])["votes"].transform("sum")
    vote = vote.assign(compared=tot).sort_values(["date", "expiry_code", "votes"], ascending=[True, True, False])
    top = vote.groupby(["date", "expiry_code"]).head(1).copy()
    exps = pan.groupby("date")["expiry"].apply(lambda s: sorted(set(s)))

    def rank(r):
        later = [e for e in exps.get(r["date"], []) if e >= r["date"]]
        return later.index(r["expiry"]) + 1 if r["expiry"] in later else -1

    top["rank"] = top.apply(rank, axis=1)
    top["nearest_nse"] = top["date"].map(lambda d: min([e for e in exps.get(d, []) if e >= d], default=pd.NaT))
    return top.reset_index(drop=True)


def _profile(df: pd.DataFrame) -> pd.DataFrame:
    rows = [("raw rows", len(df)), ("raw days", df["date"].nunique()),
            ("first minute", str(df["timestamp"].min())), ("last minute", str(df["timestamp"].max()))]
    for c in (1, 2, 3):
        d = df[df["expiry_code"] == c]
        foreign = (d["spot_price"] > 40000) | (d["spot_price"] < 15000) | (d["strike_price"] % 50 != 0)
        dup = d.duplicated(["timestamp", "option_type", "strike_price"]).sum()
        labels = d.groupby("date")["label"].nunique()
        rows += [(f"code {c} rows", len(d)), (f"code {c} zero-volume share", round((d["volume"] == 0).mean(), 4)),
                 (f"code {c} foreign rows (spot over 40000 or under 15000, or strike off the 50 grid)",
                  int(foreign.sum())),
                 (f"code {c} duplicate strike-minutes", int(dup)),
                 (f"code {c} days with fewer than 21 labels", int((labels < 21).sum()))]
    c1 = df[df["expiry_code"] == 1]
    z = c1["volume"] == 0
    flat = (c1["open"] == c1["high"]) & (c1["high"] == c1["low"]) & (c1["low"] == c1["close"])
    rows += [("code 1 zero-volume bars that are flat (open = high = low = close)", round(flat[z].mean(), 4)),
             ("code 1 traded bars that are flat", round(flat[~z].mean(), 4)),
             ("code 1 iv = 0 share", round((c1["iv"] == 0).mean(), 4))]
    per_day = df.groupby("date")["timestamp"].agg(["min", "max", "nunique"])
    rows += [("days with 375 minutes", int((per_day["nunique"] == 375).sum())),
             ("days with a 15:30 bar", int((per_day["max"].dt.strftime("%H:%M") == "15:30").sum()))]
    odd = per_day[(per_day["nunique"] < 375)]
    for d, r in odd.iterrows():
        rows.append((f"short day {d.date()}", f"{r['min'].strftime('%H:%M')}-{r['max'].strftime('%H:%M')}, "
                                              f"{r['nunique']} minutes"))
    return pd.DataFrame(rows, columns=["item", "value"])


def build_cache(verbose: bool = True) -> None:
    t0 = time.time()
    CACHE.mkdir(parents=True, exist_ok=True)
    df = _read_raw()
    if verbose:
        print(f"  read {len(df):,} raw rows in {time.time() - t0:.0f}s", flush=True)
    _profile(df).to_csv(PROFILE_FILE, index=False, compression="gzip")
    codes = _expiry_codes(df)
    codes.to_csv(CODES_FILE, index=False, date_format="%Y-%m-%d")
    near = codes[codes["expiry_code"] == 1].set_index("date")
    if not (near["rank"] == 1).all():
        raise ValueError("expiry_code 1 is not the nearest NSE expiry on every day; see " + CODES_FILE.name)
    c1 = df[df["expiry_code"] == 1].copy()
    c1["expiry"] = c1["date"].map(near["expiry"])
    out = pd.DataFrame({
        "timestamp": c1["timestamp"].dt.strftime("%Y-%m-%d %H:%M"),
        "expiry": c1["expiry"].dt.strftime("%Y-%m-%d"),
        "strike": c1["strike_price"].round().astype("int64"),
        "type": c1["option_type"].astype(str),
        "open": c1["open"], "high": c1["high"], "low": c1["low"], "close": c1["close"],
        "volume": c1["volume"], "oi": c1["oi"], "iv": c1["iv"].round(3), "label": c1["label"],
        "spot": c1["spot_price"]})
    out["_ts"] = c1["timestamp"].to_numpy()
    out = out.sort_values(["_ts", "strike", "type"], kind="stable")
    for per, g in out.groupby(out["_ts"].dt.to_period("M")):
        g.drop(columns="_ts").to_csv(month_path(per), index=False, compression="gzip")
    # one spot a minute: the most common spot_price among the minute's traded code-1 rows (all rows if none traded)
    sp = c1[["timestamp", "spot_price", "volume"]]
    traded = sp[sp["volume"] > 0].groupby("timestamp")["spot_price"].agg(lambda s: s.mode().iloc[0])
    every = sp.groupby("timestamp")["spot_price"].agg(lambda s: s.mode().iloc[0])
    nval = sp.groupby("timestamp")["spot_price"].nunique()
    spot = pd.DataFrame({"spot": traded.reindex(every.index).fillna(every), "distinct_values": nval})
    spot.index.name = "timestamp"
    spot.to_csv(SPOT_FILE, date_format="%Y-%m-%d %H:%M", compression="gzip")
    if verbose:
        print(f"  cache built in {time.time() - t0:.0f}s under {CACHE}", flush=True)


def _ensure_cache() -> None:
    if not (SPOT_FILE.exists() and CODES_FILE.exists() and PROFILE_FILE.exists() and any(CACHE.glob("dhan_nifty_near_*"))):
        print("dhan_loader: building the cache from the raw file (one time, about 2 minutes)...", flush=True)
        build_cache()


# ----------------------------------------------------------------------------------------------- read
_MONTHS: dict = {}


def _month(per: pd.Period) -> pd.DataFrame:
    if per not in _MONTHS:
        p = month_path(per)
        if not p.exists():
            _MONTHS[per] = None
        else:
            d = pd.read_csv(p, dtype={"strike": "int64", "type": "str", "volume": "int64", "oi": "int64",
                                      "label": "int8"})
            d["timestamp"] = pd.to_datetime(d["timestamp"], format="%Y-%m-%d %H:%M")
            d["expiry"] = pd.to_datetime(d["expiry"], format="%Y-%m-%d")
            _MONTHS[per] = d
    return _MONTHS[per]


def available_days(start=None, end=None) -> list[pd.Timestamp]:
    """Trading days in the Dhan file (from the spot cache), sorted, optionally limited to [start, end]."""
    _ensure_cache()
    s = load_spot()
    days = pd.DatetimeIndex(s.index.normalize().unique()).sort_values()
    lo = pd.Timestamp(start) if start is not None else days.min()
    hi = pd.Timestamp(end) if end is not None else days.max()
    return [d for d in days if lo <= d <= hi]


def _fill_day(d: pd.DataFrame) -> pd.DataFrame:
    grid = pd.DataFrame({"timestamp": np.sort(d["timestamp"].unique())})
    full = d[KEY].drop_duplicates().merge(grid, how="cross").merge(d, on=KEY + ["timestamp"], how="left")
    full = full.sort_values(KEY + ["timestamp"], kind="stable").reset_index(drop=True)
    full["traded"] = full["close"].notna()
    g = full.groupby(KEY, sort=False)
    for c in ["close", "oi", "iv", "label", "spot"]:
        full[c] = g[c].ffill()
    for c in ["open", "high", "low"]:
        full[c] = full[c].fillna(full["close"])
    full = full[full["close"].notna()].copy()
    full["volume"] = full["volume"].fillna(0).astype("int64")
    full["oi"] = full["oi"].astype("int64")
    return full[COLUMNS + EXTRA + ["traded"]]


def load_dhan(start, end=None, fill: bool = False, raw: bool = False) -> pd.DataFrame:
    """Tidy 1-minute bars of the nearest weekly NIFTY expiry for every trading day in [start, end].

    Default: traded bars only (volume > 0), as option_chain_loader.load_chain returns the Kaggle chains.
    fill=True: each contract carried forward on the day's grid, with `traded`. raw=True: every code-1 row."""
    _ensure_cache()
    lo = pd.Timestamp(start).normalize()
    hi = (pd.Timestamp(end) if end is not None else lo).normalize()
    frames = []
    for per in pd.period_range(lo, hi, freq="M"):
        m = _month(per)
        if m is None:
            continue
        frames.append(m[(m["timestamp"] >= lo) & (m["timestamp"] < hi + pd.Timedelta(days=1))])
    if not frames or sum(len(f) for f in frames) == 0:
        raise FileNotFoundError(f"no Dhan bars between {lo.date()} and {hi.date()} in {CACHE}")
    out = pd.concat(frames, ignore_index=True)
    if raw:
        return out[COLUMNS + EXTRA].sort_values(["timestamp"] + KEY, kind="stable").reset_index(drop=True)
    out = out[out["volume"] > 0]
    if fill:
        out = pd.concat([_fill_day(g) for _, g in out.groupby(out["timestamp"].dt.normalize())], ignore_index=True)
    return out.sort_values(["timestamp"] + KEY, kind="stable").reset_index(drop=True)


_SPOT = None


def load_spot(start=None, end=None) -> pd.Series:
    """Dhan's spot_price, one value a minute (India time, start-of-minute stamps), from the code-1 rows."""
    global _SPOT
    _ensure_cache()
    if _SPOT is None:
        s = pd.read_csv(SPOT_FILE)
        _SPOT = pd.Series(s["spot"].to_numpy(), index=pd.to_datetime(s["timestamp"], format="%Y-%m-%d %H:%M"),
                          name="spot")
    s = _SPOT
    if start is not None:
        s = s[s.index >= pd.Timestamp(start)]
    if end is not None:
        s = s[s.index < pd.Timestamp(end).normalize() + pd.Timedelta(days=1)]
    return s


def expiry_codes() -> pd.DataFrame:
    _ensure_cache()
    return pd.read_csv(CODES_FILE, parse_dates=["date", "expiry", "nearest_nse"])


def profile() -> pd.DataFrame:
    _ensure_cache()
    return pd.read_csv(PROFILE_FILE)


# ----------------------------------------------------------------------------------------------- self-test
def _self_test(day_str: str) -> None:
    day = pd.Timestamp(day_str)
    raw = load_dhan(day, raw=True)
    tr = load_dhan(day)
    fl = load_dhan(day, fill=True)
    spot = load_spot(day, day)
    print(f"Day {day.date()}: {len(raw):,} code-1 rows, {len(tr):,} traded bars, {len(fl):,} after fill; expiry "
          f"{tr['expiry'].iloc[0].date()}; strikes {tr['strike'].nunique()} ({tr['strike'].min()}-{tr['strike'].max()});"
          f" minutes {tr['timestamp'].nunique()} ({tr['timestamp'].min():%H:%M}-{tr['timestamp'].max():%H:%M}).")
    s15 = float(spot.loc[day + pd.Timedelta(hours=15)])
    k = int(round(s15 / 50) * 50)
    path = fl[fl["strike"] == k].pivot(index="timestamp", columns="type", values="close")
    marks = [t for t in path.index if t.minute % 15 == 0 or t.strftime("%H:%M") in ("15:29",)]
    show = path.loc[marks].assign(straddle=lambda x: x["CE"] + x["PE"], spot=spot.reindex(marks).to_numpy())
    show.index = show.index.strftime("%H:%M")
    print(f"\nATM {k} (15:00 spot {s15:,.2f}) call, put and straddle closes, rupees a unit:")
    print(show.round(2).to_string())


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--rebuild" in sys.argv:
        build_cache()
    _self_test(args[0] if args else "2025-09-03")
