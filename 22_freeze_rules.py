"""
Step 22 - the stock personality screen, part 3: freeze the top five stocks and one rule each, dated and hashed, then
write the one report for rows 20, 21 and 22 (results/20_stock_screen.md) from the saved outputs.

ROADMAP ROW 22, AS REGISTERED (printed in the report as written; see ROW22 below)

THE RULE (expands row 22; fixed in this header before the selection was run)
    selection  results/21_null.json, null A (the graded one): rank the 165 stocks by composite, highest first; ties by
               the largest single score beyond its bar (|score| - bar, in z units, which can be negative when nothing
               clears). Take the top five WHETHER OR NOT they clear the composite bar.
    strongest  each stock's strongest metric is the one with the largest |score| - bar (the same number as the tie-break);
               its sign gives the direction: negative = reversion, positive = trend.
    THE FIXED TABLE (row 22), every parameter written out in the frozen file:
      ac1            daily autocorrelation: at the official close go AGAINST today's close-to-close move (reversion) or
                     WITH it (trend); exit at the next official close; stock futures.
      ac1_session    at the official open (the pre-open auction price) go against (reversion) or with (trend)
                     yesterday's session move (close vs open); exit at today's official close; cash intraday.
      ac1_gap        at the close go against / with TODAY's gap (open vs previous close); exit at the next open; stock
                     futures, unhedged; the NIFTY-hedged version (short beta x NIFTY over the same close-to-open) shown.
      ac1_resid_gap  the same on today's residual gap (gap - beta x NIFTY gap, beta from TRAIN); unhedged is the rule,
                     the NIFTY-hedged version shown.
      vr5, vr20      at the close go against / with the last 5 (20) days' close-to-close move; hold 5 (20) trading
                     days; one position at a time; stock futures.
      hurst          as vr20: hold 20 days (DFA's windows start at 10 days, so the table's 5-day option is below its
                     shortest window).
      gapfill        after a gap bigger than half the trailing 20-day gap spread, at the open fade the gap: short after
                     a gap up, long after a gap down; take profit at yesterday's close (a limit, counted filled when the
                     day's low (high) reaches it); otherwise exit at the official close; no stop; cash intraday.
    TRAIN numbers  each frozen rule is run on TRAIN (2010-2021) after its own cost from costs.py (futures 0.0568%,
               cash intraday 0.0352% of value per round trip at the discount broker): in-sample, so flattering; given so that the
               holdout can reproduce them before it reads 2022.
    FREEZE     results/22_frozen_rules.json: the five rules with every parameter, the TRAIN numbers behind each, the
               timestamp and the SHA-256 of the rules block, serialised by rules_sha256() below. verify() is the check
               row 23 must call. The hash is written BEFORE request (b), so the lot-size file cannot touch the choice.
    REQUEST (b)  NSE's current F&O lot-size file, one GET, at most one retry 60 s later, made only when the frozen file
               is first written. Lot sizes are contract terms, not prices; no price after 2021-12-31 is read, so a
               2026 contract value is not computed here.
    re-runs    if the frozen file exists and the rules hash the same, the original timestamp and sizing facts are kept
               and only the report is rewritten; if they hash differently the script refuses (flag --force to re-freeze).

Run:
  .venv/bin/python 22_freeze_rules.py           (prints the selection and the rules)
  .venv/bin/python 22_freeze_rules.py --save    (freezes, fetches lot sizes once, writes the JSON and the report)
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import textwrap
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

import costs
from mclib import CAPITAL, MARGIN_PCT, check_markdown, of, rs, worst_run_rs

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
OUT_JSON = RESULTS / "22_frozen_rules.json"
REPORT = RESULTS / "20_stock_screen.md"
LOT_URL = "https://nsearchives.nseindia.com/content/fo/fo_mktlots.csv"
TOP = 5
CASH_POSITION = CAPITAL / TOP            # Rs 2 lakh a name when all five share the test capital without leverage
WRAP = 140
FOCUS = "HDFCBANK"

ROW22 = ("| 22 | STOCK PERSONALITY SCREEN, part 3: freeze | take the top five stocks by composite, whether or not they clear "
         "row 21's bar, so the holdout can test whether TRAIN's best hold up; attach to each ONE rule from this FIXED table, "
         "chosen by the stock's strongest metric: negative daily autocorrelation, at the close go against today's move, exit "
         "next close, stock futures; positive, go with it; session autocorrelation, enter at the pre-open auction price and "
         "exit at the close, cash intraday, which is fillable and shortable; gap autocorrelation and residual gap, close to "
         "next open, futures, residual rule unhedged with the NIFTY-hedged version shown; variance ratio and Hurst, hold 5 or "
         "20 days, futures; gap-fill, fade at the auction open toward yesterday's close, cash intraday. Write the five with "
         "their rules, parameters and the TRAIN numbers to results/22_frozen_rules.json with a SHA-256 hash and timestamp | "
         "rows 20 and 21 | TRAIN only | none | the frozen file exists with a hash before any post-2021 data is loaded | not "
         "run | PROPOSED |")

FUT_RT = costs.futures_round_trip(700_000) / 700_000          # proportional at the discount broker (zero brokerage)
CASH_RT = costs.equity_round_trip(CASH_POSITION, delivery=False) / CASH_POSITION

PRICES = {"open": "eod2 'Open': NSE's official open, the pre-open call auction price where one is held",
          "high": "eod2 'High'", "low": "eod2 'Low'",
          "close": "eod2 'Close': NSE's official closing price, the weighted average of the last 30 minutes"}
FUT_COST = {"function": "costs.futures_round_trip(notional, broker='discount')", "round_trip_pct_of_value": round(FUT_RT * 100, 4)}
CASH_COST = {"function": "costs.equity_round_trip(notional, delivery=False, broker='discount')",
             "round_trip_pct_of_value": round(CASH_RT * 100, 4)}


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ----------------------------------------------------------------------------- the hash
def canonical(rules) -> str:
    return json.dumps(rules, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def rules_sha256(rules) -> str:
    return hashlib.sha256(canonical(rules).encode("ascii")).hexdigest()


def verify(path=OUT_JSON) -> dict:
    """Row 23 calls this first: it refuses unless the rules block hashes to the recorded value."""
    d = json.loads(Path(path).read_text())
    h = rules_sha256(d["rules"])
    if h != d["rules_sha256"]:
        raise SystemExit(f"{Path(path).name}: rules hash {h} does not match the frozen {d['rules_sha256']}; refusing")
    return d


# ----------------------------------------------------------------------------- the fixed table, written out
def rule_spec(metric: str, direction: str, beta: float) -> dict:
    against = direction == "reversion"
    word = "AGAINST" if against else "WITH"
    if metric == "ac1":
        return {"rule_id": f"daily_close_to_close_{'against' if against else 'with'}", "instrument": "stock futures, front month",
                "signal": "sign of today's close-to-close move ln(close_t / close_t-1); no trade if exactly 0",
                "entry": "today's official close", "exit": "the next trading day's official close",
                "position": f"{word} the signal: " + ("short after an up day, long after a down day" if against else
                                                      "long after an up day, short after a down day"),
                "hold_trading_days": 1, "cost": FUT_COST}
    if metric == "ac1_session":
        return {"rule_id": f"session_{'against' if against else 'with'}", "instrument": "cash equity intraday (shortable within the day)",
                "signal": "sign of yesterday's session move ln(close_t-1 / open_t-1); no trade if exactly 0",
                "entry": "today's official open (the pre-open auction price)", "exit": "today's official close",
                "position": f"{word} the signal", "hold_trading_days": 0, "cost": CASH_COST}
    if metric in ("ac1_gap", "ac1_resid_gap"):
        base = ("today's gap ln(open_t / close_t-1)" if metric == "ac1_gap" else
                f"today's residual gap: ln(open_t / close_t-1) - {beta:.6f} x NIFTY's ln(open_t / close_t-1)")
        return {"rule_id": f"{metric}_close_to_open_{'against' if against else 'with'}", "instrument": "stock futures, front month",
                "signal": f"sign of {base}; no trade if exactly 0", "entry": "today's official close",
                "exit": "the next trading day's official open", "position": f"{word} the signal, UNHEDGED (the rule)",
                "hedged_second_column": {"hedge": f"short {beta:.6f} x the position's value in NIFTY futures over the same close-to-open "
                                                  "(long if the stock position is short)", "hedge_beta": round(beta, 6),
                                         "cost": "futures cost on the stock leg plus the hedge leg"},
                "hold_trading_days": 1, "cost": FUT_COST}
    if metric in ("vr5", "vr20", "hurst"):
        q = 5 if metric == "vr5" else 20
        return {"rule_id": f"{metric}_hold_{q}_{'against' if against else 'with'}", "instrument": "stock futures, front month (rolled)",
                "signal": f"sign of the last {q} days' close-to-close move ln(close_t / close_t-{q}); no trade if exactly 0",
                "entry": "today's official close", "exit": f"the official close {q} trading days later",
                "position": f"{word} the signal; one position at a time: the next signal is read at the exit close",
                "hold_trading_days": q, "cost": FUT_COST}
    if metric == "gapfill":
        if not against:
            raise ValueError("gap-fill in the trend direction is not in row 22's fixed table")
        return {"rule_id": "gapfill_fade_at_open", "instrument": "cash equity intraday (shortable within the day)",
                "signal": "today's gap = ln(open_t / close_t-1); trade only if |gap| > 0.5 x the sample standard deviation (ddof 1) "
                          "of the gaps of the previous 20 trading days (t-20 .. t-1, at least 15 of them valid)",
                "entry": "today's official open (the pre-open auction price)",
                "position": "fade the gap: SHORT after a gap up, LONG after a gap down",
                "take_profit": "a limit at yesterday's official close; counted filled when today's low <= yesterday's close "
                               "(after a gap up) or today's high >= yesterday's close (after a gap down); exit price = yesterday's close",
                "exit": "otherwise at today's official close", "stop": "none", "hold_trading_days": 0,
                "parameters": {"gap_window_days": 20, "gap_min_valid_days": 15, "gap_threshold_multiple": 0.5,
                               "spread_measure": "sample standard deviation, ddof 1, of log gaps"},
                "cost": CASH_COST}
    raise ValueError(metric)


# ----------------------------------------------------------------------------- the rules on TRAIN (in-sample)
def rule_trades(m20, B, j: int, metric: str, direction: str, beta: float) -> pd.DataFrame:
    """One row per TRAIN trade: date the trade closes, gross and net return on the position's value."""
    P, cal, gn = B["P"], B["cal"], B["gn"]
    d = -1.0 if direction == "reversion" else 1.0
    if metric == "gapfill":
        gap, up, dn, sess = P["gap"][:, j], P["up"][:, j], P["dn"][:, j], P["sess"][:, j]
        elig, _ = m20.gapfill_mask(gap, up, dn)
        elig &= np.isfinite(sess)
        g, u, dd, s = gap[elig], up[elig], dn[elig], sess[elig]
        filled = np.where(g > 0, dd <= -g + 1e-12, u >= -g - 1e-12)
        exact = np.where(g > 0, np.abs(dd + g) < 1e-12, np.abs(u + g) < 1e-12)
        extreme = np.where(g > 0, u == 0, dd == 0)      # the open was the day's high (gap up) or low (gap down)
        f = -np.sign(g)
        gross = np.where(filled, f * (np.exp(-g) - 1), f * (np.exp(s) - 1))
        return pd.DataFrame({"gross": gross, "net": gross - CASH_RT, "filled": filled, "exact_touch": exact,
                             "open_extreme": extreme}, index=cal[elig])
    if metric in ("ac1", "ac1_session"):
        x = P["cc" if metric == "ac1" else "sess"][:, j]
        sig, nxt = np.sign(x[:-1]), x[1:]
        ok = np.isfinite(sig) & (sig != 0) & np.isfinite(nxt)
        gross = d * sig[ok] * (np.exp(nxt[ok]) - 1)
        cost = FUT_RT if metric == "ac1" else CASH_RT
        return pd.DataFrame({"gross": gross, "net": gross - cost}, index=cal[1:][ok])
    if metric in ("ac1_gap", "ac1_resid_gap"):
        base = P["gap" if metric == "ac1_gap" else "resid"][:, j]
        sig, nxt, nn = np.sign(base[:-1]), P["gap"][1:, j], gn[1:]
        ok = np.isfinite(sig) & (sig != 0) & np.isfinite(nxt) & np.isfinite(nn)
        gross = d * sig[ok] * (np.exp(nxt[ok]) - 1)
        hedged = d * sig[ok] * ((np.exp(nxt[ok]) - 1) - beta * (np.exp(nn[ok]) - 1))
        return pd.DataFrame({"gross": gross, "net": gross - FUT_RT, "net_hedged": hedged - FUT_RT * (1 + abs(beta))},
                            index=cal[1:][ok])
    q = 5 if metric == "vr5" else 20
    cc = P["cc"][:, j]
    rows, t = [], q
    while t + q < len(cc):
        past, fut = cc[t - q + 1:t + 1], cc[t + 1:t + q + 1]
        if np.isfinite(past).all() and np.isfinite(fut).all() and past.sum() != 0:
            gr = d * np.sign(past.sum()) * (np.exp(fut.sum()) - 1)
            rows.append((cal[t + q], gr, gr - FUT_RT))
        t += q
    return pd.DataFrame(rows, columns=["date", "gross", "net"]).set_index("date")


def train_numbers(tr: pd.DataFrame, years: float) -> dict:
    n = len(tr)
    net = tr["net"].to_numpy()
    sd = net.std(ddof=1) if n > 1 else np.nan
    out = {"trades": n, "trades_per_year": round(n / years, 1), "won_after_cost": int((net > 0).sum()),
           "hit_rate_after_cost": round(float((net > 0).mean()), 4),
           "mean_gross_pct": round(float(tr["gross"].mean() * 100), 4), "mean_net_pct": round(float(net.mean() * 100), 4),
           "sd_net_pct": round(float(sd * 100), 4), "t_stat_net": round(float(net.mean() / sd * np.sqrt(n)), 2),
           "worst_trade_pct": round(float(net.min() * 100), 3), "best_trade_pct": round(float(net.max() * 100), 3),
           "break_even_round_trip_cost_pct": round(float(tr["gross"].mean() * 100), 4),
           "rs_per_trade_at_rs_2_lakh": round(float(net.mean() * CASH_POSITION)),
           "worst_run_rs_at_rs_2_lakh": round(worst_run_rs(net * CASH_POSITION))}
    if "filled" in tr:
        out["fill_rate"] = round(float(tr["filled"].mean()), 4)
        out["fills_touching_exactly"] = round(float(tr.loc[tr["filled"], "exact_touch"].mean()), 4)
        out["open_was_day_extreme_share"] = round(float(tr["open_extreme"].mean()), 4)
        for lab, sl in (("2010_2014", slice("2010", "2014")), ("2015_2021", slice("2015", "2021"))):
            p = tr.loc[sl]
            out[f"mean_net_pct_{lab}"] = round(float(p["net"].mean() * 100), 4)
            out[f"open_was_day_extreme_share_{lab}"] = round(float(p["open_extreme"].mean()), 4)
        yr = tr.groupby(tr.index.year)
        out["by_year"] = {str(y): {"trades": int(len(g)), "mean_net_pct": round(float(g["net"].mean() * 100), 4),
                                   "open_was_day_extreme_share": round(float(g["open_extreme"].mean()), 4)} for y, g in yr}
    if "net_hedged" in tr:
        out["mean_net_hedged_pct"] = round(float(tr["net_hedged"].mean() * 100), 4)
    return out


# ----------------------------------------------------------------------------- request (b)
def fetch_lots(m20, names: list) -> dict:
    """NSE's current F&O lot-size file: one GET, and at most one retry 60 s later (task rule). Written out explicitly,
    not as a loop. Returns the facts found and a log of the attempts."""
    m45 = m20.load45()
    sess = m20.nse_session(m45)
    log = []

    def attempt():
        t = time.strftime("%Y-%m-%d %H:%M:%S")
        try:
            r = sess.get(LOT_URL, timeout=60)
            ok = r.status_code == 200 and b"SYMBOL" in r.content[:4000].upper()
            log.append({"time": t, "url": LOT_URL, "http": r.status_code, "bytes": len(r.content), "ok": bool(ok)})
            return r if ok else None
        except Exception as e:
            log.append({"time": t, "url": LOT_URL, "error": type(e).__name__, "ok": False})
            return None

    r = attempt()
    if r is None:
        time.sleep(60)
        r = attempt()
    if r is None:
        return {"log": log, "lots": {}, "month": None, "note": "the lot-size file could not be fetched; not retried again"}
    m20.SCRATCH.mkdir(parents=True, exist_ok=True)
    (m20.SCRATCH / "fo_mktlots.csv").write_bytes(r.content)
    try:
        df = pd.read_csv(io.StringIO(r.text), dtype=str, skipinitialspace=True)
        df.columns = [str(c).strip() for c in df.columns]
        df = df.apply(lambda c: c.str.strip())
        sym = next(c for c in df.columns if c.upper() == "SYMBOL")
        months = [c for c in df.columns if re.fullmatch(r"[A-Za-z]{3}-\d{2}", c)]
        lots = {}
        for s in names:
            row = df[df[sym].str.upper() == s.upper()]
            if row.empty:
                continue
            for c in months:
                v = str(row.iloc[0][c]).replace(",", "")
                if v.replace(".", "", 1).isdigit():
                    lots[s] = {"lot": int(float(v)), "month": c}
                    break
    except Exception as e:                      # fetched but not in the expected layout: say so, never re-fetch
        return {"log": log, "lots": {}, "month": None, "note": f"fetched but not parsed ({type(e).__name__}); raw copy in the scratchpad"}
    return {"log": log, "lots": lots, "month": months[0] if months else None,
            "note": f"{len(lots)} of {len(names)} frozen names found in the file"}


# ----------------------------------------------------------------------------- report helpers
class Doc:
    def __init__(self):
        self.lines = []

    def para(self, text):
        lines = textwrap.wrap(" ".join(text.split()), WRAP)
        assert len(lines) <= 4, f"paragraph of {len(lines)} lines: {text[:70]}"
        self.lines += lines + [""]

    def h(self, text, level=2):
        self.lines += ["#" * level + " " + text, ""]

    def table(self, df):
        self.lines += df.to_markdown(index=False).splitlines() + [""]

    def code(self, text):
        self.lines += ["```"] + text.splitlines() + ["```", ""]

    def raw(self, line=""):
        self.lines.append(line)


def wrap_row(text, width=128):
    """Wrap a registered row for a code block; a continuation line never starts with '|' (the text is unchanged:
    joining the lines with single spaces gives the row back)."""
    out = []
    for i, line in enumerate(textwrap.wrap(text, width, break_long_words=False, break_on_hyphens=False)):
        if i and line.startswith("|"):
            out[-1] += " |"
            line = line[1:].lstrip()
        out.append(line)
    assert " ".join(out) == " ".join(text.split())
    return "\n".join(out)


def disk_size(path: Path) -> int:
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                total += (Path(root) / f).stat().st_size
            except OSError:
                pass
    return total


LABEL = {"ac1": "daily move predicts tomorrow's (autocorrelation, both versions)",
         "vr5": "moves pile up or cancel over 5 days (variance ratio, both versions)",
         "vr20": "moves pile up or cancel over 20 days (variance ratio, both versions)",
         "hurst": "wanders further or less far than chance (Hurst, both versions)",
         "ac1_session": "today's session predicts tomorrow's session",
         "ac1_gap": "today's gap predicts tomorrow's gap",
         "ac1_resid_gap": "the stock's own gap, market share removed, predicts the next (residual gap)",
         "gapfill": "big opening gaps get filled (gap-fill)"}
SHORT = {"ac1": "daily autocorrelation", "vr5": "5-day variance ratio", "vr20": "20-day variance ratio", "hurst": "Hurst",
         "ac1_session": "session autocorrelation", "ac1_gap": "gap autocorrelation", "ac1_resid_gap": "residual gap",
         "gapfill": "gap-fill"}
REVERSION_LOOKS = {"ac1": "below 0", "vr5": "below 1", "vr20": "below 1", "hurst": "below 0.5", "ac1_session": "below 0",
                   "ac1_gap": "below 0", "ac1_resid_gap": "below 0", "gapfill": "fills more than chance"}


def plain_rule(spec):
    rid = spec["rule_id"]
    if rid == "gapfill_fade_at_open":
        return "fade a big opening gap at the open toward yesterday's close, cash intraday"
    return rid.replace("_", " ")


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--force", action="store_true", help="re-freeze even if the rules hash differently")
    args = ap.parse_args()
    t0 = time.time()
    m20 = load("s20", "20_stock_screen.py")
    m21 = load("s21", "21_stock_null.py")
    print(f"[row 22] registered text {m20.registered_row_check(ROW22, 22)}")
    j21 = json.loads((RESULTS / "21_null.json").read_text())
    t20 = pd.read_csv(RESULTS / "20_personality_train.csv")
    ps = pd.DataFrame(j21["per_stock"])
    bars = j21["null_A_joint_permutation"]["bars"]
    M = j21["metrics"]

    # ---- selection, exactly as registered
    ranked = ps.sort_values(["composite", "strongest_margin_over_bar"], ascending=[False, False], kind="mergesort")
    top = ranked.head(TOP).copy()
    B = m20.build_panel(verbose=False)
    kept = B["kept"]
    assert kept == list(ps["symbol"]), "row 21's stock order differs from row 20's panel"
    rules, train = [], {}
    for rank, (_, r) in enumerate(top.iterrows(), 1):
        s = r["symbol"]
        row20 = t20.set_index("symbol").loc[s]
        metric = r["strongest_metric"]
        direction = "reversion" if r["strongest_score"] < 0 else "trend"
        beta = float(row20["beta_gap"])
        spec = rule_spec(metric, direction, beta)
        rules.append({"rank": rank, "nse_symbol_on_2021_12_31": s, "isin": row20["isin"], "eod2_file": row20["eod2_file"],
                      "chosen_by": {"strongest_metric": metric, "direction": direction},
                      "prices": PRICES, **spec,
                      "skip": "no trade on a day any price the rule needs is missing; a name stops trading on the date its "
                              "futures stop (row 23, from the per-date symbol list)"})
        j = kept.index(s)
        tr = rule_trades(m20, B, j, metric, direction, beta)
        first, last = pd.Timestamp(row20["first_train_day"]), pd.Timestamp(row20["last_train_day"])
        years = (last - first).days / 365.25
        train[s] = {"composite": int(r["composite"]), "direction": int(r["direction"]), "p_value": r["p_value"],
                    "beats_composite_bar": bool(r["beats_composite_bar"]), "metrics_beyond_bar": r["metrics_beyond_bar"],
                    "strongest_metric": metric, "strongest_score": r["strongest_score"],
                    "strongest_margin_over_bar": r["strongest_margin_over_bar"],
                    "scores": {m: r[f"score_{m}"] for m in M}, "bars_null_A": bars,
                    "raw": {k: (None if pd.isna(row20[k]) else float(row20[k])) for k in
                            ("ac1_cc", "ac1_oo", "vr5_cc", "vr5_oo", "vr20_cc", "vr20_oo", "hurst_cc", "hurst_oo",
                             "ac1_session", "ac1_gap", "ac1_resid_gap", "gapfill_rate", "beta_gap", "train_days")},
                    "gap_extension_rate": r["diag_gap_extension_rate"], "reflection_z": r["diag_reflection_z"],
                    "composite_without_gapfill": int(r["diag_composite_without_gapfill"]),
                    "composite_reflection_gapfill": int(r["diag_composite_reflection_gapfill"]),
                    "train_years": round(years, 2), "rule_on_train_in_sample": train_numbers(tr, years)}
        train[s]["_daily"] = tr["net"]
    h = rules_sha256(rules)
    print("\nthe five, as registered:")
    for x in rules:
        s = x["nse_symbol_on_2021_12_31"]
        print(f"  {x['rank']}. {s:11s} {x['chosen_by']['strongest_metric']:8s} {x['chosen_by']['direction']:9s} -> {x['rule_id']}; "
              f"TRAIN {train[s]['rule_on_train_in_sample']}")
    print(f"rules sha256 {h}")

    # ---- the five together: Sharpe-law inputs (TRAIN, in-sample)
    daily = pd.DataFrame({s: v.pop("_daily") for s, v in train.items()}).reindex(B["cal"]).fillna(0.0)
    traded = pd.DataFrame({s: daily[s] != 0 for s in daily})
    corr = daily.corr().to_numpy()
    mean_corr = float(corr[np.triu_indices(len(corr), 1)].mean())
    pooled = np.concatenate([daily.loc[traded[s], s].to_numpy() for s in daily])
    bets_year = sum(v["rule_on_train_in_sample"]["trades_per_year"] for v in train.values())
    book = daily.mean(axis=1)
    law = {"bets_per_year_all_five": round(bets_year, 1),
           "edge_per_bet_pct": round(float(pooled.mean() * 100), 4), "spread_per_bet_pct": round(float(pooled.std(ddof=1) * 100), 4),
           "edge_over_spread": round(float(pooled.mean() / pooled.std(ddof=1)), 4),
           "law_sharpe_if_independent": round(float(pooled.mean() / pooled.std(ddof=1) * np.sqrt(bets_year)), 2),
           "realised_sharpe_equal_weight_book": round(float(book.mean() / book.std(ddof=1) * np.sqrt(250)), 2),
           "mean_pairwise_correlation_of_daily_pnl": round(mean_corr, 3),
           "days_two_or_more_trade_share_of_trade_days": round(float((traded.sum(axis=1) >= 2).sum() / max((traded.sum(axis=1) >= 1).sum(), 1)), 3),
           "note": "in-sample; bets on the same day move together, so the independent-bets figure is a ceiling"}

    # ---- diagnostic (added after the first look at the TRAIN numbers; not part of the selection): the same fade on every
    # screened stock, split by how much its futures traded on 2021-12-31, to see where the profit lives
    fo = pd.read_csv(m20.FO_CSV).set_index("symbol")
    allf = []
    for jj, s in enumerate(kept):
        t = rule_trades(m20, B, jj, "gapfill", "reversion", 0.0)
        allf.append({"symbol": s, "mean_net_pct": t["net"].mean() * 100, "open_extreme": t["open_extreme"].mean(),
                     "turnover_lakh_2021_12_31": fo.loc[s, "value_lakh_all_expiries"],
                     "net_2015_2021": t.loc["2015":"2021", "net"].mean() * 100})
    allf = pd.DataFrame(allf)
    allf["liquidity third"] = pd.qcut(allf["turnover_lakh_2021_12_31"].rank(method="first"), 3,
                                      labels=["least traded third", "middle third", "most traded third"])
    fade_all = []
    for lab, g in allf.groupby("liquidity third", observed=True):
        fade_all.append({"group": str(lab), "stocks": int(len(g)), "median_net_pct_per_trade": round(float(g["mean_net_pct"].median()), 4),
                         "median_net_pct_2015_2021": round(float(g["net_2015_2021"].median()), 4),
                         "median_open_was_day_extreme_share": round(float(g["open_extreme"].median()), 4),
                         "stocks_positive_after_cost": int((g["mean_net_pct"] > 0).sum())})
    fade_all.append({"group": "all screened stocks", "stocks": int(len(allf)),
                     "median_net_pct_per_trade": round(float(allf["mean_net_pct"].median()), 4),
                     "median_net_pct_2015_2021": round(float(allf["net_2015_2021"].median()), 4),
                     "median_open_was_day_extreme_share": round(float(allf["open_extreme"].median()), 4),
                     "stocks_positive_after_cost": int((allf["mean_net_pct"] > 0).sum())})
    law["fade_on_every_screened_stock_train"] = fade_all
    law["fade_per_stock_train"] = {r.symbol: {"mean_net_pct": round(float(r.mean_net_pct), 4),
                                              "mean_net_pct_2015_2021": round(float(r.net_2015_2021), 4),
                                              "open_was_day_extreme_share": round(float(r.open_extreme), 4)}
                                   for r in allf.itertuples()}
    for x in fade_all:
        print(x)

    if not args.save:
        print(json.dumps(law, indent=1))
        print("[not saved] run with --save to freeze, fetch lot sizes once, and write the report")
        return

    # ---- freeze (hash first), then request (b)
    frozen_at, sizing, first_write = datetime.now().astimezone().isoformat(timespec="seconds"), None, True
    if OUT_JSON.exists():
        old = json.loads(OUT_JSON.read_text())
        if old["rules_sha256"] != h and not args.force:
            raise SystemExit(f"the frozen rules on disk hash {old['rules_sha256']}, these hash {h}; refusing (use --force)")
        if old["rules_sha256"] == h:
            frozen_at, sizing, first_write = old["frozen_at"], old.get("sizing_facts"), False
            print(f"[freeze] rules unchanged; keeping the original freeze time {frozen_at} and its sizing facts")
    doc = {"row": 22, "frozen_at": frozen_at, "hash_algorithm": "sha256", "rules_sha256": h,
           "hash_covers": "the 'rules' list only, serialised as json.dumps(rules, sort_keys=True, separators=(',', ':'), "
                          "ensure_ascii=True) and encoded as ASCII (rules_sha256() in 22_freeze_rules.py)",
           "verify": "load 22_freeze_rules.py with importlib and call verify('results/22_frozen_rules.json'); it raises "
                     "unless the rules block hashes to rules_sha256",
           "registered_text": ROW22, "registered_text_check": m20.registered_row_check(ROW22, 22),
           "selection": {"method": "null A composite, highest first; ties by the largest |score| - bar; top five whether "
                                   "or not they clear the composite bar",
                         "composite_bar_null_A": j21["null_A_joint_permutation"]["composite_bar"],
                         "ranking_top_12": [{"symbol": r["symbol"], "composite": int(r["composite"]),
                                             "largest_margin_over_bar": round(r["strongest_margin_over_bar"], 4),
                                             "strongest_metric": r["strongest_metric"]} for _, r in ranked.head(12).iterrows()]},
           "rules": rules, "train_numbers": train, "five_together_train": law,
           "notes": ["All five frozen rules are the same rule type, the gap-fill fade, because gap-fill is each stock's "
                     "strongest metric; its registered null is too easy (row 21 diagnostics D1-D3), which inflates every "
                     "gap-fill z. The selection was not changed: the holdout tests what the registered procedure picked.",
                     "Fill assumption: a limit at yesterday's close is counted filled when the day's range reaches it, "
                     "optimistic when the low (high) equals it exactly; the share of such fills is in the TRAIN numbers.",
                     "eod2 leaves demergers and some special payouts unadjusted (ADANIENT 2015, STAR 2013 and TATACHEM "
                     "2020 were caught in TRAIN), so the holdout loader should run the same +100% / -50% check on its window.",
                     "The open is NSE's official open and the close its official close (a 30-minute average); a live "
                     "order fills at neither exactly."],
           "sizing_facts": sizing if sizing else "pending request (b)"}
    OUT_JSON.write_text(json.dumps(doc, indent=1))
    verify(OUT_JSON)
    print(f"[freeze] wrote {OUT_JSON.name} at {frozen_at}; hash verified")

    if first_write:
        a_time = pd.read_csv(m20.FO_CSV)["fetched"].iloc[0]
        print(f"[nse] request (b): {LOT_URL} (request (a) was made on {a_time}, well over 60 s ago)")
        names = [t20.set_index("symbol").loc[x["nse_symbol_on_2021_12_31"], "eod2_symbol"] for x in rules]
        got = fetch_lots(m20, names)
        fo = pd.read_csv(m20.FO_CSV).set_index("symbol")
        per = []
        for x, cur in zip(rules, names):
            s = x["nse_symbol_on_2021_12_31"]
            cv21 = float(fo.loc[s, "value_per_contract_rs"])
            fut21 = float(fo.loc[s, "near_close"])
            lot = got["lots"].get(cur, {}).get("lot")
            per.append({"symbol": s, "symbol_in_lot_file": cur, "lot_today": lot, "lot_month": got["lots"].get(cur, {}).get("month"),
                        "implied_lot_2021_12_31": int(fo.loc[s, "implied_lot"]), "contract_value_2021_12_31_rs": round(cv21),
                        "futures_close_2021_12_31": fut21,
                        "lot_today_x_2021_price_rs": (round(lot * fut21) if lot else None),
                        "margin_at_13pct_of_2021_value_rs": round(cv21 * MARGIN_PCT / 100),
                        "cash_position_rs": CASH_POSITION,
                        "shares_for_rs_2_lakh_at_2021_price": int(CASH_POSITION // fut21)})
        margins = sorted(p["margin_at_13pct_of_2021_value_rs"] for p in per)
        fit = int((np.cumsum(margins) <= CAPITAL).sum())
        sizing = {"request_b": got["log"], "lot_file_note": got["note"], "first_month_column": got["month"], "per_name": per,
                  "futures_names_carried_at_once_one_lot_each": fit,
                  "futures_margin_assumption": f"{MARGIN_PCT:.0f}% of contract value (mclib.MARGIN_PCT, a NIFTY figure; not a SPAN run; "
                                               "single-stock margins are set per stock and are likely higher)",
                  "cash_intraday_names_carried_at_once": TOP,
                  "cash_intraday_assumption": "no leverage: The test capital split Rs 2 lakh a name; cash has no lot, so any share count works",
                  "why_no_2026_contract_value": "a 2026 contract value needs a 2026 price, which these three scripts may not read"}
        doc["sizing_facts"] = sizing
        OUT_JSON.write_text(json.dumps(doc, indent=1))
        verify(OUT_JSON)
        print(f"[freeze] sizing facts added; hash unchanged and verified. lot file: {got['note']}; log {got['log']}")

    write_report(m20, m21, t20, j21, doc)
    print(f"[done] {time.time() - t0:.1f} s")


# ----------------------------------------------------------------------------- the report
def write_report(m20, m21, t20, j21, doc):
    A, Bn = j21["null_A_joint_permutation"], j21["null_B_block_20_days"]
    D = j21["diagnostics_added_after_the_run"]
    ps = pd.DataFrame(j21["per_stock"]).set_index("symbol")
    M = j21["metrics"]
    bars = A["bars"]
    n_all, n_kept = len(t20), int((t20["status"] == "kept").sum())
    beat = j21["result"]["stocks_beating_composite_bar"]
    rules, train, law, sz = doc["rules"], doc["train_numbers"], doc["five_together_train"], doc["sizing_facts"]
    names = [x["nse_symbol_on_2021_12_31"] for x in rules]
    same_rule = len({x["rule_id"] for x in rules}) == 1
    yes = len(beat) > 0
    d = Doc()

    # ---- the answer
    if same_rule and rules[0]["rule_id"] == "gapfill_fade_at_open":
        rule_txt = "all with the gap-fill fade at the open, cash intraday"
    elif same_rule:
        rule_txt = f"all with the same rule: {plain_rule(rules[0])}"
    else:
        rule_txt = "; ".join(f"{x['nse_symbol_on_2021_12_31']} {plain_rule(x)}" for x in rules)
    d.raw(f"Does any F&O stock show a personality that beats luck in 2010-2021? {'YES' if yes else 'NO'}. {len(beat)} of {n_kept} "
          f"stocks clear the null bar. Frozen: {', '.join(names)}, {rule_txt}.")
    d.raw()
    d.para("The design expected little, because F&O eligibility selects the most liquid stocks, which is exactly where the "
           "documented short-term reversal is weakest.")
    d1, d2, d3 = D["D1_reflection_check"], D["D2_without_gapfill"], D["D3_reflection_null_for_gapfill"]
    robust = sorted(set(beat) & set(d2["stocks_beating"]) & set(d3["stocks_beating"]))
    tn = [train[s]["rule_on_train_in_sample"] for s in names]
    d.para(f"What was tested. The {n_all} stocks with NSE futures on 2021-12-31 were looked up in eod2's daily prices; {n_kept} "
           "had clean prices for at least 1,500 days of 2010-2021. Each got eight scores: does today's move predict tomorrow's "
           "(autocorrelation), do moves pile up or cancel over 5 and 20 days (variance ratio), does the price wander more or less "
           "than chance (Hurst), do big opening gaps fill, and does a stock's own overnight move, the market's share taken out, "
           "repeat (the residual gap).")
    d.para(f"What happened. Luck was measured by the null: the dates shuffled 300 times, all stocks together, which keeps each "
           f"day's market move and wipes out memory. {len(beat)} stocks have two or more scores beyond luck's bar pointing the "
           f"same way (the composite), all to reversion, which luck managed in "
           f"{int(round(A['share_of_reps_best_composite_at_least']['2'] * 300))} of 300 shuffles. But all {len(beat)} lean on "
           f"gap-fill, whose luck test was too easy: it passed {d1['stocks_registered_gapfill_beyond_bar']} stocks. Leaving it "
           f"out, {len(d2['stocks_beating'])} still clear, and {', '.join(robust)} clear every way.")
    d.para(f"The catch. All five frozen names got the gap-fill rule, because its inflated score outranked the rest. In TRAIN "
           f"the fade made {min(t['mean_net_pct'] for t in tn):+.2f}% to {max(t['mean_net_pct'] for t in tn):+.2f}% a trade after "
           "cost with four winners in five: too good to be true. Most of it sits in the official opening price, often a price "
           "that never traded again that day, and the holdout reads the same kind of price, so a pass there would not prove the "
           "money can be collected.")
    h = ps.loc[FOCUS]
    hr = t20.set_index("symbol").loc[FOCUS]
    rank_order = ps.sort_values(["composite", "strongest_margin_over_bar"], ascending=[False, False], kind="mergesort").index
    d.para(f"HDFCBANK, the owner's example, shows no personality: going sideways for years is not the same as springing back. "
           f"None of its seven honest scores clears its bar. The only one that does is the broken gap-fill, and the fair check "
           f"says the opposite: after a big gap it carried on further ({h['diag_gap_extension_rate'] * 100:.0f}% of the time) "
           f"more often than it came back to yesterday's close ({h['gapfill_rate'] * 100:.0f}%). It ranks "
           f"{list(rank_order).index(FOCUS) + 1} of {n_kept}.")
    d.para("Nothing after 2021-12-31 has been looked at: every price loader stops reading at that date and asserts it. The only "
           "later facts used are symbol renames, to find each file, and today's lot sizes, read after the freeze. The holdout "
           f"(row 23) grades these five frozen rules on 2022-01-01 to 2026-05-15 next; the frozen file's hash is {doc['rules_sha256'][:16]}.")

    d.h("Steps 20-22 - the stock personality screen: universe, scores, the luck bar, and five frozen rules (TRAIN 2010-2021)", 1)
    d.para("Terms are explained in plain words in GLOSSARY.md (project root); the new ones are defined below at first use.")

    d.h("Words used in this file")
    words = [("F&O stock", "a stock with futures and options on NSE. On 2021-12-31 there were 197."),
             ("TRAIN / holdout", "TRAIN is 2010-2021, where everything here was measured; the holdout is 2022-01-01 to 2026-05-15, not yet read."),
             ("gap / session", "the gap is today's open against yesterday's close (overnight); the session is today's close against today's open."),
             ("close-to-close / open-to-open", "a day's move measured between two closes, or between two opens."),
             ("autocorrelation", "whether today's move predicts tomorrow's, from -1 to +1. Below 0 means moves tend to reverse (reversion), above 0 that they continue (trend)."),
             ("variance ratio", "how big 5- or 20-day moves are against what the daily moves predict. Below 1: moves cancel out (reversion); above 1: they pile up (trend)."),
             ("Hurst", "how fast the price wanders away from where it was over weeks and months. 0.5 is a random walk; below it drifts back (reversion), above it keeps going (trend)."),
             ("beta", "how much of the market's overnight move a stock copies: 1.04 means 1.04% when NIFTY gaps 1%."),
             ("residual", "what is left of a stock's gap after taking out beta times NIFTY's gap: the stock's own overnight news."),
             ("z", "how many luck-wobbles a score sits from zero. Here negative always means reversion and positive trend."),
             ("null", "what luck alone produces: the same data with its memory destroyed by shuffling the dates. Here 300 shuffles."),
             ("bar", "the 95th percentile of luck: the strongest score luck produced across all stocks, beaten in only 5 of 100 shuffles."),
             ("composite", "how many of a stock's eight scores clear their bars, all pointing the same way; 0 if they point both ways (mixed).")]
    for w, t in words:
        d.para(f"**{w}**: {t}")

    d.h("The registered rows, printed as written")
    checks = [m20.registered_row_check(t, n) for t, n in ((m20.ROW20, 20), (m21.ROW21, 21), (ROW22, 22))]
    ctxt = ("The copy held inside each of the three scripts matches the roadmap word for word." if all(c == "matches the roadmap" for c in checks)
            else "Check against the roadmap: " + "; ".join(f"row {n} {c}" for n, c in zip((20, 21, 22), checks)) + ".")
    d.para(f"Rows 20, 21 and 22 of research/roadmap.md, amended 2026-10-01 before any data was read. {ctxt}")
    d.code("\n\n".join(wrap_row(t) for t in (m20.ROW20, m21.ROW21, ROW22)))

    d.h("The data, and what was read from NSE")
    eod2 = m20.EOD2
    size_gb = disk_size(eod2) / 1e9
    header = (eod2 / "daily" / "hdfcbank.csv").open().readline().strip()
    free_gb = shutil.disk_usage(ROOT).free / 1e9
    d.para(f"eod2_data was cloned from GitHub (BennyThadikaran/eod2_data, depth 1), not from NSE: {size_gb:.2f} GB on disk with "
           f"its git folder (GitHub's 1.3 GB includes the history a depth-1 clone skips), "
           f"{len(list((eod2 / 'daily').glob('*.csv'))):,} daily files. Free disk when this report was written: {free_gb:.1f} GB. "
           f"Every file carries {header.replace(',', ', ')}.")
    d.para("There is no last-traded price, only NSE's official close, a 30-minute average. So the one score that needed it, "
           "'does today's residual session predict tomorrow's residual gap', is dropped: both sides share that close with "
           "opposite signs, so any error in it pushes the answer towards a false reversal.")
    fo = pd.read_csv(m20.FO_CSV)
    blog = sz.get("request_b", []) if isinstance(sz, dict) else []
    btxt = "; ".join(f"{b['time']} HTTP {b.get('http', b.get('error'))}" for b in blog) if blog else "not made"
    d.para(f"Two NSE requests were made, as allowed, never in a retry loop. (a) The F&O bhavcopy for 2021-12-31, NSE's end-of-day "
           f"file (legacy URL, file 45's user agent and cookie visit), fetched {fo['fetched'].iloc[0]}: {len(fo)} stocks with "
           f"futures, saved as data/fo_stocks_2021-12-31.csv. (b) The current lot-size file, after the freeze: {btxt}.")
    d.para("NIFTY's gaps and the betas come from data/NIFTY 50_day.csv through the same date-clipped loader. NIFTY's own open "
           "in 2010 sits almost on the previous close, so in 2010 a stock's residual gap is close to its raw gap.")

    st = t20["status"].fillna("")
    ren = t20[(st == "kept") & t20["match"].str.startswith("renamed")]
    miss = t20[st == "missing"]
    spl = t20[st == "excluded: split check"]
    short = t20[st.str.startswith("excluded: fewer")]
    why = {"HDFC": "merged into HDFC Bank, 2023", "MINDTREE": "merged into LTI, 2022"}
    miss_txt = "; ".join(f"{r.symbol} ({why.get(r.symbol, 'its ISIN history ends ' + str(r.isin_history_ends))})"
                         for r in miss.itertuples())
    spl_txt = "; ".join(f"{r.symbol} {r.split_check_detail.split(';')[0]}" for r in spl.itertuples())
    uni = pd.DataFrame([
        {"what happened to the stock": "screened (kept)", "stocks": n_kept,
         "which, or why": f"{len(ren)} of them found under a later name through eod2's ISIN history, e.g. "
                          + ", ".join(f"{r.symbol} in {r.eod2_file}" for r in ren.head(4).itertuples())},
        {"what happened to the stock": "no eod2 file", "stocks": len(miss), "which, or why": miss_txt},
        {"what happened to the stock": "dropped: a split-sized one-day move", "stocks": len(spl), "which, or why": spl_txt},
        {"what happened to the stock": "dropped: fewer than 1,500 TRAIN days", "stocks": len(short),
         "which, or why": f"listed after about 2015, e.g. {', '.join(short['symbol'].head(6))}; closest ALKEM and LALPATHLAB at 1,485"},
        {"what happened to the stock": "all stocks with futures on 2021-12-31", "stocks": n_all, "which, or why": ""}])
    d.para("One row is one outcome for the stocks that had futures on 2021-12-31.")
    d.table(uni)
    d.para(f"What this table says: {of(n_kept, n_all)} stocks are screened. The three with no file are companies that ceased to "
           "exist after 2021, so even this list keeps a little survivorship (only names that survived to be in eod2 are here).")
    r = t20["price_ratio_2021_12_31"].dropna()
    near = int(((r - 1).abs() < 0.02).sum())
    factors = np.array([6 / 5, 5 / 4, 4 / 3, 3 / 2, 2, 9 / 4, 3, 4, 5, 10, 20])
    on_factor = int(sum(np.min(np.abs(v / factors - 1)) < 0.02 for v in r if abs(v - 1) >= 0.02))
    odd = len(r) - near - on_factor
    floor = t20[(st == "kept") & t20["price_floor_years"].notna()]
    d.para(f"Worth noticing: every match was checked by the ratio of the 2021-12-31 futures close to eod2's close that day. "
           f"{near} of {len(r)} sit within 2% of 1 (the futures premium); {on_factor} sit within 2% of a split or bonus factor "
           f"from after 2021 (6/5, 5/4, 4/3, 3/2, 2, 9/4, 3, 4, 5, 10 or 20); {odd} fit neither"
           + (", so every file is the right company." if odd == 0 else ", and those need a look."))
    d.para(f"House hygiene from rows 34 and 37: stock-years whose median adjusted close is under Rs 10 are blanked, because "
           f"prices rounded to Rs 0.01 manufacture reversal ({len(floor)} kept stocks affected: "
           f"{', '.join(f'{x.symbol} {x.price_floor_years}' for x in floor.itertuples())}). "
           f"Days with the open exactly on the previous close: median {t20.loc[st == 'kept', 'zero_gap_share'].median() * 100:.1f}% of days.")

    # ---- the bars
    d.h("The luck bar for each score")
    rows = []
    for m in M:
        sc = ps[f"score_{m}"]
        rows.append({"score": LABEL[m], "reversion looks like": REVERSION_LOOKS[m], "luck's bar": round(bars[m], 2),
                     "stocks beyond it, reversion": int(((sc < 0) & (sc.abs() > bars[m])).sum()),
                     "stocks beyond it, trend": int(((sc > 0) & (sc.abs() > bars[m])).sum()),
                     "bar in the 20-day-block shuffle": round(Bn["bars"][m], 2)})
    d.para(f"One row is one score. Luck's bar is in z units: a stock clears when its score is further from zero than this. For "
           f"the four 'both versions' scores the weaker of the close-to-close and open-to-open z counts, and only if they agree.")
    d.table(pd.DataFrame(rows))
    d.para(f"What this table says: gap-fill clears in {d1['stocks_registered_gapfill_beyond_bar']} of {n_kept} stocks, every other "
           f"score in at most {max(x['stocks beyond it, reversion'] + x['stocks beyond it, trend'] for x in rows[:-1])}; the "
           "residual gap is the broadest real effect, and it points to trend.")
    bb = j21["result"]["stocks_beating_composite_bar_block_null"]
    bb_txt = "; ".join(f"{s} ({', '.join(SHORT[m] for m in M if abs(ps.loc[s, f'score_{m}']) > Bn['bars'][m])})" for s in bb)
    d.para("Worth noticing: the 20-day-block shuffle keeps 19 of every 20 neighbouring days together, so for the 1-day and 5-day "
           "scores its bar sits on the real values by construction; it is a fair second test only for the 20-day variance ratio "
           f"and Hurst. Under its bars {len(bb)} stock clears: {bb_txt or 'none'}.")

    # ---- the stocks that clear
    d.h("The stocks that beat luck")
    cl = ps.loc[ps["beats_composite_bar"]].sort_values(["composite", "strongest_margin_over_bar"], ascending=[False, False])
    rows = []
    for s, x in cl.iterrows():
        rows.append({"stock": s, "scores clearing their bar": ", ".join(SHORT[m] for m in x["metrics_beyond_bar"]),
                     "composite": int(x["composite"]), "luck reaches it (p)": f"{x['p_value']:.3f}",
                     "gap-fill: filled / carried on": f"{x['gapfill_rate'] * 100:.0f}% / {x['diag_gap_extension_rate'] * 100:.0f}%",
                     "composite without gap-fill": int(x["diag_composite_without_gapfill"]),
                     "with the fair gap-fill test": int(x["diag_composite_reflection_gapfill"]),
                     "frozen": "yes" if s in names else ""})
    d.para(f"One row is one of the {len(beat)} stocks whose composite beats luck's composite bar of {A['composite_bar']}. The last "
           "three columns come from checks added after the run; they do not change the grade or the choice.")
    d.table(pd.DataFrame(rows))
    d.para(f"What this table says: all {len(beat)} point to reversion and all need gap-fill; {len(robust)} of them, "
           f"{', '.join(robust)}, still clear with gap-fill left out and with the fair test.")
    d.para(f"Worth noticing: because the broken gap-fill hands almost every stock one point, a composite of 2 needed only one other "
           f"score beyond its bar, which luck produced somewhere among {n_kept} stocks in "
           f"{int(round(d2['best_composite_share_at_least']['1'] * 100))}% of shuffles, not 5%. That is the size of the overstatement.")
    tr_only = [s for s in d2["stocks_beating"] if s not in beat]
    d.para(f"Also worth noticing: the residual gap points to trend beyond its bar in "
           f"{int(((ps['score_ac1_resid_gap'] > 0) & (ps['score_ac1_resid_gap'].abs() > bars['ac1_resid_gap'])).sum())} stocks, "
           f"the broadest stock-level effect here, but the sign rule scores them 0 because gap-fill votes reversion. Without "
           f"gap-fill, {', '.join(tr_only)} clear on trend.")

    # ---- the five frozen rules
    d.h("The five frozen rules, and what they did in TRAIN")
    rows = []
    for x in rules:
        s = x["nse_symbol_on_2021_12_31"]
        t = train[s]["rule_on_train_in_sample"]
        rows.append({"stock": s, "chosen by": f"{SHORT[x['chosen_by']['strongest_metric']]} ({x['chosen_by']['direction']})",
                     "rule": plain_rule(x), "trades a year": t["trades_per_year"],
                     "reached yesterday's close": f"{t.get('fill_rate', float('nan')) * 100:.0f}%",
                     "trades that made money": of(t["won_after_cost"], t["trades"]),
                     "profit per trade after cost, %": f"{t['mean_net_pct']:+.3f}", "t-stat": t["t_stat_net"],
                     "worst trade, %": f"{t['worst_trade_pct']:+.2f}"})
    d.para(f"One row is one frozen rule run on its own stock over TRAIN, after the cash intraday cost of "
           f"{CASH_COST['round_trip_pct_of_value']:.4f}% a round trip. These are in-sample figures on the data that chose the "
           "stock, so they flatter; they are here for the holdout to reproduce before it reads 2022.")
    d.table(pd.DataFrame(rows))
    tbest = max(rules, key=lambda x: train[x["nse_symbol_on_2021_12_31"]]["rule_on_train_in_sample"]["mean_net_pct"])
    tb = train[tbest["nse_symbol_on_2021_12_31"]]["rule_on_train_in_sample"]
    d.para(f"What this table says: in TRAIN the fade made money after cost on "
           f"{sum(train[s]['rule_on_train_in_sample']['mean_net_pct'] > 0 for s in names)} of 5 stocks; the best, "
           f"{tbest['nse_symbol_on_2021_12_31']}, kept {tb['mean_net_pct']:+.3f}% a trade (about Rs {tb['rs_per_trade_at_rs_2_lakh']:,} on a "
           "Rs 2 lakh position).")
    fx = [train[s]["rule_on_train_in_sample"].get("fills_touching_exactly", 0) for s in names]
    d.para(f"Worth noticing: the fill is counted when the day's range reaches yesterday's close; between "
           f"{min(fx) * 100:.0f}% and {max(fx) * 100:.0f}% of the counted fills touched it exactly, where a real limit order may "
           "not have filled, so the TRAIN figure is a ceiling on that side too.")
    d.para(f"Every parameter is in results/22_frozen_rules.json: signal, threshold (half the standard deviation of the previous "
           f"20 days' gaps), entry at the official open, target at yesterday's official close, exit at the official close, no "
           f"stop, cost function. Frozen {doc['frozen_at']}, SHA-256 of the rules block {doc['rules_sha256']}.")

    # ---- why the TRAIN profit is too good
    if all(x["rule_id"] == "gapfill_fade_at_open" for x in rules):
        d.h("Why the TRAIN profit is too good to take at face value")
        rows = []
        for s in names:
            t = train[s]["rule_on_train_in_sample"]
            rows.append({"stock": s, "profit per trade after cost, 2010-2014, %": f"{t['mean_net_pct_2010_2014']:+.3f}",
                         "profit per trade after cost, 2015-2021, %": f"{t['mean_net_pct_2015_2021']:+.3f}",
                         "open was the day's extreme, 2010-2014": f"{t['open_was_day_extreme_share_2010_2014'] * 100:.0f}%",
                         "open was the day's extreme, 2015-2021": f"{t['open_was_day_extreme_share_2015_2021'] * 100:.0f}%"})
        d.para("A t-stat of 8 to 18 and four winners in five on a rule this simple, in liquid stocks, would be one of the best "
               "trades anywhere, so it was checked. One row is one frozen stock; 'the open was the day's extreme' means the "
               "official open was the day's high after a gap up (low after a gap down), a price that never traded again that day.")
        d.table(pd.DataFrame(rows))
        d.para("What this table says: the profit was largest in 2010-2014, when the open was most often the day's extreme, and "
               "shrank in 2015-2021 as that share fell. The profit lives in the opening print.")
        fa = {x["group"]: x for x in law["fade_on_every_screened_stock_train"]}
        pst = law.get("fade_per_stock_train", {})
        liq = [s for s in ("RELIANCE", "INFY", "HDFCBANK", "TCS") if s in pst]
        d.para(f"Across all {fa['all screened stocks']['stocks']} screened stocks the same fade shows a TRAIN profit after cost "
               f"in {fa['all screened stocks']['stocks_positive_after_cost']}: a median "
               f"{fa['least traded third']['median_net_pct_per_trade']:+.3f}% a trade in the third whose futures traded least on "
               f"2021-12-31, {fa['most traded third']['median_net_pct_per_trade']:+.3f}% in the most traded third; "
               + ", ".join(f"{s} {pst[s]['mean_net_pct']:+.3f}%" for s in liq) + ".")
        d.para("This is file 34's lesson again: a rule that trades at a single stock's opening print shows a big t-stat for as "
               "long as that print stays noisy. The open here is the pre-open auction price, which an order placed in the "
               "auction does get; whether a Rs 2 lakh order gets it without moving it is what daily prices cannot say.")

    # ---- HDFCBANK on every score
    d.h("Where HDFCBANK sits on every score")
    rows = []
    rawname = {"ac1": ("ac1_cc", "ac1_oo"), "vr5": ("vr5_cc", "vr5_oo"), "vr20": ("vr20_cc", "vr20_oo"),
               "hurst": ("hurst_cc", "hurst_oo"), "ac1_session": ("ac1_session", None), "ac1_gap": ("ac1_gap", None),
               "ac1_resid_gap": ("ac1_resid_gap", None), "gapfill": ("gapfill_rate", None)}
    for m in M:
        c1, c2 = rawname[m]
        sc = ps[f"score_{m}"]
        rank = int((sc < h[f"score_{m}"]).sum()) + 1
        v1 = f"{hr[c1]:.3f}"
        v2 = f"{hr[c2]:.3f}" if c2 else ("carried on " + f"{h['diag_gap_extension_rate']:.3f}" if m == "gapfill" else "")
        rows.append({"score": SHORT[m], "close-to-close value": v1, "open-to-open value": v2,
                     "score in z": f"{h[f'score_{m}']:+.2f}", "luck's bar": f"{bars[m]:.2f}",
                     "rank of 165 (1 = most reversion)": rank,
                     "clears": "yes (broken test)" if (m == "gapfill" and abs(h[f"score_{m}"]) > bars[m]) else
                               ("yes" if abs(h[f"score_{m}"]) > bars[m] else "no")})
    d.para("One row is one score for HDFCBANK. For the single-series scores the value column holds that one series; for "
           "gap-fill it holds the share of big gaps filled and, beside it, the share that carried on instead.")
    d.table(pd.DataFrame(rows))
    d.para(f"What this table says: the daily score is zeroed because its two versions disagree (close-to-close "
           f"{hr['ac1_cc']:+.3f}, open-to-open {hr['ac1_oo']:+.3f}); the 5-day, 20-day and Hurst scores lean to reversion but "
           "sit well inside luck's bar; gap-fill is the only one that clears, and that is the broken test.")

    # ---- the test capital
    d.h("What the test capital can carry, and how many bets a year")
    if isinstance(sz, dict):
        rows = [{"stock": p["symbol"], "lot today (NSE file)": p["lot_today"] if p["lot_today"] else "not found",
                 "lot on 2021-12-31": p["implied_lot_2021_12_31"],
                 "contract value on 2021-12-31, Rs": f"{p['contract_value_2021_12_31_rs']:,}",
                 "futures margin at 13% (2021 value), Rs": f"{p['margin_at_13pct_of_2021_value_rs']:,}",
                 "cash intraday position, Rs": f"{int(p['cash_position_rs']):,}"} for p in sz["per_name"]]
        d.para("One row is one frozen name. The 2021 lot and contract value come from that day's bhavcopy (traded value divided by "
               "contracts); today's lot comes from NSE's lot-size file. A 2026 contract value needs a 2026 price, which this "
               "stage may not read.")
        d.table(pd.DataFrame(rows))
        d.para(f"What this table says: the frozen rules trade cash intraday, which has no lot, so the test capital carries all "
               f"{sz['cash_intraday_names_carried_at_once']} at once at Rs 2 lakh each without leverage. In futures, one lot of "
               f"each at 13% margin, {sz['futures_names_carried_at_once_one_lot_each']} of 5 fit.")
        d.para("The 13% is the project's NIFTY margin, not a SPAN run; single-stock margins are set per stock and are likely higher, "
               "so the futures count is a ceiling.")
    else:
        d.para("The lot-size file was not fetched, so the sizing table is missing; the 2021 contract values are in "
               "data/fo_stocks_2021-12-31.csv.")
    d.para(f"The Sharpe-law inputs (TRAIN, in-sample): the five rules together make about {law['bets_per_year_all_five']:.0f} bets a "
           f"year, each keeping {law['edge_per_bet_pct']:+.3f}% on a {law['spread_per_bet_pct']:.2f}% wobble. If the bets were "
           f"independent that would promise a Sharpe of {law['law_sharpe_if_independent']:.2f} (return over its wobble, a year).")
    d.para(f"They are not independent: {law['days_two_or_more_trade_share_of_trade_days'] * 100:.0f}% of trading days with a "
           f"bet have two or more of the five betting at once, because big gaps come on market-wide news. The equal-weight book "
           f"actually shows a Sharpe of {law['realised_sharpe_equal_weight_book']:.2f} in TRAIN, in-sample and on the opening "
           "print. Many bets a year is the structural reason a stock screen could work where the index rows could not.")

    # ---- holdout
    d.h("What the holdout (row 23) must do")
    d.para("Call verify() from 22_freeze_rules.py first; it refuses unless the rules block hashes to the frozen value. Read the "
           "prices from each rule's eod2_file, run the same +100% / -50% check on the holdout window (eod2 leaves demergers "
           "unadjusted), and stop a name on the date its futures stop.")
    d.para("Reproduce the TRAIN numbers in results/22_frozen_rules.json before reading 2022. Grade on row 23's gate: profit after "
           "cost above zero with t above 2.6, at least 50 trades, and positive at the risk-managed size on the test capital.")
    d.para("What to expect: the holdout reads the same kind of opening print, so the fade may well still show a profit on paper, "
           "nearer TRAIN's later years than its early ones. A pass would not show the money can be collected; the test that "
           "can is row 24's live log of the auction price against the first trades after it.")

    d.h("The three things to take away")
    d.para(f"1. {'YES' if yes else 'NO'} on the registered rule: {len(beat)} of {n_kept} F&O stocks beat luck's bar in 2010-2021, "
           f"all leaning to reversion. But the registered gap-fill test was too easy and props up all {len(beat)}; with it fixed "
           f"or left out, {len(robust)} survive every way: {', '.join(robust)}.")
    d.para(f"2. The frozen five are {', '.join(names)}, all with the gap-fill fade at the open, cash intraday, because the "
           "inflated gap-fill score outranked everything. For these five the fair check agrees their gaps really do come back, "
           "so the rule is not an empty artefact; the holdout will say whether it pays.")
    d.para(f"3. HDFCBANK has no personality: sideways is not springy. The broadest real stock-level effect is the opposite of the "
           f"owner's hunch, a trend in the residual gap of {int(((ps['score_ac1_resid_gap'] > 0) & (ps['score_ac1_resid_gap'].abs() > bars['ac1_resid_gap'])).sum())} "
           "stocks, a lead for a separately registered test, not for these five.")

    REPORT.write_text("\n".join(d.lines).rstrip() + "\n")
    probs = check_markdown(REPORT)
    print(f"[report] wrote {REPORT.name}; markdown check: {'ok' if not probs else '; '.join(probs)}")


if __name__ == "__main__":
    main()
