"""
Step 23b - stock screen stage 2B: grade FREEZE C (roadmap row 59) on the holdout, 2022-01-01 to 2026-05-15, data
none of its rules has seen. Freeze B (row 58) holds freeze A's five names with identical rules, so its holdout is
row 23's and is graded by the freeze-A report; this script only checks that the two files' rules are the same.

ROADMAP ROWS 23, 58 AND 59, AS THEY STOOD BEFORE ANY HOLDOUT DATA WAS READ (printed in the report as written; held
below as ROW23, ROW58, ROW59 and checked against research/roadmap.md on every run)

THE RULE OF THIS STEP (fixed in this header before the holdout was loaded; printed in the report as written)
    order      (1) verify freeze C and freeze B with 22_freeze_rules.verify, loaded through importlib, and stop unless
               each stored hash is the registered one (C 1988d790..., B b94c1bfe...); freeze A is verified too, for
               the B-equals-A check (the two files' rules compared with rank ignored). (2) rebuild row 20's TRAIN panel
               (20_stock_screen.build_panel, still clipped at 2021-12-31) and reproduce freeze C's TRAIN numbers with
               this script's own trade function; stop if they differ. (3) with --save, write the report's first
               version, holding this block, to results/23b_stock_holdout.md. Only then is the date clip lifted.
    holdout    a trade is labelled by the day it exits, as 22_freeze_rules.rule_trades labels TRAIN trades. The
               holdout is every trade that exits at an official open from 2022-01-03 to 2026-05-15: the first enters
               at the 2021-12-31 close (TRAIN's last trade exited at the 2021-12-31 open), the last enters at the
               2026-05-14 close. The trade entered at the 2026-05-15 close is the forward ledger's first.
    data       a second copy of 20_stock_screen.py is loaded with its clip CUT moved to 2026-05-15 and its start kept
               at 2010-01-01, and its own load_nifty and load_stock build the holdout: the same hygiene (zero-volume,
               non-positive and out-of-range days blanked; stock-years with a median close below Rs 10 blanked),
               NIFTY 50's trading days from data/NIFTY 50_day.csv as the calendar, no carry-forward. The 2010-2021
               part of every array must equal the TRAIN panel's exactly, which shows the lifted loader is the same
               loader. The unclipped build_panel is never called, no beta is re-estimated, and the 1,500-day minimum
               (a TRAIN rule) is not applied.
    split check  row 20's check (a close-to-close, open-to-open or gap move above +100% or below -50%) on the
               holdout days. For the placebo a flagged day's gap is blanked: no trade exits at that open and no
               signal is read that day. For a frozen name the grade keeps the rule as frozen (it has no such filter)
               and the report shows the result without the flagged day beside it.
    rule       freeze C exactly: signal = sign of today's residual gap ln(O_t / C_t-1) - beta x NIFTY's
               ln(O_t / C_t-1), beta the frozen 6-decimal value; at today's official close go WITH the signal; exit at
               the next official open; no trade at exactly 0 or when a price the rule needs is missing. eod2's cash
               prices stand in for the futures. Cost: costs.futures_round_trip on each trade's contract value (the
               frozen 2021-12-31 lot times the entry price; at the discount broker the charge is proportional, 0.0568%). Hedged
               second column: minus beta x NIFTY's close-to-open return over the same night, paying futures cost on
               1 + beta.
    survivorship  data/options/fo_stock_symbols_by_date.csv (date, symbol). Only dates present in the file count
               (the pre-expiry days from 2019-02-13 to 2024-06-19 have no rows, so absence there means nothing) and
               the last known status is carried forward. A stock is matched by every symbol of its ISIN's history in
               eod2's isin_symbol_map.json within 30 days of that symbol's dates, so a rename is not an exit. It takes
               no new trade from the first present date it is absent, or after its eod2 data ends, whichever is
               first, and does not come back (a later re-entry is reported, not traded). The trade entered at the
               close of its last listed date is kept, because that day the file still lists it; how many such trades
               there are is reported.
    grade      per rule: trades, trades that made money after cost, profit per trade after cost (% of the position,
               Rs per lot at the frozen 2021-12-31 contract value, Rs per Rs 1 lakh), t = mean / standard deviation x
               sqrt(trades), total, worst losing run (mclib.worst_run_rs, trade order), and, as a secondary figure
               only, the one-sided binomial chance of at least that many winners if each trade were a coin toss.
               PASS = profit per trade above 0, AND t above 2.9 (registered in rows 58 and 59 for three freezes and up
               to fifteen rules), AND at least 50 trades, AND positive at the risk-managed size on the test capital (one
               lot's worst losing run must fit within 20% of capital). With 10 distinct rules the exact Bonferroni bar
               would be 2.81 (two-sided 5%); a rule with t above 2.81 but not above 2.9 is flagged 'passes only on the
               looser count' and is not a pass.
    PLACEBO    the identical rule on all 165 stocks stage one kept, over the same holdout, each with its own beta
               fitted on TRAIN by the same code and window (20_stock_screen.gap_beta, every 2010-2021 day, rounded to
               6 decimals as frozen). Reported: each frozen name's rank of 165; how many of the 165 make money after
               cost and how many have t above 2.9, beside the counts expected if no stock had any edge before cost;
               the share of 100,000 random fives drawn from the 165 (numpy default_rng(23)) whose average profit per
               trade is at least the frozen five's. The selection added something only if fewer than 5% of random
               fives do as well. If more than half of the 165 make money after cost, the rule is a pattern of NSE's
               official close and open, not a stock personality.
    DRIFT SPLIT  every result split by today's session, the official open to the official close: 'continued' when
               ln(C_t / O_t) has the residual gap's sign, 'went against' when it has the opposite sign, 'flat' when it
               is 0. The profit sits on drift days, and the averaged close is the prime suspect, if the five together
               make money while their trades on 'went against' days make nothing after cost (average at or below 0);
               for the placebo, if the median stock makes nothing on 'went against' days while it makes money overall.
    EXIT OPEN  split by whether the exit open was the next day's best price for the position (exactly the day's
               high for a long, its low for a short, in eod2's prices), its worst (the low for a long, the high for a
               short), or neither.
    LIQUIDITY  the 165 in thirds by their futures' traded value on 2021-12-31 (data/fo_stocks_2021-12-31.csv, split
               as stage one split them): median profit per trade, how many make money, how many have t above 2.9.
    sizing     the test capital. The book = the rules that pass, or all five if none passes, run together with the same
               whole number of lots of each at the frozen 2021-12-31 contract values. Risk-managed = the most lots per
               rule whose combined daily book keeps its worst losing run at or under 20% of capital (if even one lot
               breaks it, shown at one lot and said so); all-in = the most lots per rule whose margin, 13% of contract
               value (mclib.MARGIN_PCT), fits in the test capital. Profit per month = the book's holdout total / months in
               the holdout.
    Sharpe law  58_refreeze.together on the holdout's daily after-cost returns: bets a year, edge and spread per
               bet, the law's Sharpe if the bets were independent, the equal-weight book's realised Sharpe; beside
               the frozen TRAIN figures (2.81 and 2.67, in-sample).
    break-even spread  the widest bid-ask spread, paid half on the way in and half on the way out, at which a rule
               still makes money after cost = its holdout profit per trade after cost, in % and in Rs per share at
               the holdout's average entry price; none when that profit is not above 0.
    options column (a comparison, never the grade)  a bought at-the-money option in the rule's direction (a call for
               a long, a put for a short), strike = the entry close, bought at the close and sold at the next open,
               priced by Black-Scholes (29_structures.bs): volatility = the stock's realised close-to-close volatility
               over the last 20 days (at least 15 valid), the same at entry and exit; rate 6.5%, no dividend; the
               contract = the first monthly expiry after the exit day (29_structures.monthly_expiries). Cost =
               costs.option_round_trip on the premiums PLUS an ASSUMED bid-ask spread of 3% of the premium, half paid
               on the buy and half on the sell; single-stock option spreads are unmeasured and wide.
    live check  results/stock_close_log_c.csv, header only, for the owner to fill by hand.

KNOWN LIMITS, stated up front
    The entry is NSE's official close, the volume-weighted average of 15:00-15:30, not a price anyone trades; a live
    order near 15:29 gets the last trade. The exit is the cash market's pre-open auction price; stock futures had no
    auction of their own before 8 December 2025 (web-sourced; see the report), so the futures open can differ. eod2
    leaves dividends and demergers unadjusted, so an ex-date night moves the cash price where the futures do not.
    The 2021-12-31 lot and contract value stand in for today's, which were not read (no download).

Run:
  .venv/bin/python 23b_stock_holdout.py          (prints; writes nothing)
  .venv/bin/python 23b_stock_holdout.py --save   (writes the report: first before the holdout is loaded, then in
                                                  full; and the header-only live check file if it is not there yet)
"""
import sys

sys.dont_write_bytecode = True        # this step creates only its registered files, not even bytecode caches

import argparse                       # noqa: E402
import importlib.util                 # noqa: E402
import json                           # noqa: E402
import subprocess                     # noqa: E402
import textwrap                       # noqa: E402
import time                           # noqa: E402
from datetime import datetime         # noqa: E402
from pathlib import Path              # noqa: E402

import numpy as np                    # noqa: E402
import pandas as pd                   # noqa: E402
from scipy.stats import binom, norm, spearmanr   # noqa: E402

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import costs                          # noqa: E402
from mclib import CAPITAL, DD_LIMIT, MARGIN_PCT, check_markdown, of, rs, size_on_capital, worst_run_rs  # noqa: E402

RESULTS = ROOT / "results"
DATA = ROOT / "data"
EOD2 = DATA / "eod2_data"
C_JSON = RESULTS / "22c_frozen_rules.json"
B_JSON = RESULTS / "22b_frozen_rules.json"
A_JSON = RESULTS / "22_frozen_rules.json"
TRAIN_CSV = RESULTS / "20_personality_train.csv"
FO_BY_DATE = DATA / "options" / "fo_stock_symbols_by_date.csv"
NIFTY_YAHOO = DATA / "NIFTY 50_yahoo_daily.csv"
REPORT = RESULTS / "23b_stock_holdout.md"
CLOSE_LOG = RESULTS / "stock_close_log_c.csv"
LEDGER = RESULTS / "stock_forward_ledger_c.csv"
CLOSE_LOG_COLUMNS = ["date", "symbol", "price_1525", "last_trade_1529", "official_close", "next_day_indicative_0907",
                     "next_day_official_open", "note"]
EXPECTED_SHA = {"C": "1988d790b41c5f75d590ec14848689937d5b326560ec85c657e4f2e46b41a455",
                "B": "b94c1bfe3482b2a822c2dc76ba7969a16f542e9f21c49030f43f8aea0a2c710f",
                "A": "9885fcaea640d9e5bb691340d40d9a1743c77aba62539d507c220ed5cffe061d"}
TRAIN_START, TRAIN_END = "2010-01-01", "2021-12-31"
HOLD_START, HOLD_END = "2022-01-01", "2026-05-15"
BAR = 2.9                                            # registered in rows 58-59 for three freezes, up to 15 rules
BAR_TEN = float(norm.ppf(1 - 0.05 / (2 * 10)))       # 2.807: exact two-sided 5% Bonferroni for 10 distinct rules
BAR_FIFTEEN = float(norm.ppf(1 - 0.05 / (2 * 15)))   # 2.935: the same for 15
BAR_FIVE = float(norm.ppf(1 - 0.05 / (2 * 5)))       # 2.576: row 23's 2.6 for five
MIN_TRADES = 50
N_DRAWS, SEED = 100_000, 23
OPT_SPREAD_PCT = 3.0                                 # ASSUMED full bid-ask spread of a single-stock option, % of premium
OPT_RATE = 0.065
VOL_DAYS, VOL_MIN = 20, 15
WRAP = 140
FOCUS = "HDFCBANK"
FORBIDDEN = ("stock_spread_log.csv", "stock_forward_ledger.csv", "23_stock_holdout.md", "23_stock_holdout.py",
             "25_stock_forward.py")
FORBIDDEN_DIR = "_interrupted_freezeA_2026-10-01"
FIRST_RUN_TAG = "First full run of this script, the moment it lifted the 2021 clip:"
WORDS = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}

ROW23 = ('| 23 | STOCK PERSONALITY SCREEN, part 4: holdout (GATE AMENDED 2026-10-01 before any data was read) | run ONLY'
         " the frozen rules; the script refuses to run unless results/22_frozen_rules.json's hash matches; a name stops "
         'trading on the date its futures stop, from the per-date symbol list, with no look-ahead about which names '
         'those are | eod2_data; data/options/fo_stock_symbols_by_date.csv for survivorship | HOLDOUT 2022-01-01 to '
         "2026-05-15 | the rule's own instrument from costs.py: stock futures 0.0568%, cash intraday 0.0352%; an options"
         ' column with a stated spread assumption as comparison only | net profit after cost above zero with t above '
         '2.6, the Bonferroni bar for five rules, at least 50 trades, and positive at the risk-managed size on Rs 10 '
         "lakh; the one-sided binomial on hit rate reported as secondary. AMENDED from 'edge of 8 points', which was "
         'borrowed from the index band tests; a realistic single-stock daily edge is 1 to 4 points and could never clear'
         ' 8 | not run | PROPOSED |')
ROW58 = ('| 58 | STOCK SCREEN, FREEZE B: the corrected gap-fill null (AMENDMENT registered 2026-10-01 after TRAIN '
         'exposed the defect, before any holdout was read) | re-run row 21 with the gap-fill null replaced by one that '
         "keeps each day's own range and randomises only its direction; everything else unchanged; take the top five by "
         "composite and attach rules by row 22's fixed table; hash and timestamp to results/22b_frozen_rules.json | row "
         "20's TRAIN arrays only, hard-clipped at 2021-12-31; the agent may not read anything row 23 writes | TRAIN "
         'only; graded by stage 2b on the same holdout as freeze A | as row 23 | as row 23, but with THREE freezes and '
         'up to fifteen rules on one holdout the family bar for any claimed pass is t above about 2.9, not 2.6 | 9 of '
         "165 stocks clear the corrected null's bar (DABUR, GODREJCP, GSPL, MARICO, OBEROIRLTY, PIIND, TATAMOTORS, "
         "TORNTPHARM, TRENT); the top five are freeze A's five with identical rules, only GODREJCP and OBEROIRLTY "
         'swapping ranks 3 and 4. SHA-256 b94c1bfe3482b2a822c2dc76ba7969a16f542e9f21c49030f43f8aea0a2c710f, frozen '
         '2026-10-01T03:09:53+05:30 (results/58_refreeze.md) | FROZEN (2026-10-01): identical to freeze A, so its '
         "holdout is row 23's; the family for any claimed pass is 10 distinct rules |")
ROW59 = ("| 59 | STOCK SCREEN, FREEZE C: the residual-gap trend (AMENDMENT registered 2026-10-01 from row 21's TRAIN "
         'results, before any holdout was read) | the five stocks whose residual gap, their own overnight move with beta'
         " times NIFTY's removed, has the largest positive lag-1 autocorrelation beyond its null bar on BOTH close-to-"
         "close and open-to-open definitions where applicable; rule from row 22's fixed table: at the close go in the "
         "direction of today's residual gap, exit at the next open, stock futures, unhedged as primary and NIFTY-hedged "
         'as a second column; hash and timestamp to results/22c_frozen_rules.json | as row 58 | as row 58 | stock '
         "futures from costs.py | as row 58 | 23 stocks' residual gap repeats the next night beyond the bar of 3.36 "
         '(trend), none reverses; the five: CHOLAFIN (z 8.50), BALKRISIND (6.17), TATAPOWER (5.18), JKCEMENT (5.16), '
         'RAIN (beat INDHOTEL for fifth by 0.006). TRAIN, the years that chose them: +0.061% to +0.177% a trade after '
         'cost, t 3.0 to 7.1; CHOLAFIN, BALKRISIND and JKCEMENT earned mostly in 2010-2014. The residual gap has no '
         "open-to-open version, so the rule's entry at NSE's official close, a 30-minute average, is exposed to the "
         'averaging artefact. SHA-256 1988d790b41c5f75d590ec14848689937d5b326560ec85c657e4f2e46b41a455, frozen '
         '2026-10-01T03:09:53+05:30 | FROZEN (2026-10-01); holdout running as stage 2b (results/23b_stock_holdout.md) '
         'with a placebo on all 165 stocks and a split by whether the session continued the gap, bar t above 2.9 |')


# ----------------------------------------------------------------------------- plumbing
def guard(p) -> Path:
    """Every project file this step opens goes through here; the freeze-A holdout stages' files are refused."""
    p = Path(p)
    n = p.name
    if FORBIDDEN_DIR in str(p) or n in FORBIDDEN or n.startswith(("23_", "25_")):
        raise SystemExit(f"refusing to open {p}: it belongs to the freeze-A holdout stages, which this step may not read")
    return p


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, guard(ROOT / fname))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def now_ist() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def rule_block() -> str:
    """The block of this header between 'THE RULE OF THIS STEP' and 'KNOWN LIMITS', exactly as written."""
    doc = __doc__
    return doc[doc.index("THE RULE OF THIS STEP"):doc.index("KNOWN LIMITS")].rstrip()


def limits_block() -> str:
    doc = __doc__
    return doc[doc.index("KNOWN LIMITS"):doc.index("Run:")].rstrip()


def eod2_state() -> dict:
    """Read-only facts about the eod2 checkout on disk (the freeze-A agent owns its refresh)."""
    out = {}
    try:
        r = subprocess.run(["git", "-C", str(EOD2), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30)
        out["git_head"] = r.stdout.strip() or "unknown"
    except Exception as e:                      # git missing or not a checkout: say so
        out["git_head"] = f"unknown ({type(e).__name__})"
    try:
        out["last_update"] = json.loads((EOD2 / "meta.json").read_text()).get("lastUpdate", "unknown")
    except Exception:
        out["last_update"] = "unknown"
    return out


# ----------------------------------------------------------------------------- (1) the hashes
def verify_freezes(m22):
    docs = {}
    for key, path in (("C", C_JSON), ("B", B_JSON), ("A", A_JSON)):
        d = m22.verify(guard(path))                 # raises SystemExit unless the rules block hashes to rules_sha256
        if d["rules_sha256"] != EXPECTED_SHA[key]:
            raise SystemExit(f"{path.name}: stored hash {d['rules_sha256']} is not the registered "
                             f"{EXPECTED_SHA[key]}; refusing")
        if m22.rules_sha256(d["rules"]) != EXPECTED_SHA[key]:
            raise SystemExit(f"{path.name}: rules do not hash to the registered value; refusing")
        docs[key] = d
    strip = lambda r: m22.canonical({k: v for k, v in r.items() if k != "rank"})   # noqa: E731
    ra = {r["nse_symbol_on_2021_12_31"]: r for r in docs["A"]["rules"]}
    rb = {r["nse_symbol_on_2021_12_31"]: r for r in docs["B"]["rules"]}
    same = set(ra) == set(rb) and all(strip(ra[s]) == strip(rb[s]) for s in ra)
    moved = [(s, ra[s]["rank"], rb[s]["rank"]) for s in rb if s in ra and ra[s]["rank"] != rb[s]["rank"]]
    return docs, {"b_equals_a": same, "rank_changes": moved, "names_b": list(rb)}


# ----------------------------------------------------------------------------- prices and the rule
def load_levels(m, fname, cal):
    """The prices behind load_stock's returns: the same file, clip and hygiene as m.load_stock, kept as levels."""
    raw = m.read_clipped(m.EOD2 / "daily" / fname, "Date")
    df = raw.loc[m.TRAIN_START:m.CUT].copy()
    df = df[df.index.isin(cal)]
    px = df[["Open", "High", "Low", "Close"]].astype(float)
    bad = ((df["Volume"].fillna(0) <= 0) | (px <= 0).any(axis=1) | (px["High"] < px["Low"])
           | (px["Open"] > px["High"] * (1 + 1e-9)) | (px["Open"] < px["Low"] * (1 - 1e-9))
           | (px["Close"] > px["High"] * (1 + 1e-9)) | (px["Close"] < px["Low"] * (1 - 1e-9)))
    px = px[~bad]
    med = px["Close"].groupby(px.index.year).median()
    low = [int(y) for y in med.index[med < m.PRICE_FLOOR]]
    px = px[~px.index.year.isin(low)].reindex(cal)
    return px, (raw.index.max() if len(raw) else pd.NaT)


def check_levels(px, a, tag):
    """The levels must give back load_stock's own returns exactly, so prices and returns are one data set."""
    lO, lH, lL, lC = (np.log(px[c].to_numpy()) for c in ("Open", "High", "Low", "Close"))
    prevC = np.r_[np.nan, lC[:-1]]
    mine = {"gap": lO - prevC, "sess": lC - lO, "up": lH - lO, "dn": lL - lO, "cc": lC - prevC}
    for k, v in mine.items():
        if not np.allclose(v, a[k], rtol=0, atol=1e-12, equal_nan=True):
            raise SystemExit(f"{tag}: the price levels do not reproduce load_stock's '{k}'")


def rule_trades_c(cal, gn, a, px, beta, lot, lo, hi, stop=None) -> pd.DataFrame:
    """Freeze C's rule on one stock, one row per trade, labelled by the day it exits (as rule_trades in
    22_freeze_rules.py): the signal is read on day i (residual gap), the trade enters at day i's close and exits at
    day i+1's open. lo/hi bound the exit day; no new entry on or after `stop`."""
    gap, sess, up, dn = a["gap"], a["sess"], a["up"], a["dn"]
    resid = gap - beta * gn
    sig = np.sign(resid[:-1])
    nxt, nn = gap[1:], gn[1:]
    d_in, d_out = cal[:-1], cal[1:]
    ok = np.isfinite(sig) & (sig != 0) & np.isfinite(nxt) & np.isfinite(nn)
    ok &= (d_out >= pd.Timestamp(lo)) & (d_out <= pd.Timestamp(hi))
    if stop is not None and pd.notna(stop):
        ok &= d_in < pd.Timestamp(stop)
    i = np.flatnonzero(ok)
    s = sig[i]
    move, nmove = np.exp(nxt[i]) - 1, np.exp(nn[i]) - 1
    entry = px["Close"].to_numpy()[:-1][i]
    exit_ = px["Open"].to_numpy()[1:][i]
    cv = lot * entry
    fut = np.array([costs.futures_round_trip(v) for v in cv]) / cv if len(cv) else np.zeros(0)
    hed = np.array([costs.futures_round_trip(abs(beta) * v) for v in cv]) / cv if len(cv) else np.zeros(0)
    gross = s * move
    gross_h = s * (move - beta * nmove)
    ss = sess[:-1][i]
    session = np.where(np.sign(ss) == s, "continued", np.where(ss == 0, "flat", "went against"))
    up1, dn1 = up[1:][i], dn[1:][i]
    best = np.where(s > 0, up1 == 0, dn1 == 0)
    worst = np.where(s > 0, dn1 == 0, up1 == 0)
    ext = np.where(best, "best", np.where(worst, "worst", "neither"))
    return pd.DataFrame({"date_in": d_in[i], "date_out": d_out[i], "dir": s, "entry": entry, "exit": exit_,
                         "gross": gross, "net": gross - fut, "net_hedged": gross_h - fut - hed, "cost": fut,
                         "session": session, "exit_open": ext, "resid": resid[:-1][i], "sess": ss,
                         "flat_signal": gap[:-1][i] == 0, "flat_exit": nxt[i] == 0},
                        index=pd.DatetimeIndex(d_out[i], name="exit_day"))


def stats(x) -> dict:
    x = np.asarray(x, float)
    n = len(x)
    if n == 0:
        return {"n": 0, "won": 0, "mean": np.nan, "sd": np.nan, "t": np.nan, "p_binom": np.nan}
    m = float(x.mean())
    sd = float(x.std(ddof=1)) if n > 1 else np.nan
    t = m / sd * np.sqrt(n) if n > 1 and sd > 0 else np.nan
    won = int((x > 0).sum())
    return {"n": n, "won": won, "mean": m, "sd": sd, "t": float(t), "p_binom": float(binom.sf(won - 1, n, 0.5))}


# ----------------------------------------------------------------------------- (2) TRAIN reproduction
def reproduce_train(m20, B, docC, lots):
    cal, gn, P, kept = B["cal"], B["gn"], B["P"], B["kept"]
    out = []
    for r in docC["rules"]:
        s = r["nse_symbol_on_2021_12_31"]
        j = kept.index(s)
        beta = r["parameters"]["beta"]
        if round(float(B["betas"][s]), 6) != beta:
            raise SystemExit(f"{s}: TRAIN beta {B['betas'][s]} does not round to the frozen {beta}")
        a = {k: P[k][:, j] for k in ("cc", "gap", "sess", "up", "dn")}
        px, _ = load_levels(m20, r["eod2_file"], cal)
        check_levels(px, a, f"TRAIN {s}")
        tr = rule_trades_c(cal, gn, a, px, beta, lots[s]["lot"], TRAIN_START, TRAIN_END)
        st, sh = stats(tr["net"]), stats(tr["net_hedged"])
        f = docC["train_numbers"][s]["rule_on_train_in_sample"]
        mine = {"trades": st["n"], "won_after_cost": st["won"], "mean_net_pct": round(st["mean"] * 100, 4),
                "t_stat_net": round(st["t"], 2), "mean_net_hedged_pct": round(sh["mean"] * 100, 4),
                "t_stat_net_hedged": round(sh["t"], 2)}
        frozen = {k: f[k] for k in mine}
        out.append({"symbol": s, "mine": mine, "frozen": frozen, "ok": mine == frozen})
    return out


# ----------------------------------------------------------------------------- (4) the lifted loader
def load_holdout(m20h, B, kept, t20):
    cal_h, gn_h = m20h.load_nifty()
    T = len(B["cal"])
    if not ((cal_h[:T] == B["cal"]).all() and np.array_equal(gn_h[:T], B["gn"], equal_nan=True)):
        raise SystemExit("the lifted NIFTY calendar or gaps differ from TRAIN's in 2010-2021")
    if cal_h.max() > pd.Timestamp(HOLD_END):
        raise SystemExit("a NIFTY day after the holdout was loaded")
    stocks = {}
    for j, s in enumerate(kept):
        fname = t20.loc[s, "eod2_file"]
        st = m20h.load_stock(fname, cal_h)
        a, info = st["arrays"], st["info"]
        for k in ("cc", "oo", "gap", "sess", "up", "dn"):
            if not np.array_equal(a[k][:T], B["P"][k][:, j], equal_nan=True):
                raise SystemExit(f"{s}: the lifted loader's 2010-2021 '{k}' differs from the TRAIN panel")
        px, last_raw = load_levels(m20h, fname, cal_h)
        check_levels(px, a, f"holdout {s}")
        pre = [f for f in info["split_flags"] if f[0] < HOLD_START]
        if pre:
            raise SystemExit(f"{s}: a split flag before 2022 ({pre[0]}), which stage one would have excluded")
        flags = [f for f in info["split_flags"] if f[0] >= HOLD_START]
        stocks[s] = {"a": a, "px": px, "flags": flags, "last_raw": last_raw, "fname": fname}
    return cal_h, gn_h, stocks


def trimmed(a, cal, flags):
    """A copy of the arrays with each flagged day's gap blanked (placebo only)."""
    if not flags:
        return a
    b = dict(a)
    b["gap"] = a["gap"].copy()
    for d, _, _ in flags:
        b["gap"][cal.get_loc(pd.Timestamp(d))] = np.nan
    return b


# ----------------------------------------------------------------------------- (5) survivorship
def survivorship(kept, t20, first_entry, last_entry):
    f = pd.read_csv(guard(FO_BY_DATE), dtype=str)
    f["date"] = pd.to_datetime(f["date"])
    f["symbol"] = f["symbol"].str.strip()
    by_date = f.groupby("date")["symbol"].agg(set)
    hist = json.loads((EOD2 / "isin_symbol_map.json").read_text())["isin2hist"]
    span = by_date.index[(by_date.index >= pd.Timestamp(first_entry)) & (by_date.index <= pd.Timestamp(last_entry))]
    pad = pd.Timedelta(days=30)
    res = {}
    for s in kept:
        isin, eod_sym = t20.loc[s, "isin"], t20.loc[s, "eod2_symbol"]
        h = hist.get(isin, []) if isinstance(isin, str) else []
        wins = [(e["symbol"], pd.Timestamp(e["from_date"]) - pad, pd.Timestamp(e["to_date"]) + pad) for e in h]
        last_to = max((pd.Timestamp(e["to_date"]) for e in h), default=pd.Timestamp("1900-01-01"))
        pres = np.zeros(len(span), bool)
        for k, d in enumerate(span):
            syms = {sym for sym, lo, hi in wins if lo <= d <= hi}
            if d > last_to or not syms:
                syms |= {eod_sym, s}
            pres[k] = bool(syms & by_date[d])
        absent = span[~pres]
        stop = absent[0] if len(absent) else pd.NaT
        listed = span[pres & (span < stop)] if pd.notna(stop) else span[pres]
        later = span[pres & (span > stop)] if pd.notna(stop) else span[:0]
        res[s] = {"stop": stop, "last_listed": listed[-1] if len(listed) else pd.NaT,
                  "reentry": later[0] if len(later) else pd.NaT, "listed_on_first_date": bool(pres[0]) if len(pres) else False}
    return res, by_date


# ----------------------------------------------------------------------------- options comparison (modelled)
def option_trades(m29, tr, cc, cal, expiries, lot, cv21):
    vol = pd.Series(cc, index=cal).rolling(VOL_DAYS, min_periods=VOL_MIN).std(ddof=1) * np.sqrt(250)
    rows = []
    for r in tr.itertuples(index=False):
        sig = float(vol.loc[r.date_in])
        exp = m29.contract_for(r.date_out, expiries)
        if not np.isfinite(sig) or sig <= 0 or pd.isna(exp):
            continue
        t_in, t_out = (exp - r.date_in).days / 365.0, (exp - r.date_out).days / 365.0
        kind = "c" if r.dir > 0 else "p"
        p_in = m29.bs(r.entry, r.entry, t_in, sig, OPT_RATE, 0.0, kind)
        p_out = m29.bs(r.exit, r.entry, t_out, sig, OPT_RATE, 0.0, kind)
        in_rs, out_rs = p_in * lot, p_out * lot
        stat = costs.option_round_trip(in_rs, out_rs, legs=1)
        spread = OPT_SPREAD_PCT / 100 / 2 * (in_rs + out_rs)
        net = out_rs - in_rs - stat - spread
        scale = cv21 / (lot * r.entry)                  # to Rs per lot at the frozen 2021-12-31 contract value
        rows.append({"date_out": r.date_out, "net_rs_lot21": net * scale, "net_pct_premium": net / in_rs,
                     "gain_rs": (out_rs - in_rs) * scale, "stat_rs": stat * scale, "legs_rs": (in_rs + out_rs) * scale,
                     "premium_pct_price": p_in / r.entry})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- the report helpers
class Doc:
    def __init__(self):
        self.lines = []

    def raw(self, s=""):
        self.lines.append(s)

    def para(self, text):
        lines = textwrap.wrap(" ".join(text.split()), WRAP, break_on_hyphens=False, break_long_words=False)
        if len(lines) > 4:
            raise SystemExit(f"paragraph of {len(lines)} lines: {text[:90]}")
        self.lines += lines + [""]

    def h(self, text, level=2):
        self.lines += ["#" * level + " " + text, ""]

    def code(self, text):
        self.lines += ["```"] + text.splitlines() + ["```", ""]

    def table(self, rows, row_is, cols, says, notice=None):
        df = pd.DataFrame(rows)
        if list(df.columns) != list(cols):
            raise SystemExit(f"table columns {list(df.columns)} differ from their explanations {list(cols)}")
        self.para(row_is)
        for c, meaning in cols.items():
            line = f"- {c}: {meaning}"
            if len(line) > 200:
                raise SystemExit(f"column line too long: {line[:80]}")
            self.lines.append(line)
        self.lines.append("")
        self.lines += df.to_markdown(index=False, disable_numparse=True).splitlines() + [""]
        self.para("What this table says: " + says)
        if notice:
            self.para("Worth noticing: " + notice)

    def text(self):
        return "\n".join(self.lines).rstrip() + "\n"


def wrap_row(text, width=128):
    """A registered row wrapped for a code block; a continuation line never starts with '|' and joining the lines
    with single spaces gives the row back."""
    out = []
    for i, line in enumerate(textwrap.wrap(text, width, break_long_words=False, break_on_hyphens=False)):
        if i and line.startswith("|"):
            out[-1] += " |"
            line = line[1:].lstrip()
        out.append(line)
    assert " ".join(out) == " ".join(text.split())
    return "\n".join(out)


def pc(x, d=3):
    """A fraction as a signed percent."""
    return "n/a" if x is None or not np.isfinite(x) else f"{x * 100:+.{d}f}"


def tt(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:.2f}"


def rr(x):
    return "n/a" if x is None or not np.isfinite(x) else rs(x)


def money(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:,.0f}"


def dstr(d):
    return "none" if d is None or pd.isna(d) else pd.Timestamp(d).date().isoformat()


def plural(n, word, many=None):
    return f"{n} {word}" if n == 1 else f"{n} {many or word + 's'}"


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    run = {"started": now_ist()}

    # ---- (1) hashes, before any data after 2021-12-31 is read
    m22 = load("s22", "22_freeze_rules.py")
    docs, bcheck = verify_freezes(m22)
    docC, docB, docA = docs["C"], docs["B"], docs["A"]
    run["verified"] = now_ist()
    print(f"[hash] C {docC['rules_sha256']} verified; B {docB['rules_sha256']} verified; frozen {docC['frozen_at']}")
    print(f"[hash] B's rules equal A's with rank ignored: {bcheck['b_equals_a']}; rank changes {bcheck['rank_changes']}")
    if not bcheck["b_equals_a"]:
        print("[hash] WARNING: freeze B differs from freeze A; this script still grades only freeze C")

    m20 = load("s20", "20_stock_screen.py")          # its clip stays at 2021-12-31
    if not m20.FO_CSV.exists():
        raise SystemExit(f"{m20.FO_CSV.name} is missing; this step may not download it")
    rows_check = {n: m20.registered_row_check(t, n) for n, t in ((23, ROW23), (58, ROW58), (59, ROW59))}
    print(f"[rows] {rows_check}")
    state = eod2_state()
    print(f"[eod2] git HEAD {state['git_head']}; meta lastUpdate {state['last_update']}")

    five = [r["nse_symbol_on_2021_12_31"] for r in docC["rules"]]
    rule_of = {r["nse_symbol_on_2021_12_31"]: r for r in docC["rules"]}
    lots = {p["symbol"]: {"lot": p["implied_lot_2021_12_31"], "cv21": float(p["contract_value_2021_12_31_rs"]),
                          "margin": float(p["margin_at_13pct_of_2021_value_rs"])}
            for p in docC["sizing_facts"]["per_name"]}

    # ---- (2) TRAIN panel (clipped) and the reproduction
    B = m20.build_panel(verbose=False)
    if B["cal"].max() > pd.Timestamp(TRAIN_END):
        raise SystemExit("the TRAIN panel reaches past 2021-12-31")
    kept = B["kept"]
    t20 = pd.read_csv(guard(TRAIN_CSV)).set_index("symbol")
    # the CSV holds beta to 6 significant figures, written after a 6-decimal rounding (so 1.1678650875 reads 1.16786)
    csv_ok = all(float(t20.loc[s, "beta_gap"]) in (float(f"{B['betas'][s]:.6g}"), float(f"{round(B['betas'][s], 6):.6g}"))
                 for s in kept)
    if len(kept) != 165 or not csv_ok:
        raise SystemExit("the TRAIN betas do not match results/20_personality_train.csv")
    betas6 = {s: round(float(B["betas"][s]), 6) for s in kept}
    repro = reproduce_train(m20, B, docC, lots)
    for x in repro:
        print(f"[train] {x['symbol']:11s} frozen {x['frozen']} reproduced {'OK' if x['ok'] else x['mine']}")
    if not all(x["ok"] for x in repro):
        raise SystemExit("freeze C's TRAIN numbers were not reproduced; the holdout is not read")
    run["train_reproduced"] = now_ist()

    # ---- (3) the first report, before the clip is lifted
    prior_first = None
    if REPORT.exists():
        for line in guard(REPORT).read_text().splitlines():
            if line.startswith(FIRST_RUN_TAG):
                prior_first = line[len(FIRST_RUN_TAG):].strip().rstrip(".")
    if args.save:
        d0 = Doc()
        d0.raw("Do the frozen residual-gap rules (freeze C) make money on 2022-2026, data they never saw, after cost? "
               "NOT YET GRADED: the holdout has not been read.")
        d0.raw()
        pre_report(d0, docC, docB, bcheck, rows_check, repro, run, state, prior_first)
        REPORT.write_text(d0.text())
        run["pre_written"] = now_ist()
        print(f"[report] first version written at {run['pre_written']}, before the holdout is loaded")
    if args.save and not CLOSE_LOG.exists():
        CLOSE_LOG.write_text(",".join(CLOSE_LOG_COLUMNS) + "\n")
        print(f"[live check] wrote {CLOSE_LOG.name} (header only)")

    # ---- (4) lift the clip: only after the hashes verified and TRAIN reproduced
    m20h = load("s20h", "20_stock_screen.py")
    m20h.CUT, m20h.TRAIN_START = HOLD_END, TRAIN_START
    run["lifted"] = now_ist()
    first_run = prior_first or run["lifted"]
    cal_h, gn_h, S = load_holdout(m20h, B, kept, t20)
    print(f"[holdout] NIFTY calendar {cal_h[0].date()} to {cal_h[-1].date()}; {len(S)} stocks loaded; the 2010-2021 "
          "part equals the TRAIN panel exactly")
    hold_days = cal_h[(cal_h >= pd.Timestamp(HOLD_START)) & (cal_h <= pd.Timestamp(HOLD_END))]
    first_entry = cal_h[cal_h.get_loc(hold_days[0]) - 1]          # 2021-12-31
    last_entry = cal_h[cal_h.get_loc(hold_days[-1]) - 1]           # 2026-05-14

    # ---- (5) survivorship
    surv, by_date = survivorship(kept, t20, first_entry, last_entry)
    present = set(by_date.index)
    cover_days = [d for d in hold_days if d in present]
    missing_days = [d for d in hold_days if d not in present]
    not_listed_first = [s for s in kept if not surv[s]["listed_on_first_date"]]
    print(f"[survivorship] file {by_date.index.min().date()} to {by_date.index.max().date()}; holdout days present "
          f"{len(cover_days)} of {len(hold_days)}; not listed on the first date: {not_listed_first}")

    # ---- (6) the rule on all 165 (placebo) and the five (graded)
    T_all = {}
    for s in kept:
        a = trimmed(S[s]["a"], cal_h, S[s]["flags"])
        lot = lots[s]["lot"] if s in lots else 1
        T_all[s] = rule_trades_c(cal_h, gn_h, a, S[s]["px"], betas6[s], lot, HOLD_START, HOLD_END, surv[s]["stop"])
    T5, T5_raw = {}, {}
    for s in five:
        beta = rule_of[s]["parameters"]["beta"]
        assert beta == betas6[s]
        T5[s] = rule_trades_c(cal_h, gn_h, S[s]["a"], S[s]["px"], beta, lots[s]["lot"], HOLD_START, HOLD_END,
                              surv[s]["stop"])
        T5[s]["cv21"] = lots[s]["cv21"]
        T5[s]["symbol"] = s
        T5_raw[s] = T_all[s]                          # without any flagged day (identical when there is none)

    res = analyse(T5, T_all, T5_raw, five, kept, lots, docC, t20, surv, S, cal_h, hold_days, betas6)
    res["T5"] = T5
    m29 = load("s29", "29_structures.py")
    expiries = expiry_calendar(m29, cal_h)
    res["opt"] = options_column(m29, expiries, T5, five, S, cal_h, lots)
    res["final_expiry"] = final_expiry_trades(T_all, surv, expiries, five)
    res["cover"] = {"hold_days": len(hold_days), "present": len(cover_days), "missing": len(missing_days),
                    "missing_first": dstr(missing_days[0]) if missing_days else "none",
                    "missing_last": dstr(missing_days[-1]) if missing_days else "none",
                    "file_first": dstr(by_date.index.min()), "file_last": dstr(by_date.index.max()),
                    "file_dates": int(len(by_date)), "not_listed_first": not_listed_first,
                    "first_entry": dstr(first_entry), "last_entry": dstr(last_entry)}
    res["state"], res["rows_check"], res["repro"], res["bcheck"] = state, rows_check, repro, bcheck
    res["run"], res["first_run"] = run, first_run
    res["ledger"] = ledger_status()
    print_summary(res, five)
    if args.save:
        d = Doc()
        write_report(d, res, docC, docB, five)
        REPORT.write_text(d.text())
        probs = check_markdown(REPORT)
        print(f"[report] wrote {REPORT.name}; markdown check: {'ok' if not probs else '; '.join(probs)}")
    print(f"[done] {time.time() - t0:.0f} s")


# ----------------------------------------------------------------------------- the analysis
def analyse(T5, T_all, T5_raw, five, kept, lots, docC, t20, surv, S, cal_h, hold_days, betas_of):
    R = {"five": five}
    # per rule, the grade
    grade = {}
    for s in five:
        tr = T5[s]
        cv21, margin = lots[s]["cv21"], lots[s]["margin"]
        st, sh = stats(tr["net"]), stats(tr["net_hedged"])
        per_rs = tr["net"].to_numpy() * cv21
        sz = size_on_capital(per_rs, margin)
        pos = st["n"] > 0 and st["mean"] > 0
        enough = st["n"] >= MIN_TRADES
        fits = bool(sz["fits_limit"])
        if pos and enough and fits and st["t"] > BAR:
            verdict = "passes"
        elif pos and enough and fits and st["t"] > BAR_TEN:
            verdict = "passes only on the looser count"
        elif not pos:
            verdict = "fails: loses money after cost"
        elif not enough:
            verdict = "fails: under 50 trades"
        elif not fits:
            over = sz["dd_per_lot"] - CAPITAL * DD_LIMIT
            verdict = (f"fails only the 20% condition (t {st['t']:.2f} clears 2.9): one 2021 lot, Rs {cv21 / 1e5:.0f} lakh "
                       f"of stock, ran Rs {sz['dd_per_lot']:,.0f} down, Rs {over:,.0f} over Rs 2 lakh"
                       if st["t"] > BAR else f"fails: luck-wobble {st['t']:.2f}, and one lot's worst run is over 20% of "
                                             "capital")
        else:
            verdict = f"fails: luck-wobble {st['t']:.2f}, not above 2.9"
        hedge_cost = float(tr["cost"].mean()) * abs(betas_of[s]) if len(tr) else np.nan
        grade[s] = {"st": st, "sh": sh, "cv21": cv21, "hedge_cost": hedge_cost,
                    "nifty_part": st["mean"] - sh["mean"] - hedge_cost if len(tr) else np.nan,
                    "total_rs": float(per_rs.sum()), "worst_rs": worst_run_rs(per_rs),
                    "total_h_rs": float((tr["net_hedged"] * cv21).sum()),
                    "worst_h_rs": worst_run_rs(tr["net_hedged"].to_numpy() * cv21), "sz": sz, "verdict": verdict,
                    "avg_entry": float(tr["entry"].mean()) if len(tr) else np.nan,
                    "first_out": tr.index.min(), "last_out": tr.index.max(), "long_share": float((tr["dir"] > 0).mean()),
                    "raw_differs": len(T5_raw[s]) != len(tr) or not np.allclose(T5_raw[s]["net"].to_numpy(),
                                                                               tr["net"].to_numpy()),
                    "flags": S[s]["flags"], "stats_without_flags": stats(T5_raw[s]["net"])}
    R["grade"] = grade
    passed = [s for s in five if grade[s]["verdict"] == "passes"]
    looser = [s for s in five if grade[s]["verdict"] == "passes only on the looser count"]
    R["passed"], R["looser"] = passed, looser
    pooled = pd.concat([T5[s] for s in five])
    R["pooled"] = {"st": stats(pooled["net"]), "sh": stats(pooled["net_hedged"])}

    # the placebo
    rows = []
    for s in kept:
        tr = T_all[s]
        st, sh = stats(tr["net"]), stats(tr["net_hedged"])
        cost = float(tr["cost"].mean()) if len(tr) else np.nan
        se = st["sd"] / np.sqrt(st["n"]) if st["n"] > 1 else np.nan
        cost_h = cost * (1 + abs(betas_of[s])) if np.isfinite(cost) else np.nan
        se_h = sh["sd"] / np.sqrt(sh["n"]) if sh["n"] > 1 else np.nan
        cont, agst = tr[tr["session"] == "continued"], tr[tr["session"] == "went against"]
        best = tr[tr["exit_open"] == "best"]
        rows.append({"symbol": s, "n": st["n"], "mean": st["mean"], "t": st["t"], "mean_h": sh["mean"], "t_h": sh["t"],
                     "cost": cost, "cost_over_se": cost / se if np.isfinite(se) and se > 0 else np.nan,
                     "hedge_cost": cost * abs(betas_of[s]) if np.isfinite(cost) else np.nan,
                     "nifty_part": (st["mean"] - sh["mean"] - cost * abs(betas_of[s])) if st["n"] else np.nan,
                     "p_pos_chance": float(1 - norm.cdf(cost / se)) if np.isfinite(se) and se > 0 else np.nan,
                     "p_t_chance": float(1 - norm.cdf(BAR + cost / se)) if np.isfinite(se) and se > 0 else np.nan,
                     "p_pos_chance_h": float(1 - norm.cdf(cost_h / se_h)) if np.isfinite(se_h) and se_h > 0 else np.nan,
                     "mean_cont": stats(cont["net"])["mean"], "mean_agst": stats(agst["net"])["mean"],
                     "t_cont": stats(cont["net"])["t"], "t_agst": stats(agst["net"])["t"],
                     "share_cont": len(cont) / len(tr) if len(tr) else np.nan,
                     "share_agst": len(agst) / len(tr) if len(tr) else np.nan,
                     "share_best": len(best) / len(tr) if len(tr) else np.nan,
                     "mean_best": stats(best["net"])["mean"],
                     "mean_notbest": stats(tr.loc[tr["exit_open"] != "best", "net"])["mean"],
                     "train_z": float(t20.loc[s, "ac1_resid_gap_z"]), "beta": float(t20.loc[s, "beta_gap"]),
                     "stop": surv[s]["stop"], "reentry": surv[s]["reentry"], "last_listed": surv[s]["last_listed"],
                     "last_raw": S[s]["last_raw"], "flags": len(S[s]["flags"]),
                     "kept_last_listed_trades": int(((tr["date_in"] >= surv[s]["last_listed"])
                                                     & (tr["date_in"] < surv[s]["stop"])).sum())
                     if pd.notna(surv[s]["stop"]) and pd.notna(surv[s]["last_listed"]) else 0})
    pl = pd.DataFrame(rows).set_index("symbol")
    fo = pd.read_csv(guard(DATA / "fo_stocks_2021-12-31.csv")).set_index("symbol")
    pl["turnover_lakh"] = fo.loc[pl.index, "value_lakh_all_expiries"].astype(float)
    pl["third"] = pd.qcut(pl["turnover_lakh"].rank(method="first"), 3,
                          labels=["least traded third", "middle third", "most traded third"])
    pl["rank"] = pl["mean"].rank(ascending=False, method="min").astype(int)
    pl["z_rank"] = pl["train_z"].rank(ascending=False, method="min").astype(int)
    R["pl"] = pl
    above = [r["symbol"] for r in docC["selection"]["ranking_all_above_bar"]]
    R["above"] = above
    five_avg = float(pl.loc[five, "mean"].mean())
    means = pl["mean"].to_numpy()
    rng = np.random.default_rng(SEED)
    hits, done = 0, 0
    while done < N_DRAWS:
        k = min(20_000, N_DRAWS - done)
        pick = np.argpartition(rng.random((k, len(means))), 5, axis=1)[:, :5]
        hits += int((means[pick].mean(axis=1) >= five_avg - 1e-15).sum())
        done += k
    R["random_share"] = hits / N_DRAWS
    R["five_avg"] = five_avg
    rho, p_rho = spearmanr(pl["train_z"], pl["mean"])
    R["spearman"] = (float(rho), float(p_rho))
    R["pattern_wide"] = int((pl["mean"] > 0).sum()) > len(pl) / 2
    R["selection_adds"] = R["random_share"] < 0.05

    # drift: the five together
    agst = pooled[pooled["session"] == "went against"]
    R["drift"] = {"cont": stats(pooled.loc[pooled["session"] == "continued", "net"]), "agst": stats(agst["net"]),
                  "flat": int((pooled["session"] == "flat").sum())}
    five_money = R["pooled"]["st"]["mean"] > 0
    R["five_money"] = five_money
    R["drift_sits"] = bool(five_money and not (R["drift"]["agst"]["mean"] > 0))
    med_all = float(pl["mean"].median())
    R["placebo_drift_sits"] = bool(med_all > 0 and not (float(pl["mean_agst"].median()) > 0))

    # days that opened exactly at the previous close: eod2's open equal to the official close before it
    yrs = cal_h.year
    flat = {}
    for s in kept:
        g = S[s]["a"]["gap"]
        ok = np.isfinite(g)
        flat[s] = pd.Series((g == 0)[ok], index=yrs[ok]).groupby(level=0).mean()
    R["flat_by_year"] = pd.DataFrame(flat).median(axis=1)

    # sizing: the book
    book_names = passed if passed else five
    R["book_names"] = book_names
    daily = pd.DataFrame({s: (T5[s]["net"] * lots[s]["cv21"]).groupby(level=0).sum() for s in book_names}).fillna(0.0)
    daily = daily.sort_index()
    book = daily.sum(axis=1)
    w1 = worst_run_rs(book.to_numpy())
    margin1 = sum(lots[s]["margin"] for s in book_names)
    all_in = int(CAPITAL // margin1) if margin1 > 0 else 1
    risk = int((CAPITAL * DD_LIMIT) // w1) if w1 > 0 else all_in
    fits = risk >= 1
    risk = max(1, min(risk, max(all_in, 1)))
    first_out = min(T5[s].index.min() for s in five)
    last_out = max(T5[s].index.max() for s in five)
    months = (last_out - first_out).days / (365.25 / 12)
    R["book"] = {"worst1": w1, "total1": float(book.sum()), "margin1": margin1, "all_in": max(all_in, 1), "risk": risk,
                 "fits": fits, "months": months, "first_out": first_out, "last_out": last_out,
                 "per_month1": float(book.sum()) / months if months > 0 else np.nan, "days": int(len(book))}
    names_fit = sorted(lots[s]["margin"] for s in five)
    R["carry_one_lot_each"] = int((np.cumsum(names_fit) <= CAPITAL).sum())

    # Sharpe law, as stage one measured it
    m58 = load("s58", "58_refreeze.py")
    cal_out = cal_h[(cal_h >= first_out) & (cal_h <= pd.Timestamp(HOLD_END))]
    bets = sum(len(T5[s]) / ((T5[s].index.max() - T5[s].index.min()).days / 365.25) for s in five if len(T5[s]) > 1)
    R["law"] = m58.together({s: T5[s]["net"] for s in five}, cal_out, bets)
    R["law_h"] = m58.together({s: T5[s]["net_hedged"] for s in five}, cal_out, bets)
    R["law_train"] = docC["five_together_train"]
    return R


def expiry_calendar(m29, cal_h):
    """Monthly expiries (29_structures.monthly_expiries). Trading days after the holdout are read only as dates, to
    date the May 2026 expiry, a contract term known in advance."""
    days = set(cal_h)
    try:
        y = pd.read_csv(guard(NIFTY_YAHOO), usecols=["date"])
        days |= set(pd.to_datetime(y["date"].astype(str).str[:10]))
    except Exception:
        pass
    return m29.monthly_expiries(pd.DatetimeIndex(sorted(days)))


def final_expiry_trades(T_all, surv, expiries, five):
    """Trades a leaving stock entered on or after its last monthly expiry before it left the list: no next-month
    contract existed to hold overnight, so a futures trader could not have placed them (kept by the literal rule)."""
    ex = pd.DatetimeIndex(expiries.dropna().to_numpy())
    per = {}
    for s, tr in T_all.items():
        stop = surv[s]["stop"]
        if pd.isna(stop):
            continue
        before = ex[ex < stop]
        if not len(before):
            continue
        fe = before.max()
        n = int(((tr["date_in"] >= fe) & (tr["date_in"] < stop)).sum())
        if n:
            per[s] = {"final_expiry": fe, "trades": n}
    return {"total": sum(v["trades"] for v in per.values()), "stocks": len(per),
            "five": {s: per[s]["trades"] for s in five if s in per}, "per": per}


def options_column(m29, expiries, T5, five, S, cal_h, lots):
    out = {}
    for s in five:
        ot = option_trades(m29, T5[s], S[s]["a"]["cc"], cal_h, expiries, lots[s]["lot"], lots[s]["cv21"])
        st = stats(ot["net_rs_lot21"]) if len(ot) else stats([])
        be = (2 * (ot["gain_rs"] - ot["stat_rs"]).sum() / ot["legs_rs"].sum()) if len(ot) else np.nan
        out[s] = {"st": st, "n_skipped": len(T5[s]) - len(ot),
                  "mean_pct_premium": float(ot["net_pct_premium"].mean()) if len(ot) else np.nan,
                  "premium_pct_price": float(ot["premium_pct_price"].mean()) if len(ot) else np.nan,
                  "breakeven_spread": be, "total_rs": float(ot["net_rs_lot21"].sum()) if len(ot) else np.nan}
    return out


def ledger_status():
    if not LEDGER.exists():
        return None
    try:
        lg = pd.read_csv(guard(LEDGER))
    except Exception:
        return None
    return lg


def print_summary(R, five):
    print("\nthe five on the holdout (unhedged | hedged):")
    for s in five:
        g = R["grade"][s]
        print(f"  {s:11s} trades {g['st']['n']:5d}  net {pc(g['st']['mean'], 4)}%  t {tt(g['st']['t'])}  | hedged "
              f"{pc(g['sh']['mean'], 4)}% t {tt(g['sh']['t'])}  -> {g['verdict']}")
    pl = R["pl"]
    print(f"placebo: {int((pl['mean'] > 0).sum())} of {len(pl)} make money after cost; median {pc(pl['mean'].median(), 4)}%; "
          f"t>2.9: {int((pl['t'] > BAR).sum())}; random fives at least as good: {R['random_share']:.3%}; "
          f"Spearman TRAIN z vs holdout {R['spearman'][0]:+.3f}")
    d = R["drift"]
    print(f"drift (five pooled): continued {pc(d['cont']['mean'], 4)}% (n {d['cont']['n']}, t {tt(d['cont']['t'])}); "
          f"went against {pc(d['agst']['mean'], 4)}% (n {d['agst']['n']}, t {tt(d['agst']['t'])}); drift_sits {R['drift_sits']}")
    b = R["book"]
    print(f"book ({', '.join(R['book_names'])}): 1 lot each worst run Rs {b['worst1']:,.0f}, total Rs {b['total1']:,.0f}; "
          f"risk-managed {b['risk']} lot(s) each (fits {b['fits']}), all-in {b['all_in']}; per month at risk size "
          f"Rs {b['per_month1'] * b['risk']:+,.0f}")
    print(f"Sharpe law holdout: {R['law']['law_sharpe_if_independent']} law, {R['law']['realised_sharpe_equal_weight_book']} "
          f"realised; bets/yr {R['law']['bets_per_year_all_five']}")


# ----------------------------------------------------------------------------- the report
def hash_section(d, docC, docB, bcheck, run):
    d.h("Hashes, checked before any data after 2021-12-31 was loaded")
    d.para(f"Freeze C, results/22c_frozen_rules.json: SHA-256 {docC['rules_sha256']}, frozen {docC['frozen_at']}. Freeze B, "
           f"results/22b_frozen_rules.json: SHA-256 {docB['rules_sha256']}, frozen {docB['frozen_at']}.")
    d.para("Both were checked with verify() from 22_freeze_rules.py, as each file's 'verify' field says, and against the "
           f"hashes registered in rows 58 and 59; both match (this run started {run['started']}, hashes verified "
           f"{run['verified']}).")
    same = ("are identical to freeze A's" if bcheck["b_equals_a"] else "DIFFER from freeze A's")
    d.para(f"Freeze B's five rules, compared with freeze A's (results/22_frozen_rules.json, also verified) with rank "
           f"ignored, {same}: the same names and the same rule, so freeze B is freeze A.")
    d.para("Before the first hash check of this stage, only the last lines of the price files were looked at, to learn "
           "where they end; no holdout figure had been computed, and no frozen rule can change, since its hash is fixed.")


def pre_report(d, docC, docB, bcheck, rows_check, repro, run, state, prior_first, with_hashes=True):
    """The part of the report that is fixed before the holdout is read: hashes, rows, the rule block, TRAIN check."""
    if with_hashes:
        hash_section(d, docC, docB, bcheck, run)
    d.h("The registered rows, printed as written")
    ok = all(v == "matches the roadmap" for v in rows_check.values())
    d.para("Rows 23, 58 and 59 of research/roadmap.md as they stood before the holdout was read. "
           + ("The copies held in 23b_stock_holdout.py match the roadmap word for word." if ok else
              "Check against the roadmap now: " + "; ".join(f"row {k} {v}" for k, v in rows_check.items()) + "."))
    d.code("\n\n".join(wrap_row(t) for t in (ROW23, ROW58, ROW59)))
    d.h("What was fixed before the holdout was read")
    d.para("These checks were written into the header of 23b_stock_holdout.py before any holdout number existed, and each "
           "run writes them into this file before it loads the holdout. They are printed here as written.")
    d.code(rule_block())
    d.h("TRAIN reproduced before the holdout was read")
    rows = []
    for x in repro:
        f, m = x["frozen"], x["mine"]
        rows.append({"stock": x["symbol"], "trades, frozen / here": f"{f['trades']} / {m['trades']}",
                     "profit per trade after cost, %, frozen / here": f"{f['mean_net_pct']:+.4f} / {m['mean_net_pct']:+.4f}",
                     "luck-wobble, frozen / here": f"{f['t_stat_net']:.2f} / {m['t_stat_net']:.2f}",
                     "NIFTY-hedged profit per trade, %, frozen / here":
                         f"{f['mean_net_hedged_pct']:+.4f} / {m['mean_net_hedged_pct']:+.4f}",
                     "same": "yes" if x["ok"] else "NO"})
    d.table(rows, "One row is one frozen rule on TRAIN (2010-2021, in-sample), as the frozen file holds it and as this "
                  "script's own trade function computes it, before the clip was lifted.",
            {"stock": "the frozen name.",
             "trades, frozen / here": "trades in TRAIN, in the frozen file and here, a count.",
             "profit per trade after cost, %, frozen / here": "the average trade after the discount broker's futures cost, % of the position.",
             "luck-wobble, frozen / here": "the t-stat: the average divided by how much luck alone moves it.",
             "NIFTY-hedged profit per trade, %, frozen / here": "the same with beta times NIFTY sold against it, % of the position.",
             "same": "whether every figure matches to the frozen file's last digit."},
            "the trade function used on the holdout gives back every frozen TRAIN figure, so the holdout is graded "
            "with the code that made the freeze." if all(x["ok"] for x in repro) else
            "the TRAIN figures were NOT reproduced; the holdout must not be trusted.")
    d.para(f"eod2 on disk: git commit {state['git_head'][:12]}, meta.json lastUpdate {state['last_update']} (read only; "
           "this step never pulls).")
    if prior_first:
        d.raw(f"{FIRST_RUN_TAG} {prior_first}.")
        d.raw()


def write_report(d, R, docC, docB, five):
    G, pl, B5, law, lawt = R["grade"], R["pl"], R["book"], R["law"], R["law_train"]
    n_pass, passed = len(R["passed"]), R["passed"]
    pooled = R["pooled"]["st"]
    pos_165 = int((pl["mean"] > 0).sum())
    t_165 = int((pl["t"] > BAR).sum())
    exp_pos, exp_t = float(pl["p_pos_chance"].sum()), float(pl["p_t_chance"].sum())
    k = B5["risk"]
    pm = B5["per_month1"] * k
    worst = B5["worst1"] * k
    yes = n_pass >= 1 and R["selection_adds"] and not R["pattern_wide"] and not R["drift_sits"]
    Q = "Do the frozen residual-gap rules (freeze C) make money on 2022-2026, data they never saw, after cost?"
    if yes:
        why = f"YES: {n_pass} of the five pass, beyond what the same rule shows on the other 160 stocks."
    elif n_pass == 0 and R["five_money"] and (R["pattern_wide"] or R["drift_sits"]):
        why = "NO: none passes, and what little they make sits on NSE's averaged close and auction open, not a personality."
    elif n_pass >= 1:
        why = (f"NO as a personality: {n_pass} pass{'es' if n_pass == 1 else ''}, but random stocks do as well; a pattern "
               "of NSE's close and open.")
    elif R["five_money"]:
        why = "NO: they make a little, too little to tell from luck, and no more than five stocks picked at random."
    else:
        why = "NO: together they lose money after cost" + (", as the same rule does on most F&O stocks." if pos_165 <= len(pl) / 2
                                                            else ", while the same rule pays on most F&O stocks.")
    first = f"{Q} {why}"
    if len(first) > 220:
        raise SystemExit(f"first line of {len(first)} characters")
    d.raw(first)
    d.raw()
    near = [s for s in R["five"] if G[s]["verdict"].startswith("fails only the 20% condition")]
    near_txt = ""
    if near:
        s0 = near[0]
        g0 = G[s0]
        near_txt = (f" {s0} came closest: its t-stat (how many times bigger the result is than chance alone moves it) of "
                    f"{g0['st']['t']:.2f} clears 2.9, but one lot at its 2021-12-31 size (Rs {g0['cv21'] / 1e5:.0f} lakh of "
                    f"stock) had a worst losing run (the deepest fall of the running total) of Rs {g0['sz']['dd_per_lot']:,.0f}, "
                    f"Rs {g0['sz']['dd_per_lot'] - CAPITAL * DD_LIMIT:,.0f} over 20% of capital, so it fails. On a smaller "
                    "rupee position, or today's smaller lot (not read here), it would count as 1 pass of 5.")
    d.para(f"{n_pass} of the five passed as registered{(' (' + ', '.join(passed) + ')') if passed else ''}.{near_txt}")
    names = R["book_names"]
    top = max(names, key=lambda x: G[x]["total_rs"])
    rest = sum(G[x]["total_rs"] for x in names if x != top)
    words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
    carry = (f" ({top} carries it; the other {words.get(len(names) - 1, len(names) - 1)} together "
             f"{'lose' if rest < 0 else 'make'} Rs {abs(rest) * B5['risk'] / B5['months']:,.0f} a month)" if len(names) > 1 else "")
    who = "the five" if len(names) == 5 else f"the {words.get(len(names), len(names))} passing rules"
    d.para(f"Run together at one lot each, {who} {'make' if pm >= 0 else 'lose'} Rs {abs(pm):,.0f} "
           f"a month on the test capital{carry}, and the worst losing run cost Rs {worst:,.0f} ({worst / CAPITAL * 100:.0f}% of "
           "capital)."
           + (" Even one lot of each breaks the 20% limit, so the risk-managed size, shown at one lot, is not one the test capital "
              "can carry." if not B5["fits"] else f" That is the risk-managed size, {plural(k, 'lot')} of each."))
    d.para("Freeze B is freeze A: the re-freeze picked the same five names with identical rules (checked again here), so "
           "it is graded by the freeze-A report, not in this file.")
    write_plain(d, R, five)
    d.para("Terms are explained in plain words in GLOSSARY.md (project root); the new ones are defined below at first use.")
    write_words(d)
    hash_section(d, docC, docB, R["bcheck"], R["run"])
    write_placebo(d, R, five)
    write_grade(d, R, docC, five)
    write_drift(d, R, five)
    write_exit_open(d, R, five)
    write_flat_opens(d, R, five)
    write_liquidity(d, R, five)
    write_sizing(d, R, five)
    write_law(d, R)
    write_breakeven(d, R, docC, five)
    write_options(d, R, five)
    write_survivorship(d, R, five)
    write_preopen(d)
    write_live_check(d)
    write_forward(d, R)
    pre_report(d, docC, docB, R["bcheck"], R["rows_check"], R["repro"], R["run"], R["state"], R["first_run"],
               with_hashes=False)
    d.h("Known limits")
    d.code(limits_block())
    write_takeaways(d, R, five, yes)


def write_plain(d, R, five):
    G, pl = R["grade"], R["pl"]
    pooled, ph = R["pooled"]["st"], R["pooled"]["sh"]
    pos_165 = int((pl["mean"] > 0).sum())
    dr = R["drift"]
    tr = pd.concat(R["T5"][x] for x in five)
    nb = stats(tr.loc[tr["exit_open"] == "neither", "net"])
    share_best = float((tr["exit_open"] == "best").mean())
    d.para("What was tested. Freeze C bets that a stock's own overnight move repeats: at NSE's official close it goes the "
           "way of today's residual gap (the opening jump with beta, its share of NIFTY's jump, taken out) and exits at the "
           f"next official open, in stock futures. On the holdout, 2022 to May 2026, which the five never saw, they kept "
           f"{pc(pooled['mean'])}% a trade after cost over {pooled['n']:,} trades, a t-stat (the average in luck-wobbles "
           f"from zero) of {tt(pooled['t'])}.")
    d.para(f"Where that comes from. The same rule on all 165 F&O stocks (stocks with futures and options on NSE) makes "
           f"money after cost on {pos_165}, against about "
           f"{pl['p_pos_chance'].sum():.0f} if none had an edge before cost, and a random five matches the frozen five "
           f"{R['random_share'] * 100:.0f}% of the time. The five's small profit sits on days the session continued the gap "
           f"(the averaged close is the prime suspect) and on the {share_best * 100:.0f}% of exits that printed at the day's "
           f"best price; the {nb['n'] / len(tr) * 100:.0f}% whose exit open was neither the day's high nor its low made "
           f"{pc(nb['mean'])}% a trade.")
    f = pl.loc[FOCUS]
    near = [s for s in five if G[s]["verdict"].startswith("fails only")]
    lead = ""
    if near:
        s0 = near[0]
        lead = (f"Hedged with NIFTY futures, {s0} keeps {pc(G[s0]['sh']['mean'])}% a trade (t-stat "
                f"{tt(G[s0]['sh']['t'])}), mostly because the hedge pays a second futures cost of "
                f"{G[s0]['hedge_cost'] * 100:.3f}%; NIFTY's own move was worth only {pc(G[s0]['nifty_part'])}% a trade. ")
    d.para(lead + f"HDFCBANK, the owner's example, has no personality: a composite of 1 (one score beyond luck's bar, too "
                  f"few), rank 72 of 165 under the corrected test; on this rule it made {pc(f['mean'])}% a trade at a t-stat "
                  f"of {tt(f['t'])}.")


def write_words(d):
    d.h("Words used in this file")
    for w, m in (("holdout", "the data the rules never saw while they were chosen: here every trade from the 2021-12-31 "
                             "close to the 2026-05-15 open."),
                 ("residual gap", "a stock's overnight jump (open against yesterday's close) minus beta times NIFTY's: the "
                                  "stock's own overnight news."),
                 ("beta", "the share of NIFTY's overnight jump a stock copies, fitted on 2010-2021 and frozen."),
                 ("official close", "NSE's closing price, the volume-weighted average of the last 30 minutes (15:00-15:30), "
                                    "not a price any single order gets."),
                 ("official open", "the price set by the cash market's pre-open call auction (orders collected 09:00-09:08, "
                                   "matched at one price)."),
                 ("luck-wobble (t-stat)", "how many times bigger the result is than the amount chance alone moves it; "
                                          "above 2 is rare by luck, and with many rules tried the bar is higher."),
                 ("Bonferroni", "the stricter bar used when many rules are tried on the same data: each try gives luck "
                                "another chance, so 15 tries need a t-stat above about 2.9 instead of 2."),
                 ("placebo", "the same rule run on stocks that were not picked, to see whether the picking mattered."),
                 ("survivorship", "the flattering bias of testing only names that are still around; here a stock stops "
                                  "trading the day it leaves the F&O list."),
                 ("worst losing run (drawdown)", "the deepest fall of the running total from a high point to a later "
                                                 "low point: the worst stretch you would have sat through."),
                 ("break-even spread", "the widest bid-ask spread (the gap between the best buy and sell quotes) a rule "
                                       "can pay, half going in and half coming out, and still make money."),
                 ("NIFTY-hedged", "the version that also sells beta times the position in NIFTY futures, so the market's "
                                  "own overnight move cancels out; it pays a second futures cost."),
                 ("lot", "the fixed number of shares in one futures contract; here the 2021-12-31 lot of each name.")):
        d.para(f"**{w}**: {m}")


def write_placebo(d, R, five):
    pl = R["pl"]
    d.h("The placebo: the same rule on all 165 stocks")
    others = [s for s in R["above"] if s not in five]
    below = [s for s in pl.index if s not in R["above"]]
    groups = [("the frozen five", five), (f"the other {len(others)} stocks above TRAIN's bar", others),
              (f"the {len(below)} stocks below TRAIN's bar", below), ("all 165 stocks stage one kept", list(pl.index))]
    rows = []
    for lab, names in groups:
        g = pl.loc[names]
        rows.append({"group": lab, "stocks": str(len(g)), "median profit per trade after cost, %": pc(g["mean"].median()),
                     "stocks that made money after cost": of((g["mean"] > 0).sum(), len(g)),
                     "stocks with luck-wobble above 2.9": of((g["t"] > BAR).sum(), len(g)),
                     "median luck-wobble": tt(g["t"].median()),
                     "stocks that made money, NIFTY-hedged": of((g["mean_h"] > 0).sum(), len(g))})
    rows.append({"group": "chance: if no stock had any edge before cost", "stocks": "165",
                 "median profit per trade after cost, %": pc(-float(pl["cost"].median())),
                 "stocks that made money after cost": f"about {pl['p_pos_chance'].sum():.0f} of 165",
                 "stocks with luck-wobble above 2.9": f"about {pl['p_t_chance'].sum():.1f} of 165",
                 "median luck-wobble": tt(-float(pl["cost_over_se"].median())),
                 "stocks that made money, NIFTY-hedged": f"about {pl['p_pos_chance_h'].sum():.0f} of 165"})
    pos_165 = int((pl["mean"] > 0).sum())
    says = (f"the frozen five's median profit per trade is {pc(pl.loc[five, 'mean'].median())}% against "
            f"{pc(pl['mean'].median())}% for all 165, and a random five does at least as well as the frozen five "
            f"{R['random_share'] * 100:.1f}% of the time, so the selection "
            + ("added something beyond luck." if R["selection_adds"] else "added nothing that luck does not explain."))
    pos_h = int((pl["mean_h"] > 0).sum())
    notice = (f"{pos_165} of the 165 make money after cost, more than half, so the rule is a pattern of NSE's official close "
              "and open, not a personality of five stocks." if R["pattern_wide"] else
              f"{pos_165} of the 165 make money after cost against about {pl['p_pos_chance'].sum():.0f} by chance: the rule "
              "has a broad edge before cost about the size of its cost on the median stock, short of the registered 'more "
              f"than half' and worth nothing after cost. Hedged, {pos_h} make money, mostly because the hedge pays a second "
              f"futures cost (median {pl['hedge_cost'].median() * 100:.3f}% a trade); NIFTY's own move is worth "
              f"{pc(pl['nifty_part'].median())}% a trade to the median stock.")
    d.table(rows, "One row is a group of stocks, each running freeze C's rule with its own TRAIN beta on the same holdout "
                  "trades, after the same futures cost.",
            {"group": "which stocks: TRAIN's bar is the residual-gap trend score that 23 stocks beat in 2010-2021.",
             "stocks": "how many stocks are in the group, a count.",
             "median profit per trade after cost, %": "the middle stock's average trade, % of the position.",
             "stocks that made money after cost": "stocks whose average holdout trade was above 0, of the group.",
             "stocks with luck-wobble above 2.9": "stocks that would clear the pass bar's t-stat, of the group.",
             "median luck-wobble": "the middle stock's t-stat.",
             "stocks that made money, NIFTY-hedged": "the same count when beta times NIFTY is sold against each trade."},
            says, notice)
    rows = []
    for s in five + [FOCUS]:
        r = pl.loc[s]
        rows.append({"stock": s, "profit per trade after cost, %": pc(r["mean"]), "rank of 165 by profit": str(int(r["rank"])),
                     "luck-wobble (t-stat)": tt(r["t"]), "TRAIN residual-gap score (z)": f"{r['train_z']:.2f}",
                     "rank of 165 by that score": str(int(r["z_rank"]))})
    rho = R["spearman"][0]
    d.table(rows, "One row is one frozen name, plus HDFCBANK, placed among the 165 by its holdout profit and by the TRAIN "
                  "score that chose the five.",
            {"stock": "the name.",
             "profit per trade after cost, %": "its average holdout trade, % of the position.",
             "rank of 165 by profit": "1 is the most profitable of the 165 on the holdout.",
             "luck-wobble (t-stat)": "its average divided by how much luck alone moves it.",
             "TRAIN residual-gap score (z)": "how strongly its residual gap repeated in 2010-2021, in luck-wobbles.",
             "rank of 165 by that score": "1 is the strongest TRAIN repeat; the five were ranks 1 to 5."},
            f"the names that repeated most in TRAIN sit at holdout ranks {', '.join(str(int(pl.loc[s, 'rank'])) for s in five)} "
            f"of 165; across all 165 the rank correlation between the TRAIN score and the holdout profit is {rho:+.2f} "
            "(from -1 to +1; 0 means the TRAIN score says nothing about the holdout).")


def write_grade(d, R, docC, five):
    G = R["grade"]
    d.h("The five frozen rules on the holdout")
    rows = []
    for s in five:
        g = G[s]
        st = g["st"]
        cv = float([p for p in docC["sizing_facts"]["per_name"] if p["symbol"] == s][0]["contract_value_2021_12_31_rs"])
        rows.append({"stock": s, "trades": str(st["n"]), "trades that made money after cost": of(st["won"], st["n"]),
                     "profit per trade after cost, %": pc(st["mean"]), "profit per trade, Rs per lot": rr(st["mean"] * cv),
                     "profit per trade, Rs per Rs 1 lakh": rr(st["mean"] * 1e5), "luck-wobble (t-stat)": tt(st["t"]),
                     "total, Rs per lot": rr(g["total_rs"]), "worst losing run, Rs per lot": f"-{money(g['worst_rs'])}",
                     "coin-toss chance of this many winners": f"{g['st']['p_binom']:.3f}", "verdict": g["verdict"]})
    nt = "; ".join(f"{s} {G[s]['verdict']}" for s in five if G[s]["verdict"] == "passes only on the looser count")
    d.table(rows, "One row is one frozen rule, unhedged as registered, on every holdout trade, after the discount broker's futures "
                  "cost; a lot is the frozen 2021-12-31 lot at its 2021-12-31 contract value.",
            {"stock": "the frozen name.",
             "trades": "holdout trades, one per night with a signal, a count.",
             "trades that made money after cost": "trades above 0 after cost, of all trades.",
             "profit per trade after cost, %": "the average trade, % of the position.",
             "profit per trade, Rs per lot": "the same in rupees for one lot at the 2021-12-31 contract value.",
             "profit per trade, Rs per Rs 1 lakh": "the same in rupees for every Rs 1 lakh of position.",
             "luck-wobble (t-stat)": "the average divided by how much luck alone moves it; the bar is 2.9.",
             "total, Rs per lot": "every holdout trade added up, one lot.",
             "worst losing run, Rs per lot": "the deepest fall of the running total, one lot.",
             "coin-toss chance of this many winners": "secondary only: the chance of at least this many winners if each "
                                                      "trade were a fair coin.",
             "verdict": "the registered gate: profit above 0, t above 2.9, 50 trades, and fitting the 20% limit."},
            f"{len(R['passed'])} of the five pass the registered bar"
            + (f" ({', '.join(R['passed'])})" if R["passed"] else "") + "; "
            + (f"{len(R['looser'])} pass{'es' if len(R['looser']) == 1 else ''} only on the looser count of 10 rules "
               f"(t above {BAR_TEN:.2f})." if R["looser"] else
               f"none sits between the looser bar of {BAR_TEN:.2f} (10 distinct rules) and the registered 2.9."),
            nt or None)
    d.para(f"How the bar was set. Three freezes put up to fifteen rules on one holdout, so a pass needs t above 2.9, as "
           f"registered (the exact two-sided Bonferroni figure for 15 is {BAR_FIFTEEN:.2f}). Because freeze B duplicates "
           f"freeze A, only 10 distinct rules are on test, whose exact bar would be {BAR_TEN:.2f}; it is shown, not used.")
    rows = []
    for s in five:
        g, f = G[s], docC["train_numbers"][s]["rule_on_train_in_sample"]
        rows.append({"stock": s, "TRAIN profit per trade, % (in-sample)": f"{f['mean_net_pct']:+.3f}",
                     "TRAIN luck-wobble": f"{f['t_stat_net']:.2f}", "holdout profit per trade, %": pc(g["st"]["mean"]),
                     "holdout luck-wobble": tt(g["st"]["t"]), "holdout, NIFTY-hedged, %": pc(g["sh"]["mean"]),
                     "holdout, NIFTY-hedged, luck-wobble": tt(g["sh"]["t"]),
                     "holdout, NIFTY-hedged, total Rs per lot": rr(g["total_h_rs"])})
    keep = [s for s in five if G[s]["st"]["mean"] > 0]
    d.table(rows, "One row is one frozen rule: what it made a trade in TRAIN, the years that chose it, against the holdout, "
                  "unhedged and with NIFTY sold against it.",
            {"stock": "the frozen name.",
             "TRAIN profit per trade, % (in-sample)": "2010-2021 average trade after cost, from the frozen file; flattering.",
             "TRAIN luck-wobble": "its t-stat in TRAIN.",
             "holdout profit per trade, %": "2022-2026 average trade after cost, % of the position.",
             "holdout luck-wobble": "its t-stat on the holdout.",
             "holdout, NIFTY-hedged, %": "the same trade with beta times NIFTY sold against it, after both futures costs.",
             "holdout, NIFTY-hedged, luck-wobble": "its t-stat.",
             "holdout, NIFTY-hedged, total Rs per lot": "every hedged trade added up, one lot."},
            train_vs_holdout_says(G, docC, five, keep))
    flagged = [s for s in five if G[s]["flags"]]
    if flagged:
        for s in flagged:
            g = G[s]
            d.para(f"Split check: {s} has {len(g['flags'])} holdout day(s) with a move beyond +100% or -50% "
                   f"({'; '.join(f'{x[0]} {x[1]} {x[2]:+.0f}%' for x in g['flags'][:3])}). The grade keeps them, as the rule "
                   f"does; without them it makes {pc(g['stats_without_flags']['mean'])}% a trade at t "
                   f"{tt(g['stats_without_flags']['t'])}.")
    else:
        d.para("Split check: none of the five has a holdout day with a move beyond +100% or -50%, so no unadjusted split "
               f"touches the grade; {int((R['pl']['flags'] > 0).sum())} of the 165 placebo stocks had such a day blanked.")


def train_vs_holdout_says(G, docC, five, keep):
    tn = {s: docC["train_numbers"][s]["rule_on_train_in_sample"]["mean_net_pct"] / 100 for s in five}
    above = [s for s in five if G[s]["st"]["mean"] > tn[s]]
    below = [s for s in five if s not in above]
    best_h = max(five, key=lambda s: G[s]["sh"]["t"])
    txt = (f"{len(keep)} of the five kept a positive average after cost on data they never saw"
           + (f" ({', '.join(keep)})" if keep else "") + "; ")
    if above:
        txt += (f"{', '.join(above)} did better than in TRAIN and the other {WORDS.get(len(below), len(below))} fell below "
                "their TRAIN figures. "
                if below else "all did better than in TRAIN. ")
    else:
        txt += "every one fell below its TRAIN figure. "
    txt += (f"With NIFTY hedged out none comes near 2.9: the best is {best_h} at {tt(G[best_h]['sh']['t'])}."
            if G[best_h]["sh"]["t"] < BAR else f"Hedged, {best_h} reaches {tt(G[best_h]['sh']['t'])}.")
    return txt


def write_drift(d, R, five):
    d.h("Did today's session continue the gap? The averaged-close check")
    d.para("Why it matters. The rule buys or sells at the official close, an average of 15:00-15:30. If a stock is still "
           "moving the gap's way in that half-hour, the last trade at 15:29 sits beyond the average, and part of the next "
           "'gap' measured from the average had already happened by 15:29. That part is profit on paper only.")
    rows = []
    for s in five + ["all five together"]:
        tr = pd.concat(R["T5"][x] for x in five) if s == "all five together" else R["T5"][s]
        for kind in ("continued", "went against"):
            sub = tr[tr["session"] == kind]
            st = stats(sub["net"])
            tot = (sub["net"] * sub["cv21"]).sum() if len(sub) else np.nan
            rows.append({"stock": s, "today's session": kind, "trades": str(st["n"]),
                         "profit per trade after cost, %": pc(st["mean"]), "luck-wobble (t-stat)": tt(st["t"]),
                         "total, Rs per lot": rr(tot)})
    dr = R["drift"]
    says = (f"on days the session went against the gap the five together made {pc(dr['agst']['mean'])}% a trade, on days "
            f"it continued {pc(dr['cont']['mean'])}%; "
            + ("the profit sits on the days the session continued the gap, so NSE's averaged close is the prime suspect."
               if R["drift_sits"] else
               ("the five lose money overall, so there is no profit for the averaged close to explain."
                if not R["five_money"] else "the profit does not sit only on drift days.")))
    d.table(rows, "One row is one frozen rule's holdout trades on one kind of day: whether that day's session, official open to "
                  "official close, moved the same way as its residual gap (continued) or the other way (went against).",
            {"stock": "the frozen name, or the five pooled.",
             "today's session": "continued = the session moved with the gap's sign; went against = the opposite.",
             "trades": "holdout trades on that kind of day, a count.",
             "profit per trade after cost, %": "the average trade, % of the position.",
             "luck-wobble (t-stat)": "the average divided by how much luck alone moves it.",
             "total, Rs per lot": "the trades added up, one lot at the 2021-12-31 contract value."},
            says, f"{dr['flat']} trades fell on a day whose session ended exactly where it opened and are in neither row."
            if dr["flat"] else None)
    pl = R["pl"]
    rows = []
    for kind, col in (("continued", "mean_cont"), ("went against", "mean_agst"), ("every day", "mean")):
        rows.append({"today's session": kind, "median profit per trade after cost across the 165, %": pc(pl[col].median()),
                     "stocks that made money after cost": of((pl[col] > 0).sum(), len(pl)),
                     "median share of trades": "100%" if col == "mean" else
                     f"{(pl['share_cont'] if col == 'mean_cont' else pl['share_agst']).median() * 100:.0f}%"})
    d.table(rows, "One row is one kind of day for the placebo, the same rule on each of the 165 stocks.",
            {"today's session": "continued, went against, or all days together.",
             "median profit per trade after cost across the 165, %": "the middle stock's average trade on those days.",
             "stocks that made money after cost": "stocks whose average trade on those days was above 0.",
             "median share of trades": "the middle stock's share of its trades that fell on those days."},
            ("across the 165 the rule pays on days the session continued the gap and loses on days it went against: the "
             "signature of the averaged close, shared by most F&O stocks."
             if pl["mean_cont"].median() > 0 and not (pl["mean_agst"].median() > 0) else
             "across the 165 the split does not point to the averaged close as the source of a broad profit."))


def write_exit_open(d, R, five):
    d.h("Was the exit open the next day's best price?")
    rows = []
    for s in five + ["all five together"]:
        tr = pd.concat(R["T5"][x] for x in five) if s == "all five together" else R["T5"][s]
        for kind, lab in (("best", "best price of the day"), ("worst", "worst price of the day"), ("neither", "neither")):
            sub = tr[tr["exit_open"] == kind]
            st = stats(sub["net"])
            rows.append({"stock": s, "the exit open was": lab, "trades": str(st["n"]),
                         "share of trades": f"{st['n'] / len(tr) * 100:.0f}%" if len(tr) else "n/a",
                         "profit per trade after cost, %": pc(st["mean"]), "luck-wobble (t-stat)": tt(st["t"])})
    tr = pd.concat(R["T5"][x] for x in five)
    best = stats(tr.loc[tr["exit_open"] == "best", "net"])
    nb = stats(tr.loc[tr["exit_open"] == "neither", "net"])
    d.table(rows, "One row is one frozen rule's holdout trades split by where the exit price, the next official open, sat in "
                  "that day's range: the day's high for a long or low for a short is the best price the day offered.",
            {"stock": "the frozen name, or the five pooled.",
             "the exit open was": "best = the open was exactly the day's high (long) or low (short); worst = the opposite.",
             "trades": "holdout trades in that class, a count.",
             "share of trades": "that class's share of the stock's trades.",
             "profit per trade after cost, %": "the average trade in that class, % of the position.",
             "luck-wobble (t-stat)": "the average divided by how much luck alone moves it."},
            f"on the {nb['n'] / len(tr) * 100:.0f}% of trades whose exit open was neither the day's high nor its low the "
            f"five made {pc(nb['mean'])}% a trade; almost all of their small profit comes from the {best['n'] / len(tr) * 100:.0f}% "
            f"whose exit open was the day's best price ({pc(best['mean'])}% a trade), a single auction print that never "
            "traded again that day, the pattern stage one found in freeze A's profits.")


def write_flat_opens(d, R, five):
    d.h("Days that opened exactly at yesterday's close")
    fy = R["flat_by_year"]
    early = float(fy.loc[2015:2021].median()) if len(fy.loc[2015:2021]) else np.nan
    late = float(fy.loc[2023:2026].median()) if len(fy.loc[2023:2026]) else np.nan
    rows = []
    for s in five + ["all five together"]:
        tr = pd.concat(R["T5"][x] for x in five) if s == "all five together" else R["T5"][s]
        fs, fx = tr[tr["flat_signal"]], tr[tr["flat_exit"]]
        rows.append({"stock": s, "trades whose signal day opened flat": of(len(fs), len(tr)),
                     "profit per trade on those, %": pc(stats(fs["net"])["mean"]),
                     "trades whose exit open equalled the entry close": of(len(fx), len(tr))})
    d.table(rows, "One row is one frozen rule's holdout trades, counting the nights on which eod2's open sat exactly on the "
                  "official close before it.",
            {"stock": "the frozen name, or the five pooled.",
             "trades whose signal day opened flat": "the stock's gap was exactly 0, so the residual gap is just minus beta "
                                                    "times NIFTY's gap and the rule bets against NIFTY's gap.",
             "profit per trade on those, %": "the average of those trades after cost.",
             "trades whose exit open equalled the entry close": "trades that moved nothing overnight and so lost the cost."},
            f"flat opens are part of the rule as frozen; across the 165 the middle stock opened exactly at the previous close "
            f"on {early * 100:.0f}% of days in 2015-2021 and {late * 100:.0f}% in 2023-2026, so they matter more in the "
            "later years.",
            "nothing on disk can say whether the rise is NSE's auction (for example coarser price steps) or eod2's file; "
            "either way the grade reads the prices as the rule was frozen on them.")


def write_liquidity(d, R, five):
    pl = R["pl"]
    d.h("The placebo by liquidity")
    rows = []
    for lab, g in pl.groupby("third", observed=True):
        rows.append({"third of the 165": str(lab), "stocks": str(len(g)),
                     "futures traded on 2021-12-31, Rs crore": f"{g['turnover_lakh'].min() / 100:,.0f} to "
                                                               f"{g['turnover_lakh'].max() / 100:,.0f}",
                     "median profit per trade after cost, %": pc(g["mean"].median()),
                     "stocks that made money after cost": of((g["mean"] > 0).sum(), len(g)),
                     "stocks with luck-wobble above 2.9": of((g["t"] > BAR).sum(), len(g)),
                     "frozen names in it": ", ".join(s for s in five if s in g.index) or "none"})
    meds = pl.groupby("third", observed=True)["mean"].median()
    d.table(rows, "One row is a third of the 165 stocks, ranked by how much their futures traded on 2021-12-31, the measure "
                  "stage one used, known before the holdout.",
            {"third of the 165": "least traded, middle, or most traded third.",
             "stocks": "how many stocks, a count.",
             "futures traded on 2021-12-31, Rs crore": "the range of that day's futures turnover in the third.",
             "median profit per trade after cost, %": "the middle stock's average holdout trade.",
             "stocks that made money after cost": "stocks whose average trade was above 0.",
             "stocks with luck-wobble above 2.9": "stocks that would clear the pass bar's t-stat.",
             "frozen names in it": "which of the five fall in that third."},
            f"there is no slope by liquidity: the middle stock makes {pc(meds.iloc[0])}%, {pc(meds.iloc[1])}% and "
            f"{pc(meds.iloc[2])}% a trade in the least, middle and most traded thirds, all within a few hundredths of a "
            "percent of zero after cost."
            if max(abs(meds)) < 0.0003 else
            f"the middle stock makes {pc(meds.iloc[0])}%, {pc(meds.iloc[1])}% and {pc(meds.iloc[2])}% a trade in the least, "
            "middle and most traded thirds"
            + ("; the rule does best where trading is thinnest, where the averaged close and the auction open are noisiest."
               if meds.iloc[0] > max(meds.iloc[1], meds.iloc[2]) else "."))


def write_sizing(d, R, five):
    B5 = R["book"]
    d.h("Sizing on the test capital")
    names = R["book_names"]
    rows = []
    for lab, n in (("risk-managed", B5["risk"]), ("all-in", B5["all_in"])):
        rows.append({"size": lab, "lots of each rule": str(n), "margin needed, Rs": money(B5["margin1"] * n),
                     "profit per month, Rs": rr(B5["per_month1"] * n), "worst losing run, Rs": f"-{money(B5['worst1'] * n)}",
                     "worst losing run, % of capital": f"{B5['worst1'] * n / CAPITAL * 100:.0f}"})
    note = "" if B5["fits"] else " Even one lot of each breaks the 20% limit, so the risk-managed row is shown at one lot."
    d.table(rows, f"One row is a position size on the test capital for {('the passing rules' if R['passed'] else 'all five rules')} "
                  f"({', '.join(names)}) run together, the same number of lots of each, at the 2021-12-31 contract values.",
            {"size": "risk-managed keeps the worst losing run at or under 20% of capital; all-in is the most margin allows.",
             "lots of each rule": "how many futures lots of every rule in the book.",
             "margin needed, Rs": "13% of the contract values held at once, an assumption, not a SPAN run.",
             "profit per month, Rs": "the book's holdout total divided by its months.",
             "worst losing run, Rs": "the deepest fall of the book's running total, day by day.",
             "worst losing run, % of capital": "the same as a share of the test capital."},
            f"at the risk-managed size of {plural(B5['risk'], 'lot')} each the book makes Rs {B5['per_month1'] * B5['risk']:+,.0f} "
            f"a month and its worst run was Rs {B5['worst1'] * B5['risk']:,.0f}; all-in at {plural(B5['all_in'], 'lot')} the "
            f"same run costs Rs {B5['worst1'] * B5['all_in']:,.0f}.{note}")
    d.para(f"On margin, {'all five' if R['carry_one_lot_each'] == 5 else WORDS.get(R['carry_one_lot_each'], R['carry_one_lot_each']) + ' of the five'} "
           "can be carried at once with one lot each. TATAPOWER's 2021 lot "
           "is worth about 2.5 times the others', so in an equal-lot book it carries the most weight. Today's lots and 2026 "
           "contract values were not read (no download); single-stock margins are set per stock and are likely above 13%.")


def write_law(d, R):
    law, lawh, lt = R["law"], R["law_h"], R["law_train"]
    d.h("How many bets, and the Sharpe law")
    rows = []
    for lab, key, fmt in (("bets a year, all five", "bets_per_year_all_five", "{:,.1f}"),
                          ("edge per bet after cost, %", "edge_per_bet_pct", "{:+.4f}"),
                          ("spread per bet, %", "spread_per_bet_pct", "{:.4f}"),
                          ("Sharpe the law promises if bets were independent", "law_sharpe_if_independent", "{:.2f}"),
                          ("realised Sharpe of the equal-weight book", "realised_sharpe_equal_weight_book", "{:.2f}"),
                          ("average correlation of two rules' daily results", "mean_pairwise_correlation_of_daily_pnl", "{:.3f}"),
                          ("share of trading days with two or more bets", "days_two_or_more_trade_share_of_trade_days", "{:.3f}")):
        rows.append({"measure": lab, "TRAIN, in-sample (frozen file)": fmt.format(lt[key]),
                     "holdout": fmt.format(law[key]), "holdout, NIFTY-hedged": fmt.format(lawh[key])})
    d.table(rows, "One row is one input or output of the Sharpe law (return over its wobble, a year, grows with the square "
                  "root of the number of independent bets), for the five rules together.",
            {"measure": "what is measured.",
             "TRAIN, in-sample (frozen file)": "2010-2021, from the frozen file; flattering.",
             "holdout": "2022-2026, unhedged as registered.",
             "holdout, NIFTY-hedged": "the same with the NIFTY hedge."},
            f"the five produced about {law['bets_per_year_all_five']:,.0f} bets a year, as in TRAIN, but the edge per bet "
            f"fell from {lt['edge_per_bet_pct']:+.4f}% to {law['edge_per_bet_pct']:+.4f}%, so the law's Sharpe fell from "
            f"{lt['law_sharpe_if_independent']:.2f} to {law['law_sharpe_if_independent']:.2f} and the book realised "
            f"{law['realised_sharpe_equal_weight_book']:.2f}.")


def write_breakeven(d, R, docC, five):
    G = R["grade"]
    d.h("Break-even spread")
    rows = []
    for s in five:
        g = G[s]
        m = g["st"]["mean"]
        f = docC["train_numbers"][s]["rule_on_train_in_sample"]
        rows.append({"stock": s, "break-even spread, % of the price": pc(m) if m > 0 else "none: loses before any spread",
                     "average entry price in the holdout, Rs": f"{g['avg_entry']:,.2f}",
                     "break-even spread, Rs per share": f"{m * g['avg_entry']:.2f}" if m > 0 else "none",
                     "TRAIN break-even spread, % (in-sample)": f"{f['mean_net_pct']:+.3f}"})
    pos = [s for s in five if G[s]["st"]["mean"] > 0]
    d.table(rows, "One row is one frozen rule: the widest bid-ask spread its holdout profit could pay, half on the way in and "
                  "half on the way out, before it stops making money after cost.",
            {"stock": "the frozen name.",
             "break-even spread, % of the price": "the holdout profit per trade after cost, the spread it could absorb.",
             "average entry price in the holdout, Rs": "the average official close the rule entered at.",
             "break-even spread, Rs per share": "the same spread in rupees per share at that price.",
             "TRAIN break-even spread, % (in-sample)": "what TRAIN promised, for comparison."},
            ("none of the five has any room for a spread: each loses money after the statutory cost alone."
             if not pos else f"{len(pos)} of the five could pay some spread ({', '.join(pos)}); the gap between the averaged "
                             "close and the last trade, which the live check file measures, eats into the same room."))


def write_options(d, R, five):
    O = R["opt"]
    d.h("Options comparison (modelled, never the grade)")
    d.para(f"The same signal with a bought at-the-money option instead of futures: a call for a long, a put for a short, "
           f"bought at the close and sold at the next open. No single-stock option prices are on disk, so each is priced by "
           f"Black-Scholes at the stock's last-20-day realised volatility, the first monthly expiry after the exit, and "
           f"an ASSUMED bid-ask spread of {OPT_SPREAD_PCT:.0f}% of the premium on top of the discount broker's charges.")
    rows = []
    for s in five:
        o = O[s]
        st = o["st"]
        rows.append({"stock": s, "trades": str(st["n"]), "trades that made money after cost": of(st["won"], st["n"]),
                     "profit per trade after cost, % of premium": pc(o["mean_pct_premium"], 2),
                     "profit per trade, Rs per lot": rr(st["mean"]), "luck-wobble (t-stat)": tt(st["t"]),
                     "premium paid, % of the stock price": f"{o['premium_pct_price'] * 100:.2f}",
                     "break-even option spread, % of premium":
                         f"{o['breakeven_spread'] * 100:.2f}" if np.isfinite(o["breakeven_spread"]) and o["breakeven_spread"] > 0
                         else "none"})
    d.table(rows, "One row is one frozen rule traded with a bought option instead of futures, every holdout signal, after "
                  "costs and the assumed spread; a lot is the 2021-12-31 lot scaled to its 2021-12-31 contract value.",
            {"stock": "the frozen name.",
             "trades": "holdout trades with a volatility estimate, a count.",
             "trades that made money after cost": "trades above 0 after cost, of all.",
             "profit per trade after cost, % of premium": "the average trade as a share of the premium paid.",
             "profit per trade, Rs per lot": "the same in rupees for one lot at the 2021-12-31 contract value.",
             "luck-wobble (t-stat)": "the average divided by how much luck alone moves it.",
             "premium paid, % of the stock price": "the average at-the-money premium as a share of the share price.",
             "break-even option spread, % of premium": "the widest full spread at which the option version breaks even."},
            "a bought option pays a night of time decay on every trade and captures only about half of the move, so the "
            "option version is worse than futures; it is shown for comparison only.")


def write_survivorship(d, R, five):
    pl, cv = R["pl"], R["cover"]
    d.h("Survivorship: who left F&O during the holdout")
    left = pl[pl["stop"].notna()]
    back = pl[pl["reentry"].notna()]
    ended = pl[pl["last_raw"] < pd.Timestamp(HOLD_END)]
    rows = [{"what was checked": "holdout trading days (NIFTY's calendar, 2022-01-03 to 2026-05-15)", "count": f"{cv['hold_days']:,}"},
            {"what was checked": "of those, days with rows in the per-date F&O file", "count": of(cv["present"], cv["hold_days"])},
            {"what was checked": f"days with no rows (pre-expiry days, {cv['missing_first']} to {cv['missing_last']})",
             "count": f"{cv['missing']:,}"},
            {"what was checked": f"stocks of the 165 listed on the first entry day, {cv['first_entry']}",
             "count": of(165 - len(cv["not_listed_first"]), 165)},
            {"what was checked": "stocks that left the F&O list during the holdout and stopped", "count": of(len(left), 165)},
            {"what was checked": "of those, listed again later (reported, not traded)", "count": str(len(back))},
            {"what was checked": "stocks whose eod2 prices end before 2026-05-15", "count": str(len(ended))},
            {"what was checked": "trades kept from a stock's last listed day to its exit", "count": str(int(pl["kept_last_listed_trades"].sum()))}]
    five_left = [s for s in five if pd.notna(pl.loc[s, "stop"])]
    d.table(rows, "One row is one survivorship fact about the per-date F&O symbol file and the 165 stocks.",
            {"what was checked": "the fact.", "count": "how many, a count or a share."},
            ("all five frozen names stayed in F&O to the end of the holdout, so survivorship does not touch the grade."
             if not five_left else
             f"{WORDS.get(len(five_left), len(five_left))} of the five left the F&O list during the holdout and took no "
             "trade after it ("
             + "; ".join(f"{s} from {dstr(pl.loc[s, 'stop'])}" for s in sorted(five_left, key=lambda x: pl.loc[x, 'stop']))
             + "), which is why they have fewer trades; "
             + (", ".join(s for s in five if s not in five_left) + " stayed listed throughout.")),
            f"the file covers {cv['file_first']} to {cv['file_last']} on {cv['file_dates']:,} dates; a stock absent on a day "
            "with no rows at all is not counted as leaving.")
    fe = R["final_expiry"]
    five_fe = ", ".join(f"{s} {n}" for s, n in fe["five"].items()) or "none"
    d.para(f"Of the {int(pl['kept_last_listed_trades'].sum())} trades kept between a stock's last listed day and its exit, "
           f"{fe['total']} (in {plural(fe['stocks'], 'stock')}) were entered on or after that stock's final monthly expiry, "
           "when no next-month contract existed to hold overnight, so a futures trader could not have placed them; the "
           f"literal rule keeps them. Among the five: {five_fe}.")


def write_preopen(d):
    d.h("The exit price: the cash auction, not the futures open")
    d.para("Source: Web - https://upstox.com/announcements/updates/nse-s-pre-open-session-for-futures-live-from-8-december/ and "
           "https://www.angelone.in/news/market-updates/nse-begins-new-f-o-pre-open-trading-window-today-8-december-2025 "
           "(web-sourced, validate before quoting; NSE's own page did not load).")
    d.para("They say NSE began a pre-open call auction for futures on 8 December 2025: current-month stock and index futures "
           "(next-month in the last five trading days before expiry), orders 09:00 to a random close at 09:07-09:08, matching "
           "to 09:12; options are excluded, and so are futures of a stock with a corporate action that day.")
    d.para("They cite NSE circular NSE/FAOP/71092 of 3 November 2025, under SEBI's circular of 29 May 2025. So for 2022 to "
           "early December 2025 a stock future had no auction: its open was the first continuous trade at 09:15.")
    d.para("This holdout prices every exit at eod2's open, the cash market's auction price, and every entry at the cash "
           "official close: cash prices stand in for the futures over the night. The futures open can differ from the cash "
           "auction by the basis and by the noise of the first trades, so a futures trader's exit would not be this price.")


def write_live_check(d):
    d.h("Live check: the close, the last trade and the next open")
    d.para("results/stock_close_log_c.csv is ready, header only, for CHOLAFIN, BALKRISIND, TATAPOWER, JKCEMENT and RAIN "
           "over about ten sessions; BALKRISIND, JKCEMENT and RAIN no longer have futures, so their rows measure the cash "
           "close only.")
    d.para("How to fill it in. Each session, write one row per name with the date, the price at 15:25 and the last trade "
           "at about 15:29. After 15:30 your broker's quote screen shows both the last trade and NSE's official close, so "
           "copy the official close beside them. Next morning, in the pre-open session from 09:00 to 09:08, note the "
           "indicative open near 09:07, then the official open once it is set, and put anything odd in the note column.")


def write_forward(d, R):
    d.h("Forward ledger")
    lg = R["ledger"]
    d.para("25c_stock_forward.py runs freeze C's five rules on every trade entered after the holdout, from the 2026-05-15 "
           "close on, and writes one row per trade to results/stock_forward_ledger_c.csv. It checks freeze C's hash first, "
           "never pulls eod2 or downloads anything, and says how far the files on disk reach.")
    if lg is not None and len(lg):
        rows = []
        for s, g in lg.groupby("symbol", sort=False):
            rows.append({"stock": s, "trades in the ledger": str(len(g)), "first entry": str(g["date_in"].min()),
                         "last exit": str(g["date_out"].max()),
                         "profit after cost so far, Rs per lot": rr(float(g["profit_after_cost_rs"].sum()))})
        src = lg["nifty_source"].astype(str)
        first_y = lg.loc[src.str.contains("yahoo"), "date_in"].min() if src.str.contains("yahoo").any() else None
        d.para(f"How far the files on disk reach: eod2 was last updated {str(R['state']['last_update'])[:10]}, so the "
               f"ledger's last exit is {lg['date_out'].max()}. NIFTY's frozen file, data/NIFTY 50_day.csv, ends 2026-05-19; "
               + (f"NIFTY values after that come from data/NIFTY 50_yahoo_daily.csv (first used by the trade entered "
                  f"{first_y}), which matched the frozen file to 0.01 points on every shared day since 2022; each row names "
                  "its source."
                  if first_y else "every row is priced on the frozen NIFTY file."))
        d.table(rows, "One row is one frozen name's forward trades so far, from results/stock_forward_ledger_c.csv.",
                {"stock": "the frozen name.", "trades in the ledger": "forward trades recorded, a count.",
                 "first entry": "the first entry day in the ledger.", "last exit": "the last exit day in the ledger.",
                 "profit after cost so far, Rs per lot": "the trades added up, one lot at the 2021-12-31 contract value."},
                f"{len(lg)} forward trades are in the ledger so far, from the two names still in F&O; BALKRISIND, JKCEMENT "
                "and RAIN left the list during the holdout and take none. It is a record to read as it grows, not yet a "
                "test.")
    else:
        d.para("The ledger has no rows yet.")
    d.para("Command, once a week, after the freeze-A agent's pull has refreshed data/eod2_data (this script never pulls): "
           ".venv/bin/python 25c_stock_forward.py --save. Running it twice changes nothing, and a recorded row is never "
           "rewritten.")


def write_takeaways(d, R, five, yes):
    G, pl, B5 = R["grade"], R["pl"], R["book"]
    d.h("The three things to take away")
    pos_165 = int((pl["mean"] > 0).sum())
    pm = B5["per_month1"] * B5["risk"]
    near = [s for s in five if G[s]["verdict"].startswith("fails only")]
    near_txt = (f" {near[0]} came closest (t {G[near[0]]['st']['t']:.2f}) and missed only the 20% limit, by "
                f"Rs {G[near[0]]['sz']['dd_per_lot'] - CAPITAL * DD_LIMIT:,.0f} on its 2021 lot; hedged, the second "
                "futures cost leaves it almost nothing." if near else "")
    d.para(f"1. {'YES' if yes else 'NO'}. {len(R['passed'])} of freeze C's five rules passed the registered bar on "
           f"2022-2026.{near_txt} At one lot each the five {'make' if pm >= 0 else 'lose'} Rs {abs(pm):,.0f} a month on "
           f"The test capital, with a worst run of Rs {B5['worst1'] * B5['risk']:,.0f}"
           + (", more than 20% of capital." if not B5["fits"] else "."))
    d.para(f"2. The placebo answers the owner's question: the same rule makes money after cost on {pos_165} of 165 stocks, "
           f"and a random five matches the frozen five {R['random_share'] * 100:.0f}% of the time, so "
           + ("picking by TRAIN personality added nothing. " if not R["selection_adds"] else "the pick did add something. ")
           + "What little the five make sits on days the session continued the gap and on exits that printed at the "
             "day's extreme: NSE's official prices, not a personality.")
    d.para("3. Every price here is a cash official close or auction open, not a futures fill; the live check file measures "
           "how far the official close sits from the last trade, and the forward ledger keeps the rule honest from here: "
           ".venv/bin/python 25c_stock_forward.py --save")


if __name__ == "__main__":
    main()
