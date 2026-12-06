"""
Step 25c - stock screen stage 2B, forward: freeze C's five frozen rules on every trade entered after the holdout,
one row per trade to results/stock_forward_ledger_c.csv. The forward twin of 23b_stock_holdout.py.

THE RULE (fixed in this header)
    hash      22_freeze_rules.verify('results/22c_frozen_rules.json') runs first and the stored hash must be the
              registered 1988d790b41c5f75...; no price is read before that.
    trades    the frozen rule exactly as 23b_stock_holdout.py runs it (its rule_trades_c, loaded through importlib):
              signal = sign of today's residual gap ln(O_t / C_t-1) - beta x NIFTY's, beta frozen; enter at today's
              official close WITH the signal, exit at the next official open; no trade at exactly 0 or when a price is
              missing. A trade belongs here when it exits after 2026-05-15 (the holdout's last trade exits at the
              2026-05-15 open), so the first forward trade enters at the 2026-05-15 close. Only finished trades are
              written; a signal whose exit open is not on disk yet waits.
    prices    eod2 (data/eod2_data/daily) through 20_stock_screen's own loaders with the date clip moved past the
              end of whatever is on disk. This script NEVER runs `git pull` on data/eod2_data (the freeze-A agent owns
              that refresh) and downloads nothing; it reads what is on disk and prints how far that reaches.
    NIFTY     data/NIFTY 50_day.csv, the frozen source, wherever it has the day. After its last day,
              data/NIFTY 50_yahoo_daily.csv stands in, but only if on every day both files hold since 2022-01-01 they
              agree on open and close to within 0.05 index points; otherwise the ledger stops where the frozen file
              stops. Each row records which file priced its NIFTY values.
    calendar  NIFTY's days (the frozen file, then the stand-in) plus every day eod2 holds for one of the five, so a day
              missing from the stand-in leaves NIFTY's price missing (no trade) instead of merging two nights.
    survivorship  as 23b: data/options/fo_stock_symbols_by_date.csv, only dates present in it, the ISIN's symbol
              history; a name takes no new trade from the first present date (2021-12-31 on) it is absent, and does
              not come back. BALKRISIND, JKCEMENT and RAIN left the list during the holdout.
    profit    after costs.futures_round_trip on the trade's contract value (the frozen 2021-12-31 lot times the entry
              price), in rupees for one lot at the frozen 2021-12-31 contract value, the basis of
              results/23b_stock_holdout.md: profit after cost as a share of the position, times that value.
    ledger    columns date_in, date_out, symbol, direction, entry, exit, profit_after_cost_rs, nifty_source.
              Idempotent: a row already in the ledger is never rewritten (a recomputed row that differs is reported,
              not changed); new trades are appended; the file is kept sorted by date_in, then symbol.

Run (once a week, after the eod2 data on disk has been refreshed):
  .venv/bin/python 25c_stock_forward.py          (prints what it would add; writes nothing)
  .venv/bin/python 25c_stock_forward.py --save   (appends the new finished trades to the ledger)
"""
import sys

sys.dont_write_bytecode = True        # this step creates only its ledger, not even bytecode caches

import argparse                       # noqa: E402
import importlib.util                 # noqa: E402
from pathlib import Path              # noqa: E402

import numpy as np                    # noqa: E402
import pandas as pd                   # noqa: E402

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

FORWARD_AFTER = "2026-05-15"          # the holdout's last exit day
NIFTY_TOLERANCE = 0.05                # index points: the stand-in must equal the frozen file on the overlap
COLUMNS = ["date_in", "date_out", "symbol", "direction", "entry", "exit", "profit_after_cost_rs", "nifty_source"]
FAR = "2099-12-31"


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def read_nifty(path: Path) -> pd.DataFrame:
    n = pd.read_csv(path)
    n["date"] = pd.to_datetime(n["date"].astype(str).str[:10])
    return n.set_index("date")[["open", "close"]].astype(float).sort_index()


def nifty_series(m23):
    """The frozen NIFTY file, extended by the Yahoo snapshot after its last day only if the two agree on the overlap."""
    off = read_nifty(m23.guard(ROOT / "data" / "NIFTY 50_day.csv"))
    note = {"official_last": off.index.max()}
    try:
        y = read_nifty(m23.guard(m23.NIFTY_YAHOO))
    except Exception as e:                       # no stand-in on disk
        note.update(standin="none", standin_reason=f"not readable ({type(e).__name__})")
        return off.assign(source="NIFTY 50_day.csv"), note
    common = off.loc["2022-01-01":].index.intersection(y.index)
    worst = float(max((off.loc[common, c] - y.loc[common, c]).abs().max() for c in ("open", "close"))) if len(common) else np.inf
    note.update(standin_last=y.index.max(), overlap_days=len(common), overlap_worst_points=worst)
    if len(common) == 0 or worst > NIFTY_TOLERANCE:
        note.update(standin="not used", standin_reason=f"the overlap differs by up to {worst:.2f} points")
        return off.assign(source="NIFTY 50_day.csv"), note
    ext = y.loc[y.index > off.index.max()]
    note.update(standin="used after the frozen file ends", standin_days=len(ext))
    both = pd.concat([off.assign(source="NIFTY 50_day.csv"), ext.assign(source="NIFTY 50_yahoo_daily.csv")])
    return both.sort_index(), note


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    args = ap.parse_args()
    m23 = load("s23b", "23b_stock_holdout.py")         # the graded rule's own functions and constants
    m22 = load("s22", "22_freeze_rules.py")
    docC = m22.verify(m23.guard(m23.C_JSON))
    if docC["rules_sha256"] != m23.EXPECTED_SHA["C"] or m22.rules_sha256(docC["rules"]) != m23.EXPECTED_SHA["C"]:
        raise SystemExit("freeze C's hash is not the registered one; refusing")
    print(f"[hash] freeze C {docC['rules_sha256']} verified (frozen {docC['frozen_at']})")
    state = m23.eod2_state()
    print(f"[eod2] on disk: git HEAD {state['git_head']}, meta lastUpdate {state['last_update']} (read only; never pulled)")

    m20 = load("s20f", "20_stock_screen.py")
    m20.CUT, m20.TRAIN_START = FAR, m23.TRAIN_START     # whatever is on disk, from 2010 as the holdout loads it
    t20 = pd.read_csv(m23.guard(m23.TRAIN_CSV)).set_index("symbol")
    rules = {r["nse_symbol_on_2021_12_31"]: r for r in docC["rules"]}
    five = list(rules)
    lots = {p["symbol"]: p for p in docC["sizing_facts"]["per_name"]}

    nif, note = nifty_series(m23)
    nif = nif.loc[m23.TRAIN_START:]
    days = set(nif.index)
    reach = {}
    for s in five:
        raw = m20.read_clipped(m20.EOD2 / "daily" / rules[s]["eod2_file"], "Date")
        reach[s] = raw.index.max()
        days |= set(raw.loc[FORWARD_AFTER:].index)
    cal = pd.DatetimeIndex(sorted(days))
    nif = nif.reindex(cal)
    gn = np.log(nif["open"] / nif["close"].shift(1)).to_numpy()
    src = nif["source"].fillna("missing").to_numpy()
    print(f"[nifty] frozen file to {note['official_last'].date()}; stand-in: {note.get('standin')} "
          f"(overlap {note.get('overlap_days', 0)} days, worst gap {note.get('overlap_worst_points', float('nan')):.2f} "
          f"points; Yahoo to {note['standin_last'].date() if 'standin_last' in note else 'n/a'})")
    surv, by_date = m23.survivorship(five, t20, pd.Timestamp("2021-12-31"), cal.max())
    print(f"[survivorship] per-date F&O file to {by_date.index.max().date()}")

    rows, pending = [], []
    for s in five:
        r = rules[s]
        beta, lot = r["parameters"]["beta"], lots[s]["implied_lot_2021_12_31"]
        cv21 = float(lots[s]["contract_value_2021_12_31_rs"])
        st = m20.load_stock(r["eod2_file"], cal)
        a = st["arrays"]
        px, last_raw = m23.load_levels(m20, r["eod2_file"], cal)
        m23.check_levels(px, a, f"forward {s}")
        flags = [f for f in st["info"]["split_flags"] if f[0] > FORWARD_AFTER]
        if flags:
            print(f"[split check] {s}: {flags} (kept, as the frozen rule has no such filter)")
        lo = (pd.Timestamp(FORWARD_AFTER) + pd.Timedelta(days=1)).date().isoformat()
        tr = m23.rule_trades_c(cal, gn, a, px, beta, lot, lo, FAR, surv[s]["stop"])
        stop = surv[s]["stop"]
        print(f"[{s}] eod2 to {reach[s].date()}; " + (f"left F&O from {stop.date()}, no new trades" if pd.notna(stop)
                                                       else "still in the F&O list") + f"; {len(tr)} forward trades")
        pos = {d: i for i, d in enumerate(cal)}
        for x in tr.itertuples(index=False):
            i, j = pos[x.date_in], pos[x.date_out]
            used = {src[i - 1], src[i], src[j]}
            rows.append({"date_in": x.date_in.date().isoformat(), "date_out": x.date_out.date().isoformat(), "symbol": s,
                         "direction": "long" if x.dir > 0 else "short", "entry": round(float(x.entry), 2),
                         "exit": round(float(x.exit), 2), "profit_after_cost_rs": int(round(float(x.net) * cv21)),
                         "nifty_source": " + ".join(sorted(used))})
        # a signal on the stock's last day on disk waits for its exit open
        have_px = np.flatnonzero(np.isfinite(px["Close"].to_numpy()))
        if len(have_px):
            k = int(have_px[-1])
            last = cal[k]
            res = a["gap"][k] - beta * gn[k]
            if (pd.isna(stop) or last < stop) and np.isfinite(res) and res != 0:
                pending.append(f"{s} {'long' if res > 0 else 'short'} from the {last.date()} close")
    new = pd.DataFrame(rows, columns=COLUMNS)
    ledger = m23.LEDGER
    old = pd.read_csv(m23.guard(ledger), dtype={"date_in": str, "date_out": str}) if ledger.exists() else \
        pd.DataFrame(columns=COLUMNS)
    key = lambda df: list(zip(df["date_in"].astype(str), df["symbol"].astype(str)))   # noqa: E731
    have = set(key(old))
    add = new[[k not in have for k in key(new)]]
    diff = []
    if len(old):
        o = old.set_index(["date_in", "symbol"])
        for rr in new.itertuples(index=False):
            k = (rr.date_in, rr.symbol)
            if k in o.index and int(o.loc[k, "profit_after_cost_rs"]) != rr.profit_after_cost_rs:
                diff.append(f"{k}: ledger {int(o.loc[k, 'profit_after_cost_rs'])}, recomputed {rr.profit_after_cost_rs}")
    out = pd.concat([old, add], ignore_index=True) if len(old) else add.copy()
    out = out.sort_values(["date_in", "symbol"], kind="mergesort").reset_index(drop=True)
    print(f"[ledger] {len(old)} rows on disk, {len(add)} new finished trades" + (f"; {len(diff)} recomputed rows differ "
                                                                                 f"(kept as recorded): {diff[:3]}" if diff else ""))
    for x in add.itertuples(index=False):
        print(f"   {x.date_in} -> {x.date_out} {x.symbol:10s} {x.direction:5s} {x.entry:>10.2f} -> {x.exit:>10.2f} "
              f"Rs {x.profit_after_cost_rs:+,d}  ({x.nifty_source})")
    if pending:
        print("[pending] " + "; ".join(pending) + " (exit open not on disk yet)")
    if len(out):
        print(f"[ledger] reaches {out['date_out'].max()}; total so far Rs {int(out['profit_after_cost_rs'].sum()):+,d} "
              "(one lot each at the 2021-12-31 contract value)")
    if args.save:
        if len(add) or not ledger.exists():
            out[COLUMNS].to_csv(ledger, index=False)
            print(f"[ledger] wrote {ledger.relative_to(ROOT)}")
        else:
            print("[ledger] nothing new; file unchanged")
    else:
        print("[not saved] run with --save to append")


if __name__ == "__main__":
    main()
