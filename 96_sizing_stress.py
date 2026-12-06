"""
ROW 96 - how many lots of T1 survive a week like 2 Nov 2026? Sizing row 77's Monday-to-Friday strangle for weeks worse
than its backtest.

The owner's request (2026-11-14): after the forward ledger's week of 2 Nov lost Rs 50,420.73 a lot, more than twice the
backtest's worst week, "yes, register the sizing test as row 96". A measurement with a decision rule: it changes nothing in
row 77's rule, only the risk-managed size the tracker carries. It is not new evidence that the trade works.

THE RULE (as registered in research/roadmap.md row 96 on 2026-11-14, before any week of 2008-2026 was measured for it;
the two amendments marked below were made the same day, before any figure was computed)
    (A) THE REAL-PRICE RECORD. Row 77's 385 weeks marked at every daily close, followed in date order by the forward
        ledger's settled weeks (data/strangle77_ledger.csv EXIT lines: each week's worst mark, then its profit after cost).
        Measured: worst week and worst losing run on daily marks. AMENDED: results/79_daily_book.csv holds only the three
        components' common window (2020-01-01 to 2026-05-19), so the 385 weeks are marked through 79_short_vol_book.py's
        comp_b(), as rows 87 and 94 did, and tied out first to row 77's weeks to the paisa and to row 79's worst run on daily
        marks 44,865, worst week -23,981 and worst mid-week mark -34,064.
    (B) THE STRESS RECORD. Every calendar week from 2008-03-03 to the week of 2 Nov 2026 on NSE's official NIFTY close and
        India VIX: entry = the close of the week's first trading day, S0; the contract T1 would sell = the first weekly expiry
        after the week's Friday on the calendar of rows 76 and 81 (Thursday to Aug 2025, Tuesday from Sep 2025, stepped back
        over holidays; before Feb 2019 the Thursday calendar as if weeklies had existed); sigma = entry-day India VIX / 100 x
        sqrt(calendar days to that expiry / 365), the sigma T1 places its strikes with; at each later close of the week
        m = ln(close / S0) / sigma, and the week's EXCURSION = the largest |m|, with its sign and weekday. A week without an
        entry-day India VIX, or without a close after entry, is dropped and counted. Measured: the maximum and the 99th
        percentile; by year, the weeks, how many passed 1.5 (a sold strike reached at a close) and 3.0, and the largest;
        2008-2018 against 2019-2026; the ten largest weeks.
    (C) STRESS LOSS PER LOT at the reference market, the week of 9 Nov 2026's position as the ledger sold it: NIFTY moved to
        S0 x exp(m* x sigma) and to S0 x exp(-m* x sigma) on the weekday the excursion happened (S3: Friday), with time left
        to expiry under the Tuesday calendar (Tuesday 7, Wednesday 6, Thursday 5, Friday 4 calendar days; AMENDED: a weekend
        special session counts its own days, Saturday 3, Sunday 2); each leg valued by row 77's bs_price at India VIX x 1.25
        (row 77's fallback, floored at intrinsic value) and both bought back at those values after row 77's cost(); the
        worse direction is the stress loss. Levels m*: S1 = the week of 2 Nov 2026's own excursion; S2 = the largest
        excursion of 2008-2026; S3 = its 99th percentile. Reported beside them, not part of the decision: the same levels at
        India VIX 12, 15, 20 and 25 with the reference NIFTY close, an 8-day expiry, strikes at 1.5 sigma on the 50-point
        grid and entry prices by row 77's bs_price at that India VIX.
    (D) LOTS. For each loss, the most whole lots whose loss stays within 20% of the test capital (Rs 2,00,000); all-in = the most
        lots the margin allows at 11% of notional at the reference NIFTY close (an assumption, not SPAN).
    DECISION RULE: the tracker's risk-managed size for T1 = the most whole lots such that both (i) the worst losing run of
        (A) and (ii) the S2 stress loss of (C) stay within 20% of the test capital, at least 1 and at most all-in; if even 1 lot
        breaks (ii), the tracker shows 1 lot with that warning. At that size: the backtest's profit a month, labelled as such.

Run:  .venv/bin/python 96_sizing_stress.py [--save]
"""
import importlib.util
import math
import textwrap

import numpy as np
import pandas as pd

import mclib
from mclib import CAPITAL, DD_LIMIT, ROOT, Report, worst_run_rs


def load_module(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


r79 = load_module("r79_for_96", "79_short_vol_book.py")
r77 = load_module("r77_for_96", "77_monday_friday_strangle.py")      # bs_price, cost, LOT: read only
r76 = r77.r76
LOT = r77.LOT
LEDGER = ROOT / "data" / "strangle77_ledger.csv"
REF_WEEK = pd.Timestamp("2026-11-09")
STRESS_FROM = pd.Timestamp("2008-03-03")
STRESS_LAST_WEEK = pd.Timestamp("2026-11-02")
SINCE_2024 = pd.Timestamp("2024-01-01")
LIMIT = CAPITAL * DD_LIMIT                       # Rs 2,00,000
MARGIN_PCT = 0.11                                # naked strangle, share of notional (rows 76-79), not SPAN
VIX_GRID = [12.0, 15.0, 20.0, 25.0]
GRID_DAYS = 8
WEEKS_A_MONTH = 52 / 12
PUB79 = {"worst_run": 44865, "worst_week": -23981, "worst_mid": -34064}
WRAP = 140


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def rs(x, sign=True):
    return (f"{x:+,.0f}" if sign else f"{x:,.0f}") if np.isfinite(x) else "n/a"


def lots_for(loss, all_in):
    return all_in if loss <= 0 else int(math.floor(LIMIT / loss))


# ----------------------------------------------------------------------------- (A)
def real_price_record():
    b, mk, src = r79.comp_b()
    tie, ok = r79.tie_b(b)
    mk = mk.sort_values(["date"], kind="stable")
    wr_bt = worst_run_rs(mk["change"].to_numpy())
    checks = [
        {"check": "row 77's 385 weeks rebuilt through comp_b(), every week to the paisa", "published": tie[0]["published"],
         "rebuilt": tie[0]["rebuilt"], "same": tie[0]["same"]},
        {"check": "row 79's worst losing run on daily marks", "published": rs(PUB79["worst_run"], False),
         "rebuilt": rs(wr_bt, False), "same": "yes" if round(wr_bt) == PUB79["worst_run"] else "NO"},
        {"check": "row 77's worst week", "published": rs(PUB79["worst_week"]), "rebuilt": rs(b["pnl"].min()),
         "same": "yes" if round(b["pnl"].min()) == PUB79["worst_week"] else "NO"},
        {"check": "row 79's worst mid-week mark", "published": rs(PUB79["worst_mid"]), "rebuilt": rs(b["worst_mid"].min()),
         "same": "yes" if round(b["worst_mid"].min()) == PUB79["worst_mid"] else "NO"}]
    led = pd.read_csv(LEDGER, dtype=str)
    fw = led[(led["event"] == "EXIT") & (led["short_week"] == "no")].copy()
    fw["profit"] = fw["profit_after_cost_rs"].astype(float)
    fw["worst_mark"] = fw["worst_mark_rs"].astype(float)
    fw = fw.sort_values("week_start")
    cum_bt = float(mk["change"].sum())
    curve = list(np.concatenate([[0.0], np.cumsum(mk["change"].to_numpy())]))
    fwd_curve, c = [0.0], 0.0
    for _, w in fw.iterrows():
        curve += [cum_bt + c + min(w["worst_mark"], 0.0), cum_bt + c + w["profit"]]
        fwd_curve += [c + min(w["worst_mark"], 0.0), c + w["profit"]]
        c += w["profit"]
    curve, fwd_curve = np.array(curve), np.array(fwd_curve)
    wr_all = float((np.maximum.accumulate(curve) - curve).max())
    wr_fwd = float((np.maximum.accumulate(fwd_curve) - fwd_curve).max())
    since = b[b["week_start"] >= SINCE_2024]["pnl"]
    return {"b": b, "mk": mk, "src": src, "checks": checks, "ok": all(x["same"] == "yes" for x in checks), "fw": fw,
            "wr_bt": wr_bt, "wr_fwd": wr_fwd, "wr_all": wr_all, "mean": float(b["pnl"].mean()),
            "mean_24": float(since.mean()), "n_24": len(since)}


# ----------------------------------------------------------------------------- (B)
def stress_record():
    close, vix = r76.load_close(), r76.load_vix()
    td = close.index[close.index >= STRESS_FROM]
    ex = r76.expiries(td)
    rows, dropped = [], {"no India VIX on the entry day": 0, "no close after entry": 0}
    for per, days in pd.Series(td, index=td).groupby(td.to_period("W-SUN")):
        wk = per.start_time.normalize()
        if wk > STRESS_LAST_WEEK:
            break
        first = days.iloc[0]
        if len(days) < 2:
            dropped["no close after entry"] += 1
            continue
        if first not in vix.index or not np.isfinite(vix[first]):
            dropped["no India VIX on the entry day"] += 1
            continue
        fri = wk + pd.Timedelta(days=4)
        later = ex[ex > fri]
        if len(later) == 0:
            dropped["no close after entry"] += 1
            continue
        E = later[0]
        S0 = float(close[first])
        sig = float(vix[first]) / 100 * np.sqrt((E - first).days / 365)
        after = days.iloc[1:]
        m = np.log(close[after].to_numpy() / S0) / sig
        k = int(np.argmax(np.abs(m)))
        day = after.iloc[k]
        rows.append({"week_start": wk, "entry": first, "expiry": E, "days_to_expiry": (E - first).days,
                     "vix0": float(vix[first]), "sigma": sig, "S0": S0, "excursion": float(abs(m[k])),
                     "direction": "up" if m[k] > 0 else "down", "day": day, "weekday": day.weekday(),
                     "move_pct": (float(close[day]) / S0 - 1) * 100, "exit_m": float(m[-1])})
    return pd.DataFrame(rows), dropped


# ----------------------------------------------------------------------------- (C)
def stress_loss(pos, m_star, weekday):
    """The position's loss after cost if NIFTY sits m_star sigmas away on that weekday, both directions; the worse wins."""
    day = REF_WEEK + pd.Timedelta(days=int(weekday))
    T = (pos["expiry"] - day).days / 365
    vol = pos["vix0"] / 100 * 1.25
    out = []
    for sgn, lab in ((1, "up"), (-1, "down")):
        S = pos["S0"] * np.exp(sgn * m_star * pos["sigma"])
        vp = r77.bs_price(S, pos["kp"], T, vol, "PE")
        vc = r77.bs_price(S, pos["kc"], T, vol, "CE")
        pnl = ((pos["pp"] - vp) * LOT - r77.cost(pos["pp"], vp)) + ((pos["pc"] - vc) * LOT - r77.cost(pos["pc"], vc))
        out.append({"direction": lab, "NIFTY": S, "put value": vp, "call value": vc, "pnl": pnl,
                    "days left": (pos["expiry"] - day).days})
    return min(out, key=lambda r: r["pnl"]), out


def reference_position():
    led = pd.read_csv(LEDGER, dtype=str)
    e = led[(led["event"] == "ENTRY") & (led["week_start"] == REF_WEEK.strftime("%Y-%m-%d"))]
    if len(e) != 1:
        raise SystemExit(f"the ledger has no single ENTRY line for the week of {REF_WEEK.date()}; nothing is computed")
    e = e.iloc[0]
    return {"S0": float(e["index_close"]), "vix0": float(e["india_vix"]), "sigma": float(e["sigma"]),
            "kp": float(e["put_strike"]), "kc": float(e["call_strike"]), "pp": float(e["put_entry"]),
            "pc": float(e["call_entry"]), "expiry": pd.Timestamp(e["expiry"]), "credit": float(e["credit_rs"])}


def grid_position(S0, vix0):
    sig = vix0 / 100 * np.sqrt(GRID_DAYS / 365)
    kp = round(S0 * np.exp(-1.5 * sig) / 50) * 50
    kc = round(S0 * np.exp(1.5 * sig) / 50) * 50
    T = GRID_DAYS / 365
    pp, pc = r77.bs_price(S0, kp, T, vix0 / 100, "PE"), r77.bs_price(S0, kc, T, vix0 / 100, "CE")
    return {"S0": S0, "vix0": vix0, "sigma": sig, "kp": float(kp), "kc": float(kc), "pp": pp, "pc": pc,
            "expiry": REF_WEEK + pd.Timedelta(days=GRID_DAYS), "credit": (pp + pc) * LOT}


# ----------------------------------------------------------------------------- report
WEEKDAY = {0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday", 4: "Friday", 5: "Saturday", 6: "Sunday"}


def main():
    args = mclib.cli_args()
    rep = Report("96_sizing_stress", "Row 96 - how many lots of T1 survive a week like 2 Nov 2026?", save=args.save)

    print("[1] rebuilding row 77's 385 weeks and their daily marks through row 79's comp_b() ...", flush=True)
    A = real_price_record()
    if not A["ok"]:
        print(pd.DataFrame(A["checks"]).to_string(index=False))
        raise SystemExit("TIE-OUT FAILED: comp_b() does not reproduce row 77 / row 79. Stopping before anything new.")
    print("[2] measuring every week of 2008-2026 ...", flush=True)
    st, dropped = stress_record()
    s1_row = st[st["week_start"] == STRESS_LAST_WEEK]
    if len(s1_row) != 1:
        raise SystemExit("the week of 2 Nov 2026 is not in the stress record; nothing is computed")
    s1_row = s1_row.iloc[0]
    s2_row = st.loc[st["excursion"].idxmax()]
    S1, S2, S3 = float(s1_row["excursion"]), float(s2_row["excursion"]), float(st["excursion"].quantile(0.99))
    levels = [("S1: the week of 2 Nov 2026's own move", S1, int(s1_row["weekday"])),
              ("S2: the largest move of 2008-2026", S2, int(s2_row["weekday"])),
              ("S3: the 1-in-100-weeks move (99th percentile)", S3, 4)]

    print("[3] pricing the stress at the week of 9 Nov's position ...", flush=True)
    pos = reference_position()
    all_in = int(CAPITAL // (MARGIN_PCT * pos["S0"] * LOT))
    stress = []
    for lab, m_star, wd in levels:
        worse, both = stress_loss(pos, m_star, wd)
        stress.append({"level": lab, "m": m_star, "weekday": wd, "worse": worse, "both": both})
    loss_S2 = -stress[1]["worse"]["pnl"]
    lots_A = lots_for(A["wr_all"], all_in)
    lots_S2 = lots_for(loss_S2, all_in)
    size = max(1, min(lots_A, lots_S2, all_in))
    warn = lots_S2 < 1
    per_month = A["mean"] * WEEKS_A_MONTH
    per_month_24 = A["mean_24"] * WEEKS_A_MONTH
    sized_for = max(A["wr_all"], loss_S2)
    which = "the largest move of 2008-2026 at today's market" if loss_S2 >= A["wr_all"] else "the worst losing run on record"

    rep.headline = textwrap.fill(
        f"Is T1 safe at the 4 lots the tracker carried? {'NO' if size < 4 else 'YES'}. The risk-managed size is "
        f"{size} lot{'s' if size != 1 else ''} on the test capital: in the backtest that earned about Rs {per_month * size:,.0f} a month "
        f"(Rs {A['mean']:,.1f} a week a lot), and the worst case it is sized for, {which}, costs Rs {sized_for * size:,.0f} "
        f"({sized_for * size / CAPITAL * 100:.1f}% of capital).{' Even 1 lot breaks the 20% limit in that case.' if warn else ''}",
        WRAP)
    print("\n" + rep.headline)

    # ---------------- plain summary
    say(rep, "Terms are explained in plain words in GLOSSARY.md. New here: an EXCURSION is how far NIFTY's close got from the week's "
             "entry close, counted in the sigmas T1 places its strikes with (India VIX scaled to the days left to expiry). T1 sells "
             "its put and call 1.5 sigmas away, so an excursion past 1.5 means a sold strike was reached at a daily close. Every "
             "rupee figure is per lot of 65 after the discount broker's charges and row 77's half-spread, through row 77's own cost function.")
    say(rep, f"What was measured. The forward ledger's week of 2 Nov 2026 lost Rs {-A['fw']['profit'].min():,.2f} a lot, more than "
             f"twice row 77's worst backtest week. This row asks how many lots fit on the test capital if the plan must survive weeks like "
             f"it. It looks two ways: (A) the worst losing run on everything T1 has been priced on with real prices, the backtest and "
             f"the forward weeks; (B, C) how far NIFTY has run past T1's strikes in any week since India VIX began in March 2008, "
             f"and what the largest such week would cost the position the ledger holds now. It changes nothing in row 77's rule, "
             f"only the size, and it is not new evidence that the trade works.")

    rep.h("The rule, registered before the run")
    rep.text("```\n" + __doc__.split("THE RULE")[1].split("Run:")[0].strip("\n") + "\n```")

    # ---------------- checks
    rep.h("Checks before anything new")
    say(rep, "One row is one published figure that the rebuilt record must reproduce before anything new is computed.")
    rep.table(pd.DataFrame(A["checks"]).set_index("check"))
    say(rep, "What this table says: the rebuilt backtest is the same, week by week, as the one rows 77, 79 and 94 published.")

    # ---------------- (A)
    rep.h("(A) The real-price record: the backtest and the forward weeks")
    fw = A["fw"]
    say(rep, "One row is one stretch of real-price record, per lot of 65. The forward weeks are the ledger's settled weeks; the "
             "ledger keeps only two marks a week, the worst daily close and the exit, so the forward part of the run rests on "
             "those two points.")
    rows = [{"record": f"row 77 backtest, {len(A['b'])} weeks (Feb 2019 to Sep 2026)", "Rs a week": rs(A["mean"]),
             "worst week, Rs": rs(A["b"]["pnl"].min()), "worst losing run on daily marks, Rs": rs(-A["wr_bt"]),
             "most lots within 20%": lots_for(A["wr_bt"], all_in)},
            {"record": f"forward ledger, {len(fw)} weeks (from {fw['week_start'].min()})", "Rs a week": rs(fw["profit"].mean()),
             "worst week, Rs": rs(fw["profit"].min()), "worst losing run on daily marks, Rs": rs(-A["wr_fwd"]),
             "most lots within 20%": lots_for(A["wr_fwd"], all_in)},
            {"record": "both, joined in date order (decision part (i))", "Rs a week": "",
             "worst week, Rs": rs(min(A["b"]["pnl"].min(), fw["profit"].min())),
             "worst losing run on daily marks, Rs": rs(-A["wr_all"]), "most lots within 20%": lots_A}]
    rep.table(pd.DataFrame(rows).set_index("record"))
    say(rep, f"What this table says: the forward week of 2 Nov alone lost more than the backtest's worst losing run, so the most "
             f"lots that keep the worst run on record within 20% of the test capital falls from {lots_for(A['wr_bt'], all_in)} to "
             f"{lots_A}.")
    rep.table(pd.DataFrame([{"week of": w["week_start"], "strikes (put / call)": f"{w['put_strike']} / {w['call_strike']}",
                             "worst mark, Rs": rs(w["worst_mark"]), "profit after cost, Rs": rs(w["profit"]),
                             "written late?": w["backfilled"]} for _, w in fw.iterrows()]).set_index("week of"))
    say(rep, "What this table says: these are the ledger's own lines; the weeks of 19 and 26 Oct were written late, the week of "
             "2 Nov on time by the ledger's rule.")
    say(rep, "Worth noticing: the backtest's last week starts 2026-09-21 and the ledger's first 2026-10-19, so the weeks of 28 Sep, "
             "5 Oct and 12 Oct are in neither record; the joined run crosses that three-week gap.")

    # ---------------- (B)
    rep.h("(B) How far NIFTY has run past T1's strikes, every week since March 2008")
    n_drop = sum(dropped.values())
    say(rep, f"Weeks measured: {len(st):,}, from {st['week_start'].min().date()} to {st['week_start'].max().date()}; dropped "
             f"{n_drop} ({', '.join(f'{k}: {v}' for k, v in dropped.items())}). One row is one stretch of years.")
    per_rows = []
    for lab, q in (("2008-2018 (before weekly options)", st[st["week_start"] < "2019-01-01"]),
                   ("2019-2026 (the backtest's years and the forward weeks)", st[st["week_start"] >= "2019-01-01"]),
                   ("all weeks", st)):
        top = q.loc[q["excursion"].idxmax()]
        per_rows.append({"years": lab, "weeks": len(q),
                         "weeks a sold strike was reached at a close (past 1.5)": f"{(q['excursion'] > 1.5).sum()} "
                                                                                 f"({(q['excursion'] > 1.5).mean() * 100:.1f}%)",
                         "weeks past 3.0": int((q["excursion"] > 3.0).sum()),
                         "1-in-100-weeks move, sigmas": f"{q['excursion'].quantile(0.99):.2f}",
                         "largest move, sigmas": f"{top['excursion']:.2f}",
                         "largest, week of": f"{top['week_start'].date()} ({top['direction']})"})
    rep.table(pd.DataFrame(per_rows).set_index("years"))
    say(rep, f"What this table says: the largest move of 2008-2026 at a daily close is {S2:.2f} sigmas, in the week of "
             f"{s2_row['week_start'].date()} ({s2_row['direction']}, {s2_row['move_pct']:+.2f}% by {WEEKDAY[int(s2_row['weekday'])]}'s "
             f"close); the week of 2 Nov 2026 went {S1:.2f}; a move of {S3:.2f} or more came about once in 100 weeks.")

    say(rep, "One row is one year: its weeks, how many reached a sold strike at a close, how many went past 3 sigmas, and the "
             "largest move.")
    yr = []
    for y, q in st.groupby(st["week_start"].dt.year):
        top = q.loc[q["excursion"].idxmax()]
        yr.append({"year": y, "weeks": len(q), "past 1.5": int((q["excursion"] > 1.5).sum()),
                   "past 3.0": int((q["excursion"] > 3.0).sum()), "largest, sigmas": f"{top['excursion']:.2f}",
                   "largest, week of": f"{top['week_start'].date()} ({top['direction']}, {top['move_pct']:+.2f}%)"})
    rep.table(pd.DataFrame(yr).set_index("year"))
    say(rep, "What this table says: weeks that reach a sold strike come every year; weeks past 3 sigmas are rare, and the years "
             "they fell in are listed above.")

    say(rep, "One row is one of the ten largest weeks: entry close, India VIX that day, the day of the largest move and its size.")
    top10 = st.nlargest(10, "excursion")
    rep.table(pd.DataFrame([{"week of": r["week_start"].date(), "India VIX at entry": f"{r['vix0']:.2f}",
                             "days to expiry": int(r["days_to_expiry"]), "day of the largest move": f"{r['day'].date()} "
                             f"({WEEKDAY[int(r['weekday'])]})", "move from entry": f"{r['move_pct']:+.2f}%",
                             "sigmas": f"{r['excursion']:.2f}"} for _, r in top10.iterrows()]).set_index("week of"))
    say(rep, "What this table says: the largest weeks are the ones T1 is sized against; a big move in percent is not always a big "
             "move in sigmas, because India VIX was already high in some of those weeks.")

    # ---------------- (C)
    rep.h("(C) What those moves would cost the position the ledger holds now")
    say(rep, f"The reference position is the ledger's week of 9 Nov 2026: NIFTY {pos['S0']:,.2f}, India VIX {pos['vix0']:.2f}, sigma "
             f"{pos['sigma'] * 100:.2f}%, the {pos['kp']:,.0f} put sold at {pos['pp']:.2f} and the {pos['kc']:,.0f} call at "
             f"{pos['pc']:.2f}, expiring {pos['expiry'].date()}, credit Rs {pos['credit']:,.2f} a lot. Each level moves NIFTY up and "
             f"down by that many sigmas on the weekday it happened; both legs are valued at India VIX x 1.25 and bought back after "
             f"cost. One row is one level, in the direction that costs more.")
    srows = []
    for s in stress:
        w = s["worse"]
        srows.append({"level": s["level"], "sigmas": f"{s['m']:.2f}", "on": f"{WEEKDAY[s['weekday']]} ({w['days left']} days left)",
                      "NIFTY moved to": f"{w['NIFTY']:,.0f} ({w['direction']})", "put bought back at": f"{w['put value']:,.2f}",
                      "call bought back at": f"{w['call value']:,.2f}", "loss after cost, Rs a lot": rs(-w["pnl"], False),
                      "most lots within 20%": lots_for(-w["pnl"], all_in)})
    rep.table(pd.DataFrame(srows).set_index("level"))
    say(rep, f"What this table says: the week of 2 Nov's own move, at today's higher India VIX and index, would cost "
             f"Rs {-stress[0]['worse']['pnl']:,.0f} a lot, not the Rs {-A['fw']['profit'].min():,.0f} it cost then, because T1's "
             f"strikes and the move both scale with sigma; the largest move of 2008-2026 would cost Rs {loss_S2:,.0f} a lot.")

    say(rep, f"Reported beside it, not part of the decision: the same three levels on a fresh position at other India VIX levels "
             f"(NIFTY {pos['S0']:,.2f}, {GRID_DAYS}-day expiry, strikes 1.5 sigmas away on the 50-point grid, entry prices by "
             f"row 77's formula at that India VIX). One row is one India VIX level.")
    grows = []
    for v in VIX_GRID[:2] + [None] + VIX_GRID[2:]:
        if v is None:
            p, lab = pos, f"{pos['vix0']:.2f} (the real week of 9 Nov)"
        else:
            p, lab = grid_position(pos["S0"], v), f"{v:.0f}"
        losses = [-stress_loss(p, m, wd)[0]["pnl"] for _, m, wd in levels]
        grows.append({"India VIX": lab, "strikes (put / call)": f"{p['kp']:,.0f} / {p['kc']:,.0f}",
                      "credit, Rs a lot": rs(p["credit"], False),
                      "loss at S1, Rs": rs(losses[0], False), "loss at S2, Rs": rs(losses[1], False),
                      "loss at S3, Rs": rs(losses[2], False),
                      "most lots within 20% at S2": lots_for(losses[1], all_in)})
    rep.table(pd.DataFrame(grows).set_index("India VIX"))
    say(rep, "What this table says: the same surprise, counted in sigmas, costs more rupees when India VIX is high, because the "
             "strikes sit further away but the move is larger still; the lot count that survives it falls as India VIX rises.")

    # ---------------- (D)
    rep.h("(D) The size: what the decision rule gives")
    say(rep, f"One row is one part of the registered decision rule on the test capital. All-in is {all_in} lots: the margin at 11% of "
             f"notional, Rs {MARGIN_PCT * pos['S0'] * LOT:,.0f} a lot, assumed, not SPAN.")
    drows = [{"part": "(i) worst losing run of the real-price record", "rupees a lot": rs(-A["wr_all"]),
              "most lots within 20%": lots_A},
             {"part": "(ii) the largest move of 2008-2026 at the week of 9 Nov's position", "rupees a lot": rs(-loss_S2),
              "most lots within 20%": lots_S2},
             {"part": "all-in (margin)", "rupees a lot": "", "most lots within 20%": all_in},
             {"part": "RISK-MANAGED SIZE (the smallest of the three, at least 1)", "rupees a lot": "",
              "most lots within 20%": size}]
    rep.table(pd.DataFrame(drows).set_index("part"))
    say(rep, f"What this table says: T1's risk-managed size on the test capital is {size} lot{'s' if size != 1 else ''}, down from the 4 "
             f"the tracker carried. At that size the backtest made about Rs {per_month * size:,.0f} a month on all its weeks "
             f"(Rs {A['mean']:,.1f} a week a lot) and about Rs {per_month_24 * size:,.0f} a month since 2024 "
             f"(Rs {A['mean_24']:+,.1f} a week a lot over {A['n_24']} weeks); those are backtest figures, not forward ones. The worst "
             f"case it is sized for, {which}, would cost Rs {sized_for * size:,.0f}, {sized_for * size / CAPITAL * 100:.1f}% of "
             f"capital.{' Even 1 lot breaks the 20% limit in that case.' if warn else ''}")

    rep.h("What this does not cover")
    say(rep, "Daily closes only: a move during the day can be worse than any close, and no stop is assumed (rows 94 and 95 found "
             "none that helps in both halves). The stressed legs are priced by Black-Scholes at India VIX x 1.25, not by real quotes; "
             "a deep in-the-money leg is mostly worth its intrinsic value, which this gets right, but a panicky market can quote "
             "wider. The moves are counted in India VIX sigmas, so the same surprise is assumed to cost more rupees when India VIX "
             "is high. The largest move of 2008-2026 is not the largest possible move. Margin is assumed at 11% of notional, not "
             "SPAN, and SEBI's extra expiry-day margin does not apply because T1 never holds expiry day. SENSEX (W4) is not covered.")
    if args.save:
        st.to_csv(mclib.RESULTS / "96_stress_weeks.csv", index=False)
    rep.save()


if __name__ == "__main__":
    main()
