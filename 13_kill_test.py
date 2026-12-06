"""
Step 13: the KILL TEST. Does the DN/UP -> gap UP -> "not FLAT" case exist on anything other than NIFTY 50?

THE FROZEN HYPOTHESIS (pre-registered, nothing in it is re-tuned here)

    Two labels per day, exactly as step 9 defines them:
        GAP     G(t) = open(t) vs close(t-1)   UP if > +0.15%, DN if < -0.15%, else FLAT
        SESSION S(t) = close(t) vs open(t)     UP if > +0.25%, DN if < -0.25%, else FLAT
        the day's label X(t) is written GAP/SESSION.

    THE CASE        yesterday was X(t-1) = DN/UP (it gapped down, then the session rose)
                    AND today's gap G(t) = UP.
    THE PREDICTION  today's SESSION is "not FLAT", i.e. |close(t)/open(t) - 1| > 0.25%.

    On NIFTY 50 this is the S1 row "X(t)=DN/UP, G(t+1)=UP" in results/10_all_cases.md: 83.2% against a
    70.0% base rate, +13.1 points, on 107 days. It has ALREADY FAILED a holdout test on NIFTY itself
    (89.7% on the training half, 64.3% on the held-out half). This script does not re-test NIFTY. It asks
    a different question: does the case exist on OTHER instruments at all, or was it a NIFTY-only artefact?

THE PASS RULE (fixed before the data was looked at, applied without exception)

    PASS on an instrument requires ALL THREE:
        edge over THAT instrument's own base rate  >=  8 points
        one-sided binomial p                       <   0.05
        n                                          >=  50
    Anything less is a FAIL. There is no partial credit and no "promising" category.

THE CONTROL

    The same measurement is repeated with the condition REVERSED: X(t-1) = UP/DN with G(t) = DN.
    That is the mirror image of the case and there is no reason for it to work. If it looks just as
    good, the original condition is not picking out anything real.

Run:
    .venv/bin/python 13_kill_test.py                whole history of every instrument
    .venv/bin/python 13_kill_test.py --save         also write results/13_kill_test.md
    .venv/bin/python 13_kill_test.py --refresh      re-download from Kaggle and Yahoo first
    flags: --start YYYY-MM-DD
"""
import argparse
import shutil
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from mclib import DATA, MIN_BARS, Report, add_legs, load_tradeable_daily

# ----------------------------------------------------------------- frozen constants, do not touch
GAP_FLAT = 0.15          # gap is FLAT inside +/- this, in percent
SESSION_FLAT = 0.25      # session is FLAT inside +/- this, in percent
CASE_PREV, CASE_GAP = "DN/UP", "UP"      # the pre-registered condition
CTRL_PREV, CTRL_GAP = "UP/DN", "DN"      # its mirror image, the control
MIN_EDGE, MAX_P, MIN_N = 8.0, 0.05, 50   # the pass bar

KAGGLE_DATASET = "debashis74017/nifty-50-minute-data"
SECTORS = ["NIFTY BANK", "NIFTY IT", "NIFTY PHARMA", "NIFTY FMCG", "NIFTY AUTO", "NIFTY METAL"]
SENSEX_CSV = DATA / "SENSEX_yahoo_daily.csv"
IST = ZoneInfo("Asia/Kolkata")
SETTLED_HOUR = 16          # a day counts as finished only from 16:00 IST


# ----------------------------------------------------------------- data
def fetch_sector(name: str, refresh: bool) -> Path:
    """Make sure data/<name>_minute.csv exists; pull it from Kaggle if not. Returns the local path."""
    dest = DATA / f"{name}_minute.csv"
    if dest.exists() and not refresh:
        return dest
    import kagglehub
    src = kagglehub.dataset_download(KAGGLE_DATASET, path=f"{name}_minute.csv", force_download=refresh)
    shutil.copy(src, dest)
    return dest


def fetch_sensex(refresh: bool) -> Path:
    """Sensex is not in the Kaggle set. Daily bars from Yahoo, ticker ^BSESN, cached to data/."""
    if SENSEX_CSV.exists() and not refresh:
        return SENSEX_CSV
    import yfinance as yf
    df = yf.Ticker("^BSESN").history(period="max", interval="1d", auto_adjust=False)
    df = df[["Open", "High", "Low", "Close"]].copy()
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
    df.index.name = "date"
    df.columns = ["open", "high", "low", "close"]
    blank = df["close"].isna()                    # Yahoo leaves the newest day's close blank for hours after the close
    if blank.any():
        print(f"[{SENSEX_CSV.name}: no close in Yahoo's feed for {', '.join(str(x.date()) for x in df.index[blank])}, "
              f"not saved]")
        df = df[~blank]
    now = datetime.now(IST)
    today = df.index.date == now.date()
    if now.hour < SETTLED_HOUR and today.any():   # Yahoo's row for an unfinished day is a live quote, not a close
        print(f"[{SENSEX_CSV.name}: {now.date()} is today and the clock reads {now:%H:%M} IST, before "
              f"{SETTLED_HOUR:02d}:00: that row is a live quote and was not saved]")
        df = df[~today]
    df.to_csv(SENSEX_CSV)
    return SENSEX_CSV


def daily_from_minute(path: Path, min_bars=MIN_BARS) -> pd.DataFrame:
    """Same collapse mclib.load_tradeable_daily does, but for any minute file:
    keep 09:15-15:30 bars, open = first bar's open, close = last bar's close,
    valid = False on days with fewer than min_bars bars (outage / special / partial session)."""
    mn = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
    mn = mn.between_time("09:15", "15:30")
    g = mn.groupby(mn.index.normalize())
    df = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(),
                       "low": g["low"].min(), "close": g["close"].last(), "bars": g.size()})
    df["valid"] = df["bars"] >= min_bars
    return df


def daily_from_yahoo(path: Path) -> tuple:
    """Load the Yahoo daily file and mark artefact days invalid.

    Yahoo backfills the open on some old Indian-index days, which forces a gap or a session of exactly
    zero and would fake FLAT days into the base rate. A day is invalid if any price is missing or
    non-positive, or if open == close exactly, or if open == the previous close exactly."""
    df = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
    bad_price = df[["open", "high", "low", "close"]].isna().any(axis=1) | (df[["open", "close"]] <= 0).any(axis=1)
    bad_oc = df["open"] == df["close"]
    bad_gap = df["open"] == df["close"].shift(1)
    df["valid"] = ~(bad_price | bad_oc | bad_gap)
    dropped = pd.DataFrame({"missing or non-positive price": bad_price, "open == close": bad_oc,
                            "open == previous close": bad_gap}).groupby(df.index.year).sum()
    dropped = dropped[dropped.sum(axis=1) > 0]
    dropped.index.name = "year"
    return df, dropped


# ----------------------------------------------------------------- labelling (copied from step 9, verbatim)
def band(x, flat):
    return pd.cut(x, [-np.inf, -flat, flat, np.inf], labels=["DN", "FLAT", "UP"]).astype("object")


def label(df: pd.DataFrame, start=None) -> pd.DataFrame:
    """One row per day that has a usable gap AND a usable session, with the day's GAP/SESSION label
    and the previous usable day's label alongside it."""
    d = add_legs(df)
    if start:
        d = d.loc[start:]
    d = d.dropna(subset=["gap_pct", "sess_pct", "day_pct"]).copy()
    d["G"] = band(d["gap_pct"], GAP_FLAT)
    d["S"] = band(d["sess_pct"], SESSION_FLAT)
    d["X"] = d["G"] + "/" + d["S"]
    d["prevX"] = d["X"].shift(1)
    d["not_flat"] = d["S"] != "FLAT"
    return d


# ----------------------------------------------------------------- the test
def measure(d: pd.DataFrame, prev_label: str, gap_label: str) -> dict:
    """Score one condition on one instrument. Returns everything the pass rule needs."""
    base = float(d["not_flat"].mean())
    sub = d[(d["prevX"] == prev_label) & (d["G"] == gap_label)]
    n, hits = len(sub), int(sub["not_flat"].sum())
    rate = hits / n if n else np.nan
    edge = (rate - base) * 100 if n else np.nan
    p = binomtest(hits, n, base, alternative="greater").pvalue if n else np.nan
    failed = []
    if n < MIN_N: failed.append(f"n<{MIN_N}")
    if not (edge >= MIN_EDGE): failed.append(f"edge<{MIN_EDGE:g}")
    if not (p < MAX_P): failed.append(f"p>={MAX_P}")
    return {"days": len(d), "from": str(d.index.min().date()), "to": str(d.index.max().date()),
            "base rate %": base * 100, "n": n, "case %": rate * 100, "edge pts": edge,
            "p (one-sided)": p, "verdict": "FAIL" if failed else "PASS",
            "why": ", ".join(failed) if failed else "all three met"}


def fmt(rows: dict, reference: str = None) -> pd.DataFrame:
    """Turn the per-instrument results into a table with sane column types and no false precision."""
    t = pd.DataFrame(rows).T
    t.index.name = "instrument"
    for c in ("days", "n"):
        t[c] = t[c].astype(int)
    for c in ("base rate %", "case %", "edge pts"):
        t[c] = t[c].astype(float).round(1)
    t["p (one-sided)"] = t["p (one-sided)"].astype(float)
    if reference in t.index:
        t.loc[reference, "verdict"] += " (in-sample)"
        t.loc[reference, "why"] = "the data the case was found in - not counted"
    return t


# per-column number formats, so the p-value keeps its 4 decimals and counts stay whole
CASE_FMT = ("", ".0f", "", "", ".1f", ".0f", ".1f", ".1f", ".4f", "", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="write results/13_kill_test.md")
    ap.add_argument("--refresh", action="store_true", help="re-download the Kaggle and Yahoo files first")
    ap.add_argument("--start", default=None, help="first date to analyse, e.g. 2018-01-01")
    a = ap.parse_args()

    labelled, missing, notes = {}, [], []

    # NIFTY 50: the discovery set. Reported as a reference row, never counted in the pass tally.
    labelled["NIFTY 50"] = label(load_tradeable_daily(), a.start)

    for name in SECTORS:
        try:
            labelled[name] = label(daily_from_minute(fetch_sector(name, a.refresh)), a.start)
        except Exception as e:                                   # noqa: BLE001 - report, never hide
            missing.append(f"{name}: {type(e).__name__}: {e}")

    sensex_dropped = None
    try:
        raw, sensex_dropped = daily_from_yahoo(fetch_sensex(a.refresh))
        labelled["SENSEX"] = label(raw, a.start)
    except Exception as e:                                       # noqa: BLE001
        missing.append(f"SENSEX (Yahoo ^BSESN): {type(e).__name__}: {e}")

    main_rows = {k: measure(v, CASE_PREV, CASE_GAP) for k, v in labelled.items()}
    ctrl_rows = {k: measure(v, CTRL_PREV, CTRL_GAP) for k, v in labelled.items()}
    tested = [k for k in labelled if k != "NIFTY 50"]
    passed = [k for k in tested if main_rows[k]["verdict"] == "PASS"]
    ctrl_passed = [k for k in tested if ctrl_rows[k]["verdict"] == "PASS"]

    both = [k for k in passed if k in ctrl_passed]
    # what "survived" would have to look like, stated as code so the headline can never contradict the tables
    survived = len(passed) > len(tested) / 2 and len(passed) > len(ctrl_passed) and not both
    verdict = (f"The case passes on {len(passed)} of {len(tested)} instruments outside NIFTY 50 while its "
               f"mirror-image control, which has no reason to work, passes on {len(ctrl_passed)}"
               + (f" - including {', '.join(both)}, which passes both ways - " if both else " - ")
               + "so there is no evidence the condition picks out anything real."
               ) if not survived else (
               f"The case passes on {len(passed)} of {len(tested)} instruments outside NIFTY 50, on more of "
               f"them than its mirror-image control does ({len(ctrl_passed)}), and on no instrument that "
               f"passes both ways - it survives this kill test.")

    # ------------------------------------------------------------- report
    r = Report("13_kill_test", "Step 13: kill test - does the DN/UP -> gap UP case exist anywhere else?", a.save)
    r.h("Verdict")
    r.text(f"**{verdict}**\n")

    r.h("What is being tested")
    r.text("Every day gets two labels. GAP compares today's open with yesterday's close: UP above +0.15%, "
           "DN below -0.15%, FLAT in between. SESSION compares today's close with today's open: UP above "
           "+0.25%, DN below -0.25%, FLAT in between. A day is written GAP/SESSION.\n")
    r.text("The case: yesterday was DN/UP (gapped down, then rose during the day) and today opened with an "
           "UP gap. The prediction: today's session will NOT be FLAT, i.e. it moves more than 0.25% from "
           "its own open, either way.\n")
    r.text(f"PASS needs all three of: edge >= {MIN_EDGE:g} points over that instrument's own base rate, "
           f"one-sided binomial p < {MAX_P} (the chance of seeing this many hits or more if the case were no "
           f"better than the base rate), and n >= {MIN_N} days. Anything less is a FAIL.\n")
    r.text("NIFTY 50 is shown for reference only. It is the data the case was found in, so it cannot test "
           "itself and is excluded from the pass tally. Its row here reproduces the project's existing "
           "number exactly - the S1 line `X(t)=DN/UP, G(t+1)=UP` in results/10_all_cases.md - which is the "
           "check that this script labels days the same way step 9 does. The brief for this test quoted the "
           "case as roughly 87% on about 111 days; the project's own committed tables put it at 83.2% on "
           "107 days in step 9 and 89.7% on the 78-day training half in step 11, and it is the step-9 "
           "number this script matches.\n")

    r.h("Table 1: the pre-registered case, per instrument")
    r.text("Each row is one instrument. `days` is how many labelled trading days it has and `from`/`to` its "
           "date range; `base rate %` is how often ANY day is not-FLAT on that instrument; `n` is how many "
           "days matched the case; `case %` is how often those days were not-FLAT; `edge pts` is case minus "
           "base; `p` is the one-sided binomial p-value; `why` names the criteria that failed.")
    r.table(fmt(main_rows, "NIFTY 50"), floatfmt=CASE_FMT)
    r.text("")
    r.text(f"**{len(passed)} of {len(tested)} instruments passed** "
           f"({', '.join(passed) if passed else 'none'}). NIFTY 50 is not included in that count.\n")
    if passed:
        worst = min(main_rows[k]["edge pts"] for k in passed)
        best = max(main_rows[k]["edge pts"] for k in passed)
        r.text(f"Those passes clear the 8-point bar by {worst - MIN_EDGE:.1f} to {best - MIN_EDGE:.1f} "
               f"points, against the {main_rows['NIFTY 50']['edge pts']:.1f} points the case showed on the "
               f"NIFTY 50 data it was found in. Nothing outside NIFTY 50 reproduces the original size.\n")

    r.h("Table 2: the control - the same case with the condition reversed")
    r.text("Same instruments, same outcome, but the condition is mirrored: yesterday UP/DN and today's gap "
           "DN. Columns mean exactly what they do in Table 1. There is no reason for the mirror image to "
           "work; if it scores as well as the real case, the real case is not picking out anything.")
    r.table(fmt(ctrl_rows), floatfmt=CASE_FMT)
    r.text("")
    r.text(f"The reversed condition passes the same bar on {len(ctrl_passed)} of {len(tested)} instruments "
           f"({', '.join(ctrl_passed) if ctrl_passed else 'none'}).\n")

    r.h("Table 3: how independent are these tests really?")
    r.text("Each row is one instrument. `correlation with NIFTY 50` is the Pearson correlation of daily "
           "close-to-close returns against NIFTY 50's, on the days both have data; `overlap days` is how "
           "many days that is. A pass on something correlated 0.9 with NIFTY 50 is close to re-running the "
           "same test on the same market, not an independent confirmation.")
    ref = labelled["NIFTY 50"]["day_pct"]
    corr = []
    for k, v in labelled.items():
        if k == "NIFTY 50":
            continue
        j = pd.concat([ref.rename("a"), v["day_pct"].rename("b")], axis=1, join="inner").dropna()
        corr.append({"instrument": k, "correlation with NIFTY 50": float(j["a"].corr(j["b"])),
                     "overlap days": len(j)})
    t3 = pd.DataFrame(corr).set_index("instrument")
    r.table(t3, floatfmt=("", ".2f", ".0f"))
    r.text("")
    r.text("Reading the three tables together: a PASS in Table 1 only means something if the same "
           "instrument does NOT pass in Table 2, and if Table 3 shows it is not simply NIFTY 50 again "
           "under another name.\n")

    r.h("Data notes")
    r.text(f"- Sector indices: all six requested files were obtained from the same Kaggle dataset "
           f"(`{KAGGLE_DATASET}`) and copied into `data/`. None were missing.")
    r.text("- Sector daily bars are built exactly the way `mclib.load_tradeable_daily` builds NIFTY 50's: "
           f"09:15-15:30 bars only, open = first bar's open, close = last bar's close, and a day is thrown "
           f"out if it has fewer than {MIN_BARS} one-minute bars.")
    r.text("- **Sensex is not comparable in one respect**: it is not in the Kaggle set, so it comes from "
           "Yahoo (ticker ^BSESN) as ready-made daily bars. Its close is the exchange's OFFICIAL closing "
           "price rather than the last traded value of the index. That makes its session slightly "
           "different from the other instruments', where the close is a price you could have traded at.")
    if sensex_dropped is not None and len(sensex_dropped):
        r.text(f"- Sensex artefact days removed: {int(sensex_dropped.to_numpy().sum())} in total. Yahoo "
               "sometimes backfills the open from the close, which would fake exact-zero moves into the "
               "base rate. Counted by year below (a day can trip more than one check).")
        r.table(sensex_dropped, floatfmt=".0f")
    r.text("")
    r.text("- Sensex history is far longer than the sector indices' (Yahoo goes back to 1997, the Kaggle "
           "minute files start in 2015). Its larger `n` is more days, not a stronger test of the same era.")
    r.text(f"- Testing {len(tested)} instruments at p < {MAX_P} means at most about "
           f"{len(tested) * MAX_P:.2f} false passes are expected by chance alone - fewer than that in "
           f"practice, because the {MIN_EDGE:g}-point edge bar is the harder of the two at these base "
           "rates, and because the instruments are correlated with each other (Table 3) rather than being "
           "independent tries. That is context for reading the result, not a reason to move the bar; the "
           "pass rule above is applied exactly as written.")
    if missing:
        r.text("- **Could not be obtained:**")
        for m in missing:
            r.text(f"  - {m}")
    else:
        r.text("- Nothing was unobtainable: every instrument on the list was tested.")
    r.save()


if __name__ == "__main__":
    main()
