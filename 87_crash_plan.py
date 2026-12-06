"""
ROW 87 - A CRASH PLAN FOR ROW 77: a stop at twice the premium, and a bought wing. A measurement with a bar.

THE ROW (as registered in research/roadmap.md row 87 on 2026-10-15 at the owner's request; a risk-design measurement on
weeks already read by rows 77, 79, 80 and 40, so it is not new evidence of an edge)
    Row 77 'always trade' 1.5 sigma unchanged, rebuilt through 79_short_vol_book.py's comp_b() (row 79's daily marks).
    STOP: buy both legs back at the first daily close from Tuesday to the day before exit whose running result after cost
          is at or below -2 x the credit collected; otherwise exit as row 77.
    WING: also BUY, at Monday's close, the same contract's put at the traded strike nearest S exp(-2.5 sigma) and call
          nearest S exp(+2.5 sigma) (1 sigma beyond the sold strikes), sold back with the short legs; a week whose wing
          strike did not trade on Monday is reported apart (counted), never dropped silently.
    DATA as row 79 (data/options/nifty_daily_panel.csv.gz; India VIX and index as row 76). All row 77 weeks 2019-02 to
    2026-09, with 2019-2023 and 2024 on shown apart. COST: row 77's cost() on every leg (four legs with the wing).
    BAR: for each plan, profit a week, worst week and worst run on daily marks, and profit per rupee of worst run against
    row 77 unprotected; a plan 'helps' if its profit per rupee of worst run is higher in BOTH halves.

READINGS OF THE ROW, fixed before the first run and printed in the report (READINGS below).

Run:  .venv/bin/python 87_crash_plan.py [--save]     (about a minute: the option panel is read twice)
WRITES ONLY with --save: results/87_crash_plan.md, results/87_weeks.csv (one row a week, the four plans) and
results/87_daily_marks.csv (one row per trading day of each week, each plan's running result). DOWNLOADS NOTHING.
"""
import importlib.util
import re
import textwrap
import time

import numpy as np
import pandas as pd

import costs
import mclib
from mclib import CAPITAL, DD_LIMIT, ROOT, Report, of, worst_run_rs


def load_module(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


r79 = load_module("r79_for_87", "79_short_vol_book.py")
r77 = load_module("r77_for_87", "77_monday_friday_strangle.py")
r76 = r77.r76
LOT, Z, WING_Z, STOP_X = r77.LOT, 1.5, 2.5, 2.0
NAKED_PCT, EXPOSURE_PCT = r76.NAKED_STRANGLE_PCT, r76.EXPOSURE_PCT     # 11% and 2%: rows 77 and 76's margin assumptions
SPLIT = pd.Timestamp("2024-01-01")
HALVES = ["2019-2023", "2024 on"]
PLANS = ["unprotected", "stop", "wing", "stop plus wing"]
COL = {"unprotected": "unprot", "stop": "stop", "wing": "wing", "stop plus wing": "stopwing"}
WRAP = 140
tstat, fmt = r79.tstat, r79.fmt

READINGS = [
    "Which closes the stop watches. 'From Tuesday to the day before exit' is read as every daily close after the entry "
    "close and before the exit close. When Monday is a holiday the entry is Tuesday's close and the stop watches from "
    "Wednesday. A stopped week books the mark at the stop close and stays flat after it.",
    "When a wing 'did not trade'. A wing is the strike that traded on Monday, of the same contract and type, nearest its "
    "2.5 sigma target, strictly further out than the sold strike and within 100 points of the target. The 100 points are "
    "row 77's registered limit; 'strictly further out' is row 76's wing test. If either side has no such strike, the week "
    "is a WING-MISSING week. Those weeks are counted and shown apart. The two wing plans are graded on the weeks where both "
    "wings traded, against the unprotected strangle on those SAME weeks, so a skipped crash week cannot flatter them.",
    "How the wing is valued. Each wing leg is marked like the sold legs (row 79): that day's NSE close if it traded, else "
    "NSE's settlement price, else row 77's formula (Black-Scholes at India VIX x 1.25, at least intrinsic value). Its "
    "charges are row 77's cost() with the buy price first, as row 76 priced its wings.",
    "STOP PLUS WING is not spelled out in the row. It is read as both rules at once: the stop watches the four-leg "
    "position's running result after cost and fires at or below -2 x its own credit collected, which is the premium "
    "received for the two sold legs minus the premium paid for the two wings. All four legs are closed at that close.",
    "The halves. A week belongs to '2024 on' if it starts on or after 1 January 2024, as row 79 split it.",
    "Profit per rupee of worst run is row 80's measure: the half's profit a year (its total divided by its calendar "
    "years) divided by its worst run on daily marks. Higher is better: more profit for each rupee of the deepest fall.",
    "Margin is an assumption, not the exchange's SPAN: naked strangle 11% of the contract value (row 77); with wings, "
    "the smaller of that and the wider of the two wing widths x 65 plus 2% of the contract value (row 76). A stop does "
    "not lower margin.",
]


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def half_of(d):
    return HALVES[1] if d >= SPLIT else HALVES[0]


# ----------------------------------------------------------------------------- build
def apply_stop(path, mon, fri, trigger):
    """path: [(date, running result)]. Returns (stop date, booked result) or None, and the path with the stop applied."""
    out, hit = [], None
    for d, v in path:
        if hit is None and mon < d < fri and v <= trigger:
            hit = (d, v)
        out.append((d, hit[1] if hit is not None else v))
    return hit, out


def build():
    """Row 77's week loop exactly as comp_b() runs it, with the two wing legs priced the same way. Returns one row a week
    and one row per (week, trading day) holding each plan's running result after cost at that day's close."""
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
    band = p.groupby(["date", "expiry", "type"])["strike"].agg(["min", "max"])     # the strikes the file stores, any trade
    src = {(g, w, s): 0 for g in ("sold", "wing") for w in ("mid-week", "exit") for s in ("close", "settle", "formula")}
    src["wing formula marks"] = []                          # (kind, strike, index that day, formula price) for the report

    def mark(d, mon, fri, E, kind, K, px0, group):
        if d == mon:
            return px0                                      # marked at the price it was traded at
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
        src[(group, "exit" if d == fri else "mid-week", s)] += 1
        if group == "wing" and s == "formula":
            src["wing formula marks"].append((kind, float(K), float(close[d]), float(out)))
        return out

    W, M = [], []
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
        sold, wing, wok, wout = [], [], {}, {}
        for kind, sgn in (("PE", -1), ("CE", 1)):
            ch = sell_g.get((mon, E, kind))
            sh = r77.snap(ch, S0 * np.exp(sgn * Z * sig), kind, 1e9) if ch is not None else None
            if sh is None:
                continue
            sold.append((kind, sh.strike, float(sh.px)))
            wt = S0 * np.exp(sgn * WING_Z * sig)
            w = r76.snap(ch, wt, sh.strike, kind)
            wok[kind] = w is not None
            lo, hi = band.loc[(mon, E, kind)]
            wout[kind] = bool(wt < lo or wt > hi)             # the wing's target lies outside the strikes the file stores
            if w is not None:
                wing.append((kind, w.strike, float(w.px)))
        if len(sold) < 2:                                   # row 77's strangle needs both legs
            continue
        wing_ok = len(wing) == 2
        credit = sum(x[2] for x in sold) * LOT
        paid = sum(x[2] for x in wing) * LOT if wing_ok else np.nan
        path, outs = [], {}
        for d in days:
            s_run = 0.0
            for kind, K, px0 in sold:
                out = mark(d, mon, fri, E, kind, K, px0, "sold")
                s_run += (px0 - out) * LOT - r77.cost(px0, out)
                outs[("sold", kind, d)] = out
            w_run = np.nan
            if wing_ok:
                w_run = 0.0
                for kind, K, px0 in wing:
                    out = mark(d, mon, fri, E, kind, K, px0, "wing")
                    w_run += (out - px0) * LOT - r77.cost(px0, out)          # bought: gains when its price rises
                    outs[("wing", kind, d)] = out
            path.append((d, s_run, w_run))
        un = [(d, s) for d, s, _ in path]
        hit_s, st = apply_stop(un, mon, fri, -STOP_X * credit)
        if wing_ok:
            wg = [(d, s + w) for d, s, w in path]
            hit_sw, sw = apply_stop(wg, mon, fri, -STOP_X * (credit - paid))
        else:
            wg = sw = [(d, np.nan) for d in days]
            hit_sw = None
        for i, d in enumerate(days):
            M.append({"date": d, "week_start": mon, "unprot": un[i][1], "stop": st[i][1], "wing": wg[i][1],
                      "stopwing": sw[i][1]})
        mids = [i for i, d in enumerate(days) if mon < d < fri]
        worst = lambda pp: min(pp[i][1] for i in mids) if mids else np.nan
        naked = NAKED_PCT * S0 * LOT
        rec = {"week_start": mon, "exit": fri, "expiry": E, "half": half_of(mon), "S0": S0, "vix0": vix[mon],
               "sigma": sig, "put_strike": sold[0][1], "call_strike": sold[1][1], "put_px": sold[0][2],
               "call_px": sold[1][2], "credit": credit, "wing_ok": wing_ok, "wing_put_ok": wok.get("PE", False),
               "wing_call_ok": wok.get("CE", False), "wing_put_target_outside_file": wout.get("PE"),
               "wing_call_target_outside_file": wout.get("CE"),
               "wing_put_strike": wing[0][1] if wing_ok else np.nan, "wing_call_strike": wing[1][1] if wing_ok else np.nan,
               "wing_put_px": wing[0][2] if wing_ok else np.nan, "wing_call_px": wing[1][2] if wing_ok else np.nan,
               "wing_paid": paid,
               "unprot": un[-1][1], "stop": st[-1][1], "wing": wg[-1][1], "stopwing": sw[-1][1],
               "stop_date": hit_s[0] if hit_s else pd.NaT, "stopwing_date": hit_sw[0] if hit_sw else pd.NaT,
               "unprot_worst_mid": worst(un), "wing_worst_mid": worst(wg) if wing_ok else np.nan,
               "margin_naked": naked,
               "margin_hedged": (min(naked, max(sold[0][1] - wing[0][1], wing[1][1] - sold[1][1]) * LOT
                                     + EXPOSURE_PCT * S0 * LOT) if wing_ok else np.nan)}
        if wing_ok:
            # the charge if the 0.15% STT were put on the wing's closing sale instead (costs.py's note on bought options)
            alt = 0.0
            for kind, K, px0 in wing:
                o = outs[("wing", kind, fri)]
                alt += (costs.option_round_trip(o * LOT, px0 * LOT, 1) - costs.option_round_trip(px0 * LOT, o * LOT, 1))
            rec["wing_stt_alt_diff"] = alt
        W.append(rec)
    wk, mk = pd.DataFrame(W), pd.DataFrame(M)
    for c in COL.values():
        mk[c + "_chg"] = mk.groupby("week_start")[c].diff().fillna(mk[c])
    mk["half"] = [half_of(d) for d in mk["week_start"]]
    return wk, mk, src


# ----------------------------------------------------------------------------- checks
def checks(wk, mk, b79, mk79):
    """Ties the extended loop to comp_b(): every daily mark of the sold legs, and the stop computed from comp_b's own marks."""
    rows = []
    m = mk.merge(mk79[["date", "week_start", "run"]], on=["date", "week_start"], how="outer", indicator=True)
    both = m[m["_merge"] == "both"]
    gap = float((both["unprot"] - both["run"]).abs().max())
    ok1 = len(both) == len(mk) == len(mk79) and gap < 0.005
    rows.append({"check": "every daily mark of the two sold legs equals row 79's comp_b() mark",
                 "result": f"{len(both):,} of {len(mk79):,} day-marks matched; largest gap Rs {gap:.4f}", "same": "yes" if ok1 else "NO"})
    # stop alone straight from comp_b's own marks and credit
    cb = mk79.merge(b79[["week_start", "exit", "credit"]], on="week_start")
    booked = {}
    for ws, g in cb.groupby("week_start"):
        fri, mon, trig = g["exit"].iloc[0], ws, -STOP_X * g["credit"].iloc[0]
        hit = g[(g["date"] > mon) & (g["date"] < fri) & (g["run"] <= trig)]
        booked[ws] = hit["run"].iloc[0] if len(hit) else g["run"].iloc[-1]
    s = wk.set_index("week_start")["stop"]
    gap2 = float((s - pd.Series(booked)).abs().max())
    ok2 = gap2 < 0.005 and len(booked) == len(s)
    rows.append({"check": "the stop plan rebuilt straight from comp_b()'s marks and credit",
                 "result": f"{len(booked)} weeks; largest gap Rs {gap2:.4f}", "same": "yes" if ok2 else "NO"})
    wr = worst_run_rs(mk["unprot_chg"].to_numpy())
    ok3 = round(wr) == 44865 and round(wk["unprot"].min()) == -23981 and round(wk["unprot_worst_mid"].min()) == -34064
    rows.append({"check": "row 79's published marks: worst run on daily marks 44,865, worst week -23,981, worst mark -34,064",
                 "result": f"{wr:,.0f}; {wk['unprot'].min():,.0f}; {wk['unprot_worst_mid'].min():,.0f}",
                 "same": "yes" if ok3 else "NO"})
    return rows, ok1 and ok2 and ok3


# ----------------------------------------------------------------------------- summaries
def years_of(wk):
    return {h: (g["exit"].max() - g["week_start"].min()).days / 365.25 for h, g in wk.groupby("half")}


def plan_stats(wk, mk, plan, sel, yrs):
    """One plan on the weeks `sel` (a boolean mask over wk) in one half or the whole record."""
    c = COL[plan]
    w = wk[sel]
    x = w[c].to_numpy(float)
    chg = mk[mk["week_start"].isin(w["week_start"])][c + "_chg"].to_numpy(float)
    wr = worst_run_rs(chg)
    stops = {"stop": w["stop_date"].notna().sum(), "stop plus wing": w["stopwing_date"].notna().sum()}.get(plan, np.nan)
    marg = w["margin_hedged"] if plan in ("wing", "stop plus wing") else w["margin_naked"]
    py = x.sum() / yrs
    return {"plan": plan, "weeks": len(x), "Rs a week": x.mean(), "t": tstat(x), "won": (x > 0).mean() * 100,
            "worst week, Rs": x.min(), "worst run on daily marks, Rs": wr, "profit a year, Rs": py,
            "profit a year per rupee of worst run": py / wr if wr > 0 else np.nan, "stops hit": stops,
            "margin a lot, Rs (assumed)": marg.mean()}


def table(wk, mk, plans, mask):
    yrs = years_of(wk)
    yrs["2019-2026"] = (wk["exit"].max() - wk["week_start"].min()).days / 365.25
    rows = []
    for h in HALVES + ["2019-2026"]:
        hm = mask & ((wk["half"] == h) if h != "2019-2026" else True)
        for pl in plans:
            rows.append({"span": h, **plan_stats(wk, mk, pl, hm, yrs[h])})
    return pd.DataFrame(rows)


TAB_FMT = {"weeks": "{:,.0f}", "Rs a week": "{:+,.0f}", "t": "{:.2f}", "won": "{:.0f}%", "worst week, Rs": "{:,.0f}",
           "worst run on daily marks, Rs": "{:,.0f}", "profit a year, Rs": "{:+,.0f}",
           "profit a year per rupee of worst run": "{:.2f}", "stops hit": "{:,.0f}", "margin a lot, Rs (assumed)": "{:,.0f}"}


def show(t):
    """The plan table as printed: span and plan as plain columns, counts and rupees as text."""
    out = fmt(t, TAB_FMT)
    out["stops hit"] = [v if v != "nan" and not (isinstance(v, float) and np.isnan(v)) else "-" for v in out["stops hit"]]
    return out


def verdicts(t, plans):
    """A plan helps if its profit a year per rupee of worst run beats unprotected (same table, same weeks) in BOTH halves."""
    r = t.set_index(["span", "plan"])["profit a year per rupee of worst run"]
    return {pl: all(r[(h, pl)] > r[(h, "unprotected")] for h in HALVES) for pl in plans if pl != "unprotected"}


def registered_row():
    text = (ROOT / "research" / "roadmap.md").read_text()
    m = re.search(r"^\| 87 \|.*$", text, flags=re.M)
    return m.group(0) if m else "(row 87 not found in the roadmap)"


# ----------------------------------------------------------------------------- main
def main():
    args = mclib.cli_args()
    t0 = time.time()
    rep = Report("87_crash_plan", "Row 87 - a crash plan for row 77: a stop at twice the premium, and a bought wing",
                 save=args.save)
    print("[1] rebuilding row 77 through row 79's comp_b() ...", flush=True)
    b79, mk79, src79 = r79.comp_b()
    tie, okb = r79.tie_b(b79)
    print(pd.DataFrame(tie).set_index("component").to_string())
    if not okb:
        print("TIE-OUT FAILED: comp_b() does not reproduce row 77's published weeks. Stopping before anything new.")
        return 1
    print(f"[2] the same loop with the stop and the wing legs ... ({time.time() - t0:.0f}s)", flush=True)
    wk, mk, src = build()
    chk, okc = checks(wk, mk, b79, mk79)
    print(pd.DataFrame(chk).set_index("check").to_string())
    if not okc:
        print("CHECK FAILED: the extended loop does not reproduce comp_b(). Stopping before anything new.")
        return 1
    print(f"[3] {len(wk)} weeks, {len(mk)} day-marks ({time.time() - t0:.0f}s)", flush=True)
    write(rep, wk, mk, src, tie, chk)
    if args.save:
        out = wk.round(2)
        out["sigma"] = wk["sigma"].round(6)
        out.to_csv(mclib.RESULTS / "87_weeks.csv", index=False, date_format="%Y-%m-%d")
        mk[["date", "week_start", "half"] + list(COL.values())].round(2).to_csv(
            mclib.RESULTS / "87_daily_marks.csv", index=False, date_format="%Y-%m-%d")
        print("[saved results/87_weeks.csv, results/87_daily_marks.csv]")
    rep.save()
    print(f"[done] {time.time() - t0:.0f}s")
    return 0


def write(rep, wk, mk, src, tie, chk):
    close = r76.load_close()
    allw = pd.Series(True, index=wk.index)
    ta = table(wk, mk, ["unprotected", "stop"], allw)
    tb = table(wk, mk, PLANS, wk["wing_ok"])
    helps = {"stop": verdicts(ta, ["unprotected", "stop"])["stop"]}
    vb = verdicts(tb, PLANS)
    helps.update({"wing": vb["wing"], "stop plus wing": vb["stop plus wing"]})
    A, B = ta.set_index(["span", "plan"]), tb.set_index(["span", "plan"])
    PR, WR = "profit a year per rupee of worst run", "worst run on daily marks, Rs"
    n, nw = len(wk), int(wk["wing_ok"].sum())
    nm = n - nw
    h1, h2 = HALVES
    miss = wk[~wk["wing_ok"]]
    good = wk[wk["wing_ok"]]
    sides = int((~miss["wing_put_ok"]).sum() + (~miss["wing_call_ok"]).sum())
    outside = int(miss.loc[~miss["wing_put_ok"], "wing_put_target_outside_file"].sum()
                  + miss.loc[~miss["wing_call_ok"], "wing_call_target_outside_file"].sum())
    worst10 = wk.nsmallest(10, "unprot")
    worstm10 = wk.nsmallest(10, "unprot_worst_mid")
    wshare = {h: (g["wing_paid"] / g["credit"]).mean() * 100 for h, g in good.groupby("half")}
    stopped = wk[wk["stop_date"].notna()]
    saved = int((stopped["stop"] > stopped["unprot"]).sum())
    at_low = int(((stopped["stop"] - stopped["unprot_worst_mid"]).abs() < 0.01).sum())
    wmax = float(good["wing_stt_alt_diff"].abs().max())

    # ---------------- first line
    if any(helps.values()):
        yes = [k for k, v in helps.items() if v]
        ans = (f"YES, for {' and '.join(yes)}: profit a year per rupee of worst run on daily marks is higher than the "
               f"unprotected strangle's in both halves.")
    else:
        ans = (f"NO. Measured as profit a year per rupee of worst run on daily marks, the stop at twice the premium scored "
               f"lower than the unprotected strangle in both halves ({A.loc[(h1, 'stop'), PR]:.2f} against "
               f"{A.loc[(h1, 'unprotected'), PR]:.2f} in {h1}, {A.loc[(h2, 'stop'), PR]:.2f} against "
               f"{A.loc[(h2, 'unprotected'), PR]:.2f} from 2024), and so did "
               f"the bought wing on the {nw} weeks it could be priced ({B.loc[(h1, 'wing'), PR]:.2f} against "
               f"{B.loc[(h1, 'unprotected'), PR]:.2f} for the unprotected strangle on the same weeks; "
               f"{B.loc[(h2, 'wing'), PR]:.2f} against {B.loc[(h2, 'unprotected'), PR]:.2f}), and so did the stop plus wing "
               f"({B.loc[(h1, 'stop plus wing'), PR]:.2f}; {B.loc[(h2, 'stop plus wing'), PR]:.2f}).")
    rep.headline = textwrap.fill(
        f"Does a crash plan make the Monday-to-Friday strangle safer for its cost? {ans} The wing could not be priced in "
        f"{nm} of {n} weeks, mostly the high-VIX ones, so what it does in a crash is not measured here.", WRAP)
    print("\n" + rep.headline)

    say(rep, "Terms are explained in plain words in GLOSSARY.md; new ones are explained where they first appear. Every rupee "
             "figure is after the discount broker's charges and row 77's half-spread of Rs 0.05 a unit on every order, through row "
             "77's own cost function, per lot of 65 units. This row is a measurement with a bar. It is not new evidence "
             "that the strangle has an edge: every week in it was already read by rows 77, 79, 80 and 40.")
    say(rep, "What was tested. Row 77 sells a NIFTY strangle at the close of each week's first trading day: a put about "
             "1.5 'moves' below the index and a call 1.5 moves above it, on next week's contract. It buys both back at the "
             "close of the week's last trading day. A 'move' (sigma) is what India VIX says NIFTY may travel by expiry. The "
             "trade made money in most weeks, but it lost Rs 23,981 a lot in the week of 9 March 2020, and row 79 found it "
             "stood Rs 34,064 down at one mid-week close. Two crash plans were tested on the same weeks. THE STOP: buy both "
             "legs back at the first mid-week close where the position shows a loss of twice the premium collected, or "
             "more. THE WING: also buy a cheaper put and call 1 move further out (2.5 moves from the index), so a crash "
             "past them costs no more; they are sold back with the sold legs. A plan 'helps' only if it earns more profit a "
             "year per rupee of its worst run, measured at every daily close, than the unprotected strangle, in both "
             "2019-2023 and 2024 on.")
    say(rep, f"What happened. The stop fired in {len(stopped)} of {n} weeks and booked more than holding on in {saved} of "
             f"them. It earned Rs {A.loc[('2019-2026', 'stop'), 'Rs a week']:+,.0f} a week against "
             f"Rs {A.loc[('2019-2026', 'unprotected'), 'Rs a week']:+,.0f} unprotected, and its worst run on daily marks was "
             f"{'larger' if all(A.loc[(h, 'stop'), WR] > A.loc[(h, 'unprotected'), WR] for h in HALVES) else 'not smaller in both halves'} "
             f"({A.loc[(h1, 'stop'), WR]:,.0f} against {A.loc[(h1, 'unprotected'), WR]:,.0f} in {h1}, "
             f"{A.loc[(h2, 'stop'), WR]:,.0f} against {A.loc[(h2, 'unprotected'), WR]:,.0f} from 2024). Both wings traded "
             f"on Monday in {nw} weeks. On those weeks the wing cost about {wshare[h1]:.0f}% of the premium in {h1} and "
             f"{wshare[h2]:.0f}% from 2024. It cut the profit from Rs {B.loc[('2019-2026', 'unprotected'), 'Rs a week']:+,.0f} "
             f"to Rs {B.loc[('2019-2026', 'wing'), 'Rs a week']:+,.0f} a week, and the worst run on daily marks from "
             f"Rs {B.loc[('2019-2026', 'unprotected'), WR]:,.0f} to Rs {B.loc[('2019-2026', 'wing'), WR]:,.0f}. In the other "
             f"{nm} weeks no wing could be priced: those are mostly the high-VIX weeks, including "
             f"{'the worst week on record' if not worst10['wing_ok'].iloc[0] else 'several of the worst weeks'}, so the "
             f"wing's protection in a crash is not measured here.")

    rep.h("The bar, plan by plan")
    say(rep, "One row is one crash plan. Each pair of columns gives that plan's profit a year per rupee of worst run on daily "
             "marks, and the unprotected strangle's on the same weeks, in one half; 'helps' is yes only if the plan is "
             "higher in both halves.")
    vt = []
    for pl, T, wks in (("stop", A, f"all {n}"), ("wing", B, f"{nw} with both wings"), ("stop plus wing", B, f"{nw} with both wings")):
        vt.append({"plan": pl, "weeks": wks, f"{h1}, plan": T.loc[(h1, pl), PR], f"{h1}, unprotected": T.loc[(h1, 'unprotected'), PR],
                   f"{h2}, plan": T.loc[(h2, pl), PR], f"{h2}, unprotected": T.loc[(h2, 'unprotected'), PR],
                   "helps": "yes" if helps[pl] else "no"})
    rep.table(pd.DataFrame(vt).set_index("plan"), floatfmt=".2f")
    say(rep, f"What this table says: {'no plan clears the bar' if not any(helps.values()) else 'the plans marked yes clear the bar'}"
             f"{'; each is lower than the unprotected strangle in both halves' if all(all(T.loc[(h, pl), PR] < T.loc[(h, 'unprotected'), PR] for h in HALVES) for pl, T in (('stop', A), ('wing', B), ('stop plus wing', B))) else ''}.")

    rep.h("The row, as registered (printed as written)")
    rep.text("```\n" + "\n".join(textwrap.wrap(registered_row(), 120, break_on_hyphens=False, break_long_words=False))
             + "\n```")

    rep.h("How the row was read, fixed before the first run")
    say(rep, f"The row leaves {len(READINGS)} points open. Each was settled in the script before any result was computed:")
    for i, t in enumerate(READINGS, 1):
        say(rep, f"{i}. {t}")
    moved = wk[(wk["expiry"] >= SPLIT) & (wk["half"] == h1)]
    say(rep, f"Nothing was amended at review. Row 77's own TRAIN/TEST split went by expiry date; the split here goes by the "
             f"week's start, which moves {len(moved)} week{'s' if len(moved) != 1 else ''} "
             f"({', '.join(f'{a.date()}, expiring {b.date()}' for a, b in zip(moved['week_start'], moved['expiry']))}) "
             f"from row 77's TEST into {h1}.")

    # ---------------- step zero
    rep.h("Step zero: row 77 rebuilt to the paisa")
    tz = [{"check": "row 77 'always trade' 1.5 sigma through comp_b(); published " + t["published"],
           "result": t["rebuilt"], "same": t["same"]} for t in tie] + chk
    say(rep, "One row is one check. 'result' is what this script got; 'same' must be yes before anything new is computed.")
    rep.table(pd.DataFrame(tz).set_index("check"))
    say(rep, "What this table says: row 77 is rebuilt exactly as published, and the loop that adds the wing values the two "
             "sold legs exactly as row 79 did on every day, so every difference below comes from the crash plan alone.")

    # ---------------- the stop, all weeks
    rep.h(f"The stop, on all {n} weeks")
    say(rep, f"One row is one plan in one span, on all {n} weeks. 'Rs a week' is the average result per lot after cost. 't' "
             "is the luck-wobble (t-stat): the average divided by how much luck alone moves it; above 2 is rarely luck. "
             "'won' is the share of weeks that made money. 'worst week' is the worst single week as booked. 'worst run on "
             "daily marks' is the largest fall of the running total, measured at every daily close (row 79's measure). "
             "'profit a year per rupee of worst run' is the bar: higher is better. 'stops hit' counts weeks the stop fired. "
             "'margin a lot' is the assumed average margin.")
    rep.table(show(ta), floatfmt=".2f", index=False)
    say(rep, f"What this table says: the stop does not help. Per rupee of worst run it earned "
             f"{A.loc[(h1, 'stop'), PR]:.2f} a year against {A.loc[(h1, 'unprotected'), PR]:.2f} in {h1} and "
             f"{A.loc[(h2, 'stop'), PR]:.2f} against {A.loc[(h2, 'unprotected'), PR]:.2f} from 2024. It gave up profit "
             f"and its worst week, Rs {A.loc[('2019-2026', 'stop'), 'worst week, Rs']:,.0f}, is worse than the unprotected "
             f"Rs {A.loc[('2019-2026', 'unprotected'), 'worst week, Rs']:,.0f}.")

    say(rep, "The weeks the stop fired. One row is one week. 'stop close' is the close where the loss first reached twice "
             "the premium; 'NIFTY by then' is the index move from the entry close; 'booked at the stop' is what buying back "
             "there booked; 'held to the last close' is what row 77 booked; 'the stop's effect' is the difference.")
    sw = pd.DataFrame({"week of": stopped["week_start"].dt.date, "stop close": stopped["stop_date"].dt.date,
                       "premium collected, Rs": stopped["credit"],
                       "NIFTY by then, %": (close.reindex(stopped["stop_date"]).to_numpy() / stopped["S0"].to_numpy() - 1) * 100,
                       "booked at the stop, Rs": stopped["stop"], "held to the last close, Rs": stopped["unprot"],
                       "the stop's effect, Rs": stopped["stop"] - stopped["unprot"]}).set_index("week of")
    rep.table(fmt(sw, {"premium collected, Rs": "{:,.0f}", "NIFTY by then, %": "{:+.1f}", "booked at the stop, Rs": "{:+,.0f}",
                       "held to the last close, Rs": "{:+,.0f}", "the stop's effect, Rs": "{:+,.0f}"}), floatfmt="+.1f")
    big = stopped.nsmallest(2, "stop")
    say(rep, f"What this table says: the stop is rare, {len(stopped)} weeks in {n}, and it booked more than holding on in "
             f"{saved} of them. {'Each time' if at_low == len(stopped) else f'In {at_low} of the {len(stopped)}'} it bought "
             f"back at the week's worst close. The two largest: "
             f"the week of {big['week_start'].iloc[0].date()} at Rs {big['stop'].iloc[0]:+,.0f} against "
             f"Rs {big['unprot'].iloc[0]:+,.0f} by the last close, and the week of {big['week_start'].iloc[1].date()} at "
             f"Rs {big['stop'].iloc[1]:+,.0f} against Rs {big['unprot'].iloc[1]:+,.0f}. A stop on daily closes buys back "
             f"after the fall, when the options are dearest, and gives up any bounce that follows.")

    # ---------------- the wing, on wing weeks
    rep.h(f"The wing, on the {nw} weeks where both wings traded")
    say(rep, f"One row is one plan in one span, on the {nw} weeks where both wing strikes traded on Monday. The unprotected "
             "and stop rows are recomputed on these same weeks, so the four plans are compared on identical weeks. Columns "
             "as above; 'margin a lot' uses the hedged assumption for the two wing plans. 'profit a year' still divides by "
             "the half's full calendar years, so a week with no wing counts as zero for every plan here; that is why the "
             "unprotected strangle scores lower here than on all weeks.")
    rep.table(show(tb), floatfmt=".2f", index=False)
    say(rep, f"What this table says: on the weeks it could be priced the wing {'helps' if helps['wing'] else 'does not help'}. "
             f"It cost about {wshare[h1]:.0f}% of the premium collected in {h1} and {wshare[h2]:.0f}% from 2024. Profit "
             f"fell from Rs {B.loc[(h1, 'unprotected'), 'Rs a week']:+,.0f} to Rs {B.loc[(h1, 'wing'), 'Rs a week']:+,.0f} a "
             f"week in {h1} and from Rs {B.loc[(h2, 'unprotected'), 'Rs a week']:+,.0f} to "
             f"Rs {B.loc[(h2, 'wing'), 'Rs a week']:+,.0f} from 2024; the worst run on daily marks fell from "
             f"Rs {B.loc[(h1, 'unprotected'), WR]:,.0f} to Rs {B.loc[(h1, 'wing'), WR]:,.0f} and from "
             f"Rs {B.loc[(h2, 'unprotected'), WR]:,.0f} to Rs {B.loc[(h2, 'wing'), WR]:,.0f}. Per rupee of worst run: "
             f"{B.loc[(h1, 'wing'), PR]:.2f} against {B.loc[(h1, 'unprotected'), PR]:.2f} in {h1}, "
             f"{B.loc[(h2, 'wing'), PR]:.2f} against {B.loc[(h2, 'unprotected'), PR]:.2f} from 2024. The stop plus wing "
             f"scores {B.loc[(h1, 'stop plus wing'), PR]:.2f} and {B.loc[(h2, 'stop plus wing'), PR]:.2f}; its stop, set "
             f"at twice the smaller net premium, fired in {int(B.loc[('2019-2026', 'stop plus wing'), 'stops hit'])} weeks. "
             f"Against row 77's figures on all {n} weeks ({A.loc[(h1, 'unprotected'), PR]:.2f} and "
             f"{A.loc[(h2, 'unprotected'), PR]:.2f}) both wing plans are "
             f"{'also lower in both halves' if all(B.loc[(h, pl), PR] < A.loc[(h, 'unprotected'), PR] for h in HALVES for pl in ('wing', 'stop plus wing')) else 'not lower in both halves'}, "
             f"so the verdict does not hang on which weeks they are compared on.")

    # ---------------- weeks with no wing
    rep.h(f"The {nm} weeks with no wing, shown apart")
    say(rep, "One row is one calendar year. 'weeks with no wing' counts weeks where at least one wing strike had no traded "
             "price on Monday within 100 points of its target; 'India VIX' is the average at the entry close in those "
             "weeks, with the other weeks' average beside it; then what the unprotected strangle and the stop booked in "
             "those weeks.")
    yrs = sorted(wk["week_start"].dt.year.unique())
    cy = []
    for y in yrs:
        g = miss[miss["week_start"].dt.year == y]
        o = good[good["week_start"].dt.year == y]
        cy.append({"year": y, "weeks with no wing": f"{len(g)} of {len(g) + len(o)}",
                   "India VIX, those weeks": g["vix0"].mean() if len(g) else np.nan,
                   "India VIX, other weeks": o["vix0"].mean() if len(o) else np.nan,
                   "unprotected, total Rs": g["unprot"].sum() if len(g) else np.nan,
                   "unprotected, worst week Rs": g["unprot"].min() if len(g) else np.nan,
                   "worst mid-week mark, Rs": g["unprot_worst_mid"].min() if len(g) else np.nan,
                   "stop, total Rs": g["stop"].sum() if len(g) else np.nan})
    cy = pd.DataFrame(cy).set_index("year")
    rep.table(fmt(cy, {"India VIX, those weeks": "{:.1f}", "India VIX, other weeks": "{:.1f}", "unprotected, total Rs": "{:+,.0f}",
                       "unprotected, worst week Rs": "{:+,.0f}", "worst mid-week mark, Rs": "{:+,.0f}",
                       "stop, total Rs": "{:+,.0f}"}).fillna("-"), floatfmt=".1f")
    say(rep, f"What this table says: the weeks with no wing are the nervous weeks (India VIX {miss['vix0'].mean():.1f} on "
             f"average against {good['vix0'].mean():.1f}). They hold {int((~worst10['wing_ok']).sum())} of the unprotected "
             f"strangle's ten worst weeks{' including the worst (' + str(worst10['week_start'].iloc[0].date()) + ')' if not worst10['wing_ok'].iloc[0] else ''}, and "
             f"{int((~worstm10['wing_ok']).sum())} of its ten worst mid-week marks. The strangle earned "
             f"Rs {miss['unprot'].mean():+,.0f} a week in them against Rs {good['unprot'].mean():+,.0f} in the others. Why "
             f"no wing: in {outside} of the {sides} missing wing sides the target strike lay outside the band of strikes "
             f"the project's NSE file stores (it keeps only strikes near the index), so whether it traded cannot be read "
             f"from this file; in the other {sides - outside} the strike was stored and nothing within 100 points traded. "
             f"So the wing's effect in exactly the weeks it was bought for is not measured here.")

    # ---------------- by year
    rep.h("By year")
    say(rep, "One row is one calendar year (by the week's start; 2019 starts in February and 2026 ends in September). Each "
             "column is the sum of that plan's weekly results, rupees per lot. The first two columns cover all weeks; the "
             "next three only the weeks where both wings traded.")
    yy = wk.assign(year=wk["week_start"].dt.year)
    by = pd.DataFrame({"unprotected": yy.groupby("year")["unprot"].sum(), "stop": yy.groupby("year")["stop"].sum(),
                       "unprotected, wing weeks": yy[yy["wing_ok"]].groupby("year")["unprot"].sum(),
                       "wing": yy[yy["wing_ok"]].groupby("year")["wing"].sum(),
                       "stop plus wing": yy[yy["wing_ok"]].groupby("year")["stopwing"].sum()})
    rep.table(by, floatfmt="+,.0f")
    ny = len(by)
    say(rep, f"What this table says: the stop earned less than the unprotected strangle in "
             f"{int((by['stop'] < by['unprotected'] - 0.5).sum())} of {ny} years and the same in "
             f"{int(((by['stop'] - by['unprotected']).abs() <= 0.5).sum())}; the wing earned less than the unprotected "
             f"strangle on the same weeks in {int((by['wing'] < by['unprotected, wing weeks']).sum())} of {ny} years.")

    # ---------------- margin and the test capital
    rep.h("Margin, and what it means on the test capital")
    last, lastw = wk.iloc[-1], good.iloc[-1]
    say(rep, f"Margin is an assumption, not the exchange's SPAN figure. Naked, 11% of the contract value: about "
             f"Rs {last['margin_naked']:,.0f} a lot at the last week's index (NIFTY {last['S0']:,.0f}, week of "
             f"{last['week_start'].date()}). With the wings, the wider wing width x 65 plus 2% of the contract value: about "
             f"Rs {lastw['margin_hedged']:,.0f} a lot in the last week the wings traded (week of "
             f"{lastw['week_start'].date()}). The stop does not change margin.")
    say(rep, "One row is one plan on one set of weeks. 'worst run' is on daily marks, 2019-2026. 'risk-managed lots' is the "
             "most whole lots whose worst run stays within 20% of the test capital, and never more than the margin above allows; "
             "'set by' says which of the two limits it. 'all-in lots' is the most the margin allows. Both are sized on the "
             "whole record, in-sample. The wing-week rows leave out the weeks with no wing, the riskiest ones, which "
             "flatters every plan in them.")
    sz, szd = [], {}
    for label, sel, plans in ((f"all {n} weeks", allw, ["unprotected", "stop"]),
                              (f"the {nw} wing weeks", wk["wing_ok"], PLANS)):
        for pl in plans:
            c = COL[pl]
            chg = mk[mk["week_start"].isin(wk.loc[sel, "week_start"])][c + "_chg"].to_numpy(float)
            m = lastw["margin_hedged"] if pl in ("wing", "stop plus wing") else last["margin_naked"]
            z = mclib.size_on_capital(wk.loc[sel, c].to_numpy(float), m, record_rs=chg)
            raw = int((CAPITAL * DD_LIMIT) // z["dd_per_lot"]) if z["dd_per_lot"] > 0 else z["all_in_lots"]
            z["set_by"] = "margin" if raw > z["all_in_lots"] else "worst run"
            szd[(label, pl)] = z
            sz.append({"weeks": label, "plan": pl, "worst run, one lot, Rs": z["dd_per_lot"],
                       "risk-managed lots": z["risk_lots"], "set by": z["set_by"],
                       "Rs a week at risk-managed": z["mean_per_trade_1lot"] * z["risk_lots"],
                       "worst run at risk-managed, Rs": z["risk_dd"], "all-in lots": z["all_in_lots"],
                       "Rs a week all-in": z["mean_per_trade_1lot"] * z["all_in_lots"],
                       "worst run all-in, % of capital": z["all_in_dd_pct"]})
    sz = pd.DataFrame(sz)
    rep.table(fmt(sz, {"worst run, one lot, Rs": "{:,.0f}", "Rs a week at risk-managed": "{:+,.0f}",
                       "worst run at risk-managed, Rs": "{:,.0f}", "Rs a week all-in": "{:+,.0f}",
                       "worst run all-in, % of capital": "{:.0f}%"}), index=False)
    ua, sa = szd[(f"all {n} weeks", "unprotected")], szd[(f"all {n} weeks", "stop")]
    uw, ww = szd[(f"the {nw} wing weeks", "unprotected")], szd[(f"the {nw} wing weeks", "wing")]
    rk = lambda z: z["mean_per_trade_1lot"] * z["risk_lots"]
    say(rep, f"What this table says: on all {n} weeks the unprotected strangle carries {ua['risk_lots']} lots at the "
             f"risk-managed size (Rs {rk(ua):+,.0f} a week) and the stop {sa['risk_lots']} (Rs {rk(sa):+,.0f}), because "
             f"the stop's worst run is {'deeper' if sa['dd_per_lot'] > ua['dd_per_lot'] else 'not deeper'}. On the {nw} "
             f"wing weeks the unprotected strangle is held to {uw['risk_lots']} lots by {uw['set_by']}, while the wing's "
             f"lower margin lets it carry {ww['risk_lots']}; at those sizes the wing earns Rs {rk(ww):+,.0f} a week against "
             f"Rs {rk(uw):+,.0f}, with a worst run of Rs {ww['risk_dd']:,.0f} against Rs {uw['risk_dd']:,.0f}.")

    # ---------------- pricing sources
    rep.h("How each daily mark was priced")
    say(rep, "One row is one kind of leg at one kind of close: 'mid-week' is every close between entry and exit, 'exit' the "
             "week's last close. The columns count how the mark was priced: NSE's close where the option traded, NSE's "
             "settlement price where it did not, or row 77's formula where the strike had left the band the file stores.")
    st = pd.DataFrame([{"leg": f"{g}, {w}", "NSE close": src[(g, w, "close")], "settlement": src[(g, w, "settle")],
                        "formula": src[(g, w, "formula")]} for g in ("sold", "wing") for w in ("mid-week", "exit")]).set_index("leg")
    rep.table(st, floatfmt=",.0f")
    fw = pd.DataFrame(src["wing formula marks"], columns=["kind", "K", "S", "px"])
    otm = int(((fw["kind"] == "PE") & (fw["K"] < fw["S"])).sum() + ((fw["kind"] == "CE") & (fw["K"] > fw["S"])).sum())
    say(rep, f"What this table says: the sold legs' mid-week counts are row 79's ({src[('sold', 'mid-week', 'close')]:,} / "
             f"{src[('sold', 'mid-week', 'settle')]:,} / {src[('sold', 'mid-week', 'formula')]:,}). The wings needed the "
             f"formula for {len(fw):,} marks; {'all' if otm == len(fw) else otm} of them were for a strike out of the "
             f"money, which the formula valued at "
             f"Rs {fw['px'].median():.2f} a unit at the median and Rs {fw['px'].max():.2f} at most. Row 29 found that "
             f"Black-Scholes off India VIX is biased, so formula marks are the least reliable ones here. Putting the 0.15% "
             f"STT on the wing's closing sale instead of its purchase would move any week by at most Rs {wmax:,.0f}.")

    # ---------------- conclusions
    rep.h("What this measurement says")
    both_lower = lambda T, pl: all(T.loc[(h, pl), PR] < T.loc[(h, "unprotected"), PR] for h in HALVES)
    say(rep, f"1. The stop at twice the premium {'does' if helps['stop'] else 'does not'} make the strangle safer for its "
             f"cost: per rupee of worst run it is {'lower' if both_lower(A, 'stop') else 'not higher'} in "
             f"{'both halves' if both_lower(A, 'stop') else 'at least one half'}. It fired in {len(stopped)} weeks in {n}, "
             f"{'each time' if at_low == len(stopped) else f'{at_low} times'} at the week's worst close, and holding to the "
             f"week's last close booked more "
             f"{len(stopped) - saved} times out of {len(stopped)}. Watching daily closes, a stop buys back after the fall, "
             f"when the options are dearest.")
    say(rep, f"2. The wing, on the {nw} weeks it could be priced, cost about {wshare[h1]:.0f}% of the premium in {h1} and "
             f"{wshare[h2]:.0f}% from 2024. Over 2019-2026 it cut the profit from "
             f"Rs {B.loc[('2019-2026', 'unprotected'), 'Rs a week']:+,.0f} to Rs {B.loc[('2019-2026', 'wing'), 'Rs a week']:+,.0f} "
             f"a week and the worst run on daily marks from Rs {B.loc[('2019-2026', 'unprotected'), WR]:,.0f} to "
             f"Rs {B.loc[('2019-2026', 'wing'), WR]:,.0f}. By the row's bar it {'helps' if helps['wing'] else 'does not help'}"
             f"{' (lower in both halves)' if both_lower(B, 'wing') else ''}, and the stop plus wing "
             f"{'helps' if helps['stop plus wing'] else 'does not either'}"
             f"{' (lower in both halves)' if both_lower(B, 'stop plus wing') else ''}.")
    say(rep, f"3. The wing's real test is missing. In {nm} of {n} weeks, the nervous ones (India VIX {miss['vix0'].mean():.1f} "
             f"on average) that hold {int((~worst10['wing_ok']).sum())} of the ten worst weeks"
             f"{', the worst among them' if not worst10['wing_ok'].iloc[0] else ''}, no wing could be priced: "
             f"{outside} of the {sides} missing wing strikes lie outside the strikes this file stores. Measuring the wing in "
             f"a crash needs a file with the whole option chain, or a new registered row that prices the missing wings by "
             f"formula and says so.")
    say(rep, f"4. On the test capital the wing's lower margin lets the trader carry more lots on the weeks it could be priced "
             f"({ww['risk_lots']} against {uw['risk_lots']}), but at those sizes it earned "
             f"{'less' if rk(ww) < rk(uw) else 'more'} a week (Rs {rk(ww):+,.0f} against Rs {rk(uw):+,.0f}) for a "
             f"{'deeper' if ww['risk_dd'] > uw['risk_dd'] else 'shallower'} worst run (Rs {ww['risk_dd']:,.0f} against "
             f"Rs {uw['risk_dd']:,.0f}), and those weeks leave out the riskiest ones.")
    say(rep, "5. All of this is on paper, on weeks already read by rows 77, 79, 80 and 40, so it is not new evidence that the "
             "strangle earns money. It is a measurement of what the data says, not advice.")


if __name__ == "__main__":
    raise SystemExit(main())
