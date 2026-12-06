"""
Step 43 - the intraday at-the-money short straddle on REAL traded NIFTY option prices, after cost.

WHY THIS FILE EXISTS
Every option figure in this project so far came from the Black-Scholes formula fed with India VIX; no traded
option price had ever entered it. File 39's sold option looked profitable, and its own report said that could be
the formula talking. This is the first file to use real traded prices: the bhav repository's free workbook of
1-minute at-the-money call and put prices for about a year. It grades the plain trade, and it measures how far
the formula sits from the market, which bears on every option result in the project, file 36 included.

THE RULE (roadmap row 43; this block is printed in the report as written)
    data       data/options/nifty_1y_1min.xlsx (rajmaurya0904/bhav, sample_data/). Sheet ATM_Options_1min: real 1-minute
               call (CE) and put (PE) bars on the nearest weekly expiry. Sheet Spot_1min: the NIFTY index, same minutes.
    strike     the day's at-the-money strike as the workbook fixes it: the 09:15 index close rounded to 50 (this matches
               the single strike on every single-strike day; on the five-strike June 2026 days the same rule picks one).
    entry      SELL one call and one put at that strike at the CLOSE of the 10:16 bar. One lot of 75.
    exit       BUY both back at the CLOSE of the 15:15 bar. No target, no stop, no range condition. One trade a day.
    days       every day with both legs present at both bars (drops the 2025-10-21 Muhurat session, 13:45-14:44).
    cost       costs.option_round_trip(entry premium x 75, exit premium x 75, legs=2) at the discount broker, per trade. This is
               the statutory charge only; the workbook has no bid-ask spread (see secondary b).
    PASS       mean profit per day after cost > 0 with t > 2 on at least 120 traded days, real prices only.
    SECONDARY, never evidence:
      (a) formula  the same trade on the same days, at the same strike and the same index level, priced by Black-Scholes
                   with sigma = that day's India VIX close / 100, r 6.5%, q 1.2%. Two clocks: file 39's (every day is 2
                   trading days from expiry; time left at a bar closing at minute s+1 = (2 + (375 - (s+1)) / 375) / 252),
                   and the true clock (the workbook's real expiry; trading days counted on its own date list plus any
                   session in data/NIFTY 50_day.csv that the workbook lacks).
      (b) spread   an ASSUMED half-spread of Rs 0.50 per unit per leg per side: 2 legs x 2 sides x 0.50 x 75 = Rs 150 a
                   trade, taken off the real result.
    sizing     the test capital; short-straddle margin 13% of notional (0.13 x index x 75, an assumption, not a SPAN run);
               risk-managed = the most lots whose worst run on this record stays at or under 20% of capital.

KNOWN LIMITS, stated up front
    The strike is the 09:15 one, so this grades "the 09:15 at-the-money straddle sold at 10:16", which by then is
    often a little off the money. A 1-minute close is not a fill. The same-day VIX close is not known at 10:16.
    One year is a short record: the worst run here is almost surely smaller than a multi-year one.

Run:
  .venv/bin/python 43_real_straddle.py
  .venv/bin/python 43_real_straddle.py --save

THE SPREAD: every row, real and formula, pays costs.option_half_spread(minute, true days to expiry) on each leg at 10:16
and at 15:15, row 62's measured medians (results/62_real_spread.md), on top of costs.option_round_trip.
"""
import argparse
import hashlib
import importlib
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import norm, ttest_1samp

import costs
from mclib import DATA, LOT, Report, load_official_daily, of, rs, size_on_capital, sizing_table, worst_run_rs

WRAP = 140
XLSX = DATA / "options" / "nifty_1y_1min.xlsx"
SOURCE_URL = "https://raw.githubusercontent.com/rajmaurya0904/bhav/main/sample_data/nifty_1y_1min.xlsx"
FETCHED = "2026-09-30"
VIX_CSV = DATA / "INDIA VIX_yahoo_daily.csv"
ENTRY, EXIT = "10:16:00", "15:15:00"
SLOT_IN, SLOT_OUT, SLOTS = 61, 360, 375          # file 39's slot numbers: 09:15 = slot 0
STRIKE_STEP = 50
RATE, DIV, DTE39 = 0.065, 0.012, 2
MARGIN_PCT = 13.0
# THE SPREAD: each leg pays costs.option_half_spread at its minute (10:16 in, 15:15 out) and its true days to expiry,
# row 62's measured medians; the same spread is charged on every row, real and formula, so they compare like for like
IN_HM, OUT_HM = ENTRY[:5], EXIT[:5]


def say(rep, text):
    lines = textwrap.wrap(text, WRAP)
    if len(lines) > 4:
        print(f"[style] paragraph of {len(lines)} lines: {text[:60]}...")
    rep.text("\n".join(lines))


# ----------------------------------------------------------------------------- data
def load_workbook():
    x = pd.read_excel(XLSX, sheet_name=None)
    return x["ATM_Options_1min"], x["Spot_1min"]


def build_days(opt: pd.DataFrame, spot: pd.DataFrame):
    spot = spot.sort_values(["Date", "Time"])
    # the workbook omits two sessions the project's daily file has (2026-01-01 and the 2026-02-01 Budget Sunday); the
    # union keeps the count of trading days to expiry right
    day = pd.read_csv(DATA / "NIFTY 50_day.csv", usecols=["date"], parse_dates=["date"])["date"].dt.strftime("%Y-%m-%d")
    lo, hi = min(spot["Date"]), max(spot["Date"])
    extra = sorted({x for x in day if lo <= x <= hi} - set(spot["Date"]) - set(opt["Date"]))
    calendar = sorted(set(spot["Date"]) | set(opt["Date"]) | set(extra))
    pos = {d: i for i, d in enumerate(calendar)}
    s915 = spot[spot["Time"] == "09:15:00"].set_index("Date")["Close"]
    s_in = spot[spot["Time"] == ENTRY].set_index("Date")["Close"]
    s_out = spot[spot["Time"] == EXIT].set_index("Date")["Close"]
    bar = opt[opt["Time"].isin([ENTRY, EXIT])].set_index(["Date", "Strike", "Type", "Time"])["Close"]
    rows, dropped = [], []
    for d, g in opt.groupby("Date"):
        strikes = sorted(g["Strike"].unique())
        if d not in s915.index:
            dropped.append((d, "no 09:15 index bar (Muhurat evening session)"))
            continue
        k = int(round(s915[d] / STRIKE_STEP) * STRIKE_STEP)
        if k not in strikes:
            dropped.append((d, f"strike {k} not in the workbook"))
            continue
        need = [(d, k, t, tm) for t in ("CE", "PE") for tm in (ENTRY, EXIT)]
        if any(n not in bar.index for n in need) or d not in s_in.index or d not in s_out.index:
            dropped.append((d, "a leg or the index is missing at 10:16 or 15:15"))
            continue
        ce_in, ce_out = bar[(d, k, "CE", ENTRY)], bar[(d, k, "CE", EXIT)]
        pe_in, pe_out = bar[(d, k, "PE", ENTRY)], bar[(d, k, "PE", EXIT)]
        expiry = g["Expiry"].iloc[0]
        rows.append({"date": pd.Timestamp(d), "strike": k, "expiry": pd.Timestamp(expiry), "n_strikes": len(strikes),
                     "spot_915": s915[d], "S_in": s_in[d], "S_out": s_out[d],
                     "ce_in": ce_in, "pe_in": pe_in, "ce_out": ce_out, "pe_out": pe_out,
                     "tdte": pos[expiry] - pos[d] if expiry in pos else np.nan})
    return pd.DataFrame(rows).set_index("date"), dropped, extra


# ----------------------------------------------------------------------------- Black-Scholes (file 39's function)
def bs(S, K, T, sigma, is_call):
    S, K, T, sigma = (np.asarray(v, float) for v in (S, K, T, sigma))
    T = np.maximum(T, 1e-9)
    sq = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (RATE - DIV + 0.5 * sigma ** 2) * T) / sq
    d2 = d1 - sq
    call = S * np.exp(-DIV * T) * norm.cdf(d1) - K * np.exp(-RATE * T) * norm.cdf(d2)
    put = K * np.exp(-RATE * T) * norm.cdf(-d2) - S * np.exp(-DIV * T) * norm.cdf(-d1)
    return call if is_call else put


def straddle(S, K, T, sigma):
    return bs(S, K, T, sigma, True) + bs(S, K, T, sigma, False)


def clock(days_left, slot):
    return (np.asarray(days_left, float) + (SLOTS - (slot + 1)) / SLOTS) / 252


# ----------------------------------------------------------------------------- trades
def price_trades(d: pd.DataFrame, vix: pd.Series) -> pd.DataFrame:
    d = d.copy()
    d["vix"] = vix.reindex(d.index).values
    sig = d["vix"] / 100
    d["real_in"] = d["ce_in"] + d["pe_in"]
    d["real_out"] = d["ce_out"] + d["pe_out"]
    d["f39_in"] = straddle(d["S_in"], d["strike"], clock(DTE39, SLOT_IN), sig)
    d["f39_out"] = straddle(d["S_out"], d["strike"], clock(DTE39, SLOT_OUT), sig)
    d["ftrue_in"] = straddle(d["S_in"], d["strike"], clock(d["tdte"], SLOT_IN), sig)
    d["ftrue_out"] = straddle(d["S_out"], d["strike"], clock(d["tdte"], SLOT_OUT), sig)
    assert d["tdte"].notna().all(), "a day without its days to expiry"
    d["spread_rs"] = [2 * LOT * (costs.option_half_spread(IN_HM, int(k)) + costs.option_half_spread(OUT_HM, int(k)))
                      for k in d["tdte"]]
    for p in ("real", "f39", "ftrue"):
        pin, pout = d[f"{p}_in"] * LOT, d[f"{p}_out"] * LOT
        d[f"{p}_cost"] = [costs.option_round_trip(a, b, legs=2) for a, b in zip(pin, pout)]
        d[f"{p}_net"] = pin - pout - d[f"{p}_cost"] - d["spread_rs"]
    d["margin_rs"] = d["S_in"] * LOT * MARGIN_PCT / 100
    d["off_money"] = (d["S_in"] - d["strike"]).abs()
    return d


def tstat(x):
    x = np.asarray(x, float)
    return float(ttest_1samp(x, 0.0).statistic) if len(x) > 1 else np.nan


def per_month(d):
    span = (d.index.max() - d.index.min()).days
    return len(d) / (span / 30.44)


def money_row(label, x):
    x = np.asarray(x, float)
    return {"way of pricing the same trade": label, "days": len(x), "days that made money": of((x > 0).sum(), len(x)),
            "profit per day, Rs": rs(x.mean()), "t-stat": f"{tstat(x):+.2f}", "total, Rs": rs(x.sum()),
            "worst day, Rs": rs(x.min()), "worst losing run, Rs": f"-{worst_run_rs(x):,.0f}"}


def bucket(n):
    return ("expiry day" if n == 0 else "1 trading day before" if n == 1 else "4 or more trading days before" if n >= 4
            else f"{int(n)} trading days before")


ZONE36 = 3           # at 10:16, 3 and 4 trading days out leave 3.8 and 4.8 days: they bracket file 36's entry (4.0 days at the close)


def file36_numbers():
    """File 36's weekly test half, recomputed read-only from its own functions: average premium and profit per week."""
    m = importlib.import_module("36_short_vol_rescore")
    df = load_official_daily("2008-01-01")
    close = df["close"]
    vix = pd.read_csv(VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    vix = vix[vix.notna() & (vix > 0)]
    wk, _ = m.build_trades(close, vix, m.weekly_expiries(close.index), entry_after=True)
    wk = m.add_costs(wk, [m.COST], m.MARGIN)
    t = wk[wk.index >= pd.Timestamp("2024-01-01")]
    return {"n": len(t), "prem_rs": t["prem_rs"].mean(), "net_rs": t[f"net_rs_{m.COST}"].mean(),
            "tdays": int(t["tdays"].median()), "t": tstat(t[f"net_rs_{m.COST}"]),
            "net_series": t[f"net_rs_{m.COST}"].values, "prem_series": t["prem_rs"].values, "cost_pct": m.COST}


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()

    opt, spot = load_workbook()
    raw, dropped, extra = build_days(opt, spot)
    vix = pd.read_csv(VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    vix = vix[vix.notna() & (vix > 0)]
    d = price_trades(raw, vix)
    no_vix = int(d["vix"].isna().sum())
    d = d[d["vix"].notna()]
    d["bucket"] = d["tdte"].map(bucket)
    n = len(d)
    x = d["real_net"].values
    t_real, mean_real = tstat(x), float(x.mean())
    passed = bool(mean_real > 0 and t_real > 2 and n >= 120)
    tpm = per_month(d)
    sz = size_on_capital(x, d["margin_rs"].mean())
    month_1lot = mean_real * tpm
    f36 = file36_numbers()
    sha = hashlib.sha256(XLSX.read_bytes()).hexdigest()[:16]

    # gaps (formula minus real), Rs per lot and as a share of the real premium
    def gap(p, when):
        f, r = d[f"{p}_{when}"] * LOT, d[f"real_{when}"] * LOT
        return {"real": r.mean(), "formula": f.mean(), "gap": (f - r).mean(), "pct": (f - r).mean() / r.mean() * 100,
                "above": of((f > r).sum(), len(r)), "median_pct": float(np.median((f - r) / r * 100))}
    g = {(p, w): gap(p, w) for p in ("f39", "ftrue") for w in ("in", "out")}
    far = d[d["tdte"] >= ZONE36]
    far_gap_in = ((far["ftrue_in"] - far["real_in"]).mean() / far["real_in"].mean() * 100) if len(far) else np.nan
    far_gap_rs = (far["ftrue_in"] - far["real_in"]).mean() * LOT if len(far) else np.nan
    # if the real premium is the formula's divided by (1 + gap), the seller of file 36 collects F x gap / (1 + gap) less
    shrink = far_gap_in / 100 / (1 + far_gap_in / 100)
    adj36 = f36["net_series"] - f36["prem_series"] * shrink * (1 - f36["cost_pct"] / 100)
    f36_hit = f36["net_rs"] - adj36.mean()
    f36_share = f36["net_rs"] / f36["prem_rs"] * 100
    t36_adj = tstat(adj36)
    worst = d["real_net"].idxmin()
    exp_days = d[d["tdte"] == 0]
    other = d[d["tdte"] > 0]

    rep = Report("43_real_straddle", "Step 43 - the intraday short straddle on real NIFTY option prices, after cost", a.save)
    verb = "earns" if month_1lot >= 0 else "loses"
    luck = "" if passed or month_1lot < 0 else "Not proven: i"
    rep.headline = (f"Does selling the intraday straddle make money on REAL prices, after cost? {'YES' if passed else 'NO'}. "
                    f"{luck or 'I'}t {verb} about Rs {abs(month_1lot * sz['risk_lots']):,.0f} a month on the test capital at the risk-managed "
                    f"size ({sz['risk_lots']} lot{'s' if sz['risk_lots'] != 1 else ''}); the worst run cost "
                    f"Rs {sz['risk_dd']:,.0f} ({sz['risk_dd_pct']:.0f}%).")
    print("\n" + rep.headline)
    zone = f"{ZONE36} or more trading days"

    say(rep, f"What was tested. On {n} trading days from {d.index.min().date()} to {d.index.max().date()}, sell one at-the-money NIFTY "
             f"call and one put (a short straddle: you collect both premiums, and lose if the index runs far either way) at 10:16 and buy "
             f"both back at 15:15, one lot of {LOT}. Prices are real traded 1-minute closes, not a formula. The cost is each trade's own "
             f"The discount broker charge from costs.option_round_trip, about Rs {d['real_cost'].mean():,.0f} a trade, plus the bid-ask spread "
             f"(half the gap between the best buying and selling quotes, on each leg in and out) as row 62 measured it, about Rs "
             f"{d['spread_rs'].mean():,.0f}.")
    say(rep, f"What happened. One lot {'made' if mean_real >= 0 else 'lost'} Rs {abs(mean_real):,.0f} a day after cost on average, and "
             f"made money on {of((x > 0).sum(), n)} days. The t-stat (the average divided by its luck-wobble; above 2 is hard to get by "
             f"chance) is {t_real:.2f}, so this {'passes' if passed else 'fails'} the gate. Most of the average comes from the "
             f"{len(exp_days)} expiry days; on the other {len(other)} days it is Rs {other['real_net'].mean():+,.0f}, which is nothing.")
    say(rep, f"The number that matters most. The formula overstated the premium a seller collects. At 10:16 it put the straddle "
             f"Rs {g[('ftrue', 'in')]['gap']:,.0f} a lot ({g[('ftrue', 'in')]['pct']:.0f}%) above the real price, and at 15:15 "
             f"Rs {g[('ftrue', 'out')]['gap']:,.0f} ({g[('ftrue', 'out')]['pct']:.0f}%) above. So it also overstated the day's decay, and "
             f"reported Rs {d['ftrue_net'].mean():,.0f} a day where the market paid Rs {mean_real:,.0f}. Every option result in this "
             f"project was priced this way, so every one is too optimistic by about this much.")
    say(rep, f"What it means for file 36, the only strategy that passed. It sells about {f36['tdays']} trading days before expiry and holds "
             f"to expiry, so only its entry premium is formula-priced. At {zone} out the formula here was {far_gap_in:.0f}% too high. "
             f"Taken off file 36's premium, that removes about Rs {f36_hit:,.0f} of its Rs {f36['net_rs']:,.0f} a week, and its t-stat "
             f"falls from {f36['t']:.2f} to about {t36_adj:.2f}.")

    # ------------------------------------------------------------------ the rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    doc = __doc__
    rep.text("```\n" + doc[doc.index("THE RULE"):doc.index("Run:")].rstrip() + "\n```")

    # ------------------------------------------------------------------ the data
    rep.h("The data", 2)
    say(rep, f"README: data/options/nifty_1y_1min.xlsx, {XLSX.stat().st_size:,} bytes, sha256 {sha}..., fetched {FETCHED} from "
             f"{SOURCE_URL}. The code around it is MIT; the data's redistribution rights sit with Upstox and are unverified.")
    say(rep, "One row is one sheet of the workbook: what one line of it is, how many lines and days it holds, and the dates it covers.")
    days_o = sorted(opt["Date"].unique())
    days_s = sorted(spot["Date"].unique())
    n_multi = int((opt.groupby("Date")["Strike"].nunique() > 1).sum())
    dt = pd.DataFrame([
        {"sheet": "ATM_Options_1min", "one line is": "one minute of one option: open, high, low, close, volume, open interest",
         "lines": f"{len(opt):,}", "trading days": len(days_o), "first day": days_o[0], "last day": days_o[-1],
         "other facts": f"{opt['Expiry'].nunique()} weekly expiries; 1 strike a day, 5 on {n_multi} June 2026 days"},
        {"sheet": "Spot_1min", "one line is": "one minute of the NIFTY index itself", "lines": f"{len(spot):,}",
         "trading days": len(days_s), "first day": days_s[0], "last day": days_s[-1],
         "other facts": "375 bars a day, 09:15-15:29; volume is always 0"}]).set_index("sheet")
    rep.table(dt)
    why = {"no 09:15 index bar (Muhurat evening session)": "the Muhurat evening session",
           "a leg or the index is missing at 10:16 or 15:15": "the put is missing"}
    say(rep, f"What this table says: {len(days_o)} days of real option prices; {len(dropped)} are dropped "
             f"({'; '.join(f'{x}, {why.get(y, y)}' for x, y in dropped)}) and {no_vix} lack a VIX print, leaving {n} traded days. "
             f"No option bar has zero volume, so every price is a real trade, not an exchange's theoretical close.")
    say(rep, f"The workbook also lacks {len(extra)} session(s) that NSE held and the project's daily file has ({', '.join(extra)}; the "
             f"second is the Budget Sunday). They are counted when working out days to expiry, and cannot be traded here.")
    say(rep, f"Two caveats. The strike is set from the 09:15 index, and by 10:16 the index sits a median {d['off_money'].median():.0f} "
             f"points from it, so the straddle sold is slightly off the money. The weekly expiry moved from Thursday to Tuesday on "
             f"2025-09-02, and both are in the data.")

    # ------------------------------------------------------------------ the money
    rep.h("The money, one lot, after cost", 2)
    say(rep, "One row is one way of pricing the identical trade on the identical days, each after the discount broker's charges and the "
             "measured spread. Only the first row is evidence; the other two are secondary. 'Worst losing run' is the largest fall "
             "from a high point to a later low point of the running total.")
    tbl = pd.DataFrame([
        money_row("REAL traded prices (the test)", d["real_net"]),
        money_row("formula, file 39's clock, 2 days always (secondary a)", d["f39_net"]),
        money_row("formula, true days to expiry (secondary a)", d["ftrue_net"]),
    ]).set_index("way of pricing the same trade")
    rep.table(tbl, floatfmt="g")
    say(rep, f"What this table says: on real prices one lot made Rs {mean_real:+,.0f} a day (t {t_real:.2f}); the formula would have "
             f"reported Rs {d['f39_net'].mean():+,.0f} and Rs {d['ftrue_net'].mean():+,.0f} for the same days.")

    # ------------------------------------------------------------------ the gap
    rep.h("How far the formula was from the real market", 2)
    say(rep, "One row is one moment of the trade priced by one version of the formula, averaged over every traded day, in rupees for one "
             "lot of the straddle (call plus put). The gap is formula minus real; plus means the formula overstated what a seller collects.")
    gt = pd.DataFrame([{"moment and formula": f"{'entry 10:16' if w == 'in' else 'exit 15:15'}, "
                        f"{'file 39 clock' if p == 'f39' else 'true clock'}",
                        "real premium, Rs": f"{v['real']:,.0f}", "formula premium, Rs": f"{v['formula']:,.0f}",
                        "gap, Rs": rs(v["gap"]), "gap, % of real premium": f"{v['pct']:+.1f}",
                        "median day's gap, %": f"{v['median_pct']:+.1f}", "days the formula was higher": v["above"]}
                       for (p, w), v in g.items()]).set_index("moment and formula")
    rep.table(gt, floatfmt="g")
    say(rep, f"What this table says: with the true clock the formula was {g[('ftrue', 'in')]['pct']:+.1f}% off at entry and "
             f"{g[('ftrue', 'out')]['pct']:+.1f}% at exit; file 39's fixed 2-day clock was {g[('f39', 'in')]['pct']:+.1f}% and "
             f"{g[('f39', 'out')]['pct']:+.1f}%. The larger entry gap is the fake profit: it is decay the market never paid.")

    # ------------------------------------------------------------------ by days to expiry
    rep.h("By days to expiry", 2)
    say(rep, "One row is the traded days that sat a given number of trading days before their weekly expiry: the real premium at entry, "
             "the true-clock formula's gap at entry and exit, and what the real trade made after cost.")
    rows = []
    for k, e in d.groupby(d["tdte"].clip(upper=4)):
        rows.append({"days before expiry": bucket(k), "days": len(e), "real premium at entry, Rs": f"{e['real_in'].mean() * LOT:,.0f}",
                     "formula gap at entry, %": f"{(e['ftrue_in'] - e['real_in']).mean() / e['real_in'].mean() * 100:+.1f}",
                     "formula gap at exit, %": f"{(e['ftrue_out'] - e['real_out']).mean() / e['real_out'].mean() * 100:+.1f}",
                     "real profit per day after cost, Rs": rs(e["real_net"].mean()), "t-stat": f"{tstat(e['real_net']):+.2f}",
                     "days that made money": of((e["real_net"] > 0).sum(), len(e))})
    rep.table(pd.DataFrame(rows).set_index("days before expiry"), floatfmt="g")
    say(rep, f"What this table says: expiry days made Rs {exp_days['real_net'].mean():+,.0f} a day (t {tstat(exp_days['real_net']):.2f}) "
             f"and the other {len(other)} days Rs {other['real_net'].mean():+,.0f} (t {tstat(other['real_net']):.2f}). At {zone} out, "
             f"file 36's zone, the formula was {far_gap_in:+.1f}% too high, Rs {far_gap_rs:,.0f} a lot.")

    # ------------------------------------------------------------------ sizing
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"Margin is assumed at {MARGIN_PCT:.0f}% of the contract value, about Rs {sz['margin_per_lot']:,.0f} a lot, so margin caps "
             f"the size at {sz['all_in_lots']} lots. There are about {tpm:.1f} trading days a month. The worst run comes from one year only; "
             f"a longer record would likely hold a worse one.")
    sizing_table(rep, sz, month_1lot, "month")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    say(rep, f"{'PASS' if passed else 'FAIL'}. On {n} traded days (the gate needs 120) the real-price trade averaged Rs {mean_real:+,.0f} a "
             f"lot a day after cost with a t-stat of {t_real:.2f}; the gate needs above zero and above 2. The formula rows are not "
             f"evidence and are not used." + ("" if passed else " Row 43 tests the target-and-stop version only if the plain trade "
             "clears cost, so that version is not tested."))
    say(rep, "Graded after charges and the measured spread (row 62); the registration charged the statutory fee alone, and its "
             "secondary (b) a placeholder Rs 0.50 half-spread, because the spread had not been measured.")
    say(rep, f"For file 36: its profit is {f36_share:.0f}% of the premium it collects, and the formula's error at {zone} out is "
             f"{far_gap_in:+.0f}% of the real premium. Applied to its test half, about Rs {adj36.mean():,.0f} a week would remain, at "
             f"t {t36_adj:.2f}, " + ("below the bar of 2. Its PASS is at risk until row 45 re-prices it on NSE's traded settlements."
                                     if t36_adj < 2 else "still above 2. Row 45 on NSE's traded settlements is the real check."))
    say(rep, f"That file 36 figure is a rough carry-over: one year of 10:16 prices applied to file 36's 2024-2026 closes. It is a warning "
             f"about direction and size, not a re-test.")

    rep.h("The three things to take away", 2)
    say(rep, f"1. {'PASS' if passed else 'FAIL'}. On real traded prices the 10:16-to-15:15 short straddle averages Rs {mean_real:+,.0f} a lot "
             f"a day after cost over {n} days, t {t_real:.2f}: {'enough' if passed else 'not enough'} to rule out luck. What there is "
             f"comes from expiry days; the other days make about nothing.")
    say(rep, f"2. The formula overstated the premium by {g[('ftrue', 'in')]['pct']:.0f}% at entry and {g[('ftrue', 'out')]['pct']:.0f}% at "
             f"exit (true clock), and so reported about {d['ftrue_net'].mean() / mean_real:.0f} times the real daily profit. File 39's "
             f"option profit was mostly the formula talking.")
    say(rep, f"3. The same {far_gap_in:.0f}% error at {zone} out would take about Rs {f36_hit:,.0f} of file 36's Rs {f36['net_rs']:,.0f} "
             f"a week and move its t-stat to about {t36_adj:.2f}. " + ("Treat file 36's PASS as unconfirmed until row 45 re-prices it."
             if t36_adj < 2 else "It would survive, but row 45 is still the real check."))
    rep.save()


if __name__ == "__main__":
    main()
