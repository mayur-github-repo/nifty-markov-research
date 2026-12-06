"""
ROW 79 - THE SHORT-VOLATILITY BOOK, POOLED, WITH ROW 77'S MID-WEEK MARKS. A measurement, no gate.

THE ROW (as registered in research/roadmap.md row 79 on 2026-10-15, before any pooled, day-aligned or mid-week figure was
computed; the three components' published results, row 77's five worst weeks and its yearly totals were already known)
    Three frozen components, one lot of 65 each, each rebuilt through its own script's functions and tied out to its
    published headline before anything new is computed:
      (A) row 60: the at-the-money straddle sold at the 15:00 close and bought back at the 15:29 close on ordinary
          (non-expiry) days at the measured half-spread; per-day result scaled from a lot of 75 to 65 (The discount broker's charges
          and the spread are proportional to units, so the scaling is exact).
      (B) row 77 as published, 'always trade': the 1.5 sigma strangle sold at the week's first close and bought back at
          its last close.
      (C) row 48 as registered: the at-the-money straddle sold at the expiry-day open and held to settlement; 75 -> 65.
    MID-WEEK MARKS for (B): on every trading day from entry to exit each leg is marked at that day's NSE close if it
    traded, else its settlement price, else row 77's own fallback (Black-Scholes at India VIX x 1.25, at least
    intrinsic), counted. The running result is what buying back at that close would have booked after row 77's cost
    function, so the exit day's mark equals the published result.
    DAILY BOOK: (A) on its day, (C) on its expiry day, (B) as the day-to-day change of its running mark.
    COMMON WINDOW: the intersection of the three components' data, 2020-01-01 to 2024-10-31 and 2025-01-01 to
    2026-05-19; (B)'s weeks only if wholly inside. Each component alone is also shown on its full span.
    MARGIN for sizing: straddles 13% of contract value (row 50's SPAN figure), strangle 11% (row 77's assumption), plus
    2% of contract value per short leg on expiry day; the book is sized on its busiest day.
    No gate: it sets how many lots the short-volatility bucket can carry and whether rows 60, 48 and 77 may be counted as
    separate risks.

Run:  .venv/bin/python 79_short_vol_book.py [--save]     (a few minutes: row 60's Dhan days are rebuilt from its cache)
WRITES ONLY with --save: results/79_short_vol_book.md, results/79_daily_book.csv (one row a day, the three components
and the book at one lot of 65 each) and results/79_components.csv (one row a trade). DOWNLOADS NOTHING.
"""
import importlib.util
import re
import textwrap
import time

import numpy as np
import pandas as pd

import mclib
from mclib import CAPITAL, DD_LIMIT, ROOT, Report, of, worst_run_rs

LOT, NATIVE = 65, 75                      # rows 60 and 48 report per lot of 75; this row works in today's lot of 65
SCALE = LOT / NATIVE
Z = 1.5
SPANS = [(pd.Timestamp("2020-01-01"), pd.Timestamp("2024-10-31")), (pd.Timestamp("2025-01-01"), pd.Timestamp("2026-05-19"))]
MARGIN = {"A": 0.13, "B": 0.11, "C": 0.13 + 2 * 0.02}
NAMES = {"A": "closing dip (row 60)", "B": "Monday-to-Friday strangle (row 77)", "C": "expiry-day straddle (row 48)"}
WRAP = 140
# the published headlines each rebuild must reproduce (per lot of 75 for A and C): days, Rs a day, t
PUB_A = {"discovery": (943, 179, 7.45), "partly seen": (190, 208, 3.20), "graded": (114, 209, 3.34)}
PUB_C = {"test": (124, 2076, 2.79), "train": (254, 816, 2.38)}


def load_module(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def tstat(x):
    x = np.asarray(x, float)
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def fmt(df, f):
    """Format chosen columns as text so each column keeps its own number of decimals in the report."""
    out = df.copy()
    for col, spec in f.items():
        out[col] = [spec.format(v) if isinstance(v, (int, float, np.floating, np.integer)) and np.isfinite(v) else v
                    for v in out[col]]
    return out


def in_window(d):
    return any(a <= d <= b for a, b in SPANS)


def window_months():
    return sum((b - a).days + 1 for a, b in SPANS) / 30.4375


# ----------------------------------------------------------------------------- component A: row 60
def comp_a():
    m60 = load_module("m60_for_79", "60_closing_dip.py")
    idx = m60.load_index_file()
    imap = m60.index_maps(idx)
    kdays, kmeta = m60.kaggle_days_list(imap)
    m60.CAL = m60.build_calendar(idx, kmeta)          # trades60 reads the module's calendar for days to expiry
    ddays = m60.dhan_days_list(imap)
    t = pd.DataFrame([r for d in kdays + ddays for r in m60.trades60(d)])
    t = t[t["ok"].astype(bool) & (t["cell"] == "15:00->15:29") & (~t["expiry_day"].astype(bool))].copy()
    t["pnl_native"] = t["base"].astype(float) - m60.spread60(t)
    t["pnl"] = t["pnl_native"] * SCALE
    t["date"] = pd.to_datetime(t["date"]).dt.normalize()
    return t[["date", "sample", "pnl_native", "pnl"]].sort_values("date").reset_index(drop=True)


# ----------------------------------------------------------------------------- component C: row 48
def comp_c():
    m48 = load_module("m48_for_79", "48_expiry_day.py")
    f36 = m48.load("f36_for_79", "36_short_vol_rescore.py")
    daily = mclib.load_official_daily("2019-01-01")
    days = m48.expiry_days(f36, daily)
    chains = pd.read_csv(m48.EXTRACT, parse_dates=["date", "expiry", "fetched"])
    _, p = m48.price_days(days, daily, chains)
    c = pd.DataFrame({"date": pd.to_datetime(p.index).normalize(), "pnl_native": p["net_open"].to_numpy(float)})
    c["pnl"] = c["pnl_native"] * SCALE
    c["sample"] = np.where(c["date"] >= pd.Timestamp("2024-01-01"), "test", "train")
    return c.sort_values("date").reset_index(drop=True)


# ----------------------------------------------------------------------------- component B: row 77 with its marks
def comp_b():
    r77 = load_module("r77_for_79", "77_monday_friday_strangle.py")
    r76 = r77.r76
    close, vix = r76.load_close(), r76.load_vix()
    p = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                    usecols=["date", "expiry", "strike", "type", "close", "settle", "last", "contracts"])
    p = p.assign(px=p["close"])
    traded = p[(p.contracts > 0) & (p.px > 0)]
    sell_g = {k: g for k, g in traded.groupby(["date", "expiry", "type"])}
    px_all = p.set_index(["date", "expiry", "type", "strike"]).sort_index()
    exps = pd.DatetimeIndex(sorted(p.expiry.unique()))
    td = close.index[(close.index >= "2019-02-11") & (close.index <= p.date.max())]
    weeks = pd.Series(td, index=td).groupby(td.to_period("W-SUN"))
    wk, marks, src = [], [], {"close": 0, "settle": 0, "formula": 0}
    for _, days in weeks:                                   # row 77's own week loop, unchanged
        mon, fri = days.iloc[0], days.iloc[-1]
        if (fri - mon).days < 3 or mon not in vix.index:
            continue
        later = exps[exps > fri]
        if len(later) == 0:
            continue
        E = later[0]
        if E not in close.index:
            continue
        S0 = close[mon]
        sig = vix[mon] / 100 * np.sqrt((E - mon).days / 365)
        legs = []
        for kind, sgn in (("PE", -1), ("CE", 1)):
            ch = sell_g.get((mon, E, kind))
            sh = r77.snap(ch, S0 * np.exp(sgn * Z * sig), kind, 1e9) if ch is not None else None
            if sh is not None:
                legs.append((kind, sh.strike, float(sh.px)))
        if len(legs) < 2:                                   # row 77's strangle needs both legs
            continue
        prev, path = 0.0, []
        for d in days:
            run = 0.0
            for kind, K, px0 in legs:
                if d == mon:
                    out = px0                               # marked at the price it was sold at
                else:
                    try:
                        q = px_all.loc[(d, E, kind, K)]
                    except KeyError:
                        q = None
                    if q is None:
                        out, s = r77.bs_price(close[d], K, (E - d).days / 365, vix.get(d, vix[mon]) / 100 * 1.25, kind), "formula"
                    elif q.contracts > 0 and q.px > 0:
                        out, s = float(q.px), "close"
                    else:
                        out, s = float(q.settle), "settle"
                    if d != fri:
                        src[s] += 1
                run += (px0 - out) * LOT - r77.cost(px0, out)
            marks.append({"date": d, "week_start": mon, "run": run, "change": run - prev})
            path.append((d, run))
            prev = run
        mid = [(d, v) for d, v in path if mon < d < fri]
        wd, wv = min(mid, key=lambda x: x[1]) if mid else (pd.NaT, np.nan)
        wk.append({"week_start": mon, "exit": fri, "expiry": E, "put_strike": legs[0][1], "call_strike": legs[1][1],
                   "credit": sum(l[2] for l in legs) * LOT, "pnl": path[-1][1], "worst_mid": wv, "worst_mid_date": wd,
                   "S0": S0, "S_worst": close[wd] if mid else np.nan, "vix0": vix[mon]})
    return pd.DataFrame(wk), pd.DataFrame(marks), src


# ----------------------------------------------------------------------------- tie-outs
def tie_a(a):
    rows, ok = [], True
    for smp, (n, m, t) in PUB_A.items():
        x = a[a["sample"] == smp]["pnl_native"]
        got = (len(x), round(x.mean()), round(tstat(x), 2))
        same = got[0] == n and got[1] == m and abs(got[2] - t) < 0.006
        ok &= same
        rows.append({"component": "A, row 60, " + smp, "published": f"{n} days, Rs {m:+,} a lot of 75, t {t:.2f}",
                     "rebuilt": f"{got[0]} days, Rs {got[1]:+,}, t {got[2]:.2f}", "same": "yes" if same else "NO"})
    return rows, ok


def tie_c(c):
    rows, ok = [], True
    for smp, (n, m, t) in PUB_C.items():
        x = c[c["sample"] == smp]["pnl_native"]
        got = (len(x), round(x.mean()), round(tstat(x), 2))
        same = got[0] == n and got[1] == m and abs(got[2] - t) < 0.006
        ok &= same
        rows.append({"component": "C, row 48, " + smp, "published": f"{n} days, Rs {m:+,} a lot of 75, t {t:.2f}",
                     "rebuilt": f"{got[0]} days, Rs {got[1]:+,}, t {got[2]:.2f}", "same": "yes" if same else "NO"})
    return rows, ok


def tie_b(b):
    pub = pd.read_csv(mclib.RESULTS / "77_trades_always.csv", parse_dates=["week_start"])
    pub = pub[pub["z"] == Z].dropna(subset=["strangle_fri"])
    m = pub.merge(b[["week_start", "pnl"]], on="week_start", how="outer", indicator=True)
    both = m[m["_merge"] == "both"]
    diff = float((both["strangle_fri"] - both["pnl"]).abs().max()) if len(both) else float("nan")
    ok = len(both) == len(pub) == len(b) and diff < 0.01
    row = {"component": "B, row 77, every week", "published": f"{len(pub)} weeks, Rs {pub['strangle_fri'].mean():+,.0f} a lot of 65",
           "rebuilt": f"{len(b)} weeks, Rs {b['pnl'].mean():+,.0f}; largest gap on any week Rs {diff:.4f}",
           "same": "yes" if ok else "NO"}
    return [row], ok


# ----------------------------------------------------------------------------- summaries
def series_stats(x, months):
    x = np.asarray(x, float)
    return {"trades": len(x), "Rs a trade": x.mean(), "t": tstat(x), "won": (x > 0).mean() * 100,
            "worst trade, Rs": x.min(), "worst run, Rs": -worst_run_rs(x), "Rs a month": x.sum() / months}


def month_share(daily):
    m = daily.groupby(daily.index.to_period("M")).sum()
    m = m[m != 0]
    return (m > 0).mean() * 100, len(m)


# ----------------------------------------------------------------------------- main
def main():
    args = mclib.cli_args()
    t0 = time.time()
    rep = Report("79_short_vol_book", "Row 79 - the short-volatility book, pooled, with row 77's mid-week marks", save=args.save)

    print("[A] rebuilding row 60's closing dip ...", flush=True)
    a = comp_a()
    print(f"[A] {len(a)} ordinary days ({time.time() - t0:.0f}s)", flush=True)
    print("[C] rebuilding row 48's expiry-day straddle ...", flush=True)
    c = comp_c()
    print("[B] rebuilding row 77 with daily marks ...", flush=True)
    b, mk, src = comp_b()
    print(f"[B] {len(b)} weeks, {len(mk)} marks ({time.time() - t0:.0f}s)", flush=True)

    ta, oka = tie_a(a)
    tb, okb = tie_b(b)
    tc, okc = tie_c(c)
    tie = pd.DataFrame(ta + tb + tc).set_index("component")
    print(tie.to_string())
    if not (oka and okb and okc):
        print("TIE-OUT FAILED: a component does not reproduce its published figures. Stopping before anything new.")
        return 1

    # ---------------- the common window
    close = load_module("r76_for_79", "76_weekly_otm_selling.py").load_close()
    cal = close.index[[in_window(d) for d in close.index]]
    months = window_months()
    span_of = lambda d: next((i for i, (x, y) in enumerate(SPANS) if x <= d <= y), None)
    b["in_window"] = [span_of(s) is not None and span_of(s) == span_of(e) for s, e in zip(b["week_start"], b["exit"])]
    bw = b[b["in_window"]]
    aw = a[[in_window(d) for d in a["date"]]]
    cw = c[[in_window(d) for d in c["date"]]]
    mkw = mk[mk["week_start"].isin(bw["week_start"])]
    book = pd.DataFrame(index=cal)
    book["A"] = aw.groupby("date")["pnl"].sum().reindex(cal).fillna(0.0)
    book["B"] = mkw.groupby("date")["change"].sum().reindex(cal).fillna(0.0)
    book["C"] = cw.groupby("date")["pnl"].sum().reindex(cal).fillna(0.0)
    book["book"] = book[["A", "B", "C"]].sum(axis=1)
    lost_b = int(len(mkw) - mkw["date"].isin(cal).sum())
    assert lost_b == 0, f"{lost_b} marks of in-window weeks fall outside the calendar"

    # ---------------- margin per set of one lot each, at each day's own index level
    act = pd.DataFrame(index=cal)
    act["A"] = cal.isin(aw["date"])
    bdays = set(mkw["date"])
    act["B"] = [d in bdays for d in cal]
    act["C"] = cal.isin(cw["date"])
    S = close.reindex(cal)
    rate = act["A"] * MARGIN["A"] + act["B"] * MARGIN["B"] + act["C"] * MARGIN["C"]
    margin_day = rate * S * LOT
    busiest = margin_day.idxmax()

    write(rep, args, a, b, c, mk, src, tie, book, bw, aw, cw, months, margin_day, busiest, act, S)
    if args.save:
        out = book.copy()
        out.index.name = "date"
        out.round(2).to_csv(mclib.RESULTS / "79_daily_book.csv")
        comp = pd.concat([a.assign(component="A", entry=a["date"], exit=a["date"]),
                          b.assign(component="B", entry=b["week_start"], date=b["week_start"], sample=np.where(
                              b["exit"] < pd.Timestamp("2024-01-01"), "before 2024", "2024 on"), pnl_native=b["pnl"]),
                          c.assign(component="C", entry=c["date"], exit=c["date"])], ignore_index=True)
        comp[["component", "entry", "exit", "sample", "pnl_native", "pnl", "worst_mid", "credit"]].round(2).to_csv(
            mclib.RESULTS / "79_components.csv", index=False, date_format="%Y-%m-%d")
    rep.save()
    print(f"[done] {time.time() - t0:.0f}s")
    return 0


def registered_row():
    text = (ROOT / "research" / "roadmap.md").read_text()
    m = re.search(r"^\| 79 \|.*$", text, flags=re.M)
    return m.group(0) if m else "(row 79 not found in the roadmap)"


def write(rep, args, a, b, c, mk, src, tie, book, bw, aw, cw, months, margin_day, busiest, act, S):
    # ---------------- headline numbers first
    W = {k: worst_run_rs(book[k].to_numpy()) for k in ("A", "B", "C", "book")}
    sum_alone = W["A"] + W["B"] + W["C"]
    peak = float(margin_day.max())
    level_now = float(S.iloc[-1])
    sz = mclib.size_on_capital(book["book"].to_numpy(), peak, record_rs=book["book"].to_numpy())
    L = sz["risk_lots"]
    per_month_1 = book["book"].sum() / months
    alone = {}
    for k in ("A", "B", "C"):
        rate_peak = float((act[k] * MARGIN[k] * S * LOT).max())
        alone[k] = mclib.size_on_capital(book[k].to_numpy(), rate_peak, record_rs=book[k].to_numpy())
    each_alone_lots = {k: alone[k]["risk_lots"] for k in alone}
    combined_at_alone = worst_run_rs((book["A"] * each_alone_lots["A"] + book["B"] * each_alone_lots["B"]
                                      + book["C"] * each_alone_lots["C"]).to_numpy())
    binds = "margin, not risk" if sz["all_in_lots"] <= int((CAPITAL * DD_LIMIT) // W["book"]) else "the 20% worst-run limit"
    wk = book[["A", "B", "C"]].groupby(book.index.to_period("W-SUN")).sum()
    cvals = wk.corr().to_numpy()[np.triu_indices(3, 1)]
    bkw = book["book"].groupby(book.index.to_period("W-SUN")).sum()
    worst_wk = bkw.idxmin()
    rep.headline = (f"How much can the three short-volatility trades carry together on the test capital, on paper? {L} lot"
                    f"{'s' if L != 1 else ''} of each, set by {binds}: about Rs {per_month_1 * L:,.0f} a month on the common "
                    f"window, worst run on daily marks Rs {W['book'] * L:,.0f} ({W['book'] * L / CAPITAL * 100:.0f}% of capital). "
                    f"Week to week they are mostly separate risks (correlations {cvals.min():.2f} to {cvals.max():.2f}), but "
                    f"they lost together in the week of {worst_wk.start_time.date()}, Rs {-bkw.min():,.0f} for one lot of each.")
    rep.headline = textwrap.fill(rep.headline, WRAP)
    print("\n" + rep.headline)

    say(rep, "Terms are explained in plain words in GLOSSARY.md. Every rupee figure is after the discount broker's charges and each "
             "component's own bid-ask spread, per lot of 65 units unless it says otherwise. This row is a measurement: it "
             "has no pass mark.")
    say(rep, f"What was measured. The three option-selling trades that passed on paper all sell NIFTY options and all lose "
             f"on a sudden big move: the closing dip (row 60), the Monday-to-Friday strangle (row 77) and the expiry-day "
             f"straddle (row 48). Each was rebuilt exactly as published, added up day by day on the months all three can be "
             f"measured, and row 77's position was marked at every daily close of its week, which its own report never did.")

    rep.h("The row, as registered (printed as written)")
    rep.text("```\n" + "\n".join(textwrap.wrap(registered_row(), 120)) + "\n```")

    # ---------------- tie-out
    rep.h("Step zero: each component reproduces its published figures")
    say(rep, "One row is one component and sample. 'published' is the figure in that row's own report; 'rebuilt' is what "
             "this script got through that row's own functions; 'same' must be yes before anything new is computed.")
    rep.table(tie)
    say(rep, "What this table says: all three rebuilds match their reports, so every figure below is about the same trades "
             "the earlier rows graded.")

    # ---------------- each component alone
    rep.h("Each trade alone")
    say(rep, "One row is one component on one span. 'trades' counts days (A, C) or weeks (B); 'Rs a trade' is the average "
             "after cost per lot of 65; 't' is the luck-wobble; 'won' is the share of trades that made money; 'worst run' is "
             "the largest fall of the running total (for B on its exit days here; the daily-mark version is further down); "
             "'Rs a month' divides the span's total by its months.")
    rows = []
    full_months = {"A": None, "B": None, "C": None}
    for k, df, col, span in (("A", a, "pnl", (a["date"].min(), a["date"].max())),
                             ("B", b, "pnl", (b["week_start"].min(), b["exit"].max())),
                             ("C", c, "pnl", (c["date"].min(), c["date"].max()))):
        fm = (span[1] - span[0]).days / 30.4375
        if k == "A":         # A's full span has the Nov-Dec 2024 gap
            fm -= (pd.Timestamp("2024-12-31") - pd.Timestamp("2024-11-01")).days / 30.4375
        full_months[k] = fm
        rows.append({"component": NAMES[k], "span": f"{span[0].date()} to {span[1].date()}", **series_stats(df[col], fm)})
        dfw = {"A": aw, "B": bw, "C": cw}[k]
        rows.append({"component": NAMES[k], "span": "common window", **series_stats(dfw[col], months)})
        since = df[(df["date"] if k != "B" else df["week_start"]) >= pd.Timestamp("2024-01-01")][col]
        sm = ((span[1] - pd.Timestamp("2024-01-01")).days / 30.4375
              - (61 / 30.4375 if k == "A" else 0))
        rows.append({"component": NAMES[k], "span": "since 2024", **series_stats(since, sm)})
    tab = pd.DataFrame(rows).set_index(["component", "span"])
    rep.table(fmt(tab, {"trades": "{:,.0f}", "Rs a trade": "{:+,.0f}", "t": "{:.2f}", "won": "{:.0f}%",
                        "worst trade, Rs": "{:,.0f}", "worst run, Rs": "{:,.0f}", "Rs a month": "{:+,.0f}"}))
    say(rep, f"What this table says: alone, each trade is positive on every span shown. The deepest single losses are the "
             f"strangle's worst week (Rs {b['pnl'].min():,.0f}, week of {b.loc[b['pnl'].idxmin(), 'week_start'].date()}) and the "
             f"expiry-day straddle's worst day (Rs {c['pnl'].min():,.0f} on {c.loc[c['pnl'].idxmin(), 'date'].date()}); the "
             f"closing dip's worst day is Rs {a['pnl'].min():,.0f}.")

    # ---------------- row 77's mid-week marks
    rep.h("Row 77's mid-week marks: what the position showed between Monday and Friday")
    bw_all = b.dropna(subset=["worst_mid"])
    n = len(bw_all)
    say(rep, f"Row 77's report saw only each week's entry and exit. Here its two legs were valued at every daily close in "
             f"between: {src['close']:,} leg-marks at a traded close, {src['settle']:,} at NSE's settlement price because "
             f"the option did not trade that day, and {src['formula']:,} by row 77's own formula because the strike had left "
             f"the band of strikes NSE's file carries (mostly crash weeks, where the formula is least reliable). A mark is "
             f"what buying both legs back at that close would have booked, after cost.")
    say(rep, "One row is one threshold. 'weeks below it' counts weeks whose worst mid-week mark fell below it; 'ended "
             "positive' counts how many of those weeks still closed Friday with a profit.")
    th = []
    for lim in (-5000, -10000, -20000, -30000):
        sub = bw_all[bw_all["worst_mid"] < lim]
        th.append({"worst mid-week mark below, Rs a lot": f"{lim:,}", "weeks below it": of(len(sub), n),
                   "ended positive": of((sub["pnl"] > 0).sum(), len(sub)) if len(sub) else "0 of 0",
                   "their average Friday result, Rs": sub["pnl"].mean() if len(sub) else np.nan})
    rep.table(pd.DataFrame(th).set_index("worst mid-week mark below, Rs a lot"), floatfmt=",.0f")
    worst_mid = bw_all.nsmallest(10, "worst_mid")
    say(rep, "The ten weeks with the worst mid-week marks. One row is one week; 'worst mark' is the lowest daily-close "
             "valuation between entry and exit, 'on' its date; 'NIFTY by then' is the index move from the entry close to that "
             "close; 'Friday result' is what the week finally booked.")
    t10 = pd.DataFrame({"week of": worst_mid["week_start"].dt.date, "worst mark, Rs": worst_mid["worst_mid"],
                        "on": worst_mid["worst_mid_date"].dt.date,
                        "NIFTY by then, %": (worst_mid["S_worst"] / worst_mid["S0"] - 1) * 100,
                        "Friday result, Rs": worst_mid["pnl"], "premium collected, Rs": worst_mid["credit"]}).set_index("week of")
    rep.table(fmt(t10, {"worst mark, Rs": "{:,.0f}", "NIFTY by then, %": "{:+.1f}", "Friday result, Rs": "{:+,.0f}",
                        "premium collected, Rs": "{:,.0f}"}))
    wr_exit = worst_run_rs(b["pnl"].to_numpy())
    wr_mark = worst_run_rs(mk["change"].to_numpy())
    say(rep, f"What this table says: the worst mid-week mark on record was Rs {worst_mid['worst_mid'].iloc[0]:,.0f} a lot "
             f"(week of {worst_mid['week_start'].iloc[0].date()}), against a worst Friday result of Rs {b['pnl'].min():,.0f}. "
             f"Measured at every daily close, row 77's worst losing run is Rs {wr_mark:,.0f} a lot, against Rs {wr_exit:,.0f} "
             f"measured on Fridays only.")

    # ---------------- the book
    rep.h("The three together, day by day, on the common window")
    say(rep, f"The common window is {SPANS[0][0].date()} to {SPANS[0][1].date()} and {SPANS[1][0].date()} to "
             f"{SPANS[1][1].date()}, {months:.1f} months, the days all three can be measured. One row is one component or the "
             f"book of one lot of each. 'worst day' and 'worst week' are the largest one-day and one-calendar-week losses; "
             f"'worst run' is on daily marks; 'months positive' counts months with any trade.")
    rows = []
    for k in ("A", "B", "C", "book"):
        s = book[k]
        wk = s.groupby(s.index.to_period("W-SUN")).sum()
        mp, nm = month_share(s)
        rows.append({"": NAMES.get(k, "the book, one lot of each"), "Rs a month": s.sum() / months,
                     "worst day, Rs": s.min(), "worst day on": s.idxmin().date(), "worst week, Rs": wk.min(),
                     "worst run, Rs": -W[k], "months positive, %": mp})
    rep.table(fmt(pd.DataFrame(rows).set_index(""), {"Rs a month": "{:+,.0f}", "worst day, Rs": "{:,.0f}",
                                                       "worst week, Rs": "{:,.0f}", "worst run, Rs": "{:,.0f}",
                                                       "months positive, %": "{:.0f}"}))
    say(rep, f"What this table says: one lot of each makes about Rs {per_month_1:+,.0f} a month together, and its worst run "
             f"on daily marks is Rs {W['book']:,.0f}, against Rs {sum_alone:,.0f} if the three separate worst runs simply "
             f"added up.")

    rep.h("Do the three lose together?")
    wk = book[["A", "B", "C"]].groupby(book.index.to_period("W-SUN")).sum()
    corr = wk.corr()
    corr.index = corr.columns = [NAMES[k] for k in ("A", "B", "C")]
    say(rep, "One row and one column per component: the correlation of their weekly results over the common window, from "
             "-1 (always opposite) through 0 (unrelated) to +1 (always together).")
    rep.table(corr, floatfmt=".2f")
    worst = {k: set(wk[k].nsmallest(10).index) for k in ("A", "B", "C")}
    pairs = [("A", "B"), ("A", "C"), ("B", "C")]
    say(rep, "Ten worst weeks each: " + "; ".join(f"{NAMES[x].split(' (')[0]} and {NAMES[y].split(' (')[0]} share "
                                                   f"{len(worst[x] & worst[y])} of their ten worst weeks" for x, y in pairs) + ".")
    bk = book["book"].groupby(book.index.to_period("W-SUN")).sum().nsmallest(10)
    t = wk.loc[bk.index].assign(book=bk)
    t.index = [str(p.start_time.date()) for p in t.index]
    t.index.name = "week of"
    t.columns = [NAMES[k].split(" (")[0] for k in ("A", "B", "C")] + ["book"]
    say(rep, "The book's ten worst calendar weeks, one lot of each. One row is one week; each column is that component's "
             "result in it, rupees.")
    rep.table(t, floatfmt=",.0f")
    say(rep, f"What this table says: the weekly correlations are low, {', '.join(f'{v:.2f}' for v in corr.to_numpy()[np.triu_indices(3, 1)])}, "
             f"so on most weeks the three behave like separate bets; the book's worst week, {t.index[0]} (Rs {bk.iloc[0]:,.0f}), "
             f"is the one where the strangle and the expiry-day straddle lost together, and most other bad weeks belong to one "
             f"component alone.")

    rep.h("By year, one lot of each")
    say(rep, "One row is one calendar year inside the common window; each column is the sum of that component's results, "
             "rupees per lot of 65. 2024 stops at October and 2026 at 19 May.")
    yr = book.groupby(book.index.year)[["A", "B", "C", "book"]].sum()
    yr.columns = [NAMES[k].split(" (")[0] for k in ("A", "B", "C")] + ["book"]
    rep.table(yr, floatfmt=",.0f")
    say(rep, f"What this table says: the book was positive in {int((yr['book'] > 0).sum())} of {len(yr)} years.")

    # ---------------- sizing
    rep.h("What the book can carry on the test capital")
    say(rep, f"Margin assumed: 13% of contract value for each short straddle (row 50's exchange figure), 11% for the strangle "
             f"(row 77's assumption, not the exchange's), plus 2% of contract value per short leg on expiry day. On the busiest "
             f"day, {busiest.date()} (NIFTY {S[busiest]:,.0f}), one lot of each needed Rs {peak:,.0f}; at the window's last "
             f"level, NIFTY {level_now:,.0f}, the same mix needs about Rs {peak / S[busiest] * level_now:,.0f}.")
    say(rep, "One row is one way to size. 'risk-managed' is the most whole lots whose worst run on record stays within 20% of "
             "capital; 'all-in' is the most the margin allows on the busiest day; the book uses equal lots of each.")
    rows = []
    for k in ("A", "B", "C"):
        z = alone[k]
        rows.append({"position": NAMES[k] + ", alone", "risk-managed lots": z["risk_lots"], "all-in lots": z["all_in_lots"],
                     "profit a month at risk-managed, Rs": book[k].sum() / months * z["risk_lots"],
                     "worst run at risk-managed, Rs": -z["risk_dd"]})
    rows.append({"position": "all three at their own risk-managed lots", "risk-managed lots": "as above", "all-in lots": "-",
                 "profit a month at risk-managed, Rs": sum(book[k].sum() / months * each_alone_lots[k] for k in each_alone_lots),
                 "worst run at risk-managed, Rs": -combined_at_alone})
    rows.append({"position": "the book, equal lots of each", "risk-managed lots": sz["risk_lots"], "all-in lots": sz["all_in_lots"],
                 "profit a month at risk-managed, Rs": per_month_1 * sz["risk_lots"], "worst run at risk-managed, Rs": -sz["risk_dd"]})
    rep.table(pd.DataFrame(rows).set_index("position"), floatfmt=",.0f")
    say(rep, f"What this table says: the three trades cannot each be sized as if the others did not exist. At their own "
             f"risk-managed sizes together they would have lost Rs {combined_at_alone:,.0f}, "
             f"{combined_at_alone / CAPITAL * 100:.0f}% of capital, and needed far more margin than the test capital; the book carries "
             f"{sz['risk_lots']} lot{'s' if sz['risk_lots'] != 1 else ''} of each.")

    rep.h("What this measurement says")
    shared = max(len(worst[x] & worst[y]) for x, y in pairs)
    since = book[book.index >= pd.Timestamp("2024-01-01")]["book"]
    since_m = sum((b_ - max(a_, pd.Timestamp("2024-01-01"))).days + 1 for a_, b_ in SPANS
                  if b_ >= pd.Timestamp("2024-01-01")) / 30.4375
    say(rep, f"1. Mostly separate risks, with one shared tail. Week to week the three move only a little together "
             f"(correlations {cvals.min():.2f} to {cvals.max():.2f}) and share at most {shared} of their ten worst weeks, so the "
             f"book's worst run at one lot each, Rs {W['book']:,.0f}, is {W['book'] / sum_alone * 100:.0f}% of their separate "
             f"worst runs added up. But in the week of {worst_wk.start_time.date()} the strangle and the expiry-day straddle "
             f"lost together, Rs {-bkw.min():,.0f} for one lot of each: the shared risk is the crash week, not the ordinary one. "
             f"This corrects the status note of the same morning, which called the three one bet before this was measured.")
    say(rep, f"2. Margin, not risk, limits running all three. One lot of each needs about Rs {peak / S[busiest] * level_now:,.0f} "
             f"at NIFTY {level_now:,.0f} on the busiest kind of day, so the test capital carries {sz['all_in_lots']} lot"
             f"{'s' if sz['all_in_lots'] != 1 else ''} of each: about Rs {per_month_1 * L:,.0f} a month on the common window "
             f"(Rs {since.sum() / since_m * L:,.0f} a month since 2024), worst run on daily marks Rs {W['book'] * L:,.0f} "
             f"({W['book'] * L / CAPITAL * 100:.0f}% of capital).")
    say(rep, f"3. Row 77 hides part of its risk at the weekly close. Marked daily, its worst losing run is Rs {wr_mark:,.0f} a lot "
             f"against Rs {wr_exit:,.0f} on Fridays only, so on its own it carries {alone['B']['risk_lots']} lots on the test capital "
             f"within the 20% limit rather than the 5 its report gave. Only {(bw_all['worst_mid'] < -5000).sum()} of {n} weeks "
             f"showed a mark below Rs -5,000, but the week of 3 June 2024 stood Rs {-b.loc[b['week_start'] == pd.Timestamp('2024-06-03'), 'worst_mid'].iloc[0]:,.0f} "
             f"down at Tuesday's close and booked Rs {b.loc[b['week_start'] == pd.Timestamp('2024-06-03'), 'pnl'].iloc[0]:+,.0f} "
             f"on Friday. A stop loss or a margin call acts on the daily marks.")
    say(rep, "4. Every figure is on paper: the closing dip is untested since NSE's closing auction of 3 August 2026, the "
             "expiry-day straddle is graded at the 09:15 first trade, and row 77 was found on weeks already read. This row "
             "sizes the bucket; it does not make any of the three tradeable.")


if __name__ == "__main__":
    raise SystemExit(main())
