"""
ROW 77 - sell Monday, buy back Friday: the owner's reading of row 76's weekend finding.

THE RULE (as registered in research/roadmap.md row 77 on 2026-10-15, before any price was read for it)
    Every calendar week 2019-02 to 2026-09: at the CLOSE of the week's first trading day sell the nearest weekly expiry that
    falls AFTER the week's last trading day (next week's contract): put at S exp(-z sigma), call at S exp(+z sigma),
    sigma = India VIX / 100 x sqrt(calendar days to that expiry / 365), z in {1.0, 1.5, 2.0}, listed traded strike nearest
    the target (missing if more than 100 points off). BUY BACK both at the CLOSE of the week's last trading day, so no weekend
    is held. Naked put, call and strangle. CONTROL: the same sale held to expiry instead (spans the weekend).
    Buyback price: the close if the contract traded that day, else NSE's settlement price (counted).
    COST: costs.option_round_trip on both legs plus Rs 0.05 a unit half-spread on the sale AND on the buyback; lot of 65.
    SPLIT: TRAIN 2019-02 to 2023-12, TEST 2024-01 on.
    PASS: TEST profit per week after cost above zero with t above 2.39 (Bonferroni, 9 cells) AND TRAIN above zero.

Run:  .venv/bin/python 77_monday_friday_strangle.py [--save]
"""
import importlib
import textwrap

import numpy as np
import pandas as pd

import costs
import mclib
from mclib import Report

r76 = importlib.import_module("76_weekly_otm_selling")
LOT, HALF_SPREAD, MAX_SNAP = 65, 0.05, 100
ZS = [1.0, 1.5, 2.0]
TRAIN_END = pd.Timestamp("2023-12-31")
BAR = 2.39


def cost(prem_in, prem_out):
    return costs.option_round_trip(prem_in * LOT, prem_out * LOT, legs=1) + 2 * HALF_SPREAD * LOT


def main():
    args = mclib.cli_args()
    rep = Report("77_monday_friday_strangle", "Row 77 - sell Monday, buy back Friday", save=args.save)
    close, vix = r76.load_close(), r76.load_vix()
    p = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                    usecols=["date", "expiry", "strike", "type", "close", "settle", "last", "contracts"])
    b, n_settle = build(p, close, vix, MAX_SNAP, "close")
    report(rep, b, n_settle, "AS REGISTERED")
    # ADDED AFTER THE RUN, at review (2026-10-15): the registered rule drops a week when the target strike did not trade;
    # those weeks are mostly March-May 2020 (India VIX above 25), so the registered result is flattered. Two re-runs:
    # (1) ALWAYS TRADE: sell the nearest traded strike however far from the target (what a trader who never skips gets);
    # (2) the same, priced at the last traded price instead of NSE's closing price, 2024 on (UDiFF carries 'last').
    bf, n2 = build(p, close, vix, 1e9, "close")
    report(rep, bf, n2, "ALWAYS TRADE (added at review)")
    bl, n3 = build(p[p.date >= "2024-01-01"], close, vix, 1e9, "last")
    report(rep, bl, n3, "ALWAYS TRADE at the last traded price, 2024 on (added at review)")
    if args.save:
        b.to_csv(mclib.RESULTS / "77_trades.csv", index=False)
        bf.to_csv(mclib.RESULTS / "77_trades_always.csv", index=False)
    rep.save()


def build(p, close, vix, max_snap, price_col):
    p = p.assign(px=p[price_col])
    traded = p[(p.contracts > 0) & (p.px > 0)]
    sell_g = {k: g for k, g in traded.groupby(["date", "expiry", "type"])}
    px_all = p.set_index(["date", "expiry", "type", "strike"]).sort_index()
    exps = pd.DatetimeIndex(sorted(p.expiry.unique()))
    td = close.index[(close.index >= "2019-02-11") & (close.index <= p.date.max())]
    weeks = pd.Series(td, index=td).groupby(td.to_period("W-SUN"))
    rows, n_settle = [], 0
    for _, days in weeks:
        mon, fri = days.iloc[0], days.iloc[-1]
        if (fri - mon).days < 3 or mon not in vix.index:
            continue
        later = exps[exps > fri]
        if len(later) == 0:
            continue
        E = later[0]
        if E not in close.index:
            continue
        S0, ST, S1 = close[mon], close[E], close[fri]
        sig = vix[mon] / 100 * np.sqrt((E - mon).days / 365)
        for z in ZS:
            rec = {"week_start": mon, "exit": fri, "expiry": E, "z": z}
            for kind, sgn, tag in (("PE", -1, "put"), ("CE", 1, "call")):
                ch = sell_g.get((mon, E, kind))
                sh = snap(ch, S0 * np.exp(sgn * z * sig), kind, max_snap) if ch is not None else None
                if sh is None:
                    continue
                K = sh.strike
                try:
                    q = px_all.loc[(fri, E, kind, K)]
                except KeyError:
                    q = None
                if q is None:
                    # ADDED AT REVIEW: the panel stores only a band of strikes around each day's index, so a strike the
                    # index moved far from has no Friday row. Dropping those weeks drops the other leg's loss with them.
                    # Price the buyback by Black-Scholes at Friday's close with India VIX x 1.25 (skew), at least
                    # intrinsic value and one tick; counted in n_band.
                    out = bs_price(S1, K, (E - fri).days / 365, vix.get(fri, vix[mon]) / 100 * 1.25, kind)
                    BAND[0] += 1
                elif q.contracts > 0 and q.px > 0:
                    out = q.px
                else:
                    out, n_settle = q.settle, n_settle + 1
                pay = max(K - ST, 0.0) if kind == "PE" else max(ST - K, 0.0)
                rec[f"{tag}_fri"] = (sh.px - out) * LOT - cost(sh.px, out)
                rec[f"{tag}_hold"] = (sh.px - pay) * LOT - (costs.option_round_trip(sh.px * LOT, pay * LOT, 1)
                                                           + HALF_SPREAD * LOT)
                rec[f"{tag}_credit"] = sh.px * LOT
                rec[f"{tag}_dist_sd"] = abs(np.log(K / S0)) / sig
                rec[f"{tag}_move_fri"] = S1 / S0 - 1
            rows.append(rec)
    b = pd.DataFrame(rows)
    b["strangle_fri"] = b.put_fri + b.call_fri
    b["strangle_hold"] = b.put_hold + b.call_hold
    b["strangle_credit"] = b.put_credit + b.call_credit
    b["half"] = np.where(b.expiry <= TRAIN_END, "TRAIN", "TEST")
    b.attrs["band"] = BAND[0]
    BAND[0] = 0
    return b, n_settle


BAND = [0]


def bs_price(S, K, T, sig, kind):
    from scipy.stats import norm
    T = max(T, 1 / 365)
    d1 = (np.log(S / K) + sig * sig * T / 2) / (sig * np.sqrt(T))
    d2 = d1 - sig * np.sqrt(T)
    v = S * norm.cdf(d1) - K * norm.cdf(d2) if kind == "CE" else K * norm.cdf(-d2) - S * norm.cdf(-d1)
    intrinsic = max(S - K, 0.0) if kind == "CE" else max(K - S, 0.0)
    return max(v, intrinsic, 0.05)


def snap(chain, target, kind, max_snap):
    i = (chain.strike - target).abs().idxmin()
    r = chain.loc[i]
    return None if abs(r.strike - target) > max_snap else r


def report(rep, b, n_settle, label):
    rep.h(label)
    rep.text(textwrap.fill(f"{b.week_start.nunique()} weeks, {b.week_start.min().date()} to {b.week_start.max().date()}. "
                           f"Buybacks priced at NSE's settlement price because the contract did not trade that Friday: {n_settle}. "
                           f"Buybacks priced by Black-Scholes because the strike had left the stored band (added at review): "
                           f"{int(b.attrs.get('band', 0))} legs.", 140))
    out = []
    for st in ("put", "call", "strangle"):
        for z in ZS:
            for arm in ("fri", "hold"):
                g = b[(b.z == z)].dropna(subset=[f"{st}_{arm}"])
                v, tr, te = g[f"{st}_{arm}"], g[g.half == "TRAIN"][f"{st}_{arm}"], g[g.half == "TEST"][f"{st}_{arm}"]
                tt = te.mean() / (te.std() / np.sqrt(len(te)))
                ttr = tr.mean() / (tr.std() / np.sqrt(len(tr)))
                out.append({"structure": st, "z": z,
                            "trade": "sell Mon, buy back Fri" if arm == "fri" else "CONTROL: sell Mon, hold to expiry",
                            "weeks": len(v), "credit Rs": g[f"{st}_credit"].mean(), "win %": (v > 0).mean() * 100,
                            "Rs/week, all": v.mean(), "TRAIN Rs/week": tr.mean(), "TRAIN t": ttr,
                            "TEST Rs/week": te.mean(), "TEST t": tt, "worst week": v.min(),
                            "passes": "PASS" if arm == "fri" and te.mean() > 0 and tt > BAR and tr.mean() > 0 else ""})
    res = pd.DataFrame(out)
    rep.text("Rupees per lot of 65 after charges and spread. One row is one structure, distance and trade.")
    rep.table(res.set_index(["structure", "z", "trade"]), floatfmt=",.1f")
    yr = b.assign(year=b.week_start.dt.year)
    rep.text("Sell Monday, buy back Friday, strangle, rupees per lot summed by year:")
    rep.table(yr.groupby(["year", "z"]).strangle_fri.sum().unstack("z"), floatfmt=",.0f")
    rep.text("Worst five weeks, 1.5 sigma strangle, sell Monday buy back Friday:")
    w = b[b.z == 1.5].nsmallest(5, "strangle_fri")[["week_start", "exit", "strangle_fri", "strangle_credit", "put_move_fri"]]
    rep.table(w.set_index("week_start"), floatfmt=",.3f")


if __name__ == "__main__":
    main()
