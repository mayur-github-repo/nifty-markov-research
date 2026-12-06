"""
ROW 78 - ten entry/exit day combinations for selling weekly NIFTY options, last three years.

The owner's thesis (2026-10-15): on Friday the market still sees four days to a Tuesday expiry, so a Friday sale held over
the weekend should collect decay the price has not yet given up. He asked for ten combinations of sale day and exit day.

THE RULE (as registered in research/roadmap.md row 78 on 2026-10-15, before any price was read for it)
    Days are calendar weekdays inside the Mon-Sun week: Mon = the week's first trading day, Fri = its last; Tue/Wed/Thu = that
    weekday if it traded, else the week is skipped for that combination.
      C1 sell Wed, hold to expiry          C6 sell Mon, hold to expiry
      C2 sell Wed, buy back Fri            C7 sell Mon, buy back Fri (row 77)
      C3 sell Thu, buy back Fri            C8 sell Wed, buy back next Mon
      C4 sell Fri, hold to expiry          C9 sell Tue, buy back Fri
      C5 sell Fri, buy back next Mon       C10 sell Tue, hold to expiry
    Contract: for a hold, the first listed expiry strictly after the sale day; for a buyback, the first listed expiry strictly
    after the buyback day. Sale and buyback at NSE's close; put at S exp(-z sigma), call at S exp(+z sigma), sigma = India VIX
    / 100 x sqrt(calendar days to that expiry / 365), z in {1.0, 1.5, 2.0}, nearest traded strike, every week traded;
    strangle, put alone, call alone. A buyback whose strike has no row that day is priced by Black-Scholes at India VIX x 1.25
    (row 77's amendment), counted.
    PERIOD: weeks of 2023-10-01 to 2026-09-30, whole and split by expiry calendar (Thursday to 2025-08, Tuesday from 2025-09).
    COST: costs.option_round_trip per leg plus Rs 0.05 a unit half-spread on every sale and buyback; sensitivity at Rs 0.50.
    BAR: a combination works if the 1.5 sigma strangle is positive over the three years with t above 3.25 (Bonferroni, 90
    cells) AND positive in both calendars.

Run:  .venv/bin/python 78_day_combinations.py [--save]
"""
import importlib
import textwrap

import numpy as np
import pandas as pd

import costs
import mclib
from mclib import Report

r76 = importlib.import_module("76_weekly_otm_selling")
r77 = importlib.import_module("77_monday_friday_strangle")
LOT, ZS = 65, [1.0, 1.5, 2.0]
START, END = pd.Timestamp("2023-10-01"), pd.Timestamp("2026-09-30")
TUESDAY_FROM = pd.Timestamp("2025-09-01")
BAR = 3.25
WRAP = 140
# (name, sale day, exit day or None for hold, exit in the next week?)
COMBOS = [("C1 sell Wed, hold to expiry", "Wed", None, False), ("C2 sell Wed, buy back Fri", "Wed", "Fri", False),
          ("C3 sell Thu, buy back Fri", "Thu", "Fri", False), ("C4 sell Fri, hold to expiry", "Fri", None, False),
          ("C5 sell Fri, buy back next Mon", "Fri", "Mon", True), ("C6 sell Mon, hold to expiry", "Mon", None, False),
          ("C7 sell Mon, buy back Fri", "Mon", "Fri", False), ("C8 sell Wed, buy back next Mon", "Wed", "Mon", True),
          ("C9 sell Tue, buy back Fri", "Tue", "Fri", False), ("C10 sell Tue, hold to expiry", "Tue", None, False)]
WD = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4}


def pick(days: pd.Series, name: str):
    if name == "Mon":
        return days.iloc[0]
    if name == "Fri":
        return days.iloc[-1]
    hit = days[days.dt.weekday == WD[name]]
    return hit.iloc[0] if len(hit) else None


def leg_cost(prem_in, prem_out, half_spread, buyback):
    return (costs.option_round_trip(prem_in * LOT, prem_out * LOT, legs=1)
            + half_spread * LOT * (2 if buyback else 1))


def run(p, close, vix, half_spread):
    traded = p[(p.contracts > 0) & (p.close > 0)]
    sell_g = {k: g for k, g in traded.groupby(["date", "expiry", "type"])}
    px_all = p.set_index(["date", "expiry", "type", "strike"]).sort_index()
    exps = pd.DatetimeIndex(sorted(p.expiry.unique()))
    td = close.index[(close.index >= START - pd.Timedelta(days=10)) & (close.index <= p.date.max())]
    wk = [g for _, g in pd.Series(td, index=td).groupby(td.to_period("W-SUN"))]
    rows, n_bs, n_settle = [], 0, 0
    for wi, days in enumerate(wk):
        if days.iloc[0] < START:
            continue
        for name, sday, eday, nextwk in COMBOS:
            s = pick(days, sday)
            if s is None or s not in vix.index:
                continue
            if eday is None:
                x = None
                later = exps[exps > s]
            else:
                if nextwk and wi + 1 >= len(wk):
                    continue
                x = pick(wk[wi + 1] if nextwk else days, eday)
                if x is None or x <= s:
                    continue
                later = exps[exps > x]
            if len(later) == 0:
                continue
            E = later[0]
            if E not in close.index or E > END:
                continue
            S0, sig = close[s], vix[s] / 100 * np.sqrt((E - s).days / 365)
            for z in ZS:
                rec = {"combo": name, "sale": s, "exit": x if x is not None else E, "expiry": E, "z": z,
                       "days_to_expiry": (E - s).days, "weekend_held": ((x if x is not None else E) - s).days >
                       len(close.index[(close.index > s) & (close.index <= (x if x is not None else E))])}
                for kind, sgn, tag in (("PE", -1, "put"), ("CE", 1, "call")):
                    ch = sell_g.get((s, E, kind))
                    if ch is None:
                        continue
                    sh = ch.loc[(ch.strike - S0 * np.exp(sgn * z * sig)).abs().idxmin()]
                    K, prem = sh.strike, sh.close
                    if x is None:
                        ST = close[E]
                        out = max(K - ST, 0.0) if kind == "PE" else max(ST - K, 0.0)
                        c = leg_cost(prem, out, half_spread, False)
                    else:
                        try:
                            q = px_all.loc[(x, E, kind, K)]
                        except KeyError:
                            q = None
                        if q is None:
                            out = r77.bs_price(close[x], K, (E - x).days / 365, vix.get(x, vix[s]) / 100 * 1.25, kind)
                            n_bs += 1
                        elif q.contracts > 0 and q.close > 0:
                            out = q.close
                        else:
                            out, n_settle = q.settle, n_settle + 1
                        c = leg_cost(prem, out, half_spread, True)
                    rec[f"{tag}"] = (prem - out) * LOT - c
                    rec[f"{tag}_credit"] = prem * LOT
                rows.append(rec)
    t = pd.DataFrame(rows)
    t["strangle"] = t.put + t.call
    t["strangle_credit"] = t.put_credit + t.call_credit
    t["calendar"] = np.where(t.expiry < TUESDAY_FROM, "Thursday expiry", "Tuesday expiry")
    return t, n_bs, n_settle


def tstat(v):
    v = v.dropna()
    return v.mean() / (v.std() / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else np.nan


def grid(t, t50):
    rows = []
    for (name, z), g in t.groupby(["combo", "z"], sort=False):
        g50 = t50[(t50.combo == name) & (t50.z == z)]
        for st in ("strangle", "put", "call"):
            v = g[st].dropna()
            th, tu = g[g.calendar == "Thursday expiry"][st].dropna(), g[g.calendar == "Tuesday expiry"][st].dropna()
            rows.append({"combo": name, "z": z, "structure": st, "weeks": len(v),
                         "weekend held, Thu / Tue calendar": "/".join(
                             "yes" if g[g.calendar == c].weekend_held.mean() > 0.5 else "no"
                             for c in ("Thursday expiry", "Tuesday expiry")),
                         "days to expiry at sale, Thu / Tue calendar": f"{g[g.calendar == 'Thursday expiry'].days_to_expiry.median():.0f} / "
                                                                       f"{g[g.calendar == 'Tuesday expiry'].days_to_expiry.median():.0f}",
                         "credit Rs": g[f"{st}_credit"].mean(), "won %": (v > 0).mean() * 100,
                         "Rs/week, 3 years": v.mean(), "t, 3 years": tstat(v),
                         "Rs/week, Thursday expiries": th.mean(), "t Thu": tstat(th),
                         "Rs/week, Tuesday expiries": tu.mean(), "t Tue": tstat(tu), "Tuesday weeks": len(tu),
                         "worst week": v.min(), "Rs/week at Rs 0.50 spread": g50[st].mean()})
    return pd.DataFrame(rows)


def main():
    args = mclib.cli_args()
    rep = Report("78_day_combinations", "Row 78 - ten entry/exit day combinations, last three years", save=args.save)
    close, vix = r76.load_close(), r76.load_vix()
    p = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                    usecols=["date", "expiry", "strike", "type", "close", "settle", "contracts"])
    p = p[p.date >= START - pd.Timedelta(days=10)]
    t, n_bs, n_settle = run(p, close, vix, 0.05)
    t50, _, _ = run(p, close, vix, 0.50)
    rep.text(textwrap.fill(f"Weeks {t.sale.min().date()} to {t.expiry.max().date()}. Buybacks priced by Black-Scholes because the strike "
                           f"had no row that day: {n_bs} legs; at NSE's settlement price because untraded: {n_settle}. Tuesday-expiry weeks "
                           f"per combination: about {t[t.calendar == 'Tuesday expiry'].groupby(['combo', 'z']).size().median():.0f}.", WRAP))
    g = grid(t, t50)
    g["works"] = ""
    for name in g.combo.unique():
        r = g[(g.combo == name) & (g.z == 1.5) & (g.structure == "strangle")].iloc[0]
        ok = r["Rs/week, 3 years"] > 0 and r["t, 3 years"] > BAR and r["Rs/week, Thursday expiries"] > 0 and r["Rs/week, Tuesday expiries"] > 0
        g.loc[(g.combo == name), "works"] = "YES" if ok else "no"
    for st in ("strangle", "put", "call"):
        rep.h(f"{st}, rupees per lot of 65 after cost")
        rep.table(g[g.structure == st].drop(columns="structure").set_index(["combo", "z"]), floatfmt=",.1f")
    if args.save:
        t.to_csv(mclib.RESULTS / "78_trades.csv", index=False)
        g.to_csv(mclib.RESULTS / "78_grid.csv", index=False)
    rep.save()


if __name__ == "__main__":
    main()
