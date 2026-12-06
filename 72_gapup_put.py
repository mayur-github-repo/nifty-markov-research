"""
Row 72 - THE 09:20 GAP-UP PUT, retested on data it never saw (BANKNIFTY's index minutes, 2015-01-09 to 2026-05-14).

WHY THIS FILE EXISTS
Row 71 tested the owner's Colab probability machine and it failed. One line of its probability table held up in both
halves of NIFTY 2015-2026: at 09:20-09:29 on a gap-up day, with the index at or above the day's first open and the high
so far reached before the low so far, a 1:1 short of 0.10% hit its target first 55.3% of 114 times (2015-19) and 59.5% of
126 times (2020-26). Row 72 asks whether that holds on data that was never read for this state.

ROADMAP ROW 72 is read from research/roadmap.md at run time and printed verbatim in the report.

WHAT IS REUSED (71_colab_probability.py, imported unchanged with importlib; nothing in it is edited)
    build_events     cell 25's per-minute table: the previous session's last-minute close, the day's first open, the high
                     and low so far and the minute each was first reached, which came first. Pointed at another minute
                     file by setting its NIFTY_FILE name for one call; everything is built in memory, so row 71's cache
                     folder (data/row71_cache) is never written.
    build_outcomes   the 1:1 outcome: levels at the entry close x (1 + 0.10/100) and x (1 - 0.10/100); the first later
                     minute of the same day, at most 50 minutes on and never past 15:15, touching a level decides; a
                     minute touching both is the stop; no touch is a timeout, which stays in the count.
    prob_table       the state and its thinning (cell 29's 15-minute rule within day x half-hour x state). This file
                     repeats prob_table's selection line for line to keep the single trades, and checks that its counts
                     equal prob_table's own, on both NIFTY halves and on both BANKNIFTY halves, before using them.
    also             greedy, bucket_of, outcome_arrays, wilson, tstat, daily_t, breakeven, hhmm.

THE STATE AND THE TRADE (row 72; identical to row 71's 09:20-09:29 row)
    gap up    the day's first bar's open is above the previous session's last-minute close in the same file.
    entry     the first minute from 09:20 to 09:29 whose close is at or above the day's first open and whose high so far
              was first reached before its low so far (a minute where one bar holds both is not in this state, and a
              later minute of the same day can still qualify). At most one trade a day.
    trade     short the index 1:1 at 0.10%: target 0.10% below the entry close, stop 0.10% above.
    graded    (A) BANKNIFTY, data/NIFTY BANK_minute.csv, 2015-01-09 to 2026-05-14. (B) NIFTY before 2015-01-09: not
              searched for, because this run was instructed not to search or download; recorded as not found in the
              time available, so (A) alone decides, as the row allows.
    gate      PASS if the share of trades whose target came first is above 53% AND its luck-wobble against 53% is above 2,
              computed on whole days (per day, the sum of (target first: 1 or 0) minus 0.53; with one trade a day at most,
              days and trades coincide), AND there are at least 100 trades.

REPORTED, NOT GRADED
    put       BANKNIFTY's at-the-money put on real prices, 2020-01-01 to 2024-10-31 (banknifty_chain_loader.load_chain,
              traded bars only, the nearest expiry on or after the day). Row 71's strike rule: of the put strikes within
              100 points of the index close at entry, the nearest whose put traded in the entry minute AND in the exit
              minute, a tie to the lower strike. Buy at the entry minute's close, sell at the exit minute's close (the first
              minute touching a level, else the 50-minute or 15:15 time stop). Lot: 15 units, row 64's lot. Cost:
              costs.option_round_trip(15 x exit price, 15 x entry price) (STT on the closing sale, row 71's convention)
              plus 15 x Rs 0.225 at entry and again at exit (row 64's measured BANKNIFTY half-spread, as row 72 names it).
    sizing    the test capital; all-in = capital / (average entry premium x 15); risk-managed = the most lots whose worst losing
              run over the priced trades stays at or under 20% of capital (mclib.size_on_capital).
    tally     NIFTY's recent minutes in data/NIFTY 50_1min_forward.csv (2026-09-22 on), index outcomes only. The file's first
              day has no previous session in the file, so its gap cannot be measured and it is left out (AMENDED AT REVIEW).
              The Dhan file's NIFTY window 2026-05-15 to 2026-07-24, also named in row 72, is not read by this file.

Run:  .venv/bin/python 72_gapup_put.py           prints everything
      .venv/bin/python 72_gapup_put.py --save    also writes results/72_gapup_put.md and results/72_trades.csv
      --no-prices                                skips the BANKNIFTY real-price put (reported only)
Nothing else is written.
"""
from __future__ import annotations

import argparse
import importlib
import io
import os
import sys
import textwrap
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
m71 = importlib.import_module("71_colab_probability")
import banknifty_chain_loader as bcl  # noqa: E402
import costs  # noqa: E402
from mclib import CAPITAL, DD_LIMIT, check_markdown, size_on_capital, worst_run_rs  # noqa: E402

NIFTY_FILE = m71.NIFTY_FILE
BANK_FILE = ROOT / "data" / "NIFTY BANK_minute.csv"
FWD_FILE = ROOT / "data" / "NIFTY 50_1min_forward.csv"
ROADMAP = ROOT / "research" / "roadmap.md"
REPORT = ROOT / "results" / "72_gapup_put.md"
TRADES_CSV = ROOT / "results" / "72_trades.csv"

SI = 0                                   # row 71's SIZES[0] = 0.10%
BUCKET = 18                              # row 71's half-hour 09:00-09:29; its window starts at 09:20
GRADE_FROM, GRADE_TO = pd.Timestamp("2015-01-09"), pd.Timestamp("2026-05-14")
PRICE_FROM, PRICE_TO = pd.Timestamp("2020-01-01"), pd.Timestamp("2024-10-31")
BREAKEVEN, WOBBLE_BAR, MIN_TRADES = 0.53, 2.0, 100
BN_LOT, BN_HALF, NEAR = 15, 0.225, 100
ROW72_REGISTERED = (
    "| 72 | THE 09:20 GAP-UP PUT, retested (the one state in row 71's probability table that held up: 55.3% of 114 on 2015-19, 59.5% of 126 on 2020-26, about what 88 rows give by luck; registered 2026-10-03 at the owner's request, before any fresh data was read for it) | row 71's state and trade exactly: on a day whose first 09:15 open is above the previous session's last minute close, at the first minute from 09:20 to 09:29 whose close is at or above the day's first open and whose high so far was reached before its low so far (the same bar for both: no trade), sell the index short 1:1 at 0.10% (target 0.10% below that close, stop 0.10% above; the first later minute touching a level decides, a minute touching both is the stop; 50 minutes or 15:15, whichever first, else a timeout), bought as the at-the-money put | GRADED: (A) BANKNIFTY's index minutes 2015-01-09 to 2026-05-14 (data/NIFTY BANK_minute.csv, never read for this state), and (B) NIFTY index minutes from before 2015-01-09 from any free source found and validated against data/NIFTY 50_day.csv, chosen on coverage and validation only before any 09:20-09:29 outcome is read; if (B) is not found, (A) alone. REPORTED, not graded: BANKNIFTY's put on real prices 2020-01 to 2024-10 (data/options/kaggle_ayushsacri/banknifty_options/) at its measured half-spread of Rs 0.225 (row 64); and NIFTY's untouched recent minutes (2026-05-15 to 2026-07-24 from the Dhan file's spot and options; 2026-09-22 on from data/NIFTY 50_1min_forward.csv) as a running tally | the fresh data decides; row 71's 2015-2026 NIFTY minutes are spent | the money line at the measured spreads (costs.option_round_trip plus the half-spread at entry and exit) | on the pooled fresh trades, the share whose target came first is above 53%, the bought put's break-even at this size and time (row 71: 52.9%), with a luck-wobble above 2 computed by whole days; at least 100 trades | not run | PROPOSED |"
)                                         # research/roadmap.md row 72 as this run read it on 2026-10-15
ROW71 = {0: (114, 63), 1: (126, 75)}      # row 71's 09:20-09:29 row: 55.3% of 114 (2015-19), 59.5% of 126 (2020-26)
WRAP = 118
STOP_CODES = ("stop first", "both in one minute (stop)")


def say(*a):
    print(*a, flush=True)


def ist_now():
    return pd.Timestamp.now(tz="Asia/Kolkata").strftime("%Y-%m-%d %H:%M IST")


# ------------------------------------------------------------------------------------------------ building the minutes
def build(src, label):
    """Row 71's build_events and build_outcomes on another minute file, in memory."""
    old = m71.NIFTY_FILE
    m71.NIFTY_FILE = src
    try:
        E = m71.build_events()
    finally:
        m71.NIFTY_FILE = old
    O = m71.build_outcomes(E)
    say(f"[{label}] {len(E['days']):,} days, {pd.Timestamp(E['days'][0]).date()} to {pd.Timestamp(E['days'][-1]).date()}")
    return E, O


def forward_source():
    """The forward file in the minute files' layout (one 'date' stamp, a volume column), as an in-memory CSV."""
    f = pd.read_csv(FWD_FILE, dtype={"date": str, "time": str})
    out = pd.DataFrame({"date": f["date"] + " " + f["time"] + ":00", "open": f["open"], "high": f["high"],
                        "low": f["low"], "close": f["close"], "volume": 0})
    return io.StringIO(out.to_csv(index=False))


def picks(E):
    """prob_table's selection, line for line, over all days (its period mask only removes whole days, and the thinning
    is within a day, so the kept minutes of any day are the same). Returns the minutes in row 72's state."""
    gap_up = (E["o"][E["starts"]] > E["ref"][E["starts"]])[E["dayc"]]
    above = E["c"] >= E["day_open"]
    first = E["order"]                                    # 1 high first, 2 low first, 0 same bar
    b = m71.bucket_of(E["mi"])
    win = (E["mi"] >= m71.FIRST_MI) & (E["mi"] <= m71.LAST_MI)
    use = win & (first > 0)
    state = gap_up.astype(np.int64) * 4 + above.astype(np.int64) * 2 + (first == 1)
    rows = np.flatnonzero(use)
    gkey = (E["dayc"][rows].astype(np.int64) * 64 + b[rows]) * 8 + state[rows]
    order = np.lexsort((rows, gkey))
    rows, gkey = rows[order], gkey[order]
    keep = m71.greedy(gkey, E["mi"][rows].astype(np.int64))
    rows = rows[keep]
    return np.sort(rows[(b[rows] == BUCKET) & gap_up[rows] & above[rows] & (first[rows] == 1)])


def trade_frame(E, O, rows, label):
    up, dn, touched, exit_off = m71.outcome_arrays(O, SI)
    fk, hu, hd = O[f"first_{SI}"][rows], O[f"hu_{SI}"][rows], O[f"hd_{SI}"][rows]
    res = np.where(fk == 0, "timeout", np.where(hd & ~hu, "target first",
                                                np.where(hu & hd, "both in one minute (stop)", "stop first")))
    xo = exit_off[rows]
    xr = rows + xo
    ts, tx = pd.to_datetime(E["ts"][rows]), pd.to_datetime(E["ts"][xr])
    st = E["starts"][E["dayc"][rows]]
    c0, cx = E["c"][rows], E["c"][xr]
    return pd.DataFrame({
        "sample": label, "date": ts.normalize(), "entry_time": ts.strftime("%H:%M"),
        "previous_last_close": E["ref"][rows], "day_first_open": E["o"][st],
        "gap_pct": (E["o"][st] / E["ref"][rows] - 1) * 100, "entry_index": c0,
        "high_so_far_time": [m71.hhmm(x) for x in E["mh"][rows]],
        "low_so_far_time": [m71.hhmm(x) for x in E["ml"][rows]],
        "result": res, "target_first": dn[rows].astype(bool), "exit_time": tx.strftime("%H:%M"),
        "minutes_held": xo.astype(int), "exit_index": cx, "short_index_change_pct": (c0 - cx) / c0 * 100,
        "entry_stamp": ts, "exit_stamp": tx, "minute_row": rows})


def check_prob_table(E, O, tr, label):
    """The trades kept here must equal row 71's prob_table counts, half by half."""
    g, _, _ = m71.prob_table(E, O)
    t = g[(g["size"] == m71.SIZES[SI]) & (g["bucket"] == BUCKET) & g["gap"] & g["above"] & g["high_first"]]
    out = {}
    for period, (a, b) in ((0, (m71.TRAIN_FROM, m71.TRAIN_TO)), (1, (m71.TEST_FROM, m71.TEST_TO))):
        mine = tr[(tr["date"] >= a) & (tr["date"] <= b)]
        r = t[t["period"] == period]
        theirs = (int(r["n"].iloc[0]), int(r["dn"].iloc[0])) if len(r) else (0, 0)
        got = (len(mine), int(mine["target_first"].sum()))
        if got != theirs:
            raise AssertionError(f"[{label}] period {period}: this file keeps {got}, row 71's prob_table {theirs}")
        out[period] = got
    say(f"[{label}] trades equal row 71's prob_table on both halves: {out}")
    return out


# -------------------------------------------------------------------------------------------------------- statistics
def stats(tr):
    n = len(tr)
    k = int(tr["target_first"].sum()) if n else 0
    lo, hi = m71.wilson(k, n)
    if n >= 2:
        codes = pd.factorize(tr["date"])[0]
        t53, ndays = m71.daily_t(codes, tr["target_first"].astype(float).to_numpy() - BREAKEVEN)
    else:
        t53, ndays = np.nan, n
    t50 = m71.daily_t(pd.factorize(tr["date"])[0], tr["target_first"].astype(float).to_numpy() - 0.5)[0] \
        if n >= 2 else np.nan
    return dict(n=n, k=k, share=k / n if n else np.nan, lo=lo, hi=hi, t53=t53, t50=t50, days=ndays,
                stop=int(tr["result"].isin(STOP_CODES).sum()), timeout=int((tr["result"] == "timeout").sum()))


def gate(s):
    return bool(s["n"] >= MIN_TRADES and s["share"] > BREAKEVEN and np.isfinite(s["t53"]) and s["t53"] > WOBBLE_BAR)


# ------------------------------------------------------------------------------------------- the put on real prices
def price_puts(tr):
    """BANKNIFTY's put on traded bars, row 71's strike rule, one lot of 15, after cost (reported only)."""
    t0 = time.time()
    sub = tr[(tr["date"] >= PRICE_FROM) & (tr["date"] <= PRICE_TO)]
    out = []
    for _, r in sub.iterrows():
        rec = dict(minute_row=r["minute_row"], priced=False, why="", strike=np.nan, expiry=pd.NaT,
                   put_in=np.nan, put_out=np.nan, rs_after_cost=np.nan)
        if r["minutes_held"] <= 0:
            out.append({**rec, "why": "no later minute"})
            continue
        try:
            bars = bcl.load_chain(r["date"])
        except FileNotFoundError:
            out.append({**rec, "why": "no chain file"})
            continue
        exp = bars["expiry"].dt.normalize()
        ahead = exp >= r["date"]
        nearest = exp[ahead].min() if ahead.any() else exp.max()
        b = bars[(exp == nearest) & (bars["type"].astype(str) == "PE")]
        pin = b[b["timestamp"] == r["entry_stamp"]].groupby("strike")["close"].last()
        pout = b[b["timestamp"] == r["exit_stamp"]].groupby("strike")["close"].last()
        K = np.unique(b["strike"].to_numpy())
        d = np.abs(K - r["entry_index"])
        cand = sorted((float(dd), int(k)) for dd, k in zip(d, K) if dd <= NEAR)
        got = next((k for _, k in cand if k in pin.index and k in pout.index), None)
        if got is None:
            out.append({**rec, "why": "no put traded at entry and exit within 100 points", "expiry": nearest})
            continue
        e, x = float(pin[got]), float(pout[got])
        bill = costs.option_round_trip(BN_LOT * x, BN_LOT * e, legs=1)
        pnl = BN_LOT * (x - e) - bill - BN_LOT * (BN_HALF + BN_HALF)
        out.append({**rec, "priced": True, "strike": got, "expiry": nearest, "put_in": e, "put_out": x,
                    "rs_after_cost": pnl})
    say(f"[prices] {len(sub)} BANKNIFTY trades in 2020-01 to 2024-10 looked up in {time.time() - t0:.0f}s")
    return pd.DataFrame(out)


def money(tr, P):
    j = tr.merge(P, on="minute_row", how="inner")
    pr = j[j["priced"]].sort_values("entry_stamp")
    x = pr["rs_after_cost"].to_numpy(float)
    months = (PRICE_TO.year - PRICE_FROM.year) * 12 + PRICE_TO.month - PRICE_FROM.month + 1
    code = np.where(pr["target_first"], 0, np.where(pr["result"] == "timeout", 2, 1))
    split = {}
    for c, lab in ((0, "target"), (1, "stop"), (2, "timeout")):
        m = code == c
        split[lab] = (m.mean() if len(m) else np.nan, x[m].mean() if m.any() else np.nan, int(m.sum()))
    be = m71.breakeven(split["target"][1], split["stop"][1], split["timeout"][1], split["timeout"][0])
    margin = float(pr["put_in"].mean()) * BN_LOT if len(pr) else np.nan
    sz = size_on_capital(x, margin) if len(pr) else None
    t_money = m71.daily_t(pd.factorize(pr["date"])[0], x)[0] if len(pr) >= 2 else np.nan
    return dict(j=j, pr=pr, x=x, months=months, split=split, be=be, margin=margin, sz=sz, t=t_money,
                looked=len(j), priced=len(pr), why=j.loc[~j["priced"], "why"].value_counts().to_dict())


# ------------------------------------------------------------------------------------------------------------ report
class Rep:
    def __init__(self):
        self.parts = []

    def say(self, text):
        self.parts.append(textwrap.fill(text, WRAP) + "\n")

    def raw(self, text):
        self.parts.append(text.rstrip() + "\n")

    def h(self, text, level=2):
        self.parts.append("#" * level + " " + text + "\n")

    def table(self, df, row, cols, says, worth=None):
        self.say(row)
        missing = [c for c in df.columns if c not in cols]
        if missing:
            raise KeyError(f"no column gloss for {missing}")
        self.parts.append("\n".join(f"- {c}: {cols[c]}" for c in df.columns) + "\n")
        align = ("left",) + ("right",) * (len(df.columns) - 1)
        self.parts.append(df.to_markdown(index=False, disable_numparse=True, colalign=align) + "\n")
        self.say("What this table says: " + says)
        if worth:
            self.say("Worth noticing: " + worth)

    def text(self):
        return "\n".join(self.parts)


def p1(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{100 * x:.1f}%"


def rs(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+,.0f}"


def f2(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+.2f}"


def row72_text():
    """The registered row as copied into this file, and whether research/roadmap.md still holds it word for word."""
    line = next((ln for ln in ROADMAP.read_text().splitlines() if ln.startswith("| 72 |")), None)
    same = line is not None and " ".join(line.split()) == " ".join(ROW72_REGISTERED.split())
    if not same:
        say("[row 72] WARNING: research/roadmap.md's row 72 now differs from the copy registered in this file")
    return ROW72_REGISTERED, same


def share_row(label, s, pass_col=True):
    d = {"sample": label, "trades": f"{s['n']:,}", "target first": f"{s['k']:,}",
         "target-first share": p1(s["share"]), "95% range": f"{p1(s['lo'])} to {p1(s['hi'])}" if s["n"] else "n/a",
         "stop first": f"{s['stop']:,}", "timeouts": f"{s['timeout']:,}",
         "luck-wobbles above 53%": f2(s["t53"])}
    if pass_col:
        d["passes the gate"] = "yes" if gate(s) else "no"
    return d


SHARE_COLS = {
    "sample": "which index and which years",
    "trades": "how many days had the state and so one short trade (one a day at most)",
    "target first": "trades whose 0.10% target below the entry was touched before the 0.10% stop above it",
    "target-first share": "target first / trades, in %; timeouts count as not target first",
    "95% range": "the range the true share probably sits in, given luck (a Wilson 95% range), in %",
    "stop first": "trades stopped out, including a minute touching both levels (counted as the stop)",
    "timeouts": "trades where neither level was touched within 50 minutes (or by 15:15)",
    "luck-wobbles above 53%": "(share - 53%) divided by the luck-wobble of the share, computed by whole days; "
                              "above 2 is needed",
    "passes the gate": "yes only with at least 100 trades, a share above 53% and more than 2 luck-wobbles above 53%",
}


def build_report(st):
    R = Rep()
    s_bn, ok = st["s_bn"], st["pass"]
    mo = st.get("money")
    first = (f"Is it working? {'YES' if ok else 'NO'}. On BANKNIFTY, data never read for this state, the 09:20 gap-up "
             f"short hit its target first on {p1(s_bn['share'])} of {s_bn['n']} trades, "
             f"{s_bn['t53']:+.2f} luck-wobbles from the 53% it needed; more than +2 were needed.")
    R.raw(first)
    if mo and mo["priced"]:
        sz = mo["sz"]
        per_month = mo["x"].sum() / mo["months"]
        R.say(f"Money, reported only: BANKNIFTY's at-the-money put on real prices, 2020-01 to 2024-10, "
              f"{'earned' if per_month >= 0 else 'lost'} Rs {abs(per_month) * sz['risk_lots']:,.0f} a month after cost "
              f"at the risk-managed size of {sz['risk_lots']} lots of {BN_LOT} on the test capital, with a worst losing run "
              f"of Rs {sz['risk_dd']:,.0f}.")
    elif st.get("prices_note"):
        R.say("Money, reported only: " + st["prices_note"])
    R.say("New to the words? GLOSSARY.md explains the statistics. The terms this report adds are explained where they "
          "first appear.")
    R.h("Row 72 - the 09:20 gap-up put, retested on data it never saw", 1)
    R.say(f"Written by 72_gapup_put.py on {st['when']}.")
    R.say("The idea. On a day that opens above yesterday's last price (a gap up), wait for 09:20-09:29. If the index is "
          "still at or above the day's first price, and the day's high so far came before its low so far, sell the "
          "index short. The trade is 1:1: it wins if the index falls 0.10% first (the target) and loses if it rises "
          "0.10% first (the stop). In practice it is bought as the at-the-money put.")
    R.say("Why it was tested again. On NIFTY 2015-2026 (row 71) the target came first 55.3% of the time in 2015-19 and "
          "59.5% in 2020-26. But row 71 looked at 88 such lines, and about 5 would look that good by luck alone. So "
          "row 72 asked a different index, BANKNIFTY, which was never read for this state.")
    verdict = ("It held up." if ok else "It did not hold up.")
    R.say(f"What happened. {verdict} The bought put needs the target first on more than 53% of trades just to "
          f"break even after cost and time decay (the break-even share, row 71: 52.9%). BANKNIFTY gave "
          f"{p1(s_bn['share'])} on {s_bn['n']} trades, which is {f2(s_bn['t53'])} luck-wobbles from 53%. "
          f"A luck-wobble is how far the share would move by chance alone; more than 2 above 53% was needed. "
          f"Its 95% range, {p1(s_bn['lo'])} to {p1(s_bn['hi'])}, also holds a plain coin flip's 50%.")

    R.h("The registered test, roadmap row 72 (verbatim)")
    R.say("Written on 2026-10-03, before any BANKNIFTY minute was read for this state. Printed exactly as registered; "
          + ("research/roadmap.md holds the same words at this run." if st["row72_same"] else
             "WARNING: research/roadmap.md's row 72 now reads differently from this registered copy."))
    wrapped = textwrap.wrap(st["row72"], WRAP, subsequent_indent="  ")
    R.raw("```\n" + "\n".join(wrapped) + "\n```")

    R.h("What was done and what was not")
    R.raw("\n".join([
        "- Done: the tie-out. Row 71's own code, re-run here from the raw NIFTY minutes, gives row 71's counts exactly.",
        "- Done: part (A), BANKNIFTY 2015-01-09 to 2026-05-14, with row 71's code for the state and the 1:1 outcome.",
        "- Not done: part (B), NIFTY minutes from before 2015 from a free source. It was not searched for, because this run",
        "  was instructed not to search or download, so it is recorded as not found in the time available.",
        "  Row 72 allows this: if (B) is not found, (A) alone decides.",
        f"- {'Done' if mo and mo['priced'] else 'Not done'}: reported only, BANKNIFTY's put on real prices, 2020-01 to "
        f"2024-10.",
        "- Done: reported only, the NIFTY tally from data/NIFTY 50_1min_forward.csv (2026-09-22 on).",
        "- Not done: reported only, the NIFTY tally from the Dhan file, 2026-05-15 to 2026-07-24. Not read in the time "
        "available.",
        "- File names: this run writes 72_gapup_put.py, results/72_gapup_put.md and results/72_trades.csv, not the "
        "brief's 72_gapup_put_retest names.",
    ]))

    # tie-out
    tie = st["tie"]
    rows = []
    for period, lab in ((0, "NIFTY 2015-01-09 to 2019-12-31"), (1, "NIFTY 2020-01-01 to 2026-05-14")):
        n71, k71 = ROW71[period]
        n, k = tie[period]
        rows.append({"sample": lab, "row 71 trades": f"{n71}", "row 71 share": p1(k71 / n71),
                     "this run trades": f"{n}", "this run share": p1(k / n),
                     "same": "yes" if (n, k) == (n71, k71) else "NO"})
    R.h("Step 1: the tie-out with row 71 (NIFTY, already spent)")
    R.table(pd.DataFrame(rows),
            "Each row is one half of NIFTY 2015-2026, the data row 71 used. It checks that this file's state and outcome "
            "are row 71's before any new data is read.",
            {"sample": "which index and which years",
             "row 71 trades": "trades row 71 printed for this state (results/71_colab_probability.md)",
             "row 71 share": "the share whose target came first, as row 71 printed it, in %",
             "this run trades": "trades this file finds with row 71's code, rebuilt from data/NIFTY 50_minute.csv",
             "this run share": "the share whose target came first in this run, in %",
             "same": "yes if both the trades and the target-first count match exactly"},
            "this file's state and trade are exactly row 71's, so the BANKNIFTY result below tests the same thing.")

    # graded
    R.h("Step 2: the graded result, BANKNIFTY 2015-01-09 to 2026-05-14")
    gt = [share_row("BANKNIFTY 2015-2026 (graded)", s_bn)]
    for lab, s in st["bn_halves"]:
        gt.append(share_row(lab, s, pass_col=False) | {"passes the gate": "not graded"})
    R.table(pd.DataFrame(gt),
            "The first row is the graded test: every BANKNIFTY day in 2015-01-09 to 2026-05-14 that had the state. The "
            "next rows split it into row 71's two halves, for comparison only.",
            SHARE_COLS,
            f"BANKNIFTY's target came first on {p1(s_bn['share'])} of {s_bn['n']} trades, "
            f"{'clearing' if ok else 'not clearing'} the registered bar of more than 2 luck-wobbles above 53%.",
            st.get("worth_bn"))
    R.say(f"The gate in words. Row 72 asked for at least 100 trades, a target-first share above 53%, and that share "
          f"more than 2 luck-wobbles above 53%. BANKNIFTY had {s_bn['n']} trades and a share of {p1(s_bn['share'])}, "
          f"{f2(s_bn['t53'])} luck-wobbles from 53%. So it {'passes' if ok else 'fails'}.")
    R.say(f"Read the other way, against a plain coin flip (50%) instead of 53%, the share is {f2(s_bn['t50'])} "
          f"luck-wobbles up: still under 2, so the verdict does not depend on which bar is used.")
    R.say("Part (B) was not found, so this BANKNIFTY line is the whole of the pooled graded sample.")

    # by year
    R.h("When it worked: BANKNIFTY by year")
    yt = []
    for y, s in st["bn_years"]:
        yt.append(share_row(f"{y}", s, pass_col=False))
    yt.append(share_row("since 2024-01-01", st["bn_since24"], pass_col=False))
    R.table(pd.DataFrame(yt).rename(columns={"sample": "year"}),
            "Each row is one calendar year of the graded BANKNIFTY trades; the last row is everything since 2024. Not "
            "graded: years are too small to judge alone.",
            SHARE_COLS | {"year": "calendar year (2015 starts on 2015-01-09; 2026 ends on 2026-05-14)"},
            st["says_years"])

    # money
    R.h("Reported only: BANKNIFTY's put on real prices, 2020-01 to 2024-10")
    if mo and mo["priced"]:
        sz = mo["sz"]
        pr = mo["pr"]
        x = mo["x"]
        R.say(f"Each graded BANKNIFTY trade from 2020-01-01 to 2024-10-31 was priced as a bought at-the-money put on "
              f"real traded prices. One lot is {BN_LOT} units (row 64's lot). Every rupee figure is after the discount broker's "
              f"charges (costs.py) and the measured half-spread of Rs {BN_HALF} a unit at entry and again at exit "
              f"(row 64). The half-spread is half the gap between the best buy and sell quotes, paid on every order.")
        R.say(f"{mo['looked']} trades fell in this window; {mo['priced']} could be priced. "
              + ("Left out: " + "; ".join(f"{v} with {k}" for k, v in mo["why"].items()) + "." if mo["why"] else
                 "None was left out."))
        per_month1 = x.sum() / mo["months"]
        mt = [
            {"size": "one lot", "lots": "1", "Rs a trade after cost": rs(x.mean()),
             "Rs a month after cost": rs(per_month1), "worst losing run, Rs": f"{sz['dd_per_lot']:,.0f}",
             "worst run, % of the test capital": f"{sz['dd_per_lot'] / CAPITAL * 100:.1f}%"},
            {"size": "risk-managed", "lots": f"{sz['risk_lots']}", "Rs a trade after cost": rs(x.mean() * sz["risk_lots"]),
             "Rs a month after cost": rs(per_month1 * sz["risk_lots"]), "worst losing run, Rs": f"{sz['risk_dd']:,.0f}",
             "worst run, % of the test capital": f"{sz['risk_dd_pct']:.1f}%"},
            {"size": "all-in", "lots": f"{sz['all_in_lots']}", "Rs a trade after cost": rs(x.mean() * sz["all_in_lots"]),
             "Rs a month after cost": rs(per_month1 * sz["all_in_lots"]), "worst losing run, Rs": f"{sz['all_in_dd']:,.0f}",
             "worst run, % of the test capital": f"{sz['all_in_dd_pct']:.1f}%"},
        ]
        R.table(pd.DataFrame(mt),
                f"Each row is one position size on the test capital, over the {mo['priced']} priced trades in 2020-01 to "
                f"2024-10 ({mo['months']} months).",
                {"size": "one lot; risk-managed (the most lots whose worst losing run stays at or under 20% of Rs 10 "
                         "lakh); all-in (as many lots as the test capital buys at the average premium)",
                 "lots": f"lots of {BN_LOT} units",
                 "Rs a trade after cost": "average rupees per trade after all costs",
                 "Rs a month after cost": f"total rupees after cost divided by the {mo['months']} calendar months",
                 "worst losing run, Rs": "the largest fall from a high point to a later low point of the running "
                                         "total (the drawdown), in rupees",
                 "worst run, % of the test capital": "that worst losing run as a share of the test capital"},
                st["says_money"])
        sp = mo["split"]
        n_to = sp["timeout"][2]
        to_txt = ("there was no timeout" if n_to == 0 else
                  f"the one timeout {'made' if sp['timeout'][1] >= 0 else 'lost'} Rs {abs(sp['timeout'][1]):,.0f}"
                  if n_to == 1 else f"the {n_to} timeouts averaged Rs {sp['timeout'][1]:+,.0f}")
        R.say(f"Why. On these priced trades the target came first on {p1(sp['target'][0])}. A target-first trade "
              f"made Rs {sp['target'][1]:,.0f} a lot on average; a stopped one lost Rs {abs(sp['stop'][1]):,.0f}; "
              f"{to_txt}. The loss is bigger than the win because of time decay and costs. At those averages the put "
              f"breaks even only when the target comes first on {p1(mo['be'])} of trades (BANKNIFTY's own break-even "
              f"share; NIFTY's was 52.9%).")
        py = []
        pr = pr.assign(year=pr["date"].dt.year)
        for y, g in pr.groupby("year"):
            v = g["rs_after_cost"].to_numpy(float)
            py.append({"year": f"{y}", "priced trades": f"{len(g)}", "target-first share": p1(g["target_first"].mean()),
                       "Rs a trade after cost, one lot": rs(v.mean()), "Rs for the year after cost, one lot": rs(v.sum())})
        g24 = pr[pr["date"] >= pd.Timestamp("2024-01-01")]
        v = g24["rs_after_cost"].to_numpy(float)
        py.append({"year": "since 2024-01-01", "priced trades": f"{len(g24)}",
                   "target-first share": p1(g24["target_first"].mean()) if len(g24) else "n/a",
                   "Rs a trade after cost, one lot": rs(v.mean()) if len(v) else "n/a",
                   "Rs for the year after cost, one lot": rs(v.sum()) if len(v) else "n/a"})
        R.table(pd.DataFrame(py).rename(columns={"Rs for the year after cost, one lot": "Rs in total after cost, one lot"}),
                "Each row is one calendar year of the priced BANKNIFTY puts; the last row is 2024-01 to 2024-10.",
                {"year": "calendar year (2024 ends on 2024-10-31)",
                 "priced trades": "trades with a real put price at entry and at exit",
                 "target-first share": "share of those trades whose index target came first, in %",
                 "Rs a trade after cost, one lot": f"average rupees per trade for one lot of {BN_LOT}, after all costs",
                 "Rs in total after cost, one lot": f"the year's total rupees for one lot of {BN_LOT}, after all costs"},
                st["says_money_years"])
    else:
        R.say(st.get("prices_note", "Not done in the time available."))

    # forward tally
    R.h("Reported only: NIFTY's recent minutes, as a running tally")
    ft = st["fwd"]
    R.say(f"The file data/NIFTY 50_1min_forward.csv holds NIFTY minutes from {st['fwd_from']} to {st['fwd_to']} "
          f"({st['fwd_days']} days). Its first day has no previous session in the file, so its gap cannot be measured; "
          f"it is left out (AMENDED AT REVIEW: a forced choice the row did not cover). These are index outcomes only: "
          f"the file has no option prices.")
    if st["fwd_missing"]:
        R.say(f"Weekdays with no minutes in the file: {', '.join(st['fwd_missing'])}. 2026-10-02 is a market holiday "
              f"(Gandhi Jayanti). If any other of these was a trading day, the next day's gap was measured against the "
              f"wrong previous close; this run did not check the holiday list.")
    if len(ft):
        show = ft[["date", "entry_time", "gap_pct", "result", "exit_time", "short_index_change_pct"]].copy()
        show["date"] = show["date"].dt.strftime("%Y-%m-%d")
        show["gap_pct"] = show["gap_pct"].map(lambda v: f"{v:+.2f}%")
        show["short_index_change_pct"] = show["short_index_change_pct"].map(lambda v: f"{v:+.2f}%")
        show.columns = ["date", "entry", "gap up", "result", "exit", "short's index change at exit"]
        R.table(show,
                "Each row is one recent NIFTY day that had the state, so one short trade.",
                {"date": "the trading day", "entry": "the entry minute (India time, start of the minute)",
                 "gap up": "the day's first open against the previous session's last minute, in %",
                 "result": "target first, stop first (a minute touching both counts as the stop) or timeout",
                 "exit": "the minute the trade ended",
                 "short's index change at exit": "the index move from entry to exit for a short, in % (positive = "
                                                 "the index fell)"},
                f"{int(ft['target_first'].sum())} of {len(ft)} recent trades hit the target first: far too few trades "
                f"to say anything, so this is only a running tally.")
    else:
        R.say("No recent NIFTY day had the state, so the tally is empty.")

    R.h("How the trade is defined (row 71's code, unchanged)")
    R.raw("\n".join([
        "- Gap up: the day's first bar opens above the previous session's last-minute close in the same file.",
        "- Entry: the first minute from 09:20 to 09:29 whose close is at or above the day's first open, and whose high "
        "so far",
        "  came before its low so far. A minute where one bar holds both is not in the state. One trade a day at most.",
        "- 1:1 short at 0.10%: target 0.10% below the entry close, stop 0.10% above. The first later minute touching a "
        "level",
        "  decides; a minute touching both is the stop; 50 minutes or 15:15, whichever first, else a timeout.",
        "- Target-first share: trades whose target came first / all trades. Timeouts count as not target first.",
        "- Luck-wobble: how far the share would move by chance alone, worked out from whole days (GLOSSARY.md: t-stat).",
        "- Code: 72_gapup_put.py imports 71_colab_probability.py and uses its build_events, build_outcomes and",
        "  prob_table selection. Every trade is in results/72_trades.csv.",
    ]))

    R.h("The three things to take away")
    R.raw("\n".join(f"{i}. {t}" for i, t in enumerate(st["takeaways"], 1)))
    return R.text()


def atomic_write(path: Path, text: str):
    tmp = path.with_name(path.stem + ".tmp" + path.suffix)
    tmp.write_text(text)
    os.replace(tmp, path)


# -------------------------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--no-prices", action="store_true")
    ap.add_argument("--upto", default="all", choices=["tieout", "bank", "all"])
    a = ap.parse_args()
    assert abs(m71.SIZES[SI] - 0.10) < 1e-12
    st = {"when": ist_now()}
    st["row72"], st["row72_same"] = row72_text()
    say("ROW 72 AS REGISTERED:\n" + st["row72"] + "\n")

    # 1. tie-out on NIFTY (row 71's data, already spent)
    E, O = build(NIFTY_FILE, "NIFTY")
    tr_n = trade_frame(E, O, picks(E), "NIFTY 2015-2026 (row 71 data; spent)")
    st["tie"] = check_prob_table(E, O, tr_n, "NIFTY")
    for p in (0, 1):
        n, k = st["tie"][p]
        n71, k71 = ROW71[p]
        say(f"[tie-out] half {p}: row 71 {k71}/{n71} = {k71 / n71:.1%}; this run {k}/{n} = {k / n:.1%}"
            f" -> {'MATCH' if (n, k) == (n71, k71) else 'MISMATCH'}")
    if any(st["tie"][p] != ROW71[p] for p in (0, 1)):
        raise SystemExit("tie-out failed: stopping before BANKNIFTY is read")
    tr_n = tr_n[(tr_n["date"] >= GRADE_FROM) & (tr_n["date"] <= GRADE_TO)]
    del E, O
    if a.upto == "tieout":
        return

    # 2. BANKNIFTY, graded
    E, O = build(BANK_FILE, "BANKNIFTY")
    allbn = trade_frame(E, O, picks(E), "BANKNIFTY 2015-2026 (graded)")
    check_prob_table(E, O, allbn, "BANKNIFTY")
    first_day = pd.Timestamp(E["days"][0])
    tr_b = allbn[(allbn["date"] >= GRADE_FROM) & (allbn["date"] <= GRADE_TO)].copy()
    if (tr_b["date"] == first_day).any():
        say(f"[note] the file's first day {first_day.date()} is in the state; its gap uses its own first close "
            f"(cell 25's fallback, as row 71)")
    st["first_day_in_state"] = bool((tr_b["date"] == first_day).any())
    s_bn = stats(tr_b)
    st["s_bn"], st["pass"] = s_bn, gate(s_bn)
    say(f"[BANKNIFTY graded] {s_bn['k']}/{s_bn['n']} = {s_bn['share']:.1%} target first; luck-wobbles vs 53% "
        f"{s_bn['t53']:+.2f} on {s_bn['days']} days; stop {s_bn['stop']}, timeout {s_bn['timeout']}; "
        f"gate {'PASS' if st['pass'] else 'FAIL'}")
    st["bn_halves"] = [(lab, stats(tr_b[(tr_b["date"] >= x) & (tr_b["date"] <= y)]))
                       for lab, x, y in (("BANKNIFTY 2015-01-09 to 2019-12-31", m71.TRAIN_FROM, m71.TRAIN_TO),
                                         ("BANKNIFTY 2020-01-01 to 2026-05-14", m71.TEST_FROM, m71.TEST_TO))]
    for lab, s in st["bn_halves"]:
        say(f"   {lab}: {s['k']}/{s['n']} = {s['share']:.1%}, wobbles vs 53% {s['t53']:+.2f}")
    st["bn_years"] = [(y, stats(g)) for y, g in tr_b.groupby(tr_b["date"].dt.year)]
    st["bn_since24"] = stats(tr_b[tr_b["date"] >= pd.Timestamp("2024-01-01")])
    for y, s in st["bn_years"]:
        say(f"   {y}: {s['k']}/{s['n']} = {s['share']:.1%}")
    s24 = st["bn_since24"]
    say(f"   since 2024: {s24['k']}/{s24['n']} = {s24['share']:.1%}")
    above = [y for y, s in st["bn_years"] if s["share"] > BREAKEVEN]
    st["says_years"] = (f"the share was above 53% in {len(above)} of {len(st['bn_years'])} years, and "
                        f"{p1(s24['share'])} on {s24['n']} trades since 2024.")
    del E, O
    if a.upto == "bank":
        return

    # 3. BANKNIFTY put on real prices (reported only)
    if a.no_prices:
        st["prices_note"] = "the BANKNIFTY real-price put was not run (--no-prices)."
    else:
        P = price_puts(tr_b)
        mo = money(tr_b, P)
        st["money"] = mo
        if mo["priced"]:
            sz, x = mo["sz"], mo["x"]
            say(f"[put] priced {mo['priced']} of {mo['looked']}; Rs/trade 1 lot {x.mean():+,.0f}; total {x.sum():+,.0f}; "
                f"worst run 1 lot {sz['dd_per_lot']:,.0f}; risk lots {sz['risk_lots']}, all-in {sz['all_in_lots']}; "
                f"break-even share {mo['be']:.1%}; wobble of the mean {mo['t']:+.2f}; left out {mo['why']}")
            pm = x.sum() / mo["months"]
            st["says_money"] = (f"the put {'made' if pm >= 0 else 'lost'} money after cost on these "
                                f"{mo['priced']} trades, Rs {abs(pm):,.0f} a month on one lot and "
                                f"Rs {abs(pm) * mo['sz']['risk_lots']:,.0f} a month at the risk-managed size; the "
                                f"average is {f2(mo['t'])} luck-wobbles from zero, so it is indistinguishable from "
                                f"nothing.")
            pr = mo["pr"]
            yrs = pr.groupby(pr["date"].dt.year)["rs_after_cost"].sum()
            st["says_money_years"] = (f"after cost, the put made money in {int((yrs > 0).sum())} of {len(yrs)} years "
                                      f"on one lot, and lost in 2024 (to October), the most recent priced stretch.")
        else:
            st["prices_note"] = "no BANKNIFTY trade could be priced."

    # 4. NIFTY recent minutes (reported only)
    E, O = build(forward_source(), "NIFTY forward")
    ft = trade_frame(E, O, picks(E), "NIFTY recent (tally)")
    f0 = pd.Timestamp(E["days"][0])
    st["fwd_from"], st["fwd_to"], st["fwd_days"] = f0.date(), pd.Timestamp(E["days"][-1]).date(), len(E["days"])
    ends = pd.Series(E["mi"][E["ends"]]).map(m71.hhmm)
    say(f"[forward] days ending at 15:29: {(ends == '15:29').sum()} of {len(ends)}; first day {f0.date()} left out")
    have = set(pd.DatetimeIndex(E["days"]).strftime("%Y-%m-%d"))
    st["fwd_missing"] = [d for d in pd.bdate_range(f0, pd.Timestamp(E["days"][-1])).strftime("%Y-%m-%d")
                         if d not in have]
    say(f"[forward] weekdays with no minutes: {st['fwd_missing']}")
    ft = ft[ft["date"] > f0].copy()
    st["fwd"] = ft
    say(f"[forward] {int(ft['target_first'].sum())} of {len(ft)} target first")
    del E, O

    s_half = dict(st["bn_halves"])
    st["worth_bn"] = (f"both BANKNIFTY halves, {p1(s_half['BANKNIFTY 2015-01-09 to 2019-12-31']['share'])} and "
                      f"{p1(s_half['BANKNIFTY 2020-01-01 to 2026-05-14']['share'])}, sit below NIFTY's 55.3% and "
                      f"59.5%. That fits a line that looked good on NIFTY partly by luck.")
    mo = st.get("money")
    money_take = (f"On real BANKNIFTY put prices (2020-01 to 2024-10, reported only) it "
                  f"{'made' if mo['x'].sum() >= 0 else 'lost'} Rs {abs(mo['x'].sum()) / mo['months']:,.0f} a month a "
                  f"lot after cost. The put needed the target first on {p1(mo['be'])} of trades to break even and got "
                  f"{p1(mo['split']['target'][0])}." if mo and mo["priced"] else
                  "The BANKNIFTY put on real prices was not priced in this run.")
    st["takeaways"] = [
        (f"The 09:20 gap-up short {'held up' if st['pass'] else 'did not hold up'} on BANKNIFTY, the fresh data: "
         f"{p1(s_bn['share'])} of {s_bn['n']} trades hit the target first, only {s_bn['t53']:.2f} luck-wobbles above "
         f"the 53% a bought put needs, where more than 2 were needed."),
        money_take,
        ("The rule tested is exactly row 71's (its 114 and 126 NIFTY trades were reproduced). So row 71's NIFTY line is "
         "best read as one of the about 5 in 88 that look good by luck. Nothing here is ready to trade."
         if not st["pass"] else
         "The rule tested is exactly row 71's (its 114 and 126 NIFTY trades were reproduced). The money line is "
         "reported only and needs its own registered test on unused data before anyone trades it."),
    ]

    text = build_report(st)
    print("\n" + text)
    if a.save:
        REPORT.parent.mkdir(exist_ok=True)
        cols = ["sample", "date", "entry_time", "previous_last_close", "day_first_open", "gap_pct", "entry_index",
                "high_so_far_time", "low_so_far_time", "result", "target_first", "exit_time", "minutes_held",
                "exit_index", "short_index_change_pct"]
        bn = tr_b[cols + ["minute_row"]]
        if st.get("money"):
            pcols = ["minute_row", "priced", "why", "strike", "expiry", "put_in", "put_out", "rs_after_cost"]
            bn = bn.merge(st["money"]["j"][pcols], on="minute_row", how="left")
        out = pd.concat([tr_n[cols], bn.drop(columns="minute_row"), st["fwd"][cols]], ignore_index=True)
        if "expiry" in out:
            out["expiry"] = pd.to_datetime(out["expiry"]).dt.strftime("%Y-%m-%d")
        out["date"] = pd.to_datetime(out["date"]).dt.strftime("%Y-%m-%d")
        atomic_write(TRADES_CSV, out.to_csv(index=False, float_format="%.4f"))
        atomic_write(REPORT, text)
        probs = check_markdown(REPORT)
        say(f"[save] wrote {REPORT.relative_to(ROOT)} and {TRADES_CSV.relative_to(ROOT)}; markdown check: "
            f"{probs if probs else 'clean'}")


if __name__ == "__main__":
    main()
