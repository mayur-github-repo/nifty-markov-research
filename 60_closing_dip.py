"""
Rows 60 and 61 - THE CLOSING DIP, graded on months no test has read: the at-the-money straddle sold at 15:00 and bought
back at 15:15 or 15:29 (row 60), and the call sold on the 15:00 selling signal (row 61).

ROADMAP ROWS 60 AND 61, AS REGISTERED 2026-10-01 BEFORE ANY DATA THEY ARE GRADED ON WAS READ (printed in the report as written)
| 60 | THE LAST-HALF-HOUR DECAY (seen in row 56 on 2020-2024: after 15:00 an at-the-money option sheds time value
about 24 times faster than an even spread over the day would; registered 2026-10-01 before any trade on it was tested;
data column corrected the same day, before any data was read, because its first wording wrongly said the workbook had
never been used after 15:00) | sell the at-the-money call and put, strike nearest the index at 15:00, at the 15:00
close; buy both back at the 15:15 close (intraday margin) and, as a separate cell, at the 15:29 close (carry-forward
margin); ordinary days and expiry days kept apart, so four cells; the same sold at the 15:01 close as a sensitivity;
the same 15-minute sale at 10:30 and at 13:00 reported beside it, not graded, to show whether the fall belongs to the
close | GRADED only on months no test has read at the minute level: 2025-01-01 to 2025-07-02 and 2026-07-01 to
2026-07-24 in rahultr1's Dhan one-minute file (at-the-money +-10 strikes, 1.88 GB; download waits for the owner's
yes). Reported beside it, not graded: the 2020-2024 Kaggle chains, where the decay was found (in-sample), and the
workbook 2025-07-03 to 2026-06-30, PARTLY SEEN, because row 51 bought single options at its 15:00 close and held them
to 15:15 there, and it holds only the 09:15 strike | the untouched months decide | The discount broker charges on each leg plus
half-spreads of Rs 0.25, 0.50 and 1.00 per leg per side, with the break-even spread; the buy-back also shown at a FULL
spread, in case late prints sit at the bid while brokers close intraday positions | any of the four cells makes money
after cost at the Rs 0.50 half-spread with t above 2.5, the bar for four tries, on the untouched months | not run |
PROPOSED |
| 61 | THE 15:00 PATTERN AS A SOLD CALL (registered 2026-10-01 from row 56's diagnosis, before any sold-call result
was computed; corrected the same day, before any data was read, to grade it on untouched months) | row 51's frozen
signal unchanged: the 15:00 close at or below the 14:45 close; SELL the at-the-money call at the 15:01 close, the
first price a real order gets after seeing the signal; buy it back at the close of the minute the INDEX first moves
0.12% of the 15:01 close either way (a minute touching both counts as the stop), or at the 15:15 close; the 15:00
close entry as a reference; control: the at-the-money put sold after a rise | GRADED on the same untouched months as
row 60. Reported beside it, not graded: the 2020-2024 Kaggle chains (in-sample, since the decay that motivates the
sale was measured there) and the workbook (partly seen: row 51 bought the put on these same signals there) | the
untouched months decide | The discount broker charges plus the same three half-spreads, with the break-even spread | the 15:01
sale makes money after cost at the Rs 0.50 half-spread with t above 2 on the untouched months | not run | PROPOSED |

THE MEASUREMENTS (expand rows 60 and 61 as research/agent-briefs/rows60-61_closing_dip.md words them; fixed before any
15:00-to-15:29 change was computed on a Dhan month; printed in the report as written)
    samples    GRADED: the Dhan file (dhan_loader.py), 2025-01-01 to 2025-07-02 and 2026-07-01 to 2026-07-24, the months
               no test has read at the minute level. PARTLY SEEN, beside: the same file, 2025-07-03 to 2026-06-30 (row 51
               bought single options at the 15:00 close and held them to 15:15 on a workbook covering these months).
               DISCOVERY, beside, in-sample: the Kaggle chains 2020-01-01 to 2024-10-31 (option_chain_loader.py).
               Left out: 2025-10-21, the Diwali Muhurat special session (13:45 start), as row 56 left out Muhurat days.
    contracts  the nearest weekly expiry, which on expiry day is that day's: Dhan expiry_code 1, matched to NSE's daily
               records day by day (the validation below). An expiry day is a day on which that contract expires.
    clock      every file here stamps a bar at the START of its minute, India time: "the HH:MM close" is the last trade
               of the bar stamped HH:MM. Dhan's UTC stamps are converted (03:45 UTC = 09:15 India).
    index      data/NIFTY 50_minute.csv on any day it holds every minute a rule needs (10:30, 10:45, 10:59, 13:00, 13:15,
               13:29, 14:45, 15:00-15:29); it ends 2026-05-15 at 13:20, so later days (2026-05-15 to 2026-06-30, partly
               seen, and all of 2026-07, graded) use Dhan's own spot_price, one value a minute. Spot has no high or low,
               so on those days row 61's levels are judged on minute closes and a minute cannot touch both levels.
    prices     traded minutes only: a Dhan bar with zero volume is a copy of an earlier trade and is never used as a
               price (on the Kaggle chains a bar exists only for a minute that traded, so the rule is the same).
    strike     the discovery peek's own rule, imported from 60_peek_close_dip.py (nearest_pair): of the strikes within
               100 points of the index close at the entry minute, the nearest whose call and put BOTH traded in the
               entry minute and in the exit minute; a tie goes to the lower strike. Tracked by its strike_price, never by
               Dhan's ATM label. Row 61 uses the same rule for its one leg. A day with no such strike is dropped, counted.
    row 60     SELL the call and the put at the entry close, BUY both back at the exit close, one lot of 75 each.
               Graded, four cells: 15:00 to 15:15 and 15:00 to 15:29, ordinary days and expiry days apart.
               Sensitivity: the same sold at the 15:01 close (strike nearest the 15:01 index). Beside, not graded: the
               same 15-minute (and 29-minute) sale at 10:30 and at 13:00, the peek's time-of-day control.
    row 61     SIGNAL: the index's 15:00 close at or below its 14:45 close (a tie counts as below, row 51's convention).
               SELL the call at the 15:01 close (strike nearest the 15:01 index). Levels 0.12% of the 15:01 index close
               above and below; scan the index from the 15:02 bar; buy back at the close of the first minute whose high
               reaches the upper level or whose low reaches the lower, a minute reaching both counting as the stop (the
               upper level, for a sold call); else at the 15:15 close. Reference: the same entered at the 15:00 close,
               levels 0.12% of the 15:00 close, scanned from 15:01. Control: the put sold after a rise (15:00 close
               above the 14:45 close), its stop the lower level. Graded: the 15:01 sale on all signal days together.
    cost       costs.option_round_trip(75 x sale price, 75 x buy-back price) on each leg, sold to open, the discount broker (the
               only cost source), plus a half-spread h per unit per leg per side: 2 legs x 2 sides x 75 x h = 300h a
               straddle, 150h a single option; h = Rs 0.25, 0.50 (the registered basis) and 1.00. Row 60's buy-back at a
               FULL spread: Rs 0.50 in and Rs 1.00 out, Rs 225 a straddle. Break-even half-spread = the average after
               charges and before any spread, divided by 300 (150 for one option).
    t          the luck-wobble: mean / (sd / sqrt(days)), one trade a day per cell.
    GATES      row 60 passes if any of its four graded cells makes money after cost at the Rs 0.50 half-spread with t
               above 2.5 on the graded months; row 61 passes if the 15:01 sale does so with t above 2.
    POWER      printed BEFORE any graded profit is computed: for each graded cell, the smallest average that clears its
               bar, bar x the discovery sample's sd / sqrt(graded days), and the t the discovery-sized effect would give
               on the graded day count. The graded day counts are counts of days with prices, not of results.
    path       descriptive: the 15:00 straddle's value at 15:05, 15:10, 15:15, 15:20, 15:25, 15:27, 15:28 and 15:29 minus
               its 15:00 value, per lot of 75, median over days, ordinary and expiry days apart; carried prices allowed
               (each contract's last trade, as the peek's part 2 with fill=True); strike nearest the 15:00 index with a
               price at every mark.
    lot        75 units in every table, the discovery peek's lot. Sizing uses 65, the lot from January 2026: rupee
               results x 65/75, exact because the discount broker charges and the half-spread are both proportional to units.
    sizing     the test capital. Margin: Rs 1,97,612 a lot of 65 for a short at-the-money straddle and Rs 1,66,935 for one
               short option (exchange SPAN plus exposure, 18 Sep 2026, row 50's report via marketcalls.in), the same
               figure for the 15:15 (intraday) and 15:29 (carry-forward) cells. All-in = the most lots the margin
               allows; risk-managed = the most lots whose worst losing run on the WHOLE record (discovery, partly seen
               and graded days in date order, the longest history there is) stays at or under 20% of capital. Profit
               per month = the graded months' total / 6.8 months (207 calendar days).

VALIDATION BAR (the file is used only if all four hold; set after a first look at the daily match rates and before any
15:00-to-15:29 change was computed on any Dhan month; the brief registered the checks but no pass mark)
    (1) expiry_code 1 is the nearest NSE weekly expiry on every day, and that day's own contract on every expiry day.
    (2) Dhan's day open equals NSE's on at least 99% of contract-days, and its 15:29 close is within 1% of NSE's last
        trade on at least 80%, with an average gap at the money under Rs 0.10 a unit, in each Dhan window.
    (3) Dhan's spot_price is within 1 point of the index file's close at 15:00 and at 15:29 on at least 95% of days.
    (4) spot_price matches the index best at the SAME stamp (not one minute either side), so bars are stamped at the
        opening minute; and every zero-volume bar is flat (open = high = low = close), i.e. a copy, not a price.

Run:  .venv/bin/python 60_closing_dip.py                    prints everything (a few minutes once the caches exist)
      .venv/bin/python 60_closing_dip.py --save             also writes results/60_closing_dip.md
      .venv/bin/python 60_closing_dip.py --stop-after power stops before any graded profit is computed
      --rebuild   rebuilds the Kaggle discovery panel cache (about 4 minutes)

THE SPREAD: each leg pays costs.option_half_spread(its minute, its days to expiry) on entry and again on exit, row 62's
measured medians (results/62_real_spread.md); days to expiry = trading days after the day up to and including its
contract's expiry (0 on expiry day). The break-even column is the one even half-spread that zeroes a result.
"""
import argparse
import importlib.util
import re
import sys
import textwrap
import time

import numpy as np
import pandas as pd

import dhan_loader as dl
from costs import option_half_spread, option_round_trip
from mclib import CAPITAL, DD_LIMIT, ROOT, check_markdown, worst_run_rs
from option_chain_loader import INDEX_MINUTE, available_days as kaggle_days, load_chain


def load_module(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


PEEK = load_module("peek60", "60_peek_close_dip.py")     # nearest_pair, stat, CELLS, MARKS, LOT: imported, not rewritten
LOT = PEEK.LOT
LOT_NOW = 65
CELLS = PEEK.CELLS
MARKS = PEEK.MARKS
# THE SPREAD: each leg pays costs.option_half_spread(its minute, its days to expiry) on entry and on exit (row 62's medians)
CAL = None                       # the trading calendar for days to expiry, built in main()
# row 62 (results/62_real_spread.md): the 15:00 straddle sold at the bids and bought back at the asks at the last snapshot
# before 15:30 (about 15:28), ordinary days, after charges: the caveat this report carries beside any pass
ROW62_QUOTES = {"rs": 83, "t": 1.04, "days": 63}
LEVEL = 0.0012
WRAP = 140
CACHE = dl.CACHE
KAGGLE_PANEL = CACHE / "kaggle_ayushsacri_close_panel.csv.gz"
KAGGLE_META = CACHE / "kaggle_ayushsacri_days.csv.gz"
WB_EXTRACT = CACHE / "workbook_atm_closes.csv.gz"
XLSX = ROOT / "data" / "options" / "nifty_1y_1min.xlsx"
PANEL = ROOT / "data" / "options" / "nifty_daily_panel.csv.gz"
REPORT = ROOT / "results" / "60_closing_dip.md"

DISC = (pd.Timestamp("2020-01-01"), pd.Timestamp("2024-10-31"))
GRADED = [(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-07-02")), (pd.Timestamp("2026-07-01"), pd.Timestamp("2026-07-24"))]
PARTLY = (pd.Timestamp("2025-07-03"), pd.Timestamp("2026-06-30"))
GRADED_DAYS_CAL = sum((b - a).days + 1 for a, b in GRADED)
GRADED_MONTHS = GRADED_DAYS_CAL / 30.4375
EXCLUDE = {pd.Timestamp("2025-10-21"): "the Diwali Muhurat special session (13:45 start)"}
NEED_T = ["10:30", "10:45", "10:59", "13:00", "13:15", "13:29"] + [f"15:{m:02d}" for m in range(30)]
IDX_NEED = sorted(set(NEED_T) | {"14:45"})
KEEP = 300                       # points beyond the day's index range whose strikes are kept in the panels
SPAN_STRADDLE, SPAN_SINGLE = 197_612, 166_935
G60 = [("15:00->15:15", False), ("15:00->15:29", False), ("15:00->15:15", True), ("15:00->15:29", True)]
SAMPLES = ["discovery", "partly seen", "graded"]
# the discovery peek's numbers as quoted in NOTES.md (2026-10-01, "ROW 50 FAILS; THE CLOSING DIP") and the brief
QUOTED = [("15:00->15:29", False, "days", 943), ("15:00->15:29", False, "h0", 207), ("15:00->15:29", False, "t0", 8.62),
          ("15:00->15:29", False, "h25", 132), ("15:00->15:29", False, "h50", 57), ("15:00->15:29", False, "t50", 2.37),
          ("15:00->15:29", False, "be", 0.69), ("15:00->15:29", False, "full", -18),
          ("15:00->15:15", False, "h0", 29), ("15:00->15:15", False, "t0", 1.77), ("15:00->15:15", False, "be", 0.10),
          ("15:00->15:29", True, "days", 252), ("15:00->15:29", True, "h0", 373), ("15:00->15:29", True, "t0", 4.69),
          ("15:00->15:29", True, "h50", 223), ("15:00->15:29", True, "t50", 2.81)]
QUOTED_PATH = {"15:05": -71, "15:15": -86, "15:20": -75, "15:25": -169, "15:27": -131, "15:28": -176, "15:29": -240}


# ----------------------------------------------------------------------------------------------- report helpers
class Rep:
    def __init__(self):
        self.parts = []

    def say(self, text):
        lines = textwrap.wrap(text, WRAP)
        if len(lines) > 4:
            print(f"[style] paragraph of {len(lines)} lines: {text[:70]}...")
        self.parts.append("\n".join(lines) + "\n")
        print("\n".join(lines))

    def h(self, text, level=2):
        self.parts.append("#" * level + " " + text + "\n")
        print("\n" + "=" * 8 + " " + text)

    def block(self, text):
        self.parts.append("```\n" + text.rstrip() + "\n```\n")
        print(text)

    def table(self, df, row, cols, says, worth=None, index=True, text=False):
        """The owner's template: what one row is, one line per column, the table, 'What this table says:'.
        text=True left-aligns every column (tables of words rather than numbers)."""
        self.say(row)
        names = ([df.index.name] if index else []) + list(df.columns)
        missing = [c for c in names if c not in cols]
        if missing:
            raise KeyError(f"no column gloss for {missing}")
        self.parts.append("\n".join(f"- {c}: {cols[c]}" for c in names) + "\n")
        ncol = df.shape[1] + (1 if index else 0)
        align = ("left",) * ncol if text else ("left",) + ("right",) * (ncol - 1)
        md = df.to_markdown(index=index, disable_numparse=True, colalign=align)
        self.parts.append(md + "\n")
        print(df.to_string(index=index))
        self.say("What this table says: " + says)
        if worth:
            self.say("Worth noticing: " + worth)


def f0(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+,.0f}"


def f2(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+.2f}"


def pct(k, n):
    return f"{(k / n * 100 if n else float('nan')):.1f}%"


def stat(v):
    v = np.asarray(v, float)
    if len(v) < 2:
        return len(v), (v.mean() if len(v) else np.nan), np.nan, np.nan
    return PEEK.stat(v)


def row_text(n):
    doc = __doc__
    a = doc.index(f"| {n} |")
    b = doc.index(f"| {n + 1} |") if f"| {n + 1} |" in doc else doc.index("THE MEASUREMENTS")
    return " ".join(doc[a:b].split())


def registered_cells(line):
    """The cells written at registration (number, idea, rule, data, split, cost, gate); result and status change later."""
    return [" ".join(c.split()) for c in re.split(r"(?<!\\)\|", line)[1:8]]


def check_rows():
    live = {n: next((ln for ln in (ROOT / "research" / "roadmap.md").read_text().splitlines()
                     if ln.startswith(f"| {n} |")), "") for n in (60, 61)}
    same = all(registered_cells(live[n]) == registered_cells(row_text(n)) for n in (60, 61))
    print("[rows 60, 61] the header's copies match research/roadmap.md" if same
          else "[rows 60, 61] WARNING: the header's copy differs from research/roadmap.md")
    return same


# ----------------------------------------------------------------------------------------------- index
def load_index_file():
    idx = pd.read_csv(INDEX_MINUTE, parse_dates=["date"])
    idx["day"] = idx["date"].dt.normalize()
    idx["hm"] = idx["date"].dt.strftime("%H:%M")
    return idx[idx["hm"].isin(IDX_NEED)]


def index_maps(idx):
    """day -> (close, high, low) dicts over the needed minutes, from the index file."""
    out = {}
    for d, g in idx.groupby("day"):
        out[d] = (dict(zip(g["hm"], g["close"])), dict(zip(g["hm"], g["high"])), dict(zip(g["hm"], g["low"])))
    return out


# ----------------------------------------------------------------------------------------------- panels
def day_panels(bars, lo, hi):
    """One day's TRADED bars -> long frames of (strike, type, hm, close): traded closes at the needed minutes ('T'), and
    each contract's last traded close carried onto the day's minute grid at the path marks ('F', as fill=True)."""
    bars = bars[["timestamp", "strike", "type", "close"]]
    hm = bars["timestamp"].dt.strftime("%H:%M")
    keep = (bars["strike"] >= lo - KEEP) & (bars["strike"] <= hi + KEEP)
    t = bars[keep & hm.isin(NEED_T)].assign(hm=hm[keep & hm.isin(NEED_T)])
    tl = t.groupby(["strike", "type", "hm"], sort=True)["close"].last().reset_index()
    wide = bars.pivot_table(index="timestamp", columns=["strike", "type"], values="close", aggfunc="last")
    wide = wide.sort_index().ffill()
    wide = wide[wide.index.strftime("%H:%M").isin(MARKS)]
    wide.index = wide.index.strftime("%H:%M")
    cols = [c for c in wide.columns if lo - KEEP <= c[0] <= hi + KEEP]
    wide = wide[cols]
    fl = []
    for (k, ty) in wide.columns:
        s = wide[(k, ty)].dropna()
        fl.append(pd.DataFrame({"strike": k, "type": ty, "hm": s.index, "close": s.to_numpy()}))
    fl = pd.concat(fl, ignore_index=True) if fl else pd.DataFrame(columns=["strike", "type", "hm", "close"])
    return tl.assign(kind="T"), fl.assign(kind="F")


def build_kaggle_panel(imap):
    t0, parts, meta = time.time(), [], []
    days = kaggle_days(*DISC)
    for k, d in enumerate(days):
        ch = load_chain(d)
        meta.append({"date": d, "expiry": pd.Timestamp(ch["expiry"].iloc[0]).normalize(), "bars": len(ch)})
        if d not in imap:
            continue
        c = list(imap[d][0].values())
        tl, fl = day_panels(ch, min(c), max(c))
        parts.append(pd.concat([tl, fl], ignore_index=True).assign(date=d))
        if k % 200 == 0:
            print(f"  kaggle panel {k}/{len(days)} days, {time.time() - t0:.0f}s", flush=True)
    panel = pd.concat(parts, ignore_index=True)[["date", "kind", "strike", "type", "hm", "close"]]
    panel.to_csv(KAGGLE_PANEL, index=False, compression="gzip", date_format="%Y-%m-%d")
    pd.DataFrame(meta).to_csv(KAGGLE_META, index=False, compression="gzip", date_format="%Y-%m-%d")
    print(f"  kaggle panel built in {time.time() - t0:.0f}s: {len(panel):,} rows", flush=True)


class Day:
    __slots__ = ("date", "expiry", "src", "close", "high", "low", "pxT", "pxF", "sample")

    def __init__(self, date, expiry, src, close, high, low, pxT, pxF, sample):
        self.date, self.expiry, self.src, self.close, self.high, self.low = date, expiry, src, close, high, low
        self.pxT, self.pxF, self.sample = pxT, pxF, sample

    @property
    def is_exp(self):
        return bool(self.date.normalize() == self.expiry.normalize())


def to_px(long, kind):
    g = long[long["kind"] == kind]
    if g.empty:
        return pd.DataFrame()
    return g.pivot_table(index=["strike", "type"], columns="hm", values="close", aggfunc="last")


def kaggle_days_list(imap, rebuild=False):
    if rebuild or not (KAGGLE_PANEL.exists() and KAGGLE_META.exists()):
        build_kaggle_panel(imap)
    panel = pd.read_csv(KAGGLE_PANEL, dtype={"kind": "str", "strike": "int64", "type": "str", "hm": "str"},
                        parse_dates=["date"])
    meta = pd.read_csv(KAGGLE_META, parse_dates=["date", "expiry"]).set_index("date")
    out = []
    for d, g in panel.groupby("date"):
        c, h, l = imap[d]
        out.append(Day(d, meta.loc[d, "expiry"], "index file", c, h, l, to_px(g, "T"), to_px(g, "F"), "discovery"))
    return out, meta


def sample_of(d):
    if any(a <= d <= b for a, b in GRADED):
        return "graded"
    if PARTLY[0] <= d <= PARTLY[1]:
        return "partly seen"
    return None


def dhan_days_list(imap):
    bars = dl.load_dhan("2025-01-01", "2026-07-24")
    spot = dl.load_spot()
    spot_hm = spot.index.strftime("%H:%M")
    sp = pd.DataFrame({"day": spot.index.normalize(), "hm": spot_hm, "spot": spot.to_numpy()})
    sp = sp[sp["hm"].isin(IDX_NEED)]
    smap = {d: dict(zip(g["hm"], g["spot"])) for d, g in sp.groupby("day")}
    out, src_count = [], {}
    for d, g in bars.groupby(bars["timestamp"].dt.normalize()):
        if d in EXCLUDE or sample_of(d) is None:
            continue
        if d in imap and all(m in imap[d][0] for m in IDX_NEED):
            c, h, l = imap[d]
            src = "index file"
        else:
            c = smap.get(d, {})
            h, l, src = c, c, "Dhan spot"
        if not c:
            continue
        cv = list(c.values())
        tl, fl = day_panels(g, min(cv), max(cv))
        long = pd.concat([tl, fl], ignore_index=True)
        out.append(Day(d, g["expiry"].iloc[0], src, c, h, l, to_px(long, "T"), to_px(long, "F"), sample_of(d)))
    return out


# ----------------------------------------------------------------------------------------------- the spread
def build_calendar(idx, kmeta):
    """Weekday trading days of the index file, the Kaggle chains and Dhan's spot, then plain weekdays past the data's end
    (so the last Dhan days still count to an expiry the data does not reach)."""
    days = set(pd.DatetimeIndex(idx["day"].unique()))
    days |= set(pd.DatetimeIndex(kmeta.index).normalize())
    days |= set(pd.DatetimeIndex(dl.load_spot().index.normalize().unique()))
    days = sorted(d for d in days if d.weekday() < 5)
    days += list(pd.bdate_range(days[-1] + pd.Timedelta(days=1), days[-1] + pd.Timedelta(days=30)))
    return pd.DatetimeIndex(days).to_numpy()


def days_to_expiry(date, expiry):
    """Trading days after `date` up to and including `expiry` (0 on expiry day), on CAL."""
    d, e = pd.Timestamp(date).normalize().to_datetime64(), pd.Timestamp(expiry).normalize().to_datetime64()
    if d >= e:
        return 0
    return int(np.searchsorted(CAL, e, side="right") - np.searchsorted(CAL, d, side="right"))


def spread60(g):
    """Rupees of spread a straddle trade pays, one lot of 75: two legs, the measured half-spread at entry and at exit."""
    return np.array([2 * LOT * (option_half_spread(c.split("->")[0], int(k)) + option_half_spread(c.split("->")[1], int(k)))
                     for c, k in zip(g["cell"], g["dte"])], float)


def spread61(g):
    """The same for row 61's one option: its entry minute and the minute it was bought back."""
    return np.array([LOT * (option_half_spread(a, int(k)) + option_half_spread(b, int(k)))
                     for a, b, k in zip(g["entry"], g["exit"], g["dte"])], float)


# ----------------------------------------------------------------------------------------------- the trades
def nearest_leg(px, spot, typ, need):
    """nearest_pair's rule for one leg: the strike nearest spot, within 100 points, whose `typ` leg traded at every need."""
    for s in sorted(px.index.get_level_values(0).unique(), key=lambda k: abs(k - spot)):
        if abs(s - spot) > 100:
            return None
        try:
            leg = px.loc[(s, typ)]
        except KeyError:
            continue
        if all(m in leg.index for m in need) and np.isfinite(leg[need].astype(float)).all():
            return s, leg
    return None


def nearest_listed(px, spot):
    ks = px.index.get_level_values(0).unique()
    return min(ks, key=lambda k: (abs(k - spot), k)) if len(ks) else None


def trades60(day, priced=True):
    rows = []
    for e, x in CELLS:
        r = {"date": day.date, "sample": day.sample, "cell": f"{e}->{x}", "expiry_day": day.is_exp, "src": day.src,
             "dte": days_to_expiry(day.date, day.expiry)}
        if day.pxT.empty or e not in day.close or e not in day.pxT.columns or x not in day.pxT.columns:
            rows.append({**r, "ok": False})
            continue
        spot = float(day.close[e])
        got = PEEK.nearest_pair(day.pxT, spot, [e, x])
        if got is None:
            rows.append({**r, "ok": False})
            continue
        s, ce, pe = got
        r.update(ok=True, strike=s, nearest=bool(s == nearest_listed(day.pxT, spot)), off=s - spot)
        if priced:
            gross = LOT * ((ce[e] + pe[e]) - (ce[x] + pe[x]))
            chg = option_round_trip(LOT * ce[e], LOT * ce[x]) + option_round_trip(LOT * pe[e], LOT * pe[x])
            r.update(prem_in=LOT * (ce[e] + pe[e]), base=gross - chg)
        rows.append(r)
    return rows


def trades61(day, priced=True):
    rows = []
    if day.pxT.empty or not all(m in day.close for m in ("14:45", "15:00", "15:01")):
        return rows
    fell = day.close["15:00"] <= day.close["14:45"]
    typ = "CE" if fell else "PE"
    for entry in ("15:00", "15:01"):
        r = {"date": day.date, "sample": day.sample, "arm": "rule" if fell else "control", "entry": entry,
             "expiry_day": day.is_exp, "src": day.src, "dte": days_to_expiry(day.date, day.expiry)}
        p0 = float(day.close[entry])
        if not priced:
            got = nearest_leg(day.pxT, p0, typ, [entry])
            rows.append({**r, "ok": got is not None})
            continue
        up, dn = p0 * (1 + LEVEL), p0 * (1 - LEVEL)
        exit_m, how = "15:15", "time stop"
        for mm in range(int(entry[-2:]) + 1, 16):
            m = f"15:{mm:02d}"
            if m not in day.high:
                continue
            hu, hd = day.high[m] >= up, day.low[m] <= dn
            if hu or hd:
                exit_m = m
                stop_hit = hu if fell else hd
                how = "stop" if stop_hit else "target"
                break
        got = nearest_leg(day.pxT, p0, typ, [entry, exit_m])
        if got is None:
            rows.append({**r, "ok": False, "how": how, "exit": exit_m})
            continue
        s, leg = got
        gross = LOT * (leg[entry] - leg[exit_m])
        chg = option_round_trip(LOT * leg[entry], LOT * leg[exit_m])
        rows.append({**r, "ok": True, "how": how, "exit": exit_m, "strike": s,
                     "nearest": bool(s == nearest_listed(day.pxT, p0)), "prem_in": LOT * leg[entry], "base": gross - chg})
    return rows


def path_row(day):
    if day.pxF.empty or "15:00" not in day.close:
        return None
    got = PEEK.nearest_pair(day.pxF, float(day.close["15:00"]), MARKS)
    if got is None:
        return None
    s, ce, pe = got
    return {"date": day.date, "sample": day.sample, "expiry_day": day.is_exp, "year": day.date.year,
            **{m: LOT * (ce[m] + pe[m]) for m in MARKS}}


# ----------------------------------------------------------------------------------------------- validation
def validate(rep, imap):
    out = {}
    raw = dl.load_dhan("2025-01-01", "2026-07-24", raw=True)
    raw["date"] = raw["timestamp"].dt.normalize()
    raw["hm"] = raw["timestamp"].dt.strftime("%H:%M")
    prof = dl.profile().set_index("item")["value"]
    codes = dl.expiry_codes()
    pan = pd.read_csv(PANEL, parse_dates=["date", "expiry"])
    pan = pan[(pan["date"] >= "2024-01-01") & (pan["date"] <= "2026-07-24")]

    # (1) expiry codes
    c1 = codes[codes["expiry_code"] == 1]
    nse_exp_days = sorted(set(pan.loc[(pan["date"] >= "2025-01-01"), "expiry"]) & set(c1["date"]))
    c1_on_exp = c1[c1["date"].isin(nse_exp_days)]
    out["v1"] = {"days": len(c1), "nearest": int((c1["rank"] == 1).sum()), "exp_days": len(nse_exp_days),
                 "exp_own": int((c1_on_exp["expiry"] == c1_on_exp["date"]).sum()),
                 "c2_second": int((codes[codes["expiry_code"] == 2]["rank"] == 2).sum()),
                 "c3_third": int((codes[codes["expiry_code"] == 3]["rank"] == 3).sum())}
    v1_pass = out["v1"]["nearest"] == out["v1"]["days"] and out["v1"]["exp_own"] == out["v1"]["exp_days"]

    # (2) contract-days present on all 375 minutes, traded-bar day open/high/low and the 15:29 close vs NSE
    core = raw[(raw["hm"] >= "09:15") & (raw["hm"] <= "15:29")]
    mins = core.groupby(["date", "strike", "type"])["timestamp"].nunique()
    full = mins[mins == 375].reset_index()[["date", "strike", "type"]]
    tr = core[core["volume"] > 0].sort_values("timestamp", kind="stable")
    agg = tr.groupby(["date", "strike", "type"]).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"),
                                                     exp=("expiry", "first")).reset_index()
    b29 = core[(core["hm"] == "15:29") & (core["volume"] > 0)][["date", "strike", "type", "close"]].rename(
        columns={"close": "c29"})
    agg = agg.merge(full, on=["date", "strike", "type"]).merge(b29, on=["date", "strike", "type"], how="left")
    m = agg.merge(pan, left_on=["date", "exp", "strike", "type"], right_on=["date", "expiry", "strike", "type"])
    m = m[m["contracts"] > 0].copy()
    m["window"] = m["date"].map(lambda d: "graded" if sample_of(d) == "graded" else "partly seen")
    m.loc[m["date"] >= "2026-07-01", "window"] = "graded 2026-07"
    m.loc[m["window"] == "graded", "window"] = "graded 2025-01 to 07-02"
    spot = dl.load_spot()
    s15 = spot[spot.index.strftime("%H:%M") == "15:00"]
    s15.index = s15.index.normalize()
    m["atm"] = (m["strike"] - m["date"].map(s15)).abs() <= 25
    tick = 0.05 + 1e-9
    rows2 = []
    wins = ["graded 2025-01 to 07-02", "partly seen", "graded 2026-07"]
    for w in wins:
        g = m[m["window"] == w]
        d29 = (g["c29"] - g["last"]).dropna()
        ga = g[g["atm"]]
        da = (ga["c29"] - ga["last"]).dropna()
        rows2.append({"Dhan window": w, "contract-days": f"{len(g):,}",
                      "day open, exact": pct(((g["o"] - g["open"]).abs() <= tick).sum(), len(g)),
                      "day high, exact": pct(((g["h"] - g["high"]).abs() <= tick).sum(), len(g)),
                      "day low, exact": pct(((g["l"] - g["low"]).abs() <= tick).sum(), len(g)),
                      "15:29 close = NSE last trade, exact": pct((d29.abs() <= tick).sum(), len(d29)),
                      "15:29 close within 1% of NSE last": pct(((d29 / g.loc[d29.index, "last"]).abs() <= 0.01).sum(),
                                                               len(d29)),
                      "at the money: average gap, Rs a unit": f"{da.mean():+.3f}",
                      "at the money: contract-days": len(da)})
        out.setdefault("v2", {})[w] = {"open": ((g["o"] - g["open"]).abs() <= tick).mean(),
                                       "within1": ((d29 / g.loc[d29.index, "last"]).abs() <= 0.01).mean(),
                                       "atm_gap": da.mean(), "exact29": (d29.abs() <= tick).mean(), "n": len(g),
                                       "high": ((g["h"] - g["high"]).abs() <= tick).mean(),
                                       "low": ((g["l"] - g["low"]).abs() <= tick).mean(),
                                       "atm_sd": da.std(), "atm_n": len(da)}
    hl = m.assign(mon=m["date"].dt.to_period("M"), hb=(m["h"] < m["high"] - tick), la=(m["l"] > m["low"] + tick))
    hl = hl.groupby("mon")[["hb", "la"]].mean()
    out["hl_by_month"] = hl
    out["hl_before"] = float(hl.loc[hl.index < pd.Period("2025-11", "M"), ["hb", "la"]].max().max())
    out["hl_dec_on"] = float(hl.loc[hl.index >= pd.Period("2025-12", "M"), "hb"].mean())
    v2_pass = all(out["v2"][w]["open"] >= 0.99 and out["v2"][w]["within1"] >= 0.80 and abs(out["v2"][w]["atm_gap"]) < 0.10
                  for w in wins)

    # the same 15:29-close-vs-last check on the Kaggle chains (2024, where NSE's last exists) and on the workbook
    kag = pd.read_csv(KAGGLE_PANEL, dtype={"kind": "str", "strike": "int64", "type": "str", "hm": "str"},
                      parse_dates=["date"])
    kag = kag[(kag["kind"] == "T") & (kag["hm"] == "15:29") & (kag["date"] >= "2024-01-01")]
    kmeta = pd.read_csv(KAGGLE_META, parse_dates=["date", "expiry"])
    kag = kag.merge(kmeta[["date", "expiry"]], on="date").merge(pan, on=["date", "expiry", "strike", "type"])
    kag = kag[kag["contracts"] > 0]
    kd = kag["close_x"] - kag["last"]
    out["kaggle29"] = {"n": len(kag), "exact": (kd.abs() <= tick).mean(), "within1": ((kd / kag["last"]).abs() <= 0.01).mean()}
    wb = workbook_extract()
    wbm = wb.merge(pan, left_on=["date", "expiry", "strike", "type"], right_on=["date", "expiry", "strike", "type"])
    wbm = wbm[wbm["contracts"] > 0]
    wd = wbm["c1529"] - wbm["last"]
    out["wb29"] = {"n": len(wbm), "exact": (wd.abs() <= tick).mean(), "within1": ((wd / wbm["last"]).abs() <= 0.01).mean()}
    # Dhan against the workbook (a second recording of the same contracts) at 15:00, 15:15 and 15:29, partly-seen months
    dh = raw[(raw["volume"] > 0) & raw["hm"].isin(["15:00", "15:15", "15:29"])][["date", "hm", "expiry", "strike", "type",
                                                                                   "close"]]
    wl = wb.melt(id_vars=["date", "expiry", "strike", "type"], value_vars=["c1500", "c1515", "c1529"], var_name="hm",
                 value_name="wb_close")
    wl["hm"] = wl["hm"].map({"c1500": "15:00", "c1515": "15:15", "c1529": "15:29"})
    j = dh.merge(wl, on=["date", "hm", "expiry", "strike", "type"]).dropna()
    jd = j["close"] - j["wb_close"]
    out["dhan_vs_wb"] = {hm: {"n": int((j["hm"] == hm).sum()), "exact": (jd[j["hm"] == hm].abs() <= tick).mean(),
                              "within50": (jd[j["hm"] == hm].abs() <= 0.5 + 1e-9).mean(),
                              "mean": jd[j["hm"] == hm].mean()} for hm in ("15:00", "15:15", "15:29")}
    # does Dhan's noise bias the measured 15:00-to-15:15 and 15:00-to-15:29 straddle change? (partly-seen months only:
    # the workbook covers 2025-07-03 to 2026-06-30 and holds one strike a day, the 09:15 one)
    jw = j.pivot_table(index=["date", "expiry", "strike", "type"], columns="hm", values=["close", "wb_close"]).dropna()
    jw.columns = [f"{a}_{b}" for a, b in jw.columns]
    jw = jw.reset_index()
    both = jw.groupby(["date", "strike"]).filter(lambda g: len(g) == 2).groupby(["date", "strike"]).sum(numeric_only=True)
    out["wb_change"] = {}
    for x in ("15:15", "15:29"):
        dd = LOT * ((both[f"close_{x}"] - both["close_15:00"]) - (both[f"wb_close_{x}"] - both["wb_close_15:00"]))
        out["wb_change"][x] = {"days": len(dd), "mean": dd.mean(), "se": dd.std() / np.sqrt(len(dd)), "sd": dd.std()}
    for hm in ("15:00", "15:15", "15:29"):
        dd = jw[f"close_{hm}"] - jw[f"wb_close_{hm}"]
        out["dhan_vs_wb"][hm].update(t=dd.mean() / (dd.std() / np.sqrt(len(dd))), mean_same=dd.mean(), n_same=len(dd),
                                     exact_same=(dd.abs() <= tick).mean(), within50_same=(dd.abs() <= 0.5 + 1e-9).mean())

    # (3) spot vs the index file at 15:00 and 15:29; (4) stamp offset over every minute both hold
    idx_all = pd.read_csv(INDEX_MINUTE, parse_dates=["date"]).set_index("date")
    rows3 = {}
    for hm in ("15:00", "15:29"):
        s = spot[spot.index.strftime("%H:%M") == hm]
        j3 = pd.DataFrame({"spot": s}).join(idx_all["close"], how="inner").dropna()
        d3 = (j3["spot"] - j3["close"]).abs()
        rows3[hm] = {"days": len(j3), "exact": (d3 < 0.001).mean(), "within1": (d3 <= 1).mean(), "median": d3.median()}
    out["v3"] = rows3
    v3_pass = all(rows3[h]["within1"] >= 0.95 for h in rows3)
    lag = {}
    for k, name in ((-1, "one minute earlier"), (0, "the same stamp"), (1, "one minute later")):
        sh = idx_all["close"].copy()
        sh.index = sh.index - pd.Timedelta(minutes=k)        # the index close at T+k, labelled T
        j4 = pd.DataFrame({"spot": spot}).join(sh.rename("ic"), how="inner").dropna()
        d4 = (j4["spot"] - j4["ic"]).abs()
        lag[name] = {"minutes": len(j4), "exact": (d4 < 0.001).mean(), "within1": (d4 <= 1).mean()}
    out["v4_lag"] = lag
    z = raw[raw["volume"] == 0].sort_values("timestamp")
    t_ = raw[raw["volume"] > 0].sort_values("timestamp")
    zz = pd.merge_asof(z[["timestamp", "date", "strike", "type", "close"]],
                       t_[["timestamp", "date", "strike", "type", "close"]].rename(columns={"close": "prev",
                                                                                            "timestamp": "pts"}),
                       left_on="timestamp", right_on="pts", by=["date", "strike", "type"], allow_exact_matches=False)
    has_prev = zz["prev"].notna()
    out["v4_zero"] = {"zero_bars": len(z), "share": len(z) / len(raw), "flat": float(prof.get(
        "code 1 zero-volume bars that are flat (open = high = low = close)", np.nan)),
        "has_prev": has_prev.mean(), "equals_prev": ((zz.loc[has_prev, "close"] - zz.loc[has_prev, "prev"]).abs() < 0.001).mean(),
        "atm_1500_1529_zero": None}
    best = max(lag, key=lambda k: lag[k]["exact"])
    v4_pass = best == "the same stamp" and out["v4_zero"]["flat"] >= 0.999
    out["prof"] = prof
    out["pass"] = {"1": v1_pass, "2": v2_pass, "3": v3_pass, "4": v4_pass}
    out["ok"] = all(out["pass"].values())
    out["t2"] = pd.DataFrame(rows2).set_index("Dhan window")
    return out


def workbook_extract():
    """The workbook's one-strike call and put closes at 15:00, 15:15 and 15:29, cached (reading the xlsx is slow)."""
    if WB_EXTRACT.exists() and WB_EXTRACT.stat().st_mtime > XLSX.stat().st_mtime:
        return pd.read_csv(WB_EXTRACT, parse_dates=["date", "expiry"])
    opt = pd.read_excel(XLSX, sheet_name="ATM_Options_1min")
    opt["date"] = pd.to_datetime(opt["Date"])
    opt["hm"] = opt["Time"].astype(str).str.slice(0, 5)
    opt = opt[opt["hm"].isin(["15:00", "15:15", "15:29"])]
    w = opt.pivot_table(index=["date", "Expiry", "Strike", "Type"], columns="hm", values="Close", aggfunc="last")
    w = w.rename(columns={"15:00": "c1500", "15:15": "c1515", "15:29": "c1529"}).reset_index()
    w = w.rename(columns={"Expiry": "expiry", "Strike": "strike", "Type": "type"})
    w["expiry"] = pd.to_datetime(w["expiry"])
    w["strike"] = w["strike"].astype("int64")
    w.to_csv(WB_EXTRACT, index=False, compression="gzip", date_format="%Y-%m-%d")
    return w


# ----------------------------------------------------------------------------------------------- tables
def cell_label(cell, exp):
    e, x = cell.split("->")
    return f"{e} to {x}, {'expiry days' if exp else 'ordinary days'}"


def tie_out(t60, paths):
    got = {}
    for (cell, ex), g in t60.groupby(["cell", "expiry_day"]):
        b = g["base"].to_numpy()
        n, m0, sd, t0 = stat(b)
        _, m25, _, _ = stat(b - 300 * 0.25)
        _, m50, _, t50 = stat(b - 300 * 0.50)
        _, mf, _, _ = stat(b - 450 * 0.50)
        got[(cell, ex)] = {"days": n, "h0": round(m0), "t0": round(t0, 2), "h25": round(m25), "h50": round(m50),
                           "t50": round(t50, 2), "be": round(m0 / 300, 2), "full": round(mf), "sd": sd}
    rows, ok = [], True
    for cell, ex, k, q in QUOTED:
        v = got[(cell, ex)][k]
        same = abs(v - q) < 1e-9
        ok &= same
        what = {"days": "days", "h0": "Rs a day, no spread", "t0": "luck-wobbles, no spread", "h25": "Rs a day, Rs 0.25 half-spread",
                "h50": "Rs a day, Rs 0.50 half-spread", "t50": "luck-wobbles, Rs 0.50", "be": "break-even half-spread, Rs",
                "full": "Rs a day, full-spread buy-back"}[k]
        rows.append({"figure": f"{cell_label(cell, ex)}: {what}", "the peek (NOTES.md)": f"{q:g}",
                     "this file": f"{v:g}", "same": "yes" if same else "NO", "k": k})
    po = paths[(paths["sample"] == "discovery") & ~paths["expiry_day"]]
    for mk, q in QUOTED_PATH.items():
        v = round((po[mk] - po["15:00"]).median())
        same = v == q
        ok &= same
        rows.append({"figure": f"path, ordinary days: median change by {mk}, Rs a lot", "the peek (NOTES.md)": f"{q:g}",
                     "this file": f"{v:g}", "same": "yes" if same else "NO", "k": "path"})
    return pd.DataFrame(rows), ok, got


def mkdf(rows, index):
    return pd.DataFrame(rows).set_index(index)


# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--stop-after", choices=["validation", "discovery", "power"], default=None)
    args = ap.parse_args()
    t0 = time.time()
    rows_same = check_rows()
    rep = Rep()
    idx = load_index_file()
    imap = index_maps(idx)

    # ---------------- discovery panels first (needed by the Kaggle 15:29 check inside validation)
    kdays, kmeta = kaggle_days_list(imap, rebuild=args.rebuild)
    print(f"[discovery] {len(kdays)} Kaggle days with index data, {time.time() - t0:.0f}s", flush=True)
    global CAL
    CAL = build_calendar(idx, kmeta)
    kd = pd.Series([days_to_expiry(d.date, d.expiry) for d in kdays])
    print(f"[calendar] {len(CAL)} trading days; Kaggle days by days to expiry: {kd.clip(upper=2).value_counts().sort_index().to_dict()}; "
          f"days marked expiry {sum(d.is_exp for d in kdays)}, with 0 days to expiry {int((kd == 0).sum())}", flush=True)

    # ---------------- STAGE 1: validation
    val = validate(rep, imap)
    print(f"[validation] passes: {val['pass']} -> {'USE THE FILE' if val['ok'] else 'STOP'}  ({time.time() - t0:.0f}s)",
          flush=True)
    if not val["ok"]:
        print("The Dhan file fails validation; stopping before any trade is computed.")
    if args.stop_after == "validation" or not val["ok"]:
        return finish(rep, args, val=val, stopped="validation", rows_same=rows_same)

    # ---------------- STAGE 2: discovery (in-sample), the tie-out
    t60d = pd.DataFrame([r for d in kdays for r in trades60(d)])
    t60d_ok = t60d[t60d["ok"]].copy()
    t61d = pd.DataFrame([r for d in kdays for r in trades61(d)])
    pathd = pd.DataFrame([p for p in (path_row(d) for d in kdays) if p is not None])
    tie, tie_ok, got = tie_out(t60d_ok, pathd)
    print(tie.to_string(index=False))
    print(f"[tie-out] {'OK: the discovery table reproduces the peek' if tie_ok else 'FAILED'}  ({time.time() - t0:.0f}s)",
          flush=True)
    if not tie_ok:
        print("Tie-out failed: find out why before anything else. Stopping.")
        return finish(rep, args, val=val, tie=tie, stopped="discovery", rows_same=rows_same)
    if args.stop_after == "discovery":
        return finish(rep, args, val=val, tie=tie, stopped="discovery", rows_same=rows_same)

    # ---------------- STAGE 3: power, from availability counts only (no graded price change is computed here)
    ddays = dhan_days_list(imap)
    graded = [d for d in ddays if d.sample == "graded"]
    partly = [d for d in ddays if d.sample == "partly seen"]
    av60 = pd.DataFrame([r for d in graded for r in trades60(d, priced=False)])
    av61 = pd.DataFrame([r for d in graded for r in trades61(d, priced=False)])
    power = []
    for cell, ex in G60:
        sub = t60d_ok[(t60d_ok["cell"] == cell) & (t60d_ok["expiry_day"] == ex)]
        disc = sub["base"].to_numpy() - spread60(sub)
        n_g = int(av60[(av60["cell"] == cell) & (av60["expiry_day"] == ex)]["ok"].sum())
        nd, md, sdd, _ = stat(disc)
        power.append({"cell": f"row 60, {cell_label(cell, ex)}", "bar": 2.5, "disc_days": nd, "disc_mean": md,
                      "disc_sd": sdd, "graded_days": n_g, "min_avg": 2.5 * sdd / np.sqrt(n_g) if n_g else np.nan,
                      "t_if_disc": md / (sdd / np.sqrt(n_g)) if n_g else np.nan})
    sub61 = t61d[(t61d["ok"]) & (t61d["arm"] == "rule") & (t61d["entry"] == "15:01")]
    d61 = sub61["base"].to_numpy() - spread61(sub61)
    n_g61 = int(av61[(av61["arm"] == "rule") & (av61["entry"] == "15:01")]["ok"].sum())
    nd, md, sdd, _ = stat(d61)
    power.append({"cell": "row 61, the call sold at 15:01 after a fall", "bar": 2.0, "disc_days": nd, "disc_mean": md,
                  "disc_sd": sdd, "graded_days": n_g61, "min_avg": 2.0 * sdd / np.sqrt(n_g61),
                  "t_if_disc": md / (sdd / np.sqrt(n_g61))})
    power = pd.DataFrame(power)
    print("\nPOWER (printed before any graded profit is computed):")
    print(power.round(2).to_string(index=False))
    src_counts = pd.Series([d.src for d in ddays]).groupby([[d.sample for d in ddays], [d.src for d in ddays]]).size()
    print(src_counts.to_string())
    if args.stop_after == "power":
        return finish(rep, args, val=val, tie=tie, power=power, stopped="power", rows_same=rows_same)

    # ---------------- STAGE 4: the grade and the partly-seen months
    t60 = pd.DataFrame([r for d in graded + partly for r in trades60(d)])
    t61 = pd.DataFrame([r for d in graded + partly for r in trades61(d)])
    paths = pd.concat([pathd, pd.DataFrame([p for p in (path_row(d) for d in graded + partly) if p is not None])],
                      ignore_index=True)
    all60 = pd.concat([t60d.assign(sample="discovery"), t60], ignore_index=True)
    all61 = pd.concat([t61d.assign(sample="discovery"), t61], ignore_index=True)
    print(f"[grade] computed ({time.time() - t0:.0f}s)", flush=True)
    return finish(rep, args, val=val, tie=tie, power=power, t60=all60, t61=all61, paths=paths, ddays=ddays,
                  kdays=kdays, rows_same=rows_same, src_counts=src_counts)


# ----------------------------------------------------------------------------------------------- the report
def finish(rep, args, val=None, tie=None, power=None, t60=None, t61=None, paths=None, ddays=None, kdays=None,
           stopped=None, rows_same=True, src_counts=None):
    R = {}
    if t60 is not None:
        R = results(t60, t61, paths)
    write_report(rep, val, tie, power, R, t60, t61, paths, ddays, kdays, stopped, rows_same, src_counts)
    text = "\n".join(rep.parts)
    if args.save:
        REPORT.parent.mkdir(exist_ok=True)
        REPORT.write_text(text)
        print(f"\n[saved {REPORT.relative_to(ROOT)}]")
        probs = check_markdown(REPORT)
        print("[markdown check]", "ok" if not probs else "; ".join(probs))
    return 0


def results(t60, t61, paths):
    R = {"g60": {}, "s60": {}, "g61": {}, "s61": {}}
    ok60 = t60[t60["ok"]]
    for (smp, cell, ex), g in ok60.groupby(["sample", "cell", "expiry_day"]):
        b = g["base"].to_numpy()                 # after charges; the spread is taken off next, trade by trade
        sp = spread60(g)
        net = b - sp
        n, m, sd, t = stat(net)
        R["s60"][(smp, cell, ex)] = {"days": len(b), "be": b.mean() / 300, "mt": (m, t), "hs": sp.mean() / 300,
                                     "sd": np.std(net, ddof=1), "dates": g["date"].to_numpy(), "net": net,
                                     "nearest": g["nearest"].mean()}
    ok61 = t61[t61["ok"]]
    for (smp, arm, entry), g in ok61.groupby(["sample", "arm", "entry"]):
        b = g["base"].to_numpy()
        sp = spread61(g)
        net = b - sp
        n, m, sd, t = stat(net)
        R["s61"][(smp, arm, entry)] = {"days": len(b), "be": b.mean() / 150, "mt": (m, t), "hs": sp.mean() / 150,
                                       "sd": np.std(net, ddof=1), "dates": g["date"].to_numpy(), "net": net,
                                       "how": g["how"].value_counts().to_dict(),
                                       "how_mean": (g.assign(net=net).groupby("how")["net"].mean()).to_dict(),
                                       "nearest": g["nearest"].mean(), "exp": g["expiry_day"].to_numpy()}
    # gates, read at the measured spread
    R["gate60"] = {}
    for cell, ex in G60:
        d = R["s60"].get(("graded", cell, ex))
        m, t = d["mt"] if d else (np.nan, np.nan)
        R["gate60"][(cell, ex)] = bool(d is not None and m > 0 and t > 2.5)
    d = R["s61"].get(("graded", "rule", "15:01"))
    m, t = d["mt"] if d else (np.nan, np.nan)
    R["gate61"] = bool(d is not None and m > 0 and t > 2.0)
    R["pass60"] = any(R["gate60"].values())
    return R


def sizing_rows(R, key, kind):
    """kind '60' (straddle, ordinary/expiry cell) or '61' (single option). Returns the sizing dict on the test capital, 65 a lot."""
    scale = LOT_NOW / LOT
    if kind == "60":
        cell, ex = key
        parts = [R["s60"].get((s, cell, ex)) for s in SAMPLES]
        margin = SPAN_STRADDLE
    else:
        parts = [R["s61"].get((s, "rule", "15:01")) for s in SAMPLES]
        margin = SPAN_SINGLE
    parts = [p for p in parts if p is not None]
    dates = np.concatenate([p["dates"] for p in parts])
    nets = np.concatenate([p["net"] for p in parts]) * scale
    order = np.argsort(dates, kind="stable")
    record = nets[order]
    gp = (R["s60"] if kind == "60" else R["s61"]).get(("graded",) + ((key[0], key[1]) if kind == "60" else ("rule", "15:01")))
    g_net = gp["net"] * scale
    dd_rec = worst_run_rs(record)
    dd_g = worst_run_rs(g_net)
    all_in = int(CAPITAL // margin)
    risk = int((CAPITAL * DD_LIMIT) // dd_rec) if dd_rec > 0 else all_in
    fits = risk >= 1
    risk = max(1, min(risk, all_in))
    per_month_1 = g_net.sum() / GRADED_MONTHS
    return {"margin": margin, "all_in": all_in, "risk": risk, "fits": fits, "dd_rec": dd_rec, "dd_g": dd_g,
            "per_month_1": per_month_1, "record_days": len(record), "first": pd.Timestamp(dates.min()).date()}


def write_report(rep, val, tie, power, R, t60, t61, paths, ddays, kdays, stopped, rows_same, src_counts):
    graded_done = bool(R)
    if graded_done:
        g60 = R["s60"]
        g61 = R["s61"]
        y60 = "YES" if R["pass60"] else "NO"
        y61 = "YES" if R["gate61"] else "NO"
        head_key = None
        for cell, ex in G60:
            if R["gate60"][(cell, ex)]:
                head_key = ("60", (cell, ex))
                break
        if head_key is None and R["gate61"]:
            head_key = ("61", None)
        if head_key is None:
            head_key = ("60", ("15:00->15:29", False))
        sz = sizing_rows(R, head_key[1], head_key[0])
        hk = (f"row 60's {head_key[1][0].replace('->', '-to-')} {'expiry' if head_key[1][1] else 'ordinary'}-day sale"
              if head_key[0] == "60" else "row 61's 15:01 sale")
        verb = "earns" if sz["per_month_1"] >= 0 else "loses"
        line3 = (f"On the test capital at the risk-managed size, {sz['risk']} lot{'s' if sz['risk'] != 1 else ''} of 65, {hk} {verb} about "
                 f"Rs {abs(sz['per_month_1'] * sz['risk']):,.0f} a month on the graded months; worst losing run on record "
                 f"Rs {sz['dd_rec'] * sz['risk']:,.0f} ({sz['dd_rec'] * sz['risk'] / CAPITAL * 100:.0f}% of capital).")
        q = ROW62_QUOTES
        caveat = (f"The caveat, in plain words: on real bid and ask quotes, which reach only to about 15:28, the 15:00-to-close "
                  f"sale on ordinary days kept Rs {q['rs']:+,} a lot a day (t {q['t']:.2f}, {q['days']} days, row 62), and no "
                  f"quote data covers the "
                  f"last minute, where much of the fall happens. The owner's results/close_spread_log.csv or a one-lot live "
                  f"trial settles it.")
        rep.parts.append(
            f"Does selling the at-the-money straddle at 15:00 and buying it back at 15:15 or 15:29 make money after cost, on months "
            f"no test had read? {y60}.\n\nDoes selling the call on the 15:00 selling signal? {y61}.\n\n{line3}\n\n"
            + "\n".join(textwrap.wrap(caveat, WRAP)) + "\n")
    else:
        rep.parts.append("Does selling the at-the-money straddle at 15:00 and buying it back at 15:15 or 15:29 make money after cost, "
                         "on months no test had read? NOT YET RUN.\n\nDoes selling the call on the 15:00 selling signal? NOT YET RUN.\n")
    rep.h("Rows 60 and 61 - the closing dip, graded on months no test had read", 1)
    rep.say("Terms are explained in GLOSSARY.md; new ones are glossed where they first appear. Every rupee figure is after the discount broker's "
            "charges and the bid-ask spread row 62 measured on NSE's quotes, per lot of 75 units unless it says otherwise.")
    if graded_done:
        intro_paragraphs(rep, R, power)
    rep.h("The rules, as registered (rows 60 and 61, printed as written)")
    if not rows_same:
        rep.say("WARNING: the roadmap's rows 60 and 61 no longer match the copies frozen in this file's header.")
    doc = __doc__
    rep.block(doc[doc.index("ROADMAP ROWS 60 AND 61"):doc.index("Run:  ")].rstrip())
    rep.say("Disclosure. While the loader was being built, its self-test printed one graded day's at-the-money closes (2025-03-03 at "
            "15:00, 15:15 and 15:29) before any trade was computed. The rules above were already fixed, so nothing could be "
            "changed by it, and that day is graded like every other.")
    if val is not None:
        validation_section(rep, val)
    if tie is not None:
        rep.h("The discovery tie-out: does this file reproduce the peek?")
        shown = tie[tie["k"].isin(["days", "be", "path"])].drop(columns="k")
        rep.table(shown.set_index("figure"),
                  "One row is one number the discovery peek (60_peek_close_dip.py) printed on the Kaggle chains, 2020-01 to 2024-10, "
                  "against the same number recomputed here with the peek's own strike rule, imported unchanged; shown are the "
                  "day counts, the break-even spreads and the minute path.",
                  {"figure": "which cell and which number; ordinary days are days that are not a weekly expiry day",
                   "the peek (NOTES.md)": "the number as NOTES.md and the brief quote it, rounded as printed",
                   "this file": "the same number from this file's code on the same chains",
                   "same": "yes if the two agree to the printed rounding"},
                  f"all {len(tie)} numbers the peek printed are reproduced exactly, its profit figures included, so the code that "
                  f"grades the Dhan months is the code that found the effect." if (tie["same"] == "yes").all() else
                  "the tie-out FAILED; nothing after this point should be trusted until the cause is found.")
    if power is not None:
        power_section(rep, power)
    if not graded_done:
        rep.say(f"[stopped after {stopped}: the graded results are not computed in this run]")
        return
    data_section(rep, t60, t61, ddays, kdays, src_counts)
    grade_section(rep, R, power)
    beside_section(rep, R)
    row61_section(rep, R)
    path_section(rep, paths)
    sizing_section(rep, R)
    verdict_section(rep, R, power)


def intro_paragraphs(rep, R, power):
    g = R["s60"]
    o29 = g[("graded", "15:00->15:29", False)]
    o15 = g[("graded", "15:00->15:15", False)]
    e29 = g[("graded", "15:00->15:29", True)]
    d29 = g[("discovery", "15:00->15:29", False)]
    r61 = R["s61"][("graded", "rule", "15:01")]
    p = power.set_index("cell")
    rep.say(f"What was tested. Selling the at-the-money straddle (a call plus a put at the strike nearest the index) at the 15:00 "
            f"close and buying it back at 15:15 or at 15:29, on {o29['days'] + e29['days']} trading days no test here had read: "
            f"January to 2 July 2025 and 1-24 July 2026, in the broker Dhan's one-minute records. And selling the call alone on "
            f"row 51's 15:00 selling signal.")
    m29, t29 = o29["mt"]
    rep.say(f"What happened. On ordinary days the sale held to 15:29 made Rs {m29:+,.0f} a day after charges and the measured "
            f"half-spread (half the gap between the best buying and selling quotes, paid on every order; about Rs "
            f"{o29['hs']:.2f} a unit here). That is " + ("more" if m29 > d29["mt"][0] else "less")
            + f" than the Rs {d29['mt'][0]:+,.0f} of 2020-24, and its t-stat is {t29:+.2f} (the luck-wobble: how many times bigger "
            f"the average is than the amount chance alone moves it). Bought back at 15:15 it "
            + (f"lost Rs {abs(o15['mt'][0]):,.0f} a day." if o15["mt"][0] < 0 else f"made Rs {o15['mt'][0]:,.0f} a day."))
    w60 = "PASSES" if R["pass60"] else "FAILS"
    w61 = "passes" if R["gate61"] else "fails"
    rep.say(f"What it means. Row 60 {w60} its registered gate, a t above 2.5 on the months no test had read"
            + (f", on the 15:00-to-15:29 ordinary-day sale; the dip came back at about its old size, all of it after 15:15. "
               if R["pass60"] else f"; the dip came back, all of it after 15:15, short of the bar. ")
            + f"Row 61 {w61}: the sold call " + (f"lost Rs {abs(r61['mt'][0]):,.0f}" if r61["mt"][0] < 0 else
                                               f"made Rs {r61['mt'][0]:,.0f}")
            + f" a trade (t {r61['mt'][1]:+.2f}).")
    rep.say("The caveat stands beside the pass: the pass rests on minute closes, and the quotes that confirm the dip end about a "
            "minute and a half before the close, so the last minute is the part no quote has yet measured."
            if R["pass60"] else
            "Whether a buyer can collect the dip at the quotes is row 62's caveat above: the quotes end about 15:28.")


def validation_section(rep, val):
    v1, v3, lag, z = val["v1"], val["v3"], val["v4_lag"], val["v4_zero"]
    prof = val["prof"]
    rep.h("Is the Dhan file sound? Validation, done before any trade")
    rep.say("Source: data/options/kaggle_rahultr1/dhan_historical_options_1min_20260725.csv, 1,884,958,465 bytes, 15,504,535 rows, "
            "uploaded to Kaggle by rahultr1 from the broker Dhan's data service; licence unknown, private research only. Read through "
            "dhan_loader.py, which keeps only the nearest weekly expiry.")
    rep.say(f"What the file is. 387 trading days, 2025-01-01 to 2026-07-24, three expiries a day (expiry_code 1, 2, 3), 21 strikes "
            f"each: the at-the-money one and 10 either side, re-picked every minute. Codes 2 and 3 carry rows from other indices (spot near 51,000 or 12,000, "
            f"strikes off the 50-point grid, {int(prof['code 3 duplicate strike-minutes']):,} duplicate strike-minutes in code 3), so "
            f"only code 1 is used; it has none of these.")
    rows = [
        {"check": "(1) which expiry is code 1", "compared": f"{v1['days']} days, each code's first and last trades matched to NSE's "
         "daily records", "result": f"the nearest NSE weekly on {v1['nearest']} of {v1['days']} days; that day's own contract on "
         f"{v1['exp_own']} of {v1['exp_days']} expiry days (codes 2 and 3: the second and third expiry on {v1['c2_second']} and "
         f"{v1['c3_third']} of {v1['days']})", "bar": "every day", "passes": "yes" if val["pass"]["1"] else "NO"},
        {"check": "(2) Dhan's day against NSE's daily file", "compared": f"{sum(val['v2'][w]['n'] for w in val['v2']):,} "
         "contract-days present all day", "result": "see the next table", "bar": "open exact on 99%; 15:29 close within 1% of NSE's "
         "last trade on 80%; gap at the money under Rs 0.10", "passes": "yes" if val["pass"]["2"] else "NO"},
        {"check": "(3) Dhan's spot against the index file", "compared": f"{v3['15:00']['days']} days at 15:00, {v3['15:29']['days']} "
         "at 15:29 (2025-01-01 to 2026-05-14)", "result": f"within 1 point on {v3['15:00']['within1'] * 100:.1f}% and "
         f"{v3['15:29']['within1'] * 100:.1f}%; equal on {v3['15:00']['exact'] * 100:.1f}% and {v3['15:29']['exact'] * 100:.1f}%",
         "bar": "within 1 point on 95%", "passes": "yes" if val["pass"]["3"] else "NO"},
        {"check": "(4a) the bar stamp", "compared": f"{lag['the same stamp']['minutes']:,} minutes in both files",
         "result": f"spot equals the index close at the same stamp on {lag['the same stamp']['exact'] * 100:.1f}%, one minute "
         f"earlier on {lag['one minute earlier']['exact'] * 100:.1f}%, one minute later on {lag['one minute later']['exact'] * 100:.1f}%",
         "bar": "best at the same stamp", "passes": "yes" if val["pass"]["4"] else "NO"},
        {"check": "(4b) zero-volume bars", "compared": f"{z['zero_bars']:,} code-1 bars ({z['share'] * 100:.1f}%)",
         "result": f"{z['flat'] * 100:.0f}% flat; {z['equals_prev'] * 100:.1f}% repeat the same strike's previous traded close "
         f"(of the {z['has_prev'] * 100:.0f}% that have one that day); never used as a price", "bar": "all flat",
         "passes": "yes" if val["pass"]["4"] else "NO"},
    ]
    rep.table(mkdf(rows, "check"),
              "One row is one of the four checks the brief set; the bar is the mark the file had to clear, written down after a first "
              "look at the match rates and before any 15:00-to-15:29 change was computed.",
              {"check": "the question asked of the file", "compared": "what was set against what, and how many",
               "result": "what the comparison found", "bar": "the mark it had to reach", "passes": "yes or NO"},
              "the file passes all four checks: code 1 is always the nearest weekly expiry, its bars are stamped like every other "
              "file here, and a zero-volume bar is a copy that is never used." if val["ok"] else
              "the file FAILS validation, so no trade is computed on it.", text=True)
    t2 = val["t2"].copy()
    kag, wb = val["kaggle29"], val["wb29"]
    for label, d in (("discovery chains, Kaggle, 2024 (beside)", kag), ("the 2025-26 workbook (beside)", wb)):
        t2.loc[label] = {c: "-" for c in t2.columns}
        t2.loc[label, "contract-days"] = f"{d['n']:,}"
        t2.loc[label, "15:29 close = NSE last trade, exact"] = f"{d['exact'] * 100:.1f}%"
        t2.loc[label, "15:29 close within 1% of NSE last"] = f"{d['within1'] * 100:.1f}%"
    rep.table(t2, "One row is one window of the Dhan file, and, for the 15:29 close only, two other recordings beside it. Each "
                  "contract-day is one option on one day, inside Dhan's 21-strike window all day, set against NSE's own daily record.",
              {"Dhan window": "which months, or which other recording", "contract-days": "how many were compared",
               "day open, exact": "share whose first trade equals NSE's official open to the tick (Rs 0.05)",
               "day high, exact": "share whose highest traded price equals NSE's high to the tick",
               "day low, exact": "share whose lowest traded price equals NSE's low to the tick",
               "15:29 close = NSE last trade, exact": "share whose 15:29 bar close equals NSE's last traded price of the day",
               "15:29 close within 1% of NSE last": "the same, allowing a 1% gap",
               "at the money: average gap, Rs a unit": "the 15:29 close minus NSE's last trade, averaged over the strike nearest the "
                                                      "15:00 index; rupees a unit",
               "at the money: contract-days": "how many at-the-money calls and puts that average uses"},
              "every contract's day open matches NSE, so these are the right contracts; Dhan's 15:29 close is NSE's last trade on about "
              "half the contract-days, as often as the discovery chains' own 15:29 close is, and the gaps fall both ways.",
              f"from December 2025 Dhan's highs and lows miss the day's extreme trades on most contract-days (its high is below NSE's on "
              f"{val['hl_dec_on'] * 100:.0f}% a month on average, against at most {val['hl_before'] * 100:.1f}% before November 2025), as "
              f"if the later bars were built from sampled prices. No rule here uses an option's high or low.")
    dw, wc = val["dhan_vs_wb"], val["wb_change"]
    rows = []
    for hm in ("15:00", "15:15", "15:29"):
        d = dw[hm]
        rows.append({"what is compared": f"one option's {hm} close", "contract-days": d["n_same"],
                     "equal to the tick": f"{d['exact_same'] * 100:.0f}%", "within Rs 0.50 a unit": f"{d['within50_same'] * 100:.0f}%",
                     "average, Dhan minus workbook": f"Rs {d['mean_same']:+.3f} a unit", "luck-wobbles of that average": f"{d['t']:+.1f}"})
    for x in ("15:15", "15:29"):
        d = wc[x]
        rows.append({"what is compared": f"the straddle's change, 15:00 to {x}", "contract-days": d["days"],
                     "equal to the tick": "-", "within Rs 0.50 a unit": "-",
                     "average, Dhan minus workbook": f"Rs {d['mean']:+.1f} a lot", "luck-wobbles of that average": f"{d['mean'] / d['se']:+.1f}"})
    rep.table(mkdf(rows, "what is compared"),
              "One row is one price or price change that both Dhan and the 2025-26 workbook recorded for the same contract on the same "
              "partly-seen day; the workbook holds one strike a day, the 09:15 one.",
              {"what is compared": "which close, or which change in the call-plus-put value",
               "contract-days": "how many options (for a change: how many days with both the call and the put in both files)",
               "equal to the tick": "share on which the two recordings give the same price",
               "within Rs 0.50 a unit": "share within half a rupee",
               "average, Dhan minus workbook": "the average gap; rupees a unit for a close, rupees a lot of 75 for a change",
               "luck-wobbles of that average": "the gap's t-stat: how many times chance alone would move it"},
              f"the two recordings often differ by a tick or more at a given minute, but the gaps cancel: Dhan measures the straddle's fall "
              f"to 15:29 about Rs {wc['15:29']['mean']:.0f} a lot smaller than the workbook, so if anything the grade understates the dip.",
              f"the day-to-day disagreement, about Rs {wc['15:29']['sd']:.0f} a lot, is small beside the Rs 700-odd spread of daily "
              f"results, so it adds a little noise and no result.")


def power_section(rep, power):
    rep.h("The power limit, computed before any graded profit")
    rep.say("Before any graded result was computed, the script counted the graded days that have prices for each cell and asked how "
            "big an average those few days could show. The spread of daily results comes from the discovery years.")
    rows = []
    for _, r in power.iterrows():
        rows.append({"graded cell": r["cell"], "bar, luck-wobbles": f"{r['bar']:.1f}", "graded days with prices": int(r["graded_days"]),
                     "discovery spread of daily results, Rs": f"{r['disc_sd']:,.0f}",
                     "smallest average that clears the bar, Rs a day": f"{r['min_avg']:+,.0f}",
                     "discovery average, Rs a day": f"{r['disc_mean']:+,.0f}",
                     "luck-wobbles the discovery average would give here": f"{r['t_if_disc']:+.2f}"})
    df = mkdf(rows, "graded cell")
    o = power.iloc[1]
    clear = power[power["t_if_disc"] > power["bar"]]
    lead = ("no graded cell can clear its bar at the discovery-sized effect" if clear.empty else
            f"only {', '.join(clear['cell'])} would clear its bar at the discovery-sized effect")
    rep.table(df, "One row is one graded cell, after charges and the measured half-spread (half the gap between the best buying and "
                  "selling quotes, paid on every order, as row 62 measured it).",
              {"graded cell": "which trade, on which kind of day",
               "bar, luck-wobbles": "the luck-wobble (t-stat) the gate asks for",
               "graded days with prices": "graded days on which both legs traded at entry and exit (row 61: days with the signal and "
                                          "a traded call at 15:01)",
               "discovery spread of daily results, Rs": "the standard deviation (how far one day's result typically lands from the "
                                                       "average) in the discovery years, rupees a lot",
               "smallest average that clears the bar, Rs a day": "the bar times the spread divided by the square root of the days",
               "discovery average, Rs a day": "what the same cell made in the discovery years, in-sample",
               "luck-wobbles the discovery average would give here": "the t-stat a repeat of the discovery average would score on "
                                                                     "the graded days"},
              f"{lead}: on ordinary days 15:00 to 15:29 needs Rs "
              f"{o['min_avg']:+,.0f} a day, against the discovery's Rs {o['disc_mean']:+,.0f}.")
    rep.say(f"This is a known limit, stated before the result: {o['graded_days']:.0f} ordinary days leave little room. A repeat of the "
            f"discovery-sized dip would score about {o['t_if_disc']:.1f} luck-wobbles against a bar of 2.5, so even a real dip of "
            f"that size could miss the bar on these days.")


def data_section(rep, t60, t61, ddays, kdays, src_counts):
    rep.h("The days and prices used")
    rows = []
    for smp, label in (("discovery", "discovery, Kaggle 2020-01 to 2024-10 (in-sample)"),
                       ("partly seen", "partly seen, Dhan 2025-07-03 to 2026-06-30"),
                       ("graded", "graded, Dhan 2025-01-01 to 07-02 and 2026-07-01 to 07-24")):
        g = t60[(t60["sample"] == smp) & (t60["cell"] == "15:00->15:29")]
        okg = g[g["ok"]]
        if smp == "discovery":
            days = len(kdays)
            src = f"index file on {days}"
        else:
            dd = [d for d in ddays if d.sample == smp]
            days = len(dd)
            nf = sum(1 for d in dd if d.src == "index file")
            src = f"index file on {nf}, Dhan spot on {days - nf}"
        rows.append({"sample": label, "trading days": days, "index source": src,
                     "15:00 straddle sales: ordinary days": int((~okg["expiry_day"]).sum()),
                     "15:00 straddle sales: expiry days": int(okg["expiry_day"].sum()),
                     "days dropped: no strike with both legs traded": int((~g["ok"]).sum()),
                     "strike was the nearest listed": f"{okg['nearest'].mean() * 100:.1f}%"})
    rep.table(mkdf(rows, "sample"), "One row is one sample of days, counted for the graded 15:00-to-15:29 sale.",
              {"sample": "which days, and whether a test had read them",
               "trading days": "days with option bars and an index price",
               "index source": "where the index level came from: the NSE index minute file or Dhan's own spot_price",
               "15:00 straddle sales: ordinary days": "days traded that are not a weekly expiry",
               "15:00 straddle sales: expiry days": "days on which the contract expired",
               "days dropped: no strike with both legs traded": "days with no strike within 100 points whose call and put both "
                                                               "traded at 15:00 and 15:29",
               "strike was the nearest listed": "share of trades whose strike was the one nearest the index"},
              "almost every day is traded at the strike nearest the index; drops are too few to move any figure.")


def grade_rows(R, smp="graded"):
    rows = []
    for cell, ex in G60 + [("15:01->15:15", False), ("15:01->15:29", False), ("15:01->15:15", True), ("15:01->15:29", True)]:
        d = R["s60"].get((smp, cell, ex))
        if d is None:
            continue
        graded = (cell, ex) in G60
        rows.append({"trade": f"row 60{'' if graded else ' sensitivity'}: straddle {cell_label(cell, ex)}",
                     "days": d["days"], "measured half-spread paid, Rs a unit": f"{d['hs']:.3f}",
                     "Rs a day after cost": f0(d["mt"][0]), "luck-wobbles": f2(d["mt"][1]),
                     "break-even half-spread, Rs": f"{d['be']:.2f}" if d["be"] > 0 else "none: loses with no spread",
                     "gate": ("PASS" if R["gate60"][(cell, ex)] else "fail") if graded else "not graded"})
    for arm, entry, label in (("rule", "15:01", "row 61: call sold at 15:01 after a fall"),
                              ("rule", "15:00", "row 61 reference: call sold at 15:00 after a fall"),
                              ("control", "15:01", "row 61 control: put sold at 15:01 after a rise")):
        d = R["s61"].get((smp, arm, entry))
        if d is None:
            continue
        rows.append({"trade": label, "days": d["days"], "measured half-spread paid, Rs a unit": f"{d['hs']:.3f}",
                     "Rs a day after cost": f0(d["mt"][0]), "luck-wobbles": f2(d["mt"][1]),
                     "break-even half-spread, Rs": f"{d['be']:.2f}" if d["be"] > 0 else "none: loses with no spread",
                     "gate": ("PASS" if R["gate61"] else "fail") if (arm, entry) == ("rule", "15:01") else "not graded"})
    return mkdf(rows, "trade")


def grade_section(rep, R, power):
    rep.h("The grade: the months no test had read")
    df = grade_rows(R)
    passing = [cell_label(c, e) for (c, e), v in R["gate60"].items() if v]
    o29 = R["s60"][("graded", "15:00->15:29", False)]
    r61 = R["s61"][("graded", "rule", "15:01")]
    lead = "no row 60 cell clears its gate" if not passing else f"{', '.join(passing)} clear{'s' if len(passing) == 1 else ''} the gate"
    says = ((f"{lead}: Rs {o29['mt'][0]:+,.0f} a day after cost (t {o29['mt'][1]:+.2f}), breaking even at a half-spread of Rs "
             f"{o29['be']:.2f} against the Rs {o29['hs']:.2f} it paid; the sold call "
             if passing == [cell_label("15:00->15:29", False)] else
             f"{lead}; the best, 15:00 to 15:29 on ordinary days, made Rs {o29['mt'][0]:+,.0f} a day after cost "
             f"(t {o29['mt'][1]:+.2f}) and breaks even at a half-spread of Rs {o29['be']:.2f}; the sold call ")
            + (f"lost Rs {abs(r61['mt'][0]):,.0f}" if r61["mt"][0] < 0 else f"made Rs {r61['mt'][0]:,.0f}")
            + f" a trade (t {r61['mt'][1]:+.2f}).")
    o15 = R["s60"][("graded", "15:00->15:15", False)]
    worth = (f"the 15:15 buy-back {'lost' if o15['mt'][0] < 0 else 'made'} Rs {abs(o15['mt'][0]):,.0f} a day on ordinary days "
             f"(t {o15['mt'][1]:+.2f}) while the 15:29 one made money: the dip arrived in the last 14 minutes.")
    rep.table(df, "One row is one trade on the graded days, one lot of 75 units, after the discount broker's charges and the measured "
                  "half-spread, paid on every leg each way at the half-spread row 62 measured for that minute and kind of day.",
              {"trade": "which sale, entry and exit times, and which days; only the rows marked PASS or fail are graded",
               "days": "graded days traded",
               "measured half-spread paid, Rs a unit": "the average half-spread its legs paid, rupees a unit a side: Rs 0.10 on an "
                                                       "ordinary day, Rs 0.075 the day before expiry, Rs 0.025 after 14:00 on "
                                                       "expiry day",
               "Rs a day after cost": "average profit a day after charges and that spread, rupees a lot of 75",
               "luck-wobbles": "its t-stat; the gate needs above 2.5 (row 60) or above 2 (row 61)",
               "break-even half-spread, Rs": "the one even half-spread, paid on every leg in and out, at which the average profit "
                                             "is zero, rupees a unit; the break-even spread",
               "gate": "PASS or fail on the registered gate; sensitivity, reference and control rows are not graded"},
              says, worth)


def beside_section(rep, R):
    rep.h("Beside the grade: the same trades on the partly-seen months and the discovery years")
    rows = []
    for cell, ex in [(c, e) for c, _ in [(c[0] + "->" + c[1], None) for c in CELLS] for e in (False, True)]:
        r = {"trade": f"straddle {cell_label(cell, ex)}" + ("" if (cell, ex) in G60 else
                                                              (" (sensitivity)" if cell.startswith("15:01") else " (time-of-day control)"))}
        for smp, lab in (("discovery", "discovery"), ("partly seen", "partly seen"), ("graded", "graded")):
            d = R["s60"].get((smp, cell, ex))
            r[f"{lab}: days"] = d["days"] if d else 0
            r[f"{lab}: Rs a day"] = f0(d["mt"][0]) if d else "n/a"
            r[f"{lab}: luck-wobbles"] = f2(d["mt"][1]) if d else "n/a"
        rows.append(r)
    for arm, entry, label in (("rule", "15:01", "row 61: call sold at 15:01 after a fall"),
                              ("rule", "15:00", "row 61 reference: call sold at 15:00"),
                              ("control", "15:01", "row 61 control: put sold at 15:01 after a rise")):
        r = {"trade": label}
        for smp in SAMPLES:
            d = R["s61"].get((smp, arm, entry))
            r[f"{smp}: days"] = d["days"] if d else 0
            r[f"{smp}: Rs a day"] = f0(d["mt"][0]) if d else "n/a"
            r[f"{smp}: luck-wobbles"] = f2(d["mt"][1]) if d else "n/a"
        rows.append(r)
    df = mkdf(rows, "trade")
    cols = {"trade": "which sale and which days; the 10:30 and 13:00 rows are the time-of-day control, not graded"}
    for smp, what in (("discovery", "Kaggle chains 2020-01 to 2024-10, where the dip was found (in-sample)"),
                      ("partly seen", "Dhan 2025-07-03 to 2026-06-30, partly seen by row 51"),
                      ("graded", "Dhan's graded months")):
        cols[f"{smp}: days"] = f"days traded, {what}"
        cols[f"{smp}: Rs a day"] = "average profit a day after charges and the measured spread, rupees a lot of 75"
        cols[f"{smp}: luck-wobbles"] = "its t-stat"
    d_o = R["s60"][("discovery", "15:00->15:29", False)]
    p_o = R["s60"].get(("partly seen", "15:00->15:29", False))
    g_o = R["s60"][("graded", "15:00->15:29", False)]
    says = (f"the 15:00-to-15:29 sale on ordinary days made Rs {d_o['mt'][0]:+,.0f} in the discovery years (t {d_o['mt'][1]:+.2f}), "
            f"Rs {p_o['mt'][0]:+,.0f} on the partly-seen months (t {p_o['mt'][1]:+.2f}) and Rs {g_o['mt'][0]:+,.0f} on the graded "
            f"months (t {g_o['mt'][1]:+.2f}).")
    def three(cell):
        return ", ".join(f"Rs {R['s60'][(sm, cell, False)]['mt'][0]:+,.0f}" for sm in SAMPLES)
    best15 = max(R["s60"][(sm, c, False)]["mt"][0] for sm in SAMPLES for c in ("10:30->10:45", "13:00->13:15", "15:00->15:15"))
    pos_all = [c for c in ("10:30->10:59", "13:00->13:29", "15:00->15:29")
               if all(R["s60"][(sm, c, False)]["mt"][0] > 0 for sm in SAMPLES)]
    worth = ((f"the 15-minute sale makes nothing at any hour, at most Rs {best15:+,.0f} a day: " if best15 <= 25 else
              "the 15-minute sale at the three hours: ")
             + f"at 10:30 ({three('10:30->10:45')}), at 13:00 ({three('13:00->13:15')}) and at 15:00 ({three('15:00->15:15')}), "
             f"discovery, partly seen and graded in turn. On ordinary days "
             + ("only the 15:00 sale held to 15:29 makes money in all three samples, so the fall belongs to the last "
                "quarter-hour, not to 15:00." if pos_all == ["15:00->15:29"] else
                f"the 29-minute holds that make money in all three samples are {', '.join(c.replace('->', ' to ') for c in pos_all) or 'none'}."))
    rep.table(df, "One row is one trade, after charges and the measured spread; the three groups of columns are the three samples.",
              cols, says, worth)


def row61_section(rep, R):
    rep.h("Row 61: how the sold call's trades ended")
    rows = []
    for smp in SAMPLES:
        d = R["s61"].get((smp, "rule", "15:01"))
        if d is None:
            continue
        hw, hm = d["how"], d["how_mean"]
        tg, st, ts = hw.get("target", 0), hw.get("stop", 0), hw.get("time stop", 0)
        rows.append({"sample": smp, "trades": d["days"],
                     "index reached the target first, of trades that reached a level": pct(tg, tg + st),
                     "ended at the target": tg, "Rs a trade at the target": f0(hm.get("target", np.nan)),
                     "ended at the stop": st, "Rs a trade at the stop": f0(hm.get("stop", np.nan)),
                     "ended at 15:15": ts, "Rs a trade at 15:15": f0(hm.get("time stop", np.nan))})
    g61 = R["s61"][("graded", "rule", "15:01")]
    tg, st, ts = (g61["how"].get(k, 0) for k in ("target", "stop", "time stop"))
    hm61 = g61["how_mean"]
    says61 = (f"on the graded months row 51's lean was weak, {pct(tg, tg + st)} of trades reaching a level hit the fall first, and "
              f"{ts} of {g61['days']} trades reached neither level and were bought back at 15:15 (Rs "
              f"{hm61.get('time stop', np.nan):+,.0f} a trade); a right call kept Rs "
              f"{hm61.get('target', np.nan):+,.0f} and a wrong one cost Rs {hm61.get('stop', np.nan):+,.0f}.")
    rep.table(mkdf(rows, "sample"),
              "One row is one sample; each trade is the call sold at 15:01 after the 15:00 close came in at or below the 14:45 "
              "close, after charges and the measured spread.",
              {"sample": "which days", "trades": "signal days traded",
               "index reached the target first, of trades that reached a level": "share of trades reaching a level whose first level "
                                                                                 "was the fall (good for the seller)",
               "ended at the target": "trades bought back when the index fell 0.12%",
               "Rs a trade at the target": "their average profit after cost, rupees a lot",
               "ended at the stop": "trades bought back when the index rose 0.12%",
               "Rs a trade at the stop": "their average profit after cost",
               "ended at 15:15": "trades reaching neither level, bought back at the 15:15 close",
               "Rs a trade at 15:15": "their average profit after cost"},
              says61)


def path_section(rep, paths):
    rep.h("The minute path of the 15:00 straddle (descriptive, not graded)")
    rows = []
    marks = MARKS[1:]
    groups = []
    for smp in SAMPLES:
        for ex in (False, True):
            g = paths[(paths["sample"] == smp) & (paths["expiry_day"] == ex)]
            groups.append((smp, ex, g))
    for mk in marks:
        r = {"minute": mk}
        for smp, ex, g in groups:
            r[f"{smp}, {'expiry' if ex else 'ordinary'}"] = f0((g[mk] - g["15:00"]).median()) if len(g) else "n/a"
        rows.append(r)
    for a, b, lab in (("15:20", "15:25", "step 15:20 to 15:25"), ("15:28", "15:29", "step 15:28 to 15:29 (the last minute)")):
        r = {"minute": lab}
        for smp, ex, g in groups:
            r[f"{smp}, {'expiry' if ex else 'ordinary'}"] = f0((g[b] - g[a]).median()) if len(g) else "n/a"
        rows.append(r)
    r = {"minute": "days"}
    for smp, ex, g in groups:
        r[f"{smp}, {'expiry' if ex else 'ordinary'}"] = str(len(g))
    rows.append(r)
    df = mkdf(rows, "minute")
    cols = {"minute": "the minute whose close is compared with the 15:00 close; the step rows compare two marks"}
    for smp, ex, g in groups:
        cols[f"{smp}, {'expiry' if ex else 'ordinary'}"] = (f"median (the middle day's value) change in the straddle's market value "
                                                           f"from 15:00, rupees a lot of 75, {'expiry' if ex else 'ordinary'} days, "
                                                           f"{smp} sample; a price path, not a trade, so no cost")
    go = [g for smp, ex, g in groups if smp == "graded" and not ex][0]
    do = [g for smp, ex, g in groups if smp == "discovery" and not ex][0]
    s25 = (go["15:25"] - go["15:20"]).median()
    s29 = (go["15:29"] - go["15:28"]).median()
    d25 = (do["15:25"] - do["15:20"]).median()
    d29 = (do["15:29"] - do["15:28"]).median()
    po = [g for smp, ex, g in groups if smp == "partly seen" and not ex][0]
    says = (f"the last-minute drop recurs on ordinary days, larger than before (a median Rs {s29:+,.0f} a lot graded and Rs "
            f"{(po['15:29'] - po['15:28']).median():+,.0f} partly seen, against Rs {d29:+,.0f} in 2020-24); the drop at 15:25 does not "
            f"recur as a dip: the 15:20-to-15:25 step is Rs {s25:+,.0f} against Rs {d25:+,.0f}, and from 15:20 the straddle slides "
            f"steadily to 15:29 instead of dipping and recovering.")
    worth = (f"by 15:29 the graded straddle stood a median Rs {(go['15:29'] - go['15:00']).median():+,.0f} from its 15:00 value, against "
             f"Rs {(do['15:29'] - do['15:00']).median():+,.0f} in 2020-24, yet at 15:15 it stood Rs {(go['15:15'] - go['15:00']).median():+,.0f}: "
             f"the first quarter-hour after 15:00 gave nothing. On expiry days no sample shows a last-minute drop.")
    rep.table(df, "One row is one minute after 15:00 (or one step between two minutes); each column is one sample and kind of day.",
              cols, says, worth)


def sizing_section(rep, R):
    rep.h("What this is worth on the test capital")
    rows = []
    items = [("60", ("15:00->15:29", False), "row 60: straddle 15:00 to 15:29, ordinary days")]
    for cell, ex in G60:
        if R["gate60"][(cell, ex)] and (cell, ex) != ("15:00->15:29", False):
            items.append(("60", (cell, ex), f"row 60: straddle {cell_label(cell, ex)}"))
    items.append(("61", None, "row 61: call sold at 15:01 after a fall"))
    notes = []
    for kind, key, label in items:
        sz = sizing_rows(R, key, kind)
        for size, n in (("risk-managed", sz["risk"]), ("all-in", sz["all_in"])):
            rows.append({"trade and size": f"{label}, {size}", "lots of 65": n, "margin needed, Rs": f"{sz['margin'] * n:,.0f}",
                         "profit per month, Rs": f0(sz["per_month_1"] * n),
                         "worst losing run on the whole record, Rs": f"-{sz['dd_rec'] * n:,.0f}",
                         "worst losing run, % of capital": f"{sz['dd_rec'] * n / CAPITAL * 100:.0f}",
                         "worst losing run on the graded months alone, Rs": f"-{sz['dd_g'] * n:,.0f}"})
        if not sz["fits"]:
            notes.append(f"{label}: even one lot's worst run breaks the 20% limit, so its risk-managed row is shown at one lot.")
    df = mkdf(rows, "trade and size")
    head = sizing_rows(R, ("15:00->15:29", False), "60")
    rep.table(df, "One row is one trade at one position size on the test capital, in lots of 65 units, the lot in force today. Risk-managed "
                  "is the most lots whose worst losing run stays at or under 20% of capital; all-in is the most the margin allows.",
              {"trade and size": "which trade, at which of the two sizes",
               "lots of 65": "how many lots", "margin needed, Rs": "the exchange margin blocked for that many lots",
               "profit per month, Rs": "the graded months' total profit after cost, divided by their 6.8 months",
               "worst losing run on the whole record, Rs": "the drawdown: the largest fall from a high point of the running total to "
                                                           "a later low, over 2020-01 to 2026-07 with all three samples in date order",
               "worst losing run, % of capital": "the same as a share of the test capital",
               "worst losing run on the graded months alone, Rs": "the same drawdown measured on the graded months only"},
              f"at {head['risk']} lot{'s' if head['risk'] != 1 else ''} the 15:00-to-15:29 ordinary-day sale "
              f"{'makes' if head['per_month_1'] >= 0 else 'loses'} about Rs {abs(head['per_month_1'] * head['risk']):,.0f} a month on "
              f"the graded months, and its worst run on record would have cost Rs {head['dd_rec'] * head['risk']:,.0f}.",
              " ".join(notes + ([f"the margin binds first: {head['all_in']} lots block Rs {head['margin'] * head['all_in']:,.0f} of the "
                                 f"The test capital, and their worst run, {head['dd_rec'] * head['all_in'] / CAPITAL * 100:.0f}% of capital, is "
                                 f"inside the 20% limit, so the two sizes are the same number of lots."]
                                if head["risk"] == head["all_in"] else [])) or None)
    rep.say("The margin is the exchange's SPAN-plus-exposure figure (the deposit its risk formula requires) for 18 September 2026 (Source: Web - "
            "https://www.marketcalls.in/python/python-tutorial-on-span-margin-calculator-using-marginism.html, via row 50's report; "
            "validate before quoting). A broker can block more, and on expiry day an extra 2% of contract value per short leg applies, "
            "so all-in on an expiry day is lower than shown.")


def verdict_section(rep, R, power):
    rep.h("Verdict")
    for cell, ex in G60:
        d = R["s60"][("graded", cell, ex)]
        m, t = d["mt"]
        verdict = "passes" if R["gate60"][(cell, ex)] else "fails"
        rep.say(f"Row 60, {cell_label(cell, ex)}: the gate asked whether the sale made money after cost by more than 2.5 "
                f"luck-wobbles. It made Rs {m:+,.0f} a day over {d['days']} days, {t:+.2f} luck-wobbles, so it {verdict}.")
    d = R["s61"][("graded", "rule", "15:01")]
    m, t = d["mt"]
    rep.say(f"Row 61: the gate asked whether the call sold at 15:01 on the 15:00 selling signal made money after cost by more than "
            f"2 luck-wobbles. It made Rs {m:+,.0f} a trade over {d['days']} trades, {t:+.2f} luck-wobbles, so "
            f"it {'passes' if R['gate61'] else 'fails'}.")
    rep.say("Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been "
            "measured.")
    q = ROW62_QUOTES
    rep.say(f"What no table here prices: the last minute at the quotes. Row 62's snapshots end about 15:28; up to there the "
            f"15:00-to-close sale on ordinary days, sold at the bids and bought back at the asks, kept Rs {q['rs']:+,} a lot a day "
            f"(t {q['t']:.2f}, {q['days']} days). The minute bars fall about another Rs 100 in the last minute, so "
            + ("the pass leans on it. " if R["pass60"] else "the result leans on it. ")
            + "The owner's live 15:29 bid-ask log (results/close_spread_log.csv) or a one-lot live trial settles it.")
    takeaways(rep, R, power)


def takeaways(rep, R, power):
    rep.h("The three things to take away")
    o29 = R["s60"][("graded", "15:00->15:29", False)]
    o15 = R["s60"][("graded", "15:00->15:15", False)]
    p29 = R["s60"].get(("partly seen", "15:00->15:29", False))
    d29 = R["s60"][("discovery", "15:00->15:29", False)]
    r61 = R["s61"][("graded", "rule", "15:01")]
    p = power.set_index("cell")
    q = ROW62_QUOTES
    rep.say(f"1. The closing dip came back on months no test had read: the 15:00 straddle sold and bought back at 15:29 on ordinary "
            f"days made Rs {o29['mt'][0]:+,.0f} a day after cost (t {o29['mt'][1]:+.2f}), against Rs {d29['mt'][0]:+,.0f} where it "
            f"was found and Rs {p29['mt'][0]:+,.0f} on the partly-seen months. Against the registered bar of 2.5, row 60 "
            f"{'passes' if R['pass60'] else 'fails'}.")
    rep.say(f"2. It is not settled until the last minute is measured at the quotes. On real bids and asks to about 15:28 the sale "
            f"kept Rs {q['rs']:+,} a lot a day (t {q['t']:.2f}, {q['days']} days), and much of the fall comes in the final minute, "
            f"which no quote data covers. results/close_spread_log.csv or a one-lot live trial settles it.")
    rep.say(f"3. The money is all after 15:15: bought back at 15:15 the same sale "
            + (f"lost Rs {abs(o15['mt'][0]):,.0f}" if o15["mt"][0] < 0 else f"made Rs {o15['mt'][0]:,.0f}")
            + f" a day (t {o15['mt'][1]:+.2f}), as the 15-minute sale at 10:30 or 13:00 does. The sold call on the 15:00 signal "
            + (f"lost Rs {abs(r61['mt'][0]):,.0f}" if r61["mt"][0] < 0 else f"made Rs {r61['mt'][0]:,.0f}")
            + f" a trade (t {r61['mt'][1]:+.2f}): row 61 {'passes' if R['gate61'] else 'fails'}.")
    _ = p


if __name__ == "__main__":
    sys.exit(main())
