"""
Row 75 - does a strategy's recent performance predict its next month? (the owner's thesis that patterns work for a
while and then change; registered 2026-10-04, run 2026-10-15)

WHAT IT DOES
For each strategy row 75 lists that could be rebuilt faithfully in this session, it rebuilds the trade-by-trade
after-cost profit through that row's own script (or, for rows 60 and 48, from results/79_components.csv, which row 79
rebuilt through their own functions and tied out on 2026-10-15), checks the rebuild against the row's published
headline, adds the trades up by calendar month, and then:
  DESCRIPTIVE  profit by year and half-year, since 2024; rolling 3-, 6- and 12-month profit with luck-wobbles; the best
               and worst 6-month stretches; a cycle check (autocorrelation at lags 1-12, a runs test).
  THE TEST     the timing rule 'trade next month only if the last L months' after-cost profit was above zero',
               L in {2, 3, 6, 12}, L chosen on each strategy's first half of months by the highest Sharpe ratio and
               frozen, graded on its second half against always trading it; the gate is pooled over the strategies'
               second halves with a bootstrap that re-draws whole calendar months.

CHOICES THE REGISTERED ROW LEFT OPEN, fixed here before the test was run (none was changed after seeing a result)
  unit        rupees after cost per lot of 75 for every NIFTY trade (the lot every one of these rows published at;
              the futures trades are one futures lot of 75 at the entry index level). Row 77 (beside only) is per lot
              of 65, as published.
  month       a trade belongs to the calendar month in which it EXITS (when the rupees are booked). Every strategy's
              trades are back to back and never overlap, so every trade booked in month M is closed before the first
              trade booked in month M+1 is opened: the rule never uses a result it could not have known.
  holes       a calendar month inside a strategy's span with no trade at all is a data gap (for example row 60 has no
              minute options for Nov-Dec 2024), not a month of zero profit; it is dropped and the months either side
              are treated as consecutive.
  halves      each strategy's months split in two by count: the first floor(N/2) months choose L, the rest grade it.
  choosing L  all four L are scored on the SAME first-half months, from the 13th month on, so that L = 2 is not
              scored on more months than L = 12. Sharpe ratio = average monthly profit / its standard deviation, with
              a sat-out month counted as zero profit. An L whose timing record never varies is not eligible. Ties go
              to the smaller L.
  grading     second-half months only; the look-back may reach into the first half (it is the past).
  gate        statistic = the average, over every (strategy, second-half month) pair, of the timing rule's monthly
              profit minus always-on's. Luck-wobble = the standard deviation of that statistic over 10,000 bootstrap
              histories, each re-drawing calendar months with replacement and carrying every strategy's value for the
              drawn month together (seed 7). PASS if the statistic is above zero by more than 2 luck-wobbles.
  not graded  the same with L fixed at 6 months for every strategy (the owner's own suggestion); the pooled figure
              with each strategy's rupees divided by its own first-half monthly standard deviation (so that no strategy
              dominates by size); a version with 6-month blocks of consecutive months.
  cycles      autocorrelation at lags 1 to 12 against the band +-2/sqrt(months); Ljung-Box over the 12 lags at once is
              the verdict ('cycle found' if p < 0.05); runs test on good (profit > 0) and bad months.

COSTS, as each row is now priced, from costs.py
  row 60 (A)  the discount broker charges plus the measured half-spread (row 79's rebuild; per day, lot of 75)
  row 48 (C)  the discount broker charges plus Rs 0.50 a unit, costs.py's figure for the unquoted 09:15 minute
  row 17      costs.futures_round_trip (0.0568% of contract value) instead of the 0.10% the row was graded at;
              the tie-out is shown at 0.10%. Futures carry (about 0.13% an event) is not subtracted, as in the row's
              graded 'net' column.
  rows 4, 27  costs.futures_round_trip, as published
  row 45      costs.option_round_trip as published, plus the measured half-spread on both legs at the entry close
              (costs.option_half_spread, Rs 0.10 a unit at two or more days to expiry); held to settlement, so no
              exit spread
  row 77      as published (beside only)

Run:  .venv/bin/python 75_recent_performance.py            (prints only)
      .venv/bin/python 75_recent_performance.py --save     (writes results/75_recent_performance.md, 75_monthly.csv)
      flags: --skip NAME[,NAME] (leave a strategy out by its short key), --draws 10000, --seed 7
Deterministic: the bootstrap uses a fixed seed; nothing is downloaded.
"""
import argparse
import importlib.util
import math
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm

import costs
from mclib import LOT, RESULTS, ROOT, Report, load_official_daily, check_markdown

WRAP = 140
LS = (2, 3, 6, 12)
EVAL_FROM = 12                    # first-half months scored for the choice of L start at the 13th month (index 12)
SINCE = pd.Period("2024-01", "M")

REGISTERED_ROW = """| 75 | DOES RECENT PERFORMANCE PREDICT THE NEXT MONTH? The owner's thesis that patterns work for a while and then change, tested on the project's own strategies (registered 2026-10-04 at the owner's request, before any rolling statistic was computed) | for each strategy listed in the data column, its after-cost profit per month at today's costs (costs.py with the measured spread), rebuilt from its own script. DESCRIPTIVE for each: rolling 3-, 6- and 12-month profit with luck-wobbles, the best and worst 6-month stretches, profit by year and half-year, and a cycle check (autocorrelation of monthly profit at lags 1 to 12, and a runs test of good and bad months). THE TEST: the timing rule 'trade the strategy next month only if its after-cost profit over the last L months was above zero', L in {2, 3, 6, 12} months, L chosen on each strategy's first half of months by the highest Sharpe ratio and frozen, then graded on its second half against always trading it | strategies: the closing dip on NIFTY (row 60, 2020 to 2026-07, before the closing auction), BANKNIFTY (row 64, 2020-2024) and SENSEX (row 70); the expiry-day straddle at the open (row 48) and at 09:16 (row 57); the opening-auction stock fade (row 23's five, and row 63's 160 stocks); turn-of-month (row 17); the overnight long (rows 4 and 27); the 15:00 put (row 56); the weekly straddle on real prices (row 45) | each strategy's first half of months chooses L, its second half grades | after cost as each row is now priced | pooled over the strategies' second halves: the timing rule's monthly profit minus always-on's above zero by more than 2 luck-wobbles (block bootstrap by calendar month, keeping strategies' same months together); reported per strategy | not run | PROPOSED |"""

# short key -> (label used in tables, row, pooled into the gate?)
STRATS = {
    "dip60": ("closing dip, NIFTY (row 60)", 60, True),
    "exp48": ("expiry-day straddle at the open (row 48)", 48, True),
    "tom17": ("turn-of-month long (row 17)", 17, True),
    "on4": ("overnight long, every night (row 4)", 4, True),
    "on27": ("overnight long, up at 15:15 (row 27)", 27, True),
    "wk45": ("weekly straddle, real prices (row 45)", 45, True),
    "fade23": ("five-stock opening fade (row 23)", 23, True),
    "str77": ("Mon-Fri strangle (row 77), beside only", 77, False),
}
SHORT = {"dip60": "dip 60", "exp48": "expiry 48", "tom17": "month-end 17", "on4": "night 4", "on27": "night 27",
         "wk45": "weekly 45", "fade23": "stock fade 23", "str77": "strangle 77 (beside)"}
NOT_INCLUDED = [
    ("the closing dip on BANKNIFTY (row 64)", "its per-day results exist only inside a several-minute, all-processor rebuild from the "
                                              "one-minute BANKNIFTY option chains, with no saved per-day file on disk; this run was set "
                                              "to skip such rebuilds unless already available"),
    ("the closing dip on SENSEX (row 70)", "the same: a one-minute SENSEX option rebuild with no saved per-day file on disk"),
    ("the expiry-day straddle at 09:16 (row 57)", "the same: a one-minute NIFTY option rebuild with no saved per-day file on disk"),
    ("the 15:00 put (row 56)", "the same: a one-minute NIFTY option rebuild with no saved per-day file on disk"),
    ("the 160-stock open-fade basket (row 63)", "its graded forward record is only 2026-05-18 to 2026-09-25, about four months, "
                                                "which cannot be split into a first half that chooses L and a second half that grades it"),
]


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def load_module(fname, alias):
    spec = importlib.util.spec_from_file_location(alias, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2:
        return np.nan
    s = x.std(ddof=1)
    return float(x.mean() / (s / math.sqrt(len(x)))) if s > 0 else np.nan


def rsf(x, dec=0):
    return "" if x is None or not np.isfinite(x) else f"{x:+,.{dec}f}"


def tie(strategy, check, pub, got, same):
    return {"strategy": strategy, "check": check, "published": pub, "rebuilt": got, "same": "yes" if same else "NO"}


# ----------------------------------------------------------------------------- rebuilds: each returns (trades, tie-out rows)
def build_79():
    """Rows 60 (A), 48 (C) and 77 (B) from row 79's components file, rebuilt through their own functions on 2026-10-15."""
    c = pd.read_csv(RESULTS / "79_components.csv", parse_dates=["entry", "exit"])
    pub = {("A", "discovery"): (943, 179, 7.45), ("A", "partly seen"): (190, 208, 3.20), ("A", "graded"): (114, 209, 3.34),
           ("C", "train"): (254, 816, 2.38), ("C", "test"): (124, 2076, 2.79)}
    names = {"A": "dip60", "C": "exp48"}
    ties = []
    for (comp, samp), (n, mu, t) in pub.items():
        x = c.loc[(c["component"] == comp) & (c["sample"] == samp), "pnl_native"]
        got_t = tstat(x)
        same = len(x) == n and round(x.mean()) == mu and round(got_t, 2) == t
        ties.append(tie(STRATS[names[comp]][0], f"{samp}, Rs a day, lot of 75",
                        f"{n} days, Rs {mu:+,}, t {t:.2f}", f"{len(x)} days, Rs {x.mean():+,.0f}, t {got_t:.2f}", same))
    b = c.loc[c["component"] == "B", "pnl"]
    ties.append(tie(STRATS["str77"][0], "every week, Rs a week, lot of 65", "385 weeks, Rs +953",
                    f"{len(b)} weeks, Rs {b.mean():+,.0f}", len(b) == 385 and round(b.mean()) == 953))
    out = {}
    for comp, key, col in (("A", "dip60", "pnl_native"), ("C", "exp48", "pnl_native"), ("B", "str77", "pnl")):
        d = c[c["component"] == comp]
        out[key] = pd.DataFrame({"entry": d["entry"].values, "exit": d["exit"].values, "pnl": d[col].values})
    return out, ties


def build_17():
    m = load_module("17_turn_of_month.py", "row17")
    df = load_official_daily(start="1990-01-01")
    df = df[df["close"].notna()]
    t_pos = m.month_end_positions(df)
    ev10 = m.build_events(df, t_pos, *m.PRIMARY, 0.10, 6.5)            # as graded: 0.10% an event
    oos = ev10[ev10.index >= pd.Timestamp("2015-01-01")]
    t10 = tstat(oos["net"])
    same = len(oos) == 136 and round(oos["net"].mean(), 3) == 0.399 and round(t10, 2) == 2.11
    ties = [tie(STRATS["tom17"][0], "2015 on, % an event after 0.10%", "136 events, +0.399%, t 2.11",
                f"{len(oos)} events, {oos['net'].mean():+.3f}%, t {t10:.2f}", same)]
    rt = costs.futures_rt_pct("discount")
    ev = m.build_events(df, t_pos, *m.PRIMARY, rt, 6.5)                # today's cost from costs.py
    ev = ev[ev.index >= pd.Timestamp("2000-01-01")]                      # pre-2000 is 'completeness only' in row 17
    entry_close = df.loc[ev["entry"], "close"].values
    tr = pd.DataFrame({"entry": ev["entry"].values, "exit": ev["exit"].values,
                       "pnl": ev["net"].values / 100 * entry_close * LOT})
    return tr, ties, rt


def build_04():
    m = load_module("04_overnight_backtest.py", "row04")
    from mclib import add_legs, load_tradeable_daily
    d = add_legs(load_tradeable_daily())
    r, traded, base = m.build_returns(d)
    s = "overnight_all"
    full = m.metrics(r[s], traded[s], base[s])
    msk = r.index >= pd.Timestamp("2022-01-01")
    oos = m.metrics(r[msk][s], traded[msk][s], base[msk][s])
    ties = [tie(STRATS["on4"][0], "whole file, a night", "+0.0542%, Rs +458, t 4.50",
                f"{full['mean_%']:+.4f}%, Rs {full['mean_rs']:+,.0f}, t {full['t']:.2f}",
                round(full["mean_%"], 4) == 0.0542 and round(full["mean_rs"]) == 458 and round(full["t"], 2) == 4.50),
            tie(STRATS["on4"][0], "2022 on, a night", "1,072 nights, Rs +59, t 0.36",
                f"{oos['n']:,} nights, Rs {oos['mean_rs']:+,.0f}, t {oos['t']:.2f}",
                oos["n"] == 1072 and round(oos["mean_rs"]) == 59 and round(oos["t"], 2) == 0.36)]
    tmask = traded[s]
    net = r[s][tmask] - m.COST_RT
    pnl = net / 100 * base[s][tmask] * LOT
    days = list(d.index)
    prev = {days[i]: days[i - 1] for i in range(1, len(days))}
    tr = pd.DataFrame({"entry": [prev[x] for x in pnl.index], "exit": pnl.index, "pnl": pnl.values})
    return tr, ties


def build_27():
    m = load_module("27_overnight_1515.py", "row27")
    d = m.build_days()
    gross, base = m.series(d, "ret_1515", "D1515", True, "c1515")
    split = pd.Timestamp("2022-01-01")
    a = m.stats(gross[gross.index < split], base[base.index < split])
    b = m.stats(gross[gross.index >= split], base[base.index >= split])
    ties = [tie(STRATS["on27"][0], "2015-2021, a night", "Rs +839, t 4.28", f"Rs {a['mean_rs']:+,.0f}, t {a['t']:.2f}",
                round(a["mean_rs"]) == 839 and round(a["t"], 2) == 4.28),
            tie(STRATS["on27"][0], "2022 on, a night", "560 nights, Rs +1,016, t 3.06",
                f"{b['n']:,} nights, Rs {b['mean_rs']:+,.0f}, t {b['t']:.2f}",
                b["n"] == 560 and round(b["mean_rs"]) == 1016 and round(b["t"], 2) == 3.06)]
    net = gross - m.COST_RT
    pnl = net / 100 * base * LOT
    days = list(d.index)
    nxt = {days[i]: days[i + 1] for i in range(len(days) - 1)}
    tr = pd.DataFrame({"entry": pnl.index, "exit": [nxt[x] for x in pnl.index], "pnl": pnl.values})
    return tr, ties


def build_45():
    m = load_module("45_real_price_check.py", "row45")
    m36 = m.load36()
    wk, _skipped, _daily = m.file36_weeks(m36)
    chains = pd.read_csv(m.EXTRACT, parse_dates=["date", "expiry", "fetched"])
    _w, p = m.price_weeks(m36, wk, chains)                              # stored chains only: nothing is fetched
    test = p[p.index >= pd.Timestamp("2024-01-01")]
    st = m36.stats(m.frame_for_stats(test, "real", "real"), "real")
    sf = m36.stats(m.frame_for_stats(p, "real", "real"), "real")
    ties = [tie(STRATS["wk45"][0], "test 2024 on, a week", "124 weeks, Rs +2,115, t 1.33",
                f"{st['n']} weeks, Rs {st['mean_rs']:+,.0f}, t {st['t']:.2f}",
                st["n"] == 124 and round(st["mean_rs"]) == 2115 and round(st["t"], 2) == 1.33),
            tie(STRATS["wk45"][0], "every week since 2019, a week", "376 weeks, Rs +1,028, t 0.93",
                f"{sf['n']} weeks, Rs {sf['mean_rs']:+,.0f}, t {sf['t']:.2f}",
                sf["n"] == 376 and round(sf["mean_rs"]) == 1028 and round(sf["t"], 2) == 0.93)]
    half = np.array([costs.option_half_spread("15:29", int(t)) for t in p["tdays"]])
    spread = 2 * half * LOT                                              # both legs, entry close only
    tr = pd.DataFrame({"entry": p.index, "exit": pd.to_datetime(p["exit"]).values,
                       "pnl": p["net_rs_real"].values - spread})
    return tr, ties, float(np.mean(spread))


def build_23():
    """Row 23's five frozen stock fades on its 2022-01-01 to 2026-05-15 holdout, through its own compute(). Row 23 was frozen and
    published when costs.py charged NSE's equity fee at 0.00297% a side; on 2026-10-02 it became 0.00307%, and row 23's own hard
    check (TRAIN must reproduce the frozen file to four decimals) now stops the script. So the published fee is put back for the
    run, which reproduces row 23's figures exactly, and every trade is then re-priced at today's costs.py by subtracting the
    difference in the round trip (0.00236% of the trade's value). The book is Rs 2 lakh a trade, the test capital over five names,
    as row 23's headline."""
    today_fn = costs.equity_round_trip
    lakh = 100_000

    def published_fn(notional, delivery=False, broker=costs.DEFAULT_BROKER):
        return today_fn(notional, delivery, broker) - (0.0000307 - 0.0000297) * 2 * notional * 1.18

    costs.equity_round_trip = published_fn
    try:
        m = load_module("23_stock_holdout.py", "row23")
        res = m.compute(verbose=False)
        cash_pub = m.CASH_RT
    finally:
        costs.equity_round_trip = today_fn
    cash_today = today_fn(lakh, False) / lakh
    pub = {"MARICO": (505, 270, 6.65), "DABUR": (499, 140, 3.36), "OBEROIRLTY": (556, 157, 2.75), "GODREJCP": (539, 170, 3.65),
           "TRENT": (537, 192, 3.41)}
    ties = []
    for s_, (n, mu, t) in pub.items():
        st = res["per_rule"][s_]
        ties.append(tie(STRATS["fade23"][0], f"{s_}, Rs a trade per Rs 1 lakh", f"{n} trades, Rs {mu:+,}, t {t:.2f}",
                        f"{st['n']} trades, Rs {st['mean_pct'] * 1000:+,.0f}, t {st['t']:.2f}",
                        st["n"] == n and round(st["mean_pct"] * 1000) == mu and round(st["t"], 2) == t))
    hd = res["head"]["all_in"]
    ties.append(tie(STRATS["fade23"][0], "the book, Rs 2 lakh a name", "Rs 18,622 a month, worst run Rs 56,925",
                    f"Rs {hd['per_month_rs']:,.0f} a month, worst run Rs {hd['worst_run_rs']:,.0f}",
                    round(hd["per_month_rs"]) == 18622 and round(hd["worst_run_rs"]) == 56925))
    rows = []
    for s_ in res["five"]:
        t_ = res["trades"][s_]
        net_today = t_["net"].values - (cash_today - cash_pub)
        rows.append(pd.DataFrame({"entry": t_.index, "exit": t_.index, "pnl": net_today * 2 * lakh}))
    tr = pd.concat(rows, ignore_index=True).sort_values("exit").reset_index(drop=True)
    return tr, ties, (cash_pub, cash_today)


# ----------------------------------------------------------------------------- monthly series
def monthly(tr: pd.DataFrame):
    """Rupees and trade count per calendar month of exit; months inside the span with no trade are holes, dropped."""
    per = pd.to_datetime(tr["exit"]).dt.to_period("M")
    g = tr.groupby(per)["pnl"]
    mo = pd.DataFrame({"rs": g.sum(), "trades": g.size()}).sort_index()
    full = pd.period_range(mo.index.min(), mo.index.max(), freq="M")
    holes = [p for p in full if p not in mo.index]
    return mo, holes


def lookback_signal(rs: np.ndarray, L: int) -> np.ndarray:
    """1 if the sum of the previous L months is above zero, 0 if not, NaN while fewer than L months exist."""
    cs = np.concatenate([[0.0], np.cumsum(rs)])
    s = np.full(len(rs), np.nan)
    for i in range(L, len(rs)):
        s[i] = 1.0 if (cs[i] - cs[i - L]) > 0 else 0.0
    return s


def sharpe(x):
    x = np.asarray(x, float)
    sd = x.std(ddof=1) if len(x) > 1 else 0.0
    return float(x.mean() / sd) if sd > 0 else np.nan


def timing_test(mo: pd.DataFrame, fixed_L=None):
    rs = mo["rs"].values
    n = len(rs)
    n1 = n // 2
    sh = {}
    for L in LS:
        sig = lookback_signal(rs, L)
        idx = np.arange(EVAL_FROM, n1)
        sh[L] = sharpe(rs[idx] * sig[idx]) if len(idx) > 2 else np.nan
    eligible = [L for L in LS if np.isfinite(sh[L])]
    if fixed_L is not None:
        L = fixed_L
    else:
        L = max(eligible, key=lambda k: (sh[k], -k)) if eligible else None
    sig = lookback_signal(rs, L)
    idx2 = np.arange(n1, n)
    on = sig[idx2]
    timing = rs[idx2] * on
    d = timing - rs[idx2]
    sd1 = rs[:n1].std(ddof=1)
    return {"L": L, "sharpe": sh, "n1": n1, "first": (mo.index[0], mo.index[n1 - 1]), "second": (mo.index[n1], mo.index[-1]),
            "eval_first": (mo.index[EVAL_FROM], mo.index[n1 - 1]) if n1 > EVAL_FROM else (None, None),
            "months2": mo.index[idx2], "always": rs[idx2], "timing": timing, "d": d, "on": on, "sd1": sd1,
            "signal_all": sig}


def boot_pool(D: pd.DataFrame, draws: int, seed: int, block: int = 1):
    """Pooled average of D's non-missing cells; bootstrap re-draws calendar months (or blocks of consecutive months)."""
    arr = D.values.astype(float)
    mask = np.isfinite(arr)
    vals = np.where(mask, arr, 0.0)
    obs = vals.sum() / mask.sum()
    M = len(D)
    rng = np.random.default_rng(seed)
    if block == 1:
        idx = rng.integers(0, M, size=(draws, M))
    else:
        nb = math.ceil(M / block)
        starts = rng.integers(0, M - block + 1, size=(draws, nb))
        idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(draws, -1)[:, :M]
    sums = np.zeros(draws)
    cnts = np.zeros(draws)
    for k in range(0, draws, 500):                         # in chunks to keep memory small
        sl = idx[k:k + 500]
        sums[k:k + 500] = vals[sl].sum(axis=(1, 2))
        cnts[k:k + 500] = mask[sl].sum(axis=(1, 2))
    stats_ = sums / np.maximum(cnts, 1)
    return float(obs), float(stats_.std(ddof=1)), int(mask.sum())


def boot_one(d: np.ndarray, draws: int, seed: int):
    d = np.asarray(d, float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(draws, len(d)))
    return float(d.mean()), float(d[idx].mean(axis=1).std(ddof=1))


# ----------------------------------------------------------------------------- cycle checks
def autocorr(x: np.ndarray, k: int) -> float:
    x = np.asarray(x, float) - np.mean(x)
    den = (x * x).sum()
    return float((x[k:] * x[:-k]).sum() / den) if den > 0 else np.nan


def ljung_box(x, lags=12):
    n = len(x)
    q = n * (n + 2) * sum(autocorr(x, k) ** 2 / (n - k) for k in range(1, lags + 1))
    return float(q), float(chi2.sf(q, lags))


def runs_test(x):
    good = np.asarray(x) > 0
    n1, n2 = int(good.sum()), int((~good).sum())
    runs = 1 + int((good[1:] != good[:-1]).sum())
    n = n1 + n2
    if n1 == 0 or n2 == 0:
        return runs, np.nan, np.nan
    exp = 2 * n1 * n2 / n + 1
    var = 2 * n1 * n2 * (2 * n1 * n2 - n) / (n * n * (n - 1))
    z = (runs - exp) / math.sqrt(var)
    return runs, exp, float(2 * norm.sf(abs(z)))


# ----------------------------------------------------------------------------- report
def tbl(rep, df, index=True):
    """A markdown table printed exactly as formatted: no re-parsing of numbers, so '7.64' stays '7.64' and '1,247' keeps its comma."""
    rep.parts.append(df.to_markdown(index=index, disable_numparse=True) + "\n")
    print(df.to_string(index=index))


def table_note(rep, row_sentence, columns):
    say(rep, row_sentence)
    rep.text("\n".join(textwrap.fill(f"- {a}: {b}", WRAP, subsequent_indent="  ") for a, b in columns))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--skip", default="", help="comma-separated short keys to leave out: " + ", ".join(STRATS))
    ap.add_argument("--draws", type=int, default=10_000)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    skip = {s.strip() for s in a.skip.split(",") if s.strip()}

    trades, ties, notes = {}, [], {}
    t79, ty = build_79()
    ties += ty
    for k, v in t79.items():
        trades[k] = v
    builders = {"tom17": build_17, "on4": build_04, "on27": build_27, "wk45": build_45, "fade23": build_23}
    for key, fn in builders.items():
        if key in skip:
            continue
        print(f"[rebuild] {key} ...", flush=True)
        res = fn()
        trades[key] = res[0]
        ties += res[1]
        if key == "tom17":
            notes["tom_rt"] = res[2]
        if key == "wk45":
            notes["wk45_spread"] = res[2]
        if key == "fade23":
            notes["fade23_cash"] = res[2]
    for k in list(trades):
        if k in skip:
            trades.pop(k)
    tie_df = pd.DataFrame(ties)
    bad = set(tie_df.loc[tie_df["same"] != "yes", "strategy"])
    used = [k for k in STRATS if k in trades and STRATS[k][0] not in bad]
    dropped_bad = [k for k in STRATS if k in trades and STRATS[k][0] in bad]
    pooled = [k for k in used if STRATS[k][2]]
    lab = {k: STRATS[k][0] for k in STRATS}

    MO, HOLES = {}, {}
    for k in used:
        MO[k], HOLES[k] = monthly(trades[k])
    TT = {k: timing_test(MO[k]) for k in used}
    T6 = {k: timing_test(MO[k], fixed_L=6) for k in used}

    # pooled gate matrices
    def dmatrix(TTX, keys, scale=False):
        cols = {}
        for k in keys:
            r = TTX[k]
            v = r["d"] / r["sd1"] if scale else r["d"]
            cols[lab[k]] = pd.Series(v, index=r["months2"])
        return pd.DataFrame(cols).sort_index()
    D = dmatrix(TT, pooled)
    obs, wob, cells = boot_pool(D, a.draws, a.seed)
    passed = obs > 2 * wob
    obs_s, wob_s, _ = boot_pool(dmatrix(TT, pooled, scale=True), a.draws, a.seed)
    obs_b6, wob_b6, _ = boot_pool(D, a.draws, a.seed, block=6)
    D6 = dmatrix(T6, pooled)
    obs6, wob6, _ = boot_pool(D6, a.draws, a.seed)

    # ------------------------------------------------------------------ the answer
    rep = Report("75_recent_performance", "Row 75 - does a strategy's recent record predict its next month?", a.save)
    verdict = "YES" if passed else "NO"
    rep.headline = (f"Does a strategy's last few months tell you whether to trade it next month? {verdict}. On months it never saw, "
                    f"the rule 'trade it next month only if its last few months made money' did "
                    f"{'better' if obs > 0 else 'worse'} than always trading, by Rs {abs(obs):,.0f} a strategy-month across "
                    f"{len(pooled)} strategies (luck-wobble Rs {wob:,.0f}); the pass mark was 2 luck-wobbles better.")
    rep.headline = textwrap.fill(rep.headline, WRAP)
    print("\n" + rep.headline)
    last_exit = max(pd.to_datetime(trades[k]["exit"]).max() for k in pooled)
    sk = np.concatenate([TT[k]["always"][TT[k]["on"] == 0] for k in pooled])
    tk = np.concatenate([TT[k]["always"][TT[k]["on"] == 1] for k in pooled])
    n_skip, n_trade = len(sk), len(tk)
    skip_avg, trade_avg = (float(sk.mean()) if len(sk) else float("nan")), float(tk.mean())

    say(rep, "Terms are explained in plain words in GLOSSARY.md (project root); the new ones are glossed where they first appear. "
             "Every rupee figure is after cost, per lot of 75 for the NIFTY trades unless it says otherwise.")
    say(rep, "What was asked. You believe a pattern works for a while and then stops, maybe in cycles, so a strategy should be judged "
             "on its recent months. This row tests that on the project's own strategies. Each one's after-cost profit was added up "
             "month by month. Then one simple rule was tried: trade the strategy next month only if its last L months, together, "
             "made money. L was picked from 2, 3, 6 or 12 months on the first half of each strategy's months and then frozen.")
    say(rep, f"What happened. On the later half of the months, which the choice of L never saw, the rule did "
             f"{'better' if obs > 0 else 'worse'} than always trading by Rs {abs(obs):,.0f} a strategy-month on average. "
             f"A 'strategy-month' is one strategy in one month. The luck-wobble (how much that average would move if history were "
             f"re-run with different luck) is Rs {wob:,.0f}, so the result is {obs / wob:+.1f} wobbles. The pass mark was more than "
             f"+2, so the gate {'passes' if passed else 'fails'}.")
    say(rep, "Why skipping can cost money. These strategies make money on average. If one month tells you nothing about the next, "
             "every month you sit out gives up an average month. So a timing rule only pays if the months it skips are losers. "
             + (f"Here they were not: the {n_skip} skipped strategy-months averaged Rs {skip_avg:+,.0f}, against "
                f"Rs {trade_avg:+,.0f} for the {n_trade} months the rule traded. A losing run did not warn of a losing month."
                if not passed else "Here they were, by more than luck explains."))
    say(rep, "Earlier tests agree. Rows 31 and 34 asked the same question of intraday rules and of stock rules ('does what worked "
             "lately keep working next month?') and both answered no.")
    say(rep, f"Data limits. Every pooled series ends on or before {last_exit.date()}. NSE's closing auction, from 2026-08-03, changed "
             f"the last half-hour (row 73), and nothing pooled here covers it. Row 77, shown beside, runs to "
             f"{pd.to_datetime(trades['str77']['exit']).max().date() if 'str77' in trades else 'n/a'} on daily closes.")

    rep.h("The row, as registered (printed as written)", 2)
    rep.text("```\n" + "\n".join(textwrap.wrap(REGISTERED_ROW, 130)) + "\n```")

    rep.h("Choices the registered row left open, fixed in the script before the test was run", 2)
    for line in (
        "Unit: rupees after cost per lot of 75 for every NIFTY trade; the futures trades (rows 17, 4, 27) are one futures lot of 75 "
        "at the index level on entry. Row 23's stock fade is its book of five names at Rs 2 lakh a trade, as published. Row 77 is "
        "per lot of 65, as published, and is shown beside the others, never pooled.",
        "Month: a trade belongs to the month in which it is closed. Each strategy's trades follow one another and never overlap, "
        "so the rule only ever uses results it could have known.",
        "Gaps: a month inside a strategy's span with no trade at all is missing data, not a zero month; it is dropped.",
        "Halves: each strategy's months are split in two by count. The first half picks L; the second half grades it.",
        "Picking L: all four choices are scored on the same first-half months, from the 13th month on, by the Sharpe ratio: the "
        "average monthly profit divided by how much monthly profit swings (higher means steadier). A month sat out counts as zero. "
        "Ties go to the shorter L.",
        f"The gate: the average, over every strategy-month in the second halves, of the rule's profit minus always-on's. Its "
        f"luck-wobble comes from a bootstrap: {a.draws:,} made-up histories, each re-drawing whole calendar months at random "
        f"(with repeats) and keeping every strategy's result for that month together. Pass if above zero by more than 2 wobbles. "
        f"Each strategy's own luck-wobble re-draws its own months the same way.",
    ):
        say(rep, "- " + line)

    # ------------------------------------------------------------------ step zero
    rep.h("Step zero: each strategy reproduces its own published figures", 2)
    table_note(rep, "One row is one published figure. A strategy is used only if every one of its rows says 'yes'.", [
        ("strategy", "the trade and the row that tested it"), ("check", "which part of its record, and the unit"),
        ("published", "the figure in that row's own report"), ("rebuilt", "what this script got through that row's own code"),
        ("same", "yes if they agree to the rounding the report printed")])
    tbl(rep, tie_df.set_index("strategy"), index=True)
    says = ("all rebuilds match their reports, so every figure below is about the same trades those rows graded."
            if not bad else "these strategies did not match and are left out: " + "; ".join(sorted(bad)) + ".")
    say(rep, "What this table says: " + says)
    if "tom_rt" in notes:
        say(rep, f"Worth noticing: row 17 was graded at 0.10% an event. Here it is re-priced at today's futures cost from costs.py, "
                 f"{notes['tom_rt']:.4f}% of contract value. Futures carry is not subtracted, as in the row's graded column.")
    if "fade23_cash" in notes:
        cp, ct = notes["fade23_cash"]
        say(rep, f"Row 23 was frozen and published when costs.py charged NSE's equity fee at 0.00297% a side. Since 2026-10-02 it is "
                 f"0.00307%, and row 23's own hard check now stops its script. So it was run at the published fee, which reproduces "
                 f"it exactly (above), and every trade was then re-priced at today's fee: the round trip goes from {cp * 100:.4f}% to "
                 f"{ct * 100:.4f}% of the trade's value, Rs {(ct - cp) * 200000:.2f} on a Rs 2 lakh trade. Its rupees here are the "
                 f"book of five names at Rs 2 lakh a trade, the test capital in all, as row 23's headline.")
    if "wk45_spread" in notes:
        say(rep, f"Row 45 was published with statutory charges only. Here the measured half-spread is added on both legs at the "
                 f"entry close (costs.py), about Rs {notes['wk45_spread']:,.0f} a lot a week. It is held to settlement, so no exit spread.")

    # ------------------------------------------------------------------ whole record
    rep.h("Each strategy over its whole record, and since 2024", 2)
    rows = []
    for k in used:
        mo = MO[k]
        rs_ = mo["rs"]
        s24 = rs_[rs_.index >= SINCE]
        rows.append({"strategy": lab[k], "months": f"{mo.index[0]} to {mo.index[-1]}", "months with trades": len(mo),
                     "missing months": len(HOLES[k]), "trades": f"{int(mo['trades'].sum()):,}",
                     "Rs a month": rsf(rs_.mean()), "luck-wobble, Rs": f"{rs_.std(ddof=1) / math.sqrt(len(rs_)):,.0f}",
                     "t": f"{tstat(rs_):.2f}", "months that made money": f"{(rs_ > 0).mean() * 100:.0f}%",
                     "since 2024, Rs a month": rsf(s24.mean()) if len(s24) else "",
                     "since 2024, t": f"{tstat(s24):.2f}" if len(s24) > 1 else ""})
    table_note(rep, "One row is one strategy over all the months it has data.", [
        ("months", "first and last calendar month with a closed trade"),
        ("months with trades", "how many months the series has (a count)"),
        ("missing months", "months inside the span with no data at all, dropped (a count)"),
        ("trades", "how many trades in total (a count)"),
        ("Rs a month", "the average month's profit after cost, rupees, one lot (row 23: its five-name book at Rs 2 lakh a trade)"),
        ("luck-wobble, Rs", "how far that average could move by luck alone: the standard deviation of a month divided by the "
                            "square root of the months (rupees)"),
        ("t", "the average divided by its luck-wobble; above 2 is hard to get by chance (no unit)"),
        ("months that made money", "share of months with profit above zero"),
        ("since 2024, Rs a month / t", "the same two figures from January 2024 on")])
    tbl(rep, pd.DataFrame(rows).set_index("strategy"))
    t24 = {k: tstat(MO[k]["rs"][MO[k]["rs"].index >= SINCE]) for k in used}
    strong = [lab[k] for k in used if t24[k] > 2]
    losing = [lab[k] for k in used if MO[k]["rs"][MO[k]["rs"].index >= SINCE].mean() < 0]
    say(rep, "What this table says: since 2024, " + (", ".join(strong) if strong else "none") + " made money by more than 2 "
             "luck-wobbles; " + (", ".join(losing) + " lost money." if losing else "none lost money.")
             + " The rupee columns are not comparable across rows: each strategy is in its own unit (one lot, one futures lot, "
               "or row 23's the test capital book), so compare a strategy with itself over time, and use the t column across strategies.")
    hole_txt = "; ".join(f"{lab[k]}: {', '.join(str(p) for p in HOLES[k])}" for k in used if HOLES[k])
    if hole_txt:
        say(rep, "Worth noticing: missing months, dropped rather than counted as zero: " + hole_txt + ".")

    # ------------------------------------------------------------------ by year and half-year
    rep.h("When each strategy made its money: by year", 2)
    yr = {}
    for k in used:
        s = MO[k]["rs"]
        yr[SHORT[k]] = s.groupby(s.index.year).mean()
    Y = pd.DataFrame(yr).sort_index()
    Y.index.name = "year"
    table_note(rep, "One row is one calendar year; one column is one strategy. A cell is that year's average month, Rs after cost, "
                    "one lot (row 23: its five-name book at Rs 2 lakh a trade); blank means no data that year. Compare a column with "
                    "itself down the years, not across columns.", [("year", "the calendar year of the trade's exit")]
               + [(SHORT[k], lab[k]) for k in used])
    tbl(rep, Y.map(lambda v: rsf(v)), index=True)
    neg = {c: int((Y[c].dropna() < 0).sum()) for c in Y.columns}
    say(rep, "What this table says: losing years per strategy: " + "; ".join(f"{c} {neg[c]} of {Y[c].notna().sum()}" for c in Y.columns) + ".")

    rep.h("By half-year, 2015 on", 2)
    hy = {}
    for k in used:
        s = MO[k]["rs"]
        s = s[s.index >= pd.Period("2015-01", "M")]
        key = [f"{p.year} H{1 if p.month <= 6 else 2}" for p in s.index]
        hy[SHORT[k]] = s.groupby(key).mean()
    H = pd.DataFrame(hy).sort_index()
    H.index.name = "half-year"
    table_note(rep, "One row is one half-year (H1 = January to June, H2 = July to December); a cell is that half-year's average month, "
                    "Rs after cost, one lot (row 23: its the test capital book); blank means no data. Columns are named as in the year table.",
               [("half-year", "the half-year of the trade's exit")])
    tbl(rep, H.map(lambda v: rsf(v)), index=True)
    last4 = H.tail(4)
    say(rep, "What this table says: in the last four half-years on the table, the number of losing half-years per strategy was "
             + "; ".join(f"{c} {int((last4[c].dropna() < 0).sum())} of {int(last4[c].notna().sum())}" for c in H.columns) + ".")

    # ------------------------------------------------------------------ rolling
    rep.h("Rolling 3-, 6- and 12-month profit, and the best and worst 6-month stretches", 2)
    say(rep, "A rolling window is the last few months added up, recomputed every month as the window slides forward. Its luck-wobble "
             "here is the strategy's monthly standard deviation times the square root of the window length: the size of swing luck "
             "alone gives a window that long.")
    rows = []
    roll_csv = []
    for k in used:
        mo = MO[k]
        rs_ = mo["rs"]
        sd = rs_.std(ddof=1)
        r3, r6, r12 = (rs_.rolling(w).sum() for w in (3, 6, 12))
        b6, w6 = r6.idxmax(), r6.idxmin()
        rows.append({"strategy": lab[k],
                     "last 3 months, Rs": f"{r3.iloc[-1]:+,.0f} (wobble {sd * math.sqrt(3):,.0f})",
                     "last 6 months, Rs": f"{r6.iloc[-1]:+,.0f} (wobble {sd * math.sqrt(6):,.0f})",
                     "last 12 months, Rs": f"{r12.iloc[-1]:+,.0f} (wobble {sd * math.sqrt(12):,.0f})",
                     "6-month windows that made money": f"{(r6.dropna() > 0).mean() * 100:.0f}%",
                     "best 6 months, Rs": f"{r6.max():+,.0f} ({b6 - 5} to {b6})",
                     "worst 6 months, Rs": f"{r6.min():+,.0f} ({w6 - 5} to {w6})"})
        tt = TT[k]
        for i, p in enumerate(mo.index):
            roll_csv.append({"strategy": lab[k], "month": str(p), "trades": int(mo["trades"].iloc[i]), "rs": round(rs_.iloc[i], 2),
                             "rolling_3m": round(r3.iloc[i], 2) if np.isfinite(r3.iloc[i]) else "",
                             "rolling_6m": round(r6.iloc[i], 2) if np.isfinite(r6.iloc[i]) else "",
                             "rolling_12m": round(r12.iloc[i], 2) if np.isfinite(r12.iloc[i]) else "",
                             "half": "first" if i < tt["n1"] else "second", "chosen_L": tt["L"],
                             "trade_this_month": ("" if not np.isfinite(tt["signal_all"][i]) else int(tt["signal_all"][i]))})
    table_note(rep, "One row is one strategy, Rs after cost, one lot (row 23: its the test capital book).", [
        ("last 3 / 6 / 12 months, Rs", "the profit of the strategy's last 3, 6 and 12 months of data added up, with the luck-wobble "
                                       "of a window that long in brackets"),
        ("6-month windows that made money", "share of all 6-month stretches in the record whose total was above zero"),
        ("best / worst 6 months, Rs", "the best and worst 6-month total in the record, with the months it covered")])
    tbl(rep, pd.DataFrame(rows).set_index("strategy"))
    lost6 = [k for k in used if MO[k]["rs"].rolling(6).sum().min() < 0]
    say(rep, f"What this table says: {len(lost6)} of {len(used)} strategies have had at least one 6-month stretch that lost money, "
             f"including the ones that made money over the whole record, so a bad half-year on its own does not separate a strategy "
             f"that has stopped working from an ordinary bad patch. The month-by-month rolling figures are in results/75_monthly.csv.")

    # ------------------------------------------------------------------ cycles
    rep.h("Is there a cycle? Autocorrelation and runs", 2)
    say(rep, "Autocorrelation at lag k asks whether a good month tends to be followed, k months later, by another good one: +1 always, "
             "0 not at all, -1 the reverse. On pure luck it lands within about +-2/sqrt(months) of zero 19 times in 20, so with 12 "
             "lags one or two can poke out by chance. The Ljung-Box check scores all 12 lags at once and is the verdict here: "
             "'cycle found' if luck would produce a pattern that strong less than 1 time in 20 (p below 0.05).")
    rows = []
    for k in used:
        x = MO[k]["rs"].values
        band = 2 / math.sqrt(len(x))
        ac = [autocorr(x, j) for j in range(1, 13)]
        _, p = ljung_box(x)
        r = {"strategy": lab[k], "band +-": f"{band:.2f}"}
        for j, v in enumerate(ac, 1):
            r[f"lag {j}"] = f"{v:+.2f}{'*' if abs(v) > band else ''}"
        r["lags outside band"] = sum(abs(v) > band for v in ac)
        r["Ljung-Box p"] = f"{p:.3f}"
        r["verdict"] = "cycle found" if p < 0.05 else "no cycle"
        rows.append(r)
    AC = pd.DataFrame(rows).set_index("strategy")
    table_note(rep, "One row is one strategy's monthly profit series.", [
        ("band +-", "how far from zero luck alone usually leaves an autocorrelation for this many months"),
        ("lag 1 ... lag 12", "the autocorrelation between a month and the month 1 to 12 months later; * marks one outside the band"),
        ("lags outside band", "how many of the 12 poke out (about 0.6 expected by chance)"),
        ("Ljung-Box p", "the chance luck alone gives a pattern this strong across all 12 lags at once (0 to 1)"),
        ("verdict", "'cycle found' if that chance is below 0.05")])
    tbl(rep, AC)
    nc = int((AC["verdict"] == "cycle found").sum())
    say(rep, f"What this table says: {nc} of {len(AC)} strategies show a cycle on the all-lags-at-once check"
             + ("." if nc == 0 else ": " + ", ".join(AC.index[AC['verdict'] == 'cycle found']) + ".")
             + f" With {len(AC)} strategies checked at 1 in 20, about {len(AC) * 0.05:.1f} would be flagged by luck alone.")
    for k in used:
        if AC.loc[lab[k], "verdict"] != "cycle found":
            continue
        x = MO[k]["rs"].values
        band = 2 / math.sqrt(len(x))
        pos = [j for j in range(1, 13) if autocorr(x, j) > band]
        negs = [j for j in range(1, 13) if autocorr(x, j) < -band]
        bits = []
        if pos:
            bits.append(f"good months tend to be followed by good ones {', '.join(map(str, pos))} months later")
        if negs:
            bits.append(f"good months tend to be followed by bad ones {', '.join(map(str, negs))} months later")
        say(rep, f"Worth noticing: in {lab[k]}, " + " and ".join(bits) + ". These links are small (each explains under "
                 f"{max(abs(autocorr(x, j)) for j in range(1, 13)) ** 2 * 100:.0f}% of a month's swing), and the timing test below is "
                 f"what says whether they can be traded.")

    rows = []
    for k in used:
        x = MO[k]["rs"].values
        runs, exp, p = runs_test(x)
        rows.append({"strategy": lab[k], "good months": int((x > 0).sum()), "bad months": int((x <= 0).sum()),
                     "runs seen": runs, "runs expected by luck": f"{exp:.1f}", "p": f"{p:.3f}",
                     "reading": ("good months bunch together" if (p < 0.05 and runs < exp) else
                                 "good and bad alternate more than luck" if (p < 0.05 and runs > exp) else "as luck would arrange them")})
    say(rep, "A runs test counts streaks. A run is an unbroken stretch of good months (profit above zero) or of bad ones. If good "
             "months bunch together there are fewer, longer runs than luck would give; if they alternate there are more.")
    table_note(rep, "One row is one strategy's monthly series.", [
        ("good / bad months", "months with profit above zero / at or below zero (counts)"),
        ("runs seen", "how many unbroken stretches of good or bad months the record has"),
        ("runs expected by luck", "how many there would be on average if the same good and bad months came in random order"),
        ("p", "the chance luck alone gives a count this far from the expected one (0 to 1)"),
        ("reading", "what the count says, in words")])
    tbl(rep, pd.DataFrame(rows).set_index("strategy"))
    nb = sum(r["reading"] != "as luck would arrange them" for r in rows)
    say(rep, f"What this table says: in {len(rows) - nb} of {len(rows)} strategies good and bad months come in the order luck would "
             f"give them" + ("." if nb == 0 else "; the exceptions are " +
                             ", ".join(r["strategy"] for r in rows if r["reading"] != "as luck would arrange them") + "."))

    # ------------------------------------------------------------------ THE TEST
    rep.h("The test: picking L on the first half", 2)
    rows = []
    for k in used:
        tt = TT[k]
        r = {"strategy": lab[k], "first half": f"{tt['first'][0]} to {tt['first'][1]}",
             "months scored": f"{tt['eval_first'][0]} to {tt['eval_first'][1]}"}
        for L in LS:
            r[f"Sharpe, L = {L}"] = f"{tt['sharpe'][L]:.3f}" if np.isfinite(tt["sharpe"][L]) else "not eligible"
        r["Sharpe, always on"] = f"{sharpe(MO[k]['rs'].values[EVAL_FROM:tt['n1']]):.3f}"
        r["chosen L, months"] = tt["L"]
        rows.append(r)
    table_note(rep, "One row is one strategy's first half of months, where L is chosen.", [
        ("first half", "the months that choose L"),
        ("months scored", "the months every L is scored on (from the 13th month, so all four L have a full look-back)"),
        ("Sharpe, L = 2 / 3 / 6 / 12", "the Sharpe ratio of the timing rule with that look-back: average monthly profit divided by "
                                        "its standard deviation, a sat-out month counting as zero (no unit; higher is steadier)"),
        ("Sharpe, always on", "the same for simply trading every month, for comparison; not one of the choices"),
        ("chosen L, months", "the look-back with the highest Sharpe, frozen for the second half")])
    tbl(rep, pd.DataFrame(rows).set_index("strategy"))
    beat = [k for k in used if np.nanmax([TT[k]["sharpe"][L] for L in LS]) > sharpe(MO[k]["rs"].values[EVAL_FROM:TT[k]["n1"]])]
    say(rep, f"What this table says: on its own first half, the best timing rule beat always-on's Sharpe in {len(beat)} of {len(used)} "
             f"strategies. That is in-sample: L was picked on these very months, so the comparison flatters the rule.")

    rep.h("The test: the second half, the timing rule against always trading", 2)
    rows = []
    per = {}
    for k in used:
        tt = TT[k]
        m_, w_ = boot_one(tt["d"], a.draws, a.seed)
        per[k] = (m_, w_)
        rows.append({"strategy": lab[k], "pooled in the gate": "yes" if STRATS[k][2] else "no (beside)",
                     "second half": f"{tt['second'][0]} to {tt['second'][1]}", "months": len(tt["d"]),
                     "chosen L": tt["L"], "months traded": f"{int(np.nansum(tt['on']))} of {len(tt['on'])}",
                     "always on, Rs a month": rsf(tt["always"].mean()), "timing rule, Rs a month": rsf(tt["timing"].mean()),
                     "difference, Rs a month": rsf(m_), "luck-wobble, Rs": f"{w_:,.0f}",
                     "difference in wobbles": f"{m_ / w_:+.2f}" if w_ > 0 else "no months skipped"})
    table_note(rep, "One row is one strategy's second half of months, which the choice of L never saw.", [
        ("pooled in the gate", "whether the strategy counts toward the pass mark; row 77 is not on row 75's list, so it is shown beside"),
        ("second half / months", "the graded months, and how many"),
        ("chosen L", "the look-back frozen from the first half, in months"),
        ("months traded", "how many second-half months the rule said to trade"),
        ("always on, Rs a month", "the average month if the strategy is traded every month, after cost, one lot"),
        ("timing rule, Rs a month", "the average month under the rule; a skipped month counts as zero"),
        ("difference, Rs a month", "timing rule minus always on; above zero means the rule helped"),
        ("luck-wobble, Rs", "how far that difference could move by luck, from re-drawing the strategy's months 10,000 times"),
        ("difference in wobbles", "the difference divided by its luck-wobble; above +2 would be hard to get by chance")])
    tbl(rep, pd.DataFrame(rows).set_index("strategy"))
    helped = [k for k in pooled if per[k][0] > 0]
    big_up = [lab[k] for k in pooled if per[k][0] > 2 * per[k][1]]
    big_dn = [lab[k] for k in pooled if per[k][0] < -2 * per[k][1]]
    say(rep, f"What this table says: the rule beat always-on in {len(helped)} of {len(pooled)} pooled strategies' second halves"
             + (f"; by more than 2 luck-wobbles in {', '.join(big_up)}" if big_up else ", none by more than 2 luck-wobbles")
             + (f". It did worse by more than 2 luck-wobbles in {', '.join(big_dn)}." if big_dn else "."))
    same_as_on = [lab[k] for k in pooled if TT[k]["eval_first"][0] is not None
                  and np.nansum(lookback_signal(MO[k]["rs"].values, TT[k]["L"])[EVAL_FROM:TT[k]["n1"]] == 0) == 0]
    if same_as_on:
        say(rep, "Worth noticing: in " + ", ".join(same_as_on) + " the chosen look-back never sat out a first-half month, so on the "
                 "first half it was the same as always trading; it was picked because the shorter look-backs did worse.")

    rep.h("The gate", 2)
    say(rep, f"The gate asked whether, pooled over the {len(pooled)} strategies' second halves, the timing rule's monthly profit beat "
             f"always trading by more than 2 luck-wobbles. Over {cells} strategy-months it did "
             f"{'better' if obs > 0 else 'worse'} than always trading by Rs {abs(obs):,.0f} a strategy-month, with a luck-wobble of "
             f"Rs {wob:,.0f}, so it is {obs / wob:+.2f} wobbles from zero and {'passes' if passed else 'fails'}.")
    say(rep, "The pool adds rupees, so the trades with the largest rupee swings carry the most weight: the futures trades (rows 17, "
             "4 and 27, a whole futures lot) and the expiry-day straddle. Row 17 also has the most months. Rows 4 and 27 are mostly "
             "the same nights, entered at 15:29 and at 15:15, so the overnight long has two seats in the pool; the bootstrap keeps "
             "their months together, so this does not shrink the luck-wobble. Three checks, not graded, look at the weighting, at "
             "streaks and at your own 6-month suggestion:")
    rows = [{"version (not graded)": "each strategy in units of its own first-half monthly swing, so all count equally",
             "difference": f"{obs_s:+.3f} swings", "luck-wobble": f"{wob_s:.3f}", "in wobbles": f"{obs_s / wob_s:+.2f}"},
            {"version (not graded)": "re-drawing 6 consecutive months at a time, so streaks stay together",
             "difference": f"Rs {obs_b6:+,.0f}", "luck-wobble": f"Rs {wob_b6:,.0f}", "in wobbles": f"{obs_b6 / wob_b6:+.2f}"},
             {"version (not graded)": "L fixed at 6 months for every strategy (your suggestion)",
             "difference": f"Rs {obs6:+,.0f}", "luck-wobble": f"Rs {wob6:,.0f}", "in wobbles": f"{obs6 / wob6:+.2f}"}]
    table_note(rep, "One row is one ungraded variation of the pooled figure.", [
        ("difference", "timing rule minus always on, averaged over strategy-months"),
        ("luck-wobble", "its bootstrap luck-wobble"), ("in wobbles", "the difference divided by the wobble")])
    tbl(rep, pd.DataFrame(rows).set_index("version (not graded)"))
    say(rep, "What this table says: " + ("none of the variations is 2 luck-wobbles better than always trading either."
                                          if all(x <= 2 * y for x, y in ((obs_s, wob_s), (obs_b6, wob_b6), (obs6, wob6)))
                                          else "at least one variation clears 2 luck-wobbles; it is not graded, so it is a lead, not a pass."))

    rep.h("L fixed at 6 months, per strategy (not graded)", 2)
    rows = []
    six = {}
    for k in used:
        tt = T6[k]
        m_, w_ = boot_one(tt["d"], a.draws, a.seed)
        six[k] = (m_, w_)
        rows.append({"strategy": lab[k], "months": len(tt["d"]), "months traded": f"{int(np.nansum(tt['on']))} of {len(tt['on'])}",
                     "always on, Rs a month": rsf(tt["always"].mean()), "timing rule, Rs a month": rsf(tt["timing"].mean()),
                     "difference, Rs a month": rsf(m_), "luck-wobble, Rs": f"{w_:,.0f}"})
    table_note(rep, "One row is one strategy's second half, with the look-back fixed at 6 months instead of chosen.", [
        ("months / months traded", "graded months, and how many of them the 6-month rule said to trade"),
        ("always on / timing rule, Rs a month", "the average month each way, after cost, one lot"),
        ("difference, Rs a month", "timing minus always on"), ("luck-wobble, Rs", "how far that difference could move by luck")])
    tbl(rep, pd.DataFrame(rows).set_index("strategy"))
    up6 = [lab[k] for k in used if six[k][0] > 2 * six[k][1]]
    pos6 = [lab[k] for k in used if six[k][0] > 0]
    say(rep, f"What this table says: with your 6-month look-back the rule beat always-on in {len(pos6)} of {len(used)} strategies"
             + (f" ({', '.join(pos6)})" if pos6 else "")
             + (f", and by more than 2 luck-wobbles in {', '.join(up6)}." if up6 else ", none of them by more than 2 luck-wobbles."))

    # ------------------------------------------------------------------ not included
    rep.h("Strategies on row 75's list that are not in this run", 2)
    for name, why in NOT_INCLUDED:
        say(rep, f"- {name}: {why}.")
    for k in dropped_bad:
        say(rep, f"- {lab[k]}: its rebuild did not reproduce its published figure, so it was left out.")

    rep.h("The three things to take away", 2)
    say(rep, f"1. {'No' if not passed else 'Yes'}: on months the rule never saw, sitting out after a losing stretch "
             f"{'did not beat' if not passed else 'beat'} simply trading every month, pooled over {len(pooled)} strategies "
             f"({obs / wob:+.2f} luck-wobbles; the pass mark was +2).")
    say(rep, f"2. Cycles: {nc} of {len(AC)} strategies show a repeating pattern in their monthly profit on the all-lags check. "
             f"Every strategy has had losing 6-month stretches inside a profitable record.")
    say(rep, "3. Use the year and half-year tables to see when each strategy made its money, but do not switch a strategy off "
             "only because its last few months were bad: on this evidence that does not predict the next month."
             if not passed else "3. The timing rule earned its keep here; it still needs a forward test before real money.")

    rep.save()
    if a.save:
        out = RESULTS / "75_monthly.csv"
        pd.DataFrame(roll_csv).to_csv(out, index=False)
        print(f"[saved {out.relative_to(ROOT)}]")


if __name__ == "__main__":
    main()
