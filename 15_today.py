"""
Step 15: WHERE ARE WE RIGHT NOW.

Every earlier step measured history. This script answers the only question that has a date attached:
given what NIFTY actually did on the last few trading days, which historical case are we sitting in,
and what did that case do next?

It answers in the fixed two-step order the project always uses, and never further:

    at today's close, 15:30   the next unknown event is TOMORROW'S GAP        -> predict G(t+1)
    tomorrow at 09:15         the gap is now on the screen, the next unknown
                              event is TOMORROW'S SESSION                     -> predict S(t+1)

DEFINITIONS (identical to steps 9-11, not re-tuned here)
    G(t) = gap     = open(t)  vs close(t-1)    UP above +0.15%, DN at or below -0.15%, else FLAT
    S(t) = session = close(t) vs open(t)       UP above +0.25%, DN at or below -0.25%, else FLAT
    X(t) = G(t)/S(t), the day's label, 9 possible values.

WHERE THE NUMBERS COME FROM, AND WHY IT IS ALL ONE SOURCE
The Kaggle minute file stops at 2026-05-15, so it cannot say what the market did last week. Recent days
have to come from the Yahoo daily snapshot (data/NIFTY 50_yahoo_daily.csv). Yahoo and Kaggle disagree on
the GAP BAND for about 11.5% of days, because NSE's official close is a 30-minute average while Kaggle's
close is the last traded minute. A case is defined by its exact band labels, so reading today's state off
Yahoo and the historical frequencies off Kaggle would be comparing two different alphabets. Therefore
BOTH the current state and every probability below are computed from the Yahoo series only.

WHAT IS FROZEN, AND WHY
The probabilities are counted from Yahoo rows on or before the FREEZE DATE (default 2026-05-15, the last
day every earlier step saw, and the same training set as the forward test in step 11). The current state
is read from the newest complete row. Days after the freeze are never folded into the counts, so every
forecast this script prints is out-of-sample and the forward-test data stays untouched. Pass
--freeze-at none to count all history instead (that is a different, in-sample question).

LIVE-PRICE GUARD
Yahoo serves a running price for the current day while the market is open, and the official close is
only settled after 15:30 IST. If the newest row is today's and it is before 16:00 IST, that row is
dropped and the report says so, so a half-finished day is never labelled.

Run:
  .venv/bin/python 15_today.py                      print the lookup for the latest complete day
  .venv/bin/python 15_today.py --refresh             re-download the Yahoo snapshot first
  .venv/bin/python 15_today.py --save                also write results/15_today.md
  .venv/bin/python 15_today.py --date 2026-08-20     ask the same question as of an earlier day
  .venv/bin/python 15_today.py --freeze-at none      count odds from all history (in-sample; not the default)
"""
import argparse
import importlib.util
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

from mclib import Report, ROOT

GAP_FLAT, SESS_FLAT = 0.15, 0.25
BANDS = ["UP", "FLAT", "DN"]
IST = timezone(timedelta(hours=5, minutes=30))
SETTLED_HOUR = 16          # IST hour after which today's Yahoo row is treated as a final close

# reuse the loaders from step 10 read-only; it in turn loads the case machinery from step 9
_spec = importlib.util.spec_from_file_location("fwd", ROOT / "11_forward_test.py")
fwd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fwd)
band = fwd.cases.band
FREEZE = fwd.SPLIT         # 2026-05-15: last day steps 1-10 saw; also the forward test's split


# ------------------------------------------------------------------ data
def refresh():
    """Re-download the snapshot, and report any trailing day the market has started but not finished.

    refresh_snapshot() drops rows with a missing price, which is correct - a day without a close cannot be
    labelled - but it drops them silently. So we also look at the raw download and name what was dropped.
    Nothing is ever forward-filled or invented."""
    fwd.refresh_snapshot()
    import yfinance as yf
    raw = yf.download("^NSEI", start="2026-01-01", end="2030-01-01", interval="1d",
                      auto_adjust=False, progress=False)
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)
    raw = raw[["Open", "High", "Low", "Close"]].rename(columns=str.lower)
    incomplete = raw[raw.isna().any(axis=1)]
    pending = []
    for d, r in incomplete.iterrows():
        pending.append({"date": d.date(), "open": r["open"], "high": r["high"],
                        "low": r["low"], "close": r["close"]})
        print(f"[incomplete day in the live feed: {d.date()} has "
              f"{'no open' if pd.isna(r['open']) else f'open {r.open:.2f}'}, "
              f"{'NO CLOSE' if pd.isna(r['close']) else f'close {r.close:.2f}'} - not labelled, not used]")
    return pending


def prepare():
    """One row per trading day, with the two legs and their band labels."""
    y = fwd.load_yahoo()
    y["prev_close"] = y["close"].shift(1)
    y["G"] = band(y["gap_pct"], GAP_FLAT)
    y["S"] = band(y["sess_pct"], SESS_FLAT)
    y["X"] = [f"{g}/{s}" if isinstance(g, str) and isinstance(s, str) else np.nan
              for g, s in zip(y["G"], y["S"])]
    return y


def make_pairs(y):
    """Rows we can learn from: a day whose label is known AND which has a next day whose outcome is known.
    The as-of day itself is deliberately absent - its next day has not happened, so it is not evidence."""
    p = y.copy()
    p["Xtm1"] = p["X"].shift(1)
    p["Gn"] = p["G"].shift(-1)
    p["Sn"] = p["S"].shift(-1)
    return p[p["X"].notna() & p["Gn"].notna() & p["Sn"].notna()].copy()


def drop_unsettled_today(y):
    """If the newest row is today's date and it is before SETTLED_HOUR IST, drop it.
    Returns (trimmed frame, note or None). A row from a still-open market is a live quote, not a close."""
    now_ist = datetime.now(IST)
    last = y.index.max()
    if last.date() == now_ist.date() and now_ist.hour < SETTLED_HOUR:
        note = (f"The newest row is today's ({last.date()}) and the clock reads {now_ist:%H:%M} IST, before "
                f"{SETTLED_HOUR:02d}:00. Yahoo's price for an unfinished day is a live quote that changes "
                f"until the official close is published, so that row is dropped. Re-run after "
                f"{SETTLED_HOUR:02d}:00 IST to label today.")
        return y.loc[:last - pd.Timedelta(days=1)], note
    return y, None


# ------------------------------------------------------------------ formatting
def cell(k, n):
    if n == 0:
        return "-- (0/0)"
    return f"{k / n * 100:.1f}% ({k}/{n})"


def band_cells(sub, col):
    n = len(sub)
    out = {}
    for b in BANDS:
        out[b] = cell(int((sub[col] == b).sum()), n)
    return out, n


def md_table(rep, rows, cols):
    """Emit a markdown table of already-formatted strings.

    Report.table() hands the frame to tabulate, which re-parses anything that looks like a number and
    reformats it - which silently eats the '+' signs and thousands separators below. So this table is
    written out as text, exactly as composed."""
    line = "| " + " | ".join(cols) + " |"
    sep = "|" + "---|" * len(cols)
    body = ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]
    rep.text("\n".join([line, sep, *body]))


def trust(rep, entries):
    """entries: list of (label, n). One blunt line per forecast about how much data is under it."""
    lines = []
    for label, n in entries:
        if n == 0:
            lines.append(f"- {label}: **0 days. This condition has never occurred before. No forecast exists.**")
        elif n < 50:
            lines.append(f"- {label}: rests on **{n} days. Under 50 - this is not a probability, it is an "
                         f"anecdote. Do not lean on it.**")
        else:
            lines.append(f"- {label}: rests on {n} days.")
    rep.text("How much history each line above rests on:\n" + "\n".join(lines))


# ------------------------------------------------------------------ report
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="write results/15_today.md as well as printing")
    ap.add_argument("--refresh", action="store_true", help="re-download the Yahoo snapshot first")
    ap.add_argument("--date", default=None, help="ask the question as of this date instead of the latest")
    ap.add_argument("--freeze-at", default=FREEZE,
                    help=f"count the odds only from days on or before this date (default {FREEZE}); "
                         f"'none' counts all history")
    ap.add_argument("--start", default=None, help="count history only from this date on (same flag as the other steps)")
    a = ap.parse_args()
    freeze = None if str(a.freeze_at).lower() == "none" else pd.Timestamp(a.freeze_at)

    pending = refresh() if a.refresh else []
    run_at = datetime.now(IST)

    y = prepare()
    if a.start:
        y = y.loc[pd.Timestamp(a.start):]
    y, unsettled = drop_unsettled_today(y)
    if unsettled:
        print(f"[{unsettled}]")
    snapshot_last = y.index.max().date()

    asked_for = None
    if a.date:
        asked_for = pd.Timestamp(a.date)
        y = y.loc[:asked_for]
        if len(y) == 0:
            raise SystemExit(f"no trading days on or before {a.date} in the snapshot")
    if len(y) < 3:
        raise SystemExit(f"only {len(y)} trading day(s) up to that date; this report needs at least 3 "
                         f"(one to label as today, one as yesterday, one to supply the first previous close)")

    hist = y if freeze is None else y.loc[:freeze]
    if len(hist) < 3:
        raise SystemExit(f"only {len(hist)} trading day(s) on or before the freeze date {freeze.date()}; nothing to count")
    pairs = make_pairs(hist)
    now = y.iloc[-1]
    asof = y.index[-1]
    prev = y.iloc[-2]
    fwd_days = int((y.index > hist.index.max()).sum())

    rep = Report("15_today", f"Where we are right now - NIFTY state as of {asof.date()}", save=a.save)

    # ---------------------------------------------------------------- 0. provenance
    rep.h("0. Which data this is, and how fresh it is")
    rep.text(f"Source for everything below: the Yahoo daily snapshot `data/NIFTY 50_yahoo_daily.csv`, "
             f"{len(y):,} trading days from {y.index.min().date()} to {y.index.max().date()}"
             f"{' (trimmed by --date)' if a.date else ''}. "
             f"Last complete day in the saved snapshot: **{snapshot_last}**. "
             f"This report was produced at {run_at:%Y-%m-%d %H:%M} IST.")
    if unsettled:
        rep.text(unsettled)
    if freeze is None:
        rep.text(f"**Odds are counted from all {len(hist):,} days, including the most recent ones** (--freeze-at none). "
                 f"That makes this an in-sample lookup: the days being forecast are also inside the counts.")
    else:
        rep.text(f"**Odds are counted only from days on or before {hist.index.max().date()}** "
                 f"({len(hist):,} days, {len(pairs):,} usable day-pairs). That is the freeze date: the last day "
                 f"steps 1-10 saw, and the same training set as the forward test in step 11. The "
                 f"**{fwd_days} trading days after it are read for the current state only and never enter the "
                 f"counts**, so every forecast below is out-of-sample and the forward-test data is untouched.")
        rep.text("Because the counts are Yahoo-based and frozen at that date, they differ slightly from the "
                 "Kaggle-based tables in steps 9, 10 and 14. Compare rows within this report, not across reports.")
    if pending:
        for p in pending:
            missing = [k for k in ("open", "high", "low", "close") if pd.isna(p[k])]
            rep.text(f"The live feed also returned **{p['date']}**, but that row is missing its "
                     f"{' and '.join(missing)}, i.e. the day is not finished or not yet published. "
                     f"A day without a close cannot be given a SESSION label, so it is excluded. "
                     f"Nothing is filled in or guessed.")
    else:
        rep.text("No incomplete trailing day was reported by the feed on this run "
                 "(run with --refresh to check the live feed).")
    if a.date:
        rep.text(f"You asked as of {asked_for.date()}; the last trading day on or before that is {asof.date()}.")
    rep.text(f"So the most recent day that can be labelled is **{asof.date()}**. That is the 'today' of this "
             f"report. Everything about the following day is a forecast.")
    stale = y[(y["open"] == y["close"]) & (y["close"] == y["prev_close"])]
    rep.text(f"Sanity check on the source: {len(stale)} of {len(y):,} rows have open = close = previous close "
             f"(a stale or non-trading row Yahoo sometimes emits). "
             + ("Those land in FLAT/FLAT and slightly inflate the FLAT counts."
                if len(stale) else "None, so no stale rows are polluting the FLAT counts."))

    # ---------------------------------------------------------------- 1. what happened
    rep.h("1. What actually happened on the last 5 trading days")
    rep.text("One row is one trading day. What the columns mean:")
    rep.text("- **prev close / open / close** - yesterday's closing price, this morning's opening price, "
             "this evening's closing price.\n"
             "- **gap %** - open against the previous close. How far it jumped overnight, while you slept.\n"
             "- **session %** - close against that same morning's open. What it did during the day.\n"
             "- **day %** - close against the previous close. The two legs put together.\n"
             "- **GAP** - UP above +0.15%, DN at or below -0.15%, otherwise FLAT.\n"
             "- **SESSION** - UP above +0.25%, DN at or below -0.25%, otherwise FLAT.\n"
             "- **X** - the day's label, written GAP/SESSION.")
    last5 = y.tail(5)
    rows = []
    for d, r in last5.iterrows():
        rows.append({"date": str(d.date()),
                     "prev close": f"{r.prev_close:,.2f}", "open": f"{r.open:,.2f}", "close": f"{r.close:,.2f}",
                     "gap %": f"{r.gap_pct:+.3f}", "session %": f"{r.sess_pct:+.3f}", "day %": f"{r.day_pct:+.3f}",
                     "GAP": r.G, "SESSION": r.S, "X": r.X})
    md_table(rep, rows, ["date", "prev close", "open", "close", "gap %", "session %", "day %",
                         "GAP", "SESSION", "X"])
    near = last5[(last5["gap_pct"].abs() - GAP_FLAT).abs() < 0.02]
    for d, r in near.iterrows():
        gap_side = "UP" if r.gap_pct > 0 else "DN"
        other = "FLAT" if r.G != "FLAT" else gap_side
        side = "past" if abs(r.gap_pct) > GAP_FLAT else "short of"
        rep.text(f"Worth seeing before you trust the label: {d.date()} gapped {r.gap_pct:+.4f}%, which is "
                 f"{abs(abs(r.gap_pct) - GAP_FLAT):.4f} points {side} the {GAP_FLAT}% line. It is labelled "
                 f"**{r.G}**, but it is a coin's thickness from **{other}**. Every case below that uses that "
                 f"day inherits that knife edge.")

    # ---------------------------------------------------------------- 2. current state
    rep.h("2. The current state")
    rep.text(f"- **X(t) = {now.X}** - the most recent complete day, {asof.date()}: "
             f"gapped {now.gap_pct:+.3f}% ({now.G}) and then the session ran {now.sess_pct:+.3f}% ({now.S}).")
    rep.text(f"- **X(t-1) = {prev.X}** - the day before, {y.index[-2].date()}: "
             f"gapped {prev.gap_pct:+.3f}% ({prev.G}) and then the session ran {prev.sess_pct:+.3f}% ({prev.S}).")
    rep.text(f"So the two-day history the market is currently showing is: **{prev.X}, then {now.X}** "
             f"(oldest first). That is the case looked up below.")

    # ---------------------------------------------------------------- 3. next gap
    rep.h("3. Forecast for the NEXT DAY'S GAP")
    rep.text("This is the question you can ask at the close. The gap has not happened yet, so this is the only "
             "thing being predicted here - not the session, not the direction of the day.")
    rep.text("One row is one way of asking. Each cell reads 'share (times it happened / times the condition "
             "occurred)'; 'n days' is that denominator.")
    rep.text("- **base rate** - ignores today entirely, counts every day in history. This is the number a "
             "conditional forecast has to beat to be worth anything.\n"
             "- **X(t) = ...** - counts only the days that looked like today.\n"
             "- **X(t-1), X(t) = ...** - counts only the days where the two days before also matched.")

    sub1 = pairs[pairs["X"] == now.X]
    sub2 = pairs[(pairs["X"] == now.X) & (pairs["Xtm1"] == prev.X)]
    grows, ns = [], {}
    for label, sub in (("base rate: any day at all", pairs),
                       (f"X(t) = {now.X}", sub1),
                       (f"X(t-1), X(t) = {prev.X}, {now.X}", sub2)):
        c, n = band_cells(sub, "Gn")
        ns[label] = n
        grows.append({"conditioned on": label, "gap UP": c["UP"], "gap FLAT": c["FLAT"], "gap DN": c["DN"],
                      "n days": n})
    rep.table(pd.DataFrame(grows).set_index("conditioned on"))
    trust(rep, list(ns.items()))
    n1, n2 = len(sub1), len(sub2)

    def widest(sub):
        """Largest gap, in percentage points, between this condition's band shares and the base rate."""
        if len(sub) == 0:
            return 0.0
        return max(abs((sub["Gn"] == b).mean() - (pairs["Gn"] == b).mean()) * 100 for b in BANDS)

    d1, d2 = widest(sub1), widest(sub2)
    w1, w2 = 196 * np.sqrt(0.33 * 0.67 / max(n1, 1)), 196 * np.sqrt(0.33 * 0.67 / max(n2, 1))
    rep.text(f"\nWhich of the two to believe. The one-day condition rests on {n1} days, the two-day condition "
             f"on only {n2}. Narrowing the condition looks like it sharpens the answer, but it does so by "
             f"throwing history away, and the fewer days a row has the more it wanders on its own.")
    rep.text(f"- one-day row: moves the biggest band by **{d1:.1f} points** away from the base rate; its own "
             f"random wobble at {n1} days is about ±{w1:.0f} points. "
             + ("The move is inside the wobble, so treat it as nothing."
                if d1 <= w1 else "The move is larger than the wobble, which is at least interesting."))
    rep.text(f"- two-day row: moves the biggest band by **{d2:.1f} points**; its wobble at {n2} days is about "
             f"±{w2:.0f} points. "
             + ("The move is inside the wobble, so treat it as nothing."
                if d2 <= w2 else "The move is larger than the wobble, which is at least interesting."))
    rep.text(f"**More trustworthy: the one-day row, X(t) = {now.X}**, purely because {n1} days is "
             f"{n1 / max(n2, 1):.0f}x the evidence of {n2}. Read the two-day row as colour, not as a number.")

    # ---------------------------------------------------------------- 4. session, per gap
    rep.h("4. Then the SESSION, once you can see which gap actually appeared")
    rep.text("Tomorrow at 09:15 the gap is on your screen and stops being a forecast. Only then do you read the "
             "block below that matches it. Nothing here is usable before the gap is visible.")
    rep.text("All three blocks have the same shape. A row is how narrowly the history is filtered; a column is "
             "what the session then did.")
    rep.text("- rows, widening to narrowing: **base rate** (all days) -> **gap only** (every day that opened "
             "with that kind of gap) -> **today + gap** -> **yesterday + today + gap**.\n"
             "- **session UP / FLAT / DN** - where the close landed against that same morning's open.\n"
             "- **not UP** = FLAT or DN together, i.e. it did not run away from you on the upside.\n"
             "- **not DN** = UP or FLAT together, i.e. it did not fall away on the downside.\n"
             "- every cell reads 'share (count / denominator)'.")

    base_c, base_n = band_cells(pairs, "Sn")
    base_notup = int(pairs["Sn"].isin(["FLAT", "DN"]).sum())
    base_notdn = int(pairs["Sn"].isin(["UP", "FLAT"]).sum())

    for g in BANDS:
        rep.h(f"4{'abc'[BANDS.index(g)]}. If tomorrow's gap turns out to be {g}", level=3)
        blocks = [("base rate: any day, any gap", pairs)]
        gsub = pairs[pairs["Gn"] == g]
        blocks.append((f"gap {g} only", gsub))
        blocks.append((f"today X(t) = {now.X}, then gap {g}", gsub[gsub["X"] == now.X]))
        blocks.append((f"X(t-1), X(t) = {prev.X}, {now.X}, then gap {g}",
                       gsub[(gsub["X"] == now.X) & (gsub["Xtm1"] == prev.X)]))
        rep.text("Rows: how narrowly the history is filtered, widest first. Columns: what the session did. "
                 "Each cell is 'share (count / denominator)'.")
        rows, tns = [], []
        for label, sub in blocks:
            c, n = band_cells(sub, "Sn")
            notup = int(sub["Sn"].isin(["FLAT", "DN"]).sum())
            notdn = int(sub["Sn"].isin(["UP", "FLAT"]).sum())
            rows.append({"conditioned on": label, "session UP": c["UP"], "session FLAT": c["FLAT"],
                         "session DN": c["DN"], "not UP": cell(notup, n), "not DN": cell(notdn, n), "n days": n})
            tns.append((label, n))
        rep.table(pd.DataFrame(rows).set_index("conditioned on"))
        trust(rep, tns)
        rep.text(f"Read against the base rate in the first row: session UP {base_c['UP']}, "
                 f"FLAT {base_c['FLAT']}, DN {base_c['DN']}, not UP {cell(base_notup, base_n)}, "
                 f"not DN {cell(base_notdn, base_n)}. If a conditional row is close to those, the condition "
                 f"told you nothing.")

    # ---------------------------------------------------------------- 4d. provisional
    # only meaningful when the as-of day really is the end of the snapshot: a --date run is asking about a
    # day in the past, and the pending row is not the day after it.
    if pending and asof.date() == snapshot_last:
        p = pending[0]
        if not pd.isna(p["open"]) and p["date"] > asof.date():
            gp = (p["open"] / now.close - 1) * 100
            lab = "UP" if gp > GAP_FLAT else ("DN" if gp <= -GAP_FLAT else "FLAT")
            rep.h(f"4d. Provisional, and revisable: what {p['date']} has printed so far", level=3)
            rep.text(f"This is not part of the tables above and no probability here rests on it. But "
                     f"{p['date']} did print an opening price of {p['open']:,.2f}, against the "
                     f"{asof.date()} close of {now.close:,.2f}. That is a gap of **{gp:+.3f}%, which labels "
                     f"as {lab}**. A partial day's prices get revised, so treat it as a live reading rather "
                     f"than a fact. If it holds, the block above to read is the **gap {lab}** one.")

    # ---------------------------------------------------------------- 5/6. honesty
    rep.h("5. Closing honesty note - what these numbers are not")
    rep.text("Every number above is a historical frequency: out of the n days that looked like this, this many "
             "did that. It is not a prediction, and nothing above is fitted, weighted or optimised.")
    rep.text("Step 12 of this project ran the identical search over data with no memory in it at all - shuffled "
             "returns, then block-shuffled returns - to see what the search finds when there is provably nothing "
             "to find. On pure noise it routinely produced a best edge of about **13 points**, and the 95th "
             "percentile of its best edge was 17.4 points (i.i.d.) or 24.3 points (20-day blocks). The best edge "
             "this project has found on real NIFTY data is **13.1 points**, which sits right on top of what "
             "noise produces. So: the base rate is printed next to every conditional number above precisely so "
             "you can see for yourself whether the condition moved anything. In most rows it will not have.")
    rep.text("Three further limits worth keeping in view. First, the FLAT half-widths (0.15% for the gap, 0.25% "
             "for the session) are a choice, not a fact of the market - move them and some days change label. "
             "Second, the whole report reads off the Yahoo series, both for today's state and for the "
             "historical counts. That is deliberate: Yahoo and the Kaggle minute data disagree on the gap band "
             "for about 11.5% of days, so mixing them would look up today's Yahoo state in a Kaggle-labelled "
             "history and quietly answer a different question. The price of the consistency is that these "
             "counts differ slightly from the Kaggle-based tables in steps 9 and 10. Third, the counts stop at "
             "the freeze date, so a case that has occurred since then adds nothing to its row here. That is on "
             "purpose: the days after the freeze are the forward test, and evidence cannot be both the exam and "
             "the textbook.")

    rep.save()


if __name__ == "__main__":
    main()
