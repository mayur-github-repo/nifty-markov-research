"""
Step 25 - the stock personality screen, part 6: the FORWARD LEDGER. Freeze A's five frozen rules on every trading day
after the holdout (2026-05-15), one row per trade in results/stock_forward_ledger.csv, with the running tally written
into the forward section of results/23_stock_holdout.md. Nothing here chooses anything.

ROADMAP ROW 25, AS REGISTERED (held in 23_stock_holdout.py as ROW25 and printed in its report)
    the frozen rules on every day after 2026-05-15, refreshed by `git pull` of eod2_data, no NSE fetch; one row per
    trade to a ledger, the same as the weekly straddle's | eod2_data | forward only | as row 23 | as row 23, re-read as
    live trades accumulate

THE RULE (row 23's, imported from 23_stock_holdout.py with importlib, never restated)
    hash        23's hard_rule(): the SHA-256 of the frozen rules block must match the stored hash and roadmap row 22
                before any price is read; then 23's check_rules(): all five are the gap-fill fade as frozen.
    data        eod2_data on disk (GitHub, BennyThadikaran/eod2_data); --pull runs `git -C data/eod2_data pull
                --ff-only` first. No NSE request of any kind.
    calendar    NIFTY's trading days to 2026-05-19, then eod2's own market_tracker.csv, which lists the same days where
                the two overlap (23's session_list). Loaders start on 2026-04-01 so the 20-day gap window is full on the
                first forward day; no trade before 2026-05-16 is written.
    the trade   22_freeze_rules.rule_trades through 23's holdout_trades, the code that made the TRAIN and holdout
                numbers: after a gap bigger than half the spread of the previous 20 days' gaps, SHORT at the official
                open after a gap up, LONG after a gap down; a limit at yesterday's official close, counted filled when
                the day's range reaches it, exit there; otherwise out at the official close; no stop.
    survivorship  23's survivorship(): a name stops from the first date the per-date F&O list has rows without it.
    size        Rs 2 lakh a trade (the test capital over the five names, no leverage), in whole shares: floor(2 lakh / open).
    cost        costs.equity_round_trip(shares x open, delivery=False) at the discount broker, the frozen cash intraday cost.
    ledger      one row per trade: date_in, date_out, symbol, instrument, direction, entry, exit, exit_reason, shares,
                position_rs, cost_rs, profit_after_cost_rs, traded_after_freeze (date_in on or after 2026-10-01, the
                freeze day), written_on.

BEHAVIOUR
    Idempotent: a trade is keyed by (date_in, symbol); a key already in the ledger is never rewritten, so running
    twice changes nothing. If eod2 later revises a past price, the stored row is kept and the run prints the change.
    Without --save nothing is written. With --save new rows are appended and the section of results/23_stock_holdout.md
    between its two forward-ledger marker lines is rewritten (the rest of that report is untouched).

RUN once a week, any evening after eod2_data has been updated on GitHub (the rule is intraday, so a week of trades is
added at once and nothing is lost by waiting):
    .venv/bin/python 25_stock_forward.py --pull --save
"""
import argparse
import importlib.util
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import costs
from mclib import CAPITAL, of, worst_run_rs

ROOT = Path(__file__).resolve().parent
EOD2 = ROOT / "data" / "eod2_data"
LEDGER = ROOT / "results" / "stock_forward_ledger.csv"
REPORT = ROOT / "results" / "23_stock_holdout.md"
FWD_START = "2026-05-16"               # every trading day after the holdout's last day, 2026-05-15
FWD_WARMUP = "2026-04-01"              # gaps from here feed the trailing 20-day spread; no trade before FWD_START
FREEZE_DAY = pd.Timestamp("2026-10-01")
POSITION_RS = CAPITAL / 5              # Rs 2 lakh a trade
IST = timezone(timedelta(hours=5, minutes=30))
WRAP = 140
START_MARK, END_MARK = "<!-- forward-ledger:start -->", "<!-- forward-ledger:end -->"
COLUMNS = ["date_in", "date_out", "symbol", "instrument", "direction", "entry", "exit", "exit_reason", "shares",
           "position_rs", "cost_rs", "profit_after_cost_rs", "traded_after_freeze", "written_on"]


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


s23 = _load("s23_for_forward", "23_stock_holdout.py")


def pull():
    print(f"[pull] git -C {EOD2.relative_to(ROOT)} pull --ff-only (GitHub, not NSE)")
    subprocess.run(["git", "-C", str(EOD2), "pull", "--ff-only"], check=True)


def forward_trades():
    """The frozen rule on every forward day on disk. Returns (rows, data_end)."""
    m22 = s23.load_mod("s22_for_forward", "22_freeze_rules.py")
    frozen, h = s23.hard_rule(m22)                       # nothing is read before the hash is checked
    m20 = s23.load_mod("s20_for_forward", "20_stock_screen.py")
    five = s23.check_rules(frozen, m20)
    print(f"[hard rule] SHA-256 {h} verified; frozen at {frozen['frozen_at']}")
    sessions = s23.session_list()
    data_end = sessions[-1]
    cal = sessions[(sessions >= pd.Timestamp(FWD_WARMUP)) & (sessions <= data_end)]
    rules = {r["nse_symbol_on_2021_12_31"]: r for r in frozen["rules"]}
    meta = pd.DataFrame([{"symbol": s, "isin": rules[s]["isin"], "eod2_symbol": rules[s]["eod2_file"][:-4].upper(),
                          "eod2_file": rules[s]["eod2_file"]} for s in five])
    m20f = s23.load_mod("s20_forward_clip", "20_stock_screen.py")
    end = data_end.date().isoformat()
    Bf = s23.unclipped_panel(m20f, meta, FWD_WARMUP, end, cal)
    surv, cover = s23.survivorship(meta, cal, FWD_START, end)
    stops = {s: (surv.loc[s, "first_absent"] if pd.notna(surv.loc[s, "first_absent"]) else pd.Timestamp.max) for s in five}
    trades = s23.holdout_trades(m20f, m22, None, Bf, meta, stops, FWD_START, end, sessions, with_options=False)
    written_on = datetime.now(IST).date().isoformat()
    rows = []
    for s in five:
        px = pd.read_csv(EOD2 / "daily" / rules[s]["eod2_file"])
        px["Date"] = pd.to_datetime(px["Date"].astype(str).str[:10])
        px = px.set_index("Date")
        for d, t in trades[s].iterrows():
            i = cal.get_loc(d)
            prev = cal[i - 1]
            entry = float(px.loc[d, "Open"])
            short = t["gap"] > 0
            exit_px = float(px.loc[prev, "Close"]) if t["filled"] else float(px.loc[d, "Close"])
            shares = int(POSITION_RS // entry)
            cost = costs.equity_round_trip(shares * entry, delivery=False)
            pnl = shares * ((entry - exit_px) if short else (exit_px - entry)) - cost
            # the same trade through the frozen code path, as a check on the prices read here
            assert abs(pnl / (shares * entry) - t["net"]) < 2e-4, f"{s} {d.date()} differs from rule_trades"
            rows.append({"date_in": d.date().isoformat(), "date_out": d.date().isoformat(), "symbol": s,
                         "instrument": "cash equity intraday", "direction": "short" if short else "long",
                         "entry": round(entry, 2), "exit": round(exit_px, 2),
                         "exit_reason": "target: yesterday's close" if t["filled"] else "official close",
                         "shares": shares, "position_rs": round(shares * entry, 2), "cost_rs": round(cost, 2),
                         "profit_after_cost_rs": round(pnl, 2), "traded_after_freeze": "yes" if d >= FREEZE_DAY else "no",
                         "written_on": written_on})
    out = pd.DataFrame(rows, columns=COLUMNS).sort_values(["date_in", "symbol"]).reset_index(drop=True)
    return out, data_end, cover, surv


def merge(old: pd.DataFrame, new: pd.DataFrame):
    """Append only trades whose (date_in, symbol) is not yet in the ledger; never rewrite a stored row."""
    key_old = set(zip(old["date_in"], old["symbol"]))
    add = new[[k not in key_old for k in zip(new["date_in"], new["symbol"])]]
    both = old.merge(new, on=["date_in", "symbol"], suffixes=("", "_now"))
    changed = both[(both["profit_after_cost_rs"].astype(float) - both["profit_after_cost_rs_now"].astype(float)).abs() > 1]
    merged = pd.concat([old, add], ignore_index=True).sort_values(["date_in", "symbol"]).reset_index(drop=True)
    return merged, add, changed


def read_ledger() -> pd.DataFrame:
    if not LEDGER.exists():
        return pd.DataFrame(columns=COLUMNS)
    d = pd.read_csv(LEDGER, dtype={"date_in": str, "date_out": str, "written_on": str})
    assert list(d.columns) == COLUMNS, f"{LEDGER.name} has unexpected columns"
    return d


def frozen_order() -> list:
    return [r["nse_symbol_on_2021_12_31"] for r in json.loads(s23.FROZEN_JSON.read_text())["rules"]]


def tally(led: pd.DataFrame) -> pd.DataFrame:
    rows = []
    groups = [("all five together", led)] + [(s, led[led["symbol"] == s]) for s in frozen_order() if (led["symbol"] == s).any()]
    for lab, g in groups:
        x = g.sort_values("date_in")["profit_after_cost_rs"].astype(float).to_numpy()
        n = len(x)
        sd = x.std(ddof=1) if n > 1 else np.nan
        t = x.mean() / sd * np.sqrt(n) if n > 1 and sd > 0 else np.nan
        rows.append({"which trades": lab, "trades": n, "trades that made money after cost": of((x > 0).sum(), n) if n else "-",
                     "profit per trade after cost, Rs": f"{x.mean():+,.0f}" if n else "-",
                     "t-stat": f"{t:.2f}" if np.isfinite(t) else "-", "total, Rs": f"{x.sum():+,.0f}",
                     "worst losing run, Rs": f"-{worst_run_rs(x):,.0f}"})
    return pd.DataFrame(rows)


def render_section(led: pd.DataFrame, data_end) -> list:
    """The forward section of results/23_stock_holdout.md, between its marker lines."""
    doc = s23.load_mod("s22_doc", "22_freeze_rules.py").Doc()
    doc.raw(START_MARK)
    doc.h(f"Row 25: the forward ledger, every trading day after 2026-05-15 (eod2 data to {pd.Timestamp(data_end).date()})")
    n = len(led)
    first = led["date_in"].min() if n else "-"
    last = led["date_in"].max() if n else "-"
    live = int((led["traded_after_freeze"] == "yes").sum()) if n else 0
    doc.para("What this is. 25_stock_forward.py runs the five frozen rules on every trading day after the holdout, on "
             "eod2's copy from GitHub (no NSE fetch), and writes one row per trade to results/stock_forward_ledger.csv: "
             "the date in and out, the instrument, the direction, the entry and exit prices and the profit after cost in "
             "rupees. It checks the frozen hash before it reads a price, and a stored row is never changed.")
    doc.para(f"Size. Each trade is Rs 2 lakh of the stock in whole shares (the test capital over the five names, no leverage), "
             f"after the cash intraday cost from costs.py. {n} trades are in the ledger, from {first} to {last}; {live} of them "
             f"were traded on or after 2026-10-01, the freeze day. All of them are out of sample: the rules saw nothing after 2021.")
    fo_last = pd.read_csv(s23.FO_BY_DATE, usecols=["date"])["date"].max()
    doc.para(f"Survivorship. The per-date F&O list ends on {fo_last} and a git pull of eod2 does not extend it, so later days "
             f"carry its last known status forward, as the rule says, until that file is extended.")
    doc.para("One row is a group of forward trades at Rs 2 lakh a trade, after cost. The columns:")
    doc.raw("- which trades: all five rules together, or one stock.")
    doc.raw("- trades: how many forward trades.")
    doc.raw("- trades that made money after cost: count, out of the trades, with the share in brackets.")
    doc.raw("- profit per trade after cost, Rs: the average trade, in rupees.")
    doc.raw("- t-stat: the average divided by its luck-wobble; above 2 is hard to get by chance.")
    doc.raw("- total, Rs: all the forward trades added up, in rupees.")
    doc.raw("- worst losing run, Rs: the deepest fall of the running total from a high to a later low, trade by trade.")
    doc.raw()
    if n:
        doc.lines += tally(led).to_markdown(index=False, disable_numparse=True).splitlines() + [""]
        tl = tally(led).iloc[0]
        doc.para(f"What this table says: the {n} forward trades so far total Rs {tl['total, Rs']} at Rs 2 lakh a trade, "
                 f"Rs {tl['profit per trade after cost, Rs']} a trade at t {tl['t-stat']}; a few months of trades is a reading, "
                 f"not a grade.")
    else:
        doc.para("What this table says: no forward trade has been recorded yet.")
    doc.para("Worth noticing: from 3 August 2026 the official close of F&O stocks is set in a closing auction (orders 3:20 to "
             "3:30 PM), not by the 30-minute average, and the discount broker's page moves its automatic square-off of equity intraday "
             "positions to 3:00 PM, so a live trade could no longer be held to the close. The ledger keeps the frozen exit at "
             "the official close. Both facts are web-sourced; see the section on what the open and close mean.")
    doc.para("The command. Run it once a week, any evening after eod2_data has updated on GitHub: "
             ".venv/bin/python 25_stock_forward.py --pull --save . It pulls eod2 from GitHub, adds the new trades, leaves "
             "every stored row alone and rewrites only this section. Running it twice changes nothing.")
    doc.raw(END_MARK)
    return doc.lines


def update_report(lines: list) -> bool:
    if not REPORT.exists():
        print(f"[report] {REPORT.name} does not exist yet; run 23_stock_holdout.py --save first")
        return False
    text = REPORT.read_text().splitlines()
    if START_MARK not in text or END_MARK not in text:
        print(f"[report] the forward-ledger markers are missing from {REPORT.name}; not rewritten")
        return False
    a, b = text.index(START_MARK), text.index(END_MARK)
    body = [l for l in lines]
    if body and body[-1] == "":
        body = body[:-1]
    REPORT.write_text("\n".join(text[:a] + body + text[b + 1:]) + "\n")
    probs = s23.check_markdown(REPORT)
    print(f"[report] forward section rewritten; markdown check: {'ok' if not probs else '; '.join(probs)}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pull", action="store_true", help="git pull data/eod2_data from GitHub first")
    ap.add_argument("--save", action="store_true", help="append new trades to the ledger and refresh the report section")
    args = ap.parse_args()
    if args.pull:
        pull()
    new, data_end, cover, surv = forward_trades()
    old = read_ledger()
    merged, add, changed = merge(old, new)
    print(f"[forward] eod2 on disk to {data_end.date()}; {len(new)} trades computed since {FWD_START}; "
          f"{len(old)} already in the ledger; {len(add)} new")
    if len(changed):
        print(f"[forward] WARNING: eod2 now gives a different profit for {len(changed)} stored rows (kept as stored):")
        print(changed[["date_in", "symbol", "profit_after_cost_rs", "profit_after_cost_rs_now"]].to_string(index=False))
    stopped = surv[surv["first_absent"].notna()]
    print(f"[survivorship] forward window: {len(stopped)} of 5 names left the F&O list"
          + (f": {stopped['first_absent'].to_dict()}" if len(stopped) else ""))
    print(tally(merged).to_string(index=False) if len(merged) else "[forward] no trades")
    if args.save:
        LEDGER.parent.mkdir(exist_ok=True)
        merged[COLUMNS].to_csv(LEDGER, index=False)
        print(f"[saved] {LEDGER.relative_to(ROOT)} ({len(merged)} rows)")
        update_report(render_section(merged, data_end))
    else:
        print("[not saved] run with --save to write the ledger and refresh the report section")


if __name__ == "__main__":
    main()
