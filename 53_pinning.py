"""
Step 53 - expiry-day pinning to the biggest open-interest strike (the 'max pain' folklore), on NSE's real daily records.

WHY THIS FILE EXISTS
Trader folklore says that on expiry day the index is drawn to the strike where the most options are open, or to the
'max pain' strike where option buyers collect the least. Ni, Pearson and Poteshman (2005) and Golez and Jackwerth (2012)
report pinning to strikes in US markets. Row 50 built NSE's daily option file for every day since Feb 2019, so the open
interest of the day BEFORE each weekly expiry is on disk. This file asks whether NIFTY settles nearer those strikes than
chance allows, and whether selling the straddle there beats row 48's at-the-money straddle after cost.

ROADMAP ROW 53, AS REGISTERED BEFORE ITS DATA WAS READ (printed in the report as written)
| 53 | EXPIRY-DAY PINNING TO THE BIGGEST OPEN-INTEREST STRIKE (the 'max pain' folklore; Ni, Pearson and Poteshman
2005; Golez and Jackwerth 2012) | on each weekly expiry day, take the strike with the most open interest at the
PREVIOUS day's close (end-of-day open interest on expiry day itself is look-ahead and is not used), and the max-pain
strike; measure how far the index settles from each, against a null drawn from the previous day's open-interest
distribution and against the nearest strike; tradeable arm: sell the straddle at the max-OI strike at the expiry-day
open against the at-the-money straddle, the row-48 trade | the daily option panel built by row 50, pre-expiry days
only; launched only after those days are on disk | TRAIN Feb 2019 to 2023, TEST 2024 on | The discount broker charges plus a
Rs 0.50 half-spread | on TEST the index settles closer to the max-OI strike than the null by more than 2
luck-wobbles, AND the max-OI straddle beats the at-the-money straddle after cost | not run | PROPOSED, waits for row
50's pre-expiry data |

THE RULE (expands row 53; written 2026-10-02 before any settlement was compared with any strike; printed as written)
    days       every NIFTY weekly expiry day in data/options/nifty_daily_panel.csv.gz: a date d on which the panel
               lists a NIFTY option expiring on d. The expiry dates are NSE's own (the panel's expiry column), so
               Thursdays to Aug 2025, Tuesdays from Sep 2025 and every holiday shift (2021-11-03, 2023-06-28,
               2025-10-20) come from the exchange, not from a calendar rule. Only the contract expiring on d, the
               nearest weekly. p = the NSE trading day before d (the dates of data/NIFTY 50_day.csv, then those of
               data/NIFTY 50_yahoo_daily.csv after 2026-05-19). On p the same contract is the nearest expiry on or
               after d, at most 3 calendar days after it (the June 2023 monthly was labelled 29-Jun on p and 28-Jun
               on d). Window 2019-02-14 to 2026-09-29.
    open       open interest (OI: the number of contracts still open) of that contract at p's close, at every
    interest   strike the panel holds for it (strikes within 8% of p's index close), calls and puts. Nothing from
               d's own OI is read. p's OI is in NSE's file the evening before d, so it is known before d's open.
    strikes    a "listed" strike has both a call and a put row on p. From p's OI alone:
               MAX-OI    the strike with the most call OI plus put OI (the graded strike);
               MAX CALL  the strike with the most call OI; MAX PUT  the most put OI (secondary views);
               MAX PAIN  the listed strike X that minimises what option holders would be paid if the index
                         settled at X: the sum over listed strikes K of call OI x max(X - K, 0) plus put OI x
                         max(K - X, 0);
               ties in any of these go to the strike nearest p's official close, then to the lower strike.
               NAIVE     the listed strike nearest p's official close (the same information as MAX-OI) and the
                         listed strike nearest d's official open (it also knows the overnight move); ties go lower.
    settlement S = d's official closing value of NIFTY (data/NIFTY 50_day.csv). The expiring options settle in cash
               at it, and NSE computes it as a weighted average over the last 30 minutes. After 2026-05-19, where
               that file ends, S = NSE's own settlement price of the expiring contract in the panel (UDiFF), which
               equals the official close on all 125 expiry days both hold. d's official open likewise comes from
               data/NIFTY 50_day.csv, then from data/NIFTY 50_yahoo_daily.csv, which equals the official open within
               0.01 points on all 1,796 days both hold. Distance to a strike K = |S - K|, in index points.
    THE NULL   (as registered: drawn from p's open-interest distribution) a strike drawn at random with probability
               proportional to p's OI at it: call plus put OI for MAX-OI, MAX PAIN and the naive strikes; call OI
               for MAX CALL; put OI for MAX PUT. Its expected distance on a day is N = the sum over K of w_K x
               |S - K|. Per day, gap = N - |S - K_x|: how many points closer the index settled to K_x than to the
               null's average strike. Luck-wobbles (the t-stat) = mean gap / (standard deviation of gap / square root
               of days). Check, not the grade: 20,000 made-up histories, each drawing one null strike per day; the
               share whose mean distance is at or below K_x's real mean distance.
    BENCHMARK  (as registered: against the nearest strike) per day, |S - K_naive| - |S - K_x|, positive when K_x
               was the closer: mean, luck-wobbles, and days closer, tied and farther; on all days, and on the days
               the two strikes differ. Reported, not graded. Each strike is also described by its mean and median
               distance and the share of days the index settled within 25 points of it (inside its 50-point slot).
    TRADE      on d, SELL one call and one put at MAX-OI at their traded daily OPEN (the day's first trade; both
               legs must have traded on d, contracts above 0 and open above 0, row 48's trap) and hold to settlement:
               profit = call open + put open - |S - K| per unit. AGAINST row 48's at-the-money straddle: K = the
               traded strike nearest d's official open (ties lower; dropped if more than 100 points from the listed
               strike nearest the open), same entry and payoff. A day enters the comparison only if both straddles
               are priced; dropped days are counted. Days on which the two strikes coincide are counted (the two
               trades are then the same trade).
    lot        65 units on every date (the lot since January 2026); rows 48 and 57 used 75, so multiply theirs by
               65/75 to compare.
    cost       costs.option_round_trip(premium x 65, payoff x 65, legs=2) at the discount broker, PLUS a Rs 0.50 half-spread
               per unit per leg on entry only (settlement is in cash, so there is no exit trade): Rs 65 a day.
    split      TRAIN 2019-02-14 to 2023-12-31, TEST 2024-01-01 to 2026-09-29. TEST decides.
    PASS       GATE 1: on TEST, the mean gap for MAX-OI is above zero with luck-wobbles above 2. GATE 2: on TEST, the
               max-OI straddle's mean profit per day after cost minus the at-the-money straddle's, over the same
               days, is above zero; its luck-wobbles are reported beside it. Row 53 passes only if both hold.
    sizing     the test capital; margin 13.0% of contract value (row 50's SPAN figure, Rs 1,97,612 for a lot of 65 on
               18 Sep 2026), contract value = TEST's average index open on expiry days x 65; risk-managed = the most
               lots whose worst losing run over the whole record stays at or under 20% of capital; all-in = the most
               lots the margin allows; rupees a month = TEST's total over its 33 calendar months x lots. For the
               max-OI straddle (the arm) and the at-the-money straddle beside it.
    SENSITIVITY, not graded (the one addition): row 57 found the expiry-day first trade 14-15% above the price a
               minute later, a price a real order may not reach. So both straddles are also priced at the CLOSE of the
               09:16 one-minute bar (data/options/kaggle_ayushsacri through option_chain_loader.load_chain), on the
               expiry days of 2020-01 to 2024-10, same strikes, payoff and cost. A day counts only if all four legs
               traded in that bar. Shown for 2020-2023 and for 2024 (January to October, the test part) apart.
    checks     (1) row 48 tie-out: the at-the-money straddle on row 48's own 378 days at its lot of 75 must give
               row 48's per-day figures (TEST Rs +2,076 at t 2.79, TRAIN Rs +816 at t 2.38); cost is linear in the
               lot, so at 65 units every figure is 65/75 of it and the t-stats are unchanged. (2) Kaggle alignment:
               on the sensitivity days, the 09:15 bar's open of each leg must equal the panel's daily open.

KNOWN LIMITS, stated up front
    The panel keeps only strikes within 8% of each day's index close, so OI further out (old, deep in-the-money
    strikes) is not seen. It can shift MAX PAIN only through a nearly straight-line term, and MAX-OI only if such a
    strike held the most OI. A daily open is one first trade, not a quote; on expiry mornings it sits well above the
    price a minute later (rows 48 and 57), hence the 09:16 sensitivity, which is itself a minute's last trade, not a
    fill. No bid-ask is recorded, so the Rs 0.50 half-spread is an assumption. The OI null treats the strike as a
    random draw from wherever contracts are open, so a strike near the money can beat it with no pinning at all; the
    naive strikes are scored against the same null to show how much of any win that explains.
    costs.option_round_trip charges exchange fees on the settlement leg, which is not a trade (a few rupees).

Run:
  .venv/bin/python 53_pinning.py            prints the report
  .venv/bin/python 53_pinning.py --save     also writes results/53_pinning.md

THE SPREAD: each leg pays costs.option_half_spread(its minute, 0 days to expiry) when sold, row 62's measured medians
(results/62_real_spread.md): Rs 0.50 at the 09:15 open, which no quote has measured, Rs 0.125 at the 09:16 close.

CHANGED AFTER THE FIRST RUN (2026-10-02), neither touching the test half or the grade, both stated in the report:
  (1) five train expiry days (2020-03-12, 2020-03-19, 2020-04-01, 2020-04-30, 2022-02-24) were first dropped as "the max-OI
      strike did not trade". It did trade: after a crash it lay outside the panel's 8% band on expiry day. Its opening prices
      are now read from row 48's extract of the same NSE files, data/options/nifty_expiry_day_chains.csv (every strike of each
      expiring contract). The at-the-money tie-out with row 48 then matches on both halves to the rupee.
  (2) the SENSITIVITY line above credits row 57 with a 14-15% first-print premium; in the files that is rows 48 and 50's one-year
      figure, and row 57's five-year figure is 7.5% at 60 seconds. The rule itself is unchanged.
"""
import argparse
import re
import textwrap

import numpy as np
import pandas as pd

import costs
from mclib import CAPITAL, DATA, DD_LIMIT, ROOT, Report, rs, size_on_capital, worst_run_rs
from option_chain_loader import available_days, load_chain

WRAP = 140
PANEL = DATA / "options" / "nifty_daily_panel.csv.gz"
OFFICIAL = DATA / "NIFTY 50_day.csv"
YAHOO = DATA / "NIFTY 50_yahoo_daily.csv"
CHAINS48 = DATA / "options" / "nifty_expiry_day_chains.csv"      # row 48's extract: every strike of each expiring contract
ROADMAP = ROOT / "research" / "roadmap.md"
LOT_UNITS = 65                    # NIFTY lot since the January 2026 contracts (results/50_overnight_decay.md)
ROW48_LOT = 75                    # the lot row 48 priced at
# THE SPREAD: costs.option_half_spread at the minute each leg is sold, on expiry day (0 days to expiry), row 62's medians;
# the daily open is the 09:15 minute, which no quote has measured (costs.py keeps Rs 0.50 there)
OPEN_MINUTE = "09:15"
SIDES = 1                         # held to cash settlement: only the entry is a trade
MARGIN_PCT = 13.0                 # SPAN + exposure, short ATM straddle, 18 Sep 2026 (results/50_overnight_decay.md)
MARGIN_RS_18SEP = 197_612
FIRST_DAY, TEST_FROM, LAST_DAY = pd.Timestamp("2019-02-14"), pd.Timestamp("2024-01-01"), pd.Timestamp("2026-09-29")
MAX_DIST = 100
MAX_LABEL_LAG = 3
PIN_BAND = 25
N_SIM = 20_000
SEED = 53
KAGGLE_FROM, KAGGLE_TO = pd.Timestamp("2020-01-01"), pd.Timestamp("2024-10-31")
ROW48_END = pd.Timestamp("2026-05-19")
ROW48_MISSED = [pd.Timestamp("2021-11-03"), pd.Timestamp("2025-10-20")]  # real expiries that row 48's calendar put a day late
ROW48 = {"TEST": (124, 2076, 2.79), "TRAIN": (254, 816, 2.38)}           # row 48's own figures at 75 units
T0915, T0916 = pd.Timedelta(hours=9, minutes=15), pd.Timedelta(hours=9, minutes=16)

# key, plain name, the open interest its null strike is drawn from
STRIKES = [("k_max", "most open interest, calls plus puts (graded)", "tot"),
           ("k_call", "most call open interest", "call"),
           ("k_put", "most put open interest", "put"),
           ("k_pain", "max pain", "tot"),
           ("k_pc", "nearest the previous close (naive)", "tot"),
           ("k_op", "nearest the expiry-day open (naive)", "tot")]
NAME = {k: n for k, n, _ in STRIKES}
OI_STRIKES = ["k_max", "k_call", "k_put", "k_pain"]


def say(rep, text):
    lines = textwrap.wrap(text, WRAP)
    if len(lines) > 4:
        print(f"[style] paragraph of {len(lines)} lines: {text[:60]}...")
    rep.text("\n".join(lines))


def columns(rep, items):
    """One line per column: its name, what it means in plain words, and its unit (the owner's report template)."""
    rep.text("\n".join(f"- {name}: {meaning}" for name, meaning in items))


def t_of(x) -> float:
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) < 2 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def stats(x) -> dict:
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    return {"n": n, "mean": float(x.mean()) if n else np.nan, "t": t_of(x), "total": float(x.sum()),
            "worst": float(x.min()) if n else np.nan, "wins": int((x > 0).sum()), "run": worst_run_rs(x),
            "median": float(np.median(x)) if n else np.nan}


def f0(x) -> str:
    return "-" if x is None or not np.isfinite(x) else f"{x:,.0f}"


def f1(x) -> str:
    return "-" if x is None or not np.isfinite(x) else f"{x:+.1f}"


def f2(x) -> str:
    return "-" if x is None or not np.isfinite(x) else f"{x:.2f}"


def away(x, word, flip=False) -> str:
    """'194 points nearer' for x > 0 and '194 points farther' for x < 0 (the other way round when flip=True)."""
    pos, neg = ("farther", "nearer") if flip else ("nearer", "farther")
    if word not in (pos, neg):
        raise ValueError(word)
    return f"{abs(x):.0f} points {pos if x >= 0 else neg}"


def pct(k, n) -> str:
    return f"{k} of {n} ({k / n * 100:.0f}%)" if n else "0 of 0"


# ----------------------------------------------------------------------------- data
def load_index():
    """NIFTY's official daily open and close (data/NIFTY 50_day.csv) from 2019, then Yahoo's copy after that file ends."""
    off = pd.read_csv(OFFICIAL, parse_dates=["date"]).set_index("date").sort_index().loc["2019-01-01":, ["open", "close"]]
    yh = pd.read_csv(YAHOO, parse_dates=["date"]).set_index("date").sort_index()
    both = off.index[off.index >= "2019-02-01"].intersection(yh.index)
    chk = {"n": len(both), "official_end": off.index.max(),
           "open_max": float((yh.loc[both, "open"] - off.loc[both, "open"]).abs().max()),
           "close_max": float((yh.loc[both, "close"] - off.loc[both, "close"]).abs().max())}
    after = yh.loc[yh.index > off.index.max(), ["open", "close"]].round(2)
    return pd.concat([off.assign(src="official"), after.assign(src="yahoo")]), chk


def sides(g: pd.DataFrame):
    ce = g[g["type"] == "CE"].drop_duplicates("strike").set_index("strike")
    pe = g[g["type"] == "PE"].drop_duplicates("strike").set_index("strike")
    return ce, pe, np.array(sorted(ce.index.intersection(pe.index)), dtype=np.int64)


def best(strikes, score, ref, how="max") -> int:
    """The strike with the largest (or smallest) score; ties go to the one nearest ref, then to the lower one."""
    s = np.asarray(score, float)
    target = s.max() if how == "max" else s.min()
    cand = strikes[np.abs(s - target) <= 1e-9 * max(1.0, abs(target))]
    return int(min(cand, key=lambda k: (abs(k - ref), k)))


def nearest(strikes, x) -> int:
    return int(min(strikes, key=lambda k: (abs(k - x), k)))


def paid_to_holders(strikes, c_oi, p_oi):
    """For each listed strike X: what holders would collect if the index settled at X (open interest x intrinsic value)."""
    x, k = strikes[:, None].astype(float), strikes[None, :].astype(float)
    return (np.clip(x - k, 0, None) * c_oi[None, :]).sum(1) + (np.clip(k - x, 0, None) * p_oi[None, :]).sum(1)


def pnl(prem, payoff, lot=LOT_UNITS, minute=OPEN_MINUTE, half=None):
    """Rupees for one lot of a straddle sold at `prem` (call + put, per unit) in that minute of expiry day and settled at
    `payoff` per unit; half overrides the measured half-spread (0.0 only for the break-even)."""
    h = costs.option_half_spread(minute, 0) if half is None else half
    pin, pout = prem * lot, payoff * lot
    return pin - pout - costs.option_round_trip(pin, pout, legs=2) - 2 * SIDES * h * lot


def traded_strikes(ce, pe, listed):
    return [int(k) for k in listed if ce.loc[k, "contracts"] > 0 and pe.loc[k, "contracts"] > 0
            and ce.loc[k, "open"] > 0 and pe.loc[k, "open"] > 0]


def build_days(panel: pd.DataFrame, idx: pd.DataFrame, chains48: pd.DataFrame = None):
    """One row per expiry day: the strikes picked from the previous day's open interest, the settlement, the null's
    expected distances, and both straddles priced at the expiry-day open."""
    cal = idx.index
    by_date = dict(tuple(panel.groupby("date", sort=True)))
    exp_days = sorted(pd.Timestamp(d) for d in panel.loc[panel["date"] == panel["expiry"], "date"].unique())
    rows, arrays, settle_chk = [], {}, []
    for d in exp_days:
        if d < FIRST_DAY or d > LAST_DAY:
            continue
        r = {"date": d, "status": "measured", "trade": "priced"}
        if d not in idx.index or not (cal < d).any():
            rows.append({**r, "status": "dropped: no official open or close for the day"})
            continue
        p = cal[cal < d].max()
        r["prev"] = p
        if p not in by_date:
            rows.append({**r, "status": "dropped: previous trading day missing from the panel"})
            continue
        gp = by_date[p]
        e = gp.loc[gp["expiry"] >= d, "expiry"].min()
        if pd.isna(e) or (e - d).days > MAX_LABEL_LAG:
            rows.append({**r, "status": "dropped: the contract is not in the previous day's file"})
            continue
        r["label_lag"] = (e - d).days
        ce, pe, K = sides(gp[gp["expiry"] == e])
        c_oi = ce.loc[K, "oi"].fillna(0).to_numpy(float)
        p_oi = pe.loc[K, "oi"].fillna(0).to_numpy(float)
        tot = c_oi + p_oi
        if len(K) == 0 or c_oi.sum() <= 0 or p_oi.sum() <= 0:
            rows.append({**r, "status": "dropped: no open interest on the previous day"})
            continue
        prev_close, s_open = float(idx.loc[p, "close"]), float(idx.loc[d, "open"])
        gd = by_date[d]
        gde = gd[gd["expiry"] == d]
        st = gde["settle"].dropna()
        und = gde["underlying"].dropna()
        if idx.loc[d, "src"] == "official":
            S, s_src = float(idx.loc[d, "close"]), "official close"
        else:
            S, s_src = float(st.median()), "NSE settlement price in the panel"
        if (gde["source"] == "udiff").any() and len(st):
            settle_chk.append({"date": d, "src": s_src, "S": S, "settle_spread": float(st.max() - st.min()),
                               "settle_minus_S": float(st.median() - S),
                               "underlying_minus_S": float(und.median() - S) if len(und) else np.nan,
                               "yahoo_or_official_close": float(idx.loc[d, "close"])})
        dist = np.abs(S - K.astype(float))
        w = {"tot": tot / tot.sum(), "call": c_oi / c_oi.sum(), "put": p_oi / p_oi.sum()}
        arrays[d] = {"K": K, "dist": dist, **w}
        pain = paid_to_holders(K, c_oi, p_oi)
        ks = {"k_max": best(K, tot, prev_close), "k_call": best(K, c_oi, prev_close), "k_put": best(K, p_oi, prev_close),
              "k_pain": best(K, pain, prev_close, how="min"), "k_pc": nearest(K, prev_close), "k_op": nearest(K, s_open)}
        i_max = int(np.where(K == ks["k_max"])[0][0])
        call_side = c_oi[i_max] >= p_oi[i_max]
        r.update({"prev_close": prev_close, "S_open": s_open, "S": S, "S_src": s_src, "open_src": idx.loc[d, "src"],
                  "n_listed": len(K), "oi_total": tot.sum(), **ks,
                  "max_otm_wall": bool((call_side and ks["k_max"] > prev_close) or (not call_side and ks["k_max"] < prev_close))})
        for key, _, which in STRIKES:
            r[f"D_{key}"] = abs(S - ks[key])
            r[f"N_{key}"] = float((w[which] * dist).sum())
            r[f"in_{key}"] = abs(S - ks[key]) <= PIN_BAND
        r["N_in_tot"] = float((w["tot"] * (dist <= PIN_BAND)).sum())
        # ---- the trade, priced at the expiry day's traded open
        ce_d, pe_d, Kd = sides(gde)
        tr = traded_strikes(ce_d, pe_d, Kd)
        if len(Kd) == 0 or not tr:
            rows.append({**r, "trade": "dropped: no traded strike on the expiry day"})
            continue
        k0 = nearest(Kd, s_open)
        k_atm = nearest(tr, s_open)
        if abs(k_atm - k0) > MAX_DIST:
            rows.append({**r, "trade": "dropped: no traded strike within 100 points of the open"})
            continue
        r.update({"k_atm": k_atm, "atm_nearby": k_atm != k0})
        r["atm_ce"], r["atm_pe"] = float(ce_d.loc[k_atm, "open"]), float(pe_d.loc[k_atm, "open"])
        r["atm_prem"], r["atm_payoff"] = r["atm_ce"] + r["atm_pe"], abs(S - k_atm)
        kmx, src = ks["k_max"], "panel"
        if kmx in Kd:
            cx, px = ce_d, pe_d
            ok = kmx in tr
        else:            # outside the panel's 8% band on d (a crash day): row 48's extract holds every strike of the contract
            src = "row 48's expiry-day file"
            ex = chains48[(chains48["date"] == d) & (chains48["expiry"] == d)] if chains48 is not None else chains48
            if ex is None or ex.empty:
                rows.append({**r, "trade": "dropped: the max-OI strike is in neither file on the expiry day"})
                continue
            cx, px, kx = sides(ex)
            ok = kmx in kx and kmx in traded_strikes(cx, px, kx)
        if not ok:
            rows.append({**r, "trade": "dropped: the max-OI strike did not trade on both legs on the expiry day"})
            continue
        r["max_src"] = src
        r["max_ce"], r["max_pe"] = float(cx.loc[kmx, "open"]), float(px.loc[kmx, "open"])
        r["max_prem"], r["max_payoff"] = r["max_ce"] + r["max_pe"], abs(S - kmx)
        rows.append(r)
    days = pd.DataFrame(rows).set_index("date").sort_index()
    days["half"] = np.where(days.index >= TEST_FROM, "TEST", "TRAIN")
    return days, arrays, pd.DataFrame(settle_chk)


def add_money(t: pd.DataFrame, prefix_in="", prefix_out="", lot=LOT_UNITS, minute=OPEN_MINUTE, half=None) -> pd.DataFrame:
    """Rupees per lot for the max-OI straddle, the at-the-money straddle and their difference."""
    t = t.copy()
    for tag in ("max", "atm"):
        t[f"{prefix_out}{tag}_rs"] = [pnl(a, b, lot, minute, half) for a, b in zip(t[f"{prefix_in}{tag}_prem"], t[f"{tag}_payoff"])]
    t[f"{prefix_out}diff_rs"] = t[f"{prefix_out}max_rs"] - t[f"{prefix_out}atm_rs"]
    return t


def kaggle_0916(tr: pd.DataFrame) -> pd.DataFrame:
    """Both straddles at the CLOSE of the 09:16 one-minute bar, plus the 09:15 bar's open for the alignment check."""
    have = set(available_days(KAGGLE_FROM, KAGGLE_TO))
    out = []
    for d, r in tr[(tr.index >= KAGGLE_FROM) & (tr.index <= KAGGLE_TO)].iterrows():
        rec = {"date": d}
        if d not in have:
            out.append({**rec, "k_status": "dropped: no one-minute file"})
            continue
        ch = load_chain(d)
        e = ch.loc[ch["expiry"] >= d, "expiry"].min()
        if pd.isna(e) or (e - d).days > MAX_LABEL_LAG:
            out.append({**rec, "k_status": "dropped: the expiring contract is not in the one-minute file"})
            continue
        c = ch[ch["expiry"] == e]
        b16 = c[c["timestamp"] == d + T0916].drop_duplicates(["strike", "type"]).set_index(["strike", "type"])
        b15 = c[c["timestamp"] == d + T0915].drop_duplicates(["strike", "type"]).set_index(["strike", "type"])
        missing = []
        for tag, k in (("max", int(r["k_max"])), ("atm", int(r["k_atm"]))):
            for typ, leg in (("CE", "ce"), ("PE", "pe")):
                if (k, typ) in b16.index:
                    rec[f"{tag}_{leg}_0916"] = float(b16.loc[(k, typ), "close"])
                else:
                    missing.append(f"{'max-OI' if tag == 'max' else 'at-the-money'} {typ} {k}")
                rec[f"{tag}_{leg}_0915o"] = float(b15.loc[(k, typ), "open"]) if (k, typ) in b15.index else np.nan
        rec["k_status"] = "priced" if not missing else "dropped: no 09:16 trade in " + ", ".join(missing)
        out.append(rec)
    k = pd.DataFrame(out).set_index("date")
    for tag in ("max", "atm"):
        if f"{tag}_ce_0916" in k:
            k[f"k_{tag}_prem"] = k[f"{tag}_ce_0916"] + k[f"{tag}_pe_0916"]
    return k


def null_sim(days_sel: pd.DataFrame, arrays: dict, key: str, which: str) -> dict:
    rng = np.random.default_rng(SEED)
    total = np.zeros(N_SIM)
    for d in days_sel.index:
        a = arrays[d]
        total += a["dist"][rng.choice(len(a["K"]), size=N_SIM, p=a[which] / a[which].sum())]
    means = total / len(days_sel)
    obs = float(days_sel[f"D_{key}"].mean())
    return {"obs": obs, "null_mean": float(means.mean()), "share": float((means <= obs).mean()),
            "z": float((means.mean() - obs) / means.std(ddof=1)), "n_at_or_below": int((means <= obs).sum())}


def roadmap_row_check() -> str:
    doc = __doc__.split("ROADMAP ROW 53")[1].split("THE RULE")[0]
    frozen = " ".join(doc.split("\n", 1)[1].split())
    try:
        line = next(l for l in ROADMAP.read_text().splitlines() if l.startswith("| 53 |"))
    except (StopIteration, OSError):
        return "roadmap row 53 not found"
    # result and status are written after the grade; the registration is the cells before them
    cells = lambda x: [" ".join(c.split()) for c in re.split(r"(?<!\\)\|", x)[1:8]]
    return ("matches the roadmap's row 53 word for word" if cells(line) == cells(frozen)
            else "DIFFERS from the roadmap's row 53 today")


# ----------------------------------------------------------------------------- report
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/53_pinning.md")
    args = ap.parse_args()
    rep = Report("53_pinning", "Step 53 - does NIFTY pin to the biggest open-interest strike on expiry day?", save=args.save)

    idx, ichk = load_index()
    panel = pd.read_csv(PANEL, parse_dates=["date", "expiry"], low_memory=False)
    chains48 = pd.read_csv(CHAINS48, parse_dates=["date", "expiry"])
    chains48 = chains48[chains48["type"].isin(["CE", "PE"])].copy()
    chains48["strike"] = chains48["strike"].round(0).astype("int64")
    days, arrays, schk = build_days(panel, idx, chains48)
    m = days[days["status"] == "measured"].copy()
    M = {h: m[m["half"] == h] for h in ("TEST", "TRAIN")}
    tr = add_money(m[m["trade"] == "priced"])
    T = {h: tr[tr["half"] == h] for h in ("TEST", "TRAIN")}
    print(f"[data] expiry days {len(days)}, measured {len(m)}, traded {len(tr)}; roadmap check: {roadmap_row_check()}")

    # ---- per-day measurement columns
    for key, _, _ in STRIKES:
        m[f"gap_{key}"] = m[f"N_{key}"] - m[f"D_{key}"]
    for key in OI_STRIKES:
        m[f"b_pc_{key}"] = m["D_k_pc"] - m[f"D_{key}"]
        m[f"b_op_{key}"] = m["D_k_op"] - m[f"D_{key}"]
    M = {h: m[m["half"] == h] for h in ("TEST", "TRAIN")}
    g1 = stats(M["TEST"]["gap_k_max"])
    g1_train = stats(M["TRAIN"]["gap_k_max"])
    naive_g = stats(M["TEST"]["gap_k_pc"])
    bench = stats(M["TEST"]["b_pc_k_max"])
    diffd = M["TEST"][M["TEST"]["k_max"] != M["TEST"]["k_pc"]]
    bench_diff = stats(diffd["b_pc_k_max"])
    sim = {h: null_sim(M[h], arrays, "k_max", "tot") for h in ("TEST", "TRAIN")}
    sim_pc = null_sim(M["TEST"], arrays, "k_pc", "tot")
    gate1 = bool(g1["mean"] > 0 and g1["t"] > 2)

    # ---- the trade
    s = {h: {tag: stats(T[h][f"{tag}_rs"]) for tag in ("max", "atm", "diff")} for h in ("TEST", "TRAIN")}
    same = {h: int((T[h]["k_max"] == T[h]["k_atm"]).sum()) for h in ("TEST", "TRAIN")}
    dT = T["TEST"][T["TEST"]["k_max"] != T["TEST"]["k_atm"]]
    s_dd = stats(dT["diff_rs"])
    gate2 = bool(s["TEST"]["diff"]["mean"] > 0)
    passed = gate1 and gate2
    zero = add_money(tr, half=0.0)
    be = {tag: float(zero.loc[zero["half"] == "TEST", f"{tag}_rs"].mean()) / (2 * SIDES * LOT_UNITS) for tag in ("max", "atm")}

    # ---- row 48 tie-out at 75 units on row 48's own days
    a48 = m[m["atm_prem"].notna() & (m.index <= ROW48_END) & (~m.index.isin(ROW48_MISSED))].copy()
    a48["atm48"] = [pnl(a, b, ROW48_LOT) for a, b in zip(a48["atm_prem"], a48["atm_payoff"])]
    tie = {h: stats(a48.loc[a48["half"] == h, "atm48"]) for h in ("TEST", "TRAIN")}
    tie_ok = all(tie[h]["n"] == ROW48[h][0] and abs(tie[h]["mean"] - ROW48[h][1]) < 0.5 and abs(tie[h]["t"] - ROW48[h][2]) < 0.005
                 for h in ("TEST", "TRAIN"))
    print(f"[check] row 48 tie-out at 75 units: TEST {tie['TEST']['n']} days Rs {tie['TEST']['mean']:+,.1f} t {tie['TEST']['t']:.3f}; "
          f"TRAIN {tie['TRAIN']['n']} days Rs {tie['TRAIN']['mean']:+,.1f} t {tie['TRAIN']['t']:.3f} -> {'OK' if tie_ok else 'MISMATCH'}")

    # ---- 09:16 sensitivity
    k = kaggle_0916(tr)
    kp = k[k["k_status"] == "priced"].join(tr[["half", "max_payoff", "atm_payoff", "max_prem", "atm_prem", "max_ce", "max_pe",
                                               "atm_ce", "atm_pe", "max_rs", "atm_rs", "diff_rs", "k_max", "k_atm"]])
    kp = add_money(kp, prefix_in="k_", prefix_out="k_", minute="09:16")      # sold in the 09:16 minute: its own spread
    kdrop = k[k["k_status"] != "priced"]
    align = []
    for tag in ("max", "atm"):
        for leg in ("ce", "pe"):
            a = (kp[f"{tag}_{leg}_0915o"] - kp[f"{tag}_{leg}"]).abs()
            align.append(a)
    align = pd.concat(align)
    K16 = {"2024 (Jan-Oct, test)": kp[kp.index >= TEST_FROM], "2020-2023 (train)": kp[kp.index < TEST_FROM]}

    # ---- sizing
    idx_T = float(T["TEST"]["S_open"].mean())
    margin = MARGIN_PCT / 100 * idx_T * LOT_UNITS
    months = (T["TEST"].index.max().year - TEST_FROM.year) * 12 + T["TEST"].index.max().month - TEST_FROM.month + 1
    size = {}
    for tag in ("max", "atm"):
        z = size_on_capital(T["TEST"][f"{tag}_rs"], margin, record_rs=tr[f"{tag}_rs"])
        size[tag] = {**z, "month1": s["TEST"][tag]["total"] / months, "worst1": float(tr[f"{tag}_rs"].min())}
    fb_days = list(tr.index[tr["max_src"] != "panel"])
    n_fb = len(fb_days)
    k16_max = stats(K16["2024 (Jan-Oct, test)"]["k_max_rs"])
    k16_diff = stats(K16["2024 (Jan-Oct, test)"]["k_diff_rs"])
    L = size["max"]["risk_lots"]
    month_rs = size["max"]["month1"] * L
    run_rs = size["max"]["dd_per_lot"] * L

    # ============================================================== headline
    answer = "YES" if passed else "NO"
    earn = "earns" if month_rs >= 0 else "loses"
    rep.headline = (f"Does NIFTY pin to the biggest open-interest strike on expiry day, and does that make money after cost? {answer}.\n\n"
                    f"Selling the straddle at that strike at the expiry-day open {earn} about Rs {abs(month_rs):,.0f} a month on Rs 10 "
                    f"lakh at the risk-managed size of {L} lot{'s' if L != 1 else ''}; its worst losing run on record cost Rs {run_rs:,.0f} "
                    f"({run_rs / CAPITAL * 100:.0f}% of capital).")
    print("\n" + rep.headline)
    benchR = stats(M["TRAIN"]["b_pc_k_max"])
    say(rep, "Terms are explained in plain words where they first appear, and all of them are in GLOSSARY.md.")
    say(rep, f"What was tested. On {len(m)} weekly expiry days since February 2019 (the day a week's NIFTY options stop trading and are "
             "paid out in cash), the strike holding the most open interest at the previous evening's close (open interest: option "
             "contracts still open) was set against where NIFTY settled (its official closing value, which fixes the payout). Folklore "
             "says the index is pulled there, or to the 'max pain' strike, where option buyers would collect the least.")
    say(rep, f"What happened. It is not pulled there. The strike nearest the previous close, a guess that ignores open interest, was "
             f"{away(-bench['mean'], 'nearer')} the settlement than the max-OI strike on the test half (2024 on), and "
             f"{away(-benchR['mean'], 'nearer')} on the train half (2019-2023). Train is the older half; test is the newer one, kept "
             f"apart, and it decides. The registered gate is met only because its yardstick is loose: the naive guess beats it by more.")
    say(rep, f"The trade. A straddle is one call and one put at the same strike, sold together. Sold at the expiry-day open at the "
             f"max-OI strike, it made Rs {s['TEST']['max']['mean']:+,.0f} a lot a day after cost on test; row 48's at-the-money straddle "
             f"(at the strike nearest the index) made Rs {s['TEST']['atm']['mean']:+,.0f}. The gap is "
             f"{s['TEST']['diff']['t']:.1f} luck-wobbles (the t-stat: how many times bigger a result is than the amount chance alone moves "
             f"it). The opening price may be unreachable, but at the 09:16 close the max-OI straddle {'loses' if k16_max['mean'] < 0 else 'makes money'} too.")

    # ============================================================== rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    block = "ROADMAP ROW 53" + __doc__.split("ROADMAP ROW 53", 1)[1].split("\nRun:")[0].rstrip()
    rep.text("```\n" + block + "\n```")
    say(rep, f"The registered row printed above {roadmap_row_check()}.")
    say(rep, f"Changed after the first run, before this report; neither change touches the test half or the grade. (1) On {n_fb} train "
             f"days ({', '.join(f'{d:%Y-%m-%d}' for d in fb_days)}) the max-OI strike was first dropped as 'not traded'. It did trade: "
             "after a crash it lay outside the panel's 8% band on expiry day, so its opening prices come from row 48's file of the same "
             "NSE records, data/options/nifty_expiry_day_chains.csv, which holds every strike.")
    say(rep, "(2) The block's sensitivity line credits row 57 with a 14-15% first-print premium. In the files, 14-15% is rows 48 and 50's "
             "figure from one year of minute prices; row 57's five-year figure is 7.5% at 60 seconds.")

    # ============================================================== data
    rep.h("The data, and which expiry days it covers", 2)
    say(rep, "Source: NSE's daily F&O records for NIFTY options (data/options/nifty_daily_panel.csv.gz, which row 50 built from NSE's "
             "bhavcopy, its official end-of-day file): open interest, traded prices and NSE's settlement price for every strike within "
             "8% of the index. Index: data/NIFTY 50_day.csv, NSE's official open and close.")
    say(rep, "One row is one outcome for an expiry day: measured, traded, or dropped and why.")
    columns(rep, [("outcome", "what happened to the expiry day"),
                  ("train half", "how many expiry days had that outcome, Feb 2019 to 2023"),
                  ("test half", "the same, January 2024 to September 2026"),
                  ("all", "both halves together")])
    out_rows = [("expiry days in the panel, 2019-02-14 to 2026-09-29", days)]
    for st_ in sorted(days["status"].unique()):
        if st_ != "measured":
            out_rows.append((st_, days[days["status"] == st_]))
    out_rows.append(("measured: previous-day open interest and settlement found", m))
    for t_ in sorted(m["trade"].unique()):
        if t_ != "priced":
            out_rows.append((t_.replace("dropped:", "measured, but dropped from the trade:"), m[m["trade"] == t_]))
    out_rows.append(("traded: both straddles priced at real opening trades", tr))
    out_rows.append(("of which the max-OI strike was the at-the-money strike (one trade)", tr[tr["k_max"] == tr["k_atm"]]))
    cov = pd.DataFrame([{"outcome": o, "train half": int((g["half"] == "TRAIN").sum()), "test half": int((g["half"] == "TEST").sum()),
                         "all": len(g)} for o, g in out_rows]).set_index("outcome")
    rep.table(cov, floatfmt="g")
    say(rep, f"What this table says: {len(m)} of {len(days)} expiry days are measured and {len(tr)} carry real opening trades for both "
             f"straddles. On {int((tr['k_max'] == tr['k_atm']).sum())} of those days ({(tr['k_max'] == tr['k_atm']).mean() * 100:.0f}%) the "
             f"max-OI strike was the very strike row 48 sells, so the two trades were one trade.")
    post = schk[schk["src"] != "official close"]
    pre = schk[schk["src"] == "official close"]
    say(rep, f"The settlement is NSE's official closing value of NIFTY on the expiry day: the expiring options settle in cash at it, and "
             f"NSE computes it as a weighted average over the last 30 minutes. After {ichk['official_end']:%Y-%m-%d}, where the official "
             f"file ends, it is NSE's own settlement price from the panel ({len(post)} expiry days); on the {len(pre)} days both hold, "
             f"that price equals the official close on {int((pre['settle_minus_S'].abs() < 0.005).sum())}.")
    say(rep, f"Yahoo's daily copy, used only for the expiry-day open after {ichk['official_end']:%Y-%m-%d}, matches NSE's official open "
             f"within {ichk['open_max']:.2f} points on all {ichk['n']:,} days both hold.")

    # ============================================================== where the strikes sit
    rep.h("Where the biggest open interest sits", 2)
    say(rep, f"One row is one way of picking a strike from the previous evening's records, over all {len(m)} expiry days.")
    columns(rep, [("strike picked by", "the rule that names the strike"),
                  ("distance from the previous close, median, points", "how far the strike sat from the index's previous official "
                   "close on the middle day (the median), in index points"),
                  ("days it was the strike nearest the previous close", "how often it named the same strike as the naive guess"),
                  ("days it was the at-the-money strike sold", "how often it was the strike row 48 sells at the open"),
                  ("days it was a round 500-point strike", "how often it was a strike such as 24,000 or 24,500")])
    rows = []
    for key in OI_STRIKES + ["k_pc"]:
        rows.append({"strike picked by": NAME[key],
                     "distance from the previous close, median, points": f"{(m[key] - m['prev_close']).abs().median():.0f}",
                     "days it was the strike nearest the previous close": pct(int((m[key] == m["k_pc"]).sum()), len(m)),
                     "days it was the at-the-money strike sold": pct(int((tr[key] == tr["k_atm"]).sum()), len(tr)),
                     "days it was a round 500-point strike": pct(int((m[key] % 500 == 0).sum()), len(m))})
    rep.table(pd.DataFrame(rows).set_index("strike picked by"), floatfmt="g")
    say(rep, f"What this table says: the max-OI strike sat a median {(m['k_max'] - m['prev_close']).abs().median():.0f} points from the "
             f"previous close and was the naive strike on only {int((m['k_max'] == m['k_pc']).sum())} of {len(m)} days "
             f"({(m['k_max'] == m['k_pc']).mean() * 100:.0f}%), so the "
             f"folklore and the naive guess usually name different strikes and can be told apart.")
    say(rep, f"Worth noticing: {(m['k_max'] % 500 == 0).mean() * 100:.0f}% of max-OI strikes are round 500-point numbers, against "
             f"{(m['k_pc'] % 500 == 0).mean() * 100:.0f}% of naive strikes, and on {int(m['max_otm_wall'].sum())} of {len(m)} days "
             f"({m['max_otm_wall'].mean() * 100:.0f}%) "
             "the bigger side of the max-OI pile was out of the money (calls above the index, puts below it): a wall of cheap "
             "options, not the strike where the index stands.")

    # ============================================================== pinning against the registered null
    rep.h("1. Does the index settle nearer these strikes than chance allows? (the registered null)", 2)
    say(rep, "The null (what chance alone would give, as registered): a strike drawn at random from the previous evening's open "
             "interest, a strike holding twice the contracts being twice as likely. Its distance from the settlement is averaged over "
             "that draw. The gap is the null's distance minus the strike's own: positive means the index settled nearer the strike.")
    say(rep, "One row is one way of picking a strike, scored on the test half, with the train half's two key numbers beside it; the "
             "last row is the null itself.")
    columns(rep, [("strike picked by", "the rule that names the strike"),
                  ("test: average distance, points", "how far the settlement landed from the strike, averaged over the test days, in "
                   "index points"),
                  ("test: median distance, points", "the same on the middle day"),
                  ("test: days within 25 points", "days the index settled inside the strike's own 50-point slot; for the null, the "
                   "average chance that its random strike did"),
                  ("test: nearer than the null by, points", "the null's distance minus the strike's, averaged over days; positive means "
                   "nearer than chance"),
                  ("test: luck-wobbles", "that gap's t-stat; above 2 is rarely luck"),
                  ("train: nearer than the null by, points", "the same gap on the train half"),
                  ("train: luck-wobbles", "its t-stat")])
    rows = []
    for key, name, which in STRIKES:
        a, b = M["TEST"], M["TRAIN"]
        rows.append({"strike picked by": name, "test: average distance, points": f"{a[f'D_{key}'].mean():.0f}",
                     "test: median distance, points": f"{a[f'D_{key}'].median():.0f}",
                     "test: days within 25 points": pct(int(a[f"in_{key}"].sum()), len(a)),
                     "test: nearer than the null by, points": f1(a[f"gap_{key}"].mean()),
                     "test: luck-wobbles": f2(t_of(a[f"gap_{key}"])),
                     "train: nearer than the null by, points": f1(b[f"gap_{key}"].mean()),
                     "train: luck-wobbles": f2(t_of(b[f"gap_{key}"]))})
    a = M["TEST"]
    rows.append({"strike picked by": "the null: a strike drawn at random from the open interest",
                 "test: average distance, points": f"{a['N_k_max'].mean():.0f}", "test: median distance, points": "-",
                 "test: days within 25 points": f"{a['N_in_tot'].mean() * 100:.0f}% chance a day",
                 "test: nearer than the null by, points": "-", "test: luck-wobbles": "-",
                 "train: nearer than the null by, points": "-", "train: luck-wobbles": "-"})
    rep.table(pd.DataFrame(rows).set_index("strike picked by"), floatfmt="g")
    say(rep, f"What this table says: every strike beats the null, and the two naive strikes beat it most ({naive_g['t']:.1f} luck-wobbles "
             f"on test for the previous-close strike, against {g1['t']:.1f} for the max-OI strike), so passing it shows that the index "
             "settles near the money, not near the open interest.")
    say(rep, f"Worth noticing: the null's strike lands within 25 points of the settlement only about {a['N_in_tot'].mean() * 100:.0f}% of "
             "the time, because open interest is spread over strikes up to 8% away; any strike near the money clears that bar.")
    say(rep, f"A check on the same null by simulation: in {N_SIM:,} made-up test histories, each drawing one strike a day from that day's "
             f"open interest, {sim['TEST']['n_at_or_below']:,} came as near the settlement as the max-OI strike did (an average of "
             f"{sim['TEST']['obs']:.0f} points against the null's {sim['TEST']['null_mean']:.0f}); on train, "
             f"{sim['TRAIN']['n_at_or_below']:,} of {N_SIM:,}.")

    # ============================================================== against the naive benchmark
    rep.h("2. The fairer test: against the strike nearest the previous close or the expiry-day open", 2)
    say(rep, "The naive strike knows where the index stood and nothing about open interest; pinning would show as the open-interest "
             "strike finishing nearer the settlement than it. One row is one open-interest strike in one half.")
    columns(rep, [("strike, half", "the strike rule and the half of the record"),
                  ("days it was a different strike", "days it named another strike than the one nearest the previous close"),
                  ("nearer than the previous-close strike by, points", "the naive strike's distance from the settlement minus this "
                   "strike's, averaged over all days (zero when they coincide); minus means this one was farther"),
                  ("luck-wobbles, previous-close strike", "that average's t-stat"),
                  ("nearer than the expiry-day-open strike by, points", "the same against the strike nearest the expiry-day open, "
                   "which also knows the overnight move"),
                  ("luck-wobbles, expiry-day-open strike", "its t-stat"),
                  ("days nearer / level / farther", "days this strike finished nearer than, level with, and farther than the "
                   "previous-close strike")])
    rows = []
    for h in ("TEST", "TRAIN"):
        a = M[h]
        for key in OI_STRIKES:
            dif = a[f"b_pc_{key}"]
            rows.append({"strike, half": f"{NAME[key].replace(' (graded)', '')}, {h.lower()}",
                         "days it was a different strike": pct(int((a[key] != a["k_pc"]).sum()), len(a)),
                         "nearer than the previous-close strike by, points": f1(dif.mean()),
                         "luck-wobbles, previous-close strike": f2(t_of(dif)),
                         "nearer than the expiry-day-open strike by, points": f1(a[f"b_op_{key}"].mean()),
                         "luck-wobbles, expiry-day-open strike": f2(t_of(a[f"b_op_{key}"])),
                         "days nearer / level / farther": f"{int((dif > 0).sum())} / {int((dif == 0).sum())} / {int((dif < 0).sum())}"})
    rep.table(pd.DataFrame(rows).set_index("strike, half"), floatfmt="g")
    say(rep, f"What this table says: in both halves every open-interest strike finished farther from the settlement than the plain "
             f"strike nearest the previous close; the max-OI strike by {-bench['mean']:.0f} points a day on test (t {bench['t']:.2f}) and "
             f"{-benchR['mean']:.0f} on train (t {benchR['t']:.2f}), and by {-bench_diff['mean']:.0f} on the {len(diffd)} test days the two "
             "strikes differed.")
    bp = stats(M["TEST"]["b_pc_k_pain"])
    bpR = stats(M["TRAIN"]["b_pc_k_pain"])
    say(rep, f"Worth noticing: max pain is the nearest of the four, a median {(m['k_pain'] - m['prev_close']).abs().median():.0f} points "
             f"from the previous close and the naive strike itself on {int((m['k_pain'] == m['k_pc']).sum())} of {len(m)} days. It "
             f"still finished {away(-bp['mean'], 'farther', flip=True)} than the naive strike on test (t {bp['t']:.2f}) and "
             f"{away(-bpR['mean'], 'farther', flip=True)} on train (t {bpR['t']:.2f}).")

    # ============================================================== trade
    rep.h("3. The trade: the straddle at the max-OI strike against the at-the-money straddle, sold at the open", 2)
    say(rep, f"Each straddle is sold at its two legs' first trades of the expiry day and held to settlement, one lot of {LOT_UNITS}, after "
             f"The discount broker's charges (costs.py) and a half-spread of Rs {costs.option_half_spread(OPEN_MINUTE, 0):.2f} a unit on each "
             f"leg's sale (half the gap between the best buying and selling quotes; Rs "
             f"{2 * SIDES * costs.option_half_spread(OPEN_MINUTE, 0) * LOT_UNITS:.0f} a day): row 62 measured every later minute, but no "
             f"quote covers the 09:15 one, so costs.py keeps a cautious figure there. Settlement is in cash, so "
             "there is no exit trade. The at-the-money straddle is row 48's trade.")
    say(rep, "One row is one trade in one half; the third row of each half is the max-OI straddle's profit minus the at-the-money "
             "straddle's, day by day. Every rupee figure is for one lot.")
    columns(rep, [("trade, half", "which straddle, or the difference between them, and which half"),
                  ("expiry days", "how many days it was sold"),
                  ("days that made money", "days with a profit after cost; for the difference, days the max-OI straddle did better, "
                   "and days the two were one trade"),
                  ("premium collected per day, Rs", f"the call's and the put's opening prices times {LOT_UNITS}, averaged"),
                  ("profit per expiry day, Rs", "the average after the discount broker's charges and the spread"),
                  ("luck-wobbles", "its t-stat"),
                  ("total, Rs", "all the days added up"),
                  ("worst single day, Rs", "the biggest one-day loss"),
                  ("worst losing run, Rs", "the drawdown: the largest fall of the running total from a high point to a later low")])
    rows = []
    for h, lab in (("TEST", "test"), ("TRAIN", "train")):
        for tag, name in (("max", "max-OI straddle"), ("atm", "at-the-money straddle"), ("diff", "max-OI minus at-the-money")):
            x = s[h][tag]
            prem = "-" if tag == "diff" else f0(T[h][f"{tag}_prem"].mean() * LOT_UNITS)
            rows.append({"trade, half": f"{name}, {lab}", "expiry days": x["n"],
                         "days that made money": pct(x["wins"], x["n"]) if tag != "diff" else f"{x['wins']} better, {same[h]} one trade",
                         "premium collected per day, Rs": prem, "profit per expiry day, Rs": rs(x["mean"]),
                         "luck-wobbles": f2(x["t"]), "total, Rs": rs(x["total"]), "worst single day, Rs": rs(x["worst"]),
                         "worst losing run, Rs": f"-{x['run']:,.0f}"})
    rep.table(pd.DataFrame(rows).set_index("trade, half"), floatfmt="g")
    say(rep, f"What this table says: on test the max-OI straddle made Rs {s['TEST']['max']['mean']:+,.0f} a day (t "
             f"{s['TEST']['max']['t']:.2f}) and the at-the-money straddle Rs {s['TEST']['atm']['mean']:+,.0f} (t {s['TEST']['atm']['t']:.2f}), "
             f"a difference of Rs {s['TEST']['diff']['mean']:+,.0f} a day at {s['TEST']['diff']['t']:.2f} luck-wobbles; on train the "
             f"difference is Rs {s['TRAIN']['diff']['mean']:+,.0f} (t {s['TRAIN']['diff']['t']:.2f}).")
    say(rep, f"Worth noticing: the max-OI straddle collects about {T['TEST']['max_prem'].mean() / T['TEST']['atm_prem'].mean():.1f} times "
             "the premium, because its strike usually sits off the money and one leg is already in the money; it then pays out more "
             f"than that extra. On the {len(dT)} test days the strikes differed it did Rs {s_dd['mean']:+,.0f} a day versus the "
             f"at-the-money straddle (t {s_dd['t']:.2f}).")
    if be["max"] < 0:
        be_txt = (f"Break-even spread: the max-OI straddle loses on test even with no spread at all (it would need Rs {abs(be['max']):.2f} "
                  f"a unit per leg paid to it), while the at-the-money straddle breaks even at a half-spread of Rs {be['atm']:.2f}.")
    else:
        be_txt = (f"Break-even spread: the max-OI straddle's test profit falls to zero at a half-spread of Rs {be['max']:.2f} a unit per "
                  f"leg (the at-the-money straddle's at Rs {be['atm']:.2f}).")
    say(rep, be_txt)
    say(rep, f"Row 48 tie-out: on row 48's own {tie['TEST']['n']} test and {tie['TRAIN']['n']} train days at its lot of 75, this file's "
             f"at-the-money straddle makes Rs {tie['TEST']['mean']:+,.0f} (t {tie['TEST']['t']:.2f}) and Rs {tie['TRAIN']['mean']:+,.0f} "
             f"(t {tie['TRAIN']['t']:.2f}) a day, against row 48's Rs +2,076 (t 2.79) and Rs +816 (t 2.38): "
             f"{'the same to the rupee' if tie_ok else 'NOT the same; see the printed check'}.")
    say(rep, "A limit: when the max-OI strike sits a few hundred points off the money, one of its legs is deep in the money and its "
             "opening print can be thin, so the Rs 0.50 half-spread may be generous to the max-OI straddle there.")

    # ============================================================== 09:16
    rep.h("4. Sensitivity, not graded: the same trades sold at the 09:16 close", 2)
    say(rep, "The expiry-day first trade sits well above the price a minute later: about 14% on one year of minute prices (rows 48 and "
             "50) and 7.5% on five years (row 57), and a real order may not reach it. So both straddles are also priced at the close of "
             "the 09:16 one-minute bar (the last trade before 09:17), from the Kaggle one-minute chains, January 2020 to October 2024.")
    say(rep, "The graded open-price version may be unreachable. One row is one trade in one part of that window, per lot.")
    columns(rep, [("trade, window", "which straddle, or the difference, and which years"),
                  ("expiry days", "days on which all four legs traded in the 09:16 bar"),
                  ("profit per day at 09:16, Rs", "sold at the close of the 09:16 bar and held to settlement, after cost (that "
                   f"minute's measured half-spread, Rs {costs.option_half_spread('09:16', 0):.3f} a unit a leg)"),
                  ("luck-wobbles at 09:16", "its t-stat"),
                  ("same days at the open, Rs", "the same days sold at the first trade, as graded"),
                  ("luck-wobbles at the open", "its t-stat"),
                  ("premium at 09:16 below the open, %", "how much cheaper the straddle was at 09:16 than at its first trade")])
    rows = []
    for lab, a in K16.items():
        for tag, name in (("max", "max-OI straddle"), ("atm", "at-the-money straddle"), ("diff", "max-OI minus at-the-money")):
            x16, x0 = stats(a[f"k_{tag}_rs"]), stats(a[f"{tag}_rs"])
            cheap = "-" if tag == "diff" else f"{(1 - a[f'k_{tag}_prem'].mean() / a[f'{tag}_prem'].mean()) * 100:.1f}"
            rows.append({"trade, window": f"{name}, {lab}", "expiry days": x16["n"],
                         "profit per day at 09:16, Rs": rs(x16["mean"]), "luck-wobbles at 09:16": f2(x16["t"]),
                         "same days at the open, Rs": rs(x0["mean"]), "luck-wobbles at the open": f2(x0["t"]),
                         "premium at 09:16 below the open, %": cheap})
    rep.table(pd.DataFrame(rows).set_index("trade, window"), floatfmt="g")
    a = K16["2024 (Jan-Oct, test)"]
    say(rep, f"What this table says: sold at the 09:16 close on the {len(a)} test-part days, the max-OI straddle made "
             f"Rs {k16_max['mean']:+,.0f} a day (t {k16_max['t']:.2f}) and stayed Rs {-k16_diff['mean']:,.0f} a day behind the at-the-money "
             f"straddle (t {k16_diff['t']:.2f}); {len(a)} days is a small sample, but nothing here rescues the max-OI trade.")
    say(rep, f"Worth noticing: the max-OI straddle's opening premium was only {(1 - a['k_max_prem'].mean() / a['max_prem'].mean()) * 100:.1f}% "
             f"above its 09:16 price, against {(1 - a['k_atm_prem'].mean() / a['atm_prem'].mean()) * 100:.1f}% for the at-the-money "
             "straddle: the rich first print sits mainly in the at-the-money options.")
    say(rep, f"Days dropped from this check: {len(kdrop)}" + (" (" + "; ".join(f"{d:%Y-%m-%d}, {r.replace('dropped: ', '')}"
                                                               for d, r in kdrop['k_status'].items()) + ")" if len(kdrop) else "") + ". "
             f"Alignment: the 09:15 bar's open equals the panel's daily open within Rs 0.05 on {int((align < 0.05).sum())} of "
             f"{int(align.notna().sum())} legs.")

    # ============================================================== papers
    rep.h("What the papers say (web sources, abstracts only, unverified)", 2)
    say(rep, "Ni, Pearson and Poteshman (Journal of Financial Economics 2005, 78(1), 49-87): on US option expiration dates the closing "
             "prices of stocks with listed options cluster at strike prices, moving their returns by at least 16.5 basis points (0.165%) "
             "on average; they credit market makers' hedge rebalancing and manipulation by firms' proprietary traders. Only the "
             "abstract was read, so this is UNVERIFIED.")
    rep.text("Source: Web - https://scholars.hkbu.edu.hk/en/publications/stock-price-clustering-on-option-expiration-dates-3/ (abstract)")
    say(rep, "Golez and Jackwerth (Journal of Financial Economics 2012, 106(3), 566-585): S&P 500 futures finish near the closest strike "
             "more often on days options on them expire than on other days, through market makers adjusting their hedges (the futures "
             "they hold against their options) and individuals reselling in-the-money options; stronger in recent years. Abstract only: "
             "UNVERIFIED.")
    rep.text("Source: Web - https://ideas.repec.org/p/knz/dpteco/1012.html (abstract)\n\n"
             "Source: Web - https://econpapers.repec.org/article/eeejfinec/v_3a106_3ay_3a2012_3ai_3a3_3ap_3a566-585.htm (citation)")
    say(rep, "Both describe a pull toward strikes in general, the closest one in Golez and Jackwerth. Neither abstract singles out the "
             "strike with the most open interest, which is the folklore this row grades, and this file does not test the "
             "nearest-strike version.")

    # ============================================================== sizing
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One row is a position size for one straddle. Margin (the deposit the broker blocks) is {MARGIN_PCT:.1f}% of the contract "
             f"value, the exchange figure row 50 found for a short at-the-money straddle (Rs 1,97,612 a lot of 65 on 18 Sep 2026), "
             f"about Rs {margin:,.0f} a lot at test-period index levels. Risk-managed is the most lots whose worst losing run since 2019 "
             f"stays at or under {DD_LIMIT * 100:.0f}% of capital; all-in is the most lots the margin allows.")
    columns(rep, [("size", "which straddle and which of the two sizes"),
                  ("lots", f"how many lots of {LOT_UNITS}"),
                  ("margin needed, Rs", f"the deposit at {MARGIN_PCT:.1f}% of the contract value"),
                  ("profit per month, Rs", f"the test half's total over its {months} months, at this size"),
                  ("worst single day, Rs", "the biggest one-day loss on the whole record, at this size"),
                  ("worst single day, % of capital", "the same as a share of the test capital"),
                  ("worst losing run, Rs", "the deepest drawdown on the whole record, at this size"),
                  ("worst losing run, % of capital", "the same as a share of the test capital")])
    rows = []
    for tag, name in (("max", "max-OI straddle"), ("atm", "at-the-money straddle")):
        z = size[tag]
        for lab, n in (("risk-managed", z["risk_lots"]), ("all-in", z["all_in_lots"])):
            rows.append({"size": f"{name}, {lab}", "lots": n, "margin needed, Rs": f"{margin * n:,.0f}",
                         "profit per month, Rs": rs(z["month1"] * n), "worst single day, Rs": rs(z["worst1"] * n),
                         "worst single day, % of capital": f"{-z['worst1'] * n / CAPITAL * 100:.1f}",
                         "worst losing run, Rs": f"-{z['dd_per_lot'] * n:,.0f}",
                         "worst losing run, % of capital": f"{z['dd_per_lot'] * n / CAPITAL * 100:.0f}"})
    rep.table(pd.DataFrame(rows).set_index("size"), floatfmt="g")
    say(rep, f"What this table says: at {L} lot{'s' if L != 1 else ''} the max-OI straddle {earn} about Rs {abs(month_rs):,.0f} a month on "
             f"test and its worst run on record is Rs {run_rs:,.0f} ({run_rs / CAPITAL * 100:.0f}% of capital); the at-the-money "
             f"straddle at {size['atm']['risk_lots']} lots earns Rs {size['atm']['month1'] * size['atm']['risk_lots']:+,.0f}, on the opening print."
             + ("" if size["max"]["fits_limit"] else " Even one lot of the max-OI straddle breaks the 20% limit."))
    say(rep, "Worth noticing: row 50's report adds that on expiry day itself the exchange charges an extra 2% of contract value per "
             "short leg, so the broker would block more than this table assumes on the very day the trade is placed.")

    # ============================================================== verdict
    rep.h("Verdict", 2)
    say(rep, f"Gate 1 asked whether, on the test half, the index settled nearer the max-OI strike than a strike drawn from the previous "
             f"evening's open interest, by more than 2 luck-wobbles. It settled {g1['mean']:.0f} points nearer on average across "
             f"{g1['n']} days, {g1['t']:.1f} luck-wobbles, so it {'passes' if gate1 else 'fails'} (train {g1_train['t']:.1f}).")
    say(rep, f"Gate 2 asked whether the max-OI straddle made more after cost than the at-the-money straddle on the test half. It made "
             f"Rs {s['TEST']['max']['mean']:+,.0f} a day against Rs {s['TEST']['atm']['mean']:+,.0f}, a difference of Rs "
             f"{s['TEST']['diff']['mean']:+,.0f} at {s['TEST']['diff']['t']:.2f} luck-wobbles, so it {'passes' if gate2 else 'fails'}.")
    say(rep, f"{'PASS' if passed else 'FAIL'}. Row 53 needs both gates. Gate 1's pass is no evidence of pinning: the strike nearest the "
             f"previous close, chosen without any open interest, beats the same null by {naive_g['t']:.1f} luck-wobbles, and against "
             f"that strike the max-OI strike finishes farther away at {bench['t']:.1f}.")
    say(rep, "What no table here prices: the real bid-ask at 09:15 on an expiry morning, and the tail. A short straddle's loss has no "
             "ceiling, and one violent afternoon can undo months of small gains.")

    rep.h("The three things to take away", 2)
    say(rep, f"1. No pinning to the biggest open interest. On expiry day NIFTY settled farther from the max-OI strike than from the plain "
             f"strike nearest the previous close, by {-bench['mean']:.0f} points a day on test (t {bench['t']:.1f}) and "
             f"{-benchR['mean']:.0f} on train (t {benchR['t']:.1f}). The registered gate passes only because its yardstick, a strike "
             "drawn from the open interest, is loose.")
    say(rep, f"2. The trade loses. Sold at the open, the max-OI straddle made Rs {s['TEST']['max']['mean']:+,.0f} a lot a day on test "
             f"while the at-the-money straddle made Rs {s['TEST']['atm']['mean']:+,.0f}; at the 09:16 close it made Rs "
             f"{k16_max['mean']:+,.0f} on {len(a)} test-part days. Selling at the money stays the better of the two, and its own profit "
             "still rests on the opening print (rows 48 and 57).")
    say(rep, f"3. Max pain is folklore on NIFTY too. It sits close to the money, so it often looks right, but the index settled "
             f"{-bp['mean']:.0f} points a day farther from it than from the naive strike on test (t {bp['t']:.1f}) and "
             f"{-bpR['mean']:.0f} on train (t {bpR['t']:.1f}).")
    rep.save()

if __name__ == "__main__":
    main()
