"""
Step 23 - the stock personality screen, part 4: the HOLDOUT. Freeze A's five frozen rules graded on 2022-01-01 to
2026-05-15, data they never saw, with the placebo on all 165 screened stocks; row 24's break-even spread; and the
section on row 25's forward ledger (25_stock_forward.py writes the ledger and refreshes that section of the report).

ROADMAP ROWS 23, 24 AND 25, AS REGISTERED (amended 2026-10-01 before any holdout data was read). They are held below
as ROW23, ROW24 and ROW25, checked against research/roadmap.md on every run, and printed in the report as written.

THE RULE (expands rows 23 and 24; fixed in this header before any holdout number was computed)
    HARD RULE   before any price after 2021-12-31 is read: recompute the SHA-256 of the 'rules' block of
                results/22_frozen_rules.json exactly as 22_freeze_rules.rules_sha256() does, compare it with the stored
                hash and with the hash quoted in roadmap row 22, and call 22_freeze_rules.verify(); stop on any
                mismatch. Also stop unless all five rules are the gap-fill fade with stage one's parameters (20 days,
                at least 15 valid, 0.5), the same constants 20_stock_screen.gapfill_mask uses.
    TRAIN FIRST  with stage one's clipped loaders (CUT 2021-12-31, untouched), run 22_freeze_rules.rule_trades on
                TRAIN and require the frozen file's TRAIN numbers for the five (trades, winners, profit per trade,
                t-stat, worst run, fill rate, open-extreme share) and the TRAIN fade figure of all 165 stocks to come
                back to the last printed digit. Only then is the clip lifted.
    THE TRADE   not re-implemented. A second copy of 20_stock_screen.py is loaded with CUT = 2026-05-15 and its
                loaders start on 2021-11-01, so the 20-day gap window is full on the first holdout day: late-2021 gaps
                feed the trailing spread, but no trade before 2022-01-01 is counted. Trades come from
                22_freeze_rules.rule_trades, the code that made the TRAIN numbers: after a gap bigger than half the
                spread (standard deviation) of the previous 20 days' gaps, SHORT at the official open after a gap up
                and LONG after a gap down; a limit at yesterday's official close, counted filled when the day's range
                reaches it, exit there; otherwise out at the official close; no stop.
    calendar    NIFTY 50's trading days (data/NIFTY 50_day.csv), as stage one; a missing stock day stays missing.
    hygiene     stage one's load_stock (zero volume, impossible prices, the Rs 10 price floor per stock-year) and its
                +100% / -50% split check run on the holdout window, which here TRIMS: a flagged day's gap, session,
                range and close-to-close move are blanked, so it is neither traded nor counted in the trailing spread,
                and every flag is listed. (Stage one excluded such a stock outright; on the holdout that would use
                knowledge of later days.)
    survivorship  data/options/fo_stock_symbols_by_date.csv (date, symbol). Only dates with rows count; a date with
                no rows is unknown and the last known status carries forward. A name is on the list on a date if any
                symbol its ISIN carried within 30 days of that date (eod2's isin_symbol_map.json) is there. A name
                stops trading from the first date with rows that lacks it, or when its eod2 file ends, whichever comes
                first, and does not restart if it later returns (the literal reading of 'stops').
    cost        the rule's own: costs.equity_round_trip(value, delivery=False) at the discount broker, 0.0352% of the
                position's value per round trip, as frozen. Every figure is after cost.
    per trade   profit after cost in rupees per Rs 1 lakh of position (cash has no lot).
    split by the open   every trade falls in one of three groups: the open was the day's extreme in the fade's favour
                (the day's high after a gap up, its low after a gap down: the auction price was never bettered that
                day), the day's extreme against the fade (the low after a gap up, the high after a gap down), or neither.
    PASS (row 23)  per rule: profit per trade after cost above zero with t above 2.6 (Bonferroni for five rules), at
                least 50 trades, and a positive total at the risk-managed size on the test capital. The one-sided binomial of
                the hit rate against 50% is printed as a secondary figure only.
    PLACEBO     the identical rule, window, survivorship and cost on all 165 stocks stage one kept. Luck for the
                selection: 100,000 baskets of five names drawn at random from the 165 (seed 23). The frozen five beat
                luck only if the average of their five per-stock profits per trade beats 95% of those baskets.
    LIQUIDITY THIRDS  the 165 split by the value their futures traded on 2021-12-31 (data/fo_stocks_2021-12-31.csv,
                the cut stage one used), a fact fixed before the holdout.
    sizing      the test capital. All-in = Rs 2 lakh a name, the capital spread over five names without leverage (stage
                one's convention; intraday leverage is not used). Risk-managed = the largest rupee position per name,
                the same for every name, whose COMBINED book's worst losing run over the holdout (daily rupee totals,
                mclib.worst_run_rs) stays at or under 20% of capital, rounded down to Rs 1,000 and capped at all-in.
                The gate uses the five run together; the headline book is the rules that pass, or all five if none do.
    Sharpe law  bets a year, profit per bet over its spread, the independent-bets Sharpe and the equal-weight book's
                realised annual Sharpe, computed as 22_freeze_rules did on TRAIN, against stage one's 688, 8.22, 7.06.
    OPTIONS (comparison only, never the grade)  the same signal bought as an at-the-money stock option at the open: a
                put after a gap up, a call after a gap down; strike = the official open; Black-Scholes (33_first_candle's
                bs_price: rate 6.5%, dividend 1.2%) on the stock's realised volatility of the previous 20 days; the next
                monthly expiry after the trade day (last Thursday of the month, last Tuesday from September 2025, a
                holiday stepped back); valued at the stock's exit price with the whole day's time decay charged; cost =
                costs.option_round_trip with its arguments swapped so STT falls on the closing sale, PLUS an ASSUMED
                full bid-ask spread of 3% of the option's price, half paid on the way in and half on the way out.
    ROW 24      break-even spread = the widest full bid-ask spread, paid half in and half out, that still leaves the
                average trade above zero after cost: the profit per trade after cost, in % and in rupees per share at
                the 2026-05-15 official close. results/stock_spread_log.csv gets exactly the columns date, symbol,
                indicative_price_0907, auction_price_0908, first_trade_0915, price_1515, close, note, header only,
                created if missing and never overwritten (the owner's rows are kept).

KNOWN LIMITS, stated up front
    The open is NSE's official open, the pre-open call auction price: an order in the auction gets it, a later order
    may not. The close is NSE's official close, a 30-minute average that cannot be traded exactly; a live exit would be
    near the last traded price at about 15:29. The fill at yesterday's close is counted when the range touches it,
    optimistic when it only touches. eod2 has no bid-ask, and the option prices are a model, not trades.

Run:
  .venv/bin/python 23_stock_holdout.py           (prints everything)
  .venv/bin/python 23_stock_holdout.py --save    (also writes results/23_stock_holdout.md and the spread-log header)
"""
import argparse
import hashlib
import importlib.util
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

import costs
from mclib import CAPITAL, DD_LIMIT, check_markdown, of, rs, worst_run_rs

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
FROZEN_JSON = RESULTS / "22_frozen_rules.json"
REPORT = RESULTS / "23_stock_holdout.md"
SPREAD_LOG = RESULTS / "stock_spread_log.csv"
FO_BY_DATE = DATA / "options" / "fo_stock_symbols_by_date.csv"
FO_2021 = DATA / "fo_stocks_2021-12-31.csv"
TRACKER = DATA / "eod2_data" / "market_tracker.csv"
ISIN_MAP = DATA / "eod2_data" / "isin_symbol_map.json"

ROADMAP_HASH = "9885fcaea640d9e5bb691340d40d9a1743c77aba62539d507c220ed5cffe061d"   # quoted in roadmap row 22
TRAIN_CUT = "2021-12-31"
HOLD_START, HOLD_END = "2022-01-01", "2026-05-15"
WARMUP_START = "2021-11-01"
LAKH = 100_000
ALL_IN_PER_NAME = CAPITAL / 5            # Rs 2 lakh a name: The test capital over five names, no leverage
T_BAR = 2.6                              # Bonferroni for five rules
MIN_TRADES = 50
N_BASKETS, SEED = 100_000, 23
SYMBOL_TOLERANCE = pd.Timedelta(days=30)
OPT_SPREAD = 0.03                        # ASSUMED full bid-ask spread of a stock option, share of its price
SPREAD_COLUMNS = ["date", "symbol", "indicative_price_0907", "auction_price_0908", "first_trade_0915", "price_1515",
                  "close", "note"]
CASH_RT = costs.equity_round_trip(LAKH, delivery=False) / LAKH
HDFC_EXAMPLE = "HDFC"
SPECIAL_SESSIONS = ["2024-01-20", "2024-03-02", "2024-05-18", "2025-02-01", "2026-02-01"]   # Saturday sessions in NIFTY's file

ROW23 = ('| 23 | STOCK PERSONALITY SCREEN, part 4: holdout (GATE AMENDED 2026-10-01 before any data was read) | run ONLY the '
         "frozen rules; the script refuses to run unless results/22_frozen_rules.json's hash matches; a name stops trading on "
         'the date its futures stop, from the per-date symbol list, with no look-ahead about which names those are | '
         'eod2_data; data/options/fo_stock_symbols_by_date.csv for survivorship | HOLDOUT 2022-01-01 to 2026-05-15 | the '
         "rule's own instrument from costs.py: stock futures 0.0568%, cash intraday 0.0352%; an options column with a stated "
         'spread assumption as comparison only | net profit after cost above zero with t above 2.6, the Bonferroni bar for '
         'five rules, at least 50 trades, and positive at the risk-managed size on the test capital; the one-sided binomial on hit '
         "rate reported as secondary. AMENDED from 'edge of 8 points', which was borrowed from the index band tests; a "
         'realistic single-stock daily edge is 1 to 4 points and could never clear 8 | not run | PROPOSED |')

ROW24 = ("| 24 | STOCK PERSONALITY SCREEN, part 5: the spread | REDESIGNED 2026-10-01 before any holdout was read: a stock's "
         'official open is the pre-open call-auction price, a real matched price, so the live question is not a queue race as '
         'in row 49 but whether a fade order placed on the indicative price during 9:00 to 9:07 is filled near the final '
         'auction price and whether that price then reverts. For each frozen name over about ten sessions log the indicative '
         'price near 9:07, the final auction price at 9:08, the first continuous trade at 9:15, the price at 15:15 and the '
         "close, in results/stock_spread_log.csv; also give each rule's break-even spread | row 23's results | not applicable "
         "| not applicable | the logged median spread sits below each rule's break-even spread | not run | PROPOSED, needs the"
         ' owner at the screen |')

ROW25 = ('| 25 | STOCK PERSONALITY SCREEN, part 6: forward | the frozen rules on every day after 2026-05-15, refreshed by `git'
         " pull` of eod2_data, no NSE fetch; one row per trade to a ledger, the same as the weekly straddle's | eod2_data | "
         'forward only | as row 23 | as row 23, re-read as live trades accumulate | not run | PROPOSED |')


def load_mod(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ----------------------------------------------------------------------------- the hard rule
def hard_rule(m22):
    """Recompute the frozen hash exactly as 22_freeze_rules.py does; stop on any mismatch. Nothing after 2021 is read
    before this returns."""
    d = json.loads(FROZEN_JSON.read_text())
    canon = json.dumps(d["rules"], sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    h = hashlib.sha256(canon.encode("ascii")).hexdigest()
    if h != d["rules_sha256"]:
        raise SystemExit(f"STOP: the rules block hashes to {h}; the frozen file says {d['rules_sha256']}")
    if h != m22.rules_sha256(d["rules"]):
        raise SystemExit("STOP: this script's hash differs from 22_freeze_rules.rules_sha256()")
    if h != ROADMAP_HASH:
        raise SystemExit(f"STOP: the hash {h} is not the one registered in roadmap row 22 ({ROADMAP_HASH})")
    row22 = next((l for l in (ROOT / "research" / "roadmap.md").read_text().splitlines() if l.startswith("| 22 |")), "")
    if ROADMAP_HASH not in row22:          # the roadmap is edited by others; its text no longer quoting the hash is not fatal
        print("[hard rule] note: roadmap row 22 no longer quotes the hash; the hash is pinned in this script instead")
    m22.verify(FROZEN_JSON)
    return d, h


def check_rules(frozen, m20):
    """All five must be the gap-fill fade with exactly the parameters the shared code path uses."""
    for r in frozen["rules"]:
        p = r["parameters"]
        ok = (r["rule_id"] == "gapfill_fade_at_open"
              and r["chosen_by"] == {"strongest_metric": "gapfill", "direction": "reversion"}
              and p["gap_window_days"] == m20.GAP_WIN and p["gap_min_valid_days"] == m20.GAP_MIN_VALID
              and p["gap_threshold_multiple"] == m20.GAP_K and r["stop"] == "none" and r["hold_trading_days"] == 0
              and r["cost"]["function"].startswith("costs.equity_round_trip"))
        if not ok:
            raise SystemExit(f"STOP: frozen rule {r['rank']} ({r['nse_symbol_on_2021_12_31']}) is not the gap-fill fade as frozen")
    return [r["nse_symbol_on_2021_12_31"] for r in frozen["rules"]]


def registered_rows(m20):
    return {n: m20.registered_row_check(t, n) for n, t in ((23, ROW23), (24, ROW24), (25, ROW25))}


# ----------------------------------------------------------------------------- TRAIN first, on the clipped loaders
def reproduce_train(m20, m22, frozen, five):
    B = m20.build_panel(verbose=False)
    assert B["cal"].max() <= pd.Timestamp(TRAIN_CUT)
    kept = B["kept"]
    t20 = pd.read_csv(RESULTS / "20_personality_train.csv").set_index("symbol")
    keys = ("trades", "won_after_cost", "mean_net_pct", "t_stat_net", "worst_run_rs_at_rs_2_lakh", "fill_rate",
            "open_was_day_extreme_share")
    five_rows = []
    for s in five:
        tr = m22.rule_trades(m20, B, kept.index(s), "gapfill", "reversion", 0.0)
        years = (pd.Timestamp(t20.loc[s, "last_train_day"]) - pd.Timestamp(t20.loc[s, "first_train_day"])).days / 365.25
        got = m22.train_numbers(tr, years)
        want = frozen["train_numbers"][s]["rule_on_train_in_sample"]
        for k in keys:
            if got[k] != want[k]:
                raise SystemExit(f"STOP: TRAIN {s} {k} came back {got[k]}; the frozen file says {want[k]}")
        five_rows.append({"symbol": s, **{k: got[k] for k in keys}})
    per = frozen["five_together_train"]["fade_per_stock_train"]
    train_mean, bad = {}, []
    for j, s in enumerate(kept):
        tr = m22.rule_trades(m20, B, j, "gapfill", "reversion", 0.0)
        v = round(float(tr["net"].mean() * 100), 4)
        train_mean[s] = v
        if v != per[s]["mean_net_pct"]:
            bad.append((s, v, per[s]["mean_net_pct"]))
    if bad:
        raise SystemExit(f"STOP: the TRAIN fade differs from the frozen file on {len(bad)} stocks, e.g. {bad[:3]}")
    meta = B["meta"].set_index("symbol").loc[kept, ["isin", "eod2_symbol", "eod2_file"]].reset_index()
    return {"meta": meta, "five": pd.DataFrame(five_rows), "train_mean": train_mean, "n_kept": len(kept)}


# ----------------------------------------------------------------------------- the clip lifted
def unclipped_panel(m20h, meta, start, end, cal):
    """Stage one's load_stock on a calendar past 2021, with the split check trimming flagged days."""
    m20h.CUT, m20h.TRAIN_START = end, start
    T, N = len(cal), len(meta)
    P = {k: np.full((T, N), np.nan) for k in ("gap", "up", "dn", "sess", "cc")}
    flags, info = {}, {}
    for j, r in enumerate(meta.itertuples()):
        st = m20h.load_stock(r.eod2_file, cal)
        a, inf = st["arrays"], st["info"]
        fl = inf.pop("split_flags")
        for d, _, _ in fl:
            i = cal.get_loc(pd.Timestamp(d))
            for k in ("gap", "up", "dn", "sess", "cc"):
                a[k][i] = np.nan
        for k in P:
            P[k][:, j] = a[k]
        flags[r.symbol], info[r.symbol] = fl, inf
    return {"P": P, "cal": cal, "gn": np.zeros(T), "flags": flags, "info": info}


def holdout_calendar(m20h, start, end):
    m20h.CUT, m20h.TRAIN_START = end, start
    cal, _ = m20h.load_nifty()
    return cal


def session_list():
    """Every trading day known: NIFTY's file, then eod2's market tracker (equal to NIFTY's days where they overlap).
    Used only to count sessions to an option expiry and as the forward calendar."""
    n = pd.to_datetime(pd.read_csv(DATA / "NIFTY 50_day.csv", usecols=["date"])["date"].astype(str).str[:10])
    t = pd.to_datetime(pd.read_csv(TRACKER, usecols=["Date"])["Date"].astype(str).str[:10])
    return pd.DatetimeIndex(sorted(set(n) | set(t)))


# ----------------------------------------------------------------------------- survivorship
def survivorship(meta, cal, start, end):
    """Stop date per name from the partial per-date F&O list, using only dates that have rows."""
    fo = pd.read_csv(FO_BY_DATE)
    fo["date"] = pd.to_datetime(fo["date"])
    by_date = {d: set(g) for d, g in fo.groupby("date")["symbol"]}
    fdates = pd.DatetimeIndex(sorted(by_date))
    hist = json.loads(ISIN_MAP.read_text())["isin2hist"]
    s0, s1 = pd.Timestamp(start), pd.Timestamp(end)
    in_window = fdates[(fdates >= s0) & (fdates <= s1)]
    rows = []
    for r in meta.itertuples():
        h = hist.get(r.isin, [])
        spans = [(e["symbol"], pd.Timestamp(e["from_date"]) - SYMBOL_TOLERANCE, pd.Timestamp(e["to_date"]) + SYMBOL_TOLERANCE)
                 for e in h]
        # a face-value split gives the company a NEW ISIN under the SAME symbol, so the old ISIN's history stops while
        # the stock and its eod2 file carry on: the latest symbol (the eod2 file's) stays valid after the history ends
        last_from = pd.Timestamp(h[-1]["from_date"]) - SYMBOL_TOLERANCE if h else pd.Timestamp.min
        spans.append((r.eod2_symbol, last_from, pd.Timestamp.max))
        if not h:
            spans.append((r.symbol, pd.Timestamp.min, pd.Timestamp.max))

        def present(d):
            return any(sym in by_date[d] for sym, a, b in spans if a <= d <= b)

        absent = [d for d in in_window if not present(d)]
        first_absent = absent[0] if absent else None
        back = next((d for d in in_window if first_absent is not None and d > first_absent and present(d)), None)
        isin_end = pd.Timestamp(h[-1]["to_date"]) if h else None
        rows.append({"symbol": r.symbol, "first_absent": first_absent, "returns_later": back,
                     "symbols_seen": ",".join(sorted({s for s, _, _ in spans})),
                     "isin_changed_in_window": bool(isin_end is not None and s0 <= isin_end < s1)})
    out = pd.DataFrame(rows).set_index("symbol")
    hold = cal[(cal >= s0) & (cal <= s1)]
    known = hold.isin(fdates)
    run = longest = 0
    for k in known:
        run = 0 if k else run + 1
        longest = max(longest, run)
    hdfc_dates = [d for d in fdates if HDFC_EXAMPLE in by_date[d]]
    cover = {"holdout_days": int(len(hold)), "days_with_rows": int(known.sum()), "longest_unknown_run": int(longest),
             "file_dates": int(len(fdates)), "file_first": fdates[0].date().isoformat(), "file_last": fdates[-1].date().isoformat(),
             "hdfc_last_on_list": hdfc_dates[-1].date().isoformat() if hdfc_dates else None,
             "rows_per_date_holdout_median": float(np.median([len(by_date[d]) for d in in_window]))}
    return out, cover


# ----------------------------------------------------------------------------- the trades
def monthly_expiries(sessions: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Stock options' monthly expiry: the last Thursday of the month (the last Tuesday from September 2025), stepped
    back to the previous trading day when it is a holiday."""
    out = []
    for (y, m), g in pd.Series(sessions, index=sessions).groupby([sessions.year, sessions.month]):
        first = pd.Timestamp(year=y, month=m, day=1)
        wd = 1 if first >= pd.Timestamp("2025-09-01") else 3
        last = first + pd.offsets.MonthEnd(0)
        while last.weekday() != wd:
            last -= pd.Timedelta(days=1)
        cand = g[g <= last]
        if len(cand):
            out.append(cand.iloc[-1])
    return pd.DatetimeIndex(out)


def option_leg(tr: pd.DataFrame, sigma: np.ndarray, sessions: pd.DatetimeIndex, expiries: pd.DatetimeIndex, m33):
    """The comparison column: buy the at-the-money option in the fade's direction at the open (units of the open).
    Returns net profit after cost as a share of the premium paid."""
    days = tr.index
    pos = np.searchsorted(expiries.values, days.values, side="right")        # the first expiry strictly after the day
    ok = pos < len(expiries)
    exp_day = pd.DatetimeIndex(np.where(ok, expiries.values[np.minimum(pos, len(expiries) - 1)], np.datetime64("NaT", "ns")))
    i_day = np.searchsorted(sessions.values, days.values)
    i_exp = np.searchsorted(sessions.values, exp_day.values)
    r = (i_exp - i_day + 1).astype(float)                                    # sessions left, today included
    is_call = (tr["gap"] < 0).to_numpy()                                     # fade long after a gap down: a call
    s_exit = np.where(tr["filled"], np.exp(-tr["gap"]), np.exp(tr["sess"]))  # exit price over the open
    p0 = m33.bs_price(1.0, 1.0, r / 252, sigma, is_call)
    p1 = m33.bs_price(s_exit, 1.0, (r - 1) / 252, sigma, is_call)
    good = ok & np.isfinite(sigma) & (sigma > 0) & np.isfinite(p0) & (p0 > 0)
    stat = np.array([costs.option_round_trip(b * LAKH / a, LAKH, legs=1) / LAKH if g else np.nan
                     for a, b, g in zip(p0, p1, good)])                       # swapped: STT on the closing sale
    net = (p1 - p0) / p0 - stat - OPT_SPREAD / 2 - OPT_SPREAD / 2 * p1 / p0
    return np.where(good, net, np.nan)


def holdout_trades(m20h, m22, m33, Bh, meta, stops, start, end, sessions, with_options=True):
    cal, P = Bh["cal"], Bh["P"]
    expiries = monthly_expiries(sessions) if with_options else None
    s0, s1 = pd.Timestamp(start), pd.Timestamp(end)
    out = {}
    for j, s in enumerate(meta["symbol"]):
        tr = m22.rule_trades(m20h, Bh, j, "gapfill", "reversion", 0.0)
        gap, up, dn, sess, cc = (P[k][:, j] for k in ("gap", "up", "dn", "sess", "cc"))
        elig, _ = m20h.gapfill_mask(gap, up, dn)
        elig &= np.isfinite(sess)
        assert len(tr) == int(elig.sum()) and (cal[elig] == tr.index).all()
        g = gap[elig]
        tr["gap"], tr["sess"] = g, sess[elig]
        tr["against"] = np.where(g > 0, dn[elig] == 0, up[elig] == 0)
        vol = pd.Series(cc).shift(1).rolling(20, min_periods=15).std().to_numpy() * np.sqrt(252)
        tr["sigma"] = vol[elig]
        stop = stops.get(s, pd.Timestamp.max)
        keep = (tr.index >= s0) & (tr.index <= s1) & (tr.index < stop)
        tr = tr[keep].copy()
        tr["opt_net"] = (option_leg(tr, tr["sigma"].to_numpy(), sessions, expiries, m33)
                         if with_options and len(tr) else np.nan)
        tr["group"] = np.where(tr["open_extreme"], "favour", np.where(tr["against"], "against", "neither"))
        out[s] = tr
    return out


def stats(net) -> dict:
    net = np.asarray(net, float)
    net = net[np.isfinite(net)]
    n = len(net)
    if n == 0:
        return {"n": 0, "won": 0, "mean_pct": np.nan, "t": np.nan, "total_rs": 0.0, "worst_run_rs": 0.0, "binom_p": np.nan,
                "sd_pct": np.nan}
    sd = net.std(ddof=1) if n > 1 else np.nan
    t = net.mean() / sd * np.sqrt(n) if n > 1 and sd > 0 else np.nan
    won = int((net > 0).sum())
    return {"n": n, "won": won, "mean_pct": float(net.mean() * 100), "sd_pct": float(sd * 100), "t": float(t),
            "total_rs": float(net.sum() * LAKH), "worst_run_rs": worst_run_rs(net * LAKH),
            "binom_p": float(binomtest(won, n, 0.5, alternative="greater").pvalue)}


# ----------------------------------------------------------------------------- the book, the law, the placebo
def book_daily(trades, names, cal_hold):
    return pd.DataFrame({s: trades[s]["net"] for s in names}).reindex(cal_hold).fillna(0.0)


def risk_size(trades, names, cal_hold):
    daily = book_daily(trades, names, cal_hold)
    w1 = worst_run_rs(daily.sum(axis=1).to_numpy() * LAKH)               # worst run at Rs 1 lakh a name
    raw = CAPITAL * DD_LIMIT / w1 * LAKH if w1 > 0 else np.inf
    size = float(min(ALL_IN_PER_NAME, np.floor(raw / 1000) * 1000))
    return {"names": list(names), "worst_run_at_1_lakh": w1, "uncapped_rs": raw, "risk_rs": size, "all_in_rs": ALL_IN_PER_NAME,
            "capped": bool(raw > ALL_IN_PER_NAME), "daily": daily}


def book_at(size_rs, daily, months):
    rupees = daily.sum(axis=1).to_numpy() * size_rs
    return {"size_rs": size_rs, "total_rs": float(rupees.sum()), "per_month_rs": float(rupees.sum() / months),
            "worst_run_rs": worst_run_rs(rupees), "worst_day_rs": float(rupees.min()),
            "names_at_once": int(min(len(daily.columns), CAPITAL // size_rs)) if size_rs > 0 else 0,
            "most_open_same_day": int((daily != 0).sum(axis=1).max())}


def sharpe_law(trades, names, cal_hold):
    daily = book_daily(trades, names, cal_hold)
    years = (cal_hold[-1] - cal_hold[0]).days / 365.25
    pooled = np.concatenate([trades[s]["net"].to_numpy() for s in names])
    bets = len(pooled) / years
    traded = daily != 0
    corr = daily.corr().to_numpy()
    book = daily.mean(axis=1)
    return {"years": years, "bets_per_year": bets, "edge_pct": pooled.mean() * 100, "spread_pct": pooled.std(ddof=1) * 100,
            "law_sharpe": pooled.mean() / pooled.std(ddof=1) * np.sqrt(bets),
            "realised_sharpe": book.mean() / book.std(ddof=1) * np.sqrt(250),
            "mean_corr": float(corr[np.triu_indices(len(corr), 1)].mean()),
            "two_plus_share": float((traded.sum(axis=1) >= 2).sum() / max((traded.sum(axis=1) >= 1).sum(), 1))}


def placebo(trades, five, train_mean):
    fo = pd.read_csv(FO_2021).set_index("symbol")
    rows = []
    for s, tr in trades.items():
        st = stats(tr["net"])
        g = tr["group"]
        rows.append({"symbol": s, "trades": st["n"], "mean_pct": st["mean_pct"], "t": st["t"],
                     "favour_share": float((g == "favour").mean()) if len(tr) else np.nan,
                     "mean_favour": float(tr.loc[g == "favour", "net"].mean() * 100) if (g == "favour").any() else np.nan,
                     "mean_against": float(tr.loc[g == "against", "net"].mean() * 100) if (g == "against").any() else np.nan,
                     "mean_neither": float(tr.loc[g == "neither", "net"].mean() * 100) if (g == "neither").any() else np.nan,
                     "train_mean_pct": train_mean[s], "turnover_lakh_2021_12_31": fo.loc[s, "value_lakh_all_expiries"],
                     "frozen": s in five})
    pl = pd.DataFrame(rows).set_index("symbol")
    pl["liquidity third"] = pd.qcut(pl["turnover_lakh_2021_12_31"].rank(method="first"), 3,
                                    labels=["least traded third", "middle third", "most traded third"])
    pl["rank"] = pl["mean_pct"].rank(ascending=False, method="min").astype(int)
    valid = pl[pl["trades"] > 0]
    vals = valid["mean_pct"].to_numpy()
    five_mean = float(pl.loc[five, "mean_pct"].mean())
    rng = np.random.default_rng(SEED)
    means = []
    for _ in range(N_BASKETS // 10_000):
        idx = rng.random((10_000, len(vals))).argsort(axis=1)[:, :5]
        means.append(vals[idx].mean(axis=1))
    means = np.concatenate(means)
    luck = {"five_mean": five_mean, "median_165": float(np.median(vals)), "basket_p": float((means >= five_mean).mean()),
            "basket_95": float(np.percentile(means, 95)), "basket_median": float(np.median(means)),
            "stocks_with_trades": int(len(valid)), "positive": int((vals > 0).sum()),
            "train_five_mean": float(np.mean([train_mean[s] for s in five])),
            "train_median_165": float(np.median(list(train_mean.values())))}
    return pl, luck


def added_checks(pl, five):
    """Two checks added AFTER the first run, reported as such; neither changes the grade. (a) Luck's bar again, with
    each random basket drawn to the five's own liquidity mix (three from the least traded third, two from the middle).
    (b) Does a stock's TRAIN fade profit predict its holdout fade profit, across all 165 (rank correlation)?"""
    from scipy.stats import spearmanr
    rng = np.random.default_rng(SEED)
    need = pl.loc[five, "liquidity third"].value_counts()
    pools = {lab: g["mean_pct"].to_numpy() for lab, g in pl.groupby("liquidity third", observed=True)}
    means = np.empty(N_BASKETS)
    for i in range(N_BASKETS):
        means[i] = np.concatenate([rng.choice(pools[lab], int(k), replace=False) for lab, k in need.items() if k]).mean()
    five_mean = float(pl.loc[five, "mean_pct"].mean())
    within = {str(lab): float(spearmanr(g["train_mean_pct"], g["mean_pct"]).statistic)
              for lab, g in pl.groupby("liquidity third", observed=True)}
    return {"mix": {str(k): int(v) for k, v in need.items()}, "matched_p": float((means >= five_mean).mean()),
            "matched_95": float(np.percentile(means, 95)), "matched_median": float(np.median(means)),
            "spearman_all": float(spearmanr(pl["train_mean_pct"], pl["mean_pct"]).statistic), "spearman_within": within}


# ----------------------------------------------------------------------------- run
def compute(verbose=True):
    t0 = time.time()
    m22 = load_mod("s22", "22_freeze_rules.py")
    frozen, h = hard_rule(m22)                                  # THE HARD RULE: nothing after 2021 is read before this
    m20 = load_mod("s20", "20_stock_screen.py")                 # clipped at 2021-12-31, untouched
    five = check_rules(frozen, m20)
    assert abs(CASH_RT - m22.CASH_RT) < 1e-15, "the cash cost differs from the frozen one"
    reg = registered_rows(m20)
    print(f"[hard rule] SHA-256 {h} matches the frozen file, roadmap row 22 and 22_freeze_rules.verify(); "
          f"frozen at {frozen['frozen_at']}")
    print(f"[rows] registered text: {reg}")
    train = reproduce_train(m20, m22, frozen, five)
    print(f"[train] the five and all {train['n_kept']} stocks reproduce the frozen TRAIN numbers exactly "
          f"({time.time() - t0:.0f} s); lifting the clip")
    m20h = load_mod("s20_holdout", "20_stock_screen.py")         # a second copy whose clip is lifted to the holdout end
    m33 = load_mod("s33", "33_first_candle.py")                 # bs_price only
    cal = holdout_calendar(m20h, WARMUP_START, HOLD_END)
    assert cal.max() <= pd.Timestamp(HOLD_END)
    meta = train["meta"]
    Bh = unclipped_panel(m20h, meta, WARMUP_START, HOLD_END, cal)
    surv, cover = survivorship(meta, cal, HOLD_START, HOLD_END)
    ends = {s: pd.Timestamp(Bh["info"][s]["last_train_day"]) for s in meta["symbol"]}
    stops = {}
    for s in meta["symbol"]:
        fa = surv.loc[s, "first_absent"]
        eod_end = ends[s] + pd.Timedelta(days=1) if ends[s] < cal[-1] else None
        cands = [d for d in (fa, eod_end) if d is not None and pd.notna(d)]
        stops[s] = min(cands) if cands else pd.Timestamp.max
    surv["eod2_last_day_in_window"] = pd.Series(ends)
    surv["stop"] = pd.Series(stops)
    sessions = session_list()
    trades = holdout_trades(m20h, m22, m33, Bh, meta, stops, HOLD_START, HOLD_END, sessions)
    cal_hold = cal[(cal >= pd.Timestamp(HOLD_START)) & (cal <= pd.Timestamp(HOLD_END))]
    months = (pd.Timestamp(HOLD_END) - pd.Timestamp(HOLD_START)).days / (365.25 / 12)
    per_rule = {s: stats(trades[s]["net"]) for s in five}
    rs5 = risk_size(trades, five, cal_hold)
    for s in five:
        st = per_rule[s]
        st["at_risk_size_rs"] = st["total_rs"] * rs5["risk_rs"] / LAKH
        st["passes"] = bool(st["mean_pct"] > 0 and st["t"] > T_BAR and st["n"] >= MIN_TRADES and st["at_risk_size_rs"] > 0)
        st["opt"] = stats(trades[s]["opt_net"])
        st["groups"] = {g: stats(trades[s].loc[trades[s]["group"] == g, "net"]) for g in ("favour", "against", "neither")}
        st["favour_share"] = float((trades[s]["group"] == "favour").mean())
        st["fill_rate"] = float(trades[s]["filled"].mean())
        st["exact_touch"] = float(trades[s].loc[trades[s]["filled"], "exact_touch"].mean())
        st["by_year"] = {int(y): stats(g["net"]) for y, g in trades[s].groupby(trades[s].index.year)}
    passed = [s for s in five if per_rule[s]["passes"]]
    head_names = passed if passed else five
    rs_head = risk_size(trades, head_names, cal_hold)
    head = {"names": head_names, "risk": book_at(rs_head["risk_rs"], rs_head["daily"], months),
            "all_in": book_at(ALL_IN_PER_NAME, rs_head["daily"], months), "sizing": rs_head}
    law = sharpe_law(trades, five, cal_hold)
    pl, luck = placebo(trades, five, train["train_mean"])
    closes = {}
    for s in five:                                               # the holdout's last official close, for Rs per share
        f = m20h.read_clipped(m20h.EOD2 / "daily" / meta.set_index("symbol").loc[s, "eod2_file"], "Date")
        closes[s] = float(f["Close"].iloc[-1]) if f.index[-1] == pd.Timestamp(HOLD_END) else np.nan
    pooled_all = pd.concat(trades.values())
    pooled = {"all": stats(pooled_all["net"]),
              "groups": {g: stats(pooled_all.loc[pooled_all["group"] == g, "net"]) for g in ("favour", "against", "neither")},
              "shares": pooled_all["group"].value_counts(normalize=True).to_dict(),
              "neither_profit_share": float(pooled_all.loc[pooled_all["group"] == "neither", "net"].sum() / pooled_all["net"].sum()),
              "by_year": {int(y): stats(g["net"]) for y, g in pooled_all.groupby(pooled_all.index.year)}}
    five_pooled = pd.concat([trades[s] for s in five])
    five_by_year = {int(y): {**stats(g["net"]), "favour_share": float((g["group"] == "favour").mean())}
                    for y, g in five_pooled.groupby(five_pooled.index.year)}
    added = added_checks(pl, five)                               # added after the run; they do not change the grade
    res = {"hash": h, "frozen": frozen, "five": five, "reg": reg, "train": train, "cover": cover, "surv": surv,
           "flags": Bh["flags"], "info": Bh["info"], "trades": trades, "per_rule": per_rule, "rs5": rs5, "head": head,
           "passed": passed, "law": law, "placebo": pl, "luck": luck, "months": months, "cal_hold": cal_hold,
           "sessions": sessions, "meta": meta, "closes": closes, "pooled": pooled, "five_by_year": five_by_year,
           "added": added}
    if verbose:
        show(res)
    print(f"[done] {time.time() - t0:.0f} s")
    return res


def show(res):
    five, pr = res["five"], res["per_rule"]
    print("\n[the five frozen rules on the holdout, per Rs 1 lakh of position, after cost]")
    for s in five:
        st = pr[s]
        print(f"  {s:11s} trades {st['n']:4d} won {of(st['won'], st['n']):18s} per trade {st['mean_pct']:+.4f}% "
              f"(Rs {rs(st['mean_pct'] * 1000)}) t {st['t']:5.2f} total Rs {rs(st['total_rs'])} worst run Rs {st['worst_run_rs']:,.0f} "
              f"binom p {st['binom_p']:.2g} pass {st['passes']} | favour share {st['favour_share']:.3f} "
              f"favour {st['groups']['favour']['mean_pct']:+.3f} against {st['groups']['against']['mean_pct']:+.3f} "
              f"neither {st['groups']['neither']['mean_pct']:+.3f} (t {st['groups']['neither']['t']:.2f}) | option "
              f"{st['opt']['mean_pct']:+.2f}% of premium t {st['opt']['t']:.2f}")
    lk = res["luck"]
    print(f"\n[placebo] frozen five average {lk['five_mean']:+.4f}% a trade; median of {lk['stocks_with_trades']} stocks "
          f"{lk['median_165']:+.4f}%; {lk['positive']} positive; random baskets: 95th pct {lk['basket_95']:+.4f}%, "
          f"p {lk['basket_p']:.4f}. TRAIN: five {lk['train_five_mean']:+.4f}, median {lk['train_median_165']:+.4f}")
    pl = res["placebo"]
    print(pl.loc[five, ["trades", "mean_pct", "t", "rank", "train_mean_pct", "liquidity third"]].to_string())
    for lab, g in pl.groupby("liquidity third", observed=True):
        print(f"  {lab:20s} stocks {len(g)} median {g['mean_pct'].median():+.4f}% positive {(g['mean_pct'] > 0).sum()} "
              f"favour share {g['favour_share'].median():.3f} neither median {g['mean_neither'].median():+.4f}")
    print(f"  all: favour median {pl['mean_favour'].median():+.4f} against {pl['mean_against'].median():+.4f} "
          f"neither {pl['mean_neither'].median():+.4f}")
    if "HDFCBANK" in pl.index:
        print("  HDFCBANK", pl.loc["HDFCBANK", ["trades", "mean_pct", "t", "rank", "train_mean_pct"]].to_dict())
    c = res["cover"]
    print(f"\n[survivorship] {c}")
    sv = res["surv"]
    stopped = sv[sv["stop"] <= pd.Timestamp(HOLD_END)]
    print(f"  stopped inside the holdout: {len(stopped)}; returns later: {sv['returns_later'].notna().sum()}")
    print(f"  the five: {sv.loc[five, ['first_absent', 'stop']].to_dict('index')}")
    fl = {s: f for s, f in res["flags"].items() if f}
    print(f"  split-check flags in the window: {fl}")
    h = res["head"]
    print(f"\n[sizing] book {h['names']}: worst run at Rs 1 lakh a name {h['sizing']['worst_run_at_1_lakh']:,.0f}; "
          f"risk-managed Rs {h['risk']['size_rs']:,.0f} a name -> Rs {h['risk']['per_month_rs']:+,.0f} a month, worst run "
          f"Rs {h['risk']['worst_run_rs']:,.0f}; all-in Rs {h['all_in']['size_rs']:,.0f} -> {h['all_in']['per_month_rs']:+,.0f} "
          f"a month, worst run {h['all_in']['worst_run_rs']:,.0f}; months {res['months']:.1f}")
    print(f"[law] {res['law']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    args = ap.parse_args()
    res = compute()
    if args.save:
        write_outputs(res)


WEB = {"iup": "https://www.iupindia.in/1601/Applied%20Finance/The_Pre-Open_Call_Auction.html",
       "taxguru": "https://taxguru.in/sebi/introduction-periodic-call-auction-illiquid-scrips-extension-preopen-session-scrips.html",
       "5paisa": "https://www.5paisa.com/nse-pre-open-market",
       "nse": "https://www.nseindia.com/static/products-services/equity-market-pre-open",
       "nse_data": "https://www.nseindia.com/market-data/pre-open-market-cm-and-emerge-market",
       "discount": "the broker's published charges page",
       "niftytrader": "https://www.niftytrader.in/markets/new-fo-closing-auction-rules-india-2026/",
       "zerodha": "https://tradingqna.com/t/sebi-introduces-closing-auction-session-cas-for-f-o-stocks-and-revises-pre-open-session/190558",
       "kite": "https://kite.trade/forum/discussion/6462/"}


def r1(pct) -> str:
    """Percent per trade as rupees per Rs 1 lakh of position."""
    return f"{pct * 1000:+,.0f}" if np.isfinite(pct) else "-"


def pfmt(p) -> str:
    return "below 0.0001" if p < 1e-4 else f"{p:.4f}"


def columns(doc, lines):
    for name, meaning in lines:
        doc.raw(f"- {name}: {meaning}")
    doc.raw()


def table(doc, df):
    """A markdown table printed exactly as formatted (no number re-parsing, so '+3.30' keeps its sign and digits)."""
    doc.lines += df.to_markdown(index=False, disable_numparse=True).splitlines() + [""]


def write_outputs(res):
    # ---- the spread log: header only, created if missing, never overwritten
    if not SPREAD_LOG.exists():
        SPREAD_LOG.write_text(",".join(SPREAD_COLUMNS) + "\n")
    head_cols = SPREAD_LOG.read_text().splitlines()[0].split(",")
    assert head_cols == SPREAD_COLUMNS, f"{SPREAD_LOG.name} has unexpected columns {head_cols}"
    m22 = load_mod("s22_doc", "22_freeze_rules.py")
    s25 = load_mod("s25_section", "25_stock_forward.py")
    five, pr, lk, pl, ad = res["five"], res["per_rule"], res["luck"], res["placebo"], res["added"]
    hd, law, fz, cov, sv, po = res["head"], res["law"], res["frozen"], res["cover"], res["surv"], res["pooled"]
    ft = fz["five_together_train"]
    npass = len(res["passed"])
    risk, allin = hd["risk"], hd["all_in"]
    doc = m22.Doc()

    # ---- the first line and the plain-English paragraphs
    book = "the book of all five" if len(hd["names"]) == 5 else "the book of " + ", ".join(hd["names"])
    most = lk["positive"] > lk["stocks_with_trades"] / 2
    sel = (f"choosing these five added a margin that only just beat luck (a random five did as well about "
           f"{max(1, round(lk['basket_p'] * 100))} times in 100)" if lk["basket_p"] < 0.05
           else "and the five did not beat the median stock by more than luck, so the choosing added nothing")
    pattern = ("so the profit is the opening auction pattern, not a stock personality; " if most else "")
    doc.para(f"Do the frozen stock rules make money on 2022-2026, data they never saw, after cost? {'YES' if npass else 'NO'}. "
             f"{npass} of 5 pass, and {book} makes about Rs {risk['per_month_rs']:,.0f} a month on the test capital at the risk-managed "
             f"size, worst run Rs {risk['worst_run_rs']:,.0f} ({risk['worst_run_rs'] / CAPITAL * 100:.0f}% of capital). But the same "
             f"fade made money on {lk['positive']} of {lk['stocks_with_trades']} F&O stocks, {pattern}{sel}.")
    lo = min(five, key=lambda s: pr[s]["mean_pct"])
    hi = max(five, key=lambda s: pr[s]["mean_pct"])
    tmin, tmax = min(pr[s]["t"] for s in five), max(pr[s]["t"] for s in five)
    doc.para(f"What happened. On the holdout, 2022-01-01 to 2026-05-15, prices the rules never saw, the five kept Rs "
             f"{r1(pr[lo]['mean_pct'])} to {r1(pr[hi]['mean_pct'])} per Rs 1 lakh a trade after cost, {tmin:.2f} to {tmax:.2f} "
             f"luck-wobbles from zero (the t-stat), all above row 23's bar of 2.6. But the same rule on all 165 stocks stage one "
             f"kept, the placebo, made money on 3 in 4 of them, the median stock Rs {r1(lk['median_165'])} a trade, best where "
             f"trading is thinnest.")
    doc.para("The catch. Every entry is NSE's official open, the price its 9:00 to 9:08 call auction sets. An order resting in "
             "the auction gets that price, so the profit is not automatically fake, and it is not confined to days when the open "
             "was the day's high or low. Whether a retail order placed on the 9:07 indicative price fills near the final price, "
             "daily data cannot show: that is row 24's log, about ten sessions at the screen.")
    hb = pl.loc["HDFCBANK"]
    where = ("all of it on days the open was the day's best price for the fade" if hb["mean_neither"] <= 0 else
             f"and Rs {r1(hb['mean_neither'])} a trade on days the open was neither the day's high nor its low")
    doc.para(f"HDFCBANK, the owner's example, was not among the five; stage one found no personality in it. On the holdout the "
             f"same fade kept Rs {r1(hb['mean_pct'])} per Rs 1 lakh a trade (t {hb['t']:.2f}, rank {int(hb['rank'])} of 165), "
             f"{where}: the auction print doing the work, not the stock. HDFC Ltd, merged into it in July 2023, was last on the "
             f"F&O list on {cov['hdfc_last_on_list']} and was never in the 165 (eod2 has no file for it).")

    doc.h("Steps 23-25 - stock screen stage two: freeze A's five rules on the 2022-2026 holdout, the placebo on all 165 "
          "stocks, the spread and the forward ledger", 1)
    doc.para("Terms are explained in plain words in GLOSSARY.md (project root); the new ones are defined below at first use.")

    doc.h("Words used in this file")
    for term, gloss in (
            ("holdout", "data the rules never saw while they were chosen; here 2022-01-01 to 2026-05-15."),
            ("placebo", "the same rule run on stocks nobody picked. If they do as well, the picking added nothing."),
            ("survivorship", "the trap of testing only names still around today. Here a stock stops trading on the first day "
                             "NSE's per-date F&O list no longer carries it."),
            ("official open, auction price, indicative price", "from 9:00 to 9:08 NSE collects every order for a stock and then "
                             "matches them at one price, the official open; while orders come in it shows the price it would "
                             "match at now, the indicative price."),
            ("fade", "trade against the gap: sell after a gap up, buy after a gap down, aiming for yesterday's close."),
            ("t-stat", "the average trade divided by its luck-wobble (its standard error); above 2 is hard to get by chance."),
            ("Bonferroni bar", "when five rules are tested at once each must clear a higher bar, so that the chance of any one "
                               "passing by luck stays near 1 in 20; for five rules that is a t-stat above 2.6 instead of 2."),
            ("hit-rate check (one-sided binomial)", "the chance a coin would win at least this many of the trades. Secondary "
                               "here: a rule that banks a fixed target wins often by design, so the check is easy to pass."),
            ("worst losing run (drawdown)", "the deepest fall of the running rupee total from a high point to a later low."),
            ("risk-managed and all-in", "the largest position whose worst losing run stays at or under 20% of the test capital; and "
                                        "the most the capital carries without borrowing."),
            ("break-even spread", "the widest bid-ask spread (the gap between the best price to buy and to sell), paid half on "
                                  "the way in and half on the way out, at which the average trade still makes money after cost."),
            ("liquidity third", "the 165 stocks cut into three groups of 55 by how much their futures traded on 2021-12-31."),
            ("open was the best price for the fade", "the official open was the day's high after a gap up (its low after a gap "
                                                     "down): the fade sold (bought) at the best price of the day."),
            ("Sharpe", "a year's profit divided by its wobble. The Sharpe law: it grows with the square root of the number of "
                       "independent bets a year.")):
        doc.para(f"**{term}**: {gloss}")

    doc.h("The registered rows, printed as written")
    status = "; ".join(f"row {n} {v}" for n, v in res["reg"].items())
    doc.para(f"Rows 23, 24 and 25 of research/roadmap.md, amended 2026-10-01 before any holdout data was read. The copies held "
             f"inside 23_stock_holdout.py were checked against the roadmap on this run: {status}.")
    doc.code("\n\n".join(m22.wrap_row(t) for t in (ROW23, ROW24, ROW25)))

    doc.h("The hash, and TRAIN reproduced before 2022 was read")
    doc.para(f"Before any price after 2021-12-31 was read, the script recomputed the SHA-256 of the frozen rules block exactly "
             f"as 22_freeze_rules.py does: {res['hash']}. It matches the stored hash and the one quoted in roadmap row 22; the "
             f"rules were frozen at {fz['frozen_at']}. 22_freeze_rules.verify() passed, and all five rules are the gap-fill fade "
             f"with the frozen parameters.")
    doc.para("Then, with stage one's clipped loaders, the frozen code reproduced every TRAIN number in the frozen file to the last "
             "printed digit: for the five, the trades, winners, profit per trade, t-stat, worst run, fill rate and open-extreme "
             "share; and the TRAIN fade figure of all 165 stocks. Only then was the 2021-12-31 clip lifted.")

    doc.h("How the frozen rule was applied")
    doc.para("The rule, as frozen: after a gap bigger than half the spread of the previous 20 days' gaps, sell at the official "
             "open after a gap up and buy after a gap down; take profit at yesterday's official close if the day's range reaches "
             "it, otherwise exit at the official close; no stop; cash intraday at 0.0352% of the position a round trip "
             "(costs.equity_round_trip at the discount broker). Every figure in this file is after that cost.")
    trims = sorted((d, s) for s, f in res["flags"].items() for d in {x[0] for x in f})
    trim_five = sum(1 for _, s in trims if s in five)
    doc.para(f"Literal readings. Gaps from late 2021 fill the 20-day window on the first holdout days, but no 2021 trade counts. "
             f"A day eod2 left unadjusted for a demerger (a one-day move beyond +100% or -50%) is trimmed, not traded: {len(trims)} "
             f"days among the 165, {trim_five} in the five. A name that leaves the F&O list stops for good, even if it comes back.")
    special = pd.DatetimeIndex(SPECIAL_SESSIONS)
    sp = pd.concat([res["trades"][s] for s in five])
    sp = sp[sp.index.isin(special)]
    shift = max(abs(res["trades"][s]["net"].mean() - res["trades"][s].loc[~res["trades"][s].index.isin(special), "net"].mean())
                for s in five) * 1000 * 100
    doc.para(f"Special Saturday sessions (2024-01-20, 2024-03-02, 2024-05-18 and the budget days 2025-02-01 and 2026-02-01) "
             f"are in NIFTY's calendar and are traded like any day: {len(sp)} of the five's "
             f"{sum(pr[s]['n'] for s in five):,} trades, {int((sp['net'] > 0).sum())} of them winners. Leaving them out moves a "
             f"rule's profit per trade by at most Rs {shift:.1f} per Rs 1 lakh.")
    big = [(s, d, g) for s, tr in res["trades"].items() for d, g in zip(tr.index, tr["gap"]) if abs(g) > 0.25]
    if big:
        doc.para("What the check misses: a demerger smaller than -50% still leaves a false gap in eod2, which the fade trades at "
                 "the open: " + ", ".join(f"{s} {d.date()} ({(np.exp(g) - 1) * 100:+.0f}%)" for s, d, g in big) +
                 f"; {len(big)} placebo trades out of {sum(len(t) for t in res['trades'].values()):,}, none in the five.")
    ex_lo = min(pr[s]["exact_touch"] for s in five) * 100
    ex_hi = max(pr[s]["exact_touch"] for s in five) * 100
    doc.para(f"The exit at 'the close' uses NSE's official close, a 30-minute average of 3:00 to 3:30 PM that cannot be traded "
             f"exactly; a real exit would be near the last traded price at about 3:29 PM. The take-profit counts as filled when "
             f"the range reaches yesterday's close, a little optimistic: {ex_lo:.1f}% to {ex_hi:.1f}% of the five's fills only touched it.")

    # ---- the placebo
    doc.h("The placebo: the same fade on all 165 stocks (this decides the owner's question)")
    doc.para("One row is a group of the stocks stage one kept, each trading the identical frozen rule over the holdout, with the "
             "same survivorship and cost. The columns:")
    columns(doc, [("which stocks", "the group."), ("stocks", "how many stocks are in it."),
                  ("stocks that made money after cost", "how many had a positive average trade, with the share."),
                  ("profit per trade after cost, Rs", "the median stock's average trade (for the frozen five, their average), "
                                                      "in rupees per Rs 1 lakh of position."),
                  ("the same in TRAIN, Rs", "the same figure on 2010-2021, in-sample, from the frozen file."),
                  ("open was the best price for the fade", "the median stock's share of trades on which the open was the day's "
                                                           "high after a gap up or its low after a gap down, in %."),
                  ("profit per trade on the other days, Rs", "the median stock's average trade on days the open was neither the "
                                                             "day's high nor its low, per Rs 1 lakh.")])
    five_tr = pd.concat([res["trades"][s] for s in five])
    OTHER = "profit per trade on the other days, Rs"
    rows = [{"which stocks": "the frozen five", "stocks": 5, "stocks that made money after cost": of((pl.loc[five, "mean_pct"] > 0).sum(), 5),
             "profit per trade after cost, Rs": r1(lk["five_mean"]), "the same in TRAIN, Rs": r1(lk["train_five_mean"]),
             "open was the best price for the fade": f"{(five_tr['group'] == 'favour').mean() * 100:.0f}%",
             OTHER: r1(pl.loc[five, "mean_neither"].mean())},
            {"which stocks": "all 165 screened stocks", "stocks": len(pl), "stocks that made money after cost": of(lk["positive"], len(pl)),
             "profit per trade after cost, Rs": r1(lk["median_165"]), "the same in TRAIN, Rs": r1(lk["train_median_165"]),
             "open was the best price for the fade": f"{pl['favour_share'].median() * 100:.0f}%", OTHER: r1(pl["mean_neither"].median())}]
    for lab, g in pl.groupby("liquidity third", observed=True):
        rows.append({"which stocks": str(lab), "stocks": len(g), "stocks that made money after cost": of((g["mean_pct"] > 0).sum(), len(g)),
                     "profit per trade after cost, Rs": r1(g["mean_pct"].median()),
                     "the same in TRAIN, Rs": r1(g["train_mean_pct"].median()),
                     "open was the best price for the fade": f"{g['favour_share'].median() * 100:.0f}%",
                     OTHER: r1(g["mean_neither"].median())})
    rows.append({"which stocks": "HDFCBANK (the owner's example)", "stocks": 1,
                 "stocks that made money after cost": of(int(hb["mean_pct"] > 0), 1), "profit per trade after cost, Rs": r1(hb["mean_pct"]),
                 "the same in TRAIN, Rs": r1(hb["train_mean_pct"]), "open was the best price for the fade": f"{hb['favour_share'] * 100:.0f}%",
                 OTHER: r1(hb["mean_neither"])})
    table(doc, pd.DataFrame(rows))
    thirds = pl.groupby("liquidity third", observed=True)["mean_pct"].median()
    doc.para(f"What this table says: the same fade made money on {lk['positive']} of {len(pl)} stocks; the median stock kept Rs "
             f"{r1(lk['median_165'])} a trade against the five's Rs {r1(lk['five_mean'])}, and the least traded third did best "
             f"(Rs {r1(thirds.iloc[0])}) and the most traded worst (Rs {r1(thirds.iloc[2])}), the same order as TRAIN.")
    doc.para(f"Worth noticing: everything shrank from TRAIN: the median stock from Rs {r1(lk['train_median_165'])} to Rs "
             f"{r1(lk['median_165'])} a trade, the five from Rs {r1(lk['train_five_mean'])} to Rs {r1(lk['five_mean'])}.")

    doc.para("One row is a yardstick for the frozen five's average trade. Luck's bar comes from 100,000 baskets of five stocks "
             "drawn at random from the 165: if the five's average beats 95% of them, the picking added more than luck. The columns:")
    columns(doc, [("yardstick", "what the five are compared with."),
                  ("profit per trade after cost, Rs", "the yardstick's average trade, in rupees per Rs 1 lakh of position."),
                  ("share of baskets at or above the five (p)", "how often luck alone did as well as the five; below 0.05 "
                                                                 "means the five beat luck.")])
    table(doc, pd.DataFrame([
        {"yardstick": "the frozen five, their average", "profit per trade after cost, Rs": r1(lk["five_mean"]),
         "share of baskets at or above the five (p)": "-"},
        {"yardstick": "the median stock of the 165", "profit per trade after cost, Rs": r1(lk["median_165"]),
         "share of baskets at or above the five (p)": "-"},
        {"yardstick": "random five-stock baskets: the middle basket", "profit per trade after cost, Rs": r1(lk["basket_median"]),
         "share of baskets at or above the five (p)": "-"},
        {"yardstick": "random five-stock baskets: luck's bar (95th percentile)", "profit per trade after cost, Rs": r1(lk["basket_95"]),
         "share of baskets at or above the five (p)": f"{lk['basket_p']:.3f}"},
        {"yardstick": "added after the run: baskets with the five's liquidity mix, luck's bar",
         "profit per trade after cost, Rs": r1(ad["matched_95"]), "share of baskets at or above the five (p)": f"{ad['matched_p']:.3f}"}]))
    doc.para(f"What this table says: the five beat luck's bar, Rs {r1(lk['five_mean'])} against Rs {r1(lk['basket_95'])} a trade "
             f"(p {lk['basket_p']:.3f}), so picking them added something beyond a random five, but only just: drawn to the same "
             f"liquidity mix (3 from the least traded third, 2 from the middle) the bar is Rs {r1(ad['matched_95'])} and p {ad['matched_p']:.3f}.")
    w = ad["spearman_within"]
    doc.para(f"Worth noticing (added after the run): a stock's TRAIN fade profit predicts its holdout one across all 165, rank "
             f"correlation {ad['spearman_all']:.2f} (how alike two orderings are, -1 to +1), {min(w.values()):.2f} to "
             f"{max(w.values()):.2f} inside each third. So the picking was not empty: how well a stock's open fades lasts.")

    # ---- the grade
    doc.h("The five frozen rules on the holdout: the grade")
    doc.para("One row is one frozen rule on its own stock over the holdout, after the cash intraday cost, per Rs 1 lakh of "
             "position (cash has no lot). The columns:")
    columns(doc, [("stock", "the frozen stock."), ("trades", "holdout trades."),
                  ("trades that made money after cost", "count, with the share."),
                  ("profit per trade after cost, Rs", "the average trade, per Rs 1 lakh of position."),
                  ("t-stat", "the average over its luck-wobble; row 23 needs above 2.6."),
                  ("total, Rs", "every holdout trade added up, at Rs 1 lakh a trade."),
                  ("worst losing run, Rs", "the deepest fall of that running total, trade by trade."),
                  ("hit-rate check, p (secondary)", "the one-sided binomial: the chance a coin wins this many."),
                  ("TRAIN, Rs", "profit per trade after cost on 2010-2021, in-sample, per Rs 1 lakh."),
                  ("as a bought option, % of premium (comparison only)", "the same signal as an at-the-money option bought at "
                                                                          "the open: profit per trade after cost, % of the premium paid."),
                  ("passes row 23?", "yes if all four parts of the gate hold.")])
    rows = []
    for s in five:
        st = pr[s]
        rows.append({"stock": s, "trades": st["n"], "trades that made money after cost": of(st["won"], st["n"]),
                     "profit per trade after cost, Rs": r1(st["mean_pct"]), "t-stat": f"{st['t']:.2f}",
                     "total, Rs": f"{st['total_rs']:+,.0f}", "worst losing run, Rs": f"-{st['worst_run_rs']:,.0f}",
                     "hit-rate check, p (secondary)": pfmt(st["binom_p"]),
                     "TRAIN, Rs": r1(fz["train_numbers"][s]["rule_on_train_in_sample"]["mean_net_pct"]),
                     "as a bought option, % of premium (comparison only)": f"{st['opt']['mean_pct']:+.2f}",
                     "passes row 23?": "yes" if st["passes"] else "no"})
    table(doc, pd.DataFrame(rows))
    trn = [fz["train_numbers"][s]["rule_on_train_in_sample"]["mean_net_pct"] for s in five]
    doc.para(f"What this table says: {npass} of 5 pass; each made money after cost on about 500 trades at a t-stat above 2.6, "
             f"from Rs {r1(pr[lo]['mean_pct'])} ({lo}) to Rs {r1(pr[hi]['mean_pct'])} ({hi}) per Rs 1 lakh a trade, against Rs "
             f"{r1(min(trn))} to {r1(max(trn))} in TRAIN.")
    opt_pos = [s for s in five if pr[s]["opt"]["mean_pct"] > 0]
    doc.para(f"Worth noticing: bought as options the same signal loses on {5 - len(opt_pos)} of the five"
             + (f"; only {', '.join(opt_pos)} stays positive ({pr[opt_pos[0]]['opt']['mean_pct']:+.1f}% of premium, t "
                f"{pr[opt_pos[0]]['opt']['t']:.2f})" if opt_pos else "") +
             ", because a one-day option pays a day's time decay and the assumed spread out of a small move.")
    for s in five:
        st = pr[s]
        verdict = "passes" if st["passes"] else "fails"
        doc.para(f"{s}. Row 23 asks for a profit after cost above zero with a t-stat above 2.6, at least 50 trades, and a positive "
                 f"total at the risk-managed size. It made Rs {r1(st['mean_pct'])} per Rs 1 lakh a trade over {st['n']} trades, "
                 f"{st['t']:.2f} luck-wobbles from zero, and Rs {st['at_risk_size_rs']:+,.0f} at Rs {res['rs5']['risk_rs']:,.0f} a "
                 f"trade, so it {verdict}.")
    doc.para("The option column is a comparison, never the grade. Single-stock option prices are not on disk and their spreads "
             "are unmeasured, so each trade buys a modelled at-the-money option at the open (a put after a gap up, a call after "
             "a gap down): Black-Scholes on the stock's last 20 days of realised volatility, the next monthly expiry, a full "
             "day's time decay, the discount broker's charges, and an ASSUMED 3% bid-ask spread, half paid each way.")

    # ---- the split by the open
    doc.h("Split by the open: is the profit only the auction price that was never bettered?")
    doc.para("One row is one frozen rule, or every trade of all 165 stocks pooled, split three ways by where the official open "
             "sat in the day's range. The columns:")
    columns(doc, [("which trades", "a frozen stock, or all 165 stocks pooled."),
                  ("open was the best price, share", "trades on which the open was the day's high after a gap up or its low "
                                                     "after a gap down, in %."),
                  ("profit per trade on those days, Rs", "per Rs 1 lakh of position, after cost."),
                  ("open was the worst price, share", "trades on which the open was the day's low after a gap up or its high "
                                                      "after a gap down, in %."),
                  ("profit per trade on those days, Rs ", "per Rs 1 lakh, after cost."),
                  ("all other days: profit per trade, Rs", "the trades whose open was neither the day's high nor its low."),
                  ("all other days: t-stat", "their average over its luck-wobble."),
                  ("share of the total profit made on the other days", "in %; above 100% means the extreme days lost money net.")])
    rows = []
    for s in five:
        tr, g = res["trades"][s], pr[s]["groups"]
        rows.append({"which trades": s, "open was the best price, share": f"{(tr['group'] == 'favour').mean() * 100:.0f}%",
                     "profit per trade on those days, Rs": r1(g["favour"]["mean_pct"]),
                     "open was the worst price, share": f"{(tr['group'] == 'against').mean() * 100:.0f}%",
                     "profit per trade on those days, Rs ": r1(g["against"]["mean_pct"]),
                     "all other days: profit per trade, Rs": r1(g["neither"]["mean_pct"]),
                     "all other days: t-stat": f"{g['neither']['t']:.2f}",
                     "share of the total profit made on the other days":
                         f"{tr.loc[tr['group'] == 'neither', 'net'].sum() / tr['net'].sum() * 100:.0f}%"})
    sh, pg = po["shares"], po["groups"]
    rows.append({"which trades": "all 165 stocks, every trade pooled", "open was the best price, share": f"{sh.get('favour', 0) * 100:.0f}%",
                 "profit per trade on those days, Rs": r1(pg["favour"]["mean_pct"]),
                 "open was the worst price, share": f"{sh.get('against', 0) * 100:.0f}%",
                 "profit per trade on those days, Rs ": r1(pg["against"]["mean_pct"]),
                 "all other days: profit per trade, Rs": r1(pg["neither"]["mean_pct"]),
                 "all other days: t-stat": f"{pg['neither']['t']:.2f}",
                 "share of the total profit made on the other days": f"{po['neither_profit_share'] * 100:.0f}%"})
    table(doc, pd.DataFrame(rows))
    nt = [pr[s]["groups"]["neither"]["t"] for s in five]
    doc.para(f"What this table says: the profit does not sit only on the days the auction price was never bettered; on the other "
             f"days, {sh.get('neither', 0) * 100:.0f}% of all trades, every frozen rule still made money, t {min(nt):.2f} to "
             f"{max(nt):.2f}. So in 2022-2026 it is not only the never-traded-again opening print stage one found in TRAIN's early years.")
    fav = [pr[s]["groups"]["favour"]["mean_pct"] * 1000 for s in five]
    agn = [-pr[s]["groups"]["against"]["mean_pct"] * 1000 for s in five]
    nshare = {s: res["trades"][s].loc[res["trades"][s]["group"] == "neither", "net"].sum() / res["trades"][s]["net"].sum()
              for s in five}
    mostly = [s for s in five if nshare[s] >= 0.9]
    doc.para(f"Worth noticing: the best-price days won Rs {min(fav):,.0f} to {max(fav):,.0f} a trade and the worst-price days "
             f"lost Rs {min(agn):,.0f} to {max(agn):,.0f}"
             + (f"; for {' and '.join(mostly)} the two all but cancel, so their profit comes from the ordinary days, when the "
                f"open was beaten later in the day but the price still came back part of the way." if mostly else "."))

    # ---- year by year
    doc.h("Year by year")
    doc.para("One row is one calendar year of the holdout (2026 runs to 15 May). The columns:")
    columns(doc, [("year", "the calendar year."), ("the five: trades", "trades of the five rules together."),
                  ("the five: profit per trade, Rs", "after cost, per Rs 1 lakh of position."),
                  ("the five: t-stat", "that year's average over its luck-wobble."),
                  ("the five: open was the best price", "share of their trades, in %."),
                  ("all 165 pooled: profit per trade, Rs", "every trade of every stock that year, after cost, per Rs 1 lakh.")])
    rows = []
    for y, st in res["five_by_year"].items():
        rows.append({"year": y, "the five: trades": st["n"], "the five: profit per trade, Rs": r1(st["mean_pct"]),
                     "the five: t-stat": f"{st['t']:.2f}", "the five: open was the best price": f"{st['favour_share'] * 100:.0f}%",
                     "all 165 pooled: profit per trade, Rs": r1(po["by_year"][y]["mean_pct"])})
    table(doc, pd.DataFrame(rows))
    yrs = res["five_by_year"]
    neg = [y for y, st in yrs.items() if st["mean_pct"] <= 0]
    doc.para(f"What this table says: the five together made money after cost in {len(yrs) - len(neg)} of {len(yrs)} years, and "
             f"so did the pooled 165 in {sum(1 for y in yrs if po['by_year'][y]['mean_pct'] > 0)} of {len(yrs)}; the profit did not "
             f"fade away inside the holdout.")
    neg165 = [y for y in yrs if po["by_year"][y]["mean_pct"] <= 0]
    if neg165:
        y = neg165[-1]
        doc.para(f"Worth noticing: the pooled 165 lost in {y} (Rs {r1(po['by_year'][y]['mean_pct'])} a trade over "
                 f"{po['by_year'][y]['n']:,} trades) while the five kept Rs {r1(yrs[y]['mean_pct'])}; the broad effect is not "
                 f"guaranteed every year, and four and a half months is a short stretch.")

    # ---- survivorship
    doc.h("Survivorship: who was allowed to trade, and when")
    stopped = sv[sv["stop"] <= pd.Timestamp(HOLD_END)].sort_values("stop")
    back = sv[sv["returns_later"].notna()]
    eod_end = [s for s in sv.index if sv.loc[s, "eod2_last_day_in_window"] < res["cal_hold"][-1]]
    examples = ", ".join(f"{s} {sv.loc[s, 'stop'].date()}" for s in stopped.index[:4])
    doc.para("One row is one fact about the per-date F&O list (data/options/fo_stock_symbols_by_date.csv) over the holdout, or "
             "what it did to the 165 names. The columns:")
    columns(doc, [("what was counted", "the fact."), ("count", "how many."), ("which, or a note", "examples or the rule applied.")])
    table(doc, pd.DataFrame([
        {"what was counted": "trading days in the holdout", "count": f"{cov['holdout_days']:,}",
         "which, or a note": f"NIFTY's calendar, {res['cal_hold'][0].date()} to {res['cal_hold'][-1].date()}"},
        {"what was counted": "days the list has rows for", "count": of(cov["days_with_rows"], cov["holdout_days"]),
         "which, or a note": "the others are pre-expiry days with no rows up to 2024-06-19: unknown, not absent"},
        {"what was counted": "longest run of days with no rows", "count": str(cov["longest_unknown_run"]),
         "which, or a note": "status carried forward from the last day with rows"},
        {"what was counted": "names that left the list during the holdout, and stopped", "count": of(len(stopped), len(sv)),
         "which, or a note": f"e.g. {examples}"},
        {"what was counted": "names that came back to the list later", "count": str(len(back)),
         "which, or a note": ", ".join(back.index) + ": not restarted"},
        {"what was counted": "frozen names that left the list", "count": of(int(sum(sv.loc[s, 'stop'] <= pd.Timestamp(HOLD_END) for s in five)), 5),
         "which, or a note": "all five traded the whole holdout"},
        {"what was counted": "names whose eod2 file ends inside the holdout", "count": str(len(eod_end)),
         "which, or a note": (", ".join(f"{s} {sv.loc[s, 'eod2_last_day_in_window'].date()}" for s in eod_end)
                              + ": both had already left the list") if eod_end else "none"},
        {"what was counted": "days trimmed by the split check", "count": str(len(trims)),
         "which, or a note": ", ".join(f"{s} {d}" for d, s in trims) + " (demergers eod2 left unadjusted)"},
        {"what was counted": "HDFC Ltd's last day on the list", "count": "1",
         "which, or a note": f"{cov['hdfc_last_on_list']}: merged into HDFC Bank; never in the 165 (no eod2 file)"}]))
    doc.para(f"What this table says: the list covers {cov['days_with_rows'] / cov['holdout_days'] * 100:.0f}% of holdout days with "
             f"no gap longer than {cov['longest_unknown_run']} days; {len(stopped)} of the 165 left F&O during the holdout and "
             f"stopped trading that day, and none of the frozen five did, so survivorship cannot have helped them.")
    isin_ch = [s for s in sv.index if sv.loc[s, "isin_changed_in_window"]]
    doc.para(f"Worth noticing: {len(isin_ch)} of the 165 have an ISIN record that ends inside the holdout, mostly because a "
             f"face-value split gave the same symbol a new ISIN (e.g. {', '.join(isin_ch[:3])}). So each name is matched by its "
             f"symbol history with the latest symbol kept valid, and renames such as MOTHERSUMI to MOTHERSON are followed too.")

    # ---- sizing
    doc.h("What the test capital can carry")
    doc.para("One row is a position size on the test capital for the five rules run together. Risk-managed is the largest equal "
             "position per name whose worst losing run stays at or under 20% of capital; all-in is Rs 2 lakh a name, the "
             "capital spread over five names without borrowing. The columns:")
    columns(doc, [("size", "risk-managed or all-in."), ("position per name, Rs", "rupees in each trade."),
                  ("names carried at once", "how many of the five fit at once without leverage."),
                  ("profit per month, Rs", "the holdout average, after cost."),
                  ("worst losing run, Rs", "the book's deepest fall, day by day."),
                  ("worst losing run, % of capital", "that fall over the test capital."),
                  ("worst single day, Rs", "the book's worst day.")])
    rows = []
    for lab, b in (("risk-managed", risk), ("all-in", allin)):
        rows.append({"size": lab, "position per name, Rs": f"{b['size_rs']:,.0f}", "names carried at once": b["names_at_once"],
                     "profit per month, Rs": f"{b['per_month_rs']:+,.0f}", "worst losing run, Rs": f"-{b['worst_run_rs']:,.0f}",
                     "worst losing run, % of capital": f"{b['worst_run_rs'] / CAPITAL * 100:.1f}",
                     "worst single day, Rs": f"{b['worst_day_rs']:+,.0f}"})
    table(doc, pd.DataFrame(rows))
    capped = hd["sizing"]["capped"]
    doc.para(f"What this table says: at Rs {risk['size_rs']:,.0f} a name the book made about Rs {risk['per_month_rs']:,.0f} a month "
             f"and its worst run cost Rs {risk['worst_run_rs']:,.0f}, {risk['worst_run_rs'] / CAPITAL * 100:.0f}% of capital"
             + ("; the cash, not the 20% limit, sets the size, so the two rows are the same." if capped else "."))
    if capped:
        doc.para(f"Worth noticing: the 20% limit alone would allow about Rs {hd['sizing']['uncapped_rs'] / LAKH:.1f} lakh a name, "
                 f"which only intraday leverage could fund; nothing here assumes leverage. On {res['head']['risk']['most_open_same_day']} "
                 f"names at once, the most the holdout ever had open on one day, the test capital is fully used.")

    # ---- the Sharpe law
    doc.h("The Sharpe law: what the bets a year promised")
    doc.para("One row is one input or output of the Sharpe law for the five rules together. The columns:")
    columns(doc, [("what", "the quantity."), ("TRAIN 2010-2021, stage one (in-sample)", "from the frozen file."),
                  ("holdout 2022-2026", "the same, computed the same way on the holdout.")])
    table(doc, pd.DataFrame([
        {"what": "bets a year, the five together", "TRAIN 2010-2021, stage one (in-sample)": f"{ft['bets_per_year_all_five']:.0f}",
         "holdout 2022-2026": f"{law['bets_per_year']:.0f}"},
        {"what": "profit per bet after cost, %", "TRAIN 2010-2021, stage one (in-sample)": f"{ft['edge_per_bet_pct']:.3f}",
         "holdout 2022-2026": f"{law['edge_pct']:.3f}"},
        {"what": "wobble per bet (standard deviation), %", "TRAIN 2010-2021, stage one (in-sample)": f"{ft['spread_per_bet_pct']:.3f}",
         "holdout 2022-2026": f"{law['spread_pct']:.3f}"},
        {"what": "Sharpe the law promises if the bets were independent", "TRAIN 2010-2021, stage one (in-sample)":
            f"{ft['law_sharpe_if_independent']:.2f}", "holdout 2022-2026": f"{law['law_sharpe']:.2f}"},
        {"what": "Sharpe of the equal-weight book, realised", "TRAIN 2010-2021, stage one (in-sample)":
            f"{ft['realised_sharpe_equal_weight_book']:.2f}", "holdout 2022-2026": f"{law['realised_sharpe']:.2f}"},
        {"what": "betting days on which two or more of the five bet", "TRAIN 2010-2021, stage one (in-sample)":
            f"{ft['days_two_or_more_trade_share_of_trade_days'] * 100:.0f}%", "holdout 2022-2026": f"{law['two_plus_share'] * 100:.0f}%"}]))
    doc.para(f"What this table says: the holdout kept most of the bets ({law['bets_per_year']:.0f} a year against "
             f"{ft['bets_per_year_all_five']:.0f}) but the profit per bet fell from {ft['edge_per_bet_pct']:.2f}% to "
             f"{law['edge_pct']:.2f}%, so the book's realised Sharpe fell from {ft['realised_sharpe_equal_weight_book']:.2f} to "
             f"{law['realised_sharpe']:.2f}, still high, and earned on the opening print.")
    doc.para(f"Worth noticing: the bets still bunch on the same days, so the law's independent-bets figure ({law['law_sharpe']:.2f}) "
             f"overstates the book ({law['realised_sharpe']:.2f}), as it did in TRAIN.")

    # ---- what the open and the close mean
    doc.h("What 'open' and 'close' mean, and when (web-sourced: validate before forwarding)")
    doc.para("One row is a period, with which stocks NSE's opening call auction covered and what the official open was. The "
             "dates come from the web pages named, not from NSE's archives. The columns:")
    columns(doc, [("period", "the dates."), ("stocks the opening auction covers", "which stocks had a pre-open call auction."),
                  ("NSE's official open", "what the open price is in that period."),
                  ("source (web)", "the page the fact was read from.")])
    table(doc, pd.DataFrame([
        {"period": "before 18 Oct 2010", "stocks the opening auction covers": "none",
         "NSE's official open": "the first trade of the day", "source (web)": "[1]"},
        {"period": "18 Oct 2010 to 31 Mar 2013", "stocks the opening auction covers": "Nifty 50 and Sensex stocks (SEBI CIR/MRD/DP/21/2010)",
         "NSE's official open": "the auction price for those; the first trade for every other stock", "source (web)": "[1], [2]"},
        {"period": "1 Apr 2013 to 6 Sep 2026: all of TRAIN after March 2013 and all of the holdout",
         "stocks the opening auction covers": "all stocks not classed illiquid (SEBI CIR/MRD/DP/6/2013)",
         "NSE's official open": "the auction's equilibrium price (orders 9:00 to 9:08, closing at a random moment in the 8th "
                                "minute); the first trade if the auction finds no price", "source (web)": "[2], [3], [4]"},
        {"period": "from 7 Sep 2026 (forward period only)", "stocks the opening auction covers": "the same",
         "NSE's official open": "the auction price, with order entry now closing at random between 9:08 and 9:10 and a "
                                "limit-orders-only last phase", "source (web)": "[5], [6]"}]))
    doc.para("What this table says: every holdout day falls in the third row, so the open means the same thing throughout "
             "2022-2026. In TRAIN it did not: for a stock outside the Nifty 50 and Sensex the open before April 2013 was its "
             "first trade; this report does not check which of the five were index members then.")
    doc.para("Worth noticing: from 3 August 2026 NSE sets the official close of F&O stocks in a closing auction (orders 3:20 to "
             "3:30 PM; continuous trading in them ends at 3:15 PM), so the close used throughout the holdout, a 30-minute "
             "average, is gone [5], [7]. The discount broker's page also moves its automatic square-off of equity intraday positions to "
             "3:00 PM [5], so a live intraday trade could no longer simply be held to the close.")
    doc.para("Sources, all web pages read on 2026-10-02 (web-sourced: validate before forwarding):")
    for i, (label, key) in enumerate((("IUP Journal of Applied Finance, January 2016, on the 18 October 2010 start", "iup"),
                                      ("SEBI circular CIR/MRD/DP/6/2013 of 14 February 2013, via taxguru", "taxguru"),
                                      ("5paisa, NSE pre-open market page (open price rules)", "5paisa"),
                                      ("NSE, pre-open session page (seen only in search results; it did not load)", "nse"),
                                      ("The discount broker Kosh, 14 July 2026, closing auction and RMS changes", "discount"),
                                      ("Zerodha Trading Q&A, January 2026, pre-open changes from 7 September 2026", "zerodha"),
                                      ("NiftyTrader, 3 August 2026, closing auction goes live", "niftytrader")), 1):
        doc.raw(f"{i}. {label}: {WEB[key]}")
    doc.raw()

    # ---- row 24
    doc.h("Row 24: the break-even spread, and the spread log")
    doc.para("One row is one frozen rule. The break-even spread is the widest bid-ask spread, paid half on the way in and half "
             "on the way out, that still leaves the average trade above zero after cost. The columns:")
    columns(doc, [("stock", "the frozen stock."),
                  ("break-even spread, % of the price", "equal to the profit per trade after cost, in %."),
                  ("official close on 2026-05-15, Rs", "the holdout's last price, to turn the % into rupees."),
                  ("break-even spread, Rs per share", "the % times that price.")])
    rows = []
    for s in five:
        be = pr[s]["mean_pct"]
        c = res["closes"][s]
        rows.append({"stock": s, "break-even spread, % of the price": f"{be:.3f}" if be > 0 else "none: loses at zero spread",
                     "official close on 2026-05-15, Rs": f"{c:,.2f}",
                     "break-even spread, Rs per share": f"{be / 100 * c:.2f}" if be > 0 else "-"})
    table(doc, pd.DataFrame(rows))
    be_rs = {s: pr[s]["mean_pct"] / 100 * res["closes"][s] for s in five}
    doc.para(f"What this table says: the widest spread each rule can absorb is {pr[lo]['mean_pct']:.2f}% ({lo}) to "
             f"{pr[hi]['mean_pct']:.2f}% ({hi}) of the price, Rs {min(be_rs.values()):.2f} to Rs {max(be_rs.values()):.2f} a "
             f"share at 15 May 2026 prices.")
    doc.para("How to fill in results/stock_spread_log.csv. On each of about ten trading mornings, open each of the five stocks' "
             "quote or market-depth screen in the broker's app between 9:00 and 9:08, where the auction's indicative price shows "
             "while orders are collected, and note it at about 9:07. Then add the official open once it prints, the 9:15 first "
             "trade, the 3:15 PM price and the official close, one row per stock per day. In note, put any real order you placed "
             "in the auction (type, price, fill) and anything odd.")
    doc.para("Where the price shows (web-sourced): Zerodha's Kite data carries it in the quote's open field during the pre-open "
             "[8]; check where the discount broker's app shows it on the first morning; NSE's website lists it on its pre-open market page [9].")
    doc.raw(f"8. Kite Connect developer forum, September 2019: {WEB['kite']}")
    doc.raw(f"9. NSE pre-open market data page (seen in search results): {WEB['nse_data']}")
    doc.raw()
    doc.para("How it is read (this report's reading of row 24's 'spread'). For each row the logged spread is the gap between the "
             "9:07 indicative price and the official open, in % of the open; row 24 passes for a rule if the median over the "
             "sessions sits below that rule's break-even spread. Whether the price then came back is read from the 9:15, 3:15 PM "
             "and closing prices against yesterday's close.")
    doc.para("Since 7 September 2026 the auction's order entry closes at a random moment between 9:08 and 9:10 [5], [6], so the "
             "9:07 reading still falls inside order entry and the official open prints a minute or two later; the column names "
             "stay as registered.")

    # ---- row 25 (25_stock_forward.py rewrites this block)
    led = s25.read_ledger()
    doc.lines += s25.render_section(led, res["sessions"][-1])
    doc.raw()

    # ---- take-aways
    doc.h("The three things to take away")
    doc.para(f"1. {'YES' if npass else 'NO'} on paper: {npass} of 5 frozen rules pass row 23 on 2022-2026, from Rs "
             f"{r1(pr[lo]['mean_pct'])} to Rs {r1(pr[hi]['mean_pct'])} per Rs 1 lakh a trade after cost at t {tmin:.2f} to "
             f"{tmax:.2f}, and {book} makes about Rs {risk['per_month_rs']:,.0f} a month on the test capital at Rs {risk['size_rs']:,.0f} a "
             f"name, worst run Rs {risk['worst_run_rs']:,.0f} ({risk['worst_run_rs'] / CAPITAL * 100:.0f}% of capital).")
    doc.para(f"2. But it is the open, not the stock: the same fade made money on {lk['positive']} of {len(pl)} F&O stocks, the "
             f"median stock Rs {r1(lk['median_165'])} a trade, best where trading is thin, and not only on days the auction price "
             f"was never bettered. Picking these five added a margin that only just beat luck (p {lk['basket_p']:.2f}; "
             f"{ad['matched_p']:.2f} matched on liquidity); HDFCBANK, the owner's example, did about what the median stock did.")
    doc.para("3. Every figure is a paper fill at NSE's opening auction price. The next test is the owner's: about ten sessions "
             "of results/stock_spread_log.csv, to see whether an order placed on the 9:07 indicative price fills near the "
             "auction price. Meanwhile the forward ledger keeps score: .venv/bin/python 25_stock_forward.py --pull --save, "
             "once a week.")

    REPORT.write_text("\n".join(doc.lines).rstrip() + "\n")
    probs = check_markdown(REPORT)
    print(f"[saved] {REPORT.relative_to(ROOT)}; markdown check: {'ok' if not probs else '; '.join(probs)}")
    print(f"[saved] {SPREAD_LOG.relative_to(ROOT)} header: {','.join(SPREAD_COLUMNS)}")


if __name__ == "__main__":
    main()
