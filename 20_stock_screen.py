"""
Step 20 - the stock personality screen, part 1: universe, data and per-stock metrics on TRAIN (2010-01-01 to 2021-12-31).

ROADMAP ROW 20, AS REGISTERED (AMENDED 2026-10-01 BEFORE ANY DATA WAS READ; printed in the report as written; see ROW20 below)

THE RULE (expands row 20; fixed in this header before any stock data was read)
    universe   every stock with single-stock futures (FUTSTK) in NSE's F&O bhavcopy for 2021-12-31, fetched ONCE with file
               45's URL pattern and browser User-Agent (one cookie visit, one GET, no retry loop) and saved to
               data/fo_stocks_2021-12-31.csv; later runs read that file and never touch NSE.
    matching   each symbol is found in eod2 through eod2's own ISIN history (isin_symbol_map.json, isin2hist): the ISIN
               active under that symbol on 2021-12-31, then that ISIN's latest symbol, which is the file name eod2 uses
               (for example SRTRANSFIN lives in shriramfin.csv). Only symbol NAMES are read from that map, never a
               price. A name with no file is reported as missing with the date its ISIN history ends. Every match is
               checked by the ratio of the 2021-12-31 futures close to eod2's close that day (1 or a split factor).
    THE HARD RULE  every loader reads a file line by line and stops at the first date after 2021-12-31, asserts the
               kept dates are in order, and asserts the maximum date is on or before 2021-12-31. Nothing later is
               parsed. NIFTY's gaps and beta come from data/NIFTY 50_day.csv through the same loader.
    calendar   NIFTY 50's trading days in TRAIN; stock rows on other days are dropped; a missing stock day is left
               missing (no carry-forward), so any return that needs it is missing too.
    hygiene    (declared before the run) days with zero volume, a non-positive price, or an open or close outside the
               day's low-high range are blanked; PRICE FLOOR as rows 34 and 37: stock-years whose median adjusted close
               is below Rs 10 are blanked, because back-adjusted prices are rounded to Rs 0.01 and a Rs 5 stock moves
               0.2% per rounding step, which manufactures reversal; 'BE' (trade-to-trade) series days are kept, counted.
    split check  as row 34: a stock with any TRAIN day whose close-to-close, open-to-open or gap move is above +100%
               or below -50% is EXCLUDED entirely and listed. Then a stock needs at least 1,500 TRAIN days with a
               valid close-to-close return.
    returns    log returns. close-to-close c2c(t) = ln C(t)/C(t-1); open-to-open o2o(t) = ln O(t)/O(t-1);
               gap(t) = ln O(t)/C(t-1); session(t) = ln C(t)/O(t). Each metric is computed on the stock's valid
               values in date order (missing days dropped), the same function for the real data and for row 21's nulls.
    metrics    (TRAIN only)
      ac1      lag-1 autocorrelation, with the heteroskedasticity-robust z = sqrt(n) rho / sqrt(delta_1), delta_1 as in
               Lo and MacKinlay (1988): n sum(e_t^2 e_{t-1}^2) / (sum e_t^2)^2 on demeaned returns.
      vr5, vr20  Lo and MacKinlay variance ratio at q = 5 and 20 on overlapping q-day sums, with the robust z*(q)
               = sqrt(n) (VR - 1) / sqrt(theta), theta = sum_{j=1}^{q-1} (2(q-j)/q)^2 delta_j.
      hurst    detrended fluctuation analysis: integrate the demeaned returns; 20 log-spaced window sizes from 10 days
               to a quarter of the sample (duplicates after rounding dropped); non-overlapping windows from the start
               and again from the end; a straight line fitted in each window; F(n) = root mean square of the residuals;
               Hurst = slope of log F(n) on log n. Random data gives about 0.5. Its z comes from row 21's null.
               Each of ac1, vr5, vr20 and hurst is computed on c2c AND on o2o returns; row 21 counts it only when the
               two agree in sign, scoring it by the weaker of the two z's.
      ac1_session, ac1_gap  lag-1 autocorrelation of session and of gap returns, robust z as ac1.
      gap-fill after a gap bigger than half the trailing 20-day spread of gaps (standard deviation of the previous
               20 days' gaps, at least 15 of them valid), did the day's range touch yesterday's close (low <= previous
               close after a gap up, high >= previous close after a gap down). Its z comes from row 21's own null.
      residual gap  beta = the least-squares slope of the stock's gap on NIFTY's gap over TRAIN; residual gap =
               gap - beta x NIFTY gap; metric = its lag-1 autocorrelation, robust z as ac1.
      DROPPED  'whether today's residual session predicts tomorrow's residual gap': both sides share the official
               close with opposite signs, so any error in that close pushes the correlation negative, towards a false
               reversal. The task allows it only on a last-traded price; eod2's daily files carry none (columns Date,
               Open, High, Low, Close, Volume, Series, TOTAL_TRADES, QTY_PER_TRADE, DLV_QTY), so it is not computed.
    sign convention  every z is stored so that NEGATIVE = reversion and POSITIVE = trend (gap-fill's is flipped in row
               21: a fill rate above chance is reversion).

KNOWN LIMITS, stated up front
    The official close is NSE's average of the last 30 minutes, not a traded price; the open is a single price (the
    pre-open auction price in recent years; its start date for every F&O stock is not verified here). NIFTY's own open
    in 2010 sits almost on the previous close (mean |gap| about 0.11% against 0.3-0.5% later), so in 2010 the residual
    gap is close to the raw gap. Names that ceased to exist after 2021 have no eod2 file, so even the 2021 list keeps a
    little survivorship.

Run:
  .venv/bin/python 20_stock_screen.py            (prints; fetches the F&O list only if data/fo_stocks_2021-12-31.csv is missing)
  .venv/bin/python 20_stock_screen.py --save     (also writes results/20_personality_train.csv)
"""
import argparse
import importlib.util
import io
import json
import time
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
EOD2 = DATA / "eod2_data"
FO_CSV = DATA / "fo_stocks_2021-12-31.csv"
NIFTY_CSV = DATA / "NIFTY 50_day.csv"
OUT_CSV = RESULTS / "20_personality_train.csv"
SCRATCH = Path("scratch")

CUT = "2021-12-31"                 # THE HARD RULE: nothing after this date is ever parsed
TRAIN_START = "2010-01-01"
UP_LIMIT, DOWN_LIMIT = 100.0, -50.0  # % single-day moves that look like an unadjusted split or bonus (row 34)
PRICE_FLOOR = 10.0                 # Rs; stock-years whose median adjusted close is below this are blanked (rows 34, 37)
MIN_DAYS = 1500                    # TRAIN days with a valid close-to-close return
GAP_WIN, GAP_MIN_VALID, GAP_K = 20, 15, 0.5   # gap-fill: trailing window, minimum valid gaps in it, threshold multiple
DFA_MIN, DFA_NSIZES = 10, 20       # DFA: smallest window, number of log-spaced sizes (largest = a quarter of the sample)
FOCUS = "HDFCBANK"

ROW20 = ("| 20 | STOCK PERSONALITY SCREEN, part 1: universe, data and metrics (AMENDED 2026-10-01 before any data was read; "
         "design in research/stock-personality-design.md) | universe = every stock with NSE futures on 2021-12-31, from that "
         "day's F&O bhavcopy, the only survivorship-free choice; data = eod2 adjusted daily; drop or trim any stock with a "
         "single-day move beyond +100% or -50% as row 34 did, and any stock with fewer than 1,500 TRAIN days. Per stock on "
         "TRAIN only: lag-1 autocorrelation of daily, session and gap returns; variance ratio at 5 and 20 days, "
         "heteroskedasticity-robust; Hurst by DFA; the vol-scaled gap-fill rate; and the residual gap (stock gap minus beta "
         "times NIFTY's gap) and whether today's residual session predicts it. EVERY autocorrelation, variance-ratio and "
         "Hurst metric is computed on close-to-close AND on open-to-open returns, and counts only when both agree in sign, "
         "because the official close is a 30-minute average that creates false autocorrelation (step 1b). Composite = count "
         "of metrics beyond their null bar, sign-consistent. Report where HDFCBANK sits on every metric | eod2_data (GitHub, "
         "about 1.3 GB); one NSE F&O bhavcopy for 2021-12-31; `NIFTY 50_day.csv` for beta | TRAIN 2010-01-01 to 2021-12-31, "
         "AMENDED from 2015 for power: the design's own arithmetic puts a Hurst of 0.55 at about 1,500 days, so 2015-2021's "
         "1,730 days sits at the threshold; every loader hard-clips at 2021-12-31 with an assertion | none; a measurement | "
         "none; row 21 grades it | not run | PROPOSED |")


def registered_row_check(row_text: str, number: int) -> str:
    """Compare the registered text held in the script with the roadmap's current line; say so if they differ."""
    line = next((l for l in (ROOT / "research" / "roadmap.md").read_text().splitlines()
                 if l.startswith(f"| {number} |")), None)
    if line is None:
        return f"roadmap row {number} not found in research/roadmap.md"
    return "matches the roadmap" if line.strip() == row_text.strip() else f"DIFFERS from the roadmap's current row {number}"


# ----------------------------------------------------------------------------- the hard-clipped loader
def read_clipped(path: Path, datecol: str) -> pd.DataFrame:
    """Read a date-sorted CSV line by line and stop at the first line dated after CUT. Nothing later is parsed."""
    kept = []
    with open(path) as f:
        header = f.readline()
        prev = ""
        for line in f:
            d = line[:10]
            if d > CUT:
                break
            assert d >= prev, f"{path.name}: dates out of order at {d}"
            prev = d
            kept.append(line)
    df = pd.read_csv(io.StringIO(header + "".join(kept)))
    df[datecol] = pd.to_datetime(df[datecol].astype(str).str[:10])
    if len(df):
        assert df[datecol].max() <= pd.Timestamp(CUT), f"{path.name}: a date after {CUT} was loaded"
    return df.set_index(datecol)


# ----------------------------------------------------------------------------- the one NSE request
def load45():
    spec = importlib.util.spec_from_file_location("f45", ROOT / "45_real_price_check.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def nse_session(m45):
    import requests
    s = requests.Session()
    s.headers.update({"User-Agent": m45.UA, "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9",
                      "Referer": "https://www.nseindia.com/"})
    return s


def fetch_fo_list() -> pd.DataFrame:
    """ONE request, as the task allows: file 45's cookie visit, then a single GET of the legacy F&O bhavcopy for
    2021-12-31. No retry loop and no jugaad fallback (file 45's download() has both, so it is not called)."""
    m45 = load45()
    d = pd.Timestamp(CUT)
    url = m45.url_for(d)
    sess = nse_session(m45)
    try:
        sess.get("https://www.nseindia.com", timeout=20)       # file 45's cookie visit; it often answers 403
    except Exception:
        pass
    t0 = time.strftime("%Y-%m-%d %H:%M:%S")
    r = sess.get(url, timeout=60)
    print(f"[nse] {t0} GET {url} -> HTTP {r.status_code}, {len(r.content):,} bytes")
    if r.status_code != 200 or r.content[:2] != b"PK":
        raise RuntimeError(f"F&O bhavcopy for {CUT} not fetched: HTTP {r.status_code}")
    SCRATCH.mkdir(parents=True, exist_ok=True)
    (SCRATCH / url.rsplit("/", 1)[-1]).write_bytes(r.content)
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        raw = pd.read_csv(z.open(z.namelist()[0]), low_memory=False)
    raw.columns = [c.strip() for c in raw.columns]
    fut = raw[raw["INSTRUMENT"].str.strip() == "FUTSTK"].copy()
    fut["SYMBOL"] = fut["SYMBOL"].str.strip()
    fut["EXPIRY_DT"] = pd.to_datetime(fut["EXPIRY_DT"].str.strip(), format="%d-%b-%Y")
    rows = []
    for sym, g in fut.groupby("SYMBOL"):
        g = g.sort_values("EXPIRY_DT")
        near = g.iloc[0]
        contracts, val = float(g["CONTRACTS"].sum()), float(g["VAL_INLAKH"].sum())
        vpc = val * 1e5 / contracts if contracts > 0 else np.nan
        rows.append({"symbol": sym, "near_expiry": near["EXPIRY_DT"].date(), "near_close": float(near["CLOSE"]),
                     "near_settle": float(near["SETTLE_PR"]), "near_contracts": int(near["CONTRACTS"]),
                     "near_open_interest": int(near["OPEN_INT"]), "contracts_all_expiries": int(contracts),
                     "value_lakh_all_expiries": round(val, 2),
                     "value_per_contract_rs": round(vpc) if np.isfinite(vpc) else np.nan,
                     "implied_lot": int(round(vpc / float(near["CLOSE"]))) if np.isfinite(vpc) else np.nan,
                     "expiries_listed": len(g), "fetched": time.strftime("%Y-%m-%d"), "source_url": url})
    out = pd.DataFrame(rows)
    out.to_csv(FO_CSV, index=False)
    print(f"[nse] saved {FO_CSV.relative_to(ROOT)}: {len(out)} stocks with futures on {CUT}")
    return out


def load_fo_list() -> pd.DataFrame:
    if not FO_CSV.exists():
        return fetch_fo_list()
    return pd.read_csv(FO_CSV)


# ----------------------------------------------------------------------------- universe matching
def resolve_universe(fo: pd.DataFrame) -> pd.DataFrame:
    """Map each 2021-12-31 futures symbol to its eod2 file through eod2's ISIN history (symbol names only)."""
    hist = json.loads((EOD2 / "isin_symbol_map.json").read_text())["isin2hist"]
    by_sym = defaultdict(list)
    for isin, h in hist.items():
        for e in h:
            by_sym[e["symbol"]].append((isin, e["from_date"], e["to_date"], h))
    rows = []
    for sym in fo["symbol"]:
        active = [(i, f, t, h) for (i, f, t, h) in by_sym.get(sym, []) if f <= CUT <= t]
        rec = {"symbol": sym, "isin": "", "eod2_symbol": "", "eod2_file": "", "match": "", "isin_history_ends": ""}
        if active:
            isin, _, _, h = active[0]
            last = h[-1]["symbol"]
            rec.update(isin=isin, isin_history_ends=h[-1]["to_date"])
            f = EOD2 / "daily" / f"{last.lower()}.csv"
            if f.exists():
                rec.update(eod2_symbol=last, eod2_file=f.name,
                           match="same symbol" if last == sym else f"renamed to {last}")
            else:
                rec["match"] = f"missing: no eod2 file; its ISIN history ends {h[-1]['to_date']} under {last}"
        else:
            f = EOD2 / "daily" / f"{sym.lower()}.csv"
            if f.exists():
                rec.update(eod2_symbol=sym, eod2_file=f.name, match="same symbol (no ISIN record active that day)")
            else:
                rec["match"] = "missing: no eod2 file and no ISIN record active on 2021-12-31"
        rows.append(rec)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- data: calendar, NIFTY, one stock
def load_nifty():
    n = read_clipped(NIFTY_CSV, "date")
    n = n.loc[TRAIN_START:CUT, ["open", "high", "low", "close"]].astype(float)
    assert n.index.max() <= pd.Timestamp(CUT)
    gap = np.log(n["open"] / n["close"].shift(1))
    return n.index, gap.to_numpy()


def load_stock(fname: str, cal: pd.DatetimeIndex) -> dict:
    """One stock on the TRAIN calendar, after the declared hygiene. Returns arrays and counts."""
    raw = read_clipped(EOD2 / "daily" / fname, "Date")
    close_2021 = float(raw["Close"].iloc[-1]) if len(raw) and raw.index[-1] == pd.Timestamp(CUT) else np.nan
    df = raw.loc[TRAIN_START:CUT].copy()
    info = {"rows_in_train": len(df), "close_on_2021_12_31": close_2021}
    off_cal = ~df.index.isin(cal)
    info["rows_off_calendar"] = int(off_cal.sum())
    df = df[~off_cal]
    info["be_series_days"] = int((df["Series"].astype(str).str.strip() == "BE").sum())
    px = df[["Open", "High", "Low", "Close"]].astype(float)
    bad = ((df["Volume"].fillna(0) <= 0) | (px <= 0).any(axis=1) | (px["High"] < px["Low"])
           | (px["Open"] > px["High"] * (1 + 1e-9)) | (px["Open"] < px["Low"] * (1 - 1e-9))
           | (px["Close"] > px["High"] * (1 + 1e-9)) | (px["Close"] < px["Low"] * (1 - 1e-9)))
    info["days_blanked_invalid"] = int(bad.sum())
    px = px[~bad]
    med = px["Close"].groupby(px.index.year).median()
    low_years = sorted(int(y) for y in med.index[med < PRICE_FLOOR])
    floor = px.index.year.isin(low_years)
    info["price_floor_years"] = ",".join(str(y) for y in low_years)
    info["days_blanked_price_floor"] = int(floor.sum())
    px = px[~floor].reindex(cal)
    O, H, L, C = (px[c].to_numpy() for c in ("Open", "High", "Low", "Close"))
    lO, lH, lL, lC = np.log(O), np.log(H), np.log(L), np.log(C)
    prevC, prevO = np.r_[np.nan, lC[:-1]], np.r_[np.nan, lO[:-1]]
    a = {"cc": lC - prevC, "oo": lO - prevO, "gap": lO - prevC, "sess": lC - lO, "up": lH - lO, "dn": lL - lO}
    flags = []
    for key, label in (("cc", "close-to-close"), ("oo", "open-to-open"), ("gap", "gap")):
        pct = (np.exp(a[key]) - 1) * 100
        hit = np.flatnonzero(np.isfinite(pct) & ((pct > UP_LIMIT) | (pct < DOWN_LIMIT)))
        flags += [(cal[i].date().isoformat(), label, float(pct[i])) for i in hit]
    info["split_flags"] = sorted(flags)
    info["train_days"] = int(np.isfinite(a["cc"]).sum())
    valid = np.flatnonzero(np.isfinite(C))
    info["first_train_day"] = cal[valid[0]].date().isoformat() if len(valid) else ""
    info["last_train_day"] = cal[valid[-1]].date().isoformat() if len(valid) else ""
    g = a["gap"]
    info["zero_gap_share"] = float((g[np.isfinite(g)] == 0).mean()) if np.isfinite(g).any() else np.nan
    return {"arrays": a, "info": info}


def gap_beta(gs: np.ndarray, gn: np.ndarray) -> float:
    ok = np.isfinite(gs) & np.isfinite(gn)
    return float(np.polyfit(gn[ok], gs[ok], 1)[0])


def gapfill_mask(gap, up, dn):
    """The eligible big-gap days and the trailing gap spread: |gap| > 0.5 x the standard deviation of the gaps of days
    t-20..t-1 (at least 15 valid), with today's open, high and low present."""
    sd = pd.Series(gap).shift(1).rolling(GAP_WIN, min_periods=GAP_MIN_VALID).std().to_numpy()
    ok = np.isfinite(gap) & np.isfinite(up) & np.isfinite(dn) & np.isfinite(sd) & (sd > 0)
    elig = ok & (np.abs(np.where(ok, gap, 0)) > GAP_K * np.where(ok, sd, np.inf))
    return elig, sd


def gapfill_inputs(gap, up, dn):
    """Eligible big-gap days in vol-scaled units: gap, up-excursion and down-excursion from the open, each divided by
    the trailing 20-day spread (standard deviation) of gaps, which uses days t-20..t-1 only."""
    elig, sd = gapfill_mask(gap, up, dn)
    return gap[elig] / sd[elig], up[elig] / sd[elig], dn[elig] / sd[elig]


def fill_rate(g, u, d) -> float:
    """Share of eligible gaps whose day range reached yesterday's close: after a gap up the low went down by at least
    the gap, after a gap down the high went up by at least the gap (vol-scaled log units; exact on a real day)."""
    if len(g) == 0:
        return np.nan
    return float(np.where(g > 0, d <= -g + 1e-12, u >= -g - 1e-12).mean())


def build_panel(verbose=True):
    """Everything row 20 measures, built once. Row 21 imports this so the real data and its nulls share one path."""
    cal, gn = load_nifty()
    fo = load_fo_list()
    uni = resolve_universe(fo).merge(fo[["symbol", "near_close", "value_per_contract_rs", "implied_lot"]], on="symbol")
    meta, arrays = [], {}
    for _, r in uni.iterrows():
        rec = r.to_dict()
        if not r["eod2_file"]:
            rec["status"] = "missing"
            meta.append(rec)
            continue
        st = load_stock(r["eod2_file"], cal)
        info = st["info"]
        flags = info.pop("split_flags")
        rec.update(info)
        rec["split_check_days"] = len(flags)
        rec["split_check_detail"] = "; ".join(f"{d} {lab} {p:+.0f}%" for d, lab, p in flags[:3]) + (" ..." if len(flags) > 3 else "")
        rec["price_ratio_2021_12_31"] = (r["near_close"] / info["close_on_2021_12_31"]
                                         if np.isfinite(info["close_on_2021_12_31"]) else np.nan)
        if flags:
            rec["status"] = "excluded: split check"
        elif info["train_days"] < MIN_DAYS:
            rec["status"] = "excluded: fewer than 1,500 TRAIN days"
        else:
            rec["status"] = "kept"
            arrays[r["symbol"]] = st["arrays"]
        meta.append(rec)
    meta = pd.DataFrame(meta)
    kept = [s for s in meta.loc[meta["status"] == "kept", "symbol"]]
    T, N = len(cal), len(kept)
    P = {k: np.full((T, N), np.nan) for k in ("cc", "oo", "sess", "gap", "resid", "up", "dn")}
    betas = {}
    for j, s in enumerate(kept):
        a = arrays[s]
        for k in ("cc", "oo", "sess", "gap", "up", "dn"):
            P[k][:, j] = a[k]
        betas[s] = gap_beta(a["gap"], gn)
        P["resid"][:, j] = a["gap"] - betas[s] * gn
    meta["beta_gap"] = meta["symbol"].map(betas)
    if verbose:
        print(f"[panel] calendar {cal[0].date()} to {cal[-1].date()}, {T} NIFTY trading days; {N} stocks kept")
    return {"cal": cal, "gn": gn, "meta": meta, "kept": kept, "P": P, "betas": betas}


# ----------------------------------------------------------------------------- the metrics (one code path, real and null)
def ac1_z(x):
    """Lag-1 autocorrelation and its heteroskedasticity-robust z (Lo-MacKinlay delta_1)."""
    n = len(x)
    e = x - x.mean()
    s2 = e @ e
    rho = (e[1:] @ e[:-1]) / s2
    e2 = e * e
    d1 = n * (e2[1:] @ e2[:-1]) / (s2 * s2)
    return float(rho), float(np.sqrt(n) * rho / np.sqrt(d1))


def vr_z(x, q):
    """Lo-MacKinlay variance ratio on overlapping q-sums, with the heteroskedasticity-robust z*(q)."""
    n = len(x)
    mu = x.mean()
    e = x - mu
    s2 = e @ e
    cs = np.concatenate([[0.0], np.cumsum(x)])
    sq = cs[q:] - cs[:-q] - q * mu
    m = q * (n - q + 1) * (1 - q / n)
    vr = ((sq @ sq) / m) / (s2 / (n - 1))
    e2 = e * e
    theta = sum((2 * (q - j) / q) ** 2 * n * (e2[j:] @ e2[:-j]) / (s2 * s2) for j in range(1, q))
    return float(vr), float(np.sqrt(n) * (vr - 1) / np.sqrt(theta))


def dfa_sizes(n):
    return np.unique(np.floor(np.logspace(np.log10(DFA_MIN), np.log10(n / 4), DFA_NSIZES)).astype(int))


def dfa_hurst(x):
    """Hurst exponent by DFA-1: profile of demeaned returns, windows from the start and from the end, linear detrend."""
    n = len(x)
    y = np.cumsum(x - x.mean())
    sizes = dfa_sizes(n)
    F = np.empty(len(sizes))
    for i, s in enumerate(sizes):
        k = n // s
        tc = np.arange(s, dtype=float) - (s - 1) / 2
        stt = tc @ tc
        seg = np.concatenate([y[:k * s].reshape(k, s), y[n - k * s:].reshape(k, s)])
        yc = seg - seg.mean(axis=1, keepdims=True)
        b = (yc @ tc) / stt
        F[i] = np.sqrt(((yc * yc).mean(axis=1) - b * b * stt / s).mean())
    return float(np.polyfit(np.log(sizes), np.log(F), 1)[0])


SERIES_METRICS = ("ac1_cc", "ac1_oo", "vr5_cc", "vr5_oo", "vr20_cc", "vr20_oo", "hurst_cc", "hurst_oo",
                  "ac1_session", "ac1_gap", "ac1_resid_gap")


def stock_metrics(cc, oo, sess, gap, resid) -> dict:
    """Every time-series metric for one stock from its valid returns in date order. Returns value and z (z of the
    Hurst rows is filled in by row 21's null)."""
    out = {}
    for tag, x in (("cc", cc), ("oo", oo)):
        out[f"ac1_{tag}"], out[f"ac1_{tag}_z"] = ac1_z(x)
        out[f"vr5_{tag}"], out[f"vr5_{tag}_z"] = vr_z(x, 5)
        out[f"vr20_{tag}"], out[f"vr20_{tag}_z"] = vr_z(x, 20)
        out[f"hurst_{tag}"] = dfa_hurst(x)
    out["ac1_session"], out["ac1_session_z"] = ac1_z(sess)
    out["ac1_gap"], out["ac1_gap_z"] = ac1_z(gap)
    out["ac1_resid_gap"], out["ac1_resid_gap_z"] = ac1_z(resid)
    return out


SERIES_KEYS = ("cc", "oo", "sess", "gap", "resid")


def panel_metrics(P, n_stocks, idx=None) -> list:
    """stock_metrics for every kept stock, on the rows of the panel in the order idx (None = real date order).
    The same row order is applied to every stock and every return type at once; each stock then keeps its valid values."""
    Q = {k: (P[k] if idx is None else P[k][idx]) for k in SERIES_KEYS}
    out = []
    for j in range(n_stocks):
        cols = []
        for k in SERIES_KEYS:
            x = Q[k][:, j]
            cols.append(x[np.isfinite(x)])
        out.append(stock_metrics(*cols))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    print(f"[row 20] registered text {registered_row_check(ROW20, 20)}")
    B = build_panel()
    meta, kept, P = B["meta"], B["kept"], B["P"]
    print(meta["status"].value_counts().to_string())
    t1 = time.time()
    rows = panel_metrics(P, len(kept))
    print(f"[metrics] {len(kept)} stocks in {time.time() - t1:.2f} s")
    met = pd.DataFrame(rows, index=kept)
    fills = {}
    for j, s in enumerate(kept):
        g, u, d = gapfill_inputs(P["gap"][:, j], P["up"][:, j], P["dn"][:, j])
        fills[s] = (len(g), fill_rate(g, u, d))
    met["gapfill_eligible_days"] = [fills[s][0] for s in kept]
    met["gapfill_rate"] = [fills[s][1] for s in kept]
    out = meta.merge(met, left_on="symbol", right_index=True, how="left")
    for c in ("price_ratio_2021_12_31", "zero_gap_share", "beta_gap"):
        out[c] = out[c].astype(float).round(6)
    if args.save:
        RESULTS.mkdir(exist_ok=True)
        out.to_csv(OUT_CSV, index=False, float_format="%.6g")
        print(f"[saved] {OUT_CSV.relative_to(ROOT)} ({len(out)} rows)")
    show = ["symbol", "status", "train_days", "beta_gap", "ac1_cc_z", "ac1_oo_z", "vr5_cc_z", "vr5_oo_z", "vr20_cc_z",
            "vr20_oo_z", "hurst_cc", "hurst_oo", "ac1_session_z", "ac1_gap_z", "ac1_resid_gap_z", "gapfill_rate"]
    print(out.loc[out["symbol"] == FOCUS, show].T.to_string())
    print(f"[done] {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
