"""
ROW 88 - the Monday-to-Friday 1.5-move strangle across five indices, pooled. A MEASUREMENT on results already graded by
rows 77, 82 and 86; no new trade, no new price is read, no gate.

THE ROW: research/roadmap.md row 88, registered 2026-10-15; the report prints it as written, read at run time.

HOW THE ROW'S WORDS ARE APPLIED (fixed before any pooled number was computed; printed in the report)
    NIFTY       results/77_trades_always.csv, rows with z == 1.5, column strangle_fri: rupees per lot of 65 after cost
                (row 77's own half-spread, Rs 0.05 a unit each way). Per Rs 1 lakh of index notional = strangle_fri x
                100,000 / (65 x the index close on week_start), the close from 76_weekly_otm_selling.load_close() (loaded
                with importlib.util.spec_from_file_location); week_start is the week's first trading day, the entry day.
                A week whose strangle_fri is blank (a leg missing) is not a traded week.
    BANKNIFTY,  results/82_weeks.csv, symbol BANKNIFTY / FINNIFTY / MIDCPNIFTY (its NIFTY rows are row 82's own parity-
    FINNIFTY,   move version and are not used), column pnl_lakh: rupees per Rs 1 lakh of index notional at entry, after
    MIDCPNIFTY  cost (row 82's half-spread, Rs 0.20 a unit BANKNIFTY, Rs 0.10 the other two). A blank pnl_lakh is a skipped
                week (its 'skip' column says why).
    SENSEX      results/86_weeks.csv, status 'traded', column pnl_rs: rupees per lot of 20 after cost (row 86's half-spread
                Rs 0.20 a unit). Per Rs 1 lakh = pnl_rs x 100,000 / (20 x F_entry), F_entry being the entry day's parity
                forward, the same base row 82 used (u = 100,000 / F).
    scaling     a per-lot result is scaled to Rs 1 lakh in proportion; costs are nearly all proportional to premium, so
                this moves a fixed per-order fee in proportion too (under a rupee a week per lakh).
    week        the calendar week, Monday to Sunday, of the entry day; "common weeks" = weeks both indices traded.
    year        the calendar year of the entry day.
    t           mean / (standard deviation / sqrt(n)), standard deviation with n - 1.
    worst run   the largest fall of the running total from a high point to a later low (mclib.worst_run_rs).
    pooled      each week, the plain average of the per-lakh results of the indices that traded that week: Rs 1 lakh of
                total notional split equally among them. A week with one index is that index alone.
    The test capital  an illustration only, in slices of Rs 1 lakh of pooled notional: margin 11% of notional (row 76's naked
                strangle assumption, not a SPAN run), sized with mclib.size_on_capital on the whole pooled record.

Run:  .venv/bin/python 88_pooled_strangle.py [--save]
"""
import importlib.util
import textwrap

import numpy as np
import pandas as pd

import mclib
from mclib import Report, of, worst_run_rs

ROOT = mclib.ROOT
RES = mclib.RESULTS
NAME = "88_pooled_strangle"
NOTIONAL = 100_000
ORDER = ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "SENSEX"]
SINCE = pd.Timestamp("2024-01-01")
MARGIN_PCT = 0.11
WRAP = 140


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


r76 = _load("r76_weekly_otm_selling", "76_weekly_otm_selling.py")


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def registered_row():
    for ln in (ROOT / "research" / "roadmap.md").read_text().splitlines():
        if ln.startswith("| 88 |"):
            return ln
    return "(row 88 not found in research/roadmap.md)"


def tstat(x):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 1 and x.std(ddof=1) > 0 else np.nan


# ------------------------------------------------------------------------------------------------------------ data
def load_weeks():
    notes = {}
    close = r76.load_close()
    a = pd.read_csv(RES / "77_trades_always.csv", parse_dates=["week_start", "exit", "expiry"])
    a = a[a.z == 1.5]
    notes["NIFTY blank"] = int(a.strangle_fri.isna().sum())
    a = a[a.strangle_fri.notna()]
    lvl = close.reindex(a.week_start).to_numpy(float)
    if np.isnan(lvl).any():
        raise SystemExit(f"NIFTY close missing on {int(np.isnan(lvl).sum())} entry days")
    nifty = pd.DataFrame({"index": "NIFTY", "entry": a.week_start.to_numpy(), "exit": a.exit.to_numpy(),
                          "level": lvl, "pnl": a.strangle_fri.to_numpy() * NOTIONAL / (65 * lvl)})

    b = pd.read_csv(RES / "82_weeks.csv", parse_dates=["entry", "exit"])
    b = b[b.symbol.isin(["BANKNIFTY", "FINNIFTY", "MIDCPNIFTY"])]
    notes["82 skipped"] = b[b.pnl_lakh.isna()].groupby("symbol").size().to_dict()
    b = b[b.pnl_lakh.notna()]
    other = pd.DataFrame({"index": b.symbol.to_numpy(), "entry": b.entry.to_numpy(), "exit": b.exit.to_numpy(),
                          "level": b.F.to_numpy(float), "pnl": b.pnl_lakh.to_numpy(float)})

    c = pd.read_csv(RES / "86_weeks.csv", parse_dates=["week", "entry", "exit"])
    notes["SENSEX skipped"] = int((c.status != "traded").sum())
    c = c[c.status == "traded"]
    sensex = pd.DataFrame({"index": "SENSEX", "entry": c.entry.to_numpy(), "exit": c.exit.to_numpy(),
                           "level": c.F_entry.to_numpy(float),
                           "pnl": c.pnl_rs.to_numpy(float) * NOTIONAL / (20 * c.F_entry.to_numpy(float))})

    w = pd.concat([nifty, other, sensex], ignore_index=True)
    w["week"] = w.entry.dt.to_period("W-SUN").dt.start_time
    w["year"] = w.entry.dt.year
    dup = w.duplicated(["index", "week"]).sum()
    if dup:
        raise SystemExit(f"{dup} duplicate (index, week) rows")
    return w.sort_values(["index", "week"]).reset_index(drop=True), notes


# ------------------------------------------------------------------------------------------------------------ tables
def one_line(label, x, extra=None):
    x = np.asarray(x, float)
    d = {"what": label, "weeks": len(x), "Rs per lakh a week": x.mean(), "t": tstat(x),
         "weeks positive %": (x > 0).mean() * 100, "worst week Rs": x.min(), "worst run Rs": worst_run_rs(x)}
    if extra:
        d.update(extra)
    return d


def main():
    args = mclib.cli_args()
    rep = Report(NAME, "Row 88 - the Monday-to-Friday strangle across five indices, pooled", save=args.save)
    w, notes = load_weeks()
    wide = w.pivot(index="week", columns="index", values="pnl")[ORDER]
    pooled = wide.mean(axis=1)
    n_in = wide.notna().sum(axis=1)
    yrs = w.assign(week_year=w.week.dt.year)

    # ---- per index
    per = []
    for s in ORDER:
        g = w[w["index"] == s]
        r = one_line(s, g.pnl)
        rec = g[g.entry >= SINCE].pnl
        r.update({"first week": g.entry.min().date(), "last week": g.entry.max().date(),
                  "since 2024 Rs a week": rec.mean() if len(rec) else np.nan, "since 2024 t": tstat(rec),
                  "since 2024 weeks": len(rec)})
        per.append(r)
    per = pd.DataFrame(per).set_index("what")

    # ---- index-years
    iy = w.groupby(["index", "year"]).pnl.agg(["mean", "size", lambda v: tstat(v)]).reset_index()
    iy.columns = ["index", "year", "mean", "weeks", "t"]
    n_iy, n_pos = len(iy), int((iy["mean"] > 0).sum())
    ytab = iy.assign(cell=[f"{m:+,.0f} (t {t:+.1f}, {n} wk)" if np.isfinite(t) else f"{m:+,.0f} ({n} wk)"
                           for m, t, n in zip(iy["mean"], iy.t, iy.weeks)]) \
        .pivot(index="year", columns="index", values="cell").reindex(columns=ORDER).fillna("-")

    # ---- correlations on common weeks
    corr = pd.DataFrame(index=ORDER, columns=ORDER, dtype=object)
    pairs = []
    for i, s1 in enumerate(ORDER):
        for j, s2 in enumerate(ORDER):
            if i == j:
                corr.loc[s1, s2] = "1"
                continue
            both = wide[[s1, s2]].dropna()
            rho = both[s1].corr(both[s2]) if len(both) > 2 else np.nan
            corr.loc[s1, s2] = f"{rho:+.2f} ({len(both)} wk)" if np.isfinite(rho) else f"- ({len(both)} wk)"
            if i < j and np.isfinite(rho):
                pairs.append((s1, s2, rho, len(both)))
    pairs = pd.DataFrame(pairs, columns=["a", "b", "rho", "n"])

    # ---- pooled book
    pw = pd.DataFrame({"pnl": pooled, "n": n_in})
    prow = [one_line("whole record", pw.pnl, {"indices a week (average)": pw.n.mean()})]
    for y, g in pw.groupby(pw.index.year):
        prow.append(one_line(str(y), g.pnl, {"indices a week (average)": g.n.mean()}))
    rec = pw[pw.index >= SINCE]
    prow.append(one_line("since 2024", rec.pnl, {"indices a week (average)": rec.n.mean()}))
    prow = pd.DataFrame(prow).set_index("what")
    t_pool, m_pool, dd_pool = tstat(pw.pnl), pw.pnl.mean(), worst_run_rs(pw.pnl)
    t_rec, m_rec = tstat(rec.pnl), rec.pnl.mean()
    n_mix = pw.n.value_counts().sort_index()

    # ---- the test capital illustration
    sz = mclib.size_on_capital(pw.pnl.to_numpy(), MARGIN_PCT * NOTIONAL)

    write(rep, w, wide, per, iy, ytab, n_iy, n_pos, corr, pairs, pw, prow, t_pool, m_pool, dd_pool, t_rec, m_rec,
          n_mix, sz, notes)
    rep.save()


def write(rep, w, wide, per, iy, ytab, n_iy, n_pos, corr, pairs, pw, prow, t_pool, m_pool, dd_pool, t_rec, m_rec,
          n_mix, sz, notes):
    first, last = pw.index.min().date(), pw.index.max().date()
    rep.headline = (f"Is it working after cost? NOT GRADED (a measurement). Pooled over five indices the strangle made Rs "
                    f"{m_pool:+,.1f} a week per Rs 1 lakh (t {t_pool:+.2f}), worst run Rs {dd_pool:,.0f} per lakh; "
                    f"{n_pos} of {n_iy} index-years positive.")
    print("\n" + rep.headline)
    say(rep, f"Row 77's NIFTY trade, sell a 1.5-move strangle at the close of the week's first trading day and buy it "
             f"back at the close of its last, was copied to BANKNIFTY, FINNIFTY, MIDCPNIFTY (row 82) and SENSEX (row 86). "
             f"This row adds up those five saved weekly records, nothing new is traded. An equal mix of whichever indices "
             f"traded each week made Rs {m_pool:+,.1f} a week per Rs 1 lakh of index notional over {len(pw)} weeks "
             f"({first} to {last}), t {t_pool:+.2f}; since 2024 Rs {m_rec:+,.1f} a week, t {t_rec:+.2f}.")

    rep.h("What was measured, what it shows")
    say(rep, "Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. "
             "Every rupee figure is after cost, each index at the cost its own row used (costs.py charges plus that row's "
             "stated half-spread), per Rs 1 lakh of index notional a week. Index notional is the index value the position "
             "stands for: one NIFTY lot of 65 at 25,000 is Rs 16.25 lakh of notional.")
    say(rep, "What was measured. Rows 77, 82 and 86 each sold the same weekly strangle (a put below the market and a call "
             "above it, both sold) on one index. Their results were in different units: per lot of 65 for NIFTY, per lot of "
             "20 for SENSEX, per Rs 1 lakh for the other three. Here all five are put on one scale, Rs 1 lakh of index "
             "notional, so they can be compared and averaged. Nothing was re-priced and no rule was changed.")
    best = per["t"].idxmax()
    worst_corr = pairs.loc[pairs.rho.idxmax()] if len(pairs) else None
    say(rep, f"What it shows. All five indices made money on average: from Rs {per['Rs per lakh a week'].min():+,.1f} "
             f"({per['Rs per lakh a week'].idxmin()}) to Rs {per['Rs per lakh a week'].max():+,.1f} "
             f"({per['Rs per lakh a week'].idxmax()}) a week per Rs 1 lakh. The strongest record by t-stat is {best} "
             f"(t {per.loc[best, 't']:+.2f}). The t-stat is the luck-wobble count: how many times bigger the average is "
             f"than the wobble luck alone would give; above 2 means luck alone rarely does it. {n_pos} of {n_iy} "
             f"index-years were positive. The weekly results move together a lot: the correlation (+1 = always move "
             f"together, 0 = unrelated) between pairs runs from {pairs.rho.min():+.2f} to {pairs.rho.max():+.2f}"
             + (f", highest for {worst_corr.a} and {worst_corr.b}" if worst_corr is not None else "") + ".")
    say(rep, f"What it means. The pooled book earned Rs {m_pool:+,.1f} a week per Rs 1 lakh with t {t_pool:+.2f}. Because "
             f"the indices tend to lose in the same weeks, pooling them smooths the record less than five unrelated trades "
             f"would: NIFTY alone made Rs {per.loc['NIFTY', 'Rs per lakh a week']:+,.1f} with t {per.loc['NIFTY', 't']:+.2f}. "
             f"This row has no gate: it says how general the pattern is, not whether to trade it. Only NIFTY and "
             f"SENSEX list weekly options today; BANKNIFTY, FINNIFTY and MIDCPNIFTY lost theirs in November 2024, so from "
             f"December 2024 the pooled book is NIFTY and SENSEX alone.")

    rep.h("The row, as registered (row 88, printed as written)")
    rep.text("```\n" + textwrap.fill(registered_row(), 118) + "\n```")

    rep.h("How the row's words were applied (fixed before any pooled number was computed)")
    rep.text("```\nHOW THE ROW'S WORDS ARE APPLIED" + __doc__.split("HOW THE ROW'S WORDS ARE APPLIED")[1].split("Run:")[0].rstrip("\n")
             + "\n```")
    sk = notes["82 skipped"]
    say(rep, f"Weeks not traded and left out: NIFTY {notes['NIFTY blank']} (a leg missing in row 77's file), "
             + ", ".join(f"{k} {v}" for k, v in sk.items())
             + f" (row 82's skips: no weekly options listed, short week, no strike with both legs traded, and so on), "
               f"SENSEX {notes['SENSEX skipped']} (row 86's skips). The five rows used different half-spreads (NIFTY Rs 0.05 "
               f"a unit, BANKNIFTY and SENSEX Rs 0.20, FINNIFTY and MIDCPNIFTY Rs 0.10); each is kept as its row set it.")

    rep.h("Each index on its own")
    say(rep, "One row is one index over its whole record. Columns: weeks traded; the average result a week per Rs 1 lakh; "
             "its t-stat; the share of weeks that made money; the worst single week; the worst run (the largest fall of "
             "the running total from a high point to a later low); the same average and t since January 2024.")
    show = per[["first week", "last week", "weeks", "Rs per lakh a week", "t", "weeks positive %", "worst week Rs",
                "worst run Rs", "since 2024 weeks", "since 2024 Rs a week", "since 2024 t"]]
    rep.table(show, floatfmt=",.2f")
    say(rep, "What this table says: every index made money on average after its own costs. "
             + "; ".join(f"{s} Rs {per.loc[s, 'Rs per lakh a week']:+,.1f} (t {per.loc[s, 't']:+.2f})" for s in ORDER)
             + ". Since 2024: "
             + "; ".join(f"{s} Rs {per.loc[s, 'since 2024 Rs a week']:+,.1f} (t {per.loc[s, 'since 2024 t']:+.2f}, "
                         f"{int(per.loc[s, 'since 2024 weeks'])} wk)" for s in ORDER if per.loc[s, "since 2024 weeks"] > 0)
             + f". The worst single week was {per['worst week Rs'].idxmin()}'s, Rs {per['worst week Rs'].min():+,.0f} "
               f"per lakh.")

    rep.h("Year by year")
    say(rep, "One row is one calendar year (of the entry day). Each cell is that index's average result a week per Rs 1 "
             "lakh, its t-stat and the number of weeks traded; '-' means the index had no weekly options in the file "
             "that year. First and last years are part years.")
    rep.table(ytab)
    neg = iy[iy["mean"] <= 0]
    say(rep, f"What this table says: {of(n_pos, n_iy)} index-years were positive. The losing ones: "
             + ("; ".join(f"{r['index']} {r.year} (Rs {r['mean']:+,.1f}, {r.weeks} wk)" for _, r in neg.iterrows())
                if len(neg) else "none")
             + ". A single year is 50 weeks or fewer, so a year's t-stat is small even when the year is good.")

    rep.h("Do the indices win and lose in the same weeks?")
    say(rep, "One row and one column per index. Each cell is the correlation of the two indices' weekly results on the "
             "weeks both traded (+1 = they always move together, 0 = unrelated, -1 = opposite), with the number of "
             "common weeks.")
    rep.table(corr)
    say(rep, f"What this table says: the correlations run from {pairs.rho.min():+.2f} to {pairs.rho.max():+.2f}, average "
             f"{pairs.rho.mean():+.2f} over {len(pairs)} pairs. The same market move (a sharp fall or rise in Indian "
             f"shares) hurts all five strangles in the same week, so a second index adds less safety than a second, "
             f"unrelated trade would. Pairs with SENSEX share only its weeks from 2023-08, and with FINNIFTY or MIDCPNIFTY "
             f"only to 2024-11, so those cells rest on fewer weeks.")

    rep.h("The pooled book")
    mix = ", ".join(f"{int(k)} {'index' if k == 1 else 'indices'} in {v} weeks" for k, v in n_mix.items())
    say(rep, f"Each week the pooled book holds Rs 1 lakh of notional split equally among the indices that traded that "
             f"week ({mix}). One row is a period. Columns as in the first table, plus how many indices the book held in an "
             f"average week; the worst run is within the period.")
    rep.table(prow.astype({"weeks": str})[["weeks", "indices a week (average)", "Rs per lakh a week", "t", "weeks positive %", "worst week Rs",
                    "worst run Rs"]], floatfmt=",.2f")
    py = prow.drop(["whole record", "since 2024"])
    say(rep, f"What this table says: over {len(pw)} weeks the pooled book made Rs {m_pool:+,.1f} a week per Rs 1 lakh, "
             f"t {t_pool:+.2f}, with a worst run of Rs {dd_pool:,.0f} per lakh; {of(int((py['Rs per lakh a week'] > 0).sum()), len(py))} "
             f"calendar years were positive. Since 2024 it made Rs {m_rec:+,.1f} a week, t {t_rec:+.2f}. Before 2019-02 the "
             f"book is BANKNIFTY alone (NIFTY's record in row 77 starts in 2019-02), and from 2024-12 it is NIFTY and "
             f"SENSEX alone.")

    rep.h("On the test capital (an illustration, not a graded size)")
    mclib.sizing_table(rep, sz, m_pool, "week", unit="Rs 1 lakh slice", what="Rs 1 lakh slices of notional")
    nl = w[w["index"] == "NIFTY"].sort_values("entry").level.iloc[-1] * 65 / NOTIONAL
    sl_ = w[w["index"] == "SENSEX"].sort_values("entry").level.iloc[-1] * 20 / NOTIONAL
    say(rep, f"Real lots are large: at the last week in these files one NIFTY lot of 65 was Rs {nl:,.1f} lakh of notional "
             f"and one SENSEX lot of 20 Rs {sl_:,.1f} lakh. So the risk-managed {sz['risk_lots']} slices (Rs "
             f"{sz['risk_lots']} lakh of notional) is about {sz['risk_lots'] / (nl + sl_):.1f} pairs of one NIFTY lot and one "
             f"SENSEX lot, and today the pool can only be NIFTY plus SENSEX. Margin here is row 76's 11% of notional "
             f"assumption, not a SPAN run.")

    rep.h("Limits")
    say(rep, "These are the saved results of rows 77, 82 and 86, each with its own prices, buyback rules and half-spread; "
             "their limits carry over (row 82's and row 86's untraded buybacks priced by formula, row 86's thin SENSEX "
             "prices before 2025, row 77's VIX-set strikes for NIFTY against the straddle-set strikes of the others). "
             "Converting a per-lot result to Rs 1 lakh scales the per-order fee with it (under a rupee a week per lakh). "
             "No new data was read and the result grades nothing.")


if __name__ == "__main__":
    main()
