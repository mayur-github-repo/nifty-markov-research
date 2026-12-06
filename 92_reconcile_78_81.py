"""
ROW 92 - AUDIT: why rows 78 and 81 give two results for the Friday-to-Monday strangle under Tuesday expiry. A reconciliation
for the strategy tracker's open disagreement D1 (research/strategy-tracker.md, section 6); no new trade, no pass mark.

THE ROW: research/roadmap.md row 92, registered 2026-10-20 before either cell was rebuilt week by week; the report prints it as
written, read at run time.

HOW THE ROW'S WORDS ARE APPLIED
    rebuild     row 78's trades through 78_day_combinations.run() at the Rs 0.05 half-spread, row 81's grid B through
                81_tminus_grid.grid_b(); both unchanged, on today's data files.
    tie-out     each rebuilt table against that row's saved trade file (results/78_trades.csv, results/81_close_trades.csv),
                row by row on every column both have; each cell against its published line (PUBLISHED below).
    cells       row 78: combo 'C5 sell Fri, buy back next Mon', z 1.5, calendar 'Tuesday expiry'; row 81: x 2, exit
                'T-1 close', z 1.5, era 'Tuesday expiry'. A week = one row of each table with a strangle result.
    line-up     the two week lists matched on (sale day, buyback day, expiry).
    detail      each week's strikes, premiums, buyback prices and their source, from a copy of each script's own lookups
                (detail_78 mirrors 78_day_combinations.run, detail_81 mirrors 81_tminus_grid.grid_b); every week must give
                that script's own result to Rs 0.01, or the script stops.
    gap         row 81's average - row 78's average, split into three parts that add up to it exactly:
                [matched weeks of row 81] / n81 - [matched weeks of row 78] / n78, + [row 81's unmatched weeks] / n81,
                - [row 78's unmatched weeks] / n78. With n81 = n78 = n the first part is sum(81 - 78) / n.
    reconciled  the average and t of the matched weeks, also by calendar year of expiry; reported, not graded.
    t           mean / (standard deviation / sqrt(n)), as both rows compute it (the luck-wobble).
    holidays    a weekday (Monday to Friday) missing from the NIFTY calendar (76_weekly_otm_selling.load_close()) is a
                market holiday.
    context     C5 at z 1.0 and 2.0; and at z 1.5 the other nine combinations against the row-81 cell that is the same trade
                in an ordinary Tuesday-expiry week (PAIRS below). Not graded and not used for the verdict.

Run:  .venv/bin/python 92_reconcile_78_81.py [--save]
"""
import importlib
import textwrap

import numpy as np
import pandas as pd

import mclib
from mclib import Report

r76 = importlib.import_module("76_weekly_otm_selling")
r77 = importlib.import_module("77_monday_friday_strangle")
r78 = importlib.import_module("78_day_combinations")
r81 = importlib.import_module("81_tminus_grid")

LOT, HS, Z = 65, 0.05, 1.5
TUE = "Tuesday expiry"
C5 = "C5 sell Fri, buy back next Mon"
WRAP = 140
KEY = ["sale", "exit", "expiry"]
# (file, line, average, t, weeks) as published; the line must contain each figure as printed
PUBLISHED = {"78": ("results/78_day_combinations.md", 23, "283.0", "1.7", "56"),
             "81": ("results/81_tminus_grid.md", 105, "397.6", "3.1", "56")}
# row-78 combination -> the row-81 cell (x, exit) that is the same trade in an ordinary Tuesday-expiry week
PAIRS = {"C1 sell Wed, hold to expiry": (4, "settle"), "C2 sell Wed, buy back Fri": (4, "T-2 close"),
         "C3 sell Thu, buy back Fri": (3, "T-2 close"), "C4 sell Fri, hold to expiry": (2, "settle"),
         C5: (2, "T-1 close"), "C6 sell Mon, hold to expiry": (1, "settle"),
         "C7 sell Mon, buy back Fri": (6, "T-2 close"), "C8 sell Wed, buy back next Mon": (4, "T-1 close"),
         "C9 sell Tue, buy back Fri": (5, "T-2 close"), "C10 sell Tue, hold to expiry": (5, "settle")}
DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def tstat(v):
    v = pd.Series(v).dropna()
    return v.mean() / (v.std() / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else np.nan


def dstr(d):
    return f"{DAY[d.weekday()]} {d.day} {d.strftime('%b %Y')}"


def cell78(t78, combo, z):
    c = t78[(t78.combo == combo) & (t78.z == z) & (t78.calendar == TUE)]
    return c[c.strangle.notna()]


def cell81(tb, x, exit_label, z):
    c = tb[(tb.x == x) & (tb.exit_label == exit_label) & (tb.z == z) & (tb.era == TUE)]
    return c[c.strangle.notna()]


def compare_saved(new, saved, key, cols):
    """Rows only in one table, and the largest absolute difference on each shared column."""
    m = new.merge(saved, on=key, how="outer", suffixes=("_new", "_old"), indicator=True)
    both = m[m._merge == "both"]
    worst = max(float(((both[f"{c}_new"] - both[f"{c}_old"]).abs()).max()) for c in cols)
    nan_mismatch = sum(int((both[f"{c}_new"].isna() != both[f"{c}_old"].isna()).sum()) for c in cols)
    return len(both), int((m._merge == "left_only").sum()), int((m._merge == "right_only").sum()), worst, nan_mismatch


def split_gap(a, b):
    """a = row 78's weeks, b = row 81's weeks (columns KEY + strangle). The gap b.mean - a.mean in three exact parts."""
    m = a[KEY + ["strangle"]].merge(b[KEY + ["strangle"]], on=KEY, how="outer", suffixes=("_78", "_81"), indicator=True)
    both, only78, only81 = m[m._merge == "both"], m[m._merge == "left_only"], m[m._merge == "right_only"]
    n78, n81 = len(a), len(b)
    parts = {"matched": both.strangle_81.sum() / n81 - both.strangle_78.sum() / n78,
             "only81": only81.strangle_81.sum() / n81, "only78": -only78.strangle_78.sum() / n78}
    gap = b.strangle.mean() - a.strangle.mean()
    assert abs(sum(parts.values()) - gap) < 1e-6, (parts, gap)
    return m, both, only78, only81, parts, gap


def detail_78(p78, close, vix, weeks, z):
    """Each week's two legs as 78_day_combinations.run() prices a buyback trade: the same lookups in the same order."""
    traded = p78[(p78.contracts > 0) & (p78.close > 0)]
    sell_g = {k: g for k, g in traded.groupby(["date", "expiry", "type"])}
    px_all = p78.set_index(["date", "expiry", "type", "strike"]).sort_index()
    rows = []
    for s, x, E in weeks:
        S0, sig = close[s], vix[s] / 100 * np.sqrt((E - s).days / 365)
        rec = {"sale": s, "exit": x, "expiry": E, "days": (E - s).days, "sigma %": sig * 100, "NIFTY sale": S0,
               "NIFTY exit": close[x], "VIX sale": vix[s], "VIX exit": vix.get(x, np.nan), "cost": 0.0, "result": 0.0}
        for kind, sgn, tag in (("PE", -1, "put"), ("CE", 1, "call")):
            ch = sell_g[(s, E, kind)]
            sh = ch.loc[(ch.strike - S0 * np.exp(sgn * z * sig)).abs().idxmin()]
            K, prem = sh.strike, sh.close
            try:
                q = px_all.loc[(x, E, kind, K)]
            except KeyError:
                q = None
            if q is None:
                out, src = r77.bs_price(close[x], K, (E - x).days / 365, vix.get(x, vix[s]) / 100 * 1.25, kind), "Black-Scholes"
            elif q.contracts > 0 and q.close > 0:
                out, src = q.close, "close"
            else:
                out, src = q.settle, "settlement"
            c = r78.leg_cost(prem, out, HS, True)
            rec |= {f"{tag} strike": K, f"{tag} sold": prem, f"{tag} bought back": out, f"{tag} priced by": src}
            rec["cost"] += c
            rec["result"] += (prem - out) * LOT - c
        rows.append(rec)
    return pd.DataFrame(rows)


def detail_81(p, close, vix, weeks, z):
    """Each week's two legs as 81_tminus_grid.grid_b() prices a sale at T-x and a buyback at T-y: the same lookups in the
    same order."""
    p = p.copy()
    p["di"] = p.date.values.astype("datetime64[D]").astype(np.int64)
    p["ei"] = p.expiry.values.astype("datetime64[D]").astype(np.int64)
    book = dict(zip(zip(p.di, p.ei, p.type, p.strike), zip(p.close, p.settle, p.contracts)))
    traded = p[(p.contracts > 0) & (p.close > 0)]
    chains = {k: (g.strike.to_numpy(), g.close.to_numpy()) for k, g in traded.groupby(["di", "ei", "type"])}
    td = close.index
    tdi = td.values.astype("datetime64[D]").astype(np.int64)
    rows = []
    for s, x, E in weeks:
        j, js, jj = td.get_loc(E), td.get_loc(s), td.get_loc(x)
        ei = int(np.datetime64(E, "D").astype(np.int64))
        S0, cal = close.iloc[js], (E - s).days
        sig = vix[s] / 100 * np.sqrt(cal / 365)
        rec = {"sale": s, "exit": x, "expiry": E, "T-x": j - js, "T-y": j - jj, "days": cal, "sigma %": sig * 100,
               "NIFTY sale": S0, "NIFTY exit": close.iloc[jj], "VIX sale": vix[s], "VIX exit": vix.get(x, np.nan),
               "cost": 0.0, "result": 0.0}
        for kind, sgn, tag in (("PE", -1, "put"), ("CE", 1, "call")):
            ch = chains[(int(tdi[js]), ei, kind)]
            k = int(np.argmin(np.abs(ch[0] - S0 * np.exp(sgn * z * sig))))
            K, prem = float(ch[0][k]), float(ch[1][k])
            r = book.get((int(tdi[jj]), ei, kind, int(K)))
            if r is not None and r[2] > 0 and r[0] > 0:
                out, src = r[0], "close"
            elif r is not None and pd.notna(r[1]):
                out, src = max(float(r[1]), 0.0), "settlement"
            else:
                out, src = r77.bs_price(close.iloc[jj], K, (E - td[jj]).days / 365, vix.get(td[jj], vix[s]) / 100 * 1.25,
                                        kind), "Black-Scholes"
            c = r81.leg_cost(prem, out, True)
            rec |= {f"{tag} strike": K, f"{tag} sold": prem, f"{tag} bought back": out, f"{tag} priced by": src}
            rec["cost"] += c
            rec["result"] += (prem - out) * LOT - c
        rows.append(rec)
    return pd.DataFrame(rows)


def closed_weekdays(cal, start, end):
    """Weekdays (Mon-Fri) between start and end, inclusive, that are not NIFTY trading days."""
    days = pd.date_range(start, end, freq="D")
    return [d for d in days if d.weekday() < 5 and d not in cal]


def session_minutes(days):
    """{day: (bars, first, last)} from the NIFTY minute file, for days it covers."""
    ix = pd.read_csv(r81.INDEX_MINUTE, usecols=["date"])
    want = {d.strftime("%Y-%m-%d"): d for d in days}
    ix = ix[ix.date.str[:10].isin(want)]
    return {want[k]: (len(g), g.date.iloc[0][11:16], g.date.iloc[-1][11:16]) for k, g in ix.groupby(ix.date.str[:10])}


def why_week(E, sale81, cal, closed, minutes):
    """Why the two day rules part in a week whose near contract expires on E (row 81 sells on sale81)."""
    out, mon = [], E - pd.Timedelta(days=E.weekday())
    if E.weekday() == 0:
        tue = E + pd.Timedelta(days=1)
        if tue not in cal:
            out.append(f"the contract expired on {dstr(E)} because {dstr(tue)} was shut")
        else:
            n, a, b = minutes.get(tue, (None, "", ""))
            out.append(f"the contract expired on {dstr(E)}; {dstr(tue)} is in the daily file"
                       + (f" but traded only {n} minutes, {a} to {b}" if n else ""))
    if mon not in cal:
        out.append(f"{dstr(mon)} was shut")
    other = [d for d in closed if sale81 < d < E and d not in (mon, mon + pd.Timedelta(days=1))]
    if other:
        out.append("also shut: " + ", ".join(dstr(d) for d in other) + f", so row 81 sold on {DAY[sale81.weekday()]}")
    return "; ".join(out)


def weekend_sessions(cal, start, end):
    """Saturdays and Sundays between start and end, inclusive, that are NIFTY trading days."""
    return [d for d in pd.date_range(start, end, freq="D") if d.weekday() >= 5 and d in cal]


def by_year(v, exp):
    rows = []
    for label, mask in [(str(y), exp.dt.year == y) for y in sorted(exp.dt.year.unique())] + [("all", exp.notna())]:
        x = v[mask.to_numpy()]
        rows.append({"expiry year": label, "weeks": len(x), "won %": (x > 0).mean() * 100, "Rs/week": x.mean(),
                     "t": tstat(x), "worst week": x.min()})
    return pd.DataFrame(rows).set_index("expiry year")


def main():
    args = mclib.cli_args()
    rep = Report("92_reconcile_78_81", "Row 92 - why rows 78 and 81 give two results for the Friday-to-Monday strangle under "
                                       "Tuesday expiry (an audit)", save=args.save)
    say = lambda s: rep.text(textwrap.fill(s, WRAP, break_on_hyphens=False))

    close, vix = r76.load_close(), r76.load_vix()
    p = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                    usecols=["date", "expiry", "strike", "type", "close", "settle", "contracts"])
    p78 = p[p.date >= r78.START - pd.Timedelta(days=10)]
    t78, n_bs78, n_settle78 = r78.run(p78, close, vix, HS)
    tb, nflag81 = r81.grid_b(close, vix)

    # ------------------------------------------------------------------ 1. tie-out, before anything else
    s78 = pd.read_csv(mclib.RESULTS / "78_trades.csv", parse_dates=["sale", "exit", "expiry"])
    s81 = pd.read_csv(mclib.RESULTS / "81_close_trades.csv", parse_dates=["expiry", "sale", "exit"], low_memory=False)
    tb_cmp = tb.assign(y=tb.y.astype(int))
    sv78 = compare_saved(t78, s78, ["combo", "z"] + KEY, ["put", "call", "strangle", "put_credit", "call_credit"])
    sv81 = compare_saved(tb_cmp, s81, ["expiry", "x", "y", "z", "sale", "exit"],
                         ["put", "call", "strangle", "put_credit", "call_credit", "strangle_mae"])
    a, b = cell78(t78, C5, Z), cell81(tb, 2, "T-1 close", Z)
    a_sv = cell78(s78, C5, Z)
    b_sv = s81[(s81.x == 2) & (s81.exit_label == "T-1 close") & (s81.z == Z) & (s81.era == TUE) & s81.strangle.notna()]
    tie_rows, tied = [], True
    for tag, c, csv, sv in (("78", a, a_sv, sv78), ("81", b, b_sv, sv81)):
        f, ln, pm, pt, pn = PUBLISHED[tag]
        line = (mclib.ROOT / f).read_text().splitlines()[ln - 1]
        got = (f"{c.strangle.mean():,.1f}", f"{tstat(c.strangle):.1f}", f"{len(c)}")
        cell_csv = c[KEY + ["strangle"]].merge(csv[KEY + ["strangle"]], on=KEY, how="outer", indicator=True)
        cell_diff = float((cell_csv.strangle_x - cell_csv.strangle_y).abs().max())
        ok = (got == (pm, pt, pn) and all(g in line for g in got) and sv[1] == sv[2] == 0 and sv[3] < 1e-6 and sv[4] == 0
              and (cell_csv._merge == "both").all() and cell_diff < 1e-6)
        tied &= ok
        tie_rows.append({"row": tag, "cell": "C5 sell Fri, buy back next Mon" if tag == "78" else "T-2 to T-1 close",
                         "weeks": len(c), "Rs/week rebuilt": got[0], "t rebuilt": got[1],
                         "published (file:line)": f"{pm}, t {pt}, {pn} weeks ({f}:{ln})",
                         "saved trade file: rows compared": f"{sv[0]:,}", "rows in one file only": sv[1] + sv[2],
                         "largest difference": "under Rs 0.01" if sv[3] < 0.01 else f"Rs {sv[3]:,.2f}",
                         "this cell's weeks match the file": "yes" if cell_diff < 1e-6 else "NO", "tied": "yes" if ok else "NO"})
    if not tied:
        rep.h("Tie-out FAILED")
        rep.table(pd.DataFrame(tie_rows).set_index("row"), floatfmt=",.6f")
        say("A cell did not tie to its published figure or saved trade file; no cause is named (row 92's rule).")
        rep.save()
        return

    # ------------------------------------------------------------------ 2. line-up, cause, gap
    m, both, only78, only81, parts, gap = split_gap(a, b)
    n78, n81 = len(a), len(b)
    d78 = detail_78(p78, close, vix, list(a[KEY].itertuples(index=False, name=None)), Z)
    d81 = detail_81(p, close, vix, list(b[KEY].itertuples(index=False, name=None)), Z)
    for d, c, tag in ((d78, a, "78"), (d81, b, "81")):
        chk = d.merge(c[KEY + ["strangle"]], on=KEY)
        assert len(chk) == len(c) and (chk.result - chk.strangle).abs().max() < 0.01, f"detail_{tag} does not reproduce row {tag}"
    legcols = [f"{g} {f}" for g in ("put", "call") for f in ("strike", "sold", "bought back", "priced by")]
    dm = d78[KEY + legcols + ["cost", "result"]].merge(d81[KEY + legcols + ["cost", "result"]], on=KEY, suffixes=("_78", "_81"))
    same_inputs = all((dm[f"{c}_78"] == dm[f"{c}_81"]).all() for c in legcols) and (dm.result_78 - dm.result_81).abs().max() < 0.01
    max_matched_diff = float((both.strangle_81 - both.strangle_78).abs().max())
    for d in (d78, d81):
        d["put strike"], d["call strike"] = d["put strike"].astype(int), d["call strike"].astype(int)
        d["credit"] = d["put sold"] + d["call sold"]
        d["width"] = d["call strike"] - d["put strike"]

    # holiday weeks: row 81's unmatched trade ends on the Friday that row 78's unmatched trade starts on
    hol = only81[KEY].rename(columns={"sale": "sale_81", "exit": "exit_81", "expiry": "expiry_81"}).merge(
        only78[KEY].rename(columns={"sale": "sale_78", "exit": "exit_78", "expiry": "expiry_78"}),
        left_on="exit_81", right_on="sale_78", how="outer", indicator=True)
    assert (hol._merge == "both").all(), "an unmatched week has no partner"
    cal = set(close.index)
    tue_lo, tue_hi = min(a.expiry.min(), b.expiry.min()), max(a.expiry.max(), b.expiry.max())
    closed = closed_weekdays(cal, tue_lo - pd.Timedelta(days=7), tue_hi)
    monTue = [d for d in closed if d.weekday() in (0, 1)]
    weekend_open = weekend_sessions(cal, tue_lo - pd.Timedelta(days=7), tue_hi)
    minutes = session_minutes([E + pd.Timedelta(days=1) for E in hol.expiry_81 if E.weekday() == 0] + weekend_open)
    hol_rows, wider, richer = [], 0, 0
    for _, h in hol.sort_values("sale_78").iterrows():
        r8 = d78[(d78.sale == h.sale_78) & (d78.exit == h.exit_78)].iloc[0]
        r1 = d81[(d81.sale == h.sale_81) & (d81.exit == h.exit_81)].iloc[0]
        wider += int(r8.width > r1.width)
        richer += int(r8.credit > r1.credit)
        hol_rows.append({"week": f"{h.expiry_81:%d %b %Y} expiry",
                         "why the two rules part": why_week(h.expiry_81, h.sale_81, cal, closed, minutes),
                         "row 78 trade": f"{dstr(h.sale_78)} to {dstr(h.exit_78)}, {h.expiry_78:%d %b} contract ({int(r8.days)} days)",
                         "row 78 Rs": r8.result,
                         "row 81 trade": f"{dstr(h.sale_81)} to {dstr(h.exit_81)}, {h.expiry_81:%d %b} contract ({int(r1.days)} days)",
                         "row 81 Rs": r1.result, "row 81 - row 78 Rs": r1.result - r8.result,
                         "Rs a week of the gap": r1.result / n81 - r8.result / n78})
    hol_df = pd.DataFrame(hol_rows)
    hol_weeks = set()
    for _, h in hol.iterrows():
        wk0 = h.expiry_81 - pd.Timedelta(days=h.expiry_81.weekday())
        hol_weeks |= {d for d in monTue if wk0 <= d <= wk0 + pd.Timedelta(days=1)}
    every_montue_in_hol = set(monTue) <= hol_weeks
    n_mon_exp = int((hol.expiry_81.dt.weekday == 0).sum())
    n_mon_shut = len(hol) - n_mon_exp
    # Tuesday-expiry contracts neither cell trades, and why (both scripts skip a sale day with no India VIX close)
    td = close.index
    panel_exps = [pd.Timestamp(e) for e in sorted(p.expiry.unique())
                  if r81.TUESDAY_FROM <= pd.Timestamp(e) <= p.date.max() and pd.Timestamp(e) in cal]
    skipped = []
    for E in panel_exps:
        if E in set(b.expiry):
            continue
        s2 = td[td.get_loc(E) - 2]
        assert s2 not in set(a.sale), "row 78 sells on a day row 81 skips"
        n, fa, fb = minutes.get(s2, (None, "", ""))
        skipped.append(f"the {E:%d %b %Y} contract, whose sale day two sessions before expiry was {dstr(s2)}"
                       + (f" (a full {n}-minute session)" if n else "")
                       + ("; the India VIX file has no close that day" if s2 not in vix.index else ""))
    n_tue_exps = len(panel_exps)
    matched_days = d78.merge(both[KEY], on=KEY)
    pattern = matched_days.apply(lambda r: f"{DAY[r.sale.weekday()]} to {DAY[r.exit.weekday()]}, {DAY[r.expiry.weekday()]} expiry", axis=1)
    pattern_counts = pattern.value_counts()
    src_matched = pd.concat([matched_days["put priced by"], matched_days["call priced by"]]).value_counts()
    src_matched.index = src_matched.index.map({"close": "at the traded close", "settlement": "at NSE's settlement",
                                               "Black-Scholes": "by Black-Scholes"})

    rec = both.strangle_81.reset_index(drop=True)
    rec_exp = both.expiry.reset_index(drop=True)
    yr = by_year(rec, rec_exp)
    m_avg, m_t, m_n = rec.mean(), tstat(rec), len(rec)
    s78u, s81u = only78.strangle_78.sum(), only81.strangle_81.sum()
    u78 = d78.merge(only78[KEY], on=KEY).sort_values("result")
    u81 = d81.merge(only81[KEY], on=KEY)
    days78 = "/".join(str(int(v)) for v in sorted(u78.days.unique()))
    lost78 = int((u78.result < 0).sum())
    worst2 = u78.head(2)
    pat81 = u81.apply(lambda r: f"{DAY[r.sale.weekday()]} to {DAY[r.exit.weekday()]}", axis=1).value_counts()
    pat81_txt = ", ".join(f"{k} ({v})" for k, v in pat81.items())

    # ------------------------------------------------------------------ 3. context, not graded
    ctx = []
    for combo, zz in [(C5, 1.0), (C5, 2.0)] + [(c, Z) for c in PAIRS if c != C5]:
        x, ex = PAIRS[combo]
        ca, cb = cell78(t78, combo, zz), cell81(tb, x, ex, zz)
        _, bo, o78, o81, pp, gg = split_gap(ca, cb)
        odd = sum(int(r.expiry.weekday() != 1 or any(d not in cal for d in pd.date_range(r.sale - pd.Timedelta(days=7), r.expiry)
                                                       if d.weekday() < 5)
                      or any(d in cal for d in pd.date_range(r.sale - pd.Timedelta(days=7), r.expiry) if d.weekday() >= 5))
                  for o in (o78, o81) for r in o.itertuples())
        ctx.append({"row 78 combination": combo, "row 81 cell": f"T-{x} to {ex.replace(' close', '')}", "z": zz,
                    "row 78 weeks": len(ca), "row 78 Rs/week": ca.strangle.mean(), "row 78 t": tstat(ca.strangle),
                    "row 81 weeks": len(cb), "row 81 Rs/week": cb.strangle.mean(), "row 81 t": tstat(cb.strangle),
                    "matched weeks": len(bo), "matched agree to the rupee": bool((bo.strangle_81 - bo.strangle_78).abs().max() <= 1),
                    "only in 78": len(o78), "only in 81": len(o81),
                    "unmatched weeks with a holiday, weekend session or Monday expiry within a week": f"{odd} of {len(o78) + len(o81)}",
                    "gap Rs/week": gg, "from matched": pp["matched"],
                    "from 81's own weeks": pp["only81"], "from 78's own weeks": pp["only78"],
                    "matched weeks Rs/week": bo.strangle_81.mean(), "matched weeks t": tstat(bo.strangle_81)})
    ctx = pd.DataFrame(ctx)

    # ------------------------------------------------------------------ report
    line1 = (f"Which Friday-to-Monday figure is right? Both, by their own rules: they part only in {len(hol)} holiday weeks, where "
             f"row 78 held next week's contract (Rs {s78u:+,.0f}). The other {m_n} weeks agree: Rs {m_avg:+,.1f} a week after cost "
             f"(t {m_t:.1f}).")
    assert len(line1) <= 220, len(line1)
    rep.headline = line1 + "\n\n" + textwrap.fill(
        f"In those {len(hol)} weeks the week's contract expired on a Monday, or Monday was shut, so the trade both rows name (sell "
        f"at Friday's close, buy back at Monday's close, the contract expiring on Tuesday) did not exist. Row 78 then held the next "
        f"week's contract and lost Rs {-s78u:,.0f} in all, which is why it averages +283.0; row 81 held a Thursday-to-Friday trade "
        f"there instead (Rs {s81u:+,.0f} in all) and averages +397.6. On the other {m_n} weeks both rows make the same trade, with "
        f"the same strikes and prices, and agree to the rupee: Rs {m_avg:+,.1f} a week per lot of 65 after cost (t {m_t:.1f}). "
        f"Neither script has a coding error.", WRAP, break_on_hyphens=False)
    print("\n" + rep.headline)
    say("Terms are explained in plain words in GLOSSARY.md (project root). t is the luck-wobble: how many times bigger the average "
        "is than the wobble luck alone would give it; above about 2 is rarely luck. Every rupee figure is after the discount broker's charges "
        "(costs.py) and the Rs 0.05 a unit half-spread both rows charge on every sale and buyback, per lot of 65 units. This is an "
        "audit: no new trade, no pass mark, nothing tuned. Neither row's rule, result or grade changes. It shows what the data says; "
        "it is not advice, and nobody here is a licensed advisor.")
    rep.h("The answer in plain words")
    say(f"What was compared. Row 78's C5 sells a 1.5-move NIFTY strangle (a put below the index and a call above it, each 1.5 "
        f"'moves' away, the move taken from India VIX) at the close of the week's last trading day and buys it back at the close "
        f"of the next week's first trading day. On weeks with a Tuesday expiry (September 2025 on) it made Rs +283.0 a week (t 1.7). "
        f"Row 81's T-2 to T-1 cell sells the same strangle at the close two trading days before expiry and buys it back one trading "
        f"day before expiry. On the same calendar it made Rs +397.6 a week (t 3.1). Each has {n78} weeks.")
    say(f"Both rebuild exactly. Each script was run unchanged on today's files. Each reproduces its published average, t and week "
        f"count, and every row of its saved trade file to the paisa (section 1).")
    say(f"The weeks line up except in holiday weeks. {len(both)} weeks are the same trade in both rows: the same sale day, buyback "
        f"day and contract, the same strikes, the same prices and the same result to the rupee (largest difference Rs "
        f"{max_matched_diff:.2f}). The other {len(hol)} weeks of each row are different trades. In {n_mon_exp} of them the "
        f"week's contract expired on a Monday; in {n_mon_shut} Monday was shut. Every Monday or Tuesday market closure in the "
        f"period falls in one of these weeks (section 3).")
    say("Why the two rules split there. Row 78 counts days inside the calendar week: 'Mon' is the first trading day of the next "
        "week, and the contract is the first expiry strictly after the buyback day (78_day_combinations.py lines 53-57 and 88-94). "
        "Row 81 counts trading days back from each expiry (81_tminus_grid.py lines 114-121 and 154). In an ordinary week both "
        "give the same trade: sell at Friday's close, buy back at Monday's close, the contract expiring on Tuesday. When the "
        f"contract expires on a Monday instead (NSE moved it there when Tuesday was a holiday), row 78 buys back on that expiry "
        f"day, so it must hold the contract after it, which has {days78} days to run at the sale. Row 81 sells two trading days "
        f"before the Monday expiry and buys back one day before it, usually Thursday to Friday, and holds no weekend. When Monday "
        f"is shut, row 78's 'Monday' is Tuesday, the expiry day, so again it holds the next contract; row 81 again trades "
        f"Thursday to Friday.")
    say(f"Where the gap comes from. The gap is Rs {gap:,.1f} a week. Matched weeks add Rs {parts['matched']:,.1f}. Row 81's "
        f"{len(only81)} Thursday-to-Friday weeks add Rs {parts['only81']:,.1f}: they made Rs {s81u:+,.0f} in all. Row 78's {len(only78)} "
        f"next-contract weeks add Rs {parts['only78']:,.1f}: they lost Rs {-s78u:,.0f} in all, Rs {s78u / len(only78):+,.0f} a week "
        f"(section 4). So nearly all of the gap is row 78's {len(only78)} holiday weeks.")
    say(f"Which figure is right. Every input in every week follows each row's own registered words, so neither script has a "
        f"coding error. By row 92's verdict rule, fixed before the rebuild, each figure is right for its own rule. Neither is the "
        f"pure trade both rows name. In the {len(hol)} holiday weeks that trade, Friday to Monday on a contract expiring on "
        f"Tuesday, does not exist: the contract expired on Monday, or Monday was shut. The {m_n} weeks both rows trade the same "
        f"way are that trade: Rs {m_avg:+,.1f} a week "
        f"(t {m_t:.1f}), {yr.loc['all', 'won %']:.0f}% of weeks won, worst week Rs {yr.loc['all', 'worst week']:,.1f} (section 5). "
        f"This is a reported figure, not a grade: all {m_n} weeks were already read by rows 78 and 81. Six holiday weeks are too "
        f"few to say which way of handling them is better.")
    rep.h("The registered row (research/roadmap.md, read at run time)")
    row_line = next(l for l in (mclib.ROOT / "research" / "roadmap.md").read_text().splitlines() if l.startswith("| 92 |"))
    rep.text("```\n" + row_line + "\n```")

    rep.h("1. Tie-out: both cells rebuilt exactly")
    say("One row is one row's cell, rebuilt by its own script unchanged. 'Saved trade file' compares the whole rebuilt trade table "
        "with the file the published run saved (results/78_trades.csv, results/81_close_trades.csv), row by row.")
    rep.table(pd.DataFrame(tie_rows).set_index("row"), floatfmt=",.1f")
    say(f"What this table says: both published cells, and both saved trade files in full, come back exactly from today's data. "
        f"Row 78 ran at 02:38 IST on 2026-10-15, before that night's refresh of the daily NIFTY and India VIX files; row 81 ran at "
        f"03:15, while those files briefly held a corrected 30 Sep row and extra October rows. Neither state touched any trade in "
        f"either table. Row 78 priced {n_bs78} buyback legs by Black-Scholes and {n_settle78} at NSE's settlement in its whole "
        f"table, as published.")

    rep.h("2. The two week lists, matched on sale day, buyback day and contract")
    say("One row is one group of weeks. 'Same inputs' compares each leg's strike, sale price, buyback price and how the buyback "
        "was priced, rebuilt by copies of each script's own lookups and checked against each script's result to Rs 0.01.")
    rep.table(pd.DataFrame([
        {"weeks": "in both rows (matched)", "count": len(both), "same inputs in both": "yes" if same_inputs else "NO",
         "largest result difference": f"Rs {max_matched_diff:,.2f}"},
        {"weeks": "only in row 78", "count": len(only78), "same inputs in both": "-", "largest result difference": "-"},
        {"weeks": "only in row 81", "count": len(only81), "same inputs in both": "-", "largest result difference": "-"}
    ]).set_index("weeks"))
    say(f"What this table says: {len(both)} of {n78} weeks are one and the same trade in both rows. The matched weeks follow these "
        "day patterns: " + "; ".join(f"{k} {v}" for k, v in pattern_counts.items()) + ". A Thursday sale means Friday was a "
        f"holiday: both rules then sell on Thursday. How the matched weeks' buybacks were priced, the same in both rows: "
        + ", ".join(f"{k} {v} legs" for k, v in src_matched.items()) + ".")

    rep.h("3. The six holiday weeks")
    say("One row is one holiday week, named by the expiry of the contract row 81 trades. Row 78's trade starts on the day row "
        "81's trade ends. Days are counted to the contract's expiry at the sale. Results are per lot of 65 after cost.")
    rep.table(hol_df.set_index("week"), floatfmt=",.1f")
    say(f"What this table says: every difference between the two rows sits in these {len(hol)} weeks. Weekdays the market was "
        f"shut in the period: {', '.join(dstr(d) for d in closed)}. Every Monday or Tuesday among them is in one of these weeks: "
        f"{'yes' if every_montue_in_hol else 'NO'}. Row 78 held a contract with {days78} days to run in each; it lost in {lost78} "
        f"of the {len(hol)} and Rs {-s78u:,.0f} in all. Row 81's trades ran {pat81_txt}, with no weekend held, and made Rs "
        f"{s81u:+,.0f} in all.")

    rep.h("4. Where the gap comes from")
    say(f"One row is one part of the gap between row 81's average and row 78's. Each part is a sum of weeks divided by the row's "
        f"{n78} weeks, so the parts add up to the gap exactly.")
    rep.table(pd.DataFrame([
        {"part": "weeks in both rows", "weeks": len(both), "Rs a week": parts["matched"]},
        {"part": "row 81's own weeks (Thursday to Friday)", "weeks": len(only81), "Rs a week": parts["only81"]},
        {"part": "row 78's own weeks (next week's contract), with the sign reversed", "weeks": len(only78), "Rs a week": parts["only78"]},
        {"part": "gap: row 81's Rs +397.6 minus row 78's Rs +283.0", "weeks": n78, "Rs a week": gap}]).astype({"weeks": object}).set_index("part"),
        floatfmt=",.1f")
    say(f"What this table says: the matched weeks add nothing; {parts['only78'] / gap * 100:.0f}% of the gap is the loss on row 78's "
        f"{len(only78)} next-contract weeks.")

    rep.h(f"5. The reconciled figure: the {m_n} weeks both rows trade the same way")
    say("One row is one calendar year of expiry; 'all' is every matched week. All of them are since 2024. Reported, not graded.")
    rep.table(yr.astype({"weeks": object}), floatfmt=",.1f")
    say(f"What this table says: selling the 1.5-move strangle at Friday's close and buying it back at Monday's close, on the "
        f"contract expiring Tuesday, made Rs {m_avg:+,.1f} a week per lot after cost (t {m_t:.1f}) on the {m_n} weeks it could be "
        f"placed. The worst week lost Rs {-yr.loc['all', 'worst week']:,.1f}. This is the trade both rows name, on the weeks both "
        f"rules place it the same way. It is not new evidence: the same weeks are in both rows already.")

    rep.h("6. Each candidate input, checked")
    say("One row is one input the two rows could disagree on.")
    rep.table(pd.DataFrame([
        {"input": "contract and expiry", "same in the matched weeks": "yes",
         "where it differs": f"the {len(hol)} holiday weeks: row 78 holds the next week's contract ({days78} days), row 81 the one "
                             f"expiring that week"},
        {"input": "sale and buyback day", "same in the matched weeks": "yes",
         "where it differs": f"the same weeks: row 78 Friday to the next trading day; row 81 {pat81_txt}"},
        {"input": "strike rule", "same in the matched weeks": "yes",
         "where it differs": "nowhere: both take the traded strike nearest S x exp(-/+ z sigma), the first in the file on a tie"},
        {"input": "sigma's days to expiry", "same in the matched weeks": "yes",
         "where it differs": "nowhere in the rule (India VIX x sqrt(calendar days to the chosen expiry / 365)); the days differ only "
                             "because the contract differs"},
        {"input": "buyback price and its Black-Scholes fallback", "same in the matched weeks": "yes",
         "where it differs": "nowhere in these cells: both use the traded close, else NSE settlement, else Black-Scholes at India VIX "
                             "x 1.25 (77_monday_friday_strangle.bs_price)"},
        {"input": "cost and spread", "same in the matched weeks": "yes",
         "where it differs": "nowhere: costs.option_round_trip per leg plus Rs 0.05 a unit on the sale and on the buyback"},
        {"input": "which weeks are included", "same in the matched weeks": "yes",
         "where it differs": f"nowhere: both rows have {n78} weeks for the {n_tue_exps} Tuesday-era contracts; {len(hol)} of each are "
                             f"the holiday-week trades above, and both leave out " + "; ".join(skipped)},
        {"input": "entry and exit time", "same in the matched weeks": "yes",
         "where it differs": "nowhere: both at NSE's daily close"}]).set_index("input"))
    say("What this table says: only the day and contract rule differs, and only in holiday weeks.")

    rep.h("7. Week-level detail: the trades that differ")
    say("One row is one trade only one of the rows makes. Strikes and prices are in index points (rupees a unit); 'priced by' says "
        "where the buyback price came from; cost and result are rupees per lot of 65 after cost.")
    show = ["sale", "exit", "expiry", "days", "sigma %", "NIFTY sale", "NIFTY exit", "VIX sale", "VIX exit"] + legcols + ["cost", "result"]
    diff = pd.concat([d78.merge(only78[KEY], on=KEY).assign(row="78"), d81.merge(only81[KEY], on=KEY).assign(row="81")])
    diff = diff.sort_values(["sale", "row"])
    for c in ("sale", "exit", "expiry"):
        diff[c] = diff[c].dt.strftime("%a %Y-%m-%d")
    rep.table(diff.set_index("row")[show], floatfmt=",.2f")
    say(f"What this table says: row 78's strikes sit further apart than row 81's in {wider} of the {len(hol)} weeks, because sigma "
        f"runs over {days78} days, and it collected more premium in {richer} of them. It also carries the weekend move on a contract "
        f"with more time left. Its two worst such weeks, sold on "
        f"{dstr(worst2.sale.iloc[0])} and {dstr(worst2.sale.iloc[1])}, lost Rs {-worst2.result.iloc[0]:,.0f} and Rs "
        f"{-worst2.result.iloc[1]:,.0f}.")

    rep.h(f"8. Week-level detail: the {m_n} matched weeks")
    say("One row is one week both rows trade the same way. Inputs and result are identical in both rows; the last column shows "
        "the difference, row 81 minus row 78.")
    mm = d78.merge(both[KEY], on=KEY).merge(d81[KEY + ["result"]], on=KEY, suffixes=("", "_81"))
    mm["row 81 - row 78 Rs"] = mm["result_81"] - mm["result"]
    mm = mm.sort_values("sale")
    for c in ("sale", "exit", "expiry"):
        mm[c] = mm[c].dt.strftime("%a %Y-%m-%d")
    rep.table(mm.set_index("sale")[show[1:] + ["row 81 - row 78 Rs"]], floatfmt=",.2f")
    say("What this table says: every matched week gives the same result to the paisa in both rows.")

    rep.h("9. Context, not graded: the same matching on the other cells")
    say("One row is one of row 78's combinations on Tuesday-expiry weeks beside the row-81 cell that is the same trade in an "
        "ordinary week. Not used for the verdict.")
    shown = ctx.assign(pair=ctx["row 78 combination"] + " / row 81 " + ctx["row 81 cell"] + ", z " + ctx.z.map("{:.1f}".format))
    rep.table(shown.drop(columns=["row 78 combination", "row 81 cell", "z"]).set_index("pair"), floatfmt=",.1f")
    say("What this table says: " + (
        "in every pair the matched weeks agree to the rupee, so the gaps between the two rows' other Tuesday-expiry figures also come "
        "only from weeks the two day rules place differently." if ctx["matched agree to the rupee"].all() else
        "in at least one pair the matched weeks do not agree to the rupee; see that row.")
        + " Cells that sell earlier in the week part more often: row 81 counts trading days back from the expiry, so any weekday "
        "holiday inside the holding window moves its sale day one session earlier, while row 78 keeps the named weekday. 'From "
        "matched' is not zero only where the two rows have different week counts, because each row divides by its own count.")

    rep.h("What this changes, and what it does not")
    say("Rows 78 and 81 keep their rules, results and grades. The strategy tracker's disagreement D1 now states this cause. Any "
        "forward ledger of the Friday-to-Monday sale has to say what it does when the week's contract expires on a Monday or "
        f"Monday is shut: the two rows chose differently, and that choice decided {len(hol)} of {n78} weeks here.")
    if args.save:
        out = pd.concat([d78.merge(m[KEY + ["_merge"]], on=KEY).assign(source_row="78"),
                         d81.merge(m[KEY + ["_merge"]], on=KEY).assign(source_row="81")])
        out["_merge"] = out["_merge"].map({"both": "matched", "left_only": "only in row 78", "right_only": "only in row 81"})
        out.rename(columns={"_merge": "match"}).to_csv(mclib.RESULTS / "92_weeks.csv", index=False)
        ctx.to_csv(mclib.RESULTS / "92_context.csv", index=False)
    rep.save()


if __name__ == "__main__":
    main()
