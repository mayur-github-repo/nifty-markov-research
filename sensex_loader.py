"""
sensex_loader.py - SENSEX (BSE) weekly option one-minute bars for row 70, from two free Hugging Face datasets.

SOURCES (downloaded 2026-10-02, the owner approved downloads that day; private research only, never republish)
    codepyx23/india-index-options-1m   licence CC BY-NC 4.0 (non-commercial). options/SENSEX/{EXPIRY}.parquet, one file per
                                       expiry; index/SENSEX.parquet, SENSEX one-minute spot; options/NIFTY/{EXPIRY}.parquet for
                                       a sample of NIFTY expiries (a provenance check against the project's NIFTY files).
    rissin/nse-options-intraday        licence "other". upstox_intraday/SENSEX/SENSEX_{YEAR}.parquet, one file per year, said to
                                       be Upstox's expired-contract one-minute candles from October 2024; NIFTY_2024 for the
                                       same provenance check.
    Every file is checked on arrival against the SHA-256 Hugging Face lists for it (its LFS object id) and its size; the
    result is in data/options/sensex/manifest.csv, one row per file.

READING PARQUET WITHOUT CHANGING THE PROJECT'S PYTHON
    The project venv has no parquet reader, and with pandas 3 installing pyarrow there would change the default string
    type of every other script. So the one-time conversion (--convert) runs under a separate interpreter that has pyarrow
    (a throwaway venv in the session scratchpad), and writes csv.gz files under data/options/sensex/cache/. Everything
    else, including 70_sensex_close_dip.py, reads only those csv.gz files with .venv/bin/python, the dhan_loader pattern.

USE
    .venv/bin/python sensex_loader.py --download            fetch and verify every file listed in FILES (idempotent)
    <python with pyarrow> sensex_loader.py --convert        parquet -> csv.gz cache (one time)
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DIR = ROOT / "data" / "options" / "sensex"
CACHE = DIR / "cache"
MANIFEST = DIR / "manifest.csv"
HF = "https://huggingface.co"
UA = {"User-Agent": "Mozilla/5.0 (research download; private use)"}

# (source key, Hugging Face repo, folder in the repo, which files: None = all, else a predicate on the file name)
NIFTY_SAMPLE = {  # NIFTY expiries inside the project's validated NIFTY minute files (Kaggle 2020-01..2024-10, Dhan 2025-01..)
    "2024-01-04", "2024-02-01", "2024-03-07", "2024-04-04", "2024-05-02", "2024-06-06", "2024-07-04", "2024-08-01",
    "2024-09-05", "2024-10-03", "2024-10-10", "2024-10-17", "2024-10-24", "2024-10-31",
    "2025-01-09", "2025-02-06", "2025-03-06", "2025-04-03", "2025-05-08", "2025-06-05", "2025-07-03", "2025-09-02",
    "2025-11-04", "2026-01-06", "2026-03-02", "2026-05-05", "2026-07-07"}
FILES = [
    ("codepyx23", "codepyx23/india-index-options-1m", "options/SENSEX", None, "CC BY-NC 4.0"),
    ("codepyx23", "codepyx23/india-index-options-1m", "index", lambda n: n == "SENSEX.parquet", "CC BY-NC 4.0"),
    ("codepyx23", "codepyx23/india-index-options-1m", "options/NIFTY", lambda n: n[:10] in NIFTY_SAMPLE, "CC BY-NC 4.0"),
    ("codepyx23", "codepyx23/india-index-options-1m", "", lambda n: n == "README.md", "CC BY-NC 4.0"),
    ("rissin", "rissin/nse-options-intraday", "upstox_intraday/SENSEX", None, "other"),
    ("rissin", "rissin/nse-options-intraday", "upstox_intraday/NIFTY", lambda n: n == "NIFTY_2024.parquet", "other"),
    ("rissin", "rissin/nse-options-intraday", "", lambda n: n == "README.md", "other"),
]
MANIFEST_COLS = ["source", "repo", "file", "bytes", "sha256", "check", "url", "licence", "downloaded"]


def _get_json(url: str):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return json.load(r)


def listing(repo: str, folder: str) -> list[dict]:
    url = f"{HF}/api/datasets/{repo}/tree/main/{folder}" if folder else f"{HF}/api/datasets/{repo}/tree/main"
    return [x for x in _get_json(url) if x.get("type") == "file"]


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_manifest() -> dict:
    if not MANIFEST.exists():
        return {}
    with open(MANIFEST, newline="") as f:
        return {r["file"]: r for r in csv.DictReader(f)}


def _write_manifest(rows: dict) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    with open(MANIFEST, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=MANIFEST_COLS)
        w.writeheader()
        for k in sorted(rows):
            w.writerow({c: rows[k].get(c, "") for c in MANIFEST_COLS})


def download(verbose: bool = True) -> dict:
    """Fetch every listed file not yet on disk with a matching SHA-256; record each in the manifest."""
    man = _read_manifest()
    for src, repo, folder, pick, lic in FILES:
        for x in listing(repo, folder):
            name = x["path"].split("/")[-1]
            if pick is not None and not pick(name):
                continue
            rel = f"{src}/{x['path']}"
            dest = DIR / rel
            want = (x.get("lfs") or {}).get("oid")          # SHA-256 of the file (LFS); small text files have none
            size = int(x.get("size", 0))
            url = f"{HF}/datasets/{repo}/resolve/main/{x['path']}"
            if dest.exists() and rel in man and man[rel]["check"].startswith("ok"):
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = dest.with_suffix(dest.suffix + ".part")
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r, \
                            open(tmp, "wb") as f:
                        while True:
                            b = r.read(1 << 22)
                            if not b:
                                break
                            f.write(b)
                    break
                except Exception as e:                       # noqa: BLE001 - retried, then reported
                    if attempt == 2:
                        raise
                    print(f"  retry {rel}: {e}", flush=True)
                    time.sleep(5)
            got = _sha256(tmp)
            nbytes = tmp.stat().st_size
            if want:
                check = "ok: sha256 and size match" if (got == want and nbytes == size) else "MISMATCH"
            else:
                check = "ok: size matches (no sha256 listed)" if nbytes == size else "MISMATCH"
            tmp.replace(dest)
            man[rel] = dict(source=src, repo=repo, file=rel, bytes=nbytes, sha256=got, check=check, url=url, licence=lic,
                            downloaded=time.strftime("%Y-%m-%d %H:%M:%S"))
            _write_manifest(man)
            if verbose:
                print(f"  {check:28s} {nbytes:>12,d}  {rel}", flush=True)
    return man


INDEPENDENT = DIR / "independent" / "sensex_candlestick_data.csv"
INDEPENDENT_URL = ("https://www.kaggle.com/api/v1/datasets/download/sandeepkapri/"
                   "sensex-minute-data-08-mar-2018-to-22-mar-2024/sensex_candlestick_data.csv")


def download_independent(verbose: bool = True) -> dict:
    """An independent SENSEX minute series for the spot check: Kaggle sandeepkapri/sensex-minute-data-08-mar-2018-to-
    22-mar-2024 (licence in its LICENSE file), one CSV. Kaggle lists no hash for it, so the size is checked against
    Kaggle's listing (34,628,664 bytes) and the SHA-256 recorded."""
    import io
    import zipfile
    man = _read_manifest()
    rel = "independent/sensex_candlestick_data.csv"
    if INDEPENDENT.exists() and rel in man and man[rel]["check"].startswith("ok"):
        return man
    INDEPENDENT.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(INDEPENDENT_URL, headers=UA), timeout=300) as r:
        body = r.read()
    if body[:2] == b"PK":                                   # Kaggle may send the file zipped
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            body = z.read(z.namelist()[0])
    INDEPENDENT.write_bytes(body)
    check = "ok: size matches Kaggle's listing" if len(body) == 34628664 else f"MISMATCH ({len(body)} bytes)"
    man[rel] = dict(source="kaggle sandeepkapri", repo="sandeepkapri/sensex-minute-data-08-mar-2018-to-22-mar-2024",
                    file=rel, bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), check=check,
                    url=INDEPENDENT_URL, licence="see the dataset's LICENSE file",
                    downloaded=time.strftime("%Y-%m-%d %H:%M:%S"))
    _write_manifest(man)
    if verbose:
        print(f"  {check}  {rel}", flush=True)
    return man


# ------------------------------------------------------------------------------- parquet -> csv.gz (needs pyarrow)
TIDY = ["timestamp", "expiry", "strike", "type", "open", "high", "low", "close", "volume", "oi"]


def _tidy(df, ts_col: str, oi_col: str):
    """One frame in the project's tidy layout: India clock time (the stamp's own +05:30 offset dropped), strike as an
    integer, type CE/PE."""
    import pandas as pd
    ts = pd.to_datetime(df[ts_col])
    if ts.dt.tz is None:
        raise ValueError("expected time-zone-aware stamps")
    ts = ts.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    out = pd.DataFrame({"timestamp": ts, "expiry": pd.to_datetime(df["expiry"].astype(str).str[:10]),
                        "strike": df["strike"].astype(float).round().astype("int64"),
                        "type": df["option_type"].astype(str).str.upper().str.strip(),
                        "open": df["open"].astype(float), "high": df["high"].astype(float),
                        "low": df["low"].astype(float), "close": df["close"].astype(float),
                        "volume": df["volume"].astype("int64"), "oi": df[oi_col].fillna(-1).astype("int64")})
    bad = set(out["type"]) - {"CE", "PE"}
    if bad:
        raise ValueError(f"unexpected option types {bad}")
    return out


def _write_near(src: str, und: str, chunks, max_ahead: int | None = None) -> dict:
    """Two passes over `chunks` (callables, each returning one tidy frame). Pass 1 lists every (day, expiry) the source
    holds; pass 2 keeps, for each day, the bars of the earliest expiry on or after that day that has bars that day (the
    source's nearest) and writes them a month per file. The (day, expiry) list is saved, so a missing nearest expiry is
    seen later and never silently replaced by the next one. max_ahead: keep only rows at most that many calendar days
    before their own expiry (used for the NIFTY sample, where only some expiries were downloaded)."""
    import pandas as pd
    summ = []
    for load in chunks:
        df = load()
        df["date"] = df["timestamp"].dt.normalize()
        df = df[df["expiry"] >= df["date"]]
        if max_ahead is not None:
            df = df[(df["expiry"] - df["date"]).dt.days <= max_ahead]
        summ.append(df.groupby(["date", "expiry"]).agg(rows=("close", "size"), strikes=("strike", "nunique"),
                                                       first=("timestamp", "min"), last=("timestamp", "max")))
    exps = pd.concat(summ).groupby(level=[0, 1]).agg(rows=("rows", "sum"), strikes=("strikes", "max"),
                                                     first=("first", "min"), last=("last", "max")).reset_index()
    exps.to_csv(CACHE / f"{src}_{und}_expiries.csv.gz", index=False, date_format="%Y-%m-%d %H:%M",
                compression="gzip")
    nearest = exps.groupby("date")["expiry"].min()
    parts: dict = {}
    for load in chunks:
        df = load()
        df["date"] = df["timestamp"].dt.normalize()
        df = df[df["expiry"] == df["date"].map(nearest)]
        for per, g in df.groupby(df["timestamp"].dt.to_period("M")):
            parts.setdefault(per, []).append(g.drop(columns=["date"]))
    for per, gs in sorted(parts.items()):
        g = pd.concat(gs, ignore_index=True).sort_values(["timestamp", "strike", "type"], kind="stable")
        g = g.drop_duplicates(subset=["timestamp", "expiry", "strike", "type"], keep="first")
        g.to_csv(CACHE / f"{src}_{und}_near_{per.year}-{per.month:02d}.csv.gz", index=False,
                 date_format="%Y-%m-%d %H:%M", compression="gzip")
    return dict(days=int(exps["date"].nunique()), expiries=int(exps["expiry"].nunique()))


def convert(verbose: bool = True) -> None:
    """One time, under an interpreter with pyarrow: every downloaded parquet file -> csv.gz under cache/."""
    import pandas as pd
    import pyarrow.parquet as pq
    CACHE.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    def cp_loader(p, und):
        def load():
            d = pq.read_table(p).to_pandas()
            if (~d["symbol"].astype(str).str.upper().str.startswith(und)).any():
                raise ValueError(f"{p.name}: a symbol not starting with {und}")
            return _tidy(d, "timestamp", "open_interest")
        return load

    def ri_loader(p, i, und):
        def load():
            d = pq.ParquetFile(p).read_row_group(i, columns=["timestamp", "underlying", "expiry", "strike", "option_type",
                                                            "open", "high", "low", "close", "volume", "oi"]).to_pandas()
            if (d["underlying"].astype(str).str.upper() != und).any():
                raise ValueError(f"{p.name}: an underlying other than {und}")
            return _tidy(d, "timestamp", "oi")
        return load

    # codepyx23: one file per expiry
    for und, ahead in (("SENSEX", None), ("NIFTY", 7)):
        files = sorted((DIR / "codepyx23" / "options" / und).glob("*.parquet"))
        got = _write_near("codepyx23", und, [cp_loader(p, und) for p in files], max_ahead=ahead)
        if verbose:
            print(f"  codepyx23 {und}: {len(files)} expiry files, {got} [{time.time() - t0:.0f}s]", flush=True)
    ix = pq.read_table(DIR / "codepyx23" / "index" / "SENSEX.parquet").to_pandas()
    if (ix["symbol"].astype(str).str.upper() != "SENSEX").any():
        raise ValueError("index/SENSEX.parquet: a symbol other than SENSEX")
    ts = pd.to_datetime(ix["timestamp"]).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    pd.DataFrame({"date": ts, "open": ix["open"], "high": ix["high"], "low": ix["low"], "close": ix["close"],
                  "volume": ix["volume"]}).sort_values("date").to_csv(
        CACHE / "codepyx23_SENSEX_index.csv.gz", index=False, date_format="%Y-%m-%d %H:%M", compression="gzip")
    # rissin: one file per year, every expiry
    for und, years in (("SENSEX", None), ("NIFTY", ["2024"])):
        chunks = []
        for p in sorted((DIR / "rissin" / "upstox_intraday" / und).glob("*.parquet")):
            if years and not any(y in p.name for y in years):
                continue
            chunks += [ri_loader(p, i, und) for i in range(pq.ParquetFile(p).metadata.num_row_groups)]
        got = _write_near("rissin", und, chunks)
        if verbose:
            print(f"  rissin {und}: {len(chunks)} row groups, {got} [{time.time() - t0:.0f}s]", flush=True)


# ------------------------------------------------------------------------------------- BSE's own daily option records
BSE_DIR = DIR / "bse"
BSE_UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/126.0 Safari/537.36", "Referer": "https://www.bseindia.com/"}
BSE_FIRST, BSE_LAST = "2023-08-01", "2026-07-31"
BSE_PAUSE = 1.2                     # seconds between requests: a polite pace


def bse_urls(day) -> list[tuple[str, str]]:
    """BSE's equity-derivatives bhavcopy for one day: the common (UDiFF) CSV from 2024, the older zip before it.
    Both patterns were read off bseindia.com on 2026-10-02 (the CSV on 2024-01-02 and later, the zip on 2023 dates)."""
    import datetime as _dt
    d = _dt.date.fromisoformat(str(day)[:10])
    new = (f"https://www.bseindia.com/download/BhavCopy/Derivative/BhavCopy_BSE_FO_0_0_0_{d:%Y%m%d}_F_0000.CSV",
           f"BhavCopy_BSE_FO_0_0_0_{d:%Y%m%d}_F_0000.CSV")
    old = (f"https://www.bseindia.com/download/Bhavcopy/Derivative/bhavcopy{d:%d-%m-%y}.zip", f"bhavcopy{d:%d-%m-%y}.zip")
    return [new, old] if d.year >= 2024 else [old, new]


def download_bse(first: str = BSE_FIRST, last: str = BSE_LAST, verbose: bool = True) -> dict:
    """Every weekday in [first, last]: fetch BSE's derivatives bhavcopy if not on disk. A holiday returns BSE's HTML
    page instead of a file and is recorded as 'no file'. One row per day in data/options/sensex/bse/bse_manifest.csv."""
    import datetime as _dt
    BSE_DIR.mkdir(parents=True, exist_ok=True)
    mf = BSE_DIR / "bse_manifest.csv"
    cols = ["date", "file", "bytes", "sha256", "url", "status", "downloaded"]
    rows = {}
    if mf.exists():
        with open(mf, newline="") as f:
            rows = {r["date"]: r for r in csv.DictReader(f)}
    d, end = _dt.date.fromisoformat(first), _dt.date.fromisoformat(last)
    while d <= end:
        key = d.isoformat()
        if d.weekday() < 5 and (key not in rows or rows[key]["status"] == "error"):
            got = None
            for url, name in bse_urls(d):
                try:
                    with urllib.request.urlopen(urllib.request.Request(url, headers=BSE_UA), timeout=120) as r:
                        body = r.read()
                        ctype = r.headers.get("Content-Type", "")
                except Exception as e:                       # noqa: BLE001 - recorded, retried on the next run
                    got = dict(date=key, file="", bytes=0, sha256="", url=url, status="error", downloaded=str(e)[:80])
                    time.sleep(BSE_PAUSE)
                    continue
                time.sleep(BSE_PAUSE)
                if "html" in ctype.lower() or body[:15].lower().startswith(b"<!doctype html"):
                    got = dict(date=key, file="", bytes=0, sha256="", url=url, status="no file",
                               downloaded=time.strftime("%Y-%m-%d %H:%M:%S"))
                    continue
                (BSE_DIR / name).write_bytes(body)
                got = dict(date=key, file=f"bse/{name}", bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), url=url,
                           status="ok", downloaded=time.strftime("%Y-%m-%d %H:%M:%S"))
                break
            rows[key] = got
            with open(mf, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=cols)
                w.writeheader()
                for k in sorted(rows):
                    w.writerow(rows[k])
            if verbose and got["status"] != "ok":
                print(f"  {key}: {got['status']} {got['downloaded'] if got['status'] == 'error' else ''}", flush=True)
        d += _dt.timedelta(days=1)
    n_ok = sum(r["status"] == "ok" for r in rows.values())
    if verbose:
        print(f"BSE: {n_ok} daily files on disk, {sum(r['status'] == 'no file' for r in rows.values())} weekdays with none "
              f"(holidays), {sum(r['status'] == 'error' for r in rows.values())} errors", flush=True)
    return rows


# ------------------------------------------------------------------------------------------------ reading (pandas only)
BSE_PANEL = CACHE / "bse_sensex_daily.csv.gz"


def _parse_bse_old(path: Path, day) -> "pd.DataFrame":
    """BSE's older derivatives bhavcopy (a zip holding one csv): SENSEX index options only. Its 'Contracts Traded' counts
    contracts (lots), and on a contract's own expiry day its 'Close' is the index, not a premium (seen 2026-10-02)."""
    import io
    import zipfile
    import pandas as pd
    with zipfile.ZipFile(path) as z:
        d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), skipinitialspace=True)
    d.columns = [c.strip() for c in d.columns]
    d = d[(d["Contract Type"].astype(str).str.strip() == "IO")
          & d["Symbol"].astype(str).str.match(r"^SENSEX\d")]          # SENSEX, not SENSEX50 or BANKEX
    out = pd.DataFrame({"date": pd.Timestamp(day), "expiry": pd.to_datetime(d["Expiry"].astype(str).str.strip(),
                                                                            format="%d %b %Y"),
                        "strike": pd.to_numeric(d["Strike"]).round().astype("int64"),
                        "type": d["Option Type"].astype(str).str.strip().map({"CALL": "CE", "PUT": "PE"}),
                        "open": pd.to_numeric(d["Open"], errors="coerce"),
                        "high": pd.to_numeric(d["High"], errors="coerce"),
                        "low": pd.to_numeric(d["Low"], errors="coerce"),
                        "close": pd.to_numeric(d["Close"], errors="coerce"), "last": np.nan, "underlying": np.nan,
                        "contracts": pd.to_numeric(d["Contracts Traded"], errors="coerce"), "units": np.nan,
                        "lot": np.nan, "trades": np.nan, "format": "old"})
    return out


def _parse_bse_new(path: Path, day) -> "pd.DataFrame":
    """BSE's common (UDiFF) derivatives bhavcopy: SENSEX index options (FinInstrmTp IDO). TtlTradgVol is in units
    (TtlTrfVal = units x (strike + premium), checked 2026-10-02); NewBrdLotQty is the lot."""
    import pandas as pd
    d = pd.read_csv(path)
    d = d[(d["FinInstrmTp"].astype(str).str.strip() == "IDO") & (d["TckrSymb"].astype(str).str.strip() == "SENSEX")]
    lot = pd.to_numeric(d["NewBrdLotQty"], errors="coerce")
    units = pd.to_numeric(d["TtlTradgVol"], errors="coerce")
    out = pd.DataFrame({"date": pd.Timestamp(day), "expiry": pd.to_datetime(d["XpryDt"].astype(str).str[:10]),
                        "strike": pd.to_numeric(d["StrkPric"]).round().astype("int64"),
                        "type": d["OptnTp"].astype(str).str.strip(),
                        "open": pd.to_numeric(d["OpnPric"], errors="coerce"),
                        "high": pd.to_numeric(d["HghPric"], errors="coerce"),
                        "low": pd.to_numeric(d["LwPric"], errors="coerce"),
                        "close": pd.to_numeric(d["ClsPric"], errors="coerce"),
                        "last": pd.to_numeric(d["LastPric"], errors="coerce"),
                        "underlying": pd.to_numeric(d["UndrlygPric"], errors="coerce"),
                        "contracts": units / lot, "units": units, "lot": lot,
                        "trades": pd.to_numeric(d["TtlNbOfTxsExctd"], errors="coerce"), "format": "new"})
    return out


def build_bse_panel(verbose: bool = True) -> "pd.DataFrame":
    """Every downloaded BSE daily file -> one table of SENSEX option contract-days (cache/bse_sensex_daily.csv.gz)."""
    import pandas as pd
    mf = pd.read_csv(BSE_DIR / "bse_manifest.csv")
    frames = []
    for r in mf[mf["status"] == "ok"].itertuples():
        p = DIR / r.file
        frames.append(_parse_bse_old(p, r.date) if p.suffix == ".zip" else _parse_bse_new(p, r.date))
    pan = pd.concat(frames, ignore_index=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    pan.to_csv(BSE_PANEL, index=False, date_format="%Y-%m-%d", compression="gzip")
    if verbose:
        print(f"  BSE panel: {len(pan):,} SENSEX option contract-days on {pan['date'].nunique()} days", flush=True)
    return pan


def bse_panel() -> "pd.DataFrame":
    import pandas as pd
    if not BSE_PANEL.exists():
        return build_bse_panel()
    return pd.read_csv(BSE_PANEL, parse_dates=["date", "expiry"])


def expiries(src: str, und: str = "SENSEX") -> "pd.DataFrame":
    """Every (day, expiry) the source holds, with its row and strike counts and its first and last stamp."""
    import pandas as pd
    return pd.read_csv(CACHE / f"{src}_{und}_expiries.csv.gz", parse_dates=["date", "expiry", "first", "last"])


_MONTHS: dict = {}


def _month(src: str, und: str, per) -> "pd.DataFrame | None":
    import pandas as pd
    key = (src, und, per)
    if key not in _MONTHS:
        p = CACHE / f"{src}_{und}_near_{per.year}-{per.month:02d}.csv.gz"
        if not p.exists():
            _MONTHS[key] = None
        else:
            d = pd.read_csv(p, dtype={"strike": "int64", "type": "str", "volume": "int64", "oi": "int64"})
            d["timestamp"] = pd.to_datetime(d["timestamp"], format="%Y-%m-%d %H:%M")
            d["expiry"] = pd.to_datetime(d["expiry"].astype(str).str[:10], format="%Y-%m-%d")
            _MONTHS[key] = d
    return _MONTHS[key]


def load_near(src: str, start, end=None, und: str = "SENSEX", before: str | None = None, raw: bool = False):
    """The source's nearest-expiry bars for every day in [start, end]: traded bars only (volume above 0) unless raw.
    before='HH:MM' keeps only bars stamped before that clock time (stage A reads nothing at or after 15:00)."""
    import pandas as pd
    lo = pd.Timestamp(start).normalize()
    hi = (pd.Timestamp(end) if end is not None else lo).normalize()
    frames = []
    for per in pd.period_range(lo, hi, freq="M"):
        m = _month(src, und, per)
        if m is not None:
            frames.append(m[(m["timestamp"] >= lo) & (m["timestamp"] < hi + pd.Timedelta(days=1))])
    if not frames:
        return pd.DataFrame(columns=TIDY)
    out = pd.concat(frames, ignore_index=True)
    if before is not None:
        out = out[out["timestamp"].dt.strftime("%H:%M") < before]
    if not raw:
        out = out[out["volume"] > 0]
    return out.sort_values(["timestamp", "strike", "type"], kind="stable").reset_index(drop=True)


_INDEX = None


def load_index() -> "pd.DataFrame":
    """C's SENSEX one-minute index bars (India time, start-of-minute stamps once checked), indexed by stamp."""
    global _INDEX
    import pandas as pd
    if _INDEX is None:
        ix = pd.read_csv(CACHE / "codepyx23_SENSEX_index.csv.gz")
        ix["date"] = pd.to_datetime(ix["date"], format="%Y-%m-%d %H:%M")
        _INDEX = ix.drop_duplicates("date").sort_values("date").set_index("date")[["open", "high", "low", "close"]]
    return _INDEX


def load_independent() -> "pd.DataFrame":
    """Kaggle sandeepkapri's SENSEX minute file, indexed by its own stamp (India time)."""
    import pandas as pd
    d = pd.read_csv(INDEPENDENT)
    ts = pd.to_datetime(d["Date"].astype(str) + " " + d["Time"].astype(str), format="%d-%m-%Y %H:%M:%S")
    return pd.DataFrame({"open": d["Open"].to_numpy(float), "high": d["High"].to_numpy(float),
                         "low": d["Low"].to_numpy(float), "close": d["Close"].to_numpy(float)},
                        index=ts).sort_index()


if __name__ == "__main__":
    if "--download" in sys.argv:
        m = download()
        bad = [k for k, v in m.items() if not v["check"].startswith("ok")]
        print(f"manifest: {len(m)} files, {sum(int(v['bytes']) for v in m.values()):,} bytes, failing {len(bad)} {bad[:5]}")
    if "--download-bse" in sys.argv:
        download_bse()
    if "--download-independent" in sys.argv:
        download_independent()
    if "--convert" in sys.argv:
        convert()
