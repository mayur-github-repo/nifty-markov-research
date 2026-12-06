"""
67_giordano.py - rows 67 and 68 of research/roadmap.md (registered 2026-10-02 before any price was read).

Row 67: Giordano's RAAM (2018) and AAM (2019), unchanged, on the months after each was published, against their
benchmarks. Row 68: the RAAM engine on nine Indian ETFs against holding NIFTYBEES. Design and frozen choices:
research/giordano-aam-raam.md section 7. Brief: research/agent-briefs/rows67-68_giordano.md.

STAGES, run in this order (each prints; only --save writes results/67_giordano.md):
  --stage data       download yfinance daily data (30 US tickers, 10 .NS tickers) into data/etf/, fetch the Nifty 1D
                     Rate index into data/etf/, confirm section 8's facts. No return of any strategy is computed.
  --stage costs      print costs.etf_round_trip for a Rs 2 lakh trade of each kind.
  --stage calibrate  STEPS 1 AND 2 on the papers' own months ONLY: every price series is clipped at the paper's data end
                     (RAAM 2017-11-30, AAM 2019-02-28) at load time and the clip is asserted. Writes
                     results/67_giordano_calibration.json with a SHA-256 hash of the answers; refuses to overwrite it.
  --stage grade      refuses to run unless that file exists and its hash verifies; then computes the graded months.

IMPLEMENTATION DETAILS THE PAPERS AND SECTION 7 LEAVE OPEN, frozen here on 2026-10-02 BEFORE any price was downloaded:
  F1  Same-day conflict in the trend flag: if a day's high is above the upper band AND its low is below the lower band,
      the long signal wins (the paper states the long rule first; a nested If in Metastock would test it first).
  F2  Chart 8's spells: each listed month is the month in which T switched; the switch is placed on the 15th of that
      month (the chart is read "to about a month"; on the page image the switches fall early, mid and late in the
      named months). Agreement is counted over every VAW session from 2004-07-01 to 2017-11-30.
  F3  T on day t is the state set by the signals of day t-1 and earlier ("the following day the model will go Long").
      The ranking uses T on the month's last session.
  F4  Volatility: daily close-to-close log returns r; RiskMetrics variance s2_t = 0.943*s2_(t-1) + 0.057*r_t^2, seeded
      with the mean of the first 21 squared returns; yearly volatility = sqrt(252*s2_t); then a 10-session simple
      average of that yearly volatility.
  F5  Momentum M = adjusted close today / adjusted close 84 sessions earlier - 1, as a decimal.
  F6  Correlation C = mean Pearson correlation of the last 84 daily log returns with each other ranked ETF of the list.
  F7  Factor ranks: rank 1 = best (highest M, lowest V, lowest C); exact ties share the average rank.
      Total-rank ties: the ETF listed earlier in the paper's table wins.
  F8  Warm-up: an ETF can be ranked at a month-end once it has at least 106 sessions (the 105-session band ending the
      session before). An arm's first decision is the first month-end at which every one of its ETFs can be ranked.
  F9  Step 2 tie rule: among weight sets within 0.01 of the best correlation, the one with the smallest Euclidean
      distance to equal weights; then the higher correlation; then the earlier set in lexicographic order.
  F10 Monthly return = sum of w_i * (close at this month's last session / close at last month's last session - 1),
      weights set at last month's close (they drift inside the month). Turnover each month = sum over ETFs of
      max(0, new weight - drifted weight). Each arm and each benchmark runs continuously from its own first month,
      starting from cash, so the first month pays a 100% turnover; graded windows are slices of these runs.
  F11 One-session delay (row 67, reported only): the new weights take effect at the close of the month's first session;
      that session is earned with last month's drifted weights.
  F12 Row 68: every ETF aligned on NIFTYBEES's sessions, the last price carried over a day without a trade; a cash slot
      (LIQUIDBEES) earns the Nifty 1D Rate index (or 6.5% a year if it cannot be fetched) and is costed as kind "liquid".
  F13 Luck-wobble: paired moving-block bootstrap of the monthly series, 12-month blocks, 5,000 draws, numpy
      default_rng(7); the wobble is the standard deviation of the bootstrapped Sharpe differences.
  F14 Rupees (row 68): The test capital deployed each month, profits not reinvested (mclib.worst_run_rs convention);
      risk-managed = the share of capital whose worst run on record (TRAIN + TEST) stays within 20% of capital, the
      rest earning the cash series.

DATA FIXES made after the stage-data checks (data quality, not strategy choices; none changes a rule):
  D1  eod2 had NOT adjusted seven ETF unit splits (1:10 on 2019-12-19 for NIFTYBEES, BANKBEES, PSUBNKBEES, HNGSNGBEES;
      1:100 for GOLDBEES the same day; 1:10 for MON100 on 2021-06-17 and JUNIORBEES on 2004-02-11). load_india()
      divides every earlier price by the split; eod2_splits() finds them and confirms each against yfinance's .NS closes.
  D2  No dividend add-back: none of the nine ranked ETFs paid one after March 2012 (Trendlyne's dividend pages, read
      2026-10-02; yfinance's .NS records agree from 2009, LTGILTBEES's from 2018, and its price keeps its coupons).
  D3  Cash for row 68 = the Nifty 1D Rate index from niftyindices.com (data/etf/nifty_1d_rate_index.csv), from 2015.
RESULT FILES: results/67_giordano_calibration.json (frozen 2026-10-02, before any graded month), results/67_giordano.md.
"""
import argparse
import hashlib
import json
import math
import textwrap
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import costs
from mclib import CAPITAL, DD_LIMIT, Report, worst_run_rs

ROOT = Path(__file__).resolve().parent
ETF = ROOT / "data" / "etf"
US_DIR, NS_DIR = ETF / "us", ETF / "ns"
CASH_FILE = ETF / "nifty_1d_rate_index.csv"
EOD2 = ROOT / "data" / "eod2_data" / "daily"
RESULTS_DIR = ROOT / "results"
CAL_JSON = RESULTS_DIR / "67_giordano_calibration.json"
NAME = "67_giordano"

# ----------------------------------------------------------------------------- the universes, in the papers' order
RAAM = ["VV", "IJH", "IJR", "EFA", "EEM", "RWR", "DBC", "VAW", "AGG", "TIP", "IGOV"]   # 2018 Table 1 / JOTA Table 2
RAAM_CASH = "SHY"
SECTORS = ["XLY", "XLV", "XLU", "XLP", "XLK", "XLI", "XLF", "XLE", "XLB", "VOX", "RWR"]  # NAAIM Table 2, as registered
CRISIS = ["FXY", "FXF", "GLD", "IEF", "SH", "TLT", "SHY"]                               # NAAIM Table 5, as registered
SPY, BIL = "SPY", "BIL"
US_28 = sorted(set(RAAM + [RAAM_CASH] + SECTORS + CRISIS))
US_ALL = US_28 + [SPY, BIL]
INDIA = ["NIFTYBEES", "JUNIORBEES", "BANKBEES", "PSUBNKBEES", "INFRABEES", "MON100", "HNGSNGBEES", "GOLDBEES",
         "LTGILTBEES"]
IN_CASH = "LIQUIDBEES"

# ----------------------------------------------------------------------------- dates fixed by the registration
RAAM_PAPER_END = "2017-11-30"      # Table 4's last month is November 2017
AAM_PAPER_END = "2019-02-28"       # Table 9's last month is February 2019
RAAM_GAP = ("2017-12", "2018-05")  # after the data end, before publication (end of May 2018): reported, not graded
AAM_GAP = ("2019-03", "2019-05")   # publication 22 May 2019
RAAM_GRADED = ("2018-06", "2026-09")
AAM_GRADED = ("2019-06", "2026-09")
US_LAST = "2026-09-30"             # the last complete month for row 67
IN_TRAIN_END = "2018-12"
IN_TEST = ("2019-01", "2026-08")
IN_LAST = "2026-08-31"             # the eod2 files end 2026-09-25, so August 2026 is the last complete month
STEP1_WINDOW = ("2004-07-01", "2017-11-30")
CASH_FALLBACK = 0.065              # a year, the project's cash rate (row 35), if the Nifty 1D Rate index is unavailable

# ----------------------------------------------------------------------------- the registered rows, copied verbatim
ROADMAP_HEADER = "| # | idea | exact rule | data file | split | cost | pass criterion | result | status |"
ROADMAP_SEP = "|---|---|---|---|---|---|---|---|---|"
ROW67 = r"""| 67 | Giordano RAAM and AAM, unchanged, after publication (the decisive test) (registered 2026-10-02 from research/giordano-aam-raam.md, section 7, before any price was read; cost amended at registration under the owner's never-inflate-costs rule) | Two arms. RAAM: rank VV, IJH, IJR, EFA, EEM, RWR, DBC, VAW, AGG, TIP, IGOV monthly by TOTAL RANK = (wM Rank(M) + wV Rank(V) + wC Rank(C) - T) + M/11; hold the 5 lowest at 20% each, each slot to SHY if its M <= 0. AAM: same score with wT, on XLY, XLV, XLU, XLP, XLK, XLI, XLF, XLE, XLB, VOX, RWR: best 5 at 20% each if M > 0; the weight left over is split equally over the best 3 of FXY, FXF, GLD, IEF, SH, TLT, SHY ranked the same way (M/7), each of those to SHY if its M <= 0. Factors, band and weights as frozen above (steps 1-2). Decide at the last session's close, hold the following month | yfinance daily OHLC, split- and dividend-adjusted, for the 28 tickers (12 RAAM, 18 AAM, RWR and SHY in both), plus SPY (benchmark) and BIL (SPDR 1-3 Month T-Bill ETF, the cash rate for every Sharpe ratio) (free; downloaded in phase 2) | calibration on the paper's own months (steps 1-2), never graded; GRADED: RAAM June 2018 to the last complete month (100 months to Sep 2026); AAM June 2019 to the last complete month (88 months to Sep 2026); the months between the paper's data end and publication reported, not graded | 0.05% of the value moved on each monthly change (one-way turnover: the sum of the weight increases times 0.05%), a STATED ASSUMPTION for liquid US ETFs at a zero-commission broker (half the bid-ask plus slippage; no US spread is measured in this project), the benchmark charged the same on its own changes; the break-even cost reported. costs.py's 0.2222% is an Indian share-delivery figure with stock STT and does not apply to US ETFs | For each arm, its Sharpe ratio after cost minus its paper's benchmark's over the same months must be above zero by more than 2.24 luck-wobbles (12-month block bootstrap of the difference, 5,000 draws, seed 7; the Jobson-Korkie-Memmel formula test reported beside it as a cross-check, not graded). Every graded Sharpe is the yearly average return in excess of BIL, divided by yearly volatility: with cash at zero, the lower-volatility side would gain about 0.1 to 0.2 of Sharpe for nothing. Benchmark: RAAM against its own passive base, the 12 ETFs at 8.33% each, reset monthly (the paper's "Core 7Twelve"); AAM against SPY, the benchmark of its main charts (its other one, the Salient index, is not in the free data this test uses). 2.24 is the project's 2.0 raised for two arms. PASS if either arm clears it. Reported, not graded: each arm against the other benchmark; yearly growth; deepest fall; 2020 and 2022; the one-session-delay version; and whether the printed Sharpe (1.94, 2.53) lies inside the 95% range of the new one, computed the paper's way, before cost and with no interest subtracted, because the paper charged nothing | not run | PROPOSED |"""
ROW68 = r"""| 68 | Giordano's ranking engine on Indian ETFs (registered 2026-10-02 from research/giordano-aam-raam.md, section 7, before any price was read; cost amended at registration under the owner's never-inflate-costs rule) | RAAM's rule exactly as frozen for row (a), weights from row (a)'s step 2, on 9 ranked ETFs: NIFTYBEES, JUNIORBEES, BANKBEES, PSUBNKBEES, INFRABEES, MON100, HNGSNGBEES, GOLDBEES, LTGILTBEES (ranks 1 to 9, tie-break M/9); hold the 5 lowest totals at 20% each, each to LIQUIDBEES if its M <= 0; decide at the last session's close (in practice at 15:15 on the last trading day), hold the following month | data/eod2_data/daily/*.csv for the 10 ETFs, aligned on NIFTYBEES's trading days; cash return = the Nifty 1D Rate index that LIQUIDBEES tracks (free, fetched in phase 2), else a flat 6.5% a year, the project's cash rate from row 35 | TRAIN: the first month the warm-up allows after LTGILTBEES's July 2016 start (about Jan 2017) to Dec 2018, about 24 months, code checks only, reported, no gate, nothing tuned; TEST: Jan 2019 to the last complete month in the files (92 months to Aug 2026), the verdict | Indian ETF delivery cost at the discount broker from a new costs.etf_round_trip(notional, kind) that phase 2 adds to costs.py (a new function only, no existing one changed), each rate sourced: no STT on gold, gilt or liquid ETFs and 0.001% on the SALE of equity ETF units; stamp duty 0.015% on purchases; exchange, SEBI and GST at costs.py's equity rates; depository charges from the discount broker's charge page; charged on one-way turnover each month; the break-even cost reported. costs.py's 0.2222% share-delivery figure (0.1% STT both sides) overstates ETF costs and is not used | TEST: Sharpe ratio after cost minus that of NIFTYBEES held throughout is above zero by more than 2 luck-wobbles (12-month block bootstrap, 5,000 draws, seed 7; the Jobson-Korkie-Memmel formula test reported beside it, not graded). Each Sharpe is the yearly average return in excess of the row's cash series (the Nifty 1D Rate index, or the 6.5% fallback), divided by yearly volatility. Reported: the same on TRAIN; against an equal-weight hold of the 9 ETFs; yearly growth; worst run in rupees on the test capital all-in and at the risk-managed size (worst fall at most 20% of capital); months in cash; cost paid | not run | PROPOSED |"""

# ----------------------------------------------------------------------------- the papers' own monthly returns, in %
# RAAM: JOTA 2020 Table 4, page 122 (identical in the 2018 award version, pages 16-17), from the PDF text layer.
# AAM: NAAIM 2019 Table 9, page 14, transcribed from the page image. Phase 1 (2026-10-02) transcribed both; each year
# compounds to the printed annual figure within 0.02% (checked again by paper_series() every run).
# Each entry: year -> (first month, [monthly % ...], printed annual %).
PAPER_RAAM = {
    2004: (7, [-0.87, 0.90, 2.76, 0.66, 0.41, 2.20], 6.16),
    2005: (1, [0.99, 5.09, -0.24, -1.47, 0.10, 2.94, 0.57, -0.84, 3.76, -1.38, 4.79, 2.88], 18.27),
    2006: (1, [6.39, -0.03, 3.88, 3.51, -1.70, 1.78, 2.22, 0.44, 0.80, 2.39, 3.32, 0.88], 26.38),
    2007: (1, [3.25, -0.80, 2.29, 2.87, 5.61, -0.15, -0.03, 0.88, 4.68, 5.01, 2.14, 0.29], 29.07),
    2008: (1, [0.62, 3.09, 0.05, 0.48, 2.08, -0.60, -2.15, -0.93, -2.91, 1.10, 1.11, 0.56], 2.36),
    2009: (1, [-0.75, -0.33, 4.97, 3.11, 3.98, 1.38, 12.57, 6.76, 9.78, -3.37, 5.33, 1.94], 54.52),
    2010: (1, [-3.86, 2.26, 4.21, 3.80, -5.50, -1.79, 2.18, 0.58, 1.16, 2.20, -0.07, 5.88], 10.97),
    2011: (1, [1.60, 3.91, 1.60, 2.29, -0.96, -2.40, 1.60, -0.33, -0.78, 0.46, 0.07, 0.34], 7.48),
    2012: (1, [2.91, 0.07, 0.60, -0.38, -6.34, 1.71, 1.09, -0.10, 0.01, 1.02, 2.32, 3.00], 5.73),
    2013: (1, [3.92, 1.70, 2.85, 1.86, -0.73, -1.61, 3.81, -1.96, 2.43, 3.18, 3.61, 3.37], 24.58),
    2014: (1, [-0.03, 4.23, 0.57, 0.78, 1.88, 2.01, -1.85, 2.28, -3.10, 0.30, 1.15, 0.23], 8.58),
    2015: (1, [0.54, 1.19, 0.84, -1.38, 1.84, 0.69, -2.66, -1.25, 0.30, -0.16, -0.81, 0.32], -0.63),
    2016: (1, [-2.72, 0.09, 1.36, -0.15, -0.46, 2.74, 1.92, -0.79, 0.44, -2.16, 2.15, 2.41], 4.75),
    2017: (1, [1.45, 2.16, 0.84, 2.82, 3.00, 2.95, 3.35, 2.31, 1.23, 2.38, 2.85], 28.42),
}
PAPER_AAM = {
    2003: (8, [1.61, -0.31, 2.29, 1.82, 7.12], 13.01),
    2004: (1, [3.33, 2.65, 1.87, -3.49, 1.35, 2.20, 0.21, 0.34, 2.40, 3.82, 3.89, 0.55], 20.63),
    2005: (1, [-1.78, 5.81, 0.33, 0.18, 0.53, 3.49, 3.56, 1.13, 0.95, -1.52, 4.35, -0.48], 17.53),
    2006: (1, [1.35, 1.60, 1.49, 0.66, -1.43, 0.75, -0.05, 1.71, 1.65, 3.99, 2.37, 1.42], 16.55),
    2007: (1, [1.63, 0.65, 1.30, 4.24, 3.96, -2.48, -0.65, 0.50, 3.30, 1.62, -0.13, 1.73], 16.61),
    2008: (1, [-2.50, 3.43, 4.61, 1.50, 0.84, -0.29, -2.09, 0.74, -1.07, 1.33, 5.45, 1.99], 14.49),
    2009: (1, [6.26, -0.62, 2.97, 2.60, 1.19, 0.79, 6.51, 4.13, 5.05, -0.58, 7.18, 3.58], 46.31),
    2010: (1, [-2.48, 2.15, 3.19, 1.99, -3.04, -2.72, 2.69, 1.98, 5.85, 3.15, 0.87, 3.85], 18.42),
    2011: (1, [3.14, 3.59, 0.77, 4.84, 1.84, 0.80, 0.06, 0.18, -1.54, 2.71, 2.55, 1.85], 22.71),
    2012: (1, [2.39, 2.79, 3.36, 1.87, -1.21, 3.80, 2.63, 0.23, 1.95, -1.12, 0.37, 0.74], 19.15),
    2013: (1, [3.97, 1.63, 4.07, 7.26, 0.77, 1.01, 4.68, -2.13, 3.11, 5.04, 2.49, 2.87], 40.45),
    2014: (1, [-0.22, 3.05, 0.22, 1.47, 1.84, 4.17, -0.32, 1.27, -1.71, 2.45, 2.25, 3.68], 19.53),
    2015: (1, [2.79, 1.42, 1.43, -1.20, 0.47, -0.52, -0.02, -3.65, 0.81, -2.62, -0.48, -0.65], -2.36),
    2016: (1, [-0.32, 2.65, 2.10, 0.76, 0.74, 2.41, 4.09, -1.60, -0.62, -1.79, 6.26, 0.85], 16.34),
    2017: (1, [2.09, 1.25, 0.93, 2.58, 3.19, 0.82, 1.05, 0.88, 1.02, 0.53, 2.69, -0.96], 17.24),
    2018: (1, [5.84, -0.53, -1.32, -0.16, 0.71, 0.75, 1.07, 2.32, 1.42, -5.07, 3.90, -3.22], 5.37),
    2019: (1, [1.36, 1.27], 2.65),
}
PRINTED_SHARPE = {"RAAM": 1.94, "AAM": 2.53}


def paper_series(table) -> pd.Series:
    """The paper's monthly returns as decimals, indexed by month (Period M). Asserts the annual checksum."""
    out = {}
    for y, (m0, rs, ann) in sorted(table.items()):
        comp = (np.prod([1 + r / 100 for r in rs]) - 1) * 100
        assert abs(comp - ann) < 0.06, f"paper table {y}: compounds to {comp:.2f}, printed {ann:.2f}"
        for i, r in enumerate(rs):
            out[pd.Period(f"{y}-{m0 + i:02d}", "M")] = r / 100
    return pd.Series(out).sort_index()


# ----------------------------------------------------------------------------- downloads (stage data)
def _yf_save(symbol: str, path: Path, refresh=False) -> str:
    import yfinance as yf
    if path.exists() and not refresh:
        return "cached"
    h = yf.Ticker(symbol).history(period="max", auto_adjust=False, actions=True)
    if h.empty:
        return "EMPTY"
    h.index = pd.DatetimeIndex(h.index.tz_localize(None).normalize(), name="Date")
    cols = ["Open", "High", "Low", "Close", "Adj Close", "Volume", "Dividends", "Stock Splits"]
    h[[c for c in cols if c in h.columns]].to_csv(path)
    time.sleep(0.4)
    return f"{len(h)} rows"


def download_all(refresh=False):
    US_DIR.mkdir(parents=True, exist_ok=True)
    NS_DIR.mkdir(parents=True, exist_ok=True)
    for t in US_ALL:
        print(f"  yfinance {t:5s} {_yf_save(t, US_DIR / f'{t}.csv', refresh)}")
    for s in INDIA + [IN_CASH]:
        print(f"  yfinance {s}.NS {_yf_save(s + '.NS', NS_DIR / f'{s}.csv', refresh)}")
    print(f"  Nifty 1D Rate index: {fetch_cash_index(refresh)}")


def fetch_cash_index(refresh=False) -> str:
    """The Nifty 1D Rate index (what LIQUIDBEES tracks), one calendar year per request, from niftyindices.com's own
    historical-data endpoint (the one its page calls: /BackPage/getHistoricaldatatabletoString)."""
    if CASH_FILE.exists() and not refresh:
        return "cached"
    from curl_cffi import requests as cr
    s = cr.Session(impersonate="chrome")
    s.get("https://www.niftyindices.com/reports/historical-data", timeout=30)
    name, rows = "NIFTY 1D RATE INDEX", []
    hdr = {"Content-Type": "application/json; charset=utf-8", "X-Requested-With": "XMLHttpRequest",
           "Referer": "https://www.niftyindices.com/reports/historical-data", "Origin": "https://www.niftyindices.com"}
    for y in range(2015, 2027):
        cinfo = "{'name':'%s','startDate':'01-Jan-%d','endDate':'31-Dec-%d','indexName':'%s'}" % (name, y, y, name)
        for attempt in range(3):
            try:
                r = s.post("https://www.niftyindices.com/BackPage/getHistoricaldatatabletoString",
                           data=json.dumps({"cinfo": cinfo}), headers=hdr, timeout=40)
                part = json.loads(r.text)
                break
            except Exception as e:                       # noqa: BLE001 - retried, then reported
                part = []
                time.sleep(2)
        rows += [(pd.to_datetime(p["HistoricalDate"], format="%d %b %Y"), float(p["CLOSE"])) for p in part]
        time.sleep(0.5)
    if not rows:
        return "FAILED: the 6.5% fallback will be used"
    d = pd.DataFrame(rows, columns=["Date", "Close"]).drop_duplicates("Date").sort_values("Date")
    d.to_csv(CASH_FILE, index=False)
    return f"{len(d)} rows, {d.Date.min().date()} to {d.Date.max().date()}"


# ----------------------------------------------------------------------------- loaders
def load_us(t: str, end: str = None) -> pd.DataFrame:
    """Split- and dividend-adjusted daily OHLC (every price scaled by Adj Close / Close). `end` clips AT LOAD TIME,
    so a caller given an end date never holds a later row."""
    d = pd.read_csv(US_DIR / f"{t}.csv", parse_dates=["Date"], index_col="Date").sort_index()
    if end is not None:
        d = d.loc[:pd.Timestamp(end)]
        assert d.index.max() <= pd.Timestamp(end), f"{t}: row after {end}"
    f = d["Adj Close"] / d["Close"]
    return pd.DataFrame({"open": d["Open"] * f, "high": d["High"] * f, "low": d["Low"] * f, "close": d["Adj Close"],
                         "div": d["Dividends"], "split": d["Stock Splits"]})


def load_eod2(sym: str, end: str = None) -> pd.DataFrame:
    d = pd.read_csv(EOD2 / f"{sym.lower()}.csv", parse_dates=["Date"], index_col="Date").sort_index()
    d = d[~d.index.duplicated(keep="last")]
    if end is not None:
        d = d.loc[:pd.Timestamp(end)]
        assert d.index.max() <= pd.Timestamp(end)
    return d.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]]


def load_ns(sym: str) -> pd.DataFrame:
    return pd.read_csv(NS_DIR / f"{sym}.csv", parse_dates=["Date"], index_col="Date").sort_index()



IN_KIND = {"NIFTYBEES": "equity", "JUNIORBEES": "equity", "BANKBEES": "equity", "PSUBNKBEES": "equity",
           "INFRABEES": "equity", "MON100": "international", "HNGSNGBEES": "international", "GOLDBEES": "gold",
           "LTGILTBEES": "gilt", IN_CASH: "liquid"}


def eod2_splits(sym: str) -> list:
    """Unit splits the eod2 file did NOT adjust: a session whose close is 1/10 or 1/100 of the one before, within 25%
    (HNGSNGBEES's 2019-12-19 split day also moved +13.7%, an illiquid print). Where yfinance's split-adjusted .NS closes
    overlap, the split must be confirmed by them: eod2 / yfinance about k in the 20 sessions before, about 1 after.
    The design said eod2 is split-adjusted; for these ETF unit splits it is not."""
    d = load_eod2(sym)
    r = d["close"] / d["close"].shift(1)
    ns = load_ns(sym)["Close"] if (NS_DIR / f"{sym}.csv").exists() else None
    out = []
    for dt, v in r.items():
        for k in (10, 100):
            if abs(v * k - 1) < 0.25:
                if ns is not None and ns.index.min() < dt:
                    j = pd.concat([d["close"], ns], axis=1, keys=["e", "y"], sort=True).dropna()
                    before = float((j["e"] / j["y"]).loc[:dt - pd.Timedelta(days=1)].tail(20).median())
                    after = float((j["e"] / j["y"]).loc[dt + pd.Timedelta(days=7):].head(20).median())
                    if not (abs(before / k - 1) < 0.05 and abs(after - 1) < 0.05):
                        continue
                out.append((dt, k))
    return out


def load_india(sym: str, end: str = None) -> pd.DataFrame:
    """eod2 daily OHLC with the unadjusted unit splits divided out of every earlier price. No dividend add-back: none
    of the nine paid one after March 2012 (Trendlyne's dividend pages; yfinance's .NS records show none either)."""
    d = load_eod2(sym, end)[["open", "high", "low", "close"]].copy()
    for dt, k in eod2_splits(sym):
        d.loc[d.index < dt, ["open", "high", "low", "close"]] /= k
    return d


def india_panel(end: str):
    """The nine ETFs on NIFTYBEES's sessions (F12) plus the cash series as a price called LIQUIDBEES."""
    cal = load_eod2("NIFTYBEES", end).index
    panel = align({s: load_india(s, end) for s in INDIA}, cal)
    idx = load_cash_index(end)
    if idx is not None and idx.index.min() <= pd.Timestamp("2016-07-14"):   # covers every month row 68 can hold
        cash = idx.reindex(idx.index.union(cal)).ffill().reindex(cal)        # NaN before 2015, never used
        source = "the Nifty 1D Rate index (niftyindices.com)"
    else:
        days = (cal - cal[0]).days.to_numpy()
        cash = pd.Series((1 + CASH_FALLBACK) ** (days / 365.0), index=cal)
        source = "a flat 6.5% a year (fallback)"
    return panel, cal, cash, source


def load_cash_index(end: str = None):
    if not CASH_FILE.exists():
        return None
    d = pd.read_csv(CASH_FILE, parse_dates=["Date"], index_col="Date")["Close"].sort_index()
    return d.loc[:pd.Timestamp(end)] if end else d


# ----------------------------------------------------------------------------- the engine
LAM, M_DAYS, C_DAYS, ATR_N, UP_N, LO_N, READY = 0.943, 84, 84, 42, 63, 105, 106
CHART8_SPELLS = [(0, "2004-09"), (2, "2005-04"), (-2, "2005-11"), (2, "2006-06"), (-2, "2006-11"), (2, "2007-08"),
                 (-2, "2008-04"), (2, "2008-06"), (-2, "2009-05"), (2, "2010-02"), (-2, "2010-10"), (2, "2011-05"),
                 (-2, "2012-09"), (2, "2013-06"), (-2, "2013-09"), (2, "2014-10"), (-2, "2016-03"), (2, "2017-11")]


def align(frames: dict, calendar: pd.DatetimeIndex) -> dict:
    """Put each ticker's OHLC on one calendar. After a ticker's first row, a missing day carries the last close over
    (open = high = low = close = last close); before it, NaN."""
    out = {}
    for t, d in frames.items():
        d = d.reindex(calendar)
        first = d["close"].first_valid_index()
        c = d["close"].ffill()
        for col in ("open", "high", "low"):
            d[col] = d[col].fillna(c)
        d["close"] = c
        d.loc[d.index < first, ["open", "high", "low", "close"]] = np.nan
        d["age"] = d["close"].notna().cumsum()             # sessions since the first trade, counting today
        out[t] = d
    return out


def ewma_vol(lr: pd.Series) -> pd.Series:
    """F4: RiskMetrics variance (lambda 0.943) of daily log returns, seeded with the mean of the first 21 squared
    returns, as a yearly volatility, then a 10-session simple average."""
    x = lr.to_numpy(float)
    s2 = np.full(len(x), np.nan)
    idx = np.flatnonzero(~np.isnan(x))
    if len(idx) >= 21:
        k = idx[20]
        s2[k] = np.mean(x[idx[:21]] ** 2)
        for i in range(k + 1, len(x)):
            r = x[i] if not np.isnan(x[i]) else 0.0
            s2[i] = LAM * s2[i - 1] + (1 - LAM) * r * r
    vol = pd.Series(np.sqrt(252 * s2), index=lr.index)
    return vol.rolling(10).mean()


def wilder_atr(d: pd.DataFrame) -> pd.Series:
    prev = d["close"].shift(1)
    tr = pd.concat([d["high"] - d["low"], (d["high"] - prev).abs(), (d["low"] - prev).abs()], axis=1).max(axis=1)
    tr[prev.isna() & d["close"].notna()] = (d["high"] - d["low"])[prev.isna() & d["close"].notna()]
    x = tr.to_numpy(float)
    atr = np.full(len(x), np.nan)
    idx = np.flatnonzero(~np.isnan(x))
    if len(idx) >= ATR_N:
        k = idx[ATR_N - 1]
        atr[k] = np.mean(x[idx[:ATR_N]])
        for i in range(k + 1, len(x)):
            atr[i] = (atr[i - 1] * (ATR_N - 1) + x[i]) / ATR_N
    return pd.Series(atr, index=d.index)


def trend_flag(d: pd.DataFrame, band: str) -> pd.Series:
    """The ATR Trend/Breakout flag. Bands end the session before (section 7); F1 long wins a same-day conflict; F3 the
    flag on day t is the state left by day t-1. band = "printed" (highest low of 105 + ATR) or "mirror" (lowest low)."""
    atr = wilder_atr(d).shift(1)
    up = d["close"].rolling(UP_N).max().shift(1) + atr
    lo_ref = d["low"].rolling(LO_N).max() if band == "printed" else d["low"].rolling(LO_N).min()
    lo = lo_ref.shift(1) + atr
    hi_, lo_, up_, lb_ = (s.to_numpy(float) for s in (d["high"], d["low"], up, lo))
    state, out = 0, np.zeros(len(d))
    for i in range(len(d)):
        out[i] = state                                     # the value in force today (set by yesterday)
        if np.isnan(up_[i]) or np.isnan(lb_[i]) or np.isnan(hi_[i]):
            continue
        if hi_[i] > up_[i]:
            state = 2
        elif lo_[i] < lb_[i]:
            state = -2
    return pd.Series(out, index=d.index)


def daily_factors(panel: dict, band: str) -> dict:
    """Per ticker: close, log return, M, V and T, all daily on the panel's calendar."""
    f = {}
    for t, d in panel.items():
        lr = np.log(d["close"] / d["close"].shift(1))
        f[t] = pd.DataFrame({"close": d["close"], "lr": lr, "M": d["close"] / d["close"].shift(M_DAYS) - 1,
                             "V": ewma_vol(lr), "T": trend_flag(d, band), "age": d["age"]})
    return f


def month_ends(calendar: pd.DatetimeIndex) -> pd.DatetimeIndex:
    s = pd.Series(calendar, index=calendar)
    return pd.DatetimeIndex(s.groupby(calendar.to_period("M")).max().values)


def factors_on(f: dict, names: list, day) -> pd.DataFrame:
    """M, V, C, T of each ETF in `names` at the close of `day` (C over the 84 sessions ending that day)."""
    lr = pd.DataFrame({t: f[t]["lr"] for t in names}).loc[:day].tail(C_DAYS)
    cm = np.corrcoef(lr.to_numpy(float).T)
    n = len(names)
    c = (cm.sum(axis=1) - 1) / (n - 1)
    return pd.DataFrame({"M": [f[t]["M"].loc[day] for t in names], "V": [f[t]["V"].loc[day] for t in names],
                         "C": c, "T": [f[t]["T"].loc[day] for t in names]}, index=names)


def ready(f: dict, names: list, day) -> bool:
    return all(f[t]["age"].loc[day] >= READY for t in names)


def _rank(x: np.ndarray) -> np.ndarray:
    from scipy.stats import rankdata
    return rankdata(x, method="average")


def best(fx: pd.DataFrame, w: tuple, wT: float, k: int) -> list:
    """F7: the k ETFs with the LOWEST total rank (wM Rank(M) + wV Rank(V) + wC Rank(C) - wT T) + M/n; rank 1 = highest
    momentum, lowest volatility, lowest correlation; ties to the ETF listed earlier."""
    n = len(fx)
    tr = (w[0] * _rank(-fx["M"].to_numpy()) + w[1] * _rank(fx["V"].to_numpy()) + w[2] * _rank(fx["C"].to_numpy())
          - wT * fx["T"].to_numpy() + fx["M"].to_numpy() / n)
    order = np.lexsort((np.arange(n), tr))
    return [fx.index[i] for i in order[:k]]


def raam_weights(fx: pd.DataFrame, w: tuple, cash: str) -> dict:
    out = {}
    for t in best(fx, w, 1.0, 5):
        key = t if fx.loc[t, "M"] > 0 else cash
        out[key] = out.get(key, 0.0) + 0.2
    return out


def aam_weights(fs: pd.DataFrame, fc: pd.DataFrame, w: tuple, wT: float) -> dict:
    out, left = {}, 0.0
    for t in best(fs, w, wT, 5):
        if fs.loc[t, "M"] > 0:
            out[t] = out.get(t, 0.0) + 0.2
        else:
            left += 0.2
    if left > 1e-12:
        for t in best(fc, w, wT, 3):
            key = t if fc.loc[t, "M"] > 0 else "SHY"
            out[key] = out.get(key, 0.0) + left / 3
    return out


def simulate(weights: dict, close: pd.DataFrame, cost_of, delay: bool = False) -> pd.DataFrame:
    """weights: decision day -> {ticker: weight}, decided and (F10) traded at that day's close; with delay (F11) traded
    at the next session's close. close: daily closes of every ticker held (cash included). cost_of(increases) returns
    the cost as a share of the portfolio. Returns one row per month held."""
    days = sorted(weights)
    cal = close.index
    rows, drift = [], {}
    for a, b in zip(days[:-1], days[1:]):
        w = weights[a]
        if not delay:
            inc = {t: v - drift.get(t, 0.0) for t, v in w.items() if v - drift.get(t, 0.0) > 1e-12}
            cost = cost_of(inc)
            g = sum(v * (close.at[b, t] / close.at[a, t] - 1) for t, v in w.items())
            new_drift = {t: v * close.at[b, t] / close.at[a, t] / (1 + g) for t, v in w.items()}
            net = (1 - cost) * (1 + g) - 1
        else:
            a1 = cal[cal.get_loc(a) + 1]                    # the month's first session
            g0 = sum(v * (close.at[a1, t] / close.at[a, t] - 1) for t, v in drift.items()) if drift else 0.0
            d0 = {t: v * close.at[a1, t] / close.at[a, t] / (1 + g0) for t, v in drift.items()}
            inc = {t: v - d0.get(t, 0.0) for t, v in w.items() if v - d0.get(t, 0.0) > 1e-12}
            cost = cost_of(inc)
            g1 = sum(v * (close.at[b, t] / close.at[a1, t] - 1) for t, v in w.items())
            g = (1 + g0) * (1 + g1) - 1
            new_drift = {t: v * close.at[b, t] / close.at[a1, t] / (1 + g1) for t, v in w.items()}
            net = (1 + g0) * (1 - cost) * (1 + g1) - 1
        rows.append({"month": pd.Period(b, "M"), "decided": a, "gross": g, "cost": cost, "net": net,
                     "turnover": sum(inc.values()), "holdings": dict(w)})
        drift = new_drift
    return pd.DataFrame(rows).set_index("month")


def flat_cost(rate: float):
    return lambda inc: rate * sum(inc.values())


# ----------------------------------------------------------------------------- statistics
BLOCK, DRAWS, SEED = 12, 5000, 7


def sharpe(x) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(12))


def paper_sharpe(x) -> float:
    """The papers' own method (recovered in phase 1): the average month compounded to a year, over yearly volatility,
    with nothing subtracted for cash and no cost."""
    x = np.asarray(x, float)
    return float(((1 + x.mean()) ** 12 - 1) / (x.std(ddof=1) * np.sqrt(12)))


def cagr(x) -> float:
    x = np.asarray(x, float)
    return float(np.prod(1 + x) ** (12 / len(x)) - 1)


def deepest_fall(x) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def block_index(n: int, rng) -> np.ndarray:
    nb = int(np.ceil(n / BLOCK))
    starts = rng.integers(0, n - BLOCK + 1, size=nb)
    return np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]


def boot_draws(n: int) -> list:
    """F13: the same 5,000 sets of 12-month blocks (seed 7) for every comparison over the same months."""
    rng = np.random.default_rng(SEED)
    return [block_index(n, rng) for _ in range(DRAWS)]


def compare(arm_ex, bench_ex) -> dict:
    """Sharpe after cost of the arm minus the benchmark's, its luck-wobble (block bootstrap) and the Jobson-Korkie
    test with Memmel's correction, both on monthly excess returns."""
    a, b = np.asarray(arm_ex, float), np.asarray(bench_ex, float)
    n = len(a)
    diff = sharpe(a) - sharpe(b)
    boots = np.array([sharpe(a[i]) - sharpe(b[i]) for i in boot_draws(n)])
    wobble = float(boots.std(ddof=1))
    s1, s2 = a.mean() / a.std(ddof=1), b.mean() / b.std(ddof=1)
    rho = float(np.corrcoef(a, b)[0, 1])
    theta = (2 - 2 * rho + 0.5 * (s1 ** 2 + s2 ** 2 - 2 * s1 * s2 * rho ** 2)) / n
    return {"months": n, "arm": sharpe(a), "bench": sharpe(b), "diff": diff, "wobble": wobble,
            "z": diff / wobble if wobble > 0 else np.nan, "jkm_z": float((s1 - s2) / np.sqrt(theta)), "rho": rho,
            "share_draws_below_zero": float((boots <= 0).mean())}


def paper_way_range(gross) -> tuple:
    g = np.asarray(gross, float)
    vals = np.array([paper_sharpe(g[i]) for i in boot_draws(len(g))])
    return paper_sharpe(g), float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


# ----------------------------------------------------------------------------- calibration (steps 1 and 2)
def chart8_reference(calendar: pd.DatetimeIndex, switch_day: int = 15) -> pd.Series:
    """F2: Chart 8's spells as a daily series. Each spell but the last ends on day `switch_day` of its named month
    (15 is the frozen convention; 1 and the month's end are shown only as a check); the last runs to 2017-11-30."""
    ref = pd.Series(np.nan, index=calendar)
    start = pd.Timestamp(STEP1_WINDOW[0])
    for i, (v, m) in enumerate(CHART8_SPELLS):
        if i == len(CHART8_SPELLS) - 1:
            end = pd.Timestamp(STEP1_WINDOW[1]) + pd.Timedelta(days=1)
        elif switch_day == 99:
            end = pd.Period(m, "M").end_time.normalize() + pd.Timedelta(days=1)
        else:
            end = pd.Timestamp(f"{m}-{switch_day:02d}")
        ref[(ref.index >= start) & (ref.index < end)] = v
        start = end
    return ref.loc[STEP1_WINDOW[0]:STEP1_WINDOW[1]]


def us_panel(names: list, end: str):
    frames = {t: load_us(t, end=end) for t in names}
    cal = pd.DatetimeIndex(sorted(set().union(*[d.index for d in frames.values()])))
    if end is not None:
        assert cal.max() <= pd.Timestamp(end)
    return align(frames, cal), cal


def step1() -> dict:
    vaw = load_us("VAW", end=RAAM_PAPER_END)
    d = align({"VAW": vaw}, vaw.index)["VAW"]
    out = {"window": list(STEP1_WINDOW), "sessions": 0}
    for conv, day in (("15th", 15), ("1st", 1), ("month end", 99)):
        ref = chart8_reference(d.index, day)
        for band in ("printed", "mirror"):
            T = trend_flag(d, band).loc[ref.index]
            out[f"agree_{band}_{conv}"] = round(float((T == ref).mean()), 6)
            if conv == "15th":
                out[f"share_long_{band}"] = round(float((T == 2).mean()), 6)
                out[f"share_short_{band}"] = round(float((T == -2).mean()), 6)
                out[f"switches_{band}"] = int((T.diff().fillna(0) != 0).sum())
        if conv == "15th":
            out["sessions"] = int(len(ref))
            out["share_long_chart8"] = round(float((ref == 2).mean()), 6)
            out["switches_chart8"] = int((ref.diff().fillna(0) != 0).sum())
    p, m = out["agree_printed_15th"], out["agree_mirror_15th"]
    out["lower_band"] = "mirror" if m > p else "printed"        # a tie keeps the printed band ("unchanged")
    out["recovered"] = bool(max(p, m) >= 0.80)
    return out


def grid(k: int) -> list:
    """Every set of k weights in tenths, each at least 0.1, summing to 1 (36 sets for k = 3, 84 for k = 4)."""
    out = []
    def rec(prefix, left, slots):
        if slots == 1:
            if left >= 1:
                out.append(tuple(round(x / 10, 1) for x in prefix + [left]))
            return
        for v in range(1, left - slots + 2):
            rec(prefix + [v], left - v, slots - 1)
    rec([], 10, k)
    return out


def arm_setup(arm: str, end: str, band: str):
    """Daily factors and the decision days of one US arm, on data that ends at `end`."""
    names = RAAM + [RAAM_CASH] if arm == "RAAM" else SECTORS + [t for t in CRISIS if t not in SECTORS]
    panel, cal = us_panel(names, end)
    f = daily_factors(panel, band)
    ranked = RAAM if arm == "RAAM" else SECTORS + CRISIS
    days = [d for d in month_ends(cal) if ready(f, ranked, d)]
    close = pd.DataFrame({t: f[t]["close"] for t in names})
    fx = {}
    for d in days:
        if arm == "RAAM":
            fx[d] = (factors_on(f, RAAM, d),)
        else:
            fx[d] = (factors_on(f, SECTORS, d), factors_on(f, CRISIS, d))
    return f, days, close, fx


def arm_weights(arm: str, fx: dict, w: tuple) -> dict:
    if arm == "RAAM":
        return {d: raam_weights(v[0], w[:3], RAAM_CASH) for d, v in fx.items()}
    return {d: aam_weights(v[0], v[1], w[:3], w[3]) for d, v in fx.items()}


def step2(arm: str, band: str) -> dict:
    end = RAAM_PAPER_END if arm == "RAAM" else AAM_PAPER_END
    paper = paper_series(PAPER_RAAM if arm == "RAAM" else PAPER_AAM)
    f, days, close, fx = arm_setup(arm, end, band)
    assert close.index.max() <= pd.Timestamp(end)
    k = 3 if arm == "RAAM" else 4
    rows = []
    for w in grid(k):
        g = simulate(arm_weights(arm, fx, w), close, flat_cost(0.0))["gross"]
        j = pd.concat([g, paper], axis=1, keys=["rebuilt", "paper"], sort=True).dropna()
        rows.append({"weights": list(w), "corr": round(float(j["rebuilt"].corr(j["paper"])), 6), "months": len(j)})
    eq = tuple([1 / k] * k)
    ge = simulate(arm_weights(arm, fx, eq), close, flat_cost(0.0))["gross"]
    je = pd.concat([ge, paper], axis=1, keys=["rebuilt", "paper"], sort=True).dropna()
    corr_eq = round(float(je["rebuilt"].corr(je["paper"])), 6)
    top = max(r["corr"] for r in rows)
    near = [r for r in rows if r["corr"] >= top - 0.01]
    dist = lambda r: float(np.sqrt(sum((x - 1 / k) ** 2 for x in r["weights"])))
    near.sort(key=lambda r: (round(dist(r), 9), -r["corr"], r["weights"]))       # F9
    chosen = near[0]
    rebuilt = top >= 0.80
    use = chosen["weights"] if rebuilt else [round(1 / k, 6)] * k
    return {"first_decision": str(days[0].date()), "last_decision_used": str(days[-2].date()),
            "months": chosen["months"], "best_corr": top, "chosen_by_rule": chosen["weights"],
            "chosen_corr": chosen["corr"], "within_0.01_of_best": len(near), "equal_weights": [round(1 / k, 6)] * k,
            "equal_corr": corr_eq, "rebuilt": bool(rebuilt), "weights_used": use,
            "label": "" if rebuilt else "plain reading: the paper's model cannot be rebuilt from its text",
            "grid": sorted(rows, key=lambda r: -r["corr"])}


def printed_allocation(arm: str, band: str, w: tuple) -> dict:
    """The rebuild's allocation on the date of the paper's own printed table (RAAM 2017-11-28, AAM 2019-02-19)."""
    day, end = ("2017-11-28", RAAM_PAPER_END) if arm == "RAAM" else ("2019-02-19", AAM_PAPER_END)
    names = RAAM + [RAAM_CASH] if arm == "RAAM" else SECTORS + [t for t in CRISIS if t not in SECTORS]
    panel, cal = us_panel(names, end)
    f = daily_factors(panel, band)
    d = pd.Timestamp(day)
    if arm == "RAAM":
        wts = raam_weights(factors_on(f, RAAM, d), w[:3], RAAM_CASH)
    else:
        wts = aam_weights(factors_on(f, SECTORS, d), factors_on(f, CRISIS, d), w[:3], w[3])
    return {k: round(v, 4) for k, v in sorted(wts.items())}


PRINTED_TABLES = {"RAAM": {"VV": 0.2, "IJH": 0.2, "EFA": 0.2, "DBC": 0.2, "VAW": 0.2},
                  "AAM": {"XLU": 0.2, "RWR": 0.2, "FXY": 0.2, "IEF": 0.2, "SHY": 0.2}}


def canonical(x) -> str:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha(x) -> str:
    return hashlib.sha256(canonical(x).encode("ascii")).hexdigest()


def verify_calibration() -> dict:
    """The grading code calls this first: no file, or a hash that does not match, and it refuses to run."""
    if not CAL_JSON.exists():
        raise SystemExit(f"{CAL_JSON.name} does not exist: run --stage calibrate first. Refusing to grade.")
    d = json.loads(CAL_JSON.read_text())
    h = sha(d["calibration"])
    if h != d.get("sha256"):
        raise SystemExit(f"{CAL_JSON.name}: hash {h} does not match the frozen {d.get('sha256')}. Refusing to grade.")
    return d


# ----------------------------------------------------------------------------- grading (rows 67 and 68)
US_COST = 0.0005          # row 67: 0.05% of the value moved, one-way turnover (a stated assumption, see the row)


def win(sim: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
    return sim.loc[pd.Period(a, "M"):pd.Period(b, "M")]


def year_ret(net: pd.Series, y: int) -> float:
    x = net[net.index.year == y]
    return float(np.prod(1 + x) - 1) if len(x) == 12 else np.nan


def with_cost(sim: pd.DataFrame, rate: float) -> pd.Series:
    return (1 - rate * sim["turnover"]) * (1 + sim["gross"]) - 1


def break_even(arm: pd.DataFrame, bench: pd.DataFrame, rf: pd.Series):
    """The cost per unit of one-way turnover, charged to both sides, at which the arm's Sharpe ratio after cost equals
    the benchmark's. None if the arm is behind even at zero cost."""
    gap = lambda c: sharpe(with_cost(arm, c) - rf) - sharpe(with_cost(bench, c) - rf)
    if gap(0.0) <= 0:
        return None
    lo, hi = 0.0, 1.0
    if gap(hi) > 0:
        return hi
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gap(mid) > 0 else (lo, mid)
    return lo


def summary(net: pd.Series, rf: pd.Series) -> dict:
    return {"yearly growth": cagr(net), "yearly volatility": float(net.std(ddof=1) * np.sqrt(12)),
            "sharpe": sharpe(net - rf), "deepest fall": deepest_fall(net), "y2020": year_ret(net, 2020),
            "y2022": year_ret(net, 2022)}


def cash_share(sim: pd.DataFrame, cash: str) -> tuple:
    w = sim["holdings"].apply(lambda h: h.get(cash, 0.0))
    return int((w > 1e-9).sum()), float(w.mean())


def grade_us(cal: dict) -> dict:
    band = cal["step1"]["lower_band"]
    W = {"RAAM": tuple(cal["step2"]["RAAM"]["weights_used"]), "AAM": tuple(cal["step2"]["AAM"]["weights_used"])}
    panel_all, _ = us_panel(US_ALL, US_LAST)
    close = pd.DataFrame({t: panel_all[t]["close"] for t in US_ALL})
    out, sims = {"band": band, "weights": W}, {}
    for arm in ("RAAM", "AAM"):
        f, days, _, fx = arm_setup(arm, US_LAST, band)
        wts = arm_weights(arm, fx, W[arm])
        sims[arm] = simulate(wts, close, flat_cost(US_COST))
        sims[arm + " delay"] = simulate(wts, close, flat_cost(US_COST), delay=True)
        sims[arm + " SPY"] = simulate({d: {SPY: 1.0} for d in days}, close, flat_cost(US_COST))
        sims[arm + " BIL"] = simulate({d: {BIL: 1.0} for d in days}, close, flat_cost(0.0))
        if arm == "RAAM":
            sims["7Twelve"] = simulate({d: {t: 1 / 12 for t in RAAM + [RAAM_CASH]} for d in days}, close,
                                       flat_cost(US_COST))
        # the calibration months, recomputed on the full files, must give the frozen correlation
        paper = paper_series(PAPER_RAAM if arm == "RAAM" else PAPER_AAM)
        j = pd.concat([sims[arm]["gross"], paper], axis=1, keys=["r", "p"], sort=True).dropna()
        out[arm + " recheck corr"] = float(j["r"].corr(j["p"]))
    for arm, (a, b), gap, bname in (("RAAM", RAAM_GRADED, RAAM_GAP, "7Twelve"), ("AAM", AAM_GRADED, AAM_GAP, "SPY")):
        rf = win(sims[arm + " BIL"], a, b)["gross"]
        m = win(sims[arm], a, b)
        bench = win(sims["7Twelve"] if bname == "7Twelve" else sims[arm + " SPY"], a, b)
        other = win(sims[arm + " SPY"] if bname == "7Twelve" else sims["7Twelve"], a, b)
        dl = win(sims[arm + " delay"], a, b)
        assert len(m) == len(bench) == len(rf) and m.index.equals(bench.index)
        r = {"window": (a, b), "months": len(m), "bench": bname, "other": "SPY" if bname == "7Twelve" else "7Twelve"}
        r["gate"] = compare(m["net"] - rf, bench["net"] - rf)
        r["vs_other"] = compare(m["net"] - rf, other["net"] - rf)
        r["delay"] = compare(dl["net"] - rf, bench["net"] - rf)
        r["paper_way"] = paper_way_range(m["gross"])
        r["printed"] = PRINTED_SHARPE[arm]
        r["sum_arm"], r["sum_bench"], r["sum_other"] = summary(m["net"], rf), summary(bench["net"], rf), summary(other["net"], rf)
        r["sum_delay"] = summary(dl["net"], rf)
        r["cash_rate"] = cagr(rf)
        r["break_even"] = break_even(m, bench, rf)
        r["turnover"] = float(m["turnover"].mean())
        r["cash_months"], r["cash_avg"] = cash_share(m, RAAM_CASH)
        g = win(sims[arm], *gap)
        gb = win(sims["7Twelve"] if bname == "7Twelve" else sims[arm + " SPY"], *gap)
        r["gap"] = {"months": len(g), "arm": float(np.prod(1 + g["net"]) - 1), "bench": float(np.prod(1 + gb["net"]) - 1)}
        r["pass"] = bool(r["gate"]["z"] > 2.24)
        # the papers' own months, before cost and the papers' way: how much of the printed figure the rules rebuild
        paper = paper_series(PAPER_RAAM if arm == "RAAM" else PAPER_AAM)
        end = RAAM_PAPER_END if arm == "RAAM" else AAM_PAPER_END
        reb = sims[arm].loc[:pd.Period(end[:7], "M"), "gross"]
        pp = paper.loc[reb.index]
        yrs = pd.DataFrame({"p": pp, "r": reb}).groupby(reb.index.year).apply(lambda x: (1 + x).prod() - 1)
        r["in_sample"] = {"months": len(reb), "first": str(reb.index[0]), "paper": paper_sharpe(pp), "rebuild": paper_sharpe(reb),
                          "gap_month": float((pp - reb).mean()), "years": len(yrs),
                          "years_paper_ahead": int((yrs["p"] > yrs["r"]).sum()),
                          "paper_growth": cagr(pp), "rebuild_growth": cagr(reb)}
        out[arm] = r
    out["sims"] = sims
    return out


def india_cost(inc: dict) -> float:
    """Row 68's cost: each rupee bought pays one round trip of its own kind, on the test capital (costs.etf_round_trip)."""
    return sum(costs.etf_round_trip(CAPITAL * v, IN_KIND[t]) for t, v in inc.items()) / CAPITAL


def rupees(net: pd.Series, cash: pd.Series, share: float = 1.0) -> pd.Series:
    """F14: The test capital each month, `share` of it in the strategy and the rest in cash, profits not reinvested."""
    return (share * net + (1 - share) * cash) * CAPITAL


def grade_india(cal: dict) -> dict:
    band = cal["step1"]["lower_band"]
    w = tuple(cal["step2"]["RAAM"]["weights_used"])
    panel, calI, cash, src = india_panel(IN_LAST)
    f = daily_factors(panel, band)
    days = [d for d in month_ends(calI) if ready(f, INDIA, d)]
    assert cash.loc[days[0]:].notna().all()
    close = pd.DataFrame({t: f[t]["close"] for t in INDIA})
    close[IN_CASH] = cash
    wts = {d: raam_weights(factors_on(f, INDIA, d), w, IN_CASH) for d in days}
    sims = {"model": simulate(wts, close, india_cost),
            "NIFTYBEES": simulate({d: {"NIFTYBEES": 1.0} for d in days}, close, india_cost),
            "equal 9": simulate({d: {t: 1 / 9 for t in INDIA} for d in days}, close, india_cost),
            "cash": simulate({d: {IN_CASH: 1.0} for d in days}, close, flat_cost(0.0))}
    first = str(sims["model"].index[0])
    out = {"cash_source": src, "first_month": first, "first_decision": str(days[0].date()), "sims": sims,
           "weights": w, "band": band}
    for name, (a, b) in (("TRAIN", (first, IN_TRAIN_END)), ("TEST", IN_TEST), ("ALL", (first, IN_TEST[1]))):
        m, nb, eq = (win(sims[k], a, b) for k in ("model", "NIFTYBEES", "equal 9"))
        rf = win(sims["cash"], a, b)["gross"]
        r = {"window": (a, b), "months": len(m), "gate": compare(m["net"] - rf, nb["net"] - rf),
             "vs_equal": compare(m["net"] - rf, eq["net"] - rf),
             "sum_model": summary(m["net"], rf), "sum_nifty": summary(nb["net"], rf), "sum_equal": summary(eq["net"], rf),
             "cash_rate": cagr(rf), "break_even": break_even(m, nb, rf), "turnover": float(m["turnover"].mean()),
             "cost_rs": float(m["cost"].sum() * CAPITAL), "cost_rs_year": float(m["cost"].mean() * 12 * CAPITAL)}
        r["cash_months"], r["cash_avg"] = cash_share(m, IN_CASH)
        out[name] = r
    # rupees on the test capital: the worst run on record (TRAIN + TEST) sets the risk-managed share
    allm, alln = win(sims["model"], first, IN_TEST[1]), win(sims["NIFTYBEES"], first, IN_TEST[1])
    allc = win(sims["cash"], first, IN_TEST[1])["gross"]
    sizes = {}
    for name, sim in (("model", allm), ("NIFTYBEES", alln)):
        worst_all = worst_run_rs(rupees(sim["net"], allc).to_numpy())
        share = min(1.0, DD_LIMIT * CAPITAL / worst_all) if worst_all > 0 else 1.0
        for size, k in (("all-in", 1.0), ("risk-managed", share)):
            rr = rupees(sim["net"], allc, k)
            test = rr.loc[pd.Period(IN_TEST[0], "M"):pd.Period(IN_TEST[1], "M")]
            sizes[(name, size)] = {"share": k, "per_year_test": float(test.mean() * 12),
                                   "worst_record": worst_run_rs(rr.to_numpy()), "worst_test": worst_run_rs(test.to_numpy())}
    out["sizes"] = sizes
    out["pass"] = bool(out["TEST"]["gate"]["z"] > 2.0)
    return out


# ----------------------------------------------------------------------------- the report
LONG = []


def para(text: str, width: int = 140) -> str:
    lines = textwrap.wrap(" ".join(text.split()), width=width, break_long_words=False, break_on_hyphens=False)
    if len(lines) > 4:
        LONG.append(f"{len(lines)} lines: {text[:60]}")
    return "\n".join(lines)


def md_table(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(x) for x in r.values) + " |")
    return "\n".join(out)


def block(one_row: str, columns: list, rows: list, says: str, noticing: str = None) -> str:
    df = pd.DataFrame(rows)
    names = [c for c, _ in columns]
    assert names == list(df.columns), (names, list(df.columns))
    out = [para(one_row), ""] + [f"- {c}: {m}" for c, m in columns] + ["", md_table(df), "", para("What this table says: " + says)]
    if noticing:
        out += ["", para("Worth noticing: " + noticing)]
    return "\n".join(out) + "\n"


def pc(x, d=1, sign=False) -> str:
    if x is None or not np.isfinite(x):
        return "-"
    return f"{x * 100:+.{d}f}%" if sign else f"{x * 100:.{d}f}%"


def f2(x, sign=False) -> str:
    return "-" if x is None or not np.isfinite(x) else (f"{x:+.2f}" if sign else f"{x:.2f}")


def rs_(x) -> str:
    return f"Rs {x:,.0f}"


def mlabel(a: str, b: str) -> str:
    fa, fb = pd.Period(a, "M"), pd.Period(b, "M")
    return f"{fa.strftime('%b %Y')} to {fb.strftime('%b %Y')}"


LAST_DIVIDEND = {"NIFTYBEES": "12 Mar 2012", "JUNIORBEES": "13 Jul 2009", "BANKBEES": "14 Dec 2006",
                 "PSUBNKBEES": "10 Nov 2009", "INFRABEES": "never", "MON100": "never", "HNGSNGBEES": "never",
                 "GOLDBEES": "never", "LTGILTBEES": "none found (price keeps its coupons: +6.5% a year)"}


def write_report(cal: dict, us: dict, ind: dict):
    LONG.clear()
    R, A = us["RAAM"], us["AAM"]
    TR, TE, AL = ind["TRAIN"], ind["TEST"], ind["ALL"]
    s1, s2 = cal["step1"], cal["step2"]
    yes67 = R["pass"] or A["pass"]
    sz = ind["sizes"]
    m_all, n_all = sz[("model", "all-in")], sz[("NIFTYBEES", "all-in")]
    m_risk, n_risk = sz[("model", "risk-managed")], sz[("NIFTYBEES", "risk-managed")]
    same_size = abs(m_risk["share"] - 1.0) < 1e-9
    pwR, pwA = R["paper_way"], A["paper_way"]
    insideR, insideA = pwR[1] <= R["printed"] <= pwR[2], pwA[1] <= A["printed"] <= pwA[2]
    iR, iA = R["in_sample"], A["in_sample"]
    gR, gA, gT = R["gate"], A["gate"], TE["gate"]
    L = []
    # ---- the three opening lines
    L.append(f"Does Giordano's ranked model beat its benchmark after cost on the months after it was published? {'YES' if yes67 else 'NO'}.")
    L.append("")
    L.append(f"Does the same engine on Indian ETFs beat holding NIFTYBEES after cost? {'YES' if ind['pass'] else 'NO'}.")
    L.append("")
    size_note = ("all-in, which is also the risk-managed size because its worst fall stayed under 20% of capital"
                 if same_size else f"at the risk-managed size ({m_risk['share'] * 100:.0f}% of capital in the model)")
    L.append(para(f"On the test capital, {size_note}, the Indian version made about {rs_(m_risk['per_year_test'])} a year after cost in "
                  f"2019-2026 ({pc(TE['sum_model']['yearly growth'])} a year compounded) and its worst fall on record cost "
                  f"{rs_(m_risk['worst_record'])} ({m_risk['worst_record'] / CAPITAL * 100:.0f}% of capital); holding NIFTYBEES made "
                  f"{rs_(n_all['per_year_test'])} a year, worst fall {rs_(n_all['worst_record'])}."))
    L.append("")
    L.append("# Rows 67 and 68: Giordano's ranked allocation models after publication, and the same engine on Indian ETFs")
    L.append("")
    L.append(para("Plain-word terms: GLOSSARY.md at the project root; the new ones are glossed below. The papers, their rules and "
                  "every frozen choice: research/giordano-aam-raam.md. Every return here is after cost, except one labelled check of "
                  "the papers' printed Sharpe ratios, done their way. Paper and web sources are named where used; check them before "
                  "quoting outside the project."))
    L.append("")
    # ---- plain English
    L.append(para("Gioele Giordano's two award-winning papers rank a list of ETFs each month on momentum (how much each rose over "
                  "four months), volatility (how much it swings) and correlation (how closely it moves with the others), shift each "
                  "by a trend flag, and hold the best five. RAAM (2018) printed a Sharpe ratio (yearly return over its yearly "
                  "swings) of 1.94 and AAM (2019) 2.53, with no cost charged and nothing subtracted for cash."))
    L.append("")
    surv = ("Neither printed figure survives publication." if not (insideR or insideA) else
            "Only part of the printed figures survives publication.")
    L.append(para(f"{surv} Run unchanged on the {R['months']} and {A['months']} months since each paper became public, and computed "
                  f"exactly the papers' way, RAAM's Sharpe ratio is {pwR[0]:.2f} and AAM's {pwA[0]:.2f}; even a lucky run of these "
                  f"months would stop near {pwR[2]:.2f} and {pwA[2]:.2f}. After cost and over the T-bill rate (what short US "
                  f"government bills paid), RAAM "
                  f"{'trails' if gR['diff'] < 0 else 'leads'} its own 12-ETF base and AAM {'trails' if gA['diff'] < 0 else 'leads'} "
                  "the S&P 500."))
    L.append("")
    L.append(para(f"What that means: most of the gap is there before publication. On the papers' own months the rules as written "
                  f"reach only {iR['rebuild']:.2f} and {iA['rebuild']:.2f}, and the printed tables beat them in "
                  f"{iR['years_paper_ahead']} of {iR['years']} and {iA['years_paper_ahead']} of {iA['years']} calendar years covered. So the "
                  "rules as written, completed with the choices frozen here, track the papers' timing but not their returns: an "
                  "ordinary diversified portfolio. On Indian ETFs it tied NIFTYBEES on Sharpe ratio, with a smaller worst fall and "
                  "less money."))
    L.append("")
    # ---- words
    L.append("## Words used in this report")
    L.append("")
    for w, g in [
        ("Sharpe ratio", "the yearly return above what cash earned, divided by the yearly volatility of the monthly returns. "
                         "Higher is better; the benchmark rows below show what an ordinary portfolio scores."),
        ("momentum", "how much an ETF's price rose over the last 84 trading days, about four months."),
        ("volatility", "how much a price swings from day to day, scaled to a year; here a RiskMetrics average that weights "
                       "recent days more."),
        ("correlation", "how closely two price series move together, from -1 (opposite) to +1 (in step). An ETF's average "
                        "correlation with the others says how little it diversifies them."),
        ("average true range", "the average size of one day's price range, high to low, counting overnight gaps; here over 42 days."),
        ("trend flag", "+2 after the price breaks more than one average true range above its 63-day highest close; -2 after "
                       "its low comes within one average true range of its 105-day lowest low. It shifts the ranking only."),
        ("rebalance", "resetting holdings to their target weights; every portfolio here does it at each month's last close."),
        ("benchmark", "the plain alternative a model must beat: for RAAM its 12 ETFs held equally (the papers' 'Core 7Twelve'), "
                      "for AAM the S&P 500 fund SPY, for the Indian version holding NIFTYBEES."),
        ("one-way turnover", "the share of the portfolio bought at a monthly change; the cost is charged on it."),
        ("bootstrap", "re-drawing fake histories from the real months, here in 12-month chunks so that runs of good and bad "
                      "months stay together, 5,000 times, to see how far luck alone moves a result."),
        ("luck-wobble", "the typical size of that luck movement (the standard deviation of the 5,000 re-drawn results). A "
                        "difference 2 wobbles above zero is rarely luck; under 1 is indistinguishable from nothing."),
        ("formula cross-check", "the Jobson-Korkie test with Memmel's correction: the same comparison of two Sharpe ratios by "
                                "formula instead of re-drawing; reported beside the graded one."),
        ("deepest fall", "the largest drop from a month-end peak to a later month-end low, compounded."),
        ("worst run", "the same idea in rupees on the test capital with profits not reinvested, the project's usual measure."),
    ]:
        L.append(para(f"- {w}: {g}"))
    L.append("")
    # ---- registered rows
    L.append("## The two rows as registered (verbatim, written before any price was read)")
    L.append("")
    L.append(para("One row is one registered test, copied from research/roadmap.md before this run read any price; the columns "
                  "are the registry's own."))
    L.append("")
    L += [ROADMAP_HEADER, ROADMAP_SEP, ROW67, ROW68, ""]
    L.append(para("Frozen before any price was downloaded (F1 to F14 in 67_giordano.py's header): a long signal wins a same-day "
                  "clash in the trend flag; Chart 8's switches sit on the 15th of each named month; the flag in force today is the "
                  "one yesterday set; volatility is seeded on the first 21 days; ties go to the ETF the paper lists first."))
    L.append("")
    # ---- verdicts
    L.append("## The verdicts")
    L.append("")
    L.append(para(f"Row 67's gate asked whether either model's Sharpe ratio after cost, over the T-bill rate, beat its benchmark's by "
                  f"more than 2.24 luck-wobbles on the months after publication. RAAM's was {abs(gR['diff']):.2f} "
                  f"{'below' if gR['diff'] < 0 else 'above'} its 12-ETF base ({gR['arm']:.2f} against {gR['bench']:.2f}), "
                  f"{gR['z']:+.2f} wobbles; AAM's was {abs(gA['diff']):.2f} {'below' if gA['diff'] < 0 else 'above'} SPY's "
                  f"({gA['arm']:.2f} against {gA['bench']:.2f}), {gA['z']:+.2f} wobbles. "
                  f"{'Neither clears the bar, so row 67 fails.' if not yes67 else 'At least one clears it, so row 67 passes.'}"))
    L.append("")
    L.append(para(f"Row 68's gate asked whether the Indian version's Sharpe ratio after cost, over the Nifty 1D Rate, beat holding "
                  f"NIFTYBEES by more than 2 luck-wobbles on {mlabel(*IN_TEST)}. It was {abs(gT['diff']):.2f} "
                  f"{'above' if gT['diff'] >= 0 else 'below'} ({gT['arm']:.2f} against {gT['bench']:.2f}), {gT['z']:+.2f} wobbles: "
                  f"{'indistinguishable from luck, so row 68 fails.' if not ind['pass'] else 'beyond luck, so row 68 passes.'}"))
    L.append("")
    # ---- row 67
    L.append("## Row 67: the papers' models on the months after publication")
    L.append("")
    rows = []
    for arm, r in (("RAAM", R), ("AAM", A)):
        g = r["gate"]
        rows.append({"model": arm, "months graded": f"{r['months']} ({mlabel(*r['window'])})",
                     "benchmark": "its 12 ETFs equally" if r["bench"] == "7Twelve" else "SPY (S&P 500)",
                     "model's Sharpe after cost": f2(g["arm"]), "benchmark's Sharpe after cost": f2(g["bench"]),
                     "difference": f2(g["diff"], True), "luck-wobble": f2(g["wobble"]),
                     "difference in luck-wobbles": f2(g["z"], True), "bar": "2.24",
                     "formula cross-check, wobbles": f2(g["jkm_z"], True), "verdict": "passes" if r["pass"] else "fails"})
    L.append(block("One row is one of the papers' two models on the months after it became public, decided at each month's last "
                   "close with the weights frozen in step 2, and charged 0.05% of every dollar moved.",
                   [("model", "which paper's model"), ("months graded", "how many monthly returns, and which"),
                    ("benchmark", "what the registration says it must beat"),
                    ("model's Sharpe after cost", "yearly return above the T-bill fund BIL, over yearly volatility"),
                    ("benchmark's Sharpe after cost", "the same for the benchmark, charged the same cost on its own changes"),
                    ("difference", "model minus benchmark"), ("luck-wobble", "how far luck alone typically moves that difference"),
                    ("difference in luck-wobbles", "the difference divided by the wobble"), ("bar", "what it had to exceed"),
                    ("formula cross-check, wobbles", "the formula version of the same test, not graded"),
                    ("verdict", "against the bar")],
                   rows,
                   ("neither model beat its benchmark after publication; both were behind, AAM by "
                    f"{abs(gA['z']):.1f} wobbles." if not yes67 else "at least one model beat its benchmark by more than the bar."),
                   f"BIL paid {pc(R['cash_rate'])} a year over RAAM's months; with cash counted as zero, as in the papers, every "
                   "Sharpe ratio here would look higher."))
    L.append("")
    rows = []
    for arm, r, i in (("RAAM", R, iR), ("AAM", A, iA)):
        pw = r["paper_way"]
        rows.append({"model": arm, "printed in the paper": f"{r['printed']:.2f}",
                     "the paper's own table, same months as the rebuild": f2(i["paper"]),
                     "the rules rebuilt, on those months": f2(i["rebuild"]),
                     "paper minus rebuild, average month": pc(i["gap_month"], 2, True),
                     "after publication": f2(pw[0]), "95% range of luck around it": f"{pw[1]:.2f} to {pw[2]:.2f}",
                     "printed value inside that range": "yes" if pw[1] <= r["printed"] <= pw[2] else "no"})
    L.append(block("One row is one model. **The one table computed the papers' way: before cost, with nothing subtracted for "
                   "cash** (the average month compounded to a year, over yearly volatility), so that it can be set against the "
                   "printed figures.",
                   [("model", "which paper"), ("printed in the paper", "the Sharpe ratio the paper reported for its whole table"),
                    ("the paper's own table, same months as the rebuild", f"the printed monthly table on the months the rebuild can "
                                                                          f"cover ({iR['months']} for RAAM from {pd.Period(iR['first']).strftime('%b %Y')}, "
                                                                          f"{iA['months']} for AAM from {pd.Period(iA['first']).strftime('%b %Y')})"),
                    ("the rules rebuilt, on those months", "the frozen rebuild on the same months: in-sample, its weights were "
                                                           "picked on them"),
                    ("paper minus rebuild, average month", "how much more the printed table made each month, before cost"),
                    ("after publication", "the rebuild on the graded months, the same formula"),
                    ("95% range of luck around it", "where 95 of 100 re-drawn histories put it (12-month blocks, 5,000 draws)"),
                    ("printed value inside that range", "could the printed figure be this model with different luck")],
                   rows,
                   ("both printed Sharpe ratios lie well above anything the months after publication allow, and most of the fall "
                    "is already there on the papers' own months, where the rules as written make far less than the printed tables."
                    if not (insideR or insideA) else "at least one printed figure is consistent with the months after publication."),
                   f"the printed tables beat the rebuild in {iR['years_paper_ahead']} of {iR['years']} calendar years (RAAM) and "
                   f"{iA['years_paper_ahead']} of {iA['years']} (AAM), the first and last only partly covered, though the two move "
                   "together month to month: a steady extra return that the text, completed with the choices frozen here, does not "
                   "produce; the grid searched only the weights, not the other gaps the papers leave."))
    L.append("")
    rows = []
    for label, sm in ((f"RAAM, {mlabel(*R['window'])}", R["sum_arm"]), ("its 12 ETFs equally, same months", R["sum_bench"]),
                      ("SPY, same months", R["sum_other"]), (f"AAM, {mlabel(*A['window'])}", A["sum_arm"]),
                      ("SPY, same months", A["sum_bench"]), ("RAAM's 12 ETFs equally, same months", A["sum_other"])):
        rows.append({"portfolio": label, "yearly growth after cost": pc(sm["yearly growth"]),
                     "yearly volatility": pc(sm["yearly volatility"]), "Sharpe after cost": f2(sm["sharpe"]),
                     "deepest fall": pc(sm["deepest fall"]), "2020": pc(sm["y2020"], sign=True), "2022": pc(sm["y2022"], sign=True)})
    L.append(block("One row is one portfolio over one model's graded months, all after the same 0.05% cost on every dollar moved.",
                   [("portfolio", "the model or a benchmark, and the months"),
                    ("yearly growth after cost", "the steady yearly rate that gives the same end value"),
                    ("yearly volatility", "how much the monthly returns swing, scaled to a year"),
                    ("Sharpe after cost", "yearly return above BIL, over yearly volatility"),
                    ("deepest fall", "largest month-end peak-to-low drop"), ("2020", "that calendar year's return (the Covid crash)"),
                    ("2022", "that calendar year's return (shares and bonds fell together)")],
                   rows,
                   "both models swung less and fell less than their benchmarks but earned so much less that their Sharpe ratios "
                   "were lower; AAM grew at less than half SPY's rate.",
                   "both models lost less than their benchmarks in 2022, and RAAM beat its base in 2020: stepping aside helped in "
                   "the falls, as the papers say, but over the whole span it gave up more return than it saved."))
    L.append("")
    rows = []
    for arm, r in (("RAAM", R), ("AAM", A)):
        oth = "SPY" if r["other"] == "SPY" else "RAAM's 12 ETFs equally"
        rows.append({"model": arm,
                     "against the other benchmark": f"{oth}: {f2(r['vs_other']['diff'], True)} ({f2(r['vs_other']['z'], True)} wobbles)",
                     "decided one session later": f"{f2(r['sum_delay']['sharpe'])} ({f2(r['delay']['diff'], True)} against its benchmark)",
                     "break-even cost per dollar moved": "none: behind even at zero cost" if r["break_even"] is None else pc(r["break_even"], 3),
                     "months with a slot in SHY": f"{r['cash_months']} of {r['months']} (average {pc(r['cash_avg'], 0)})",
                     "bought each month, average": pc(r["turnover"], 0),
                     "after the data end, before publication": f"{r['gap']['months']} months: {pc(r['gap']['arm'], 1, True)} "
                                                              f"against {pc(r['gap']['bench'], 1, True)}"})
    L.append(block("One row is one model; every figure here is reported, not graded, and after cost.",
                   [("model", "which paper"), ("against the other benchmark", "Sharpe difference after cost, and in luck-wobbles"),
                    ("decided one session later", "its Sharpe after cost if each change is traded at the next session's close, and "
                                                  "the difference from its benchmark"),
                    ("break-even cost per dollar moved", "the cost at which the model would merely tie its benchmark"),
                    ("months with a slot in SHY", "months with at least one slot parked in the short-Treasury fund"),
                    ("bought each month, average", "one-way turnover"),
                    ("after the data end, before publication", "the months between the paper's last table month and its release, "
                                                               "model against benchmark, compounded")],
                   rows,
                   "no variant rescues either model: one session's delay makes both worse, and neither has a cost low enough to "
                   "beat its benchmark.",
                   "a third of the portfolio changes hands each month, so the 0.05% cost takes only about 0.2% a year; cost is "
                   "not what sank them."))
    L.append("")
    # ---- row 68
    L.append("## Row 68: the RAAM engine on nine Indian ETFs")
    L.append("")
    rows = []
    for name, r, tag in (("TRAIN", TR, "reported, no gate"), ("TEST", TE, "the verdict"), ("both", AL, "reported")):
        g, e = r["gate"], r["vs_equal"]
        rows.append({"window": f"{name}, {mlabel(*r['window'])} ({tag})", "months": r["months"],
                     "model's Sharpe after cost": f2(g["arm"]), "NIFTYBEES's Sharpe after cost": f2(g["bench"]),
                     "difference": f2(g["diff"], True), "luck-wobble": f2(g["wobble"]),
                     "difference in luck-wobbles": f2(g["z"], True), "formula cross-check, wobbles": f2(g["jkm_z"], True),
                     "against all nine held equally": f"{f2(e['diff'], True)} ({f2(e['z'], True)} wobbles)"})
    L.append(block("One row is one stretch of months for the Indian version: RAAM's frozen rule and weights on NIFTYBEES, "
                   "JUNIORBEES, BANKBEES, PSUBNKBEES, INFRABEES, MON100, HNGSNGBEES, GOLDBEES and LTGILTBEES, a failing slot parked in "
                   "LIQUIDBEES, charged costs.etf_round_trip on every rupee bought.",
                   [("window", "which months, and their role"), ("months", "how many monthly returns"),
                    ("model's Sharpe after cost", "yearly return above the Nifty 1D Rate (what LIQUIDBEES earns), over yearly "
                                                  "volatility"),
                    ("NIFTYBEES's Sharpe after cost", "the same for NIFTYBEES bought once and held"),
                    ("difference", "model minus NIFTYBEES"), ("luck-wobble", "how far luck alone typically moves that difference"),
                    ("difference in luck-wobbles", "the difference over the wobble; the TEST row had to exceed 2"),
                    ("formula cross-check, wobbles", "the formula version, not graded"),
                    ("against all nine held equally", "model minus an equal-weight hold of the nine ETFs reset every month (the "
                                                      "Indian 'Core 7Twelve'), and in wobbles")],
                   rows,
                   "on the test months the model tied NIFTYBEES (a difference of a few hundredths, far inside luck), so it fails; "
                   "holding all nine equally did better than the model, by just under one wobble.",
                   "the TRAIN row's wobble rests on two 12-month blocks per re-drawn history, too few to trust; its formula "
                   "cross-check is the better guide there, and TRAIN carries no gate anyway."))
    L.append("")
    rows = []
    for label, key in (("the model", "sum_model"), ("NIFTYBEES held", "sum_nifty"), ("all nine held equally", "sum_equal")):
        for name, r in (("TEST", TE), ("both", AL)):
            sm = r[key]
            rows.append({"portfolio": f"{label}, {name}", "yearly growth after cost": pc(sm["yearly growth"]),
                         "yearly volatility": pc(sm["yearly volatility"]), "Sharpe after cost": f2(sm["sharpe"]),
                         "deepest fall": pc(sm["deepest fall"]), "2020": pc(sm["y2020"], sign=True),
                         "2022": pc(sm["y2022"], sign=True)})
    L.append(block(f"One row is one portfolio over TEST ({mlabel(*TE['window'])}) or over TRAIN and TEST together "
                   f"({mlabel(*AL['window'])}), every one charged the same ETF costs.",
                   [("portfolio", "which portfolio, and over which months"),
                    ("yearly growth after cost", "the steady yearly rate that gives the same end value"),
                    ("yearly volatility", "how much the monthly returns swing, scaled to a year"),
                    ("Sharpe after cost", "yearly return above the Nifty 1D Rate, over yearly volatility"),
                    ("deepest fall", "largest month-end peak-to-low drop"), ("2020", "that calendar year's return"),
                    ("2022", "that calendar year's return")],
                   rows,
                   "the model fell less than half as far as NIFTYBEES but grew more slowly, and all nine held equally grew "
                   "fastest with a smaller fall than NIFTYBEES.",
                   f"the model trails the equal-weight hold by {abs(TE['vs_equal']['diff']):.2f} in Sharpe, "
                   f"{abs(TE['vs_equal']['z']):.2f} wobbles: reported only, and not tested as a strategy of its own."))
    L.append("")
    rows = []
    for name, lab in (("model", "the model"), ("NIFTYBEES", "NIFTYBEES held")):
        for size in ("risk-managed", "all-in"):
            v = sz[(name, size)]
            rows.append({"portfolio and size": f"{lab}, {size}", "share of the test capital in it": pc(v["share"], 0),
                         "profit a year, 2019-2026": rs_(v["per_year_test"]),
                         "worst run on record": rs_(v["worst_record"]),
                         "worst run, % of capital": f"{v['worst_record'] / CAPITAL * 100:.0f}%"})
    L.append(block("One row is one way to put the test capital to work, profits not reinvested. 'Risk-managed' is the most capital whose "
                   "worst run on record (TRAIN and TEST together) stays within 20% of capital, the rest earning the Nifty 1D Rate; "
                   "'all-in' is the whole the test capital.",
                   [("portfolio and size", "which portfolio, at which size"), ("share of the test capital in it", "the rest sits in cash"),
                    ("profit a year, 2019-2026", "the average month's rupees on TEST times 12, after cost"),
                    ("worst run on record", "the largest fall of the running rupee total, Jan 2017 to Aug 2026"),
                    ("worst run, % of capital", "that fall as a share of the test capital")],
                   rows,
                   (f"the model needs no scaling down (its worst run was {m_all['worst_record'] / CAPITAL * 100:.0f}% of capital), "
                    f"and at equal risk it made {rs_(m_risk['per_year_test'])} a year against {rs_(n_risk['per_year_test'])} for "
                    "NIFTYBEES scaled to the same 20% limit; that edge is the same tie the gate measured, not money beyond luck.")))
    L.append("")
    rows = []
    for name, r in (("TRAIN", TR), ("TEST", TE)):
        be = r["break_even"]
        rows.append({"window": f"{name}, {mlabel(*r['window'])}", "months with some cash": f"{r['cash_months']} of {r['months']}",
                     "average share in cash": pc(r["cash_avg"], 0), "bought each month, average": pc(r["turnover"], 0),
                     "charges paid on the test capital": f"{rs_(r['cost_rs'])} ({rs_(r['cost_rs_year'])} a year)",
                     "break-even cost per rupee moved": "none: behind even at zero cost" if be is None else pc(be, 3),
                     "cash earned (Nifty 1D Rate)": f"{pc(r['cash_rate'])} a year"})
    L.append(block("One row is one stretch of months for the Indian version; every figure is reported, not graded.",
                   [("window", "which months"), ("months with some cash", "months with at least one slot parked in LIQUIDBEES"),
                    ("average share in cash", "the average weight in LIQUIDBEES"),
                    ("bought each month, average", "one-way turnover"),
                    ("charges paid on the test capital", "all the charges costs.etf_round_trip took, over the window and a year"),
                    ("break-even cost per rupee moved", "the cost at which the model would merely tie NIFTYBEES"),
                    ("cash earned (Nifty 1D Rate)", "what the parking place paid, which every Sharpe ratio here subtracts")],
                   rows,
                   f"cost did not decide the verdict: the charges were about {rs_(TE['cost_rs_year'])} a year on the test capital, and "
                   f"the tie with NIFTYBEES holds up to {pc(TE['break_even'], 3) if TE['break_even'] is not None else 'no'} cost "
                   "per rupee moved, three times the 0.035% charged; unmeasured bid-ask spreads would come out of that margin.",
                   "LTGILTBEES did not trade on 185 sessions in 2016-2017; carrying its last price over those days makes it look "
                   "calmer and less correlated than it was, which flatters its volatility and correlation ranks in TRAIN. It traded "
                   "almost every day from 2019, so TEST is clean of this."))
    L.append("")
    # ---- calibration
    L.append("## Calibration on the papers' own months (steps 1 and 2, frozen before any later month was computed)")
    L.append("")
    L.append(para(f"Frozen in results/67_giordano_calibration.json, SHA-256 {verify_calibration()['sha256'][:16]}...; the grading code "
                  "refuses to run without that file or if its hash does not match. Recomputed later on the full files, the "
                  f"calibration months give the same correlations to six decimals ({us['RAAM recheck corr']:.6f} and "
                  f"{us['AAM recheck corr']:.6f}), so no later price leaked into them."))
    L.append("")
    rows = []
    for band, formula in (("printed", "highest low of 105 days + ATR"), ("mirror", "lowest low of 105 days + ATR")):
        rows.append({"lower band": f"{band}: {formula}", "days agreeing with Chart 8": pc(s1[f"agree_{band}_15th"]),
                     "days long (+2)": pc(s1[f"share_long_{band}"], 0), "switches": s1[f"switches_{band}"],
                     "agreeing if switches sit on the 1st / month end": f"{pc(s1[f'agree_{band}_1st'])} / {pc(s1[f'agree_{band}_month end'])}",
                     "kept": "yes" if s1["lower_band"] == band else "no"})
    rows.append({"lower band": "Chart 8 itself (JOTA 2020, page 115)", "days agreeing with Chart 8": "-",
                 "days long (+2)": pc(s1["share_long_chart8"], 0), "switches": s1["switches_chart8"],
                 "agreeing if switches sit on the 1st / month end": "-", "kept": "-"})
    L.append(block(f"One row is one reading of the trend flag's lower band, computed on VAW for every session from July 2004 to "
                   f"November 2017 ({s1['sessions']:,} sessions) and compared day by day with the spells read off the paper's "
                   "Chart 8 (ATR is the average true range).",
                   [("lower band", "which formula"), ("days agreeing with Chart 8", "share of sessions where the flag equals the chart's"),
                    ("days long (+2)", "share of sessions the flag says long"), ("switches", "how many times the flag changes"),
                    ("agreeing if switches sit on the 1st / month end", "the same agreement under two other placements of the "
                                                                        "chart's switches, a check only"),
                    ("kept", "the reading used from here on")],
                   rows,
                   f"the printed band cannot be what the paper ran (it says short on {pc(s1['share_short_printed'], 0)} of days); "
                   f"its mirror reproduces Chart 8 on {pc(s1['agree_mirror_15th'], 0)} of days, above the 80% the registration asked, "
                   "so the trend flag counts as recovered.",
                   f"the mirror makes {s1['switches_mirror']} switches against the chart's {s1['switches_chart8']}, the printed band "
                   f"{s1['switches_printed']}: the band behaves as if 'highest low' should read 'lowest low'."))
    L.append("")
    rows = []
    for arm in ("RAAM", "AAM"):
        r = s2[arm]
        alloc, paper = r["allocation_on_paper_date"], r["paper_printed_allocation"]
        match = sum(min(alloc.get(t, 0), v) for t, v in paper.items())
        names = "momentum, volatility, correlation" if arm == "RAAM" else "momentum, volatility, correlation, trend"
        rows.append({"model": arm,
                     "months compared": f"{r['months']} (from {(pd.Period(r['first_decision'][:7], 'M') + 1).strftime('%b %Y')})",
                     "weights kept": f"{', '.join(f'{x:g}' for x in r['weights_used'])} ({names})",
                     "correlation with the paper's table": f"{r['chosen_corr']:.3f}",
                     "best on the grid": f"{r['best_corr']:.3f} at {', '.join(f'{x:g}' for x in r['grid'][0]['weights'])}",
                     "equal weights": f"{r['equal_corr']:.3f}",
                     "paper's month-to-month swings reproduced": pc(r["chosen_corr"] ** 2, 0),
                     "allocation on the paper's own date": f"{match * 100:.0f}% of the paper's weights matched"})
    L.append(block("One row is one model. For every weight set on a grid of tenths (36 for RAAM, 84 for AAM), the model was run "
                   "before cost on the paper's own months and its monthly returns correlated with the paper's printed monthly table; "
                   "within 0.01 of the best, the set nearest equal weights was kept.",
                   [("model", "which paper"),
                    ("months compared", "how many monthly returns, from the first month every ETF had enough history"),
                    ("weights kept", "the frozen factor weights, in that order"),
                    ("correlation with the paper's table", "how closely the rebuilt months track the printed months (1 = exactly)"),
                    ("best on the grid", "the highest correlation any set reached, and that set"),
                    ("equal weights", "the correlation with every factor weighted the same, printed beside it as registered"),
                    ("paper's month-to-month swings reproduced", "the correlation squared: the share of the printed table's ups "
                                                                  "and downs the rebuild explains"),
                    ("allocation on the paper's own date", "overlap with the paper's printed allocation (RAAM 28 Nov 2017, AAM 19 "
                                                           "Feb 2019)")],
                   rows,
                   "both papers were rebuilt well enough to test (correlations of 0.90 and 0.82, above the 0.80 the registration "
                   "required): the rebuild rises and falls with the printed months, RAAM's closely, AAM's more loosely.",
                   "equal weights track almost as well (0.81 for both), so the weights matter less than the shared factors; and a "
                   "high correlation says nothing about level, where the rebuild falls short every year (the Sharpe table above)."))
    L.append("")
    # ---- costs
    L.append("## Costs")
    L.append("")
    rows = []
    for kind, etfs in (("equity", "NIFTYBEES, JUNIORBEES, BANKBEES, PSUBNKBEES, INFRABEES"),
                       ("international", "MON100, HNGSNGBEES"), ("gold", "GOLDBEES"), ("gilt", "LTGILTBEES"),
                       ("liquid", "LIQUIDBEES")):
        n = 200_000
        stt = 0.00001 * n if kind == "equity" else 0.0
        stamp = 0.00015 * n
        ex = 0.0000297 * 2 * n + 0.000001 * 2 * n
        ex_gst = ex * 1.18
        tot = costs.etf_round_trip(n, kind)
        rows.append({"kind": kind, "ETFs": etfs, "STT (sale)": rs_(stt), "stamp duty (purchase)": rs_(stamp),
                     "exchange + SEBI + GST": f"Rs {ex_gst:,.2f}", "depository charge (sale)": f"Rs {tot - stt - stamp - ex_gst:.2f}",
                     "round trip": f"Rs {tot:,.2f}", "% of the trade": f"{tot / n * 100:.4f}%"})
    L.append(block("One row is one kind of Indian ETF, bought and later sold for Rs 2 lakh (one 20% slot of the test capital) at "
                   "The discount broker, from the new costs.etf_round_trip; every rate is sourced in its docstring.",
                   [("kind", "the cost kind"), ("ETFs", "which of row 68's ETFs it covers"),
                    ("STT (sale)", "securities transaction tax: 0.001% of the sale for equity-oriented funds only (NSE circular "
                                   "NSE/FATAX/73524, 31 March 2026); none on gold, gilt, liquid or foreign-share ETFs"),
                    ("stamp duty (purchase)", "0.015% of the purchase (the broker's published charges page)"),
                    ("exchange + SEBI + GST", "NSE 0.00297% and SEBI 0.0001% of each side, plus 18% GST on them (costs.py's equity "
                                              "rates)"),
                    ("depository charge (sale)", "Rs 20 + 18% GST per ETF per day sold (the broker's published charges page)"),
                    ("round trip", "the total, in rupees"), ("% of the trade", "the total as a share of Rs 2 lakh")],
                   rows,
                   "an ETF round trip costs about 0.035% of the money moved, a sixth of the 0.2222% share-delivery figure "
                   "(which carries 0.1% STT on both sides).",
                   "the depository charge is flat, so a small rebalancing trade pays proportionally more; the backtest charges a "
                   "full round trip on every rupee bought, small trades included. Bid-ask spreads are not included, and both broker "
                   "pages showed NSE's charge at 0.00307% on 2026-10-02 (Rs 0.40 more on Rs 2 lakh), left at costs.py's rate."))
    L.append("")
    L.append(para("Row 67's cost is the registered assumption of 0.05% of every dollar moved for liquid US ETFs at a zero-commission "
                  "broker (half the bid-ask plus slippage); this project has measured no US spread."))
    L.append("")
    # ---- data
    L.append("## Data, and the facts the design asked to confirm")
    L.append("")
    uf = us_facts()
    rows = [{"ticker": r["ticker"], "first trading day in yfinance": str(r["first trading day in yfinance"]),
             "dividends paid": r["dividends paid"], "splits": r["splits"],
             "days missing against SPY's calendar": r["days missing against SPY's calendar"]} for _, r in uf.iterrows()]
    L.append(block("One row is one US ETF downloaded from yfinance on 2026-10-02 into data/etf/us/ (daily OHLC; every price is "
                   "scaled by the split- and dividend-adjusted close).",
                   [("ticker", "the ETF"), ("first trading day in yfinance", "its first daily row"),
                    ("dividends paid", "dividend records in the file"), ("splits", "split records in the file"),
                    ("days missing against SPY's calendar", "sessions with no row after its start")],
                   rows,
                   "every ticker is complete from its start; IGOV (January 2009) sets RAAM's first usable month and FXY "
                   "(February 2007) sets AAM's, so the calibration could not cover the papers' first years.",
                   "the papers' early months used stand-in series they never name ('interpolations ... with consistent historical "
                   "series'); no rebuild can check those months."))
    L.append("")
    _, cal_ = india_panel(IN_LAST)[:2]
    w0 = cal_[(cal_ >= pd.Timestamp("2016-07-14")) & (cal_ <= pd.Timestamp(IN_LAST))]
    rows = []
    for s in INDIA + [IN_CASH]:
        e = load_eod2(s)
        sp = eod2_splits(s)
        rows.append({"ETF": s, "first day in eod2": str(e.index.min().date()),
                     "unit splits eod2 had not adjusted (fixed here)": ", ".join(f"1:{k} on {d.date()}" for d, k in sp) or "none",
                     "sessions with no trade, Jul 2016 to Aug 2026": int(len(w0.difference(e.index))),
                     "last dividend (Trendlyne)": LAST_DIVIDEND.get(s, "pays daily, reinvested as units")})
    L.append(block("One row is one Indian ETF from data/eod2_data/daily, the data the row registered.",
                   [("ETF", "the fund"), ("first day in eod2", "its first row"),
                    ("unit splits eod2 had not adjusted (fixed here)", "days the price fell 10x or 100x because units were split; "
                                                                       "every earlier price is divided by the split here"),
                    ("sessions with no trade, Jul 2016 to Aug 2026", "NIFTYBEES sessions with no row; the last price is carried over"),
                    ("last dividend (Trendlyne)", "its most recent dividend, from trendlyne.com's dividend pages (web source)")],
                   rows,
                   "eod2 had not adjusted seven ETF unit splits, contrary to its README, and none of the nine has paid a dividend "
                   "since 2012, so no dividend add-back was needed.",
                   "yfinance's .NS prices are split-adjusted but put each split one day late, and they miss the 2009-2012 "
                   "dividends that Trendlyne lists; so the row's own eod2 files were used, with the splits divided out."))
    L.append("")
    for t in [
        "LIQUIDBEES's price sat at Rs 1,000.00 from start to end (it pays its return as daily dividends reinvested as units), so the "
        "cash return is the Nifty 1D Rate index it tracks, fetched from niftyindices.com (daily, 2015 on) into "
        "data/etf/nifty_1d_rate_index.csv; the 6.5% fallback was not needed.",
        "STT is charged only on the sale of equity-oriented fund units (NSE circular NSE/FATAX/73524, row 2A); an equity-oriented fund "
        "must hold at least 65% in shares of listed Indian companies (Income-tax Act section 112A), so MON100 and HNGSNGBEES, "
        "which hold foreign shares, pay none, like the gold, gilt and liquid ETFs.",
        "LTGILTBEES has 205 sessions without a trade since July 2016, 185 of them in 2016-2017; every ETF sits on NIFTYBEES's "
        "sessions with the last price carried over, as registered. Its close of 16 March 2020 (+19% in a day, reversed the next "
        "day, 1,057 trades) is a real print in both eod2 and yfinance and was left in.",
        "The Salient Risk Parity Index, the papers' other benchmark, is not in yfinance's free data; it is dropped, not replaced, "
        "as registered.",
    ]:
        L.append(para("- " + t))
    L.append("")
    # ---- takeaways
    L.append("## The three things to take away")
    L.append("")
    L.append(para(f"1. The printed Sharpe ratios of 1.94 and 2.53 did not survive publication: run unchanged, the models made "
                  f"{pwR[0]:.2f} and {pwA[0]:.2f} the papers' own way, and after cost and cash they trailed their benchmarks."))
    L.append(para(f"2. Most of the shortfall is already there on the papers' own months ({iR['rebuild']:.2f} and {iA['rebuild']:.2f} "
                  f"rebuilt, against {iR['paper']:.2f} and {iA['paper']:.2f} printed for the same months): the printed returns "
                  "cannot be rebuilt from the papers' text as it stands."))
    L.append(para(f"3. On Indian ETFs the engine is a calmer NIFTYBEES, not a better one: a tied Sharpe ratio, a smaller worst fall, "
                  f"less money ({rs_(m_risk['per_year_test'])} against {rs_(n_all['per_year_test'])} a year on the test capital). It is not "
                  "an edge for the owner."))
    L.append("")
    text = "\n".join(L)
    path = RESULTS_DIR / f"{NAME}.md"
    path.write_text(text)
    from mclib import check_markdown
    probs = check_markdown(path)
    print(f"[saved {path.relative_to(ROOT)}]  markdown check: {'ok' if not probs else '; '.join(probs)}")
    if LONG:
        print("[paragraphs over 4 lines]", "; ".join(LONG))


# ----------------------------------------------------------------------------- stage data: section 8's facts
def us_facts() -> pd.DataFrame:
    spy_days = load_us(SPY).index
    rows = []
    for t in US_ALL:
        d = load_us(t)
        cal = spy_days[(spy_days >= d.index.min()) & (spy_days <= pd.Timestamp(US_LAST))]
        r = d["close"].pct_change()
        rows.append({"ticker": t, "first trading day in yfinance": d.index.min().date(),
                     "last day": d.index.max().date(), "trading days": len(d),
                     "dividends paid": int((d["div"] > 0).sum()), "splits": int((d["split"] > 0).sum()),
                     "days missing against SPY's calendar": int(len(cal.difference(d.index))),
                     "largest one-day move, %": round(float(r.abs().max() * 100), 1)})
    return pd.DataFrame(rows)


def india_facts() -> tuple:
    nb = load_eod2("NIFTYBEES").index
    rows, divs = [], []
    for s in INDIA + [IN_CASH]:
        e = load_eod2(s)
        span = nb[(nb >= e.index.min()) & (nb <= e.index.max())]
        move = e["close"].pct_change().abs()
        ns = load_ns(s) if (NS_DIR / f"{s}.csv").exists() else None
        match = np.nan
        if ns is not None:
            j = pd.concat([e["close"], ns["Close"]], axis=1, keys=["eod2", "yf"]).dropna()
            match = float(((j["eod2"] / j["yf"] - 1).abs() < 0.005).mean() * 100)
            for dt, v in ns.loc[ns["Dividends"] > 0, "Dividends"].items():
                divs.append({"ETF": s, "ex-date": dt.date(), "dividend, Rs a unit": round(float(v), 4),
                             "eod2 close the day before, Rs": round(float(e["close"].loc[:dt - pd.Timedelta(days=1)].iloc[-1]), 2)
                             if (e.index < dt).any() else np.nan})
        rows.append({"ETF": s, "first day in eod2": e.index.min().date(), "last day": e.index.max().date(),
                     "rows": len(e), "NIFTYBEES sessions in that span": len(span),
                     "sessions with no trade (price carried over)": int(len(span.difference(e.index))),
                     "largest one-day move, %": round(float(move.max() * 100), 1),
                     "days eod2 and yfinance closes agree within 0.5%, %": round(match, 1)})
    return pd.DataFrame(rows), pd.DataFrame(divs)


def stage_data(args):
    print("DOWNLOADS (cached files are kept; --refresh downloads again)")
    download_all(args.refresh)
    uf = us_facts()
    print("\nUS tickers:\n" + uf.to_string(index=False))
    inf, dv = india_facts()
    print("\nIndian ETFs (eod2 files):\n" + inf.to_string(index=False))
    print("\nDividends in yfinance's .NS records:\n" + (dv.to_string(index=False) if len(dv) else "none"))
    c = load_cash_index()
    if c is not None:
        print(f"\nNifty 1D Rate index: {len(c)} rows, {c.index.min().date()} to {c.index.max().date()}")
    liq = load_eod2(IN_CASH)
    print(f"LIQUIDBEES close: first {liq['close'].iloc[0]:.2f}, last {liq['close'].iloc[-1]:.2f} "
          f"(a price that stays near Rs 1,000 does not carry the return)")
    return uf, inf, dv


def stage_costs(args):
    """Row 68's cost: costs.etf_round_trip for a Rs 2 lakh trade (one 20% slot of the test capital) of each kind."""
    n = 200_000
    print(f"costs.etf_round_trip, buy and later sell Rs {n:,} at the discount broker:")
    for kind in ("equity", "international", "gold", "gilt", "liquid"):
        v = costs.etf_round_trip(n, kind)
        etfs = ", ".join(t for t, k in IN_KIND.items() if k == kind)
        print(f"  {kind:13s} Rs {v:7.2f} = {v / n * 100:.4f}%   ({etfs})")
    print(f"row 67 (US ETFs): {US_COST * 100:.2f}% of every dollar moved, a stated assumption (no US spread measured)")


def stage_calibrate(args):
    """Steps 1 and 2 on the papers' own months only. Refuses to overwrite a frozen file; re-running only checks it."""
    s1 = step1()
    print("STEP 1 (the lower band, VAW 2004-07 to 2017-11 against Chart 8's spells):")
    for k, v in s1.items():
        print(f"  {k}: {v}")
    s2 = {}
    for arm in ("RAAM", "AAM"):
        s2[arm] = step2(arm, s1["lower_band"])
        r = s2[arm]
        print(f"STEP 2 {arm}: first decision {r['first_decision']}, {r['months']} months; best correlation "
              f"{r['best_corr']:.3f}; chosen {r['chosen_by_rule']} ({r['chosen_corr']:.3f}); equal weights "
              f"{r['equal_corr']:.3f}; used {r['weights_used']} {r['label']}")
        for g in r["grid"][:8]:
            print(f"    {g['weights']}  {g['corr']:.4f}")
        s2[arm]["allocation_on_paper_date"] = printed_allocation(arm, s1["lower_band"], tuple(r["weights_used"]))
        s2[arm]["paper_printed_allocation"] = PRINTED_TABLES[arm]
        print(f"  allocation on the paper's date: rebuilt {s2[arm]['allocation_on_paper_date']}; "
              f"paper {PRINTED_TABLES[arm]}")
    block = {"step1": s1, "step2": s2, "clip": {"RAAM": RAAM_PAPER_END, "AAM": AAM_PAPER_END},
             "rule": "research/giordano-aam-raam.md section 7; frozen details F1-F14 in 67_giordano.py"}
    h = sha(block)
    if CAL_JSON.exists():
        old = json.loads(CAL_JSON.read_text())
        same = old.get("sha256") == h
        print(f"\n{CAL_JSON.name} already exists (frozen {old.get('created')}); this run "
              f"{'MATCHES it' if same else 'DIFFERS from it'}; the file is not touched.")
        return
    CAL_JSON.parent.mkdir(exist_ok=True)
    CAL_JSON.write_text(json.dumps({"calibration": block, "sha256": h,
                                    "created": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=1))
    print(f"\nwrote {CAL_JSON.relative_to(ROOT)}  sha256 {h}")


def stage_grade(args):
    cal = verify_calibration()["calibration"]           # refuses to run without the frozen file and its hash
    us = grade_us(cal)
    for arm in ("RAAM", "AAM"):
        frozen = cal["step2"][arm]["chosen_corr"] if cal["step2"][arm]["rebuilt"] else cal["step2"][arm]["equal_corr"]
        print(f"{arm}: calibration months recomputed on the full files, correlation {us[arm + ' recheck corr']:.6f} "
              f"(frozen {frozen:.6f})")
        r = us[arm]
        g = r["gate"]
        print(f"{arm} {r['window']} {r['months']} months vs {r['bench']}: Sharpe after cost {g['arm']:.3f} vs {g['bench']:.3f}, "
              f"difference {g['diff']:+.3f}, luck-wobble {g['wobble']:.3f}, {g['z']:+.2f} wobbles (JKM {g['jkm_z']:+.2f}); "
              f"PASS={r['pass']}")
        pw = r["paper_way"]
        print(f"   paper's way {pw[0]:.2f}, 95% range {pw[1]:.2f} to {pw[2]:.2f}; printed {r['printed']}")
        print(f"   vs {r['other']}: {r['vs_other']['diff']:+.3f} ({r['vs_other']['z']:+.2f} wobbles); delay: {r['delay']['diff']:+.3f}"
              f" ({r['delay']['z']:+.2f}); break-even {r['break_even']}; gap months {r['gap']}")
        print("   ", {k: round(v, 4) for k, v in r["sum_arm"].items()}, "\n   ", {k: round(v, 4) for k, v in r["sum_bench"].items()})
    ind = grade_india(cal)
    print(f"\nrow 68: cash = {ind['cash_source']}; first month {ind['first_month']}")
    for name in ("TRAIN", "TEST", "ALL"):
        r = ind[name]
        g = r["gate"]
        print(f"{name} {r['window']} {r['months']} months: Sharpe {g['arm']:.3f} vs NIFTYBEES {g['bench']:.3f}, diff {g['diff']:+.3f},"
              f" wobble {g['wobble']:.3f}, {g['z']:+.2f} (JKM {g['jkm_z']:+.2f}); vs equal {r['vs_equal']['diff']:+.3f}; "
              f"break-even {r['break_even']}")
        print("   ", {k: round(v, 4) for k, v in r["sum_model"].items()}, "\n   ", {k: round(v, 4) for k, v in r["sum_nifty"].items()})
    for k, v in ind["sizes"].items():
        print("  ", k, {a: round(b, 3) for a, b in v.items()})
    print("row 68 PASS =", ind["pass"])
    if args.save:
        write_report(cal, us, ind)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stage", required=True, choices=["data", "costs", "calibrate", "grade"])
    p.add_argument("--save", action="store_true", help="write results/67_giordano.md")
    p.add_argument("--refresh", action="store_true", help="download again even if the files exist")
    a = p.parse_args()
    {"data": stage_data, "costs": stage_costs, "calibrate": stage_calibrate, "grade": stage_grade}[a.stage](a)


if __name__ == "__main__":
    main()
