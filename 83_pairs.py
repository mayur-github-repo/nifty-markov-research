"""
Step 83 - pairs and ratio mean reversion on NSE futures: the classic statistical-arbitrage trade.

ROADMAP ROW 83 (research/roadmap.md, registered 2026-10-15 at the owner's request, before any spread was computed).
The report prints the row verbatim, read from the roadmap at run time. In short:
    x = ln(price A / price B); z = (x - mean of x over the previous 20 trading days) / sd of x over the same days.
    At a close where z >= +2 sell A and buy B; where z <= -2 buy A and sell B; equal rupee notional per leg.
    Exit at the first close where z has crossed 0, or after 10 trading days, whichever first. One position per pair.
    PAIRS: (1) BANKNIFTY / NIFTY on the 15:29 last-minute closes of the index minute files;
           (2) a book of eight stock pairs on eod2 daily closes (A first, B second):
               HDFCBANK/ICICIBANK, KOTAKBANK/AXISBANK, SBIN/BANKBARODA, TCS/INFY, HCLTECH/WIPRO,
               HINDALCO/VEDL, SUNPHARMA/CIPLA, MARUTI/M&M.
    SPLITS: index pair TRAIN 2015-2019, TEST 2020 to 2026-05; stock pairs TRAIN 2010-2019, TEST 2020 to 2026-09.
    COST: costs.futures_round_trip on each leg's notional plus a stated spread of 0.01% of notional per leg (index)
          and 0.03% (stock). Break-even reported.
    GATE: two cells, each TEST profit per trade after cost > 0 with t > 2.24 AND TRAIN > 0:
          (1) the index pair, t on its trades; (2) the stock book, t on the book's monthly profit.

HOW THE RULE IS CODED (choices the row left open, fixed before any trade was computed)
    pair-days     a pair's own calendar: days where both prices exist. Index pair: days with at least
                  mclib.MIN_BARS (300) one-minute bars in BOTH minute files, priced at the 15:29 bar's close.
                  Stock pair: days where both eod2 files have a close (a missing day skips the pair's day).
    z             m = mean of x over the 20 pair-days before today, s = sample standard deviation (ddof 1) over
                  the same 20 days; today is not in its own window. z = (x - m) / s.
    entry         at the signal close itself, when no position is open. z >= +2: sell A, buy B ("short the
                  ratio"). z <= -2: buy A, sell B ("long the ratio").
    exit          checked at each later close: a short-ratio trade exits at the first close with z <= 0, a
                  long-ratio trade at the first close with z >= 0; otherwise at the 10th pair-day after entry.
    re-entry      no new entry at the close where a trade exits; the next possible entry is the next close.
                  Signal closes skipped this way are counted and reported.
    windows       the simulation runs continuously; each trade belongs to the window of its EXIT date, the same
                  convention as the book's monthly profit ("trades closed that month"). Entries start on the
                  first day of TRAIN (stock look-backs may use late-2009 closes). Trades still open when the data
                  end are dropped and counted.
    rupees        Rs 15 lakh of notional per leg on every trade (about one index futures lot at today's minimum
                  contract value). The discount broker charges no brokerage, so cost is a fixed share of notional and every
                  rupee figure scales in proportion to any other notional.
    profit        short ratio: N*(1 - A_exit/A_entry) + N*(B_exit/B_entry - 1); long ratio: the mirror.
                  cost per trade = futures_round_trip(N) on each leg + spread * N on each leg (index 0.01%,
                  stock 0.03%), the registered spread read literally as one charge per leg per round trip.
    prices        index spot and stock cash closes stand in for the futures. The futures carry (the interest-rate
                  premium of a future over spot) is not charged: the long leg pays it and the short leg earns it on
                  equal notional, so it roughly cancels; it is not in costs.py either.
    t             mean / (sd / sqrt(n)), sd with ddof 1. Book: on every calendar month of the window, months
                  with no closed trade counted as zero.

AMENDED AT REVIEW (forced by the data, decided from a price check before any trade was computed)
    VEDL's eod2 close falls from 773.60 on 2026-04-29 to 271.55 on 2026-04-30 (open 289.50), a 65% one-day fall,
    while HINDALCO moved -2.7%. That is a corporate action eod2 does not adjust (it adjusts splits and bonuses only),
    the size of Vedanta's demerger, not a price anyone could trade through. HINDALCO/VEDL pair-days from 2026-04-30
    on are skipped; a trade open at the 2026-04-29 close would be dropped as open at the end of that pair's data.
    The book's TEST figure without this exclusion is printed in one line beside the graded one.

Run:  .venv/bin/python 83_pairs.py            prints the report
      .venv/bin/python 83_pairs.py --save     also writes results/83_pairs.md and results/83_trades.csv
      .venv/bin/python 83_pairs.py --peek     prints the first trades of HDFCBANK/ICICIBANK with their z values
"""
import argparse
import textwrap

import numpy as np
import pandas as pd

import costs
import mclib
from mclib import Report, worst_run_rs, size_on_capital, sizing_table, rs, of, MIN_BARS, MARGIN_PCT, CAPITAL, DD_LIMIT

ROOT = mclib.ROOT
DATA = mclib.DATA
EOD2 = DATA / "eod2_data" / "daily"
ROADMAP = ROOT / "research" / "roadmap.md"
TRADES_CSV = mclib.RESULTS / "83_trades.csv"

LOOKBACK = 20            # pair-days in the z window (registered)
ENTRY_Z = 2.0            # registered
EXIT_Z = 0.0             # "z has crossed 0" (registered)
MAX_HOLD = 10            # trading days (registered)
GATE_T = 2.24            # registered t bar for each of the two cells
N_LEG = 1_500_000        # rupees of notional per leg on every trade (see docstring, "rupees")
SPREAD = {"index": 0.0001, "stock": 0.0003}   # registered stated spread, share of notional per leg
INDEX_FILES = {"A": "NIFTY BANK_minute.csv", "B": "NIFTY 50_minute.csv"}   # A = BANKNIFTY, B = NIFTY
WIN = {"index": {"TRAIN": ("2015-01-01", "2019-12-31"), "TEST": ("2020-01-01", "2026-05-31")},
       "stock": {"TRAIN": ("2010-01-01", "2019-12-31"), "TEST": ("2020-01-01", "2026-09-30")}}
SINCE = "2024-01-01"
STOCK_PAIRS = [("HDFCBANK", "ICICIBANK"), ("KOTAKBANK", "AXISBANK"), ("SBIN", "BANKBARODA"), ("TCS", "INFY"),
               ("HCLTECH", "WIPRO"), ("HINDALCO", "VEDL"), ("SUNPHARMA", "CIPLA"), ("MARUTI", "M&M")]
DEMERGER = ("HINDALCO", "VEDL", "2026-04-30")   # AMENDED AT REVIEW: pair-days from this date on are skipped
NIFTY_LOT = 65           # today's NIFTY lot (77_monday_friday_strangle.py line 28; 76_weekly_otm_selling.py line 54)
MIN_INDEX_CONTRACT = 1_500_000   # Rs 15 lakh minimum index-derivative contract value (research/stock-futures-facts.md)


# ----------------------------------------------------------------------------- data
def index_closes() -> pd.DataFrame:
    """One row per day where both index minute files have >= MIN_BARS bars in 09:15-15:30: the 15:29 bar's close."""
    cols = {}
    for leg, fname in INDEX_FILES.items():
        mn = pd.read_csv(DATA / fname, parse_dates=["date"]).set_index("date").sort_index()
        mn = mn.between_time("09:15", "15:30")
        day = mn.index.normalize()
        bars = mn.groupby(day).size()
        last = mn[mn.index.strftime("%H:%M") == "15:29"]
        c1529 = pd.Series(last["close"].to_numpy(), index=last.index.normalize())
        c1529 = c1529[~c1529.index.duplicated(keep="last")]
        ok = bars[bars >= MIN_BARS].index
        cols[leg] = c1529.reindex(ok).dropna()
    df = pd.concat(cols, axis=1, join="inner").sort_index()
    df.index.name = "date"
    return df


def stock_close(sym: str) -> pd.Series:
    df = pd.read_csv(EOD2 / f"{sym.lower()}.csv", parse_dates=["Date"]).set_index("Date").sort_index()
    s = df["Close"].astype(float)
    s = s[~s.index.duplicated(keep="last")]
    return s.loc["2009-01-01":]


def stock_pair(a: str, b: str, amended: bool = True) -> pd.DataFrame:
    df = pd.concat({"A": stock_close(a), "B": stock_close(b)}, axis=1, join="inner").dropna().sort_index()
    df = df[(df["A"] > 0) & (df["B"] > 0)]
    if amended and (a, b) == DEMERGER[:2]:
        df = df[df.index < pd.Timestamp(DEMERGER[2])]
    df.index.name = "date"
    return df


# ----------------------------------------------------------------------------- the registered rule
def zscores(px: pd.DataFrame) -> pd.Series:
    x = np.log(px["A"] / px["B"])
    m = x.rolling(LOOKBACK).mean().shift(1)
    s = x.rolling(LOOKBACK).std(ddof=1).shift(1)
    z = (x - m) / s
    z[~(s > 0)] = np.nan
    return z


def simulate(px: pd.DataFrame, kind: str, first_entry: str, label: str):
    """Run the registered rule on one pair. Returns (trades DataFrame, dict of counters)."""
    z = zscores(px).to_numpy()
    a, b, dates = px["A"].to_numpy(), px["B"].to_numpy(), px.index
    first = pd.Timestamp(first_entry)
    leg_cost = costs.futures_round_trip(N_LEG) + SPREAD[kind] * N_LEG
    trades, pos, suppressed = [], None, 0
    for i in range(len(px)):
        zi = z[i]
        if pos is not None:
            held = i - pos["i"]
            crossed = np.isfinite(zi) and ((pos["side"] < 0 and zi <= EXIT_Z) or (pos["side"] > 0 and zi >= EXIT_Z))
            if crossed or held >= MAX_HOLD:
                j, e = i, pos["i"]
                move = pos["side"] * ((a[j] / a[e] - 1) - (b[j] / b[e] - 1))    # share of one leg's notional
                trades.append({"pair": label, "side": "short ratio" if pos["side"] < 0 else "long ratio",
                               "entry_date": dates[e], "exit_date": dates[j], "hold_days": held,
                               "z_entry": z[e], "z_exit": zi, "exit_reason": "z crossed 0" if crossed else "10 days",
                               "pnl_rs": N_LEG * move - 2 * leg_cost, "_move": move})
                assert abs(z[e]) >= ENTRY_Z, (label, dates[e])
                assert crossed or held == MAX_HOLD, (label, dates[j])
                pos = None
                if np.isfinite(zi) and abs(zi) >= ENTRY_Z:
                    suppressed += 1          # a signal at an exit close: not taken (re-entry rule)
            continue
        if dates[i] < first or not np.isfinite(zi):
            continue
        if zi >= ENTRY_Z:
            pos = {"i": i, "side": -1}       # sell A, buy B
        elif zi <= -ENTRY_Z:
            pos = {"i": i, "side": +1}       # buy A, sell B
    t = pd.DataFrame(trades, columns=["pair", "side", "entry_date", "exit_date", "hold_days", "z_entry", "z_exit",
                                      "exit_reason", "pnl_rs", "_move"])
    info = {"open_at_end": int(pos is not None), "suppressed": suppressed, "days": len(px),
            "first_day": dates[0], "last_day": dates[-1],
            "open_entry": dates[pos["i"]] if pos is not None else None}
    return t, info


def label_windows(t: pd.DataFrame, kind: str) -> pd.DataFrame:
    t = t.copy()
    t["window"] = ""
    for w, (s, e) in WIN[kind].items():
        t.loc[(t["exit_date"] >= s) & (t["exit_date"] <= e), "window"] = w
    return t


# ----------------------------------------------------------------------------- statistics
def tstat(x) -> float:
    x = np.asarray(x, float)
    if len(x) < 2 or np.std(x, ddof=1) == 0:
        return float("nan")
    return float(np.mean(x) / (np.std(x, ddof=1) / np.sqrt(len(x))))


def months_in(s: str, e: str) -> pd.PeriodIndex:
    return pd.period_range(pd.Timestamp(s).to_period("M"), pd.Timestamp(e).to_period("M"), freq="M")


def monthly(t: pd.DataFrame, s: str, e: str) -> pd.Series:
    """Profit of trades closed in each calendar month of [s, e], zero for months with none."""
    m = t.groupby(t["exit_date"].dt.to_period("M"))["pnl_rs"].sum()
    return m.reindex(months_in(s, e), fill_value=0.0)


def summary(t: pd.DataFrame, s: str, e: str) -> dict:
    """Trade statistics for trades that EXIT in [s, e]."""
    w = t[(t["exit_date"] >= s) & (t["exit_date"] <= e)].sort_values(["exit_date", "pair"])
    n = len(w)
    mon = monthly(w, s, e)
    out = {"trades": n, "win": int((w["pnl_rs"] > 0).sum()), "per_trade": w["pnl_rs"].mean() if n else np.nan,
           "t_trades": tstat(w["pnl_rs"]), "hold": w["hold_days"].mean() if n else np.nan,
           "worst_trade": w["pnl_rs"].min() if n else np.nan, "worst_run": worst_run_rs(w["pnl_rs"]),
           "total": w["pnl_rs"].sum(), "months": len(mon), "per_month": mon.mean(), "t_months": tstat(mon),
           "zero_months": int((mon == 0).sum()), "be_leg_pct": (w["_move"].mean() / 2 * 100) if n else np.nan,
           "crossed": int((w["exit_reason"] == "z crossed 0").sum())}
    return out


def fmt_rs(x) -> str:
    return rs(x) if np.isfinite(x) else "n/a"


def fmt_t(x) -> str:
    return f"{x:+.2f}" if np.isfinite(x) else "n/a"


# ----------------------------------------------------------------------------- report helpers
def wrap(rep: Report, text: str):
    rep.text(textwrap.fill(text, 140, break_on_hyphens=False))


def table(rep: Report, before: str, df: pd.DataFrame, after: str, index=True):
    wrap(rep, before)
    rep.text("")
    rep.table(df, index=index)
    rep.text("")
    wrap(rep, "What this table says: " + after)
    rep.text("")


def window_rows(t: pd.DataFrame, kind: str, monthly_t: bool) -> pd.DataFrame:
    rows = []
    spans = [("TRAIN",) + WIN[kind]["TRAIN"], ("TEST",) + WIN[kind]["TEST"],
             ("since 2024 (inside TEST)", SINCE, WIN[kind]["TEST"][1])]
    for name, s, e in spans:
        m = summary(t, s, e)
        r = {"window": name, "trades": m["trades"], "won": of(m["win"], m["trades"]) if m["trades"] else "0",
             "average days held": f"{m['hold']:.1f}" if m["trades"] else "n/a",
             "profit per trade, Rs": fmt_rs(m["per_trade"]), "t (trades)": fmt_t(m["t_trades"]),
             "profit per month, Rs": fmt_rs(m["per_month"])}
        if monthly_t:
            r["t (months)"] = fmt_t(m["t_months"])
        r["worst trade, Rs"] = fmt_rs(m["worst_trade"])
        r["worst run, Rs"] = f"-{m['worst_run']:,.0f}"
        rows.append(r)
    return pd.DataFrame(rows).set_index("window")


def by_year(t: pd.DataFrame, kind: str) -> pd.DataFrame:
    s, e = WIN[kind]["TRAIN"][0], WIN[kind]["TEST"][1]
    w = t[(t["exit_date"] >= s) & (t["exit_date"] <= e)]
    rows = []
    for y, g in w.groupby(w["exit_date"].dt.year):
        rows.append({"year": int(y), "window": "TRAIN" if y <= 2019 else "TEST", "trades": len(g),
                     "won": of((g["pnl_rs"] > 0).sum(), len(g)), "profit, Rs": rs(g["pnl_rs"].sum()),
                     "profit per trade, Rs": rs(g["pnl_rs"].mean())})
    return pd.DataFrame(rows).set_index("year")


def year_story(t: pd.DataFrame, kind: str) -> str:
    s, e = WIN[kind]["TRAIN"][0], WIN[kind]["TEST"][1]
    w = t[(t["exit_date"] >= s) & (t["exit_date"] <= e)]
    y = w.groupby(w["exit_date"].dt.year)["pnl_rs"].sum()
    tr, te = y[y.index <= 2019], y[y.index >= 2020]
    recent = w[w["exit_date"] >= SINCE]["pnl_rs"]
    return (f"{int((tr > 0).sum())} of {len(tr)} TRAIN years and {int((te > 0).sum())} of {len(te)} TEST years made money. "
            f"The best TEST year was {te.idxmax()} (Rs {te.max():+,.0f}) and the worst {te.idxmin()} (Rs {te.min():+,.0f}). "
            f"Since 2024 the total is Rs {recent.sum():+,.0f} over {len(recent)} trades.")


def pair_year_story(yp: pd.DataFrame) -> str:
    rec = yp[yp["exit_date"] >= SINCE].groupby("pair")["pnl_rs"].sum()
    te = yp[yp["window"] == "TEST"].groupby("pair")["pnl_rs"].sum()
    up = ", ".join(rec[rec > 0].sort_values(ascending=False).index)
    return (f"{int((te > 0).sum())} of 8 pairs made money over all of TEST and {int((rec > 0).sum())} of 8 since 2024 "
            f"({up if up else 'none'}). Most pairs swing between gains and losses of several lakh from year to year.")


def open_positions_per_day(book: pd.DataFrame, days: pd.DatetimeIndex) -> pd.Series:
    """How many pair positions were open at each close (entry close counted, exit close not)."""
    cnt = pd.Series(0, index=days)
    for _, r in book.iterrows():
        cnt[(days >= r["entry_date"]) & (days < r["exit_date"])] += 1
    return cnt


# ----------------------------------------------------------------------------- main
def run_all(amended: bool = True):
    ipx = index_closes()
    itr, iinfo = simulate(ipx, "index", WIN["index"]["TRAIN"][0], "BANKNIFTY/NIFTY")
    itr = label_windows(itr, "index")
    book, sinfo, spx = [], {}, {}
    for a, b in STOCK_PAIRS:
        lab = f"{a}/{b}"
        px = stock_pair(a, b, amended=amended)
        tr, info = simulate(px, "stock", WIN["stock"]["TRAIN"][0], lab)
        book.append(tr)
        sinfo[lab], spx[lab] = info, px
    book = label_windows(pd.concat(book, ignore_index=True), "stock")
    return ipx, itr, iinfo, book, sinfo, spx


def peek():
    a, b = STOCK_PAIRS[0]
    px = stock_pair(a, b)
    z = zscores(px)
    tr, info = simulate(px, "stock", WIN["stock"]["TRAIN"][0], f"{a}/{b}")
    pd.set_option("display.width", 200)
    print(tr.drop(columns="_move").head(5).to_string())
    for _, r in tr.head(2).iterrows():
        sl = z.loc[r["entry_date"]:r["exit_date"]]
        print(f"\n{r['side']} {r['entry_date'].date()} -> {r['exit_date'].date()}: z path", [round(v, 2) for v in sl])
        print(px.loc[r["entry_date"]:r["exit_date"]].to_string())
    print(info)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="write results/83_pairs.md and results/83_trades.csv")
    ap.add_argument("--peek", action="store_true", help="print the first trades of one stock pair and stop")
    args = ap.parse_args()
    if args.peek:
        peek()
        return

    ipx, itr, iinfo, book, sinfo, spx = run_all(amended=True)
    _, _, _, book_raw, sinfo_raw, _ = run_all(amended=False)

    leg_cost = {k: costs.futures_round_trip(N_LEG) + SPREAD[k] * N_LEG for k in SPREAD}
    leg_cost_pct = {k: v / N_LEG * 100 for k, v in leg_cost.items()}
    fut_pct = costs.futures_round_trip(N_LEG) / N_LEG * 100

    iw = {w: summary(itr, *WIN["index"][w]) for w in ("TRAIN", "TEST")}
    sw = {w: summary(book, *WIN["stock"][w]) for w in ("TRAIN", "TEST")}
    sw_raw_test = summary(book_raw, *WIN["stock"]["TEST"])
    pass_i = iw["TEST"]["per_trade"] > 0 and iw["TEST"]["t_trades"] > GATE_T and iw["TRAIN"]["per_trade"] > 0
    pass_s = sw["TEST"]["per_month"] > 0 and sw["TEST"]["t_months"] > GATE_T and sw["TRAIN"]["per_month"] > 0
    n_pass = int(pass_i) + int(pass_s)

    # sizes on the test capital: one "position" = one pair at N_LEG a leg, margin MARGIN_PCT of notional on each leg
    margin_pos = 2 * N_LEG * MARGIN_PCT / 100
    isz = size_on_capital(itr[itr["window"] == "TEST"]["pnl_rs"], margin_pos,
                          record_rs=itr[itr["window"] != ""].sort_values("exit_date")["pnl_rs"])
    stock_days = pd.DatetimeIndex(sorted(set().union(*[set(p.index) for p in spx.values()])))
    stock_days = stock_days[(stock_days >= WIN["stock"]["TRAIN"][0])]
    open_cnt = open_positions_per_day(book, stock_days)
    test_days = open_cnt[open_cnt.index >= WIN["stock"]["TEST"][0]]
    peak_open = int(open_cnt.max())
    fit_positions = int(CAPITAL // margin_pos)
    book_rec = book[book["window"] != ""].sort_values(["exit_date", "pair"])["pnl_rs"]
    book_dd = worst_run_rs(book_rec)

    rep = Report("83_pairs", "Step 83 - pairs and ratio mean reversion on NSE futures", save=args.save)

    # ---------------- first line
    verdict = "YES" if n_pass == 2 else ("NO" if n_pass == 0 else "PARTLY")
    i_month_risk = iw["TEST"]["per_month"] * isz["risk_lots"]
    rep.headline = (f"Is it working after cost? {verdict} ({n_pass} of 2 cells pass). Index pair "
                    f"{'earns' if i_month_risk >= 0 else 'loses'} Rs {abs(i_month_risk):,.0f} a month on the test capital, "
                    f"worst run Rs {isz['risk_dd']:,.0f}; stock book (too big for the test capital) "
                    f"{'earns' if sw['TEST']['per_month'] >= 0 else 'loses'} Rs {abs(sw['TEST']['per_month']):,.0f} a month, "
                    f"worst run Rs {book_dd:,.0f}.")
    print("\n" + rep.headline)

    rep.text("Terms are explained in plain words in GLOSSARY.md (project root). Every rupee figure is after the discount broker's "
             "charges and the stated spread.")
    rep.text("")
    wrap(rep, f"In one paragraph: neither cell passes. The BANKNIFTY/NIFTY ratio did not snap back in TEST; it lost "
              f"Rs {abs(iw['TEST']['per_trade']):,.0f} a trade after cost (t {fmt_t(iw['TEST']['t_trades'])}, {iw['TEST']['trades']} trades), "
              f"and would have lost money even at zero cost. The eight-pair stock book made money in TEST, Rs "
              f"{sw['TEST']['per_month']:+,.0f} a month at Rs {N_LEG / 1e5:.0f} lakh a leg per pair, but its t of "
              f"{fmt_t(sw['TEST']['t_months'])} is just under the registered {GATE_T}, its profit has shrunk from TRAIN "
              f"(Rs {sw['TRAIN']['per_month']:+,.0f} a month) to TEST and again since 2024, and the whole book needs far more margin "
              f"than the test capital. Index rupees are at {isz['risk_lots']} position of Rs {N_LEG / 1e5:.0f} lakh a leg (the 'risk-managed' "
              f"size, which in fact breaks the 20% limit); stock-book rupees are for all eight pairs at once, also Rs "
              f"{N_LEG / 1e5:.0f} lakh a leg.")
    rep.text("")
    rep.h("The registered rule (roadmap row 83, verbatim)")
    row = [l for l in ROADMAP.read_text().splitlines() if l.startswith("| 83 |")]
    rep.text("```\n" + (row[0] if row else "(row 83 not found in research/roadmap.md)") + "\n```")
    rep.text("")

    # ---------------- plain words
    rep.h("What the rule does, in plain words")
    wrap(rep, "Two prices that usually move together are compared through their ratio. x is the natural log of price A divided "
              "by price B. Each day x is compared with its own average over the previous 20 trading days and divided by "
              "how much it wobbled over those days (the standard deviation; see GLOSSARY.md). That number is z. A z of +2 "
              "means A has run unusually far ahead of B.")
    wrap(rep, "At a close where z is +2 or more, the rule sells A and buys B, betting the gap closes. At z of -2 or less it "
              "does the opposite. Both legs get the same rupees. The trade ends at the first close where z gets back to "
              "zero (or past it), or after 10 trading days, whichever comes first. One position per pair at a time.")
    wrap(rep, f"Pair (1) is BANKNIFTY against NIFTY, priced at the 15:29 one-minute close; {iinfo['days']:,} days from "
              f"{iinfo['first_day'].date()} to {iinfo['last_day'].date()} had at least {MIN_BARS} one-minute bars in both files. "
              "Pair (2) is a book of eight same-sector stock pairs on eod2's daily closes (adjusted for splits and bonuses, "
              "not for dividends). A is always the first name.")
    wrap(rep, f"Rupees: every trade puts Rs {N_LEG / 1e5:.0f} lakh on each leg, about one index futures lot at today's minimum "
              f"contract value. Cost per trade: costs.futures_round_trip on each leg ({fut_pct:.4f}% of the leg's value) plus the "
              f"stated spread ({SPREAD['index'] * 100:.2f}% a leg for the index pair, {SPREAD['stock'] * 100:.2f}% for stocks). "
              f"That is Rs {2 * leg_cost['index']:,.0f} a trade for the index pair and Rs {2 * leg_cost['stock']:,.0f} for a stock pair.")
    rep.text("")

    rep.h("Choices the row left open, fixed before any trade was computed")
    for line in [
        "z window: the 20 pair-days before the signal day (the signal day is not in its own average); sample standard "
        "deviation. A pair-day is a day where both prices exist; a stock day missing from eod2 skips that pair's day.",
        "Entry is at the signal close itself. Exit is checked from the next close on: a trade that sold A exits at the first "
        "close with z at or below 0, one that bought A at the first close with z at or above 0, else at the 10th pair-day.",
        f"No new entry at the close where a trade ends; the next chance is the next close. This skipped "
        f"{iinfo['suppressed']} index signal(s) and {sum(v['suppressed'] for v in sinfo.values())} stock signal(s) in the whole record.",
        "Each trade is counted in the window of the day it CLOSED, the same rule the stock book's monthly profit uses. "
        f"Trades still open when the data end are dropped: {iinfo['open_at_end']} index trade, "
        f"{sum(v['open_at_end'] for v in sinfo.values())} stock trade(s).",
        "The stated spread is read literally as one charge of 0.01% (index) or 0.03% (stock) of each leg's notional per round "
        "trip. research/stock-futures-facts.md recommends 0.03% per side for stock futures, which would be 0.03% more a leg; "
        "the break-even lines below show whether that matters.",
        "Spot index closes and stock cash closes stand in for the futures. Futures carry is not charged: on equal notional the "
        "long leg pays it and the short leg earns it, so it roughly cancels.",
        "Dividends are not adjusted in eod2. On an ex-dividend day the cash price drops by the dividend but the future does not, "
        "so a stock leg held over an ex-date is mis-marked by that dividend (small for most of these names, larger for VEDL).",
    ]:
        wrap(rep, "- " + line)
    rep.text("")

    rep.h("AMENDED AT REVIEW")
    v = spx["HINDALCO/VEDL"]
    wrap(rep, "One change forced by the data, decided from a price check before any trade was computed. VEDL's eod2 close falls "
              "from 773.60 on 2026-04-29 to 271.55 on 2026-04-30 (it opened at 289.50), a 65% fall in one day, while HINDALCO "
              "moved -2.7% that day. That is a corporate action (the size of Vedanta's demerger) that eod2 does not adjust; "
              "nobody could trade through it at those prices. So HINDALCO/VEDL pair-days from 2026-04-30 on are skipped "
              f"(the pair's data now end on {v.index[-1].date()}). The other one-day moves over 15% in the sixteen files (most "
              "on known market days such as March 2020, the 2017-10-25 bank recapitalisation and 2024-06-04 election results) "
              "do not gap the way a corporate action does, and all are kept.")
    wrap(rep, f"Without this exclusion the book's TEST would read Rs {sw_raw_test['per_month']:+,.0f} a month "
              f"(t {fmt_t(sw_raw_test['t_months'])} on {sw_raw_test['months']} months, {sw_raw_test['trades']} trades) instead of "
              f"Rs {sw['TEST']['per_month']:+,.0f} (t {fmt_t(sw['TEST']['t_months'])}, {sw['TEST']['trades']} trades).")
    rep.text("")

    # ---------------- the gate
    rep.h("The gate: does either cell pass?")
    g = []
    for cell, W, kind, tt in (("(1) BANKNIFTY / NIFTY", iw, "index", "t_trades"), ("(2) stock book, 8 pairs", sw, "stock", "t_months")):
        for w in ("TRAIN", "TEST"):
            s, e = WIN[kind][w]
            g.append({"cell": cell, "window": f"{w} {s[:7]} to {e[:7]}", "trades": W[w]["trades"],
                      "profit per trade, Rs": fmt_rs(W[w]["per_trade"]),
                      "profit per month, Rs": fmt_rs(W[w]["per_month"]),
                      "t used by the gate": fmt_t(W[w][tt]) + (" (trades)" if tt == "t_trades" else f" ({W[w]['months']} months)")})
    table(rep, "One row is one cell in one window. Columns: trades closed in the window; average profit per trade after cost; "
               "average profit per calendar month; and the t the gate reads (t is the average divided by its luck wobble; "
               f"above {GATE_T} means luck alone would rarely produce it). The index cell's t is on its trades, the book's on its "
               "monthly profit.",
          pd.DataFrame(g).set_index("cell"),
          f"cell (1) {'PASSES' if pass_i else 'FAILS'} and cell (2) {'PASSES' if pass_s else 'FAILS'}. "
          f"A pass needs TEST profit above zero with t above {GATE_T} and TRAIN profit above zero."
          + (f" The index TRAIN row shows the same figure per trade and per month only because it closed "
             f"{iw['TRAIN']['trades']} trades in {iw['TRAIN']['months']} months." if iw['TRAIN']['trades'] == iw['TRAIN']['months'] else ""))

    # ---------------- cell 1
    rep.h("Cell 1: BANKNIFTY / NIFTY")
    table(rep, "One row is one window; the last row is the part of TEST since 2024. Columns: trades closed; how many made money; "
               "average trading days held; average profit per trade; its t; average profit per calendar month; the worst single "
               "trade; the worst run (the largest fall of the running total from a high to a later low).",
          window_rows(itr, "index", monthly_t=False),
          f"in TEST the pair made Rs {iw['TEST']['per_trade']:+,.0f} a trade over {iw['TEST']['trades']} trades "
          f"(t {fmt_t(iw['TEST']['t_trades'])}); in TRAIN Rs {iw['TRAIN']['per_trade']:+,.0f} over {iw['TRAIN']['trades']}. "
          f"{iw['TEST']['crossed']} of the {iw['TEST']['trades']} TEST trades ended because z came back to zero; the rest hit the 10-day limit.")
    table(rep, "One row is one calendar year, by the day each trade closed. Columns: trades; how many made money; total profit; "
               "profit per trade.",
          by_year(itr, "index"), year_story(itr, "index"))
    be_i = iw["TEST"]["be_leg_pct"]
    wrap(rep, f"Break-even cost: TEST would break even at a cost of {be_i:+.4f}% of each leg's value per round trip, against the "
              f"{leg_cost_pct['index']:.4f}% charged here (charges {fut_pct:.4f}% plus spread {SPREAD['index'] * 100:.2f}%). "
              + ("A negative break-even means it loses money even with no cost at all." if be_i < 0 else
                 f"So the cost could be {be_i / leg_cost_pct['index']:.1f} times what is charged before TEST lost money."))
    rep.text("")

    # ---------------- cell 2
    rep.h("Cell 2: the stock book (eight pairs together)")
    table(rep, "One row is one window; the last row is the part of TEST since 2024. Columns as in cell 1, plus t on the monthly "
               "profit (the number the gate reads; months with no closed trade count as zero).",
          window_rows(book, "stock", monthly_t=True),
          f"in TEST the book made Rs {sw['TEST']['per_month']:+,.0f} a month (t {fmt_t(sw['TEST']['t_months'])} on "
          f"{sw['TEST']['months']} months, {sw['TEST']['zero_months']} with no closed trade) and Rs {sw['TEST']['per_trade']:+,.0f} "
          f"a trade over {sw['TEST']['trades']} trades.")
    prow = []
    for a, b in STOCK_PAIRS:
        lab = f"{a}/{b}"
        tp = book[book["pair"] == lab]
        for w, (ws, we) in (("TRAIN", WIN["stock"]["TRAIN"]), ("TEST", WIN["stock"]["TEST"]),
                            ("since 2024", (SINCE, WIN["stock"]["TEST"][1]))):
            m = summary(tp, ws, we)
            prow.append({"pair": lab, "window": w, "trades": m["trades"],
                         "won": of(m["win"], m["trades"]) if m["trades"] else "0",
                         "average days held": f"{m['hold']:.1f}" if m["trades"] else "n/a",
                         "profit per trade, Rs": fmt_rs(m["per_trade"]), "t (trades)": fmt_t(m["t_trades"]),
                         "worst trade, Rs": fmt_rs(m["worst_trade"]), "worst run, Rs": f"-{m['worst_run']:,.0f}",
                         "break-even cost, % a leg": f"{m['be_leg_pct']:+.4f}" if m["trades"] else "n/a"})
    pdf = pd.DataFrame(prow).set_index("pair")
    test_rank = pdf[pdf["window"] == "TEST"].copy()
    test_rank["_v"] = [summary(book[book["pair"] == p], *WIN["stock"]["TEST"])["per_trade"] for p in test_rank.index]
    best, worst = test_rank["_v"].idxmax(), test_rank["_v"].idxmin()
    table(rep, "One row is one pair in one window; 'since 2024' is the part of TEST from 2024-01-01 (not graded; the gate reads "
               "the book as a whole). Columns as above, plus the "
               "break-even cost: the cost per leg per round trip, as a percent of the leg's value, at which that pair's average "
               f"trade would make exactly zero (charged here: {leg_cost_pct['stock']:.4f}%).",
          pdf,
          f"the best pair in TEST was {best} (Rs {test_rank.loc[best, '_v']:+,.0f} a trade) and the worst {worst} "
          f"(Rs {test_rank.loc[worst, '_v']:+,.0f}). {int((test_rank['_v'] > 0).sum())} of 8 pairs made money per trade in TEST. "
          "With 50 to 150 trades a pair, single-pair t values under 2 are what luck alone often produces.")
    table(rep, "One row is one calendar year for the whole book, by the day each trade closed. Columns as in cell 1's year table.",
          by_year(book, "stock"), year_story(book, "stock"))
    yp = book[book["window"] != ""].copy()
    yp["year"] = yp["exit_date"].dt.year
    piv = yp.pivot_table(index="year", columns="pair", values="pnl_rs", aggfunc="sum", fill_value=0.0)
    piv = piv[[f"{a}/{b}" for a, b in STOCK_PAIRS]].map(lambda x: f"{x:+,.0f}")
    table(rep, "One row is one calendar year; each column is one pair's total profit that year in rupees (trades closed that year).",
          piv, pair_year_story(yp))
    be_s = sw["TEST"]["be_leg_pct"]
    wrap(rep, f"Break-even cost: the book's TEST would break even at {be_s:+.4f}% of each leg's value per round trip, against the "
              f"{leg_cost_pct['stock']:.4f}% charged here (charges {fut_pct:.4f}% plus spread {SPREAD['stock'] * 100:.2f}%). "
              + ("A negative break-even means it loses money even with no cost at all." if be_s < 0 else
                 f"So the cost could be {be_s / leg_cost_pct['stock']:.1f} times what is charged before TEST lost money."))
    rep.text("")

    # ---------------- sizes
    rep.h("Sizes on the test capital")
    wrap(rep, f"One position = one pair at Rs {N_LEG / 1e5:.0f} lakh a leg, Rs {2 * N_LEG / 1e5:.0f} lakh of notional in all. At the "
              f"project's margin assumption of {MARGIN_PCT:.0f}% of notional per futures leg (mclib.MARGIN_PCT) it ties up "
              f"Rs {margin_pos:,.0f} of margin, so the test capital carries {fit_positions} positions at once.")
    rep.text("")
    sizing_table(rep, isz, iw["TEST"]["per_month"], "month", unit="position", what="positions")
    rep.text("")
    over = int((test_days > fit_positions).sum())
    wrap(rep, f"The stock book cannot be carried whole on the test capital. It had up to {peak_open} pair positions open at once "
              f"(Rs {peak_open * margin_pos:,.0f} of margin at {MARGIN_PCT:.0f}%); on {of(over, len(test_days))} TEST days more than "
              f"{fit_positions} were open, so the test capital would have had to skip signals, and which ones it skipped would change the "
              f"result. The book's figures above are for the whole book at one position per pair: Rs {sw['TEST']['per_month']:+,.0f} "
              f"a month in TEST, worst run on record Rs {book_dd:,.0f} ({book_dd / CAPITAL * 100:.0f}% of the test capital).")
    rep.text("")

    # ---------------- feasibility
    rep.h("The test capital feasibility (reported, not graded)")
    nifty_last = float(ipx["B"].iloc[-1])
    bn_last = float(ipx["A"].iloc[-1])
    nifty_lot_val = NIFTY_LOT * nifty_last
    fz = [
        {"leg": "NIFTY future", "lot": f"{NIFTY_LOT} units (project files: rows 76, 77)",
         "one lot's value, Rs": f"{nifty_lot_val:,.0f}", f"margin at {MARGIN_PCT:.0f}%, Rs": f"{nifty_lot_val * MARGIN_PCT / 100:,.0f}"},
        {"leg": "BANKNIFTY future", "lot": "not established from project files; Rs 15 lakh minimum used",
         "one lot's value, Rs": f"about {MIN_INDEX_CONTRACT:,.0f}", f"margin at {MARGIN_PCT:.0f}%, Rs": f"{MIN_INDEX_CONTRACT * MARGIN_PCT / 100:,.0f}"},
        {"leg": "stock future, as the brief states", "lot": "about Rs 15 lakh minimum contract (see below)",
         "one lot's value, Rs": "about 1,500,000", f"margin at {MARGIN_PCT:.0f}%, Rs": f"{1_500_000 * MARGIN_PCT / 100:,.0f}"},
        {"leg": "stock future, as research/stock-futures-facts.md states", "lot": "set to Rs 5-the test capital at each review",
         "one lot's value, Rs": "median 631,260", f"margin at {MARGIN_PCT:.0f}%, Rs": f"{631_260 * MARGIN_PCT / 100:,.0f} (file: 133,886 at 20.4%)"},
    ]
    table(rep, f"One row is one futures leg. Columns: the lot; the value of one lot (NIFTY at its last 15:29 close in the file, "
               f"{nifty_last:,.2f} on {ipx.index[-1].date()}; BANKNIFTY was {bn_last:,.2f}); the margin one lot ties up at the "
               f"project's {MARGIN_PCT:.0f}%.",
          pd.DataFrame(fz).set_index("leg"),
          f"one index pair position (a NIFTY lot against a BANKNIFTY lot) is about Rs {(nifty_lot_val + MIN_INDEX_CONTRACT) / 1e5:.0f} "
          f"lakh of notional and Rs {(nifty_lot_val + MIN_INDEX_CONTRACT) * MARGIN_PCT / 100:,.0f} of margin, so the test capital carries 2. "
          "A stock pair at the brief's Rs 15 lakh a leg is the same, 2 positions. At the research file's median lot of Rs 6.3 "
          "lakh a leg it would be 6 positions at 13% (Rs 1.64 lakh a pair), but only 3 at that file's own median margin "
          "(Rs 1.34 lakh a leg, Rs 2.68 lakh a pair).")
    for line in [
        "Two sources disagree on stock-futures lot size, and this report does not settle it. The brief for this run says stock "
        "futures have had a minimum contract value of about Rs 15 lakh since late 2024 (SEBI; web-reported). The project's own "
        "research/stock-futures-facts.md (web research of 2026-10-04, marked there as web-sourced and to be validated) says the "
        "November 2024 increase to Rs 15-20 lakh applied to index derivatives only, that stock lots are still set so one lot is "
        "worth Rs 5-the test capital at each review (median Rs 6.3 lakh on 2026-10-03), that stock-futures margin is about 17.7% to 20% "
        "of value rather than 13%, and that NSE gives no margin offset between two different stocks. Validate before acting.",
        "Equal rupee notional cannot be met exactly with real lots: one lot of each stock is a different rupee amount, so a real "
        "pair is unequal by up to a lot's worth unless several lots are traded on each side.",
        "BANKNIFTY's lot today could not be established from the project's files: the only figure, 15 units in "
        "64_banknifty_close_dip.py, is for 2020-2024 and would make a lot worth well under the Rs 15 lakh minimum now. The table "
        "uses the minimum contract value instead.",
        "research/stock-futures-facts.md lists correlated index pairs among NSE's cross-margin cases, so a NIFTY/BANKNIFTY "
        "pair may get some margin relief; not checked or counted here.",
    ]:
        wrap(rep, "- " + line)
    rep.text("")

    # ---------------- post-mortem / verdict
    rep.h("Verdict")
    if n_pass == 2:
        wrap(rep, "Both cells pass the registered gate. Before any money: a forward paper ledger and the feasibility points above.")
    else:
        lines = [
            f"Cell (1), BANKNIFTY/NIFTY: {'PASS' if pass_i else 'FAIL'}. TEST Rs {iw['TEST']['per_trade']:+,.0f} a trade, "
            f"t {fmt_t(iw['TEST']['t_trades'])}, {iw['TEST']['trades']} trades; TRAIN Rs {iw['TRAIN']['per_trade']:+,.0f}, "
            f"{iw['TRAIN']['trades']} trades.",
            f"Cell (2), stock book: {'PASS' if pass_s else 'FAIL'}. TEST Rs {sw['TEST']['per_month']:+,.0f} a month, "
            f"t {fmt_t(sw['TEST']['t_months'])} on {sw['TEST']['months']} months ({sw['TEST']['trades']} trades); TRAIN "
            f"Rs {sw['TRAIN']['per_month']:+,.0f} a month.",
        ]
        for l in lines:
            wrap(rep, "- " + l)
        rep.text("")
        if not pass_s and sw["TEST"]["per_month"] > 0 and GATE_T - 0.5 < sw["TEST"]["t_months"] <= GATE_T:
            wrap(rep, f"The stock book misses narrowly: t {fmt_t(sw['TEST']['t_months'])} against {GATE_T}. Three choices fixed "
                      "before the run could move that t a little either way: no re-entry at an exit close "
                      f"({sum(v['suppressed'] for v in sinfo.values())} stock signals skipped over the whole record), dividends "
                      "not adjusted in eod2, and cash closes standing in for futures. None was changed after the result, and none "
                      "is re-run here: picking the reading that passes, after seeing the result, is exactly the tuning the "
                      "registration exists to stop. The one change made (VEDL's demerger) raised the book's TEST figure; without "
                      f"it t is {fmt_t(sw_raw_test['t_months'])}. A narrow miss on a shrinking profit is still a miss.")
            rep.text("")
        rep.h("Post-mortem (three lines)", level=3)
        for l in post_mortem(iw, sw, pass_i, pass_s, leg_cost_pct):
            wrap(rep, "- " + l)
    rep.text("")

    rep.h("Files")
    wrap(rep, "83_pairs.py (this test), results/83_pairs.md (this report), results/83_trades.csv (one row per trade: cell, pair, "
              "side, entry and exit dates, days held, z at entry and exit, why it ended, window, profit after cost in rupees at "
              f"Rs {N_LEG / 1e5:.0f} lakh a leg and as a percent of one leg). Runtime: a few seconds. Run: .venv/bin/python 83_pairs.py --save")

    if args.save:
        out = pd.concat([itr.assign(cell="index"), book.assign(cell="stock book")], ignore_index=True)
        out["pnl_pct_of_leg_after_cost"] = out["pnl_rs"] / N_LEG * 100
        out = out.drop(columns="_move")[["cell", "pair", "side", "entry_date", "exit_date", "hold_days", "z_entry", "z_exit",
                                          "exit_reason", "window", "pnl_rs", "pnl_pct_of_leg_after_cost"]]
        out["entry_date"] = out["entry_date"].dt.date
        out["exit_date"] = out["exit_date"].dt.date
        tmp = TRADES_CSV.with_suffix(".csv.tmp")
        out.round(4).to_csv(tmp, index=False)
        tmp.replace(TRADES_CSV)
        print(f"[saved {TRADES_CSV.relative_to(ROOT)}]")
    rep.save()


def post_mortem(iw, sw, pass_i, pass_s, leg_cost_pct):
    out = []
    if not pass_i:
        be = iw["TEST"]["be_leg_pct"]
        out.append(f"Index pair: TEST {iw['TEST']['per_trade']:+,.0f} a trade (t {fmt_t(iw['TEST']['t_trades'])}); break-even cost "
                   f"{be:+.4f}% a leg against {leg_cost_pct['index']:.4f}% charged"
                   + (", so the ratio's 2-sigma stretches did not reliably snap back within 10 days even before cost." if be <= 0
                      else ", so what reversion there is was too small or too rare to clear the gate."))
    if not pass_s:
        be = sw["TEST"]["be_leg_pct"]
        out.append(f"Stock book: TEST {sw['TEST']['per_month']:+,.0f} a month (t {fmt_t(sw['TEST']['t_months'])}); break-even cost "
                   f"{be:+.4f}% a leg against {leg_cost_pct['stock']:.4f}% charged"
                   + (", so these same-sector ratios did not mean-revert on a 20-day, 2-sigma, 10-day clock even before cost."
                      if be <= 0 else ", so there was some profit before cost, but too little for the cost or too noisy for the t bar."))
    out.append("Not tried and not to be tuned now: other windows, thresholds, pairs or hedge ratios; any of them needs its own "
               "registered row on data this run has not spent.")
    return out[:3]


if __name__ == "__main__":
    main()
