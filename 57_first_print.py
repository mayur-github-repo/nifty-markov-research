"""
Step 57 - the first print, minute by minute, on five years of REAL one-minute NIFTY option chains.

WHY THIS FILE EXISTS
Two tests found the first traded price of a NIFTY option each morning too high. Row 48 (378 expiry days of NSE's daily
file) sold the at-the-money straddle at the day's first trade and held it to settlement: Rs +2,076 a lot a day on
2024-2026 at t 2.79, but one minute later the straddle was already 14.5% cheaper. Row 52 (240 days of one-strike minute
prices) found the first print rich on ordinary days too, 5.5% above the price a minute later on 155 of 187 days, and a
call sold at the first print and bought back at 09:30 made Rs +988 a day on paper at t 4.89, while the same call sold
one minute later lost money. Everything hinges on whether a retail order could be filled near that first price. No
file shows queue position. The best historical proxy is how much of the richness is still there at the 09:16 bar's
first trade, about 60 seconds late, and at 09:17. This file measures it on every day of the Kaggle chains, 2020-01-01
to 2024-10-31, every strike, one-minute bars, no bid or ask (licence unknown, so private research only).

ROADMAP ROW 57, AS REGISTERED 2026-10-01 BEFORE THESE CHAINS WERE READ FOR ANY TEST (printed in the report as written)
| 57 | FIVE YEARS OF REAL MINUTE OPTION PRICES, part 2: the first print, minute by minute (registered 2026-10-01
before these chains were read for any test) | on every day, the at-the-money straddle at the 09:15 bar's first trade
against the 09:15 close, the 09:16 bar's first trade, and the 09:16, 09:17, 09:18, 09:20, 09:25 and 09:30 closes, by
days to expiry and by year, with checks that the first print is not a data artefact: its volume, its match with
NSE's official daily open, and whether it scales with the overnight gap. Then the two sell trades it implies, each
entered at the first trade, at the 09:16 bar's first trade (about 60 seconds late) and at the 09:17 bar's first
trade: the at-the-money call bought back at 09:30, and on expiry days row 48's straddle held to settlement at the
index's official close | data/options/kaggle_ayushsacri, as row 56 | 2020-01 to 2024-10, with 2020-2022 and
2023-2024 shown apart | The discount broker charges plus the same half-spread range | the realistic retail version, entered at
the 09:16 bar's first trade, makes money after cost with t above 2 over the five years; if only the first-trade
version does, the edge belongs to whoever is fastest and row 49 stays the only way to settle it | not run | PROPOSED |

THE MEASUREMENTS (expands row 57; fixed before the full run; this block is printed in the report as written)
    days       every file in data/options/kaggle_ayushsacri from 2020-01-01 to 2024-10-31, read one day at a time
               through option_chain_loader.load_chain (the nearest weekly expiry, every strike that traded), keeping
               strikes within 300 points of the money. Dropped, each counted: the four Diwali Muhurat evenings (no
               09:15 session); the two Saturday disaster-recovery drill sessions, 2024-03-02 and 2024-05-18 (not
               ordinary sessions); any day on which a price this file needs is not a real trade (below). 2021-02-24
               is kept: NSE halted that day at 11:40 for a technical fault, long after 09:30, and its morning is whole.
    clock      bars are labelled at the start of the minute: the bar stamped 09:15 covers 09:15:00-09:15:59. "The
               first trade" is the 09:15 bar's OPEN, the day's first print. "The 09:16 first trade" is the 09:16 bar's
               open, the first print at or after 09:16:00, about 60 seconds late; "the 09:17 first trade" likewise,
               about 2 minutes late. "The HH:MM close" is that bar's last trade, at HH:MM:59 or before.
    strike     K0 = the 50-point strike nearest the index's 09:15 open (the 09:15 bar's open in data/NIFTY
               50_minute.csv; ties to the lower strike). K = the strike nearest that open at which BOTH the call and
               the put traded in the 09:15 bar; if K is not K0 it is counted as a nearby strike; if no such strike
               lies within 100 points the day is dropped. The same K is used at every later minute and for all three
               entries, so the entry time changes the price paid and nothing else.
    real trade every price used is a bar that exists in the file, a minute in which that contract traded; no price is
               carried forward. A day missing any at-the-money call or put bar at 09:15, 09:16, 09:17, 09:18, 09:20,
               09:25 or 09:30 is dropped from everything and counted.
    days to    trading days after the date up to and including the contract's expiry, on the calendar of the chain
    expiry     files without the Muhurat evenings and the drill Saturdays; the expiry is the date in the symbol, or the
               last trading day before it when that date is a holiday (the June 2023 monthly, labelled 29-Jun, expired
               on 28-Jun). 0 = expiry day; groups 0, 1, 2, 3, 4 or more.
    1 RICHNESS the straddle (call + put at K) at the first trade against the 09:15 close, the 09:16 first trade, the
               09:16 close, the 09:17 first trade (the third entry), and the 09:17, 09:18, 09:20, 09:25 and 09:30
               closes. Fall = first trade minus the later price, in Rs a lot of 75; percent = the average fall over
               the average first trade (rows 48 and 52's definition); days it fell; t-stat across days. By days to
               expiry and by year. WHAT IS LEFT at an entry = that entry's price minus the 09:30 close, Rs a lot, and
               as a share of the first trade's own fall to the 09:30 close. THE NORMAL PACE OF DECAY, for scale: the
               fall from the 09:30 close to the 09:45 close, the next 15 minutes (a day whose 09:45 bar is not a real
               trade is left out of this one figure only).
    HEADLINE   "still too high a minute later" is YES for a kind of day (ordinary, expiry) when the straddle falls
    ANSWER     more from the 09:16 first trade to the 09:30 close than from the 09:30 close to the 09:45 close, with
               t above 2 on the per-day difference. YES if both kinds of day, NO if neither, otherwise ONLY ON EXPIRY
               DAYS or ONLY ON ORDINARY DAYS.
    2 CHECKS   (a) VOLUME: units traded in the 09:15 bar of the at-the-money call and put against the 09:16 bar, the
               median minute from 09:16 to 09:30 and the day's median minute; the first minute's share of the first
               15; and the richness on the days whose first minute was thinnest, middle and busiest against later
               minutes (thirds of the days). (b) NSE'S OPEN: on every date that the bhavcopy extracts
               nifty_expiry_day_chains.csv and nifty_weekly_entry_chains.csv share with this data (same date, expiry,
               strike and type, contracts traded), the 09:15 open of the at-the-money call and put against NSE's
               official open, equal within Rs 0.05. (c) THE GAP: gap = the index's 09:15 open over the previous
               official close (data/NIFTY 50_day.csv), minus 1; the fall to the 09:16 first trade by gap band, down
               and up apart, and the Spearman rank correlation of each day's percent fall with the gap's size; and
               each leg's own fall with half the index's move over the same 60 seconds taken out (the at-the-money
               delta), since a stale first print would show as a call too cheap after a gap up and a put too cheap
               after a gap down. (d) AWAY FROM THE MONEY: the same fall at the straddles 50, 100 and 200 points
               either side of K, and in the cheaper leg of each alone, on the days both legs traded at 09:15 and 09:16.
    3 TRADES   each entered three ways, at the first trade, the 09:16 first trade and the 09:17 first trade, at K:
               (a) SELL the at-the-money call, buy it back at the 09:30 close, every day;
               (b) expiry days only, row 48's trade: SELL the at-the-money call and put and hold to settlement;
               payoff = |the index's official close that day (data/NIFTY 50_day.csv, the settlement price) - K|.
               For each: trades, trades that made money after cost, profit per trade after cost per lot of 75,
               t-stat, total, worst single day, worst losing run; the five years, and 2020-2022 and 2023-2024 apart.
    cost       costs.option_round_trip at the discount broker on the real premiums: (a) (sale x 75, purchase x 75, legs=1);
               (b) (premium x 75, payoff x 75, legs=2), as row 48. PLUS a half-spread per unit per leg per side:
               Rs 0.50 primary, Rs 0.25 and Rs 1.00 beside it. (a) pays it on 2 sides of 1 leg, (b) on the entry
               side of 2 legs: Rs 75 a lot either way at Rs 0.50. The half-spread that takes each profit to zero is
               reported.
    PASS       per trade: the 09:16-first-trade version makes money after cost at the Rs 0.50 half-spread with t
               above 2 over the five years (t on rupees per lot per trade). Row 57 passes if either trade does. If
               only the first-trade version does, the edge belongs to whoever is fastest, and row 49, watching the
               live order book, is the only way to settle whether a retail order can reach it.
    sizing     the test capital; margin ASSUMED at 10% of notional for the single short call and 13% for the straddle
               (x the five-year average index x 75); risk-managed = the most lots whose worst losing run over the
               five years stays at or under 20% of capital; all-in = the most lots the margin allows; rupees per
               month = the five-year total over its 58 months x lots.
    check      row 48 tie-out: on the expiry days both files hold, this file's first-trade straddle against row 48's
               own price_days() on NSE's daily file (48_expiry_day.py, loaded read-only through importlib).

KNOWN LIMITS, stated up front
    A one-minute bar is not a quote: there is no bid or ask, so the half-spread is an assumption, and at 09:15 the
    spread is at its widest. The 09:16 bar's open is the first print after 09:16:00 by whoever traded then; it is not
    proof that a retail order would have filled there. The bars cannot say whether the richness is gone in 5 seconds
    or in 55. The data holds only the nearest weekly expiry. Real lot sizes were 75, then 50, then 25 in this window;
    every rupee figure is for a lot of 75, as in row 48. costs.option_round_trip charges exchange fees on the
    settlement leg of (b), which is not a trade (a few rupees).

Run:
  .venv/bin/python 57_first_print.py            (prints the report; about two minutes)
  .venv/bin/python 57_first_print.py --save     (also writes results/57_first_print.md)
  flags: --limit N (the first N days only, for a quick check; never saved as the result)

THE SPREAD: each leg pays costs.option_half_spread(its minute, its days to expiry) on each side it trades, row 62's
measured medians (results/62_real_spread.md); the settlement of (b) is not a trade and pays none.

ADDED AFTER THE FIRST RUN, never part of the grade: three follow-up checks that read the three flagged artefact
checks. (1) The index level implied by the first prints of the at-the-money call and put (strike + call - put)
against the index's own 09:15 open, and the same at the 09:16 first trade, by gap band. (2) The busy-minute thirds on
flat days only (open within 0.25% of the last close). (3) Out-of-the-money strangles, the put below and the call above
K at 50, 100 and 200 points, which carry almost no exposure to the index's first-minute move.
"""
import argparse
import bisect
import importlib.util
import re
import textwrap
import time

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import costs
from mclib import CAPITAL, DATA, DD_LIMIT, LOT, ROOT, Report, load_official_daily, of, rs, size_on_capital, worst_run_rs
from option_chain_loader import available_days, load_chain

WRAP = 140
START, END = pd.Timestamp("2020-01-01"), pd.Timestamp("2024-10-31")
STEP, MAX_DIST, KEEP = 50, 100, 300
MEASURED = "measured"                # THE spread basis: costs.option_half_spread at each leg's minute (row 62)
MARGIN_CALL, MARGIN_STRADDLE = 10.0, 13.0
DRILL = {pd.Timestamp("2024-03-02"), pd.Timestamp("2024-05-18")}
EARLY_LAST_YEAR = 2022               # 2020-2022 against 2023-2024
MONTHS = 58                          # 2020-01 to 2024-10
MONTHS_LATE = 22                     # 2023-01 to 2024-10
BHAV = {"expiry-day file": DATA / "options" / "nifty_expiry_day_chains.csv",
        "weekly entry-day file": DATA / "options" / "nifty_weekly_entry_chains.csv"}


def hm(s: str) -> int:
    return int(s[:2]) * 60 + int(s[3:5])


M15, M16, M29, M30, M45, M1529 = hm("09:15"), hm("09:16"), hm("09:29"), hm("09:30"), hm("09:45"), hm("15:29")
FIELD = {"open": 0, "high": 1, "low": 2, "close": 3, "volume": 4}
# every price point: key -> (label, minute, field of that minute's bar)
POINT = {"o15": ("the first trade", "09:15", "open"), "c15": ("09:15 close", "09:15", "close"),
         "o16": ("09:16 first trade", "09:16", "open"), "c16": ("09:16 close", "09:16", "close"),
         "o17": ("09:17 first trade", "09:17", "open"), "c17": ("09:17 close", "09:17", "close"),
         "c18": ("09:18 close", "09:18", "close"), "c20": ("09:20 close", "09:20", "close"),
         "c25": ("09:25 close", "09:25", "close"), "c30": ("09:30 close", "09:30", "close"),
         "c45": ("09:45 close", "09:45", "close")}
LATER = ["c15", "o16", "c16", "o17", "c17", "c18", "c20", "c25", "c30"]
NEED = ["o15", "c15", "o16", "c16", "o17", "c17", "c18", "c20", "c25", "c30"]
OFFSETS = (-200, -100, -50, 0, 50, 100, 200)
ENTRIES = ("o15", "o16", "o17")
ENTRY_NAME = {"o15": "the first trade", "o16": "the 09:16 first trade, about 60 seconds late",
              "o17": "the 09:17 first trade, about 2 minutes late"}
ENTRY_SHORT = {"o15": "the first trade", "o16": "the 09:16 first trade", "o17": "the 09:17 first trade"}
HOW_FAST = {"c15": "within the first minute, by the last trade of the 09:15 bar", "o16": "by 09:16:00",
            "c16": "within two minutes", "o17": "by 09:17:00", "c17": "within three minutes",
            "c18": "within four minutes", "c20": "within six minutes", "c25": "within eleven minutes",
            "c30": "only by 09:30"}
OK_EXACT, OK_NEAR = "priced at the strike nearest the index open", "priced at a nearby strike (within 100 points)"
ST_MUHURAT = "dropped: Diwali Muhurat evening, no 09:15 session"
ST_DRILL = "dropped: Saturday disaster-recovery drill session"
ST_NOSTRIKE = "dropped: no strike within 100 points had both legs trade at 09:15"
ST_MISSING = "dropped: a needed at-the-money bar is not a real trade"


def say(rep, text):
    lines = textwrap.wrap(text, WRAP)
    if len(lines) > 4:
        print(f"[style] paragraph of {len(lines)} lines: {text[:60]}...")
    rep.text("\n".join(lines))


def table(rep, df):
    """Cells exactly as formatted (tabulate is told not to re-read numbers, so the + signs stay)."""
    rep.parts.append(df.to_markdown(index=True, disable_numparse=True) + "\n")
    print(df.to_string())


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def row57_text():
    doc = __doc__
    return " ".join(doc[doc.index("| 57 |"):doc.index("THE MEASUREMENTS")].split())


def registered_cells(line):
    """The cells written at registration (number, idea, rule, data, split, cost, gate); result and status change later."""
    return [" ".join(c.split()) for c in re.split(r"(?<!\\)\|", line)[1:8]]


def check_row57():
    live = next((ln for ln in (ROOT / "research" / "roadmap.md").read_text().splitlines() if ln.startswith("| 57 |")), "")
    same = registered_cells(live) == registered_cells(row57_text())
    print("[row 57] the header's copy matches research/roadmap.md" if same
          else "[row 57] WARNING: the header's copy of row 57 differs from research/roadmap.md")
    return same


def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def c0(x):
    return f"{x:,.0f}" if np.isfinite(x) else "n/a"


def pct(x):
    return f"{x:.1f}" if np.isfinite(x) else "n/a"


def nearest_strike(s: float) -> int:
    lo = np.floor(s / STEP) * STEP
    return int(lo) if s - lo <= lo + STEP - s else int(lo + STEP)


# ----------------------------------------------------------------------------- one day
def read_day(day, s_open):
    raw = load_chain(day)
    ts = raw["timestamp"]
    raw = raw.assign(m=ts.dt.hour.to_numpy() * 60 + ts.dt.minute.to_numpy())
    k0 = nearest_strike(s_open)
    out = {"expiry_label": pd.Timestamp(raw["expiry"].iloc[0]), "K0": k0, "n_strikes": int(raw["strike"].nunique())}
    near = raw[(raw["strike"] >= k0 - KEEP) & (raw["strike"] <= k0 + KEEP)]
    legs15 = near[near["m"] == M15].groupby("strike")["type"].nunique()
    cands = [int(k) for k, n in legs15.items() if n == 2]
    if not cands:
        return {**out, "status": ST_NOSTRIKE}
    K = min(cands, key=lambda k: (abs(k - s_open), k))
    if abs(K - k0) > MAX_DIST:
        return {**out, "status": ST_NOSTRIKE}
    out["K"] = K
    early = near[near["m"] <= M45]
    lk = {(s, t, m): (o, h, l, c, v) for s, t, m, o, h, l, c, v in zip(
        early["strike"].to_numpy(), early["type"].to_numpy(), early["m"].to_numpy(), early["open"].to_numpy(),
        early["high"].to_numpy(), early["low"].to_numpy(), early["close"].to_numpy(), early["volume"].to_numpy())}
    for off in OFFSETS:
        for leg in ("CE", "PE"):
            for key, (_, clock, field) in POINT.items():
                bar = lk.get((K + off, leg, hm(clock)))
                out[f"{leg}{off}_{key}"] = float(bar[FIELD[field]]) if bar else np.nan
    for leg in ("CE", "PE"):
        bar = lk[(K, leg, M15)]
        out[f"{leg}_h15"], out[f"{leg}_l15"] = float(bar[1]), float(bar[2])
        a = raw[(raw["strike"] == K) & (raw["type"] == leg)]
        v = dict(zip(a["m"].to_numpy(), a["volume"].to_numpy()))
        later = [v[x] for x in range(M16, M30 + 1) if x in v]
        first15 = sum(v.get(x, 0) for x in range(M15, M29 + 1))
        sess = [v[x] for x in v if M15 <= x <= M1529]
        out[f"{leg}_v15"] = float(v.get(M15, np.nan))
        out[f"{leg}_v16"] = float(v.get(M16, np.nan))
        out[f"{leg}_vlater"] = float(np.median(later)) if later else np.nan
        out[f"{leg}_vmaxlater"] = float(max(later)) if later else np.nan
        out[f"{leg}_share15"] = v.get(M15, 0) / first15 if first15 else np.nan
        out[f"{leg}_vday"] = float(np.median(sess)) if sess else np.nan
    miss = sorted({POINT[k][1] for k in NEED for leg in ("CE", "PE") if not np.isfinite(out[f"{leg}0_{k}"])})
    out["missing"] = ", ".join(miss)
    out["status"] = ST_MISSING if miss else (OK_EXACT if K == k0 else OK_NEAR)
    return out


def build(limit=None):
    all_days = available_days(START, END)
    days = all_days[:limit] if limit else all_days
    mn = pd.read_csv(DATA / "NIFTY 50_minute.csv", parse_dates=["date"]).set_index("date").sort_index()
    mn = mn.loc[START - pd.Timedelta(days=10): END + pd.Timedelta(days=1)]
    day_of = mn.index.normalize()
    first_bar = pd.Series(mn.index, index=mn.index).groupby(day_of).min()
    o15 = mn["open"][mn.index.strftime("%H:%M") == "09:15"]
    o15.index = o15.index.normalize()
    o16 = mn["open"][mn.index.strftime("%H:%M") == "09:16"]
    o16.index = o16.index.normalize()
    daily = load_official_daily("2019-06-01")
    prev_close = daily["close"].shift(1)
    muhurat = {d for d in all_days if first_bar.get(d) is None or first_bar[d].strftime("%H:%M") != "09:15"}
    cal = [d for d in all_days if d not in muhurat and d not in DRILL]
    cal_set = set(cal)
    rows, t0 = [], time.time()
    for i, d in enumerate(days, 1):
        base = {"date": d}
        if d in muhurat:
            rows.append({**base, "status": ST_MUHURAT})
            continue
        if d in DRILL:
            rows.append({**base, "status": ST_DRILL})
            continue
        s_open = float(o15[d])
        r = read_day(d, s_open)
        e = r["expiry_label"]
        eff = e if e in cal_set else cal[bisect.bisect_right(cal, e) - 1]
        dte = bisect.bisect_right(cal, eff) - bisect.bisect_right(cal, d)
        rows.append({**base, **r, "S_open": s_open, "S16": float(o16.get(d, np.nan)), "S_day_open": daily.loc[d, "open"],
                     "S_set": daily.loc[d, "close"], "S_prev": prev_close.loc[d], "expiry": eff, "dte": dte})
        if i % 200 == 0 or i == len(days):
            print(f"[read] {i}/{len(days)} days, {time.time() - t0:.0f}s", flush=True)
    w = pd.DataFrame(rows).set_index("date")
    return w, cal


# ----------------------------------------------------------------------------- the trades
def half_spread(minute, dte):
    """Rs a unit, one leg, one side: the measured half-spread for that clock minute and days to expiry (costs.py, row 62)."""
    return np.array([costs.option_half_spread(minute, int(d)) for d in dte], float)


def call_spread(p, entry):
    """One leg, sold at the entry minute and bought back at the 09:30 close: the half-spread paid on both sides, Rs a lot."""
    return (half_spread(POINT[entry][1], p["dte"]) + half_spread("09:30", p["dte"])) * LOT


def straddle_spread(p, entry):
    """Two legs sold at the entry minute and held to settlement, which is not a trade: Rs a lot."""
    return 2 * half_spread(POINT[entry][1], p["dte"]) * LOT


def call_trade(p, entry, h):
    """h = MEASURED for the result, 0.0 only for the break-even half-spread."""
    e, x = p[f"CE0_{entry}"] * LOT, p["CE0_c30"] * LOT
    sp = call_spread(p, entry) if h == MEASURED else 2 * h * LOT
    return e - x - costs.option_round_trip(e, x, legs=1) - sp


def straddle_trade(p, entry, h):
    prem = (p[f"CE0_{entry}"] + p[f"PE0_{entry}"]) * LOT
    pay = (p["S_set"] - p["K"]).abs() * LOT
    sp = straddle_spread(p, entry) if h == MEASURED else 2 * h * LOT
    return prem - pay - costs.option_round_trip(prem, pay, legs=2) - sp


def stats(x: pd.Series) -> dict:
    if len(x) == 0:
        return {"n": 0, "win": 0, "mean": np.nan, "t": np.nan, "total": 0.0, "worst": np.nan, "worst_date": None, "run": 0.0}
    return {"n": len(x), "win": int((x > 0).sum()), "mean": float(x.mean()), "t": tstat(x), "total": float(x.sum()),
            "worst": float(x.min()), "worst_date": x.idxmin(), "run": worst_run_rs(x.values)}


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    same57 = check_row57()
    w, cal = build(a.limit)
    ok = w["status"].isin([OK_EXACT, OK_NEAR])
    p = w[ok].copy()
    N = len(p)
    dte = p["dte"].to_numpy()
    exp, ordy = dte == 0, dte > 0
    yr = p.index.year.to_numpy()

    def S(key, off=0):
        return (p[f"CE{off}_{key}"] + p[f"PE{off}_{key}"]).to_numpy(float)

    first = S("o15") * LOT
    fall = {k: first - S(k) * LOT for k in LATER}

    groups = [("every day", np.ones(N, bool)), ("ordinary days, 1 or more days to expiry", ordy),
              ("expiry days, 0 days to expiry", exp), ("1 day to expiry", dte == 1), ("2 days to expiry", dte == 2),
              ("3 days to expiry", dte == 3), ("4 or more days to expiry", dte >= 4)] + \
             [(f"{y}", yr == y) for y in sorted(set(yr))]

    def rich(m, k):
        f = fall[k][m]
        return {"fall": f.mean(), "pct": f.mean() / first[m].mean() * 100, "fell": int((f > 0).sum()), "n": int(m.sum()),
                "t": tstat(f)}

    R = {(g, k): rich(m, k) for g, m in groups if m.sum() > 0 for k in LATER}
    left = {k: (S(k) - S("c30")) * LOT for k in ENTRIES}              # what is left at an entry, above the 09:30 close
    c45ok = np.isfinite(S("c45"))
    norm = (S("c30") - S("c45")) * LOT                                   # the next 15 minutes' fall
    excess = left["o16"] - norm                                          # the headline test, per day
    kinds = {"ord": ordy, "exp": exp}
    H = {}
    for kk, m in kinds.items():
        mm_ = m & c45ok
        H[kk] = {"left16": left["o16"][m].mean(), "left17": left["o17"][m].mean(), "rich30": fall["c30"][m].mean(),
                 "first": first[m].mean(), "norm": norm[mm_].mean(), "ex": excess[mm_].mean(), "ex_t": tstat(excess[mm_]),
                 "n45": int(mm_.sum()), "share15": fall["c15"][m].mean() / fall["c30"][m].mean() if fall["c30"][m].mean() > 0 else np.nan,
                 "left16_t": tstat(left["o16"][m])}
        H[kk]["yes"] = bool(H[kk]["ex"] > 0 and H[kk]["ex_t"] > 2)
    if H["ord"]["yes"] and H["exp"]["yes"]:
        answer = "YES"
    elif not H["ord"]["yes"] and not H["exp"]["yes"]:
        answer = "NO"
    else:
        answer = "ONLY ON EXPIRY DAYS" if H["exp"]["yes"] else "ONLY ON ORDINARY DAYS"

    def fast(m):
        base = fall["c30"][m].mean()
        if not base > 0:
            return None
        for k in LATER:
            if fall[k][m].mean() / base >= 0.5:
                return k
        return "c30"

    # ------------------------------------------------------------------ the trades
    T, SPR = {}, {}
    for tag, fn, mask in (("call", call_trade, np.ones(N, bool)), ("straddle", straddle_trade, exp)):
        sub = p[mask]
        for e in ENTRIES:
            for h in (0.0, MEASURED):
                T[(tag, e, h)] = fn(sub, e, h)
            SPR[(tag, e)] = (call_spread if tag == "call" else straddle_spread)(sub, e)
    early = lambda x: x[x.index.year <= EARLY_LAST_YEAR]
    late = lambda x: x[x.index.year > EARLY_LAST_YEAR]
    ST = {(tag, e, per): stats(f(T[(tag, e, MEASURED)])) for tag in ("call", "straddle") for e in ENTRIES
          for per, f in (("all", lambda x: x), ("early", early), ("late", late))}
    gate = {tag: bool(ST[(tag, "o16", "all")]["mean"] > 0 and ST[(tag, "o16", "all")]["t"] > 2) for tag in ("call", "straddle")}
    first_ok = {tag: bool(ST[(tag, "o15", "all")]["mean"] > 0 and ST[(tag, "o15", "all")]["t"] > 2) for tag in ("call", "straddle")}
    passed = gate["call"] or gate["straddle"]
    fastest_only = any(first_ok[t] and not gate[t] for t in ("call", "straddle"))

    # sizing
    idx_mean = float(p["S_open"].mean())
    margin = {"call": MARGIN_CALL / 100 * idx_mean * LOT, "straddle": MARGIN_STRADDLE / 100 * idx_mean * LOT}
    SZ = {}
    for tag in ("call", "straddle"):
        for e in ENTRIES:
            x = T[(tag, e, MEASURED)]
            sz = size_on_capital(x.values, margin[tag])
            sz["month1"] = x.sum() / MONTHS
            sz["month1_late"] = late(x).sum() / MONTHS_LATE
            sz["worst_day"] = float(x.min())
            SZ[(tag, e)] = sz

    # ------------------------------------------------------------------ artefact checks
    # (a) volume
    V = {}
    for leg in ("CE", "PE"):
        v15, v16, vl, vmx, sh, vd = (p[f"{leg}_{c}"].to_numpy(float) for c in ("v15", "v16", "vlater", "vmaxlater", "share15", "vday"))
        V[leg] = {"v15": np.nanmedian(v15), "v16": np.nanmedian(v16), "vlater": np.nanmedian(vl),
                  "ratio": np.nanmedian(v15 / vl), "share": np.nanmedian(sh), "busiest": int(np.nansum(v15 >= vmx)),
                  "n": int(np.isfinite(vmx).sum()), "vday_ratio": np.nanmedian(v15 / vd)}
    ratio_day = (p["CE_v15"] + p["PE_v15"]).to_numpy(float) / (p["CE_vlater"] + p["PE_vlater"]).to_numpy(float)
    terc = pd.qcut(ratio_day, 3, labels=["thinnest", "middle", "busiest"])
    VT = {}
    for lab in ("thinnest", "middle", "busiest"):
        m = np.asarray(terc == lab)
        VT[lab] = {"n": int(m.sum()), "ratio": float(np.median(ratio_day[m])), "pct": fall["o16"][m].mean() / first[m].mean() * 100,
                   "fall": fall["o16"][m].mean(), "t": tstat(fall["o16"][m])}
    pos = []
    for leg in ("CE", "PE"):
        hi, lo, op = p[f"{leg}_h15"].to_numpy(float), p[f"{leg}_l15"].to_numpy(float), p[f"{leg}0_o15"].to_numpy(float)
        rng = hi > lo
        pos.append(((op - lo) / np.where(rng, hi - lo, 1.0))[rng])
    pos = np.concatenate(pos)
    open_is_high = float(np.mean(np.concatenate([np.isclose(p[f"{l}0_o15"], p[f"{l}_h15"]) for l in ("CE", "PE")])) * 100)

    # (b) NSE's official open
    NB = {}
    for name, path in BHAV.items():
        b = pd.read_csv(path, parse_dates=["date", "expiry"])
        b = b[b["type"].isin(["CE", "PE"]) & (b["contracts"] > 0)].copy()
        b["strike"] = b["strike"].astype(float)
        b = b.drop_duplicates(["date", "expiry", "strike", "type"]).set_index(["date", "expiry", "strike", "type"])["open"]
        legs, match, gaps, dates = 0, 0, [], set()
        for d, r in p.iterrows():
            for leg in ("CE", "PE"):
                key = (d, r["expiry_label"], float(r["K"]), leg)
                if key in b.index:
                    legs += 1
                    dates.add(d)
                    g = abs(float(b.loc[key]) - r[f"{leg}0_o15"])
                    gaps.append(g)
                    match += int(g <= 0.05)
        NB[name] = {"days": len(dates), "legs": legs, "match": match, "worst": max(gaps) if gaps else np.nan}

    # (c) the overnight gap
    gap = (p["S_open"] / p["S_prev"] - 1).to_numpy(float) * 100
    bands = [("down 1% or more", gap <= -1), ("down 0.5% to 1%", (gap > -1) & (gap <= -0.5)),
             ("down 0.25% to 0.5%", (gap > -0.5) & (gap <= -0.25)), ("within 0.25% either way", (gap > -0.25) & (gap < 0.25)),
             ("up 0.25% to 0.5%", (gap >= 0.25) & (gap < 0.5)), ("up 0.5% to 1%", (gap >= 0.5) & (gap < 1)),
             ("up 1% or more", gap >= 1)]
    dS = (p["S16"] - p["S_open"]).to_numpy(float)
    c_first, p_first = p["CE0_o15"].to_numpy(float) * LOT, p["PE0_o15"].to_numpy(float) * LOT
    c_adj = (p["CE0_o15"] - p["CE0_o16"]).to_numpy(float) * LOT + 0.5 * dS * LOT
    p_adj = (p["PE0_o15"] - p["PE0_o16"]).to_numpy(float) * LOT - 0.5 * dS * LOT
    fin = np.isfinite(dS)
    day_pct = fall["o16"] / first * 100
    rho_abs = spearmanr(np.abs(gap), day_pct).correlation
    rho_sgn = spearmanr(gap, day_pct).correlation

    # (d) away from the money
    AW = []
    for off in OFFSETS:
        cols = [f"{l}{off}_{k}" for l in ("CE", "PE") for k in ("o15", "o16")]
        m = np.all(np.isfinite(p[cols].to_numpy(float)), axis=1)
        f0 = S("o15", off)[m] * LOT
        f1 = f0 - S("o16", off)[m] * LOT
        cheap = "PE" if off < 0 else "CE" if off > 0 else None
        if cheap:
            l0 = p[f"{cheap}{off}_o15"].to_numpy(float)[m] * LOT
            l1 = l0 - p[f"{cheap}{off}_o16"].to_numpy(float)[m] * LOT
            cheap_pct = l1.mean() / l0.mean() * 100
            cheap_first = l0.mean()
        else:
            cheap_pct = cheap_first = np.nan
        AW.append({"off": off, "n": int(m.sum()), "first": f0.mean(), "fall": f1.mean(), "pct": f1.mean() / f0.mean() * 100,
                   "fell": int((f1 > 0).sum()), "cheap": cheap, "cheap_first": cheap_first, "cheap_pct": cheap_pct})

    # the four checks' verdicts, from the numbers alone
    qm = (gap > -0.25) & (gap < 0.25)
    quiet = {"pct": fall["o16"][qm].mean() / first[qm].mean() * 100, "t": tstat(fall["o16"][qm])}
    up, dn = (gap >= 0.5) & fin, (gap <= -0.5) & fin
    stale = {"call_up": c_adj[up].mean() / c_first[up].mean() * 100 if up.sum() else np.nan,
             "put_down": p_adj[dn].mean() / p_first[dn].mean() * 100 if dn.sum() else np.nan}
    nse_legs, nse_match = sum(v["legs"] for v in NB.values()), sum(v["match"] for v in NB.values())
    CHK = {"nse": bool(nse_legs > 0 and nse_match / nse_legs >= 0.99),
           "volume": bool(V["CE"]["ratio"] >= 1 and V["PE"]["ratio"] >= 1),
           "thin": bool(VT["busiest"]["fall"] > 0 and VT["busiest"]["t"] > 2),
           "gap": bool(quiet["pct"] > 0 and quiet["t"] > 2),
           "stale": bool(stale["call_up"] > 0 and stale["put_down"] > 0),
           "strikes": all(r["pct"] > 0 for r in AW)}
    PASS_NAME = {"nse": "the first trades are NSE's own official open", "volume": "the first minute trades more than a "
                 "later one", "thin": "the richness is there on the busiest mornings", "gap": "the richness is there without a gap",
                 "stale": "no leg looks stale after a gap", "strikes": "it is there at every strike tried"}
    DOUBT_NAME = {"nse": "the first trades do not match NSE's official open",
                  "volume": "the first minute trades less than a later one",
                  "thin": "on the third of mornings with the busiest first minute the richness is smaller and within luck",
                  "gap": "the richness needs an overnight gap",
                  "stale": "after gaps of 0.5% or more the leg the gap favoured prints too cheap, the mark of a stale price",
                  "strikes": "the straddle 200 points from the money shows no fall"}
    passes = [PASS_NAME[k] for k, v in CHK.items() if v]
    doubts = [DOUBT_NAME[k] for k, v in CHK.items() if not v]
    CHECK_VERDICT = ("; ".join(passes) if passes else "none passes") + ("; but " + "; ".join(doubts) if doubts else "")
    print("[check] artefact checks:", CHK)

    # FOLLOW-UP CHECKS, added after the first run to read the three flagged checks; never part of the grade
    syn15 = (p["K"] + p["CE0_o15"] - p["PE0_o15"] - p["S_open"]).to_numpy(float)     # index implied by the first prints
    syn16 = (p["K"] + p["CE0_o16"] - p["PE0_o16"] - p["S16"]).to_numpy(float)       # ... and by the 09:16 first trades
    SYN = {lab: {"n": int((m & fin).sum()), "s15": float(np.median(syn15[m & fin])), "s16": float(np.median(syn16[m & fin])),
                 "share": float(np.median((syn15 / (p["S_prev"] - p["S_open"]).to_numpy(float))[m & fin]))}
           for lab, m in (("down", gap <= -0.5), ("flat", qm), ("up", gap >= 0.5))}
    FT = {}
    for lab in ("thinnest", "middle", "busiest"):
        m = np.asarray(terc == lab) & qm
        FT[lab] = {"n": int(m.sum()), "pct": fall["o16"][m].mean() / first[m].mean() * 100, "t": tstat(fall["o16"][m]),
                   "gap_share": float(np.mean(np.abs(gap[np.asarray(terc == lab)]) >= 0.5) * 100)}
    STR = []
    for off in (50, 100, 200):
        cols = [f"PE{-off}_o15", f"PE{-off}_o16", f"CE{off}_o15", f"CE{off}_o16"]
        m = np.all(np.isfinite(p[cols].to_numpy(float)), axis=1)
        f0 = (p[f"PE{-off}_o15"] + p[f"CE{off}_o15"]).to_numpy(float)[m] * LOT
        f1 = f0 - (p[f"PE{-off}_o16"] + p[f"CE{off}_o16"]).to_numpy(float)[m] * LOT
        STR.append({"off": off, "n": int(m.sum()), "pct": f1.mean() / f0.mean() * 100, "t": tstat(f1), "first": f0.mean()})
    print("[follow-up] synthetic:", SYN, "\n[follow-up] flat-day thirds:", FT, "\n[follow-up] strangles:", STR)

    # row 48 tie-out
    tie = None
    try:
        f48 = load("f48", "48_expiry_day.py")
        exp_days = list(p.index[exp])
        chains = pd.read_csv(f48.EXTRACT, parse_dates=["date", "expiry", "fetched"])
        chains = chains[chains["date"].isin(exp_days)]
        have = [d for d in exp_days if d in set(chains["date"])]
        _, p48 = f48.price_days(have, load_official_daily("2019-01-01"), chains)
        both = p48.index.intersection(p.index[exp])
        mine = T[("straddle", "o15", MEASURED)].reindex(both)
        same = both[p48.loc[both, "K"].to_numpy() == p.loc[both, "K"].to_numpy()]
        tie = {"n": len(both), "n_exp": int(exp.sum()), "mine": float(mine.mean()), "theirs": float(p48.loc[both, "net_open"].mean()),
               "same_k": len(same), "mine_same": float(mine.reindex(same).mean()),
               "theirs_same": float(p48.loc[same, "net_open"].mean()),
               "max_gap_same": float((mine.reindex(same) - p48.loc[same, "net_open"]).abs().max())}
        print(f"[check] row 48 tie-out on {tie['n']} shared expiry days: this file Rs {tie['mine']:+,.0f}, row 48 Rs "
              f"{tie['theirs']:+,.0f}; same strike on {tie['same_k']}")
    except Exception as ex:                                    # the tie-out is a check, never the result
        print(f"[check] row 48 tie-out not run: {ex}")

    # ================================================================== the report
    name = "57_first_print" if not a.limit else "57_first_print_LIMITED"
    rep = Report(name, "Step 57 - the first print, minute by minute, on five years of real one-minute option prices",
                 a.save and not a.limit)
    ho, he = H["ord"], H["exp"]

    def above(x):
        return f"Rs {abs(x):,.0f} a lot {'above' if x >= 0 else 'below'}"

    line1 = (f"Is the first option price of the day still too high a minute later, on five years of REAL prices? {answer}. "
             f"At the 09:16 bar's first trade, about 60 seconds after the open, the at-the-money straddle stood "
             f"{above(ho['left16'])} its 09:30 price on ordinary days and {above(he['left16'])} on expiry days; at the "
             f"first trade it had stood Rs {ho['rich30']:,.0f} and Rs {he['rich30']:,.0f} above it. Its normal decay over "
             f"the next 15 minutes, 09:30 to 09:45, is Rs {ho['norm']:,.0f} and Rs {he['norm']:,.0f}.")
    sc, ss = ST[("call", "o16", "all")], ST[("straddle", "o16", "all")]
    zc, zs = SZ[("call", "o16")], SZ[("straddle", "o16")]

    def month_txt(sz):
        v = sz["month1"] * sz["risk_lots"]
        return (f"{'earning' if v >= 0 else 'losing'} Rs {abs(v):,.0f} a month on the test capital at {sz['risk_lots']} "
                f"lot{'s' if sz['risk_lots'] != 1 else ''}, worst run Rs {sz['risk_dd']:,.0f}")

    ans2 = "YES" if passed else "NO"
    line2 = (f"Does selling 60 seconds late, at the 09:16 bar's first trade, make money after cost? {ans2}. The at-the-money "
             f"call bought back at 09:30 {'makes' if sc['mean'] >= 0 else 'loses'} Rs {abs(sc['mean']):,.0f} a lot a day "
             f"(t {sc['t']:.2f}), {month_txt(zc)}; the expiry-day straddle held to settlement "
             f"{'makes' if ss['mean'] >= 0 else 'loses'} Rs {abs(ss['mean']):,.0f} a day (t {ss['t']:.2f}), {month_txt(zs)}"
             f"{', but its t is below 2, so it is not proven' if not passed and ss['mean'] > 0 else ''}.")
    rep.headline = "\n".join(textwrap.wrap(line2, WRAP)) + "\n\n" + "\n".join(textwrap.wrap(line1, WRAP))   # money question first, as a YES/NO
    print("\n" + rep.headline)

    c15s, c16s, c17s = ST[("call", "o15", "all")], ST[("call", "o16", "all")], ST[("call", "o17", "all")]
    s15s, s16s, s17s = ST[("straddle", "o15", "all")], ST[("straddle", "o16", "all")], ST[("straddle", "o17", "all")]
    ro, re_ = R[("ordinary days, 1 or more days to expiry", "o16")], R[("expiry days, 0 days to expiry", "o16")]
    say(rep, f"What was tested. On {N:,} trading days from January 2020 to October 2024 of real one-minute prices, the "
             f"at-the-money straddle (a call plus a put at the strike nearest the index) was priced at the first print, "
             f"the day's first trade at 09:15:00, and at nine later moments to 09:30. Two sales were then entered at the "
             f"first trade, 60 seconds late and 2 minutes late, to see what a slower order keeps.")
    say(rep, f"What happened. Sixty seconds in, the straddle stood {pct(ro['pct'])}% (Rs {ro['fall']:,.0f} a lot) below its "
             f"first trade on ordinary days and {pct(re_['pct'])}% (Rs {re_['fall']:,.0f}) on expiry days. The call sold at the "
             f"first trade makes Rs {c15s['mean']:+,.0f} a day at a t-stat of {c15s['t']:.2f} (the average over its luck-"
             f"wobble; above 2 is rarely luck); sold 60 seconds late, Rs {c16s['mean']:+,.0f} (t {c16s['t']:.2f}).")
    say(rep, f"The expiry-day straddle held to settlement (the index's official close, which fixes the payout) makes Rs "
             f"{s15s['mean']:+,.0f} a day at the first trade (t {s15s['t']:.2f}) and Rs {s16s['mean']:+,.0f} sold 60 seconds "
             f"late (t {s16s['t']:.2f}). The first prints are real trades, NSE's own official open for "
             f"{nse_match:,} of {nse_legs:,} calls and puts compared. " + ("A realistic late entry clears the gate." if passed else
             ("FAIL: the proven money is in the first minute, and it belongs to whoever is fastest." if fastest_only
              else "FAIL: no entry clears the gate.")))

    # ------------------------------------------------------------------ the rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    doc = __doc__
    rep.text("```\n" + doc[doc.index("ROADMAP ROW 57"):doc.index("Run:")].rstrip() + "\n```")
    if not same57:
        say(rep, "WARNING: the header's copy of row 57 differs from research/roadmap.md.")

    # ------------------------------------------------------------------ coverage
    rep.h("The data, and which days it covers", 2)
    say(rep, f"Source: Kaggle ayushsacri NIFTY option chains, version 1, read through option_chain_loader.py: one file a "
             f"trading day, the nearest weekly expiry, every strike that traded, one-minute bars, no bid or ask; licence "
             f"unknown, so private research only. Index: data/NIFTY 50_minute.csv for the 09:15 open, data/NIFTY 50_day.csv "
             f"for the official close.")
    say(rep, "One row is one outcome for a trading day in the window: priced, or dropped and why.")
    order = [OK_EXACT, OK_NEAR, ST_MISSING, ST_NOSTRIKE, ST_MUHURAT, ST_DRILL]
    cnt = w["status"].value_counts()
    ct = pd.DataFrame([{"outcome": o, "days": str(int(cnt.get(o, 0))), "share": f"{cnt.get(o, 0) / len(w) * 100:.1f}%"}
                       for o in order] + [{"outcome": "trading days in the window", "days": str(len(w)), "share": "100%"}])
    table(rep, ct.set_index("outcome"))
    miss = w[w["status"] == ST_MISSING]
    miss_txt = "; ".join(f"{d.date()} (no trade at {r['missing']})" for d, r in miss.head(8).iterrows())
    say(rep, f"What this table says: {of(N, len(w))} days carry real trades for both at-the-money legs at every minute "
             f"the tests need, {int(exp.sum())} of them expiry days." + (f" Dropped for a missing bar: {miss_txt}"
             + (" and others." if len(miss) > 8 else ".") if len(miss) else ""))
    say(rep, f"The index's 09:15 open that picks the strike equals NSE's official daily open on "
             f"{of(np.isclose(p['S_open'], p['S_day_open'], atol=0.051).sum(), N)} of these days.")

    # ------------------------------------------------------------------ 1. richness
    rep.h("1. How rich the first trade is, and how fast it fades", 2)
    say(rep, f"The fall is the first trade minus the later price, for one lot of 75 calls plus 75 puts, and the percent is "
             f"that fall over the first trade. The straddle cost Rs {ho['first']:,.0f} a lot at the first trade on an average "
             f"ordinary day and Rs {he['first']:,.0f} on an expiry day.")
    say(rep, "One row is one later moment; each cell is how far the straddle had fallen from the first trade by then, on "
             "ordinary days and on expiry days, and on how many days it was lower.")
    rows = []
    for k in LATER:
        o_, e_ = R[("ordinary days, 1 or more days to expiry", k)], R[("expiry days, 0 days to expiry", k)]
        rows.append({"price at": POINT[k][0], "ordinary days: fall, Rs a lot": rs(o_["fall"]),
                     "ordinary days: fall, % of the first trade": pct(o_["pct"]), "ordinary days: days it was lower": of(o_["fell"], o_["n"]),
                     "expiry days: fall, Rs a lot": rs(e_["fall"]), "expiry days: fall, % of the first trade": pct(e_["pct"]),
                     "expiry days: days it was lower": of(e_["fell"], e_["n"])})
    table(rep, pd.DataFrame(rows).set_index("price at"))
    ko, ke = fast(ordy), fast(exp)
    r15o, r15e = R[("ordinary days, 1 or more days to expiry", "c15")], R[("expiry days, 0 days to expiry", "c15")]
    say(rep, f"What this table says: 60 seconds in, at the 09:16 first trade, the straddle was Rs "
             f"{R[('ordinary days, 1 or more days to expiry', 'o16')]['fall']:,.0f} a lot cheaper on ordinary days and Rs "
             f"{R[('expiry days, 0 days to expiry', 'o16')]['fall']:,.0f} on expiry days (t "
             f"{R[('ordinary days, 1 or more days to expiry', 'o16')]['t']:.1f} and {R[('expiry days, 0 days to expiry', 'o16')]['t']:.1f}).")
    say(rep, f"Against row 52: on one year of 2025-2026 prices it found the straddle 5.5% lower at the 09:15 close on ordinary "
             f"days and 15.2% on expiry days; these five years give {r15o['pct']:.1f}% and {r15e['pct']:.1f}%. Why the later year "
             f"was richer is not established here.")
    say(rep, f"How fast it goes: by the last trade of the first minute the straddle had already made {ho['share15'] * 100:.0f}% "
             f"of its fall to 09:30 on ordinary days and {he['share15'] * 100:.0f}% on expiry days, so most of the richness is "
             + (f"gone {HOW_FAST.get(ko, 'never')} on both kinds of day." if ko == ke else
                f"gone {HOW_FAST.get(ko, 'never')} on ordinary days and {HOW_FAST.get(ke, 'never')} on expiry days.")
             + " One-minute bars cannot say whether that takes 5 seconds or 55.")
    say(rep, "One row is a group of days, by days to expiry (trading days left before the weekly contract settles) and by "
             "year; the cells are the percent fall from the first trade at four moments, then the rupees at the 60-seconds-"
             "late entry and what is still left there above the 09:30 price.")
    rows = []
    for g, m in groups:
        if m.sum() == 0:
            continue
        r16 = R[(g, "o16")]
        rows.append({"days": g, "days counted": str(int(m.sum())), "straddle at the first trade, Rs a lot": c0(first[m].mean()),
                     "% lower at the 09:15 close": pct(R[(g, 'c15')]["pct"]), "% lower at the 09:16 first trade": pct(r16["pct"]),
                     "% lower at the 09:17 first trade": pct(R[(g, 'o17')]["pct"]), "% lower at the 09:30 close": pct(R[(g, 'c30')]["pct"]),
                     "fall by the 09:16 first trade, Rs a lot": rs(r16["fall"]), "days it was lower then": of(r16["fell"], r16["n"]),
                     "left at the 09:16 first trade, above the 09:30 close, Rs a lot": rs(left["o16"][m].mean())})
    table(rep, pd.DataFrame(rows).set_index("days"))
    yrs = [(g, R[(g, "o16")]["pct"]) for g, m in groups if g.isdigit()]
    lo_y, hi_y = min(yrs, key=lambda x: x[1]), max(yrs, key=lambda x: x[1])
    neg = [g for g, m in groups if m.sum() > 0 and R[(g, "o16")]["fall"] <= 0]
    say(rep, f"What this table says: the first trade was above the 09:16 first trade "
             + ("in every group" if not neg else "in every group but " + ", ".join(neg)) + "; by year the fall runs "
             f"from {lo_y[1]:.1f}% ({lo_y[0]}) to {hi_y[1]:.1f}% ({hi_y[0]}). What is left at the 09:16 first trade is "
             f"Rs {ho['left16']:+,.0f} a lot on ordinary days and Rs {he['left16']:+,.0f} on expiry days, against a normal "
             f"15-minute decay of Rs {ho['norm']:,.0f} and Rs {he['norm']:,.0f} (09:30 to 09:45).")
    say(rep, f"The headline test. The straddle's fall from the 09:16 first trade to 09:30, less its fall over the next 15 "
             f"minutes, averages Rs {ho['ex']:+,.0f} a lot on ordinary days (t {ho['ex_t']:.2f}, {ho['n45']} days) and Rs "
             f"{he['ex']:+,.0f} on expiry days (t {he['ex_t']:.2f}, {he['n45']} days), so the answer is {answer}.")

    # ------------------------------------------------------------------ 2. artefact checks
    rep.h("2. Is it a quirk of the data? Four checks", 2)
    say(rep, "(a) Volume. One row is one at-the-money leg; the cells are the median day's units traded in the first minute "
             "and in later minutes, and how the first minute compares.")
    vrows = []
    for leg, lab in (("CE", "the at-the-money call"), ("PE", "the at-the-money put")):
        v = V[leg]
        vrows.append({"leg": lab, "units in the 09:15 minute": c0(v["v15"]), "units in the 09:16 minute": c0(v["v16"]),
                      "units in a later minute, 09:16 to 09:30": c0(v["vlater"]),
                      "first minute as a multiple of a later minute": f"{v['ratio']:.1f}",
                      "first minute's share of the first 15 minutes": f"{v['share'] * 100:.0f}%",
                      "days the first minute was the busiest to 09:30": of(v["busiest"], v["n"])})
    table(rep, pd.DataFrame(vrows).set_index("leg"))
    say(rep, f"What this table says: the first minute {'is no thin print' if CHK['volume'] else 'is thinner than later ones'}; "
             f"it trades {V['CE']['ratio']:.1f} times a later minute's volume on the call and {V['PE']['ratio']:.1f} times on "
             f"the put, and {V['CE']['vday_ratio']:.1f} and {V['PE']['vday_ratio']:.1f} times the day's median minute.")
    say(rep, f"Split into thirds of days by how busy the first minute was against later minutes, the fall by the 09:16 first "
             f"trade is {VT['thinnest']['pct']:.1f}% on the thinnest third, {VT['middle']['pct']:.1f}% on the middle and "
             f"{VT['busiest']['pct']:.1f}% on the busiest (t {VT['busiest']['t']:.1f}), "
             + ("so it is there on the busiest mornings too and is not a thin-minute effect." if CHK["thin"] else
                "so on the busiest mornings it is smaller and within luck of zero (a follow-up below reads this)."))
    say(rep, f"Within its own minute the first trade sits a median {np.median(pos) * 100:.0f}% of the way up the minute's "
             f"range, and is the minute's high on {open_is_high:.0f}% of legs, so the price usually trades on both sides of "
             f"it within those 60 seconds.")
    nb = NB["expiry-day file"], NB["weekly entry-day file"]
    tot_legs, tot_match = nb[0]["legs"] + nb[1]["legs"], nb[0]["match"] + nb[1]["match"]
    worst_gap = np.nanmax([nb[0]["worst"], nb[1]["worst"]]) if tot_legs else np.nan
    say(rep, f"(b) NSE's official open. On the {nb[0]['days']} expiry days and {nb[1]['days']} weekly entry days that NSE's "
             f"daily file on disk shares with this data, the first trade of the at-the-money call and put equals NSE's "
             f"official open on {of(tot_match, tot_legs)} legs" + (f"; the largest gap is Rs {worst_gap:.2f}." if tot_legs else "."))
    say(rep, f"(c) The overnight gap, the index's 09:15 open against the previous official close. One row is a band of gap; "
             f"the leg columns take out half the index's move over the same 60 seconds, the at-the-money delta.")
    grows = []
    for lab, m in bands:
        if m.sum() == 0:
            continue
        mf = m & fin
        grows.append({"overnight gap": lab, "days": str(int(m.sum())), "straddle at the first trade, Rs a lot": c0(first[m].mean()),
                      "fall by the 09:16 first trade, Rs a lot": rs(fall["o16"][m].mean()),
                      "fall, % of the first trade": pct(fall["o16"][m].mean() / first[m].mean() * 100),
                      "days it was lower": of((fall["o16"][m] > 0).sum(), m.sum()),
                      "call, index move taken out, %": pct(c_adj[mf].mean() / c_first[mf].mean() * 100) if mf.sum() else "n/a",
                      "put, index move taken out, %": pct(p_adj[mf].mean() / p_first[mf].mean() * 100) if mf.sum() else "n/a"})
    table(rep, pd.DataFrame(grows).set_index("overnight gap"))
    say(rep, f"What this table says: on days that opened within 0.25% of the last close the straddle still fell "
             f"{quiet['pct']:.1f}% (t {quiet['t']:.1f}), so the richness does not need a gap. The Spearman rank correlation "
             f"(-1 to +1; 0 is no link) of a day's percent fall with the gap's size is {rho_abs:+.2f}, and with its "
             f"direction {rho_sgn:+.2f}.")
    say(rep, f"A stale first print would show as a call too cheap after a gap up, or a put too cheap after a gap down. After "
             f"gaps of 0.5% or more, the call's own fall is {stale['call_up']:.1f}% on up gaps and the put's "
             f"{stale['put_down']:.1f}% on down gaps, "
             + ("both positive: no sign of stale prints." if CHK["stale"] else "so the leg the gap favoured printed too cheap "
                "at 09:15, the mark of a stale print (a follow-up below reads this)."))
    say(rep, "(d) Away from the money. One row is a strike above or below the at-the-money one; the straddle there and its "
             "cheaper, out-of-the-money leg alone, from the first trade to the 09:16 first trade.")
    arows = []
    for r in AW:
        lab = "the at-the-money strike" if r["off"] == 0 else f"{abs(r['off'])} points {'above' if r['off'] > 0 else 'below'}"
        arows.append({"strike": lab, "days": str(r["n"]), "straddle at the first trade, Rs a lot": c0(r["first"]),
                      "fall by the 09:16 first trade, Rs a lot": rs(r["fall"]), "fall, % of the first trade": pct(r["pct"]),
                      "days it was lower": of(r["fell"], r["n"]),
                      "the cheaper leg alone": {"CE": "call", "PE": "put", None: "-"}[r["cheap"]],
                      "cheaper leg at the first trade, Rs a lot": c0(r["cheap_first"]),
                      "cheaper leg's fall, %": pct(r["cheap_pct"])})
    table(rep, pd.DataFrame(arows).set_index("strike"))
    aw_min = min(AW, key=lambda r: r["pct"])
    n_pos = sum(r["pct"] > 0 for r in AW)
    where = ("at the at-the-money strike" if aw_min["off"] == 0 else
             f"{abs(aw_min['off'])} points {'above' if aw_min['off'] > 0 else 'below'} the money")
    say(rep, f"What this table says: the straddle was cheaper 60 seconds after the first trade at {n_pos} of {len(AW)} "
             f"strikes; " + (f"{where} it rose {abs(aw_min['pct']):.1f}% instead" if aw_min["pct"] < 0 else
             f"the smallest fall is {aw_min['pct']:.1f}% of the first trade, {where}")
             + (", so the richness is not a quirk of one strike." if CHK["strikes"] else "."))
    say(rep, "Verdict of the four checks, by the rules set before the run: " + CHECK_VERDICT + ".")
    rep.h("Three follow-up checks, added after the run to read the flagged ones (they change no grade)", 3)
    sd, sf, su = SYN["down"], SYN["flat"], SYN["up"]
    ab = lambda x: ("level with" if abs(x) < 1 else f"{abs(x):.0f} points {'above' if x >= 0 else 'below'}")
    say(rep, f"Stale first prints. A call and a put at one strike imply an index level: the strike plus the call minus the "
             f"put. On the {sd['n']} days that gapped down 0.5% or more, the first prints implied an index a median "
             f"{ab(sd['s15'])} the index's own 09:15 open, and {ab(sd['s16'])} it at the 09:16 first trade; on the {su['n']} "
             f"days that gapped up as far, {ab(su['s15'])} and {ab(su['s16'])}; on the {sf['n']} flat days, "
             + ("level with it both times." if abs(sf["s15"]) < 1 and abs(sf["s16"]) < 1 else
                f"{ab(sf['s15'])} and {ab(sf['s16'])}."))
    say(rep, f"So after a gap the first option prices sit back toward the previous close, as if set before the gap was "
             f"taken in, and catch up within the minute. This data cannot say why. The richness that needs no gap is the flat-day figure, "
             f"{quiet['pct']:.1f}% (t {quiet['t']:.1f}).")
    ftb = FT["busiest"]
    say(rep, f"Busy mornings. {ftb['gap_share']:.0f}% of the busiest-first-minute days opened 0.5% or more away from the last "
             f"close, against {FT['thinnest']['gap_share']:.0f}% of the thinnest. On flat days alone the fall is "
             f"{FT['thinnest']['pct']:.1f}%, {FT['middle']['pct']:.1f}% and {ftb['pct']:.1f}% (t {ftb['t']:.1f}) from the "
             f"thinnest third to the busiest" + (", so busy mornings are rich too once the gap is set aside." if ftb["pct"] > 0
             and ftb["t"] > 2 else ", so even on flat days the busiest mornings are not clearly rich."))
    st_txt = ", ".join(f"{x['pct']:.1f}% at {x['off']}" for x in STR)
    say(rep, f"Away from the money, balanced. An out-of-the-money strangle, the put below and the call above at equal "
             f"distance, carries almost no exposure to the index's first-minute move, which averaged {np.nanmean(dS):+.1f} "
             f"points. Its fall to the 09:16 first trade is {st_txt} points either side (t {min(x['t'] for x in STR):.1f} "
             f"to {max(x['t'] for x in STR):.1f})" + (", so out-of-the-money options are rich at the first print too; a "
             f"straddle 200 points out mixes one leg in the money with one far out of it." if all(x["pct"] > 0 and x["t"] > 2
             for x in STR) else "."))

    # ------------------------------------------------------------------ 3. the trades
    rep.h("3. The two sell trades, after cost", 2)
    say(rep, "Every figure is one lot of 75 after the discount broker's exact charges on the real premiums plus the bid-ask half-spread "
             "(half the gap between the best buying and selling quotes) on each leg and side traded, as row 62 measured it: Rs "
             "0.125 a unit at 09:16-09:20 and Rs 0.10 at 09:30 (Rs 0.075 near expiry); the 09:15 minute itself was never "
             "quoted and keeps a cautious Rs 0.50. A losing run (a drawdown) is the largest fall from a high point of the "
             "running total to a later low.")

    def trade_table(tag, what):
        rows = []
        for e in ENTRIES:
            for per, lab in (("all", "2020 to 2024-10"), ("early", "2020-2022"), ("late", "2023-2024")):
                s = ST[(tag, e, per)]
                rows.append({what: f"sold at {ENTRY_SHORT[e]}, {lab}" + (" (graded)" if e == "o16" and per == "all" else ""),
                             "trades": str(s["n"]), "trades that made money": of(s["win"], s["n"]),
                             "profit per trade, Rs": rs(s["mean"]), "t-stat": f"{s['t']:+.2f}", "total, Rs": rs(s["total"]),
                             "worst single day, Rs": rs(s["worst"]), "worst losing run, Rs": f"-{s['run']:,.0f}"})
        table(rep, pd.DataFrame(rows).set_index(what))

    say(rep, "(a) Sell the at-the-money call, buy it back at the 09:30 close, every day. One row is one entry time over one "
             "stretch of years.")
    trade_table("call", "entry, years")
    say(rep, f"What this table says: sold at the first trade the call makes Rs {c15s['mean']:+,.0f} a day at t "
             f"{c15s['t']:.2f}; 60 seconds late Rs {c16s['mean']:+,.0f} at t {c16s['t']:.2f}; 2 minutes late Rs "
             f"{c17s['mean']:+,.0f} at t {c17s['t']:.2f}.")
    say(rep, "(b) Expiry days only, row 48's trade: sell the at-the-money call and put and hold both to settlement. One row "
             "is one entry time over one stretch of years.")
    trade_table("straddle", "entry, years")
    say(rep, f"What this table says: sold at the first trade the straddle makes Rs {s15s['mean']:+,.0f} an expiry day at t "
             f"{s15s['t']:.2f}; 60 seconds late Rs {s16s['mean']:+,.0f} at t {s16s['t']:.2f}; 2 minutes late Rs "
             f"{s17s['mean']:+,.0f} at t {s17s['t']:.2f}.")
    if tie:
        say(rep, f"Tie-out with row 48: on the {tie['n']} expiry days both files hold, row 48's own code on NSE's daily file "
                 f"makes Rs {tie['theirs']:+,.0f} a day and this file's first-trade straddle Rs {tie['mine']:+,.0f}. They pick "
                 f"the same strike on {of(tie['same_k'], tie['n'])} days, where they make Rs {tie['theirs_same']:+,.0f} and Rs "
                 f"{tie['mine_same']:+,.0f} (largest gap on one day Rs {tie['max_gap_same']:,.0f}); on the others row 48 took the "
                 f"strike nearest NSE's open among strikes that traded at any time that day.")
    say(rep, "The spread. One row is one trade and entry over the five years, at the measured spread.")
    rep.text("- trade, entry: which sale, and when it was entered\n"
             "- measured half-spread paid, Rs a unit: the average half-spread over the leg-sides that cross it (both sides of "
             "the call; the entry side of each straddle leg, since settlement is not a trade)\n"
             "- spread paid a trade, Rs a lot: that half-spread in rupees for one lot of 75\n"
             "- profit per trade after cost, Rs: the average after charges and that spread\n"
             "- t-stat: the average in luck-wobbles; above 2 is rarely luck\n"
             "- half-spread that takes it to zero, Rs a unit: the one even half-spread, on every leg-side, at which the "
             "average would be zero (the break-even spread)")
    srows = []
    for tag, lab in (("call", "call to 09:30"), ("straddle", "expiry straddle to settlement")):
        for e in ENTRIES:
            x = T[(tag, e, MEASURED)]
            be = T[(tag, e, 0.0)].mean() / (2 * LOT)
            srows.append({"trade, entry": f"{lab}, sold at {ENTRY_SHORT[e]}",
                          "measured half-spread paid, Rs a unit": f"{SPR[(tag, e)].mean() / (2 * LOT):.3f}",
                          "spread paid a trade, Rs a lot": c0(SPR[(tag, e)].mean()),
                          "profit per trade after cost, Rs": rs(x.mean()), "t-stat": f"{tstat(x):+.2f}",
                          "half-spread that takes it to zero, Rs a unit": f"{be:.2f}" if be > 0 else "loses at zero spread"})
    table(rep, pd.DataFrame(srows).set_index("trade, entry"))
    erase = {"call": [], "straddle": []}
    for tag, lab in (("call", "the call"), ("straddle", "the expiry straddle")):
        for e in ENTRIES:
            be = T[(tag, e, 0.0)].mean() / (2 * LOT)
            x = T[(tag, e, MEASURED)]
            erase[tag].append(f"sold at {ENTRY_SHORT[e]} it " + ("loses before any spread" if be <= 0 else
                              f"breaks even at Rs {be:.2f} against the Rs {SPR[(tag, e)].mean() / (2 * LOT):.3f} it pays")
                              + f", t {tstat(x):+.2f}")
    say(rep, "What this table says, for the call: " + "; ".join(erase["call"]) + ".")
    say(rep, "For the expiry straddle: " + "; ".join(erase["straddle"]) + ".")

    # ------------------------------------------------------------------ sizing
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One row is one trade and entry. Margin is assumed at {MARGIN_CALL:.0f}% of the contract value for the short "
             f"call and {MARGIN_STRADDLE:.0f}% for the straddle, at the five-year average index of {idx_mean:,.0f} x 75: Rs "
             f"{margin['call']:,.0f} and Rs {margin['straddle']:,.0f} a lot. Risk-managed is the most lots whose worst losing "
             f"run stays at or under {DD_LIMIT * 100:.0f}% of capital; all-in is the most the margin allows.")
    zrows = []
    for tag, lab in (("call", "call to 09:30"), ("straddle", "expiry straddle to settlement")):
        for e in ENTRIES:
            z = SZ[(tag, e)]
            L = z["risk_lots"]
            zrows.append({"trade, entry": f"{lab}, sold at {ENTRY_SHORT[e]}", "risk-managed lots": str(L),
                          "profit per month, Rs": rs(z["month1"] * L),
                          "profit per month in 2023-2024, Rs": rs(z["month1_late"] * L),
                          "worst single day, Rs": rs(z["worst_day"] * L),
                          "worst losing run, Rs": f"-{z['risk_dd']:,.0f}", "worst losing run, % of capital": f"{z['risk_dd_pct']:.0f}",
                          "all-in lots": str(z["all_in_lots"]), "all-in profit per month, Rs": rs(z["month1"] * z["all_in_lots"]),
                          "all-in worst losing run, % of capital": f"{z['all_in_dd_pct']:.0f}"})
    table(rep, pd.DataFrame(zrows).set_index("trade, entry"))
    say(rep, f"What this table says: sold 60 seconds late, the call is {month_txt(zc)}, and the expiry straddle is "
             f"{month_txt(zs)}. The fourteenth review's caution stands: SEBI's 2024 rules add margin on short options on "
             f"expiry day, so the expiry rows overstate the lots. "
             + ("" if zc["fits_limit"] and zs["fits_limit"] else "Where even one lot breaks the 20% limit the row shows one "
                "lot, which is not a size this capital can carry."))

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    vtxt = []
    for tag, lab in (("call", "the call sale"), ("straddle", "the expiry straddle")):
        s = ST[(tag, "o16", "all")]
        vtxt.append(f"{lab} sold at the 09:16 first trade: Rs {s['mean']:+,.0f} a trade at t {s['t']:.2f}, "
                    f"{'PASS' if gate[tag] else 'FAIL'}")
    say(rep, f"{'PASS' if passed else 'FAIL'}. Row 57 needs the realistic entry, the 09:16 bar's first trade, to make money "
             f"after cost with t above 2 over the five years. " + "; ".join(vtxt)[0].upper()
             + "; ".join(vtxt)[1:] + ".")
    say(rep, "Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been "
             "measured.")
    if fastest_only:
        say(rep, "Only the first-trade version makes money with t above 2, so the proven edge belongs to whoever is fastest, "
                 "and row 49, watching the live order book, is the only way to settle whether a retail order can reach it.")
    say(rep, "What no table here prices: the real bid and ask inside the 09:15 minute, which no quote has measured, and "
             "where a retail order stands in the queue at 09:15:00. A one-minute bar shows that someone traded at the first "
             "price, not that you would have.")

    rep.h("The three things to take away", 2)
    every_group = all(R[(g, "o16")]["fall"] > 0 for g, m in groups if m.sum() > 0)
    say(rep, f"1. The first print is {'rich' if R[('every day', 'o16')]['fall'] > 0 else 'not rich'} and it is a real trade: "
             f"on {N:,} days the straddle's first trade stood {pct(R[('every day', 'o16')]['pct'])}% above the price 60 seconds "
             f"later, {'in every year and at every distance from expiry' if every_group else 'though not in every group'}, "
             f"and it is NSE's official open on {of(nse_match, nse_legs)} legs. After an overnight gap part of it is a stale "
             f"first price; on flat days it is {quiet['pct']:.1f}%.")
    gone = (f"{HOW_FAST.get(ko, 'never')} on both kinds of day" if ko == ke else
            f"{HOW_FAST.get(ko, 'never')} on ordinary days and {HOW_FAST.get(ke, 'never')} on expiry days")
    say(rep, f"2. Most of it is gone {gone}. At the 09:16 first trade the straddle stands {above(ho['left16'])} its 09:30 price on ordinary days and "
             f"{above(he['left16'])} on expiry days, where the first trade stood Rs {ho['rich30']:,.0f} and Rs "
             f"{he['rich30']:,.0f} above it.")
    say(rep, f"3. {'PASS' if passed else 'FAIL'}: sold 60 seconds late the call makes Rs {c16s['mean']:+,.0f} a day (t "
             f"{c16s['t']:.2f}) and the expiry straddle Rs {s16s['mean']:+,.0f} (t {s16s['t']:.2f}), against Rs "
             f"{c15s['mean']:+,.0f} and Rs {s15s['mean']:+,.0f} at the first trade. "
             + (("The proven money belongs to whoever is fastest"
                 + (f"; sold 60 seconds late the expiry straddle misses t 2 by a hair ({s16s['t']:.2f})"
                    if 1.9 <= s16s["t"] < 2 else "")
                 + "; row 49's live order book is the only way to settle it.") if fastest_only else ""))
    rep.save()


if __name__ == "__main__":
    main()
