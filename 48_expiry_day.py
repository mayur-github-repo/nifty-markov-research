"""
Step 48 - the expiry-day short straddle on REAL traded NIFTY option prices, after cost.

WHY THIS FILE EXISTS
File 43, on 240 days of real one-minute option prices, found that nearly all the intraday straddle's profit came on
the 53 weekly EXPIRY days, Rs +1,497 a lot at a t-stat of 1.85, while the other 187 days made almost nothing. Fifty-
three days cannot confirm it. NSE's daily F&O file carries an open, high, low, close and settlement for every option
contract, which gives about 370 expiry days since NIFTY weekly options began in February 2019. This file sells the
straddle at the open on every one of them and holds it to that afternoon's settlement.

ROADMAP ROW 48, AS REGISTERED 2026-09-30 BEFORE ITS DATA WAS READ (printed in the report as written)
| 48 | expiry-day short straddle on REAL traded prices (the one lead from row 43, registered 2026-09-30 before its data
was read) | on each weekly expiry day, sell the at-the-money call and put at that day's traded OPEN and hold to that
day's settlement; strike = the traded strike nearest the index open; payoff = premium collected minus \\|settlement
minus strike\\| | NSE F&O bhavcopy for every weekly expiry day since Feb 2019, about 370 days; the same fetch code as
row 45; ONLY contracts with traded volume | TRAIN Feb 2019 to 2023, TEST 2024 on | The discount broker option cost from
costs.py plus an explicit half-spread assumption | TEST profit per expiry day after cost above zero with t above 2,
AND the worst single day no worse than 20% of capital at the risk-managed size | not run | PROPOSED |

THE RULE (expands row 48; this block is printed in the report as written)
    days       every weekly NIFTY expiry day from file 36's calendar (weekly_expiries, loaded read-only through
               importlib): Thursdays from 2019-02-14 to Aug 2025, Tuesdays from 1 Sep 2025, stepped back to the
               previous trading day on a holiday, up to the last day of data/NIFTY 50_day.csv. A day is kept only
               if NSE's file for that date holds a NIFTY option EXPIRING THAT DATE; otherwise it is dropped and
               counted as "no NIFTY contract expiring that day", so a calendar error cannot hide as illiquidity.
    data       NSE F&O bhavcopy for that date, fetched with file 45's own functions (url_for, download, parse:
               legacy file before 2024-01-02, UDiFF from 2024-01-02, browser User-Agent, cookie step, pauses and
               retries). Kept: every NIFTY option row, traded or not, of the contract expiring that day, appended to
               data/options/nifty_expiry_day_chains.csv. Raw zips are deleted. Resumable: dates in the extract are
               skipped.
    THE TRAP   NSE prints a theoretical price for strikes that did not trade. A strike counts only if BOTH its
               call and its put traded (legacy CONTRACTS > 0, UDiFF TtlTradgVol > 0) and both show an open above 0.
    strike     K0 = the listed strike nearest that day's NIFTY open (data/NIFTY 50_day.csv). K = the traded strike
               nearest the open; ties go to the lower strike. If K is not K0 it is recorded as a nearby strike; if
               no traded strike lies within 100 points of K0 the day is dropped and counted.
    entry      SELL one call and one put at K at their traded daily OPEN (the first trade of the day). One lot of 75.
    payoff     |NIFTY settlement - K|, where settlement = that day's official close in data/NIFTY 50_day.csv (the
               index's final settlement price for expiring options). From 2024 it is checked against NSE's own
               settlement figure in the UDiFF file.
    cost       costs.option_round_trip(premium x 75, payoff x 75, legs=2) at the discount broker, PLUS an ASSUMED half-spread
               of Rs 0.50 per unit per leg per side. Held to settlement, only the entry side is a trade, so the
               spread is 2 legs x 1 side x 0.50 x 75 = Rs 75 a day. Graded WITH the spread; reported without it.
    split      TRAIN 2019-02-14 to 2023-12-31, TEST 2024-01-01 on. TEST decides.
    PASS       TEST profit per expiry day after cost (with the spread) above zero with t above 2 (t on rupees per
               lot per day), AND the worst single day no worse than 20% of capital at the risk-managed size.
    sizing     the test capital; short-straddle margin 13% of notional (0.13 x index open x 75, an assumption, not a SPAN
               run); risk-managed = the most lots whose worst losing run on the whole record stays at or under 20%
               of capital; all-in = the most lots the margin allows. Worst single day in Rs and % at both sizes.
    SENSITIVITY, never the result: the same trade entered at the average of each leg's daily open and close.

KNOWN LIMITS, stated up front
    A daily open is a single first trade, not a quote: on an expiry day it can print far from fair value in the
    first minute, which is why the open-close sensitivity is shown. The bhavcopy holds no bid-ask, so the Rs 0.50
    half-spread is an assumption. The index open that picks the strike is the official open, which can differ from
    where the index stood when each option first traded. costs.option_round_trip charges exchange fees on the
    settlement leg, which is not a trade (a few rupees). For 2019-2023 the legacy file prints 0 as the settlement
    of an expiring option, so there is no in-file check of the settlement index before 2024.

Run:
  .venv/bin/python 48_expiry_day.py               (fetches any missing expiry days, then reports)
  .venv/bin/python 48_expiry_day.py --save
  flags: --fetch-only, --no-fetch, --scratch DIR (where the zips land before they are deleted)

THE SPREAD: each leg pays costs.option_half_spread(its minute, 0 days to expiry) when it is sold, row 62's measured
medians (results/62_real_spread.md); the 09:15 minute was never quoted and keeps Rs 0.50; settlement pays none.

ADDED AFTER THE FIRST RUN, never part of the grade: an independent check of the open print against file 43's real
1-minute bars (data/options/nifty_1y_1min.xlsx) on the expiry days the two sources share. It compares the
bhavcopy open with the 09:15 bar's open and with its close one minute later, at the workbook's own strike, and
carries the first-minute gap over to the test half as a rough percentage of each day's premium.
"""
import argparse
import importlib.util
import textwrap
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.stats import ttest_1samp

import costs
from mclib import CAPITAL, DATA, DD_LIMIT, LOT, ROOT, Report, load_official_daily, of, rs, size_on_capital, worst_run_rs

WRAP = 140
EXTRACT = DATA / "options" / "nifty_expiry_day_chains.csv"
SCRATCH = "scratch/nse_fo_bhav"
MAX_DIST = 100
# THE SPREAD: costs.option_half_spread at the minute each leg trades (row 62); every day here is an expiry day (0 days to
# expiry). The entry is the 09:15 first trade; held to settlement, only the entry is a trade.
OPEN_MINUTE, CLOSE_MINUTE = "09:15", "15:29"
SIDES = 1                   # held to settlement: only the entry is a trade


def entry_spread(minute: str) -> float:
    """Rupees a day of spread for the straddle sold in that minute of an expiry day: 2 legs x 1 side x 75 units."""
    return 2 * SIDES * costs.option_half_spread(minute, 0) * LOT
MARGIN_PCT = 13.0
TEST_FROM = pd.Timestamp("2024-01-01")
OK = ("exact strike", "nearby strike")
XLSX = DATA / "options" / "nifty_1y_1min.xlsx"


def say(rep, text):
    lines = textwrap.wrap(text, WRAP)
    if len(lines) > 4:
        print(f"[style] paragraph of {len(lines)} lines: {text[:60]}...")
    rep.text("\n".join(lines))


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ----------------------------------------------------------------------------- fetch (file 45's functions)
def fetch_missing(f45, days: list, scratch: Path):
    have = set()
    if EXTRACT.exists():
        have = set(pd.read_csv(EXTRACT, usecols=["date"], parse_dates=["date"])["date"])
    todo = [d for d in days if d not in have]
    print(f"[fetch] {len(have)} expiry days already in the extract, {len(todo)} to fetch")
    if not todo:
        return []
    scratch.mkdir(parents=True, exist_ok=True)
    sess = requests.Session()
    sess.headers.update({"User-Agent": f45.UA, "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9",
                         "Referer": "https://www.nseindia.com/"})
    try:
        sess.get("https://www.nseindia.com", timeout=20)
    except Exception:
        pass
    failed = []
    for i, d in enumerate(todo, 1):
        time.sleep(f45.PAUSE)
        raw, source = f45.download(sess, d, scratch)
        if raw is None:
            failed.append((d, source))
            print(f"[fetch] {d.date()} FAILED ({source})")
            continue
        chain = f45.parse(raw, d, source)
        keep = chain[chain["expiry"] == d].drop_duplicates(["date", "expiry", "strike", "type"]).copy()
        if keep.empty:                   # no NIFTY contract expires on this date: keep one marker row so the
            later = sorted(e for e in chain["expiry"].unique() if e >= d)      # date is not fetched again
            keep = pd.DataFrame([{c: np.nan for c in f45.COLS}])
            keep["date"], keep["expiry"], keep["type"], keep["source"] = d, (later[0] if later else pd.NaT), "NONE", source
            print(f"[fetch] {d.date()} no NIFTY option expires this date (next expiry {keep['expiry'].iloc[0]})")
        keep["strike"] = keep["strike"].round(0)
        keep["fetched"] = pd.Timestamp.today().strftime("%Y-%m-%d")
        keep[f45.COLS].to_csv(EXTRACT, mode="a", header=not EXTRACT.exists(), index=False, date_format="%Y-%m-%d")
        if i % 25 == 0 or i == len(todo):
            print(f"[fetch] {i}/{len(todo)} done, last {d.date()} ({source}, {len(keep)} rows)", flush=True)
    return failed




def expiry_days(f36, daily):
    return list(f36.weekly_expiries(daily.index)["expiry"])


# ----------------------------------------------------------------------------- pricing
def price_days(days, daily: pd.DataFrame, chains: pd.DataFrame) -> tuple:
    by_date = {d: g for d, g in chains.groupby("date")}
    rows = []
    for d in days:
        base = {"date": d, "S_open": daily.loc[d, "open"], "S_set": daily.loc[d, "close"],
                "S_high": daily.loc[d, "high"], "S_low": daily.loc[d, "low"]}
        g = by_date.get(d)
        if g is None:
            rows.append({**base, "status": "dropped: NSE's file for the day could not be fetched"})
            continue
        g = g[g["type"].isin(["CE", "PE"])]
        if g.empty:
            rows.append({**base, "status": "dropped: no NIFTY contract expiring that day"})
            continue
        ce = g[g["type"] == "CE"].set_index("strike")
        pe = g[g["type"] == "PE"].set_index("strike")
        both = sorted(ce.index.intersection(pe.index))
        k0 = min(both, key=lambda k: (abs(k - base["S_open"]), k))
        traded = [k for k in both if ce.loc[k, "contracts"] > 0 and pe.loc[k, "contracts"] > 0
                  and ce.loc[k, "open"] > 0 and pe.loc[k, "open"] > 0]
        if not traded:
            rows.append({**base, "status": "dropped: no traded strike within 100 points", "K0": k0})
            continue
        k = min(traded, key=lambda x: (abs(x - base["S_open"]), x))
        dist = abs(k - k0)
        if dist > MAX_DIST:
            rows.append({**base, "status": "dropped: no traded strike within 100 points", "K0": k0, "dist": dist})
            continue
        rows.append({**base, "status": OK[0] if dist == 0 else OK[1], "K0": k0, "K": k, "dist": dist,
                     "ce_open": ce.loc[k, "open"], "pe_open": pe.loc[k, "open"],
                     "ce_close": ce.loc[k, "close"], "pe_close": pe.loc[k, "close"],
                     "ce_high": ce.loc[k, "high"], "pe_high": pe.loc[k, "high"],
                     "ce_contracts": ce.loc[k, "contracts"], "pe_contracts": pe.loc[k, "contracts"],
                     "nse_settle": ce.loc[k, "settle"] if ce.loc[k, "source"] == "udiff" else np.nan,
                     "source": ce.loc[k, "source"], "n_strikes": len(both), "n_traded": len(traded)})
    w = pd.DataFrame(rows).set_index("date")
    p = w[w["status"].isin(OK)].copy()
    p["prem"] = p["ce_open"] + p["pe_open"]
    p["prem_avg"] = (p["ce_open"] + p["ce_close"]) / 2 + (p["pe_open"] + p["pe_close"]) / 2
    p["payoff"] = (p["S_set"] - p["K"]).abs()
    p["synthetic"] = p["K"] + p["ce_open"] - p["pe_open"]         # index implied by the two open prints
    # the open entry pays the 09:15 minute's half-spread; the open-close average pays the average of that minute's and
    # the closing minute's, as its price is the average of the two prints
    spread = {"open": entry_spread(OPEN_MINUTE), "avg": (entry_spread(OPEN_MINUTE) + entry_spread(CLOSE_MINUTE)) / 2}
    for tag, col in (("open", "prem"), ("avg", "prem_avg")):
        pin, pout = p[col] * LOT, p["payoff"] * LOT
        p[f"cost_{tag}"] = [costs.option_round_trip(a, b, legs=2) for a, b in zip(pin, pout)]
        p[f"nospread_{tag}"] = pin - pout - p[f"cost_{tag}"]
        p[f"net_{tag}"] = p[f"nospread_{tag}"] - spread[tag]
    return w, p


def tstat(x):
    x = np.asarray(x, float)
    return float(ttest_1samp(x, 0.0).statistic) if len(x) > 1 else np.nan


def months_spanned(idx) -> int:
    return (idx.max().year - idx.min().year) * 12 + idx.max().month - idx.min().month + 1


def stats(x: pd.Series) -> dict:
    return {"n": len(x), "mean": x.mean(), "t": tstat(x), "win": int((x > 0).sum()), "total": x.sum(),
            "worst": x.min(), "worst_date": x.idxmin(), "best": x.max(), "run": worst_run_rs(x.values),
            "per_month_1lot": x.sum() / months_spanned(x.index)}


# ----------------------------------------------------------------------------- the open-print check (after the run)
def minute_check(chains: pd.DataFrame) -> dict:
    """On each expiry day in file 43's workbook: the bhavcopy open of the workbook's own strike against that strike's
    09:15 and 09:16 one-minute bars. Straddle = call + put."""
    if not XLSX.exists():
        return {}
    opt = pd.read_excel(XLSX, sheet_name="ATM_Options_1min")
    opt["Date"] = pd.to_datetime(opt["Date"])
    e = opt[opt["Date"] == pd.to_datetime(opt["Expiry"])]
    ch = chains[chains["type"].isin(["CE", "PE"])].set_index(["date", "strike", "type"])["open"]
    rows = []
    for (dt, k), g in e.groupby(["Date", "Strike"]):
        b = g.set_index(["Type", "Time"])
        try:
            bh = ch[(dt, float(k), "CE")] + ch[(dt, float(k), "PE")]
            bar = {f"{c}{t[3:5]}": b.loc[("CE", t), c.title()] + b.loc[("PE", t), c.title()]
                   for c in ("open", "close") for t in ("09:15:00", "09:16:00")}
        except KeyError:
            continue
        rows.append({"date": dt, "bh": bh, **bar})
    if not rows:
        return {}
    c = pd.DataFrame(rows).groupby("date").first()
    first = e[e["Time"] == "09:15:00"]
    pos = (first["Open"] - first["Low"]) / (first["High"] - first["Low"])
    vol = first.groupby(["Date", "Strike"])["Volume"].min()
    g15, g16 = c["bh"] - c["close15"], c["bh"] - c["close16"]
    return {"n": len(c), "first": c.index.min(), "last": c.index.max(),
            "match": int(np.isclose(c["bh"], c["open15"], atol=0.051).sum()),
            "g15": g15.mean(), "g15_pct": g15.mean() / c["bh"].mean() * 100, "g15_pos": int((g15 > 0).sum()), "g15_t": tstat(g15),
            "g16": g16.mean(), "g16_pct": g16.mean() / c["bh"].mean() * 100, "g16_pos": int((g16 > 0).sum()),
            "pos_med": float(pos.median()), "open_is_high": float(np.isclose(first["Open"], first["High"]).mean() * 100),
            "vol_med": float(vol.median())}


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--fetch-only", action="store_true")
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--scratch", default=SCRATCH)
    a = ap.parse_args()
    f36, f45 = load("f36", "36_short_vol_rescore.py"), load("f45", "45_real_price_check.py")
    daily = load_official_daily("2019-01-01")
    days = expiry_days(f36, daily)
    failed = [] if a.no_fetch else fetch_missing(f45, days, Path(a.scratch))
    if failed:
        print(f"[fetch] {len(failed)} dates not fetched this run; run again to retry: "
              + ", ".join(f"{d.date()} ({why})" for d, why in failed[:10]))
    if a.fetch_only:
        return

    chains = pd.read_csv(EXTRACT, parse_dates=["date", "expiry", "fetched"])
    w, p = price_days(days, daily, chains)
    T, TR = p[p.index >= TEST_FROM], p[p.index < TEST_FROM]
    S = {(lab, tag): stats(sub[tag]) for lab, sub in (("test", T), ("train", TR), ("full", p))
         for tag in ("net_open", "nospread_open", "net_avg")}
    st, stn, sta = S[("test", "net_open")], S[("test", "nospread_open")], S[("test", "net_avg")]
    sr, sf = S[("train", "net_open")], S[("full", "net_open")]
    margin = MARGIN_PCT / 100 * T["S_open"].mean() * LOT
    sz = size_on_capital(T["net_open"], margin, record_rs=p["net_open"])
    worst_full = sf["worst"]
    worst_risk_pct = -worst_full * sz["risk_lots"] / CAPITAL * 100
    gate_t = bool(st["mean"] > 0 and st["t"] > 2)
    gate_day = bool(sz["fits_limit"] and worst_risk_pct <= DD_LIMIT * 100)
    gate = gate_t and gate_day
    fails = []
    if not st["mean"] > 0:
        fails.append("the average test expiry day is not a profit")
    if not st["t"] > 2:
        fails.append(f"the t-stat is {st['t']:.2f}, not above 2")
    if not gate_day:
        fails.append(f"the worst single day is {worst_risk_pct:.0f}% of capital at the risk-managed size")
    month_rs = st["per_month_1lot"] * sz["risk_lots"]
    mc = minute_check(chains)
    carry = {}
    for tag, minute in (("g15", "09:15"), ("g16", "09:16")):
        if mc:        # sold at that minute's close instead: the first-minute fall off the premium, and that minute's spread
            x = T["nospread_open"] - mc[f"{tag}_pct"] / 100 * T["prem"] * LOT - entry_spread(minute)
            xf = p["nospread_open"] - mc[f"{tag}_pct"] / 100 * p["prem"] * LOT - entry_spread(minute)
            carry[tag] = {"mean": x.mean(), "t": tstat(x), "full_mean": xf.mean(), "full_t": tstat(xf)}
    spread_rs = entry_spread(OPEN_MINUTE)

    rep = Report("48_expiry_day", "Step 48 - the expiry-day short straddle on real traded option prices, after cost", a.save)
    verb = "earns" if month_rs >= 0 else "loses"
    luck = "" if gate or month_rs < 0 else f", not proven at t {st['t']:.2f}"
    L = sz["risk_lots"]
    rep.headline = (f"Does selling the straddle on expiry day make money on REAL prices, after cost? {'YES' if gate else 'NO'}. "
                    f"It {verb} about Rs {abs(month_rs):,.0f} a month on the test capital at {L} lot{'s' if L != 1 else ''}{luck}; "
                    f"worst day Rs {-worst_full * L:,.0f} ({worst_risk_pct:.0f}%), worst run Rs {sz['risk_dd']:,.0f} "
                    f"({sz['risk_dd_pct']:.0f}%).")
    if mc:
        c15 = carry["g15"]
        rep.headline += ("\n\n" + "\n".join(textwrap.wrap(
            f"But that is at each day's first traded print. On the {mc['n']} expiry days with one-minute prices the straddle was "
            f"{mc['g15_pct']:.1f}% cheaper one minute later; carried over, the test half would keep about Rs {c15['mean']:+,.0f} "
            f"a lot a day at t {c15['t']:.2f}, which is {'still above' if c15['t'] > 2 else 'not'} proof. "
            f"PASS on the registered rule, NOT CONFIRMED as a tradeable edge.", WRAP)))
    print("\n" + rep.headline)

    # ------------------------------------------------------------------ the three paragraphs
    say(rep, f"What was tested. On {len(p)} weekly expiry days since February 2019 (the day that week's options stop trading and "
             f"are paid out in cash), sell one at-the-money NIFTY call and one put (the strike nearest the index) at the first price "
             f"each traded that morning, and hold both to settlement (NSE's official closing level of the index that afternoon, "
             f"which fixes the payout). This pair is a short straddle: you keep both premiums and pay out how far the index finished "
             f"from the strike. Prices are NSE's real traded prices, not a formula.")
    say(rep, f"What happened. After the discount broker's charges and Rs {spread_rs:.0f} a day of bid-ask spread, the test half "
             f"(2024 on, {st['n']} days) made Rs {st['mean']:+,.0f} a lot per expiry day, positive on {of(st['win'], st['n'])}, at a "
             f"t-stat of {st['t']:.2f} (the average divided by its luck-wobble; above 2 is hard to get by chance). The train half "
             f"(2019-2023, {sr['n']} days) made Rs {sr['mean']:+,.0f} at t {sr['t']:.2f}. The gate is {'met' if gate else 'not met'}.")
    share = st["mean"] / (T["prem"].mean() * LOT) * 100
    say(rep, f"What it means. The seller collected about Rs {T['prem'].mean() * LOT:,.0f} a lot of premium on a test expiry morning and "
             f"kept {share:.0f}% of it after cost on average. The worst day on record, {sf['worst_date'].date()}, lost Rs "
             f"{-worst_full:,.0f} a lot, {-worst_full / (p.loc[sf['worst_date'], 'prem'] * LOT):.1f} times the premium collected "
             f"that morning.")
    if mc:
        say(rep, f"The catch. The entry price is each option's first trade of the day. On the {mc['n']} expiry days where one-minute "
                 f"prices exist, that first trade was {mc['g15_pct']:.1f}% above where the straddle stood one minute later, lower "
                 f"on {mc['g15_pos']} of {mc['n']} days. If that holds across the record, most of the profit is the first sixty "
                 f"seconds, which a retail order may not catch.")

    # ------------------------------------------------------------------ the rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    doc = __doc__
    rep.text("```\n" + doc[doc.index("ROADMAP ROW 48"):doc.index("Run:")].rstrip() + "\n```")

    # ------------------------------------------------------------------ coverage
    rep.h("The data, and which expiry days it covers", 2)
    fetched = chains["fetched"]
    real = chains[chains["type"].isin(["CE", "PE"])]
    say(rep, f"Source: NSE F&O bhavcopy (NSE's official end-of-day file, one row per contract) on nsearchives.nseindia.com, the "
             f"legacy file before 2024-01-02 and the UDiFF file after, fetched with file 45's own code on {fetched.min().date()}"
             + (f" to {fetched.max().date()}" if fetched.max() != fetched.min() else "") + ".")
    say(rep, f"Kept: data/options/nifty_expiry_day_chains.csv, {len(real):,} contract rows ({EXTRACT.stat().st_size / 1e6:.1f} MB) of "
             f"the NIFTY options expiring on each date. Of those rows, {(real['contracts'] > 0).sum():,} of {len(real):,} "
             f"({(real['contracts'] > 0).mean() * 100:.0f}%) traded that day; the rest carry NSE's theoretical price and are never used.")
    say(rep, "One row is one outcome for a scheduled weekly expiry day: priced at the strike nearest the index open, priced at a "
             "nearby traded strike, or dropped and why.")
    counts = w["status"].value_counts()
    order = [OK[0], OK[1], "dropped: no traded strike within 100 points", "dropped: no NIFTY contract expiring that day",
             "dropped: NSE's file for the day could not be fetched"]
    labels = {OK[0]: "priced at the strike nearest the index open", OK[1]: "priced at a nearby traded strike (within 100 points)"}
    ct = pd.DataFrame([{"outcome": labels.get(o, o), "expiry days": int(counts.get(o, 0))} for o in order]
                      + [{"outcome": "scheduled weekly expiry days in all", "expiry days": len(w)}]).set_index("outcome")
    ct["share"] = [f"{v / len(w) * 100:.0f}%" for v in ct["expiry days"]]
    rep.table(ct, floatfmt="g")
    dropped = w[~w["status"].isin(OK)]
    why = ", ".join(f"{d.date()} ({st_.split(': ', 1)[-1]})" for d, st_ in dropped["status"].items())
    say(rep, f"What this table says: {of(len(p), len(w))} expiry days carry a real traded price for both legs"
             + (f"; the {len(dropped)} dropped are {why}." if 0 < len(dropped) <= 6
                else f"; {len(dropped)} are dropped." if len(dropped) else ", and none is dropped."))
    ud = p[p["source"] == "udiff"]
    if len(ud):
        n_match = int(np.isclose(ud["nse_settle"], ud["S_set"], atol=0.051).sum())
        gap = (ud["nse_settle"] - ud["S_set"]).abs()
        say(rep, f"Settlement check: on the {len(ud)} days since 2024, NSE's own settlement figure matches the daily file's official "
                 f"close on {of(n_match, len(ud))}" + ("." if n_match == len(ud) else
                 f"; the largest gap is {gap.max():.2f} points on {gap.idxmax().date()}."))
    syn = (p["synthetic"] - p["S_open"]).abs()
    say(rep, f"How clean are the open prints? The call and put opens together imply an index level (strike plus call minus put). It "
             f"sat a median {syn.median():.0f} points from the official index open, and more than 25 points away on "
             f"{of((syn > 25).sum(), len(p))} days, so on those mornings the two legs did not first trade at the same moment.")

    # ------------------------------------------------------------------ the money
    rep.h("The money, one lot, after the discount broker's charges and the spread", 2)
    say(rep, f"One row is one half of the record, or all of it. Every figure is after the exact the discount broker charge on that day's real "
             f"premium plus Rs {spread_rs:.0f} a day of spread. A losing run (a drawdown) is the largest fall from a high "
             f"point of the running total to a later low.")

    def money(label, s):
        return {"which days": label, "expiry days": s["n"], "days that made money": of(s["win"], s["n"]),
                "profit per expiry day, Rs": rs(s["mean"]), "t-stat": f"{s['t']:+.2f}", "total, Rs": rs(s["total"]),
                "worst single day, Rs": rs(s["worst"]), "worst losing run, Rs": f"-{s['run']:,.0f}"}
    rep.table(pd.DataFrame([money("TEST, 2024 on (decides)", st), money("TRAIN, Feb 2019 to 2023", sr),
                            money("everything since Feb 2019", sf)]).set_index("which days"), floatfmt="g")
    same = np.sign(st["mean"]) == np.sign(sr["mean"])
    say(rep, f"What this table says: the test half averages Rs {st['mean']:+,.0f} a day at t {st['t']:.2f} and the train half "
             f"Rs {sr['mean']:+,.0f} at t {sr['t']:.2f}, so the two halves {'point the same way' if same else 'point opposite ways'}; "
             f"all {sf['n']} days together give Rs {sf['mean']:+,.0f} at t {sf['t']:.2f}.")
    say(rep, f"The spread. The Rs {spread_rs:.0f} a day is the bid-ask half-spread (half the gap between the best buying and selling "
             f"quotes) of Rs {costs.option_half_spread(OPEN_MINUTE, 0):.2f} a unit on each leg in the 09:15 minute: row 62 measured "
             f"every later minute from NSE's quotes, but no quote covers this one, so costs.py keeps a cautious figure there. "
             f"Settlement is not a trade and pays none.")

    # ------------------------------------------------------------------ year by year
    rep.h("Year by year", 2)
    say(rep, "One row is one calendar year of expiry days: the average premium collected at the open, what the trade kept after cost, "
             "and its worst day. Years before 2024 are the train half.")
    yrows = []
    for y, e in p.groupby(p.index.year):
        yrows.append({"year": y, "expiry days": len(e), "premium collected per day, Rs": f"{e['prem'].mean() * LOT:,.0f}",
                      "profit per expiry day, Rs": rs(e["net_open"].mean()), "total for the year, Rs": rs(e["net_open"].sum()),
                      "days that made money": of((e["net_open"] > 0).sum(), len(e)), "worst single day, Rs": rs(e["net_open"].min())})
    rep.table(pd.DataFrame(yrows).set_index("year"), floatfmt="g")
    gy = p.groupby(p.index.year)["net_open"].sum()
    say(rep, f"What this table says: {int((gy > 0).sum())} of {len(gy)} years finished positive after cost; the best was "
             f"{gy.idxmax()} (Rs {gy.max():+,.0f}) and the worst {gy.idxmin()} (Rs {gy.min():+,.0f}).")

    # ------------------------------------------------------------------ worst days
    rep.h("The worst expiry days", 2)
    say(rep, "One row is one of the five worst days on record for one lot: where the index opened and settled, the premium collected at "
             "the open, and the loss after cost.")
    wd = p.nsmallest(5, "net_open")
    wt = pd.DataFrame({"index open": wd["S_open"].map(lambda v: f"{v:,.0f}"), "settlement": wd["S_set"].map(lambda v: f"{v:,.0f}"),
                       "strike sold": wd["K"].map(lambda v: f"{v:,.0f}"),
                       "premium collected, Rs": (wd["prem"] * LOT).map(lambda v: f"{v:,.0f}"),
                       "paid out at settlement, Rs": (wd["payoff"] * LOT).map(lambda v: f"{v:,.0f}"),
                       "loss after cost, Rs": wd["net_open"].map(rs),
                       "loss, in multiples of the premium": (-wd["net_open"] / (wd["prem"] * LOT)).map(lambda v: f"{v:.1f}")})
    wt.index = wt.index.strftime("%Y-%m-%d")
    wt.index.name = "expiry day"
    rep.table(wt, floatfmt="g")
    say(rep, f"What this table says: the worst day paid out {wt['loss, in multiples of the premium'].iloc[0]} times what it collected; "
             f"{int((wd.index >= TEST_FROM).sum())} of the five fall in the test half.")

    # ------------------------------------------------------------------ sensitivity
    rep.h("A sensitivity, not the result: entering at the average of the open and the close", 2)
    sra = S[("train", "net_avg")]
    say(rep, f"A contract's daily open is its first trade, which on an expiry morning can be thin and away from fair value. Entered "
             f"instead at the average of each leg's open and close (paying the average of those two minutes' half-spreads), the "
             f"test half makes Rs {sta['mean']:+,.0f} a day at t {sta['t']:.2f} "
             f"(train Rs {sra['mean']:+,.0f}, t {sra['t']:.2f}), against Rs {st['mean']:+,.0f} at t {st['t']:.2f} at the open.")
    close_gap = ((p["ce_close"] + p["pe_close"] - p["payoff"]) * LOT).abs().median()
    ratio = sta["mean"] / st["mean"] if st["mean"] else np.nan
    say(rep, f"This is close to mechanical on an expiry day, not an independent check: by the close the out-of-the-money leg is near "
             f"zero and the other near its payout (the closing straddle sat within a median Rs {close_gap:,.0f} a lot of the payout), so "
             f"the average roughly halves each day's result without testing the open print itself. Here the test average is "
             f"{ratio:.2f} times the open-entry figure.")

    # ------------------------------------------------------------------ the open-print check
    if mc:
        rep.h("An independent check of the open print, from one year of minute prices (added after the run)", 2)
        say(rep, f"This check was not in the registered rule; it was added once the result was seen, and it does not change the grade. "
                 f"File 43's workbook holds real one-minute bars for the at-the-money strike, and {mc['n']} expiry days from "
                 f"{mc['first'].date()} to {mc['last'].date()} overlap this file, compared at the workbook's own strike.")
        say(rep, "One row is one entry price for the same straddle on those days: NSE's daily open, and where the one-minute bars "
                 "stood one and two minutes into the session. The gap is the daily open minus that price.")
        mt2 = pd.DataFrame([
            {"entry price": "NSE daily open (this file's entry)", "days": mc["n"], "gap to the daily open, points": "0.0",
             "gap, % of premium": "0.0", "days the daily open was higher": "-", "test half, Rs a lot a day": rs(st["mean"]),
             "test half, t-stat": f"{st['t']:.2f}"},
            {"entry price": "close of the 09:15 minute", "days": mc["n"], "gap to the daily open, points": f"{mc['g15']:+.1f}",
             "gap, % of premium": f"{mc['g15_pct']:.1f}", "days the daily open was higher": of(mc["g15_pos"], mc["n"]),
             "test half, Rs a lot a day": rs(carry["g15"]["mean"]), "test half, t-stat": f"{carry['g15']['t']:.2f}"},
            {"entry price": "close of the 09:16 minute", "days": mc["n"], "gap to the daily open, points": f"{mc['g16']:+.1f}",
             "gap, % of premium": f"{mc['g16_pct']:.1f}", "days the daily open was higher": of(mc["g16_pos"], mc["n"]),
             "test half, Rs a lot a day": rs(carry["g16"]["mean"]), "test half, t-stat": f"{carry['g16']['t']:.2f}"},
        ]).set_index("entry price")
        rep.table(mt2, floatfmt="g")
        say(rep, f"What this table says: NSE's daily open equals the 09:15 bar's first trade on {of(mc['match'], mc['n'])} days, so it "
                 f"is the opening tick. One minute later the straddle was {mc['g15_pct']:.1f}% cheaper (t {mc['g15_t']:.2f} on the gap). "
                 f"Taking that percentage off each test day's premium leaves Rs {carry['g15']['mean']:+,.0f} a day at "
                 f"t {carry['g15']['t']:.2f}.")
        say(rep, f"How to read it. The carry-over is rough: {mc['n']} days from one year applied to {st['n']} test days, not evidence. "
                 f"The opening tick is not a freak print: that minute trades a median {mc['vol_med'] / 1e6:.1f} million units per leg, "
                 f"and the open sits a median {mc['pos_med'] * 100:.0f}% of the way up the minute's range (it is the minute's high on "
                 f"{mc['open_is_high']:.0f}% of legs). So a sell order resting at 09:15:00 may fill near it; one sent seconds late does not.")

    # ------------------------------------------------------------------ sizing
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One row is a position size. Margin is assumed at {MARGIN_PCT:.0f}% of the contract value (index x {LOT}), about "
             f"Rs {margin:,.0f} a lot at test-period levels. Risk-managed is the most lots whose worst losing run since 2019 stays at "
             f"or under {DD_LIMIT * 100:.0f}% of capital; all-in is the most the margin allows. Profit is the test-half monthly average.")
    srows = []
    for label, n in (("risk-managed", sz["risk_lots"]), ("all-in", sz["all_in_lots"])):
        srows.append({"size": label, "lots": n, "margin needed, Rs": f"{margin * n:,.0f}",
                      "profit per month, Rs": rs(st["per_month_1lot"] * n),
                      "worst single day, Rs": f"-{-worst_full * n:,.0f}",
                      "worst single day, % of capital": f"{-worst_full * n / CAPITAL * 100:.1f}",
                      "worst losing run, Rs": f"-{sz['dd_per_lot'] * n:,.0f}",
                      "worst losing run, % of capital": f"{sz['dd_per_lot'] * n / CAPITAL * 100:.0f}"})
    rep.table(pd.DataFrame(srows).set_index("size"), floatfmt="g")
    note = "" if sz["fits_limit"] else " Even one lot breaks the 20% limit, so the risk-managed row is shown at one lot."
    if sz["risk_lots"] == sz["all_in_lots"]:
        note += " The margin, not the loss limit, caps the size here, so the two rows are the same."
    say(rep, f"What this table says: at {L} lot{'s' if L != 1 else ''} the worst single day on record costs {worst_risk_pct:.1f}% of "
             f"capital and the worst run {sz['risk_dd_pct']:.0f}%; all-in at {sz['all_in_lots']} lots the same day costs "
             f"{-worst_full * sz['all_in_lots'] / CAPITAL * 100:.0f}% and the run {sz['all_in_dd_pct']:.0f}%.{note}")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    say(rep, f"{'PASS' if gate else 'FAIL'}. Row 48 needs, on its {st['n']} test expiry days, a profit after cost and spread with a "
             f"t-stat above 2, and a worst single day no worse than 20% of capital at the risk-managed size. The test day averages "
             f"Rs {st['mean']:+,.0f} a lot at t {st['t']:.2f}, and the worst day is {worst_risk_pct:.1f}% of capital at {L} "
             f"lot{'s' if L != 1 else ''}" + ("; both parts hold." if gate else f"; it fails because {' and '.join(fails)}."))
    if mc and gate:
        say(rep, f"NOT CONFIRMED as a tradeable edge. The entry is the day's opening tick, and the only independent minute-level check "
                 f"says the straddle was {mc['g15_pct']:.1f}% cheaper one minute later, which carried over leaves Rs "
                 f"{carry['g15']['mean']:+,.0f} a day at t {carry['g15']['t']:.2f}. The honest status is the one row 36 carried: UNCONFIRMED.")
    say(rep, "What no table here prices: the real spread inside the 09:15 minute on an expiry morning, which no quote has measured "
             "(it is charged at a cautious Rs 0.50 a unit), and the tail. A short straddle's loss has no ceiling, and one violent "
             "afternoon can undo months of small wins.")

    rep.h("The three things to take away", 2)
    if not gate:
        t3_end = "The project still has no confirmed strategy."
    elif mc:
        t3_end = (f"And the price is the opening tick: one minute later the straddle was {mc['g15_pct']:.1f}% cheaper, so the rule "
                  f"passes its gate on a price not yet shown to be fillable. The next test is the first-minute fill.")
    else:
        t3_end = "The project now has a confirmed strategy."
    say(rep, f"1. {'PASS' if gate else 'FAIL'}. Sold at the open and held to settlement on {sf['n']} real expiry days, the "
             f"straddle made Rs {st['mean']:+,.0f} a lot a day after cost on the test half at t {st['t']:.2f}, and "
             f"Rs {sf['mean']:+,.0f} at t {sf['t']:.2f} since 2019, positive in {int((gy > 0).sum())} of {len(gy)} years.")
    say(rep, f"2. The halves {'agree in direction' if same else 'disagree'}: train Rs {sr['mean']:+,.0f} (t {sr['t']:.2f}), test "
             f"Rs {st['mean']:+,.0f} (t {st['t']:.2f}). Entering at the open-close average gives Rs {sta['mean']:+,.0f} on "
             f"test, a mechanical halving, not a second opinion.")
    say(rep, f"3. The tail is the price of the premium: the worst day lost Rs {-worst_full:,.0f} a lot, "
             f"{-worst_full / (p.loc[sf['worst_date'], 'prem'] * LOT):.1f} times its premium, and the worst run Rs {sf['run']:,.0f}. "
             + t3_end)
    rep.save()


if __name__ == "__main__":
    main()
