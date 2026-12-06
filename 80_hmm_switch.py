"""
ROW 80 - THE HMM CALM/WILD SWITCH ON THE SHORT-VOLATILITY TRADES, against a same-rate India VIX cut.

THE ROW (as registered in research/roadmap.md row 80 on 2026-10-15, before any HMM state or VIX level was lined up with
any trade; known beforehand: the trades' published results, row 77's five worst weeks and yearly totals, and row 32's
yearly share of wild days)
    HMM: row 32's code unchanged (from-scratch Baum-Welch, k-means plus 4 random starts plus last year's fit as a warm
    start, 0.05% floor on state sd, states relabelled calmest first, seed 7), K = 2 Gaussian states on daily official
    close-to-close log returns from 1996-01-02 (data/NIFTY 50_day.csv to 2026-05-19, data/NIFTY 50_yahoo_daily.csv
    after, nothing after 2026-09-29), refit at each year end on all returns to 31 December of the year before; forward
    filter only.
    SIGNAL for a trade entered on trading day t: P(wild at t given returns to t-1), the filtered probability at t-1
    pushed one step through that year's transition table, so only the previous close is used.
    SWITCH: skip the trade when that probability is above 0.5; a skipped trade books zero.
    CONTROL AT THE SAME RATE: within each strategy's graded trades, skip the same NUMBER of trades the switch skipped,
    choosing those with the highest India VIX close at t-1 (ties to the earlier date). The VIX threshold is therefore
    set with hindsight, which favours the control.
    GRADED: row 77 as published ('always trade' 1.5 sigma strangle, first close to last close of the week) and row 60
    (15:00 to 15:29 straddle, ordinary days, measured spread). Beside, not graded: row 48 (expiry-day straddle at the
    open), and K = 3 with wild = the wildest state.
    PASS: for at least one of the two graded strategies, BOTH (1) the switched book minus always trading, profit per
    trade with skipped trades at zero, above zero by more than 2.24 luck-wobbles, and (2) the switched book minus the
    same-rate VIX book, the same measure, above zero by more than 2.24 luck-wobbles; luck-wobbles from a block bootstrap
    by calendar month, 5,000 draws, seed 7.

HOW ROW 32'S FITS ARE REPRODUCED EXACTLY: row 32 drew every random start from one generator seeded 7, first for its
synthetic check and then for each year's K = 2 and K = 3 fits in that order. This script replays the same sequence
(the synthetic check runs silently), so every yearly fit is row 32's own; step zero checks it against row 32's report.

Run:  .venv/bin/python 80_hmm_switch.py [--save]
      needs results/79_components.csv, written by `79_short_vol_book.py --save` (the three trades, already tied out)
WRITES ONLY with --save: results/80_hmm_switch.md and results/80_signals.csv (one row a trading day from 2010: the
HMM's probability of the wild state tomorrow for K = 2 and 3, and India VIX). DOWNLOADS NOTHING.
"""
import importlib.util
import re
import textwrap
import time

import numpy as np
import pandas as pd

import mclib
from mclib import ROOT, Report, of, worst_run_rs

BAR = 2.24
DRAWS, SEED = 5000, 7
LAST_DAY = pd.Timestamp("2026-09-29")
FIRST_SCORE_YEAR = 2010
WRAP = 140
NAMES = {"B": "Monday-to-Friday strangle (row 77)", "A": "closing dip (row 60)", "C": "expiry-day straddle (row 48)"}
# row 32's published K = 2 table: days per year on which the wild state was the most likely filtered state
PUB32_K2 = {2010: (5, 252), 2011: (28, 247), 2012: (0, 251), 2013: (23, 250), 2014: (0, 244), 2015: (14, 248),
            2016: (10, 247), 2017: (0, 248), 2018: (10, 246), 2019: (9, 245), 2020: (71, 252), 2021: (17, 248),
            2022: (29, 248), 2023: (0, 246), 2024: (8, 249), 2025: (14, 249)}
PUB32_FINAL_K2 = {"mean calm": 0.096, "sd calm": 0.859, "stay calm": 0.983, "mean wild": -0.073, "sd wild": 2.237,
                  "stay wild": 0.960}


def load_module(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Quiet:
    """Stands in for row 32's Report during the replayed synthetic check: nothing is printed or written."""
    def h(self, *a, **k):
        pass

    def text(self, *a, **k):
        pass

    def table(self, *a, **k):
        pass


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def tstat(x):
    x = np.asarray(x, float)
    s = x.std(ddof=1) if len(x) > 2 else 0.0
    return float(x.mean() / (s / np.sqrt(len(x)))) if s > 0 else float("nan")


# ----------------------------------------------------------------------------- the HMM, walk-forward, row 32's fits
def walk_forward(m32, x_all, idx):
    rng = np.random.default_rng(SEED)
    m32.synthetic_check(Quiet(), rng)                     # consumes the generator exactly as row 32 did
    years = sorted(set(idx.year))
    score_years = [y for y in years if y >= max(FIRST_SCORE_YEAR, years[0] + 5)]
    fits = {2: {}, 3: {}}
    nxt = {2: np.full(len(x_all), np.nan), 3: np.full(len(x_all), np.nan)}
    filt = {2: np.full(len(x_all), np.nan), 3: np.full(len(x_all), np.nan)}
    for Y in score_years:
        xtr = x_all[idx.year < Y]
        upto = idx.year <= Y
        pos = np.where(idx[upto].year == Y)[0]
        gidx = np.where(upto)[0][pos]
        for K in (2, 3):                                  # row 32's order: K = 2 then K = 3, every year
            p = m32.fit_hmm(xtr, K, rng, warm=fits[K].get(Y - 1))
            fits[K][Y] = p
            alpha = m32.filter_probs(x_all[upto], p)[pos]  # P(state at t | returns to t)
            nxt[K][gidx] = (alpha @ p["A"])[:, K - 1]      # P(wildest state at t+1 | returns to t)
            filt[K][gidx] = alpha[:, K - 1]
    return fits, nxt, filt


def prev_value(series_index, values, dates):
    """For each date, the value on the last index day strictly before it."""
    pos = np.searchsorted(series_index.values, pd.DatetimeIndex(dates).values, side="left") - 1
    out = np.where(pos >= 0, values[np.clip(pos, 0, None)], np.nan)
    return out


# ----------------------------------------------------------------------------- the grade
def month_bootstrap(d, months, rng):
    """Block bootstrap by calendar month: resample whole months of trades with replacement; returns the spread of the
    average per trade across draws."""
    groups = [np.flatnonzero(months == m) for m in np.unique(months)]
    sums = np.array([d[g].sum() for g in groups])
    counts = np.array([len(g) for g in groups])
    pick = rng.integers(0, len(groups), size=(DRAWS, len(groups)))
    means = sums[pick].sum(axis=1) / counts[pick].sum(axis=1)
    return float(means.std(ddof=1))


def grade(tr, sig, vix_prev, rng):
    """tr: one strategy's trades (entry, pnl). Returns the books and the two differences."""
    pnl = tr["pnl"].to_numpy(float)
    skip_h = sig > 0.5
    n = int(skip_h.sum())
    order = np.lexsort((tr["entry"].values.astype("int64"), -np.nan_to_num(vix_prev, nan=-1e9)))
    skip_v = np.zeros(len(pnl), bool)
    skip_v[order[:n]] = True
    d1 = np.where(skip_h, -pnl, 0.0)
    d2 = pnl * (skip_v.astype(float) - skip_h.astype(float))
    months = tr["entry"].dt.to_period("M").astype(str).to_numpy()
    w1 = d1.mean() / month_bootstrap(d1, months, rng) if n else 0.0
    w2 = d2.mean() / month_bootstrap(d2, months, rng) if n and np.any(d2 != 0) else 0.0
    books = {"always trade": pnl, "HMM switch": np.where(skip_h, 0.0, pnl), "same-rate VIX cut": np.where(skip_v, 0.0, pnl)}
    return {"n": len(pnl), "skipped": n, "overlap": int((skip_h & skip_v).sum()), "skip_h": skip_h, "skip_v": skip_v,
            "d1": d1.mean(), "w1": w1, "d2": d2.mean(), "w2": w2, "books": books,
            "skipped_pnl": pnl[skip_h], "vix_skipped_pnl": pnl[skip_v],
            "passes": bool(n and d1.mean() > 0 and w1 > BAR and d2.mean() > 0 and w2 > BAR)}


def registered_row():
    text = (ROOT / "research" / "roadmap.md").read_text()
    m = re.search(r"^\| 80 \|.*$", text, flags=re.M)
    return m.group(0) if m else "(row 80 not found in the roadmap)"


# ----------------------------------------------------------------------------- main
def main():
    args = mclib.cli_args()
    t0 = time.time()
    rep = Report("80_hmm_switch", "Row 80 - the HMM calm/wild switch on the short-volatility trades, against a same-rate "
                                  "India VIX cut", save=args.save)
    m32 = load_module("m32_for_80", "32_hmm_regimes.py")
    r76 = load_module("r76_for_80", "76_weekly_otm_selling.py")
    close = r76.load_close()
    close = close[(close.index >= pd.Timestamp("1996-01-01")) & (close.index <= LAST_DAY)]
    r = (np.log(close).diff() * 100).dropna()
    x_all, idx = r.to_numpy(), r.index
    print(f"[hmm] {len(r):,} returns {idx.min().date()} to {idx.max().date()}; fitting K = 2 and 3 each year ...", flush=True)
    with np.errstate(divide="ignore"):                  # row 32 takes log(0) = -inf on purpose when a start probability is 0
        fits, nxt, filt = walk_forward(m32, x_all, idx)
    print(f"[hmm] done ({time.time() - t0:.0f}s)", flush=True)

    # ---------------- step zero: is this row 32's HMM?
    tie_rows, tie_ok = [], True
    for Y, (k, nd) in PUB32_K2.items():
        sel = idx.year == Y
        got = (int((filt[2][sel] > 0.5).sum()), int(sel.sum()))
        same = got == (k, nd)
        tie_ok &= same
        tie_rows.append({"year": Y, "row 32's report": f"{k}/{nd}", "this script": f"{got[0]}/{got[1]}",
                         "same": "yes" if same else "NO"})
    p25 = fits[2][2026]
    final = {"mean calm": p25["mu"][0], "sd calm": p25["sd"][0], "stay calm": p25["A"][0, 0],
             "mean wild": p25["mu"][1], "sd wild": p25["sd"][1], "stay wild": p25["A"][1, 1]}
    par_ok = all(abs(round(final[k], 3) - v) < 0.0015 for k, v in PUB32_FINAL_K2.items())
    tie_ok &= par_ok
    if not tie_ok:
        print(pd.DataFrame(tie_rows).to_string(index=False))
        print(final)
        print("STEP ZERO FAILED: these are not row 32's fits. Stopping before any trade is touched.")
        return 1
    print("[step zero] row 32's yearly wild days and final fit reproduced exactly", flush=True)

    # ---------------- the trades and their signals
    comp = pd.read_csv(mclib.RESULTS / "79_components.csv", parse_dates=["entry", "exit"])
    vix = r76.load_vix()
    vix = vix[vix.index <= LAST_DAY]
    sig_ser = {K: pd.Series(nxt[K], index=idx) for K in (2, 3)}
    res, sigs = {}, {}
    rng = np.random.default_rng(SEED)
    for k in ("B", "A", "C"):
        tr = comp[comp["component"] == k].sort_values("entry").reset_index(drop=True)
        vprev = prev_value(vix.index, vix.to_numpy(float), tr["entry"])
        for K in (2, 3):
            s = prev_value(idx, sig_ser[K].to_numpy(float), tr["entry"])
            if np.isnan(s).any():
                raise SystemExit(f"{np.isnan(s).sum()} {k} trades have no HMM signal")
            res[(k, K)] = grade(tr, s, vprev, rng)
            sigs[(k, K)] = s
        res[(k, "trades")] = tr
        res[(k, "vix")] = vprev
    write(rep, res, fits, tie_rows, final, filt, idx)
    fixed_margin_check(rep, sig_ser[2], idx, close)
    if args.save:
        out = pd.DataFrame({"date": idx, "p_wild_next_k2": nxt[2], "p_wild_next_k3": nxt[3]}).dropna()
        out["india_vix"] = vix.reindex(pd.DatetimeIndex(out["date"])).to_numpy()
        out.round(4).to_csv(mclib.RESULTS / "80_signals.csv", index=False, date_format="%Y-%m-%d")
    rep.save()
    print(f"[done] {time.time() - t0:.0f}s")
    return 0


def book_rows(g, months):
    rows = []
    for name, v in g["books"].items():
        rows.append({"book": name, "trades taken": int((v != 0).sum()) if name != "always trade" else len(v),
                     "Rs a trade, all trades": v.mean(), "Rs a month": v.sum() / months,
                     "worst trade, Rs": v.min(), "worst run, Rs": -worst_run_rs(v)})
    return pd.DataFrame(rows).set_index("book")


def fmt(df, f):
    out = df.copy()
    for col, spec in f.items():
        out[col] = [spec.format(v) if isinstance(v, (int, float, np.floating, np.integer)) and np.isfinite(v) else v
                    for v in out[col]]
    return out


def write(rep, res, fits, tie_rows, final, filt, idx):
    gB, gA = res[("B", 2)], res[("A", 2)]
    passed = gB["passes"] or gA["passes"]
    worse = gB["d1"] < 0 and gA["d1"] < 0
    wr = {name: worst_run_rs(v) for name, v in gB["books"].items()}
    rep.headline = textwrap.fill(
        f"Does an HMM calm/wild switch make the short-volatility trades better after cost, beyond a plain India VIX rule? "
        f"{'YES' if passed else 'NO'}. {'It made them worse: ' if worse else ''}the weeks it skipped on the Monday-to-Friday "
        f"strangle earned Rs {gB['skipped_pnl'].mean() if gB['skipped'] else 0:,.0f} a lot on average, so the switch changed "
        f"the result by Rs {gB['d1']:+,.0f} a week ({gB['w1']:+.2f} luck-wobbles; +2.24 needed), and the closing dip by "
        f"Rs {gA['d1']:+,.0f} a day ({gA['w1']:+.2f}); against a same-rate India VIX rule {gB['w2']:+.2f} and {gA['w2']:+.2f}. "
        f"Its one gain, reported not graded: by skipping the week of 9 March 2020 it cut the strangle's worst run from "
        f"Rs {wr['always trade']:,.0f} to Rs {wr['HMM switch']:,.0f} a lot, as the VIX rule did.", WRAP)
    print("\n" + rep.headline)

    say(rep, "Terms are explained in plain words in GLOSSARY.md. Every rupee figure is after the discount broker's charges and each "
             "trade's own bid-ask spread, per lot of 65 units. The trades are the ones row 79 rebuilt and tied out to their "
             "own reports (results/79_components.csv).")
    say(rep, "What was tested. Row 32's hidden Markov model sorts every day into a calm or a wild state from the returns "
             "alone. Here it is used the way an HMM can actually help an option seller: as a switch. If, at the previous "
             "close, the model put more than a 50% chance on tomorrow being wild, the trade is skipped. To count, the "
             "skipped trades must have lost money, and the switch must also beat a plain rule that skips the same number "
             "of trades on the days India VIX was highest.")

    rep.h("The row, as registered (printed as written)")
    rep.text("```\n" + "\n".join(textwrap.wrap(registered_row(), 120)) + "\n```")

    rep.h("Step zero: this is row 32's own HMM")
    say(rep, "One row is one year. 'row 32's report' is the number of days its K = 2 model called wild (the wild state more "
             "likely than the calm one, on the returns up to that day) out of the year's days; 'this script' is the same "
             "count from the replayed fits.")
    rep.table(pd.DataFrame(tie_rows).set_index("year"))
    say(rep, f"The final fit (returns to 2025): calm state mean {final['mean calm']:.3f}% a day, swing {final['sd calm']:.3f}%, "
             f"stays calm {final['stay calm']:.3f}; wild state mean {final['mean wild']:.3f}%, swing {final['sd wild']:.3f}%, "
             f"stays wild {final['stay wild']:.3f}, the values in row 32's report. What this table says: every yearly fit is "
             f"row 32's, so nothing about the model was chosen after seeing the trades.")

    rep.h("How often it said wild")
    say(rep, "One row is one year. Each cell counts the trades whose previous close had the wild state above 50%, out of "
             "that strategy's trades that year.")
    rows = []
    for y in range(2019, 2027):
        row = {"year": y}
        for k in ("B", "A", "C"):
            tr, g = res[(k, "trades")], res[(k, 2)]
            sel = (tr["entry"].dt.year == y).to_numpy()
            row[NAMES[k]] = f"{int(g['skip_h'][sel].sum())} of {int(sel.sum())}" if sel.any() else "-"
        sel = idx.year == y
        row["all trading days"] = f"{int((filt[2][sel] > 0.5).sum())} of {int(sel.sum())}"
        rows.append(row)
    rep.table(pd.DataFrame(rows).set_index("year"))
    by_year = {y: int((filt[2][idx.year == y] > 0.5).sum()) for y in range(2019, 2027)}
    top = sorted(by_year, key=by_year.get, reverse=True)[:3]
    say(rep, f"What this table says: the switch fires in bursts, most in {top[0]}, then {top[1]} and {top[2]}; in "
             f"{', '.join(str(y) for y in by_year if by_year[y] == 0) or 'no year'} it never fired.")

    # ---------------- the grade
    rep.h("The grade")
    for k in ("B", "A"):
        g, tr = res[(k, 2)], res[(k, "trades")]
        months = (tr["entry"].max() - tr["entry"].min()).days / 30.4375
        rep.h(NAMES[k], level=3)
        say(rep, f"One row is one way of running the trade over its {g['n']} trades. 'trades taken' counts trades not skipped; "
                 f"'Rs a trade, all trades' averages over every trade with a skipped one at zero, so the three rows compare "
                 f"directly; 'worst run' is the largest fall of the running total.")
        rep.table(fmt(book_rows(g, months), {"trades taken": "{:,.0f}", "Rs a trade, all trades": "{:+,.0f}",
                                             "Rs a month": "{:+,.0f}", "worst trade, Rs": "{:,.0f}", "worst run, Rs": "{:,.0f}"}))
        sk, vk = g["skipped_pnl"], g["vix_skipped_pnl"]
        say(rep, f"The switch skipped {of(g['skipped'], g['n'])}; the VIX rule skipped the same number, {g['overlap']} of them "
                 f"the same trades. The trades the switch skipped made Rs {sk.mean() if len(sk) else 0:+,.0f} on average "
                 f"(worst Rs {sk.min() if len(sk) else 0:,.0f}); the trades the VIX rule skipped made "
                 f"Rs {vk.mean() if len(vk) else 0:+,.0f} (worst Rs {vk.min() if len(vk) else 0:,.0f}).")
        say(rep, f"Gate part 1 asked whether the switched trade made more than always trading, by more than 2.24 luck-wobbles. "
                 f"It made Rs {g['d1']:+,.1f} a trade more, {g['w1']:+.2f} luck-wobbles, so part 1 "
                 f"{'passes' if g['d1'] > 0 and g['w1'] > BAR else 'fails'}. Part 2 asked the same against the same-rate VIX "
                 f"rule: Rs {g['d2']:+,.1f} a trade, {g['w2']:+.2f} luck-wobbles, so part 2 "
                 f"{'passes' if g['d2'] > 0 and g['w2'] > BAR else 'fails'}.")
        tr2 = tr.assign(pnl=tr["pnl"].astype(float), hmm=np.where(g["skip_h"], "skipped", "traded"),
                        vixr=np.where(g["skip_v"], "skipped", "traded"))
        w = tr2.nsmallest(10, "pnl")
        say(rep, "Its ten worst trades, and what each rule did with them. One row is one trade; 'result' is what it booked "
                 "when traded.")
        t = pd.DataFrame({"entry": w["entry"].dt.date, "result, Rs": w["pnl"], "India VIX the close before":
                          res[(k, "vix")][w.index], "HMM switch": w["hmm"], "same-rate VIX rule": w["vixr"]}).set_index("entry")
        rep.table(fmt(t, {"result, Rs": "{:,.0f}", "India VIX the close before": "{:.1f}"}))
        say(rep, f"What this table says: of its ten worst trades the switch skipped {int((w['hmm'] == 'skipped').sum())} and "
                 f"the VIX rule {int((w['vixr'] == 'skipped').sum())}; a big loss that starts from a calm market cannot be "
                 f"seen by either.")
        rows = []
        for lab, sel in (("before 2024", tr["entry"] < pd.Timestamp("2024-01-01")),
                         ("2024 on", tr["entry"] >= pd.Timestamp("2024-01-01"))):
            sel = sel.to_numpy()
            pnl = tr["pnl"].to_numpy(float)[sel]
            sh, sv = g["skip_h"][sel], g["skip_v"][sel]
            d1, d2 = np.where(sh, -pnl, 0.0), pnl * (sv.astype(float) - sh.astype(float))
            rows.append({"half": lab, "trades": int(sel.sum()), "skipped by the switch": int(sh.sum()),
                         "switch minus always, Rs a trade": d1.mean(), "t": tstat(d1),
                         "switch minus VIX rule, Rs a trade": d2.mean(), "t ": tstat(d2)})
        say(rep, "The same differences in each half. One row is one half; 't' is the plain luck-wobble of each difference.")
        rep.table(fmt(pd.DataFrame(rows).set_index("half"), {"switch minus always, Rs a trade": "{:+,.1f}", "t": "{:+.2f}",
                                                             "switch minus VIX rule, Rs a trade": "{:+,.1f}", "t ": "{:+.2f}"}))

    rep.h("Beside the grade, not graded")
    say(rep, "One row is one trade and model. The expiry-day straddle (row 48) is shown with the same K = 2 switch, and all "
             "three trades with K = 3, where wild means the wildest of three states. Columns as in the grade.")
    rows = []
    for k, K in (("C", 2), ("B", 3), ("A", 3), ("C", 3)):
        g = res[(k, K)]
        rows.append({"trade and model": f"{NAMES[k]}, K = {K}", "trades": g["n"], "skipped": g["skipped"],
                     "skipped trades' average, Rs": g["skipped_pnl"].mean() if g["skipped"] else np.nan,
                     "switch minus always, Rs a trade": g["d1"], "luck-wobbles": g["w1"],
                     "switch minus VIX rule, Rs a trade": g["d2"], "luck-wobbles ": g["w2"]})
    rep.table(fmt(pd.DataFrame(rows).set_index("trade and model"),
                  {"skipped trades' average, Rs": "{:+,.0f}", "switch minus always, Rs a trade": "{:+,.1f}",
                   "luck-wobbles": "{:+.2f}", "switch minus VIX rule, Rs a trade": "{:+,.1f}", "luck-wobbles ": "{:+.2f}"}))

    rep.h("Verdict")
    for k in ("B", "A"):
        g = res[(k, 2)]
        say(rep, f"{NAMES[k]}: part 1 {g['w1']:+.2f} luck-wobbles, part 2 {g['w2']:+.2f}, against 2.24 for each: "
                 f"{'PASS' if g['passes'] else 'fail'}.")
    say(rep, f"Overall: {'PASS' if passed else 'FAIL'}. Row 80 needed one graded trade to pass both parts.")

    rep.h("What this says, in plain words")
    trB, trA = res[("B", "trades")], res[("A", "trades")]
    w10B = set(trB.nsmallest(10, "pnl").index)
    w10A = set(trA.nsmallest(10, "pnl").index)
    hitB = int(sum(gB["skip_h"][i] for i in w10B))
    hitA = int(sum(gA["skip_h"][i] for i in w10A))
    say(rep, f"1. Wild markets are where these trades earned the most, not where they lost. The weeks the switch skipped "
             f"averaged Rs {gB['skipped_pnl'].mean():+,.0f} a lot against Rs {trB['pnl'].mean():+,.0f} for all weeks, and the "
             f"skipped closing-dip days Rs {gA['skipped_pnl'].mean():+,.0f} against Rs {trA['pnl'].mean():+,.0f}: when the "
             f"market is already wild, options are priced for it and the seller is paid for it. The gate only asked for a "
             f"gain; the result points the other way, at {gB['w1']:+.2f} and {gA['w1']:+.2f} luck-wobbles, which is itself "
             f"worth knowing but was not the registered question.")
    say(rep, f"2. The losses that matter most start from a calm market. Of each trade's ten worst results the switch skipped "
             f"{hitB} (the strangle) and {hitA} (the closing dip); the rest came on days when the previous close looked "
             f"ordinary, which no model that only knows yesterday can see.")
    say(rep, f"3. What the HMM knows, India VIX largely knows too. The two rules skipped the same trades "
             f"{gB['overlap']} times out of {gB['skipped']} on the strangle and {gA['overlap']} out of {gA['skipped']} on the "
             f"closing dip, and their results differ by less than luck ({gB['w2']:+.2f} and {gA['w2']:+.2f}). Row 32 found "
             f"the same for forecasting; this row finds it for switching.")
    say(rep, f"4. The one thing it did, either rule did: skipping the week of 9 March 2020 cut the strangle's worst run from "
             f"Rs {wr_book(gB, 'always trade'):,.0f} to Rs {wr_book(gB, 'HMM switch'):,.0f} a lot while giving up "
             f"{(1 - gB['books']['HMM switch'].sum() / gB['books']['always trade'].sum()) * 100:.0f}% of the profit. That "
             f"rests on one week, so it is a reason to keep a crash plan, not evidence for a regime model.")


def wr_book(g, name):
    return worst_run_rs(g["books"][name])


# ----------------------------------------------------------------------------- ADDED AT REVIEW (2026-10-15), not graded
def fixed_margin_check(rep, sig2, idx, close):
    """Row 79 found margin, not risk, limits the book on the test capital. A switch that shrinks the worst run might let the
    capital carry more lots and win back what it skips. This applies the K = 2 switch to row 79's daily book (row 77
    marked at every daily close) and sizes both books on the test capital exactly as row 79 does. Reported, not graded."""
    book = pd.read_csv(mclib.RESULTS / "79_daily_book.csv", parse_dates=["date"]).set_index("date")
    comp = pd.read_csv(mclib.RESULTS / "79_components.csv", parse_dates=["entry", "exit"])
    prev = sig2.shift(1)                                    # P(wild today | returns to yesterday), on trading days
    p_at = lambda d: float(prev.asof(d)) if d > idx[0] else np.nan
    rate = {"A": 0.13, "B": 0.11, "C": 0.13 + 2 * 0.02}
    months = (sum((b - a).days + 1 for a, b in [(pd.Timestamp("2020-01-01"), pd.Timestamp("2024-10-31")),
                                                 (pd.Timestamp("2025-01-01"), pd.Timestamp("2026-05-19"))]) / 30.4375)
    act = pd.DataFrame({"A": book["A"] != 0, "C": book["C"] != 0, "B": False}, index=book.index)
    sw = book.copy()
    for e, x in zip(comp.loc[comp["component"] == "B", "entry"], comp.loc[comp["component"] == "B", "exit"]):
        days = book.index[(book.index >= e) & (book.index <= x)]
        if len(days) == 0:
            continue
        if p_at(e) > 0.5:
            sw.loc[days, "B"] = 0.0
        else:
            act.loc[days, "B"] = True
    act_all = act.copy()
    for e, x in zip(comp.loc[comp["component"] == "B", "entry"], comp.loc[comp["component"] == "B", "exit"]):
        act_all.loc[book.index[(book.index >= e) & (book.index <= x)], "B"] = True
    for k in ("A", "C"):
        skip = [d for d in book.index if book.loc[d, k] != 0 and p_at(d) > 0.5]
        sw.loc[skip, k] = 0.0
        act.loc[skip, k] = False
    S = close.reindex(book.index)
    rows = []
    for rule, df, a in (("always trade", book, act_all), ("HMM switch", sw, act)):
        for comps, label in ((["A", "B", "C"], "the book, equal lots of each"), (["B"], "the strangle alone")):
            s = df[comps].sum(axis=1).to_numpy()
            wr = worst_run_rs(s)
            peak = float((sum(a[k] * rate[k] for k in comps) * S * 65).max())
            risk, allin = int(mclib.CAPITAL * mclib.DD_LIMIT // wr), int(mclib.CAPITAL // peak)
            lots = max(1, min(risk, allin))
            rows.append({"position": label, "rule": rule, "Rs a month, one lot": s.sum() / months,
                         "worst run on daily marks, one lot": wr, "profit a year per rupee of worst run": s.sum() / months * 12 / wr,
                         "lots on the test capital": lots, "Rs a month at those lots": s.sum() / months * lots,
                         "worst run at those lots": wr * lots})
    t = pd.DataFrame(rows).set_index(["position", "rule"])
    rep.h("Added at review, not graded: the switch on the fixed test capital")
    say(rep, "Row 79 found that margin, not risk, limits these trades on the test capital, so a switch that shrinks the worst run might "
             "let the capital carry more lots and win back what it skips. One row is one position and rule on row 79's daily "
             "book (common window, the strangle marked at every daily close), sized exactly as row 79 sizes it: the most lots "
             "whose worst run stays within 20% of capital and whose margin fits on the busiest day.")
    rep.table(fmt(t, {"Rs a month, one lot": "{:+,.0f}", "worst run on daily marks, one lot": "{:,.0f}",
                      "profit a year per rupee of worst run": "{:.2f}", "lots on the test capital": "{:,.0f}",
                      "Rs a month at those lots": "{:+,.0f}", "worst run at those lots": "{:,.0f}"}))
    g = {(p, r): t.loc[(p, r)] for p, r in t.index}
    bk_a, bk_s = g[("the book, equal lots of each", "always trade")], g[("the book, equal lots of each", "HMM switch")]
    st_a, st_s = g[("the strangle alone", "always trade")], g[("the strangle alone", "HMM switch")]
    say(rep, f"What this table says: on the fixed test capital the switch still loses. The book stays at "
             f"{int(bk_s['lots on the test capital'])} lots of each either way (margin binds) and earns Rs "
             f"{bk_s['Rs a month at those lots']:,.0f} a month against Rs {bk_a['Rs a month at those lots']:,.0f}; per rupee of "
             f"worst run it earns {bk_s['profit a year per rupee of worst run']:.2f} a year against "
             f"{bk_a['profit a year per rupee of worst run']:.2f}. The strangle alone can carry "
             f"{int(st_s['lots on the test capital'])} lots with the switch against {int(st_a['lots on the test capital'])} without, and still "
             f"earns Rs {st_s['Rs a month at those lots']:,.0f} a month against Rs {st_a['Rs a month at those lots']:,.0f}. "
             f"Marked daily, the switch cuts the strangle's worst run only from Rs {st_a['worst run on daily marks, one lot']:,.0f} "
             f"to Rs {st_s['worst run on daily marks, one lot']:,.0f} a lot, because the 3 June 2024 week, its second-worst "
             f"daily mark, began from a close the HMM called calm.")


if __name__ == "__main__":
    raise SystemExit(main())
