"""
ROW 82 data step - NSE F&O bhavcopy for every entry and exit day, parsed for BANKNIFTY, FINNIFTY and MIDCPNIFTY.

WHAT IT DOES
    Trading days are r76.load_close()'s index (NIFTY official closes). For each calendar week (Monday to Sunday) whose
    first trading day is 2016-06-01 or later and whose last trading day is 2024-11-30 or earlier, the entry day is the
    week's first trading day and the exit day its last. Weeks whose last trading day is under 3 calendar days after the
    first are skipped by row 82's rule, so their days are not fetched. Every remaining day's bhavcopy is fetched ONCE
    with 45_real_price_check.py's download() (its URL patterns, user agent and retry pauses), f45.PAUSE between files,
    newest day first (so the TEST years arrive first). Kept: index options (OPTIDX / IDO) of the three symbols whose
    expiry is on or within 21 calendar days after the file's date. No price is looked at here.

    Resumable: each finished day is written to its own part file (temp file + rename, so never half-written) in
    PARTS; a day already there is not fetched again. `--combine` concatenates the parts into
    data/options/row82_chains.csv.gz (again temp file + rename) and lists every needed day, fetched or not, in
    results/82_fetch_days.csv. Days whose file could not be fetched are listed in --parts/failed.csv and retried on the
    next run.

Run:  .venv/bin/python 82_fetch.py [--parts DIR] [--combine]
"""
import argparse
import importlib
import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

r76 = importlib.import_module("76_weekly_otm_selling")
f45 = importlib.import_module("45_real_price_check")

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "options" / "row82_chains.csv.gz"
DAYS = ROOT / "results" / "82_fetch_days.csv"
SYMS = ("BANKNIFTY", "FINNIFTY", "MIDCPNIFTY")
FIRST, LAST = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-11-30")
KEEP_DAYS = 21
COLS = ["date", "symbol", "expiry", "strike", "type", "close", "settle", "last", "contracts", "oi", "underlying",
        "source"]


def week_days():
    """(weeks table, sorted list of days to fetch). One row per calendar week Monday-Sunday."""
    c = r76.load_close()
    td = c.index[(c.index >= FIRST - pd.Timedelta(days=7)) & (c.index <= LAST)]
    rows = []
    for per, g in pd.Series(td, index=td).groupby(td.to_period("W-SUN")):
        rows.append({"week": per, "entry": g.iloc[0], "exit": g.iloc[-1], "n_days": len(g)})
    wk = pd.DataFrame(rows)
    wk = wk[(wk.entry >= FIRST) & (wk.exit <= LAST)].reset_index(drop=True)
    wk["gap_days"] = (wk.exit - wk.entry).dt.days
    use = wk[wk.gap_days >= 3]
    days = sorted(set(use.entry) | set(use.exit))
    return wk, days


def parse82(raw: pd.DataFrame, d: pd.Timestamp, source: str) -> pd.DataFrame:
    """Both layouts to one schema: index options of the three symbols, expiries d .. d + 21 calendar days."""
    if source == "legacy":
        raw = raw[(raw["INSTRUMENT"].astype(str).str.strip() == "OPTIDX")
                  & (raw["SYMBOL"].astype(str).str.strip().isin(SYMS))]
        out = pd.DataFrame({"symbol": raw["SYMBOL"].str.strip(),
                            "expiry": pd.to_datetime(raw["EXPIRY_DT"].str.strip(), format="%d-%b-%Y"),
                            "strike": raw["STRIKE_PR"].astype(float), "type": raw["OPTION_TYP"].str.strip(),
                            "close": raw["CLOSE"], "settle": raw["SETTLE_PR"], "last": np.nan,
                            "contracts": raw["CONTRACTS"], "oi": raw["OPEN_INT"], "underlying": np.nan})
    else:
        raw = raw[(raw["FinInstrmTp"].astype(str).str.strip() == "IDO")
                  & (raw["TckrSymb"].astype(str).str.strip().isin(SYMS))]
        out = pd.DataFrame({"symbol": raw["TckrSymb"].str.strip(),
                            "expiry": pd.to_datetime(raw["FininstrmActlXpryDt"]),
                            "strike": raw["StrkPric"].astype(float), "type": raw["OptnTp"].str.strip(),
                            "close": raw["ClsPric"], "settle": raw["SttlmPric"], "last": raw["LastPric"],
                            "contracts": raw["TtlTradgVol"], "oi": raw["OpnIntrst"], "underlying": raw["UndrlygPric"]})
    out.insert(0, "date", d)
    out["source"] = source
    out = out[(out.expiry >= d) & (out.expiry <= d + pd.Timedelta(days=KEEP_DAYS))]
    return out.drop_duplicates(["date", "symbol", "expiry", "strike", "type"])[COLS]


def part_path(parts: Path, d: pd.Timestamp) -> Path:
    return parts / f"{d.strftime('%Y%m%d')}.csv"


def fetch(parts: Path):
    parts.mkdir(parents=True, exist_ok=True)
    wk, days = week_days()
    todo = [d for d in sorted(days, reverse=True) if not part_path(parts, d).exists()]
    print(f"[fetch] {len(wk)} weeks, {len(days)} days needed, {len(days) - len(todo)} already done, "
          f"{len(todo)} to fetch", flush=True)
    scratch = parts / "zips"
    scratch.mkdir(exist_ok=True)
    sess = requests.Session()
    sess.headers.update({"User-Agent": f45.UA, "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9",
                         "Referer": "https://www.nseindia.com/"})
    try:
        sess.get("https://www.nseindia.com", timeout=20)
    except Exception:
        pass
    failed = []
    t0 = time.time()
    for i, d in enumerate(todo, 1):
        time.sleep(f45.PAUSE)
        raw, source = f45.download(sess, d, scratch)
        if raw is None:
            failed.append({"date": d.date(), "reason": source})
            print(f"[fetch] {d.date()} FAILED ({source})", flush=True)
            continue
        keep = parse82(raw, d, source)
        p = part_path(parts, d)
        tmp = p.with_suffix(".tmp")
        keep.to_csv(tmp, index=False, date_format="%Y-%m-%d")
        os.replace(tmp, p)
        if i % 10 == 0 or i == len(todo) or i <= 3:
            el = time.time() - t0
            print(f"[fetch] {i}/{len(todo)} done, last {d.date()} ({source}, {len(keep)} rows, "
                  f"{keep.symbol.nunique()} symbols), {el / i:.1f}s a file, ~{el / i * (len(todo) - i) / 60:.0f} min left",
                  flush=True)
    fp = parts / "failed.csv"
    pd.DataFrame(failed, columns=["date", "reason"]).to_csv(fp.with_suffix(".tmp"), index=False)
    os.replace(fp.with_suffix(".tmp"), fp)
    print(f"[fetch] finished: {len(todo) - len(failed)} fetched, {len(failed)} failed", flush=True)


def combine(parts: Path):
    """The day files into OUT, and DAYS: one row per needed day, fetched or not (a fetched file can hold no rows)."""
    files = sorted(parts.glob("[0-9]*.csv"))
    frames = {pd.Timestamp(f.stem): pd.read_csv(f) for f in files}
    df = pd.concat(frames.values(), ignore_index=True)
    df = df.sort_values(["date", "symbol", "expiry", "type", "strike"])
    tmp = OUT.with_name(OUT.name + ".tmp")
    df.to_csv(tmp, index=False, compression="gzip")
    os.replace(tmp, OUT)
    _, days = week_days()
    fp = parts / "failed.csv"
    why = {}
    if fp.exists():
        f = pd.read_csv(fp, parse_dates=["date"])
        why = dict(zip(f.date, f.reason))
    st = pd.DataFrame({"date": days})
    st["fetched"] = st.date.isin(frames.keys())
    st["rows"] = [len(frames[d]) if d in frames else 0 for d in st.date]
    st["reason_if_missing"] = [("" if d in frames else why.get(d, "not attempted")) for d in st.date]
    tmp = DAYS.with_name(DAYS.name + ".tmp")
    st.to_csv(tmp, index=False, date_format="%Y-%m-%d")
    os.replace(tmp, DAYS)
    print(f"[combine] {len(files)} day files, {len(df):,} rows -> {OUT}; {int(st.fetched.sum())} of {len(st)} "
          f"needed days fetched -> {DAYS}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", default=str(Path(tempfile.gettempdir()) / "row82_parts"))
    ap.add_argument("--combine", action="store_true")
    a = ap.parse_args()
    if a.combine:
        combine(Path(a.parts))
    else:
        fetch(Path(a.parts))
    sys.exit(0)
