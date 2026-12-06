"""
ROW 76 - selling out-of-the-money weekly NIFTY options at a sigma distance, naked and with a bought wing.

The owner's questions (2026-10-14): on real NIFTY data, what share of weeks stays inside 1 and 2 standard deviations;
in a weekly expiry, which entry day (T minus k) and which strike give a 90% historical win; what buying a hedge first
costs and saves in margin; and what a year of it returns.

THE RULE (as registered in research/roadmap.md row 76 on 2026-10-14, before any option price was read for it)
    PART A, index only, a measurement. For every weekly expiry (Thursday to Aug 2025, Tuesday from Sep 2025, a holiday
        stepped back to the previous trading day; pseudo-expiries on the same weekdays back to 2008 for this part) and
        every entry k = 1..5 trading days before it: move = ln(settlement / entry close), settlement = NSE's official
        close on expiry day. Sigma three ways:
          FULL-SAMPLE  the std of every daily log return in the file x sqrt(k)   (the owner's Colab method; look-ahead)
          TRAILING     the std of the last 20 daily log returns up to the entry day x sqrt(k)
          IMPLIED      India VIX / 100 x sqrt(calendar days to expiry / 365)
        Reported: share of weeks inside +-1, +-1.5, +-2 sigma; one-sided shares below -z and above +z; the one-sided z
        that 90% and 95% of weeks stayed inside, read on 2008-2018 and checked on 2019 on.
    PART B, real prices. At the entry day's NSE close (bhavcopy column close, traded contracts only) SELL the
        nearest-weekly put at the listed strike nearest S exp(-z sigma_IMPLIED), the call nearest S exp(+z sigma_IMPLIED),
        and the two together (strangle); z in {1.0, 1.5, 2.0} and the TRAIN 90% one-sided z of Part A for that k.
        Hold to settlement; payoff = intrinsic value at the official close. HEDGED: also BUY the same type at the listed
        traded strike nearest z + 1.0 sigma further out, at its close. A leg whose strike did not trade that day, or
        sits more than 100 points from its target, is MISSING: counted, not priced.
    SPLIT  TRAIN 2019-02 to 2023-12, TEST 2024-01 on. The TEST half is NOT virgin for out-of-the-money weekly selling:
        row 66 graded the 25-delta naked put on 2023-2026 real prices. Stated, not hidden.
    COST   costs.option_round_trip on every leg (settlement as the exit) plus row 66's frozen out-of-the-money
        half-spread, Rs 0.05 a unit, on every opening trade. Lot of 65 throughout (today's lot; per-unit economics are
        the same at any lot).
    MARGIN assumptions, not a SPAN run: naked single leg 9% of notional (web range Rs 0.95-1.5 lakh a lot), naked
        strangle 11%; hedged = min(naked, width x lot + 2% of notional exposure margin); for the hedged strangle the
        wider of the two widths (only one side can lose at expiry).
    GATE   a cell PASSES when on TEST the profit per week after cost is above zero with a luck-wobble (t) above the
        Bonferroni bar for the number of cells (two-sided 5%), AND the worst losing run on the whole record is under
        26 weeks of the TEST average profit. CAGR is reported at the risk-managed size on the test capital, compounded weekly.

Run:  .venv/bin/python 76_weekly_otm_selling.py [--save]
"""
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import norm

import costs
import mclib
from mclib import CAPITAL, DD_LIMIT, Report, rs, worst_run_rs

ROOT = mclib.ROOT
PANEL = ROOT / "data" / "options" / "nifty_daily_panel.csv.gz"
DAY = ROOT / "data" / "NIFTY 50_day.csv"
YAHOO = ROOT / "data" / "NIFTY 50_yahoo_daily.csv"
VIXFILE = ROOT / "data" / "INDIA VIX_yahoo_daily.csv"

LOT = 65
KS = [1, 2, 3, 4, 5]
ZS = [1.0, 1.5, 2.0]
WING_EXTRA = 1.0                  # the bought wing sits this many sigmas beyond the sold strike
MAX_SNAP = 100                    # points: a strike further than this from its target is missing
HALF_SPREAD = 0.05                # Rs a unit, row 66's frozen out-of-the-money figure, on every opening trade
NAKED_LEG_PCT, NAKED_STRANGLE_PCT, EXPOSURE_PCT = 0.09, 0.11, 0.02
TRAIN_END = pd.Timestamp("2023-12-31")
PART_A_FROM, PART_A_SPLIT = pd.Timestamp("2008-03-03"), pd.Timestamp("2018-12-31")
WEEKLY_FIRST = pd.Timestamp("2019-02-14")
TUESDAY_FROM = pd.Timestamp("2025-09-01")
WRAP = 140


def say(rep, t):
    rep.text(textwrap.fill(t, WRAP))


# ----------------------------------------------------------------------------- data
def load_close() -> pd.Series:
    """NSE's official close: the Kaggle daily file to 2026-05-19, Yahoo ^NSEI after (verified identical on overlap)."""
    k = pd.read_csv(DAY, parse_dates=["date"]).set_index("date")["close"]
    k.index = k.index.normalize()
    y = pd.read_csv(YAHOO, parse_dates=["date"]).set_index("date")["close"]
    s = pd.concat([k, y[y.index > k.index.max()]]).sort_index()
    return s[~s.index.duplicated()].astype(float)


def load_vix() -> pd.Series:
    v = pd.read_csv(VIXFILE, parse_dates=["date"]).set_index("date")["close"].astype(float)
    return v[~v.index.duplicated()].sort_index()


def expiries(td: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Thursdays to Aug 2025, Tuesdays from Sep 2025, stepped back to the previous trading day on a holiday."""
    thu = pd.date_range(td.min(), TUESDAY_FROM - pd.Timedelta(days=1), freq="W-THU")
    tue = pd.date_range(TUESDAY_FROM, td.max(), freq="W-TUE")
    out = []
    for c in list(thu) + list(tue):
        i = td.searchsorted(c, side="right") - 1
        if i >= 0 and (td[i] > c - pd.Timedelta(days=4)):
            out.append(td[i])
    return pd.DatetimeIndex(sorted(set(out)))


# ----------------------------------------------------------------------------- part A
def part_a(close: pd.Series, vix: pd.Series) -> pd.DataFrame:
    s = close[close.index >= PART_A_FROM - pd.Timedelta(days=60)]
    lr = np.log(s).diff()
    full_sd = lr[lr.index >= PART_A_FROM].std()
    trail_sd = lr.rolling(20).std()
    td = s.index
    rows = []
    for E in expiries(td[td >= PART_A_FROM]):
        j = td.get_loc(E)
        for k in KS:
            if j - k < 0:
                continue
            t0 = td[j - k]
            if t0 < PART_A_FROM or t0 not in vix.index:
                continue
            cal = (E - t0).days
            rows.append({"expiry": E, "entry": t0, "k": k, "cal_days": cal, "S0": s[t0], "ST": s[E],
                         "r": np.log(s[E] / s[t0]),
                         "sig_full": full_sd * np.sqrt(k), "sig_trail": trail_sd[t0] * np.sqrt(k),
                         "sig_vix": vix[t0] / 100 * np.sqrt(cal / 365), "vix": vix[t0]})
    return pd.DataFrame(rows).dropna()


def coverage_table(a: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, col in (("full-sample (your Colab)", "sig_full"), ("trailing 20-day", "sig_trail"),
                      ("India VIX implied", "sig_vix")):
        x = a["r"] / a[col]
        rows.append({"sigma": name, "weeks": len(x),
                     "inside 1 sigma": (x.abs() <= 1).mean() * 100, "inside 1.5 sigma": (x.abs() <= 1.5).mean() * 100,
                     "inside 2 sigma": (x.abs() <= 2).mean() * 100,
                     "below -1 sigma (put lost)": (x < -1).mean() * 100, "above +1 sigma (call lost)": (x > 1).mean() * 100,
                     "below -2 sigma": (x < -2).mean() * 100, "above +2 sigma": (x > 2).mean() * 100})
    rows.append({"sigma": "textbook normal", "weeks": np.nan, "inside 1 sigma": 68.27, "inside 1.5 sigma": 86.64,
                 "inside 2 sigma": 95.45, "below -1 sigma (put lost)": 15.87, "above +1 sigma (call lost)": 15.87,
                 "below -2 sigma": 2.28, "above +2 sigma": 2.28})
    return pd.DataFrame(rows).set_index("sigma")


def z90_table(a: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rows, zput = [], {}
    tr, te = a[a.expiry <= PART_A_SPLIT], a[a.expiry > PART_A_SPLIT]
    for k in KS:
        x_tr = (tr.r / tr.sig_vix)[tr.k == k]
        x_te = (te.r / te.sig_vix)[te.k == k]
        zp90, zc90 = -x_tr.quantile(0.10), x_tr.quantile(0.90)
        zp95, zc95 = -x_tr.quantile(0.05), x_tr.quantile(0.95)
        zs90 = x_tr.abs().quantile(0.90)
        zput[k] = (zp90, zc90)
        rows.append({"k (trading days before expiry)": k, "TRAIN weeks": len(x_tr),
                     "put z for 90%": zp90, "call z for 90%": zc90, "strangle z for 90%": zs90,
                     "put z for 95%": zp95, "call z for 95%": zc95,
                     "TEST weeks": len(x_te),
                     "TEST: put at its 90% z held": (x_te >= -zp90).mean() * 100,
                     "TEST: call at its 90% z held": (x_te <= zc90).mean() * 100,
                     "TEST: strangle at its 90% z held": (x_te.abs() <= zs90).mean() * 100})
    return pd.DataFrame(rows).set_index("k (trading days before expiry)"), zput


# ----------------------------------------------------------------------------- part B
def load_panel() -> pd.DataFrame:
    p = pd.read_csv(PANEL, parse_dates=["date", "expiry"],
                    usecols=["date", "expiry", "strike", "type", "close", "last", "contracts"])
    p = p[(p.contracts > 0) & (p.close > 0)]
    return p


def snap(chain: pd.DataFrame, target: float, beyond: float | None, kind: str):
    """The traded strike nearest target; for a wing, strictly further out of the money than `beyond`."""
    c = chain
    if beyond is not None:
        c = c[c.strike < beyond] if kind == "PE" else c[c.strike > beyond]
    if c.empty:
        return None
    i = (c.strike - target).abs().idxmin()
    row = c.loc[i]
    return None if abs(row.strike - target) > MAX_SNAP else row


def leg_costs(prem: float, payoff: float) -> float:
    return costs.option_round_trip(prem * LOT, payoff * LOT, legs=1) + HALF_SPREAD * LOT


def part_b(close: pd.Series, vix: pd.Series, zput: dict, price_col: str = "close") -> pd.DataFrame:
    p = load_panel()
    if price_col == "last":
        p = p[p["last"].notna() & (p["last"] > 0)]
    p = p.assign(px=p[price_col])
    groups = {key: g for key, g in p.groupby(["date", "expiry", "type"])}
    exps = sorted(e for e in p.expiry.unique() if e >= WEEKLY_FIRST and e <= close.index.max())
    td = close.index
    rows = []
    for E in exps:
        E = pd.Timestamp(E)
        if E not in td:
            continue
        j = td.get_loc(E)
        ST = close[E]
        for k in KS:
            t0 = td[j - k]
            if t0 not in vix.index:
                continue
            S0, cal = close[t0], (E - t0).days
            sig = vix[t0] / 100 * np.sqrt(cal / 365)
            zgrid = [(f"{z:.1f} sigma", z, z) for z in ZS] + [("TRAIN 90% z", zput[k][0], zput[k][1])]
            for zlab, zp, zc in zgrid:
                rec = {"expiry": E, "entry": t0, "k": k, "z": zlab, "S0": S0, "ST": ST, "sig": sig, "vix": vix[t0]}
                for kind, z, sgn in (("PE", zp, -1), ("CE", zc, +1)):
                    tag = "put" if kind == "PE" else "call"
                    ch = groups.get((t0, E, kind))
                    short = snap(ch, S0 * np.exp(sgn * z * sig), None, kind) if ch is not None else None
                    if short is None:
                        rec[f"{tag}_ok"] = False
                        continue
                    K = short.strike
                    pay = max(K - ST, 0.0) if kind == "PE" else max(ST - K, 0.0)
                    pnl = (short.px - pay) * LOT - leg_costs(short.px, pay)
                    rec.update({f"{tag}_ok": True, f"{tag}_K": K, f"{tag}_prem": short.px, f"{tag}_pay": pay,
                                f"{tag}_pnl": pnl, f"{tag}_itm": pay > 0})
                    wing = snap(ch, S0 * np.exp(sgn * (z + WING_EXTRA) * sig), K, kind)
                    if wing is None:
                        rec[f"{tag}_wok"] = False
                        continue
                    W = wing.strike
                    wpay = max(W - ST, 0.0) if kind == "PE" else max(ST - W, 0.0)
                    wpnl = (wpay - wing.px) * LOT - leg_costs(wing.px, wpay)
                    rec.update({f"{tag}_wok": True, f"{tag}_W": W, f"{tag}_wprem": wing.px, f"{tag}_wpnl": wpnl,
                                f"{tag}_width": abs(K - W)})
                rows.append(rec)
    return pd.DataFrame(rows)


def structures(b: pd.DataFrame) -> pd.DataFrame:
    """One row per (week, k, z, structure, hedged) with rupees per lot of 65 and the assumed margin."""
    out = []
    notional = b.S0 * LOT
    for tag in ("put", "call"):
        ok = b[f"{tag}_ok"].fillna(False).astype(bool)
        d = b[ok]
        out.append(pd.DataFrame({"expiry": d.expiry, "entry": d.entry, "k": d.k, "z": d.z, "structure": tag,
                                 "hedged": False, "pnl": d[f"{tag}_pnl"], "credit": d[f"{tag}_prem"] * LOT,
                                 "breached": d[f"{tag}_itm"].astype(bool),
                                 "margin": notional[ok] * NAKED_LEG_PCT}))
        wok = ok & b[f"{tag}_wok"].fillna(False).astype(bool)
        d = b[wok]
        naked = notional[wok] * NAKED_LEG_PCT
        hm = np.minimum(naked, d[f"{tag}_width"] * LOT + EXPOSURE_PCT * notional[wok])
        out.append(pd.DataFrame({"expiry": d.expiry, "entry": d.entry, "k": d.k, "z": d.z, "structure": tag,
                                 "hedged": True, "pnl": d[f"{tag}_pnl"] + d[f"{tag}_wpnl"],
                                 "credit": (d[f"{tag}_prem"] - d[f"{tag}_wprem"]) * LOT,
                                 "breached": d[f"{tag}_itm"].astype(bool), "margin": hm}))
    both = b["put_ok"].fillna(False).astype(bool) & b["call_ok"].fillna(False).astype(bool)
    d = b[both]
    out.append(pd.DataFrame({"expiry": d.expiry, "entry": d.entry, "k": d.k, "z": d.z, "structure": "strangle",
                             "hedged": False, "pnl": d.put_pnl + d.call_pnl,
                             "credit": (d.put_prem + d.call_prem) * LOT,
                             "breached": d.put_itm.astype(bool) | d.call_itm.astype(bool),
                             "margin": notional[both] * NAKED_STRANGLE_PCT}))
    bw = both & b["put_wok"].fillna(False).astype(bool) & b["call_wok"].fillna(False).astype(bool)
    d = b[bw]
    naked = notional[bw] * NAKED_STRANGLE_PCT
    hm = np.minimum(naked, np.maximum(d.put_width, d.call_width) * LOT + EXPOSURE_PCT * notional[bw])
    out.append(pd.DataFrame({"expiry": d.expiry, "entry": d.entry, "k": d.k, "z": d.z, "structure": "strangle",
                             "hedged": True, "pnl": d.put_pnl + d.put_wpnl + d.call_pnl + d.call_wpnl,
                             "credit": (d.put_prem - d.put_wprem + d.call_prem - d.call_wprem) * LOT,
                             "breached": d.put_itm.astype(bool) | d.call_itm.astype(bool), "margin": hm}))
    t = pd.concat(out, ignore_index=True)
    t["half"] = np.where(t.expiry <= TRAIN_END, "TRAIN", "TEST")
    return t


def cagr(pnl: np.ndarray, frac_lots_per_rupee: float, years: float) -> tuple[float, float]:
    """Weekly compounding: each week the position is (equity x frac) lots. Returns (CAGR %, worst fall %)."""
    eq, peak, mdd = 1.0, 1.0, 0.0
    for x in pnl:
        eq *= max(1 + frac_lots_per_rupee * x, 0.0)
        peak = max(peak, eq)
        mdd = max(mdd, 1 - eq / peak if peak > 0 else 1)
        if eq <= 0:
            return -100.0, 100.0
    return (eq ** (1 / years) - 1) * 100, mdd * 100


def grade(t: pd.DataFrame, n_cells: int) -> pd.DataFrame:
    bar = norm.ppf(1 - 0.025 / n_cells)
    rows = []
    for (k, z, st, h), g in t.groupby(["k", "z", "structure", "hedged"]):
        g = g.sort_values("expiry")
        te, tr = g[g.half == "TEST"], g[g.half == "TRAIN"]
        if len(te) < 20:
            continue
        m, sd = te.pnl.mean(), te.pnl.std(ddof=1)
        tt = m / (sd / np.sqrt(len(te))) if sd > 0 else np.nan
        mtr = tr.pnl.mean()
        sdtr = tr.pnl.std(ddof=1)
        ttr = mtr / (sdtr / np.sqrt(len(tr))) if len(tr) > 2 and sdtr > 0 else np.nan
        dd = worst_run_rs(g.pnl.values)
        margin = g.margin.mean()
        risk_lots = max(1, int((CAPITAL * DD_LIMIT) // dd)) if dd > 0 else int(CAPITAL // margin)
        all_in = max(1, int(CAPITAL // margin))
        risk_lots = min(risk_lots, all_in)
        yrs_te = (te.expiry.max() - te.expiry.min()).days / 365.25
        yrs_all = (g.expiry.max() - g.expiry.min()).days / 365.25
        c_te, mdd_te = cagr(te.pnl.values, risk_lots / CAPITAL, yrs_te)
        c_all, mdd_all = cagr(g.pnl.values, risk_lots / CAPITAL, yrs_all)
        c_allin, mdd_allin = cagr(g.pnl.values, all_in / CAPITAL, yrs_all)
        passes = (m > 0) and (tt > bar) and (dd < 26 * m if m > 0 else False)
        rows.append({"k": k, "z": z, "structure": st, "hedged": "yes" if h else "no",
                     "TEST weeks": len(te), "TEST win %": (te.pnl > 0).mean() * 100,
                     "TEST strike breached %": te.breached.mean() * 100,
                     "credit/lot Rs": te.credit.mean(), "TEST Rs/week/lot": m, "TEST t": tt,
                     "TRAIN Rs/week/lot": mtr, "TRAIN t": ttr,
                     "worst week Rs": g.pnl.min(), "worst run Rs": dd, "margin/lot Rs": margin,
                     "TEST return on margin %/yr": m * 52 / margin * 100 if margin > 0 else np.nan,
                     "risk lots": risk_lots, "all-in lots": all_in,
                     "CAGR risk-managed TEST %": c_te, "CAGR risk-managed 2019-26 %": c_all,
                     "worst fall risk-managed %": mdd_all, "CAGR all-in 2019-26 %": c_allin,
                     "worst fall all-in %": mdd_allin, "passes": "PASS" if passes else "no"})
    return pd.DataFrame(rows), bar


# ----------------------------------------------------------------------------- main
def main():
    args = mclib.cli_args()
    rep = Report("76_weekly_otm_selling", "Row 76 - selling out-of-the-money weekly NIFTY options at a sigma distance",
                 save=args.save)
    close, vix = load_close(), load_vix()

    # PART A
    a = part_a(close, vix)
    rep.h("Part A - how often does NIFTY stay inside 1 and 2 sigma by weekly expiry?")
    say(rep, f"Weekly windows: {a.expiry.nunique()} expiries (real and pseudo) from {a.expiry.min().date()} to "
             f"{a.expiry.max().date()}, each measured from k = 1..5 trading days before, {len(a):,} windows. Move = ln(official close "
             f"on expiry day / official close on the entry day). One row is one way of measuring sigma; the columns are shares of "
             f"windows, in percent.")
    rep.table(coverage_table(a), floatfmt=".1f")
    for k in KS:
        pass
    by_k = []
    for k in KS:
        x = a[a.k == k]
        z = x.r / x.sig_vix
        zf = x.r / x.sig_full
        by_k.append({"k": k, "median calendar days": x.cal_days.median(), "windows": len(x),
                     "median 1 sigma, % (VIX)": (x.sig_vix * 100).median(),
                     "1 sigma, % (full-sample)": (x.sig_full * 100).median(),
                     "inside 1 sigma, full-sample %": (zf.abs() <= 1).mean() * 100,
                     "inside 1 sigma, VIX %": (z.abs() <= 1).mean() * 100,
                     "inside 2 sigma, full-sample %": (zf.abs() <= 2).mean() * 100,
                     "inside 2 sigma, VIX %": (z.abs() <= 2).mean() * 100,
                     "put side held at 1 sigma, VIX %": (z >= -1).mean() * 100,
                     "put side held at 2 sigma, VIX %": (z >= -2).mean() * 100})
    say(rep, "By entry day (k trading days before expiry; k = 5 is the previous expiry day):")
    rep.table(pd.DataFrame(by_k).set_index("k"), floatfmt=".2f")
    z90, zput = z90_table(a)
    say(rep, "The one-sided z (in India-VIX sigmas) that 90% and 95% of weeks stayed inside, read on 2008-2018 and checked on "
             "2019 on:")
    rep.table(z90, floatfmt=".2f")
    last_day = close.index.max()
    S, V = close[last_day], vix[vix.index <= last_day].iloc[-1]
    ex = []
    for k in KS:
        cal = {1: 1, 2: 2, 3: 5, 4: 6, 5: 7}[k]          # a Tuesday expiry: Mon, Fri, Thu, Wed, Tue entries
        sig = V / 100 * np.sqrt(cal / 365)
        ex.append({"k": k, "calendar days": cal, "1 sigma, points": S * sig,
                   "put strike at 1 sigma": round(S * np.exp(-sig) / 50) * 50,
                   "put strike at its 90% z": round(S * np.exp(-zput[k][0] * sig) / 50) * 50,
                   "put strike at 2 sigma": round(S * np.exp(-2 * sig) / 50) * 50,
                   "call strike at its 90% z": round(S * np.exp(zput[k][1] * sig) / 50) * 50,
                   "call strike at 2 sigma": round(S * np.exp(2 * sig) / 50) * 50})
    say(rep, f"In points, at the last close on file ({last_day.date()}: NIFTY {S:,.0f}, India VIX {V:.2f}), for a Tuesday "
             f"expiry:")
    rep.table(pd.DataFrame(ex).set_index("k"), floatfmt=".0f")

    # PART B
    rep.h("Part B - the trade on real NSE option prices, after cost")
    b = part_b(close, vix, zput)
    n_slots = len(b)
    miss = {tag: (~b[f"{tag}_ok"].fillna(False).astype(bool)).sum() for tag in ("put", "call")}
    wmiss = {tag: (b[f"{tag}_ok"].fillna(False).astype(bool) & ~b[f"{tag}_wok"].fillna(False).astype(bool)).sum()
             for tag in ("put", "call")}
    say(rep, f"{b.expiry.nunique()} weekly expiries, {b.expiry.min().date()} to {b.expiry.max().date()}; {n_slots:,} (week, k, z) "
             f"slots. Sold leg missing (strike not traded that day or more than {MAX_SNAP} points off): put {miss['put']:,}, call "
             f"{miss['call']:,}. Wing missing where the sold leg was there: put {wmiss['put']:,}, call {wmiss['call']:,}.")
    t = structures(b)
    n_cells = t.groupby(["k", "z", "structure", "hedged"]).ngroups
    g, bar = grade(t, n_cells)
    say(rep, f"{n_cells} cells (5 entry days x 4 distances x 3 structures x naked/hedged). Bonferroni bar for the luck-wobble: "
             f"{bar:.2f}. Rupees are per lot of {LOT} after the discount broker charges and Rs {HALF_SPREAD} a unit of spread on every opening "
             f"trade. Margin is the stated assumption, not SPAN.")
    show = ["k", "z", "structure", "hedged", "TEST weeks", "TEST win %", "TEST strike breached %", "credit/lot Rs",
            "TEST Rs/week/lot", "TEST t", "TRAIN Rs/week/lot", "TRAIN t", "worst week Rs", "worst run Rs", "margin/lot Rs",
            "TEST return on margin %/yr", "risk lots", "CAGR risk-managed 2019-26 %", "worst fall risk-managed %",
            "CAGR all-in 2019-26 %", "worst fall all-in %", "passes"]
    for st in ("put", "call", "strangle"):
        say(rep, f"Structure: {st}. One row is one entry day k, distance z, naked or hedged.")
        rep.table(g[g.structure == st][show].set_index(["k", "z", "hedged"]).drop(columns="structure"), floatfmt=",.1f")
    g.to_csv(ROOT / "results" / "76_grid.csv", index=False) if args.save else None
    t.to_csv(ROOT / "results" / "76_trades.csv", index=False) if args.save else None

    # sensitivity: the last traded price instead of NSE's close, 2024 on (UDiFF has 'last')
    bl = part_b(close, vix, zput, price_col="last")
    tl = structures(bl)
    gl, _ = grade(tl, n_cells)
    m = g.merge(gl[["k", "z", "structure", "hedged", "TEST Rs/week/lot", "TEST t"]], on=["k", "z", "structure", "hedged"],
                suffixes=("", " at last trade"))
    say(rep, "Sensitivity: the TEST half re-priced at each option's last traded price instead of NSE's closing price "
             "(a 30-minute average). Best ten cells by TEST t at the close:")
    rep.table(m.sort_values("TEST t", ascending=False).head(10)[
        ["k", "z", "structure", "hedged", "TEST Rs/week/lot", "TEST t", "TEST Rs/week/lot at last trade",
         "TEST t at last trade"]].set_index(["k", "z", "structure", "hedged"]), floatfmt=",.1f")

    # year by year for the best cells and the owner's '90%' cells
    yr = t.assign(year=t.expiry.dt.year)
    focus = g.sort_values("TEST t", ascending=False).head(3)[["k", "z", "structure", "hedged"]].values.tolist()
    focus += [[5, "TRAIN 90% z", "strangle", "no"], [5, "TRAIN 90% z", "strangle", "yes"],
              [2, "TRAIN 90% z", "strangle", "no"], [2, "TRAIN 90% z", "strangle", "yes"]]
    yrows = []
    for k, z, st, h in focus:
        hb = h == "yes"
        gg = yr[(yr.k == k) & (yr.z == z) & (yr.structure == st) & (yr.hedged == hb)]
        r = {"cell": f"k={k}, {z}, {st}, {'hedged' if hb else 'naked'}"}
        for y, q in gg.groupby("year"):
            r[str(y)] = q.pnl.sum()
        yrows.append(r)
    say(rep, "Year by year, rupees per lot of 65 (sum of the weeks), for the three best cells by TEST t and the '90%' "
             "strangle at k = 5 and k = 2:")
    rep.table(pd.DataFrame(yrows).set_index("cell"), floatfmt=",.0f")

    # the hedged cells only hold weeks whose wing traded; check what the naked version lost in the weeks they skip
    sel = []
    for (k, z, st), gg in t.groupby(["k", "z", "structure"]):
        n, h = gg[~gg.hedged], gg[gg.hedged]
        dropped = n[~n.expiry.isin(h.expiry)]
        if len(dropped):
            sel.append({"k": k, "z": z, "structure": st, "naked weeks": len(n), "weeks the hedged cell skips": len(dropped),
                        "naked worst week, all weeks": n.pnl.min(), "naked worst week, weeks the hedge was there": n[n.expiry.isin(h.expiry)].pnl.min(),
                        "naked worst week among the skipped": dropped.pnl.min()})
    sel = pd.DataFrame(sel)
    flagged = sel[sel["naked worst week among the skipped"] < 0.5 * sel["naked worst week, all weeks"]]
    say(rep, "Selection check on the hedged cells. A hedged week exists only when the wing strike traded on the entry day. In "
             "high-volatility weeks the wing target sits beyond the traded strikes, so those weeks drop out of the hedged cell: the "
             "rule fixes this at entry, not with hindsight, but a trader would still be in the market those weeks. Cells where the "
             "skipped weeks hold the naked version's worst week (the hedged result there is flattered):")
    rep.table(flagged.set_index(["k", "z", "structure"]), floatfmt=",.0f")

    worst = t[(t.k == 5) & (t.z == "TRAIN 90% z") & (t.structure == "strangle")].sort_values("pnl").head(6)
    say(rep, "The worst weeks of the '90%' strangle at k = 5, naked and hedged:")
    rep.table(worst[["expiry", "hedged", "pnl", "credit", "margin"]].set_index("expiry"), floatfmt=",.0f")

    # added after the run, at review (2026-10-14): k is not the same trade before and after the move to Tuesday expiries.
    # Thursday era: k=1..3 are Wed/Tue/Mon entries with no weekend inside; Tuesday era: only k=1 (Monday) avoids the weekend.
    rep.h("Added at review: the weekend, and the move to Tuesday expiries")
    t["era"] = np.where(t.expiry < TUESDAY_FROM, "Thursday era (2019-02 to 2025-08)", "Tuesday era (2025-09 on)")
    t["weekend"] = np.where((t.expiry - t.entry).dt.days > t.k, "spans a weekend or holiday", "no weekend")
    nk = t[~t.hedged & t.z.isin(["1.0 sigma", "1.5 sigma", "2.0 sigma"])]
    wk = []
    for (era, z, st, w), q in nk.groupby(["era", "z", "structure", "weekend"]):
        sd = q.pnl.std(ddof=1)
        wk.append({"era": era, "z": z, "structure": st, "hold": w, "weeks": len(q), "Rs/week/lot": q.pnl.mean(),
                   "t": q.pnl.mean() / (sd / np.sqrt(len(q))) if sd > 0 else np.nan, "win %": (q.pnl > 0).mean() * 100,
                   "worst week Rs": q.pnl.min()})
    say(rep, "In the Thursday era, k = 1, 2, 3 were Wednesday, Tuesday and Monday entries with no weekend inside the hold (unless a "
             "holiday fell in it), and k = 4, 5 held over the weekend. Since September 2025 expiry is Tuesday, so k = 2 means a Friday "
             "entry held over the weekend: a different trade. Naked cells pooled over k, split by whether the hold spans a weekend or "
             "holiday (calendar days held > trading days held). Rows pool the entry days k, so one expiry week appears several times and the t is overstated: read the direction and the size, not the t:")
    rep.table(pd.DataFrame(wk).set_index(["era", "z", "structure", "hold"]), floatfmt=",.1f")
    say(rep, "What this says: across 2019 to August 2025 the profit came from holds with no weekend inside; holds across a weekend "
             "earned little or nothing at 1.0 and 1.5 sigma, with the largest losses. The Tuesday era has about 57 weeks per k, all in a "
             "calm, generous year for sellers (the same year every cell looks good in), too few to say whether the Friday entry "
             "now pays. Under today's calendar the only weekend-free entry is Monday's close (k = 1).")

    def cell(k, z, st, h):
        return g[(g.k == k) & (g.z == z) & (g.structure == st) & (g.hedged == h)].iloc[0]
    best, plan = cell(2, "2.0 sigma", "strangle", "no"), cell(5, "1.0 sigma", "strangle", "no")
    rep.headline = (
        f"Does selling far out-of-the-money weekly NIFTY options pay after cost on real prices? NOT AS PLANNED; one pattern, "
        f"and today's calendar mostly removes it. The owner's plan, a 1-sigma strangle sold at the start of the week (k = 5): "
        f"Rs {plan['TRAIN Rs/week/lot']:,.0f} a week a lot on TRAIN (t {plan['TRAIN t']:.1f}), Rs {plan['TEST Rs/week/lot']:,.0f} "
        f"on TEST (t {plan['TEST t']:.1f}), worst week Rs {-plan['worst week Rs']:,.0f}, {plan['CAGR risk-managed 2019-26 %']:.1f}% "
        f"a year. What the 120-cell grid found instead: 1.5 to 2 sigma sold with NO WEEKEND inside the hold paid in both halves "
        f"(the 2-sigma strangle 2 days before a Thursday expiry: Rs {best['TRAIN Rs/week/lot']:,.0f} TRAIN, t "
        f"{best['TRAIN t']:.1f}; Rs {best['TEST Rs/week/lot']:,.0f} TEST, t {best['TEST t']:.1f}; "
        f"{best['CAGR risk-managed 2019-26 %']:.0f}% a year at {best['risk lots']} lots, sized in-sample). Since expiry moved to "
        f"Tuesday, only Monday's entry avoids the weekend; the 57 Tuesday-era weeks are too few to grade. Buying a wing cuts "
        f"margin to about a third but gives back half or more of the profit. Margin is assumed, not SPAN.")
    print("\n" + rep.headline)
    rep.save()


if __name__ == "__main__":
    main()
