"""
ROW 89 - row 48's expiry-day short straddle, replicated on SENSEX weekly options (BSE).

THE ROW: research/roadmap.md row 89, registered 2026-10-15 before any SENSEX expiry-day price was read for it; the report
prints it as written, read at run time.

HOW THE ROW'S WORDS ARE APPLIED (fixed before any outcome was computed; printed in the report)
    data        BSE's daily F&O files in data/options/sensex/bse/, SENSEX index options only, as already parsed by
                sensex_loader's own readers (_parse_bse_old for the 2023 zips, _parse_bse_new for the UDiFF CSVs from
                2024-01) into row 70's cache data/options/sensex/cache/bse_sensex_daily.csv.gz (sensex_loader.bse_panel(),
                738 trading days, 2023-08-01 to 2026-07-31). Nothing is downloaded.
    days        every date whose BSE file lists a SENSEX option expiring that same date (every SENSEX expiry is a weekly
                one; the month's last one is also the monthly).
    traded      a contract traded that day if its contracts count is above zero and its BSE open price is above zero.
    index open  the day's first one-minute SENSEX index bar (stamped 09:15) from row 70's cache
                data/options/sensex/cache/codepyx23_SENSEX_index.csv.gz (to 2026-07-02); after that, Yahoo's daily open
                (data/SENSEX_yahoo_daily.csv, the file row 70 checked these against). Which one is used is counted.
    strike      K = the strike of the expiring contract where BOTH the call and the put traded that day, nearest the index
                open; a tie goes to the lower strike. No distance cap (the row sets none); the gap is reported.
    entry       SELL one call and one put at K at their BSE OPEN price (the day's first trade). Lot of 20 units.
    settlement  the expiry day's index close as printed in the BSE file: UDiFF files (2024 on) carry it as UndrlygPric
                (the median over the day's SENSEX rows; its spread is checked); in the 2023 zips an expiring contract's
                own-day 'Close' is the index (sensex_loader's note), so its median over that day's expiring rows is used.
                If neither exists: Yahoo's daily close, row 70's SENSEX daily close. Both are checked against Yahoo.
    payoff      premium (call open + put open) - |settlement - K|, a unit.
    cost        as row 48: costs.option_round_trip_bse(premium x 20, |settlement - K| x 20, legs=2), which also charges
                exchange fees on the settlement side (not a trade; a few rupees), PLUS a STATED half-spread of Rs 0.50 a
                unit per leg at the open, entry side only (held to settlement): 2 legs x 0.50 x 20 = Rs 20 a day.
    split       TRAIN expiry days to 2024-12-31; TEST 2025-01-01 on.
    gate        TEST profit per expiry day after cost above zero with t above 2 AND TRAIN above zero (t on rupees per
                lot a day: mean / (standard deviation / sqrt(n)), n - 1).
    break-even  the half-spread at which a period's mean is zero: mean(P&L with no spread) / (2 legs x 20), Rs a unit.
    sizing      the test capital; short-straddle margin 13% of notional (0.13 x index open x 20, row 48's assumption, not a
                SPAN run) averaged over TEST; risk-managed = the most lots whose worst run over the whole record stays
                at or under 20% of capital; all-in = the most lots the margin allows (mclib.size_on_capital).

Run:  .venv/bin/python 89_sensex_expiry_straddle.py [--save]
"""
import importlib.util
import textwrap

import numpy as np
import pandas as pd

import costs
import mclib
from mclib import Report, of, worst_run_rs

ROOT = mclib.ROOT
NAME = "89_sensex_expiry_straddle"
LOT, HALF_SPREAD, MARGIN_PCT = 20, 0.50, 0.13
TRAIN_END = pd.Timestamp("2024-12-31")
SINCE = pd.Timestamp("2024-01-01")
BAR = 2.0
WRAP = 140
YAHOO = ROOT / "data" / "SENSEX_yahoo_daily.csv"


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sl = _load("sensex_loader", "sensex_loader.py")


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def registered_row():
    for ln in (ROOT / "research" / "roadmap.md").read_text().splitlines():
        if ln.startswith("| 89 |"):
            return ln
    return "(row 89 not found in research/roadmap.md)"


def tstat(x):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 1 and x.std(ddof=1) > 0 else np.nan


# ------------------------------------------------------------------------------------------------------------ data
def index_opens():
    """The open of the bar stamped 09:15 on each day (the file also carries pre-open bars from 09:00 or 09:09)."""
    ix = sl.load_index()
    b = ix[ix.index.strftime("%H:%M") == "09:15"]
    o915 = pd.Series(b.open.to_numpy(float), index=b.index.normalize())
    return o915[~o915.index.duplicated()], ix.index.max()


def build(open_mode="rule"):
    pan = sl.bse_panel()
    y = pd.read_csv(YAHOO, parse_dates=["date"]).set_index("date")
    y.index = y.index.normalize()
    o915, ix_last = index_opens()
    days = sorted(pan.loc[pan.date == pan.expiry, "date"].unique())
    rows, drops = [], []
    for d in days:
        d = pd.Timestamp(d)
        day = pan[pan.date == d]
        ch = day[day.expiry == d]
        fmt = ch["format"].iloc[0]
        # index open
        if open_mode == "rule" and d in o915.index:
            O, o_src = float(o915[d]), "09:15 index bar"
        elif d in y.index:
            O, o_src = float(y.loc[d, "open"]), "Yahoo open"
        else:
            drops.append((d, "no index open")); continue
        # settlement: the index close in the BSE file
        if fmt == "new":
            u = day.underlying.dropna()
            S, s_src, s_spread = (float(u.median()), "BSE UndrlygPric", float(u.max() - u.min())) if len(u) else (np.nan, "", np.nan)
        else:
            c = ch.close.dropna()
            S, s_src, s_spread = (float(c.median()), "BSE 2023 zip own-day Close", float(c.max() - c.min())) if len(c) else (np.nan, "", np.nan)
        if not np.isfinite(S):
            if d in y.index:
                S, s_src, s_spread = float(y.loc[d, "close"]), "Yahoo close", np.nan
            else:
                drops.append((d, "no settlement")); continue
        # strike: both legs traded, nearest the index open, tie -> lower
        t = ch[(ch.contracts > 0) & (ch.open > 0)]
        c_open = t[t.type == "CE"].groupby("strike").open.first()
        p_open = t[t.type == "PE"].groupby("strike").open.first()
        both = c_open.index.intersection(p_open.index).sort_values()
        if len(both) == 0:
            drops.append((d, "no strike with both call and put traded")); continue
        dist = np.abs(both.to_numpy(float) - O)
        K = int(both[int(np.argmin(dist))])               # argmin takes the first, i.e. the lower strike on a tie
        listed = np.sort(ch.strike.unique())
        K0 = int(listed[int(np.argmin(np.abs(listed - O)))])
        ce, pe = float(c_open[K]), float(p_open[K])
        if max(ce, pe) > 0.05 * O:
            raise SystemExit(f"{d.date()}: an open price {max(ce, pe)} looks like an index level, not a premium")
        prem = ce + pe
        pay = abs(S - K)
        gross = (prem - pay) * LOT
        charges = costs.option_round_trip_bse(prem * LOT, pay * LOT, legs=2)
        entry_only = costs.option_round_trip_bse(prem * LOT, 0.0, legs=2)
        spread = 2 * HALF_SPREAD * LOT
        rows.append({"date": d, "weekday": d.day_name(), "year": d.year, "half": "TRAIN" if d <= TRAIN_END else "TEST",
                     "format": fmt, "open": O, "open_src": o_src, "yahoo_open": y.open.get(d, np.nan),
                     "settle": S, "settle_src": s_src, "settle_spread": s_spread, "yahoo_close": y.close.get(d, np.nan),
                     "K": K, "K0": K0, "K_minus_open": K - O, "call_open": ce, "put_open": pe, "premium": prem,
                     "payout": pay, "call_contracts": float(t[(t.type == "CE") & (t.strike == K)].contracts.sum()),
                     "put_contracts": float(t[(t.type == "PE") & (t.strike == K)].contracts.sum()),
                     "charges": charges, "settle_side_fee": charges - entry_only, "spread": spread,
                     "pnl_nospread": gross - charges, "pnl": gross - charges - spread})
    return pd.DataFrame(rows), pd.DataFrame(drops, columns=["date", "reason"]), len(days), ix_last


# ------------------------------------------------------------------------------------------------------------ tables
def line(label, g):
    x = g.pnl.to_numpy(float)
    return {"period": label, "expiry days": len(g), "premium Rs a lot": (g.premium * LOT).mean() if len(g) else np.nan,
            "payout Rs a lot": (g.payout * LOT).mean() if len(g) else np.nan,
            "Rs a lot a day": x.mean() if len(x) else np.nan, "t": tstat(x),
            "days positive %": (x > 0).mean() * 100 if len(x) else np.nan,
            "worst day Rs": x.min() if len(x) else np.nan, "worst run Rs": worst_run_rs(x),
            "break-even half-spread Rs": g.pnl_nospread.mean() / (2 * LOT) if len(g) else np.nan}


def main():
    args = mclib.cli_args()
    rep = Report(NAME, "Row 89 - row 48's expiry-day straddle on SENSEX weekly options (BSE)", save=args.save)
    r, drops, n_days, ix_last = build()
    alt = build(open_mode="yahoo")[0]
    tr, te = r[r.half == "TRAIN"], r[r.half == "TEST"]
    m_te, t_te, m_tr, t_tr = te.pnl.mean(), tstat(te.pnl), tr.pnl.mean(), tstat(tr.pnl)
    passes = bool(m_te > 0 and t_te > BAR and m_tr > 0)
    margin = float((MARGIN_PCT * te.open * LOT).mean())
    sz = mclib.size_on_capital(te.pnl.to_numpy(), margin, record_rs=r.pnl.to_numpy())
    write(rep, r, drops, n_days, ix_last, tr, te, m_te, t_te, m_tr, t_tr, passes, sz, alt)
    rep.save()


def write(rep, r, drops, n_days, ix_last, tr, te, m_te, t_te, m_tr, t_tr, passes, sz, alt):
    rep.answer(passes, m_te * sz["risk_lots"], "expiry day", sz["risk_dd"])
    say(rep, f"Per lot of 20 after cost: TEST (2025-01 on, {len(te)} expiry days) Rs {m_te:+,.0f} a day, t {t_te:+.2f}; "
             f"TRAIN (2023-08 to 2024-12, {len(tr)} days) Rs {m_tr:+,.0f} a day, t {t_tr:+.2f}; worst run Rs "
             f"{worst_run_rs(r.pnl):,.0f} a lot. Row 89 {'PASSES' if passes else 'FAILS'} its gate"
             + (", on the registered rule; like row 48 it is NOT CONFIRMED as tradeable" if passes else "")
             + ". It sells at each leg's first traded price of the day, and on NIFTY that first print was rich and gone "
               "within a minute (see 'The open-print caveat').")

    rep.h("What was tested, what happened, what it means")
    say(rep, "Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. "
             "Every rupee figure is after the discount broker's charges at BSE's rate (costs.option_round_trip_bse) and a stated "
             "half-spread of Rs 0.50 a unit on each leg at the open, per lot of 20 units unless it says otherwise.")
    say(rep, "What was tested. Row 48 sold NIFTY's at-the-money straddle (one call and one put at the same strike, both sold) "
             "at the first trade of each weekly expiry day and held it to that afternoon's settlement, when the options are "
             "paid out in cash at the index's closing level. You keep both premiums and pay out how far the index finished "
             "from the strike. This row does the same on SENSEX, the BSE index that still has weekly options, using BSE's "
             "own daily files.")
    gate_txt = "TEST is above zero with t above 2 and TRAIN is above zero" if passes else ", ".join(
        x for x, bad in (("TEST is not above zero", m_te <= 0), (f"TEST's t is not above {BAR:.0f}", t_te <= BAR),
                         ("TRAIN is not above zero", m_tr <= 0)) if bad)
    say(rep, f"What happened. {len(r)} expiry days were traded, {r.date.min().date()} to {r.date.max().date()}. TEST "
             f"(2025-01 on): Rs {m_te:+,.0f} a lot a day, t {t_te:+.2f}. TRAIN (to 2024-12): Rs {m_tr:+,.0f}, t "
             f"{t_tr:+.2f}. The t-stat is the luck-wobble count: how many times bigger the average is than the wobble luck "
             f"alone gives; above 2 means luck alone rarely does it. The worst day lost Rs {-r.pnl.min():,.0f} a lot "
             f"({r.loc[r.pnl.idxmin(), 'date'].date()}); the worst run (the largest fall of the running total from a high "
             f"point to a later low) was Rs {worst_run_rs(r.pnl):,.0f} a lot.")
    say(rep, f"What it means. Row 89 {'PASSES' if passes else 'FAILS'} its gate: {gate_txt}. "
             + ("A pass here is a pass at the first print of the day, the same catch that left row 48 'unconfirmed as "
                "tradeable': whether a retail order can sell at that print is not in any daily file."
                if passes else
                "The trade is graded at the first print of the day, its most favourable price, so a fill a minute later "
                "would be expected to do worse, not better."))

    rep.h("The rule, as registered (row 89, printed as written)")
    rep.text("```\n" + textwrap.fill(registered_row(), 118) + "\n```")

    rep.h("How the row's words were applied (fixed before any outcome was computed)")
    rep.text("```\nHOW THE ROW'S WORDS ARE APPLIED" + __doc__.split("HOW THE ROW'S WORDS ARE APPLIED")[1].split("Run:")[0].rstrip("\n")
             + "\n```")

    rep.h("The data behind it")
    oc = r.open_src.value_counts()
    sc = r.settle_src.value_counts()
    od = (r.open - r.yahoo_open).abs().dropna()
    od_both = (r[r.open_src == "09:15 index bar"].open - r[r.open_src == "09:15 index bar"].yahoo_open).abs().dropna()
    sd = (r.settle - r.yahoo_close).abs().dropna()
    off = r[r.K != r.K0]
    dr = drops.reason.value_counts().to_dict() if len(drops) else {}
    say(rep, f"Expiry days in the BSE files: {n_days}; traded: {len(r)}; dropped: "
             + (", ".join(f"{v} ({k})" for k, v in dr.items()) if dr else "none") + ". "
             f"Index open: {', '.join(f'{v} days from the {k}' for k, v in oc.items())} (the minute file ends "
             f"{ix_last.date()}; Yahoo's open was used on "
             f"{', '.join(str(x.date()) for x in r[r.open_src == 'Yahoo open'].date)}). On the {len(od_both)} days with both, the 09:15 bar's open and Yahoo's daily open differ by "
             f"a median {od_both.median():,.1f} points (largest {od_both.max():,.1f}). Settlement: "
             f"{', '.join(f'{v} days from the {k}' for k, v in sc.items())}; against Yahoo's daily close it differs by a "
             f"median {sd.median():,.2f} points (largest {sd.max():,.2f}, on {len(sd)} days). Within a day the BSE "
             f"figure varies by at most {np.nanmax(r.settle_spread):,.2f} points across rows.")
    pair = r[["date", "K", "pnl", "half"]].merge(alt[["date", "K", "pnl"]], on="date", suffixes=("", "_y"))
    a_tr, a_te = alt[alt.half == "TRAIN"].pnl, alt[alt.half == "TEST"].pnl
    say(rep, f"AMENDED AT REVIEW (a coding error, fixed to the rule as written above, before this report was saved): the "
             f"first run took the day's FIRST minute bar, which in this file is a pre-open bar stamped 09:00 or 09:09, "
             f"found it was not 09:15 and fell back to Yahoo's daily open on 149 of 157 days. The code now takes the bar "
             f"stamped 09:15, as the rule says. Both are shown so nothing is hidden. With Yahoo's daily open on every day "
             f"(reported, not graded) the strike differs on {of(int((pair.K != pair.K_y).sum()), len(pair))} days and the "
             f"result is TEST Rs {a_te.mean():+,.0f} a lot a day (t {tstat(a_te):+.2f}), TRAIN Rs {a_tr.mean():+,.0f} "
             f"(t {tstat(a_tr):+.2f}); the gate reads "
             f"{'PASS' if (a_te.mean() > 0 and tstat(a_te) > BAR and a_tr.mean() > 0) else 'FAIL'} either way"
             f"{'' if ((a_te.mean() > 0 and tstat(a_te) > BAR and a_tr.mean() > 0) == passes) else ' NOT: the two disagree'}.")
    say(rep, f"The strike sold was on average {r.K_minus_open.abs().mean():,.0f} points from the index open (largest "
             f"{r.K_minus_open.abs().max():,.0f}; SENSEX strikes are 100 points apart). On {of(len(off), len(r))} days it "
             f"was not the listed strike nearest the open, because that one did not trade on both legs. Median contracts "
             f"traded at the sold strike: call {r.call_contracts.median():,.0f}, put {r.put_contracts.median():,.0f} "
             f"(TRAIN median {tr.call_contracts.median():,.0f} and {tr.put_contracts.median():,.0f}, TEST "
             f"{te.call_contracts.median():,.0f} and {te.put_contracts.median():,.0f}); contracts as sensex_loader counts them.")
    wk = r.groupby(["year", "weekday"]).size().unstack(fill_value=0)
    say(rep, "One row is a calendar year; the columns count the expiry days falling on each weekday (SENSEX's expiry day "
             "moved more than once).")
    rep.table(wk)
    say(rep, "What this table says: " + "; ".join(
        f"{y}: " + ", ".join(f"{n} {d}" for d, n in row.items() if n > 0) for y, row in wk.iterrows()) + ".")

    rep.h("TRAIN, TEST and the whole record")
    say(rep, "One row is one period. Columns: expiry days traded; the average premium collected and the average payout, "
             "Rs a lot; the result a day after cost, Rs a lot; its t-stat; the share of days that made money; the worst "
             "single day; the worst run; the break-even half-spread (the spread, Rs a unit a leg, at which the period's "
             "average would be zero; the cost here assumes Rs 0.50).")
    tab = pd.DataFrame([line("TRAIN 2023-08 to 2024-12", tr), line("TEST 2025-01 to 2026-07", te),
                        line("whole record", r), line("since 2024", r[r.date >= SINCE])]).set_index("period")
    rep.table(tab.astype({"expiry days": str}), floatfmt=",.2f")
    say(rep, f"What this table says: TEST made Rs {m_te:+,.0f} a lot a day (t {t_te:+.2f}) and TRAIN Rs {m_tr:+,.0f} "
             f"(t {t_tr:+.2f}). The average premium collected was Rs {(r.premium * LOT).mean():,.0f} a lot and the "
             f"average payout Rs {(r.payout * LOT).mean():,.0f}; the trade keeps the difference, less about Rs "
             f"{(r.charges + r.spread).mean():,.0f} a day of charges and spread. Break-even half-spread in TEST: Rs "
             f"{tab.loc['TEST 2025-01 to 2026-07', 'break-even half-spread Rs']:,.2f} a unit, far above the Rs 0.50 assumed: "
             f"the spread is not what decides this trade; whether the first print can really be sold is.")

    rep.h("Year by year")
    say(rep, "One row is one calendar year. Columns as above. 2023 starts in August and 2026 ends in July.")
    yt = pd.DataFrame([line(str(y), g) for y, g in r.groupby("year")]).set_index("period")
    rep.table(yt.astype({"expiry days": str}), floatfmt=",.2f")
    say(rep, f"What this table says: {of(int((yt['Rs a lot a day'] > 0).sum()), len(yt))} years made money: "
             + "; ".join(f"{y} Rs {v:+,.0f} (t {t:+.2f}, {n} days)" for y, v, t, n in
                         zip(yt.index, yt["Rs a lot a day"], yt["t"], yt["expiry days"])) + ".")

    rep.h("The five worst days")
    say(rep, "One row is one expiry day: the index open, the strike sold, the two opening prices (Rs a unit), the "
             "settlement, and the day's result in Rs a lot after cost.")
    w5 = r.nsmallest(5, "pnl")[["date", "open", "K", "call_open", "put_open", "settle", "pnl"]].copy()
    w5["date"] = w5.date.dt.date
    w5 = w5.rename(columns={"open": "index open", "K": "strike", "call_open": "call sold at", "put_open": "put sold at",
                            "settle": "settlement", "pnl": "Rs a lot"}).set_index("date")
    rep.table(w5, floatfmt=",.2f")
    wd = r.loc[r.pnl.idxmin()]
    say(rep, f"What this table says: the worst day, {wd.date.date()}, collected Rs {wd.premium * LOT:,.0f} a lot and paid out "
             f"Rs {wd.payout * LOT:,.0f}: SENSEX settled {wd.settle - wd.K:+,.0f} points from the strike. Days like this "
             f"are what the premium pays for.")

    rep.h("On the test capital")
    mclib.sizing_table(rep, sz, m_te, "expiry day", unit="lot", what="lots of 20")
    worst = -r.pnl.min()
    say(rep, f"The worst single day at the risk-managed size would have cost Rs {worst * sz['risk_lots']:,.0f} "
             f"({worst * sz['risk_lots'] / sz['capital'] * 100:.0f}% of capital); all-in Rs {worst * sz['all_in_lots']:,.0f}. "
             f"Margin is row 48's 13% of notional assumption (about Rs {sz['margin_per_lot']:,.0f} a lot over TEST), not a "
             f"SPAN run. There are about 50 expiry days a year, about 4 a month: at the risk-managed size that is about Rs "
             f"{m_te * sz['risk_lots'] * 50 / 12:+,.0f} a month on the TEST average.")

    rep.h("The open-print caveat (rows 48 and 57, restated)")
    say(rep, "This trade sells at each leg's daily OPEN, the first trade of the day. Row 48 found, on NIFTY, that on 46 "
             "expiry days with one-minute prices the daily open equals the 09:15 first trade, and one minute later the "
             "straddle was 14.5% cheaper, lower on 36 of 46 days; carried over, row 48's TEST profit fell from Rs +2,076 "
             "to about Rs +387 a lot a day at t 0.53. Row 57, on five years of NIFTY minute prices, found the expiry-day "
             "straddle Rs 934 a lot richer at the 09:15 first trade than at 09:30, but only Rs 282 richer at the 09:16 "
             "first trade, about 60 seconds later; held to settlement it made Rs +1,326 a day at the first trade (t 3.52) "
             "and Rs +732 sold at 09:16 (t 1.97). The first print can be rich and gone within a minute, and a daily "
             "file cannot say whether a retail order would have been filled there. The same is assumed of SENSEX's "
             "first print; it was not measured here.")
    say(rep, f"The Rs 0.50 half-spread is row 48's figure for the unquoted first minute (costs.py keeps it as "
             f"OPTION_HALF_SPREAD_FIRST_MINUTE), not a SENSEX measurement. The charges include about Rs "
             f"{r.settle_side_fee.mean():,.1f} a day of exchange fees on the settlement side, which is not a trade, as in "
             f"row 48.")

    rep.h("Limits")
    say(rep, "Daily files hold one open price per contract, not a quote, and no bid-ask. Row 86 found next week's SENSEX "
             "contract thinly traded before 2025; on its own expiry day the at-the-money contract traded heavily in both "
             "halves (the medians above). The index open picks the strike "
             "but each option's first trade can come seconds after the index's. The lot is held at 20 throughout, the "
             "lot row 70 used; per-unit results do not depend on it. BSE's own lot column (NewBrdLotQty, in the files from "
             "2024-01; the 2023 zips carry none) reads 10 units through 2024-11, both 10 and 20 from 2024-12-02, and 20 "
             "only from 2025-01-29. So in 2024 the real lot was 10, and per real lot those days' rupees are half those shown.")


if __name__ == "__main__":
    main()
