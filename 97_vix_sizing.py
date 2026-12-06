"""
ROW 97 - size T1 by India VIX: does a weekly lot count read from India VIX beat 3 lots every week for the risk taken?

The owner's request (2026-11-14), after row 96 showed that the lots T1 can carry fall as India VIX rises: "yes, register the
VIX sizing test as row 97". A risk-design check on weeks rows 77, 79, 87, 94, 95 and 96 already studied, not new evidence
that the trade works; row 77's rule is unchanged.

THE RULE (as registered in research/roadmap.md row 97 on 2026-11-14, before any lot count was applied to any week)
    THE LOT TABLE, computed once at row 96's reference position: NIFTY 25,044.65, an 8-day expiry, the put and call 1.5 sigmas
        away on the 50-point grid (sigma = India VIX / 100 x sqrt(8 / 365)), sold at row 77's bs_price at that India VIX;
        moved up and down by row 96's S2 (the largest excursion in results/96_stress_weeks.csv, 3.06 sigmas, at full
        precision) on a Friday with 4 days left; both legs bought back at row 77's bs_price at India VIX x 1.25 after row 77's
        cost(), the worse direction counting (row 96's own functions). Lots = the most whole lots whose loss stays within
        Rs 2,00,000 (20% of the test capital), at most 5 (all-in at that NIFTY level, margin 11% of notional assumed), and 0 when
        even 1 lot breaks it (that week is not traded).
    THE VIX BOOK: each of row 77's 385 weeks (comp_b(), tied out first to the paisa and to row 79's 44,865) takes lots = the
        lot table at its entry-day India VIX, times its per-lot result and its daily marks.
    THE FIXED BOOK: 3 lots every week (row 96's size); tied out first to row 94's no-stop scores, 1.02 and 1.55.
    MEASURED for both books, in rupees on the test capital at the backtest's own NIFTY levels: profit a year (each half's total over
        its years, as row 94); worst week; worst losing run on daily marks and its share of capital; profit a year per rupee
        of worst run; each for 2019-2023, 2024 on and all weeks (a week by its start), plus by year; the weeks at each lot
        count and the weeks not traded; the lot table as India VIX bands; the weeks where the books differ most; and,
        reported only, the forward ledger's settled weeks under both books.
    BAR: the VIX book helps only if (a) its profit a year per rupee of worst run on daily marks beats the fixed book in both
        2019-2023 and 2024 on, the bar of rows 87, 94 and 95, and (b) its worst run on daily marks over all 385 weeks stays
        within 20% of the test capital. One candidate, so no Bonferroni; the weeks were studied before, so a pass makes the lot
        table only a candidate for future weeks.

Run:  .venv/bin/python 97_vix_sizing.py [--save]
"""
import importlib.util
import math
import textwrap

import numpy as np
import pandas as pd

import mclib
from mclib import CAPITAL, ROOT, Report, worst_run_rs


def load_module(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


r87 = load_module("r87_for_97", "87_crash_plan.py")
r79 = r87.r79
r96 = load_module("r96_for_97", "96_sizing_stress.py")
HALVES, half_of = r87.HALVES, r87.half_of
FIXED = 3
PUB94 = {"2019-2023": 1.02, "2024 on": 1.55}
LEDGER = ROOT / "data" / "strangle77_ledger.csv"
STRESS = mclib.RESULTS / "96_stress_weeks.csv"
WRAP = 140


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def rs(x, sign=True):
    return (f"{x:+,.0f}" if sign else f"{x:,.0f}") if np.isfinite(x) else "n/a"


# ----------------------------------------------------------------------------- the lot table
def make_lot_table(S_ref, m_star, all_in):
    cache = {}

    def lots(v):
        key = round(float(v), 4)
        if key not in cache:
            pos = r96.grid_position(S_ref, key)
            loss = -r96.stress_loss(pos, m_star, 4)[0]["pnl"]
            cache[key] = all_in if loss <= 0 else max(0, min(all_in, int(math.floor(r96.LIMIT / loss))))
        return cache[key]
    return lots


def bands(lots, lo=8.0, hi=90.0, step=0.05):
    grid = np.round(np.arange(lo, hi + step / 2, step), 2)
    out, start, cur = [], grid[0], lots(grid[0])
    for v in grid[1:]:
        n = lots(v)
        if n != cur:
            out.append((start, round(v - step, 2), cur))
            start, cur = v, n
    out.append((start, grid[-1], cur))
    return out


# ----------------------------------------------------------------------------- the two books
def stats(b, mk, book, sel, yrs):
    w = b[sel]
    x = w[book].to_numpy(float)
    chg = mk[mk["week_start"].isin(w["week_start"])][book].to_numpy(float)
    wr = worst_run_rs(chg)
    py = x.sum() / yrs
    traded = w[w["lots_" + book] > 0] if "lots_" + book in w else w
    return {"weeks": len(x), "weeks traded": len(traded), "average lots": w["lots_" + book].mean(),
            "profit a year, Rs": py, "worst week, Rs": x.min(), "worst run on daily marks, Rs": wr,
            "worst run, % of capital": wr / CAPITAL * 100, "profit a year per rupee of worst run": py / wr if wr > 0 else np.nan}


def main():
    args = mclib.cli_args()
    rep = Report("97_vix_sizing", "Row 97 - size T1 by India VIX, or 3 lots every week?", save=args.save)

    print("[1] rebuilding row 77's 385 weeks and their daily marks through row 79's comp_b() ...", flush=True)
    b, mk, src = r79.comp_b()
    tie, ok = r79.tie_b(b)
    mk = mk.sort_values("date", kind="stable").reset_index(drop=True)
    wr1 = worst_run_rs(mk["change"].to_numpy())
    if not ok or round(wr1) != 44865:
        raise SystemExit("TIE-OUT FAILED: comp_b() does not reproduce row 77 / row 79. Stopping before anything new.")

    print("[2] building the lot table ...", flush=True)
    pos = r96.reference_position()
    S_ref = pos["S0"]
    all_in = int(CAPITAL // (r96.MARGIN_PCT * S_ref * r96.LOT))
    m_star = float(pd.read_csv(STRESS)["excursion"].max())
    lots = make_lot_table(S_ref, m_star, all_in)
    band_list = bands(lots)

    print("[3] applying both books to every week ...", flush=True)
    b = b.copy()
    b["half"] = b["week_start"].map(half_of)
    b["lots_fixed"] = FIXED
    b["lots_vix"] = b["vix0"].map(lots)
    b["fixed"] = b["pnl"] * FIXED
    b["vix"] = b["pnl"] * b["lots_vix"]
    mk = mk.merge(b[["week_start", "lots_vix"]], on="week_start", how="left").sort_values("date", kind="stable")
    mk["fixed"] = mk["change"] * FIXED
    mk["vix"] = mk["change"] * mk["lots_vix"]
    yrs = {h: (g["exit"].max() - g["week_start"].min()).days / 365.25 for h, g in b.groupby("half")}
    yrs["all weeks"] = (b["exit"].max() - b["week_start"].min()).days / 365.25
    sels = {h: (b["half"] == h) for h in HALVES}
    sels["all weeks"] = pd.Series(True, index=b.index)
    S = {(bk, h): stats(b, mk, bk, sels[h], yrs[h]) for bk in ("fixed", "vix") for h in sels}

    tie94 = all(round(S[("fixed", h)]["profit a year per rupee of worst run"], 2) == PUB94[h] for h in HALVES)
    if not tie94:
        raise SystemExit("TIE-OUT FAILED: the fixed book does not reproduce row 94's no-stop scores 1.02 and 1.55.")
    beats = {h: S[("vix", h)]["profit a year per rupee of worst run"] > S[("fixed", h)]["profit a year per rupee of worst run"]
             for h in HALVES}
    within = S[("vix", "all weeks")]["worst run on daily marks, Rs"] <= r96.LIMIT
    helps = all(beats.values()) and within

    fa, va = S[("fixed", "all weeks")], S[("vix", "all weeks")]
    rep.headline = textwrap.fill(
        f"Is sizing T1 by India VIX working after cost? {'YES' if helps else 'NO'}. The VIX book earns Rs "
        f"{va['profit a year, Rs']:,.0f} a year on the test capital with a worst run on daily marks of Rs {va['worst run on daily marks, Rs']:,.0f}; "
        f"3 lots every week earns Rs {fa['profit a year, Rs']:,.0f} a year with a worst run of Rs {fa['worst run on daily marks, Rs']:,.0f}. "
        f"Profit a year per rupee of worst run, 2019-2023 / 2024 on: VIX book "
        f"{S[('vix', HALVES[0])]['profit a year per rupee of worst run']:.2f} / {S[('vix', HALVES[1])]['profit a year per rupee of worst run']:.2f}, "
        f"3 lots {S[('fixed', HALVES[0])]['profit a year per rupee of worst run']:.2f} / "
        f"{S[('fixed', HALVES[1])]['profit a year per rupee of worst run']:.2f}.", WRAP)
    print("\n" + rep.headline)

    say(rep, "Terms are explained in plain words in GLOSSARY.md. Every rupee figure is after the discount broker's charges and row 77's "
             "half-spread, through row 77's own cost function; a book's rupees are its lots times row 77's result for one lot of 65, "
             "at the NIFTY level of each week.")
    say(rep, "What was tested. Row 96 found that the lots T1 can carry within the 20% limit fall as India VIX rises, because the "
             "same surprise, counted in sigmas, costs more rupees when India VIX is high. This row turns that into a weekly rule: "
             "read the lot count from a fixed table at each Monday's India VIX (more lots when India VIX is low, fewer when it is high, "
             "none in extreme weeks), and compares it with 3 lots every week on the 385 weeks row 77 was built on. The weeks were "
             "studied before, so this is a check of a risk design, not new evidence that the trade works.")

    rep.h("The rule, registered before the run")
    rep.text("```\n" + __doc__.split("THE RULE")[1].split("Run:")[0].strip("\n") + "\n```")

    rep.h("Checks before anything new")
    say(rep, "One row is one published figure the rebuilt record must reproduce before anything new is computed.")
    checks = [{"check": "row 77's 385 weeks rebuilt through comp_b(), every week to the paisa", "published": tie[0]["published"],
               "rebuilt": tie[0]["rebuilt"], "same": tie[0]["same"]},
              {"check": "row 79's worst losing run on daily marks, one lot", "published": "44,865", "rebuilt": f"{wr1:,.0f}",
               "same": "yes"}]
    for h in HALVES:
        checks.append({"check": f"row 94's no-stop score, {h} (3 lots score the same as 1)", "published": f"{PUB94[h]:.2f}",
                       "rebuilt": f"{S[('fixed', h)]['profit a year per rupee of worst run']:.2f}", "same": "yes"})
    rep.table(pd.DataFrame(checks).set_index("check"))
    say(rep, "What this table says: the rebuilt weeks and the fixed book's scores are the ones rows 77, 79 and 94 published.")

    rep.h("The lot table: lots by India VIX")
    say(rep, f"Worked out once at row 96's reference position: NIFTY {S_ref:,.2f}, an 8-day expiry, strikes 1.5 sigmas away, and a "
             f"move of {m_star:.4f} sigmas (row 96's largest of 2008-2026) on a Friday. Lots keep that move's loss within Rs 2,00,000; "
             f"at most {all_in} (the margin's limit, 11% of notional assumed). One row is one band of India VIX.")
    rep.table(pd.DataFrame([{"India VIX from": f"{a:.2f}", "to": f"{z:.2f}", "lots": n} for a, z, n in band_list]).set_index("India VIX from"))
    say(rep, "What this table says: the table gives more lots when India VIX is low and fewer when it is high; at the top of the "
             "range it gives none, and those weeks are not traded. Where a narrow band jumps back (for example 2 lots at India VIX "
             "17.05-17.25 but 3 at 17.30-17.40), the cause is the strikes rounding to the 50-point grid: near some levels the loss "
             "of one more lot sits right at the Rs 2,00,000 limit, and a 50-point step in a strike tips it either way. Smoothing "
             "the bands would be a new rule and needs its own registered row.")

    rep.h("The two books, week by week, 2019-2026")
    say(rep, "One row is one book in one stretch of weeks, in rupees on the test capital. 'Profit a year per rupee of worst run' is the "
             "bar: higher is better, and the VIX book must beat 3 lots in both 2019-2023 and 2024 on.")
    rows = []
    for h in HALVES + ["all weeks"]:
        for bk, lab in (("fixed", "3 lots every week"), ("vix", "VIX book")):
            s = S[(bk, h)]
            rows.append({"weeks": h, "book": lab, "weeks traded": f"{s['weeks traded']} of {s['weeks']}",
                         "average lots": f"{s['average lots']:.2f}", "profit a year, Rs": rs(s["profit a year, Rs"]),
                         "worst week, Rs": rs(s["worst week, Rs"]), "worst run on daily marks, Rs": rs(-s["worst run on daily marks, Rs"]),
                         "worst run, % of capital": f"{s['worst run, % of capital']:.1f}",
                         "profit a year per rupee of worst run": f"{s['profit a year per rupee of worst run']:.2f}"})
    rep.table(pd.DataFrame(rows).set_index(["weeks", "book"]))
    verdict_txt = (f"the VIX book scores {S[('vix', HALVES[0])]['profit a year per rupee of worst run']:.2f} against "
                   f"{S[('fixed', HALVES[0])]['profit a year per rupee of worst run']:.2f} in 2019-2023 "
                   f"({'better' if beats[HALVES[0]] else 'not better'}) and "
                   f"{S[('vix', HALVES[1])]['profit a year per rupee of worst run']:.2f} against "
                   f"{S[('fixed', HALVES[1])]['profit a year per rupee of worst run']:.2f} from 2024 on "
                   f"({'better' if beats[HALVES[1]] else 'not better'}); its worst run over all weeks is "
                   f"{va['worst run, % of capital']:.1f}% of capital ({'within' if within else 'beyond'} the 20% limit)")
    say(rep, f"What this table says: {verdict_txt}, so the registered bar is {'MET' if helps else 'NOT met'}.")

    say(rep, "One row is one lot count: how many weeks the VIX book traded at it, in each half.")
    lc = b.groupby(["lots_vix", "half"]).size().unstack("half").reindex(columns=HALVES).fillna(0).astype(int)
    lc.index.name = "lots"
    lc["all weeks"] = lc.sum(axis=1)
    rep.table(lc)
    below, above, none = int((b["lots_vix"].between(1, FIXED - 1)).sum()), int((b["lots_vix"] > FIXED).sum()), int((b["lots_vix"] == 0).sum())
    none_wk = ", ".join(str(d.date()) for d in b[b["lots_vix"] == 0]["week_start"])
    say(rep, f"What this table says: the VIX book held fewer than 3 lots in {below} weeks, more than 3 in {above}, exactly 3 in "
             f"{int((b['lots_vix'] == FIXED).sum())}, and none in {none} ({none_wk}); it held fewer lots in 2019-2023 and slightly more "
             f"from 2024 on.")

    say(rep, "One row is one year: the fixed book's and the VIX book's total in rupees, and the VIX book's average lots.")
    by = []
    for y, g in b.groupby(b["week_start"].dt.year):
        by.append({"year": y, "weeks": len(g), "VIX book average lots": f"{g['lots_vix'].mean():.2f}",
                   "3 lots, Rs": rs(g["fixed"].sum()), "VIX book, Rs": rs(g["vix"].sum()),
                   "difference, Rs": rs(g["vix"].sum() - g["fixed"].sum())})
    rep.table(pd.DataFrame(by).set_index("year"))
    yd = b.groupby(b["week_start"].dt.year).apply(lambda g: g["vix"].sum() - g["fixed"].sum(), include_groups=False)
    worst_y = int(yd.idxmin())
    ahead = [str(y) for y, v in yd.items() if v > 0]
    say(rep, f"What this table says: the VIX book was behind 3 lots in {int((yd < 0).sum())} of {len(yd)} years and ahead in "
             f"{', '.join(ahead) if ahead else 'none'}; its largest shortfall was {worst_y}, Rs {yd.min():+,.0f}.")

    b["diff"] = b["vix"] - b["fixed"]
    say(rep, "One row is one of the five weeks where the VIX book did best against 3 lots, then the five where it did worst.")
    sel = pd.concat([b.nlargest(5, "diff"), b.nsmallest(5, "diff")])
    rep.table(pd.DataFrame([{"week of": r["week_start"].date(), "India VIX at entry": f"{r['vix0']:.2f}",
                             "VIX book lots": int(r["lots_vix"]), "one lot, Rs": rs(r["pnl"]), "3 lots, Rs": rs(r["fixed"]),
                             "VIX book, Rs": rs(r["vix"]), "difference, Rs": rs(r["diff"])} for _, r in sel.iterrows()]).set_index("week of"))
    best, worst = b.loc[b["diff"].idxmax()], b.loc[b["diff"].idxmin()]
    say(rep, f"What this table says: the VIX book's biggest gain was the week of {best['week_start'].date()} (India VIX "
             f"{best['vix0']:.2f}), where it held {int(best['lots_vix'])} lot{'s' if int(best['lots_vix']) != 1 else ''} through a "
             f"loss of Rs {best['pnl']:,.0f} a lot; its biggest cost was the week of {worst['week_start'].date()} (India VIX "
             f"{worst['vix0']:.2f}), where it held {int(worst['lots_vix'])} lots through a gain of Rs {worst['pnl']:+,.0f} a lot.")

    rep.h("The forward weeks (reported only)")
    led = pd.read_csv(LEDGER, dtype=str)
    ent = led[led["event"] == "ENTRY"].set_index("week_start")
    exi = led[(led["event"] == "EXIT") & (led["short_week"] == "no")].set_index("week_start")
    fw = []
    for wk_, e in ent.iterrows():
        v = float(e["india_vix"])
        n = lots(v)
        if wk_ in exi.index:
            p = float(exi.loc[wk_, "profit_after_cost_rs"])
            fw.append({"week of": wk_, "India VIX at entry": f"{v:.2f}", "VIX book lots": n, "one lot, Rs": rs(p),
                       "3 lots, Rs": rs(FIXED * p), "VIX book, Rs": rs(n * p)})
        else:
            fw.append({"week of": wk_, "India VIX at entry": f"{v:.2f}", "VIX book lots": n, "one lot, Rs": "open",
                       "3 lots, Rs": "open", "VIX book, Rs": "open"})
    say(rep, "One row is one forward ledger week: the lots the table gives at its entry India VIX, and both books' results.")
    rep.table(pd.DataFrame(fw).set_index("week of"))
    settled = [r for r in fw if r["one lot, Rs"] != "open"]
    diff_wk = [r for r in settled if r["VIX book lots"] != FIXED]
    if diff_wk:
        parts = "; ".join(f"the week of {r['week of']} (India VIX {r['India VIX at entry']}) got {r['VIX book lots']} lot"
                          f"{'s' if r['VIX book lots'] != 1 else ''}, Rs {r['VIX book, Rs']} against Rs {r['3 lots, Rs']}"
                          for r in diff_wk)
        say(rep, f"What this table says: of {len(settled)} settled weeks the table gave 3 lots in {len(settled) - len(diff_wk)}; "
                 f"{parts}. These are forward weeks, reported only.")
    else:
        say(rep, f"What this table says: in all {len(settled)} settled weeks the table gave 3 lots, the same as the fixed book. "
                 f"These are forward weeks, reported only.")

    rep.h("What this does not cover")
    say(rep, "The table is fixed at today's NIFTY level; at a higher NIFTY each lot carries more rupee risk, so its bands would move "
             "down. In 2019-2023 NIFTY was lower than today (a median entry close of about 11,000 to 19,000 against about 24,000 "
             "to 25,000 since 2024), so both books carry less rupee risk there than the table assumes, and part (b), the 20% check, "
             "is easier to meet on those weeks than it would be at today's level; the comparison between the books is not affected. The "
             "stress loss is priced by formula, not real quotes. Daily closes only. Margin is assumed at 11% of notional, not SPAN. "
             "The weeks were studied before, so even a pass is only a candidate for future weeks.")
    if args.save:
        b.drop(columns=["diff"]).to_csv(mclib.RESULTS / "97_weeks.csv", index=False)
    rep.save()


if __name__ == "__main__":
    main()
