"""
Step 45 - file 36's weekly short straddle re-priced on REAL traded NIFTY option prices, after cost.

WHY THIS FILE EXISTS
File 36, the weekly at-the-money short straddle, is the only strategy in this project that passed its gate: about
Rs 3,636 a lot a week after cost on its 124 test weeks, t-stat 2.33. But the premium it SELLS came from the
Black-Scholes formula fed with India VIX, never from a traded price. File 43 then found, on 240 days of real
1-minute prices, that the formula overstates the at-the-money premium by about 11% at three or more trading days
to expiry, which is file 36's zone. A rough carry-over cut file 36 to about Rs 1,147 a week at t 0.74. File 36
holds to expiry, so its payoff |settlement - strike| never involved the formula; only the ENTRY premium did. This
file replaces that one number with the traded close from NSE's official daily F&O file on every week file 36
traded, and re-grades file 36 on its own gate.

THE RULE (roadmap row 45, weekly half; this block is printed in the report as written)
    weeks      exactly file 36's weekly trades, built by file 36's own functions (weekly_expiries, build_trades,
               add_costs, stats), loaded read-only through importlib: entry at the close of the first trading day
               after a weekly expiry, strike = the index close rounded to the nearest 50, one call + one put, one lot
               of 75, held to the next weekly expiry. The 3 weeks file 36 skipped for a missing India VIX print stay
               skipped. No rule of file 36 is changed.
    data       the NSE F&O bhavcopy (NSE's official end-of-day file, one row per contract) for each entry date.
               Before 2024-01-02 the legacy file, from 2024-01-02 the UDiFF file (URL patterns in the report).
               Kept: NIFTY index options only (OPTIDX / IDO), every strike, calls and puts, for the nearest expiry
               after the entry date and for file 36's own expiry if that differs. Saved to
               data/options/nifty_weekly_entry_chains.csv; the raw zips are deleted.
    contract   the NIFTY option expiring soonest after the entry date (the traded weekly). If its expiry is not
               file 36's exit date, the week is kept, file 36's payoff date is kept, and the week is counted.
    THE TRAP   NSE prints a theoretical close for strikes that did not trade. A strike counts only if BOTH its call
               and its put traded that day (legacy CONTRACTS > 0, UDiFF TtlTradgVol > 0). If file 36's strike did
               not trade, the nearest strike that did is used for BOTH the premium and the payoff (the straddle
               that could actually have been sold); ties go to the strike nearer the index. None within 100
               points: the week is dropped and counted.
    entry      the REAL premium = call CLOSE + put CLOSE at that strike, since file 36 enters at the close. The
               settlement price (NSE's end-of-day mark) is reported only as a check.
    payoff     |file 36's settlement index - strike|, unchanged (at the traded strike, if a nearby one was used).
    cost       costs.option_round_trip(real premium x 75, payoff x 75, legs=2) at the discount broker, per week: the exit
               "premium" of an option held to expiry is its settlement value. One cost, after cost only.
    PASS       file 36's own gate on its TEST half (entries from 2024-01-01): mean profit after cost > 0 with
               t > 2 (t on file 36's basis, profit as a percent of the index), AND the worst losing run under 24
               months of average profit. If it fails, file 36's PASS is withdrawn.
    sizing     the test capital; short-straddle margin 13% of notional (0.13 x index x 75, an assumption, not a SPAN run);
               risk-managed = the most lots whose worst run on the whole weekly record stays at or under 20%.
    SECONDARY, never evidence: file 36's formula premium on the same weeks at the same strike, charged the same
               cost, so the only difference between the two rows is the premium.

KNOWN LIMITS, stated up front
    A daily close is not a fill: there is no bid-ask in the bhavcopy. costs.option_round_trip is the statutory
    charge only, a little lower than file 36's 0.39% of premium, which included a half-spread; it also charges
    exchange fees on the expiry settlement, which is not a trade. Net, the cost is within a few tens of rupees a
    week of the truth, either way. The index close file 36 settles on is its own daily file's.

Run:
  .venv/bin/python 45_real_price_check.py               (fetches any missing entry dates, then reports)
  .venv/bin/python 45_real_price_check.py --save
  flags: --fetch-only, --no-fetch, --scratch DIR (where the zips land before they are deleted)
"""
import argparse
import importlib.util
import io
import tempfile
import textwrap
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.stats import ttest_1samp

import costs
from mclib import DATA, LOT, ROOT, Report, load_official_daily, of, rs, size_on_capital, sizing_table, worst_run_rs

WRAP = 140
EXTRACT = DATA / "options" / "nifty_weekly_entry_chains.csv"
LEGACY_URL = "https://nsearchives.nseindia.com/content/historical/DERIVATIVES/{Y}/{MON}/fo{DD}{MON}{Y}bhav.csv.zip"
UDIFF_URL = "https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{YMD}_F_0000.csv.zip"
UDIFF_FROM = pd.Timestamp("2024-01-02")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
PAUSE, RETRY_PAUSES = 1.5, (5, 15, 30)
MAX_DIST = 100
COLS = ["date", "expiry", "strike", "type", "open", "high", "low", "close", "settle", "last", "contracts", "oi",
        "underlying", "source", "fetched"]


def say(rep, text):
    lines = textwrap.wrap(text, WRAP)
    if len(lines) > 4:
        print(f"[style] paragraph of {len(lines)} lines: {text[:60]}...")
    rep.text("\n".join(lines))


def load36():
    spec = importlib.util.spec_from_file_location("f36", ROOT / "36_short_vol_rescore.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def file36_weeks(m):
    df = load_official_daily("2008-01-01")
    close = df["close"]
    vix = pd.read_csv(m.VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    vix = vix[vix.notna() & (vix > 0)]
    wexp = m.weekly_expiries(close.index)
    wk, skipped = m.build_trades(close, vix, wexp, entry_after=True)
    wk = m.add_costs(wk, [m.COST], m.MARGIN)
    return wk, skipped, df


# ----------------------------------------------------------------------------- fetch
def url_for(d: pd.Timestamp) -> str:
    if d >= UDIFF_FROM:
        return UDIFF_URL.format(YMD=d.strftime("%Y%m%d"))
    return LEGACY_URL.format(Y=d.strftime("%Y"), MON=d.strftime("%b").upper(), DD=d.strftime("%d"))


def parse(raw: pd.DataFrame, d: pd.Timestamp, source: str) -> pd.DataFrame:
    """Both layouts to one schema: NIFTY index options only."""
    if source == "legacy":
        raw = raw[(raw["INSTRUMENT"].str.strip() == "OPTIDX") & (raw["SYMBOL"].str.strip() == "NIFTY")]
        out = pd.DataFrame({"expiry": pd.to_datetime(raw["EXPIRY_DT"].str.strip(), format="%d-%b-%Y"),
                            "strike": raw["STRIKE_PR"].astype(float), "type": raw["OPTION_TYP"].str.strip(),
                            "open": raw["OPEN"], "high": raw["HIGH"], "low": raw["LOW"], "close": raw["CLOSE"],
                            "settle": raw["SETTLE_PR"], "last": np.nan, "contracts": raw["CONTRACTS"],
                            "oi": raw["OPEN_INT"], "underlying": np.nan})
    else:
        raw = raw[(raw["FinInstrmTp"].str.strip() == "IDO") & (raw["TckrSymb"].str.strip() == "NIFTY")]
        out = pd.DataFrame({"expiry": pd.to_datetime(raw["FininstrmActlXpryDt"]), "strike": raw["StrkPric"].astype(float),
                            "type": raw["OptnTp"].str.strip(), "open": raw["OpnPric"], "high": raw["HghPric"],
                            "low": raw["LwPric"], "close": raw["ClsPric"], "settle": raw["SttlmPric"],
                            "last": raw["LastPric"], "contracts": raw["TtlTradgVol"], "oi": raw["OpnIntrst"],
                            "underlying": raw["UndrlygPric"]})
    out.insert(0, "date", d)
    out["source"] = source
    return out


def keep_needed(chain: pd.DataFrame, d: pd.Timestamp, exit36: pd.Timestamp) -> pd.DataFrame:
    later = sorted(e for e in chain["expiry"].unique() if e > d)
    if not later:
        return chain.iloc[0:0]
    want = {later[0], exit36}
    return chain[chain["expiry"].isin(want)]


def download(sess, d: pd.Timestamp, scratch: Path):
    """Returns (DataFrame of the raw bhavcopy, source) or (None, reason). Three retries with longer pauses."""
    url, source = url_for(d), ("udiff" if d >= UDIFF_FROM else "legacy")
    last = ""
    for attempt, pause in enumerate((0,) + RETRY_PAUSES):
        if pause:
            time.sleep(pause)
        try:
            r = sess.get(url, timeout=45)
            if r.status_code == 200 and r.content[:2] == b"PK":
                zp = scratch / url.rsplit("/", 1)[-1]
                zp.write_bytes(r.content)
                with zipfile.ZipFile(zp) as z:
                    raw = pd.read_csv(z.open(z.namelist()[0]), low_memory=False)
                zp.unlink()
                return raw, source
            last = f"HTTP {r.status_code}"
            if r.status_code == 404 and attempt >= 1:
                break
        except Exception as e:          # network wobble: retry
            last = type(e).__name__
    if source == "legacy":              # jugaad-data builds the same legacy URL; one last try through it
        try:
            from jugaad_data.nse import bhavcopy_fo_save
            f = Path(bhavcopy_fo_save(d.date(), str(scratch)))
            raw = pd.read_csv(f, low_memory=False)
            f.unlink()
            return raw, source
        except Exception as e:
            last += f"; jugaad {type(e).__name__}"
    return None, last


def fetch_missing(wk: pd.DataFrame, scratch: Path):
    have = set()
    if EXTRACT.exists():
        have = set(pd.read_csv(EXTRACT, usecols=["date"], parse_dates=["date"])["date"])
    todo = [(d, r["exit"]) for d, r in wk.iterrows() if d not in have]
    print(f"[fetch] {len(have)} entry dates already in the extract, {len(todo)} to fetch")
    if not todo:
        return []
    scratch.mkdir(parents=True, exist_ok=True)
    sess = requests.Session()
    sess.headers.update({"User-Agent": UA, "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9",
                         "Referer": "https://www.nseindia.com/"})
    try:                                 # cookies, if the home page gives any (it often answers 403; the archive host
        sess.get("https://www.nseindia.com", timeout=20)       # serves without them)
    except Exception:
        pass
    failed = []
    for i, (d, exit36) in enumerate(todo, 1):
        time.sleep(PAUSE)
        raw, source = download(sess, d, scratch)
        if raw is None:
            failed.append((d, source))
            print(f"[fetch] {d.date()} FAILED ({source})")
            continue
        keep = keep_needed(parse(raw, d, source), d, pd.Timestamp(exit36))
        keep = keep.drop_duplicates(["date", "expiry", "strike", "type"])
        keep["strike"] = keep["strike"].round(0).astype(int)
        keep["fetched"] = pd.Timestamp.today().strftime("%Y-%m-%d")
        if keep.empty:
            failed.append((d, "no NIFTY option rows after the entry date"))
            print(f"[fetch] {d.date()} no NIFTY rows kept")
            continue
        keep[COLS].to_csv(EXTRACT, mode="a", header=not EXTRACT.exists(), index=False, date_format="%Y-%m-%d")
        if i % 25 == 0 or i == len(todo):
            print(f"[fetch] {i}/{len(todo)} done, last {d.date()} ({source}, {len(keep)} rows)")
    return failed


# ----------------------------------------------------------------------------- pricing
def price_weeks(m, wk: pd.DataFrame, chains: pd.DataFrame):
    by_date = {d: g for d, g in chains.groupby("date")}
    rows = []
    for d, r in wk.iterrows():
        base = {"entry": d, "exit": r["exit"], "K36": r["K"], "S_in": r["S_in"], "S_out": r["S_out"], "tdays": r["tdays"],
                "vix": r["vix"], "prem36": r["prem"], "payoff36": r["payoff"]}
        g = by_date.get(d)
        if g is None:
            rows.append({**base, "status": "no file for the day"})
            continue
        later = sorted(e for e in g["expiry"].unique() if e > d)
        if not later:
            rows.append({**base, "status": "expiry not in the file"})
            continue
        exp = later[0]
        c = g[g["expiry"] == exp]
        ce = c[c["type"] == "CE"].set_index("strike")
        pe = c[c["type"] == "PE"].set_index("strike")
        both = ce.index.intersection(pe.index)
        traded = [k for k in both if ce.loc[k, "contracts"] > 0 and pe.loc[k, "contracts"] > 0]
        exact_listed = r["K"] in both
        if not traded:
            rows.append({**base, "status": "no traded strike within 100", "expiry": exp})
            continue
        k = min(traded, key=lambda x: (abs(x - r["K"]), abs(x - r["S_in"])))
        dist = abs(k - r["K"])
        if dist > MAX_DIST:
            rows.append({**base, "status": "no traded strike within 100", "expiry": exp, "dist": dist})
            continue
        exact_untraded = exact_listed and r["K"] not in traded
        rows.append({**base, "status": "exact strike" if dist == 0 else "nearby strike", "expiry": exp, "K": k,
                     "dist": dist, "exact_listed_untraded": exact_untraded,
                     "ce_close": ce.loc[k, "close"], "pe_close": pe.loc[k, "close"],
                     "ce_settle": ce.loc[k, "settle"], "pe_settle": pe.loc[k, "settle"],
                     "ce_last": ce.loc[k, "last"], "pe_last": pe.loc[k, "last"],
                     "ce_contracts": ce.loc[k, "contracts"], "pe_contracts": pe.loc[k, "contracts"],
                     "underlying": ce.loc[k, "underlying"], "source": ce.loc[k, "source"],
                     "n_strikes": len(both), "n_traded": len(traded)})
    w = pd.DataFrame(rows).set_index("entry")
    ok = w["status"].isin(["exact strike", "nearby strike"])
    p = w[ok].copy()
    p["real"] = p["ce_close"] + p["pe_close"]
    p["settle_prem"] = p["ce_settle"] + p["pe_settle"]
    p["formula"] = [m.straddle(S, K, t / 252, v / 100) for S, K, t, v in zip(p["S_in"], p["K"], p["tdays"], p["vix"])]
    p["payoff"] = (p["S_out"] - p["K"]).abs()
    p["exp_match"] = p["expiry"] == p["exit"]
    for tag, prem_col in (("real", "real"), ("formula", "formula"), ("settle", "settle_prem")):
        pin, pout = p[prem_col] * LOT, p["payoff"] * LOT
        p[f"cost_{tag}"] = [costs.option_round_trip(a, b, legs=2) for a, b in zip(pin, pout)]
        p[f"net_rs_{tag}"] = pin - pout - p[f"cost_{tag}"]
        p[f"net_pct_{tag}"] = p[f"net_rs_{tag}"] / (p["S_in"] * LOT) * 100
    p["gap_rs"] = (p["formula"] - p["real"]) * LOT
    p["gap_pct"] = (p["formula"] - p["real"]) / p["real"] * 100
    return w, p


def frame_for_stats(p: pd.DataFrame, tag: str, prem_col: str) -> pd.DataFrame:
    """The columns file 36's stats() reads, filled from this file's prices, so t and the recovery months are its sums."""
    d = pd.DataFrame(index=p.index)
    d["exit"] = p["exit"]
    d[f"net_pct_{tag}"] = p[f"net_pct_{tag}"]
    d[f"net_rs_{tag}"] = p[f"net_rs_{tag}"]
    d["prem_rs"] = p[prem_col] * LOT
    d["gross_rs"] = (p[prem_col] - p["payoff"]) * LOT
    d["prem_pct"] = p[prem_col] / p["S_in"] * 100
    d["payoff_pct"] = p["payoff"] / p["S_in"] * 100
    d["margin_rs"] = p["S_in"] * LOT * 13.0 / 100
    return d


def tstat(x):
    x = np.asarray(x, float)
    return float(ttest_1samp(x, 0.0).statistic) if len(x) > 1 else np.nan


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--fetch-only", action="store_true")
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--scratch", default=str(Path(tempfile.gettempdir()) / "nse_fo_bhav"))
    ap.add_argument("--test-from", default="2024-01-01")
    a = ap.parse_args()
    test_from = pd.Timestamp(a.test_from)

    m = load36()
    wk, skipped36, daily = file36_weeks(m)
    failed = [] if a.no_fetch else fetch_missing(wk, Path(a.scratch))
    if failed:
        print(f"[fetch] {len(failed)} dates not fetched this run; run again to retry: "
              + ", ".join(f"{d.date()} ({why})" for d, why in failed[:10]))
    if a.fetch_only:
        return
    chains = pd.read_csv(EXTRACT, parse_dates=["date", "expiry", "fetched"])
    w, p = price_weeks(m, wk, chains)
    status = w["status"].value_counts()
    n36 = len(wk)
    n_exact, n_near = int(status.get("exact strike", 0)), int(status.get("nearby strike", 0))
    dropped = w[~w["status"].isin(["exact strike", "nearby strike"])]

    T, TR = p[p.index >= test_from], p[p.index < test_from]
    S = {}
    for label, sub in (("test", T), ("train", TR), ("full", p)):
        for tag, col in (("real", "real"), ("formula", "formula"), ("settle", "settle_prem")):
            S[(label, tag)] = m.stats(frame_for_stats(sub, tag, col), tag)
    st, sf = S[("test", "real")], S[("full", "real")]
    gate = bool(st["mean_pct"] > 0 and st["t"] > 2 and np.isfinite(st["dd_months"]) and st["dd_months"] < 24)
    fails = []
    if not st["mean_pct"] > 0:
        fails.append("the average test week is not a profit")
    if not st["t"] > 2:
        fails.append(f"the t-stat is {st['t']:.2f}, not above 2")
    if not (np.isfinite(st["dd_months"]) and st["dd_months"] < 24):
        fails.append("the worst run is not under 24 months of average profit")

    sz = size_on_capital(T["net_rs_real"], T["S_in"].mul(LOT * 0.13).mean(), record_rs=p["net_rs_real"])
    gap_all = p["gap_rs"].mean() / (p["real"].mean() * LOT) * 100
    gap_rs_all = p["gap_rs"].mean()
    gap_far = p[p["tdays"] >= 3]
    gap_far_pct = gap_far["gap_rs"].mean() / (gap_far["real"].mean() * LOT) * 100
    fetched = chains["fetched"]

    # ------------------------------------------------------------------ headline and the three paragraphs
    rep = Report("45_real_price_check", "Step 45 - file 36's weekly straddle on real traded option prices, after cost", a.save)
    wk_rs = st["mean_rs"] * sz["risk_lots"]
    verb = "earns" if wk_rs >= 0 else "loses"
    luck = "" if gate or wk_rs < 0 else f", t {st['t']:.2f}, not proven"
    rep.headline = (f"Does the weekly straddle still work on REAL traded prices, after cost? {'YES' if gate else 'NO'}. "
                    f"It {verb} about Rs {abs(wk_rs):,.0f} a week on the test capital at the risk-managed size "
                    f"({sz['risk_lots']} lot{'s' if sz['risk_lots'] != 1 else ''}){luck}; the worst run cost "
                    f"Rs {sz['risk_dd']:,.0f} ({sz['risk_dd_pct']:.0f}%).")
    print("\n" + rep.headline)

    say(rep, f"What was tested. File 36 sells a weekly short straddle: one at-the-money NIFTY call and one put (the strike nearest the "
             f"index), collecting both premiums, and at expiry pays out how far the index finished from the strike. It passed its gate "
             f"on a premium from a formula. Here the same {len(p)} weeks are re-priced with the premium the market actually traded at "
             f"the close, from NSE's official daily file; strike, expiry payout and lot of {LOT} are unchanged.")
    say(rep, f"What happened. The formula had put the premium Rs {gap_rs_all:,.0f} a lot a week ({gap_all:+.1f}%) above the real "
             f"price. On real prices the test half (2024 on, {st['n']} weeks) made Rs {st['mean_rs']:+,.0f} a lot a week after cost, "
             f"t-stat {st['t']:.2f} (the average divided by its luck-wobble; above 2 is hard to get by chance). Since 2019 it made "
             f"Rs {sf['mean_rs']:+,.0f} a week, t {sf['t']:.2f}. File 36's gate is {'met' if gate else 'not met'}.")
    share36 = S[('test', 'formula')]['mean_rs'] / (T['formula'].mean() * LOT) * 100
    if gap_all > 0:
        n3 = int((p["tdays"] == 3).sum())
        say(rep, f"Why. The most likely reason is that the market prices a few-day option below what India VIX, a 30-day gauge, "
                 f"implies, so the formula handed the seller premium never on offer (the gap is smaller on the {n3} holiday-shortened "
                 f"weeks). File 36's profit was only about {share36:.0f}% of the premium it collected, so a {gap_all:.0f}% gap takes a "
                 f"large share of it. The payout side was always real.")
    else:
        say(rep, f"Why. The market paid at least what the formula assumed, so file 36's premium was not flattered. Its profit is about "
                 f"{share36:.0f}% of the premium collected; the payout side was always real, so what is left here is the true trade.")

    # ------------------------------------------------------------------ the rule
    rep.h("The rule, frozen in this file's header before the run", 2)
    doc = __doc__
    rep.text("```\n" + doc[doc.index("THE RULE"):doc.index("Run:")].rstrip() + "\n```")

    # ------------------------------------------------------------------ the data and coverage
    rep.h("The data, and which weeks it covers", 2)
    say(rep, f"Source: NSE F&O bhavcopy on nsearchives.nseindia.com. Before 2024-01-02 the legacy file "
             f"/content/historical/DERIVATIVES/{{YYYY}}/{{MON}}/fo{{DD}}{{MON}}{{YYYY}}bhav.csv.zip; from 2024-01-02 the UDiFF file "
             f"/content/fo/BhavCopy_NSE_FO_0_0_0_{{YYYYMMDD}}_F_0000.csv.zip. Fetched {fetched.min().date()}"
             + (f" to {fetched.max().date()}" if fetched.max() != fetched.min() else "") + ".")
    say(rep, f"Kept: data/options/nifty_weekly_entry_chains.csv, {len(chains):,} rows ({EXTRACT.stat().st_size / 1e6:.1f} MB), "
             f"{chains['date'].nunique()} entry dates, every NIFTY strike, calls and puts, of the expiry traded. Of those rows, "
             f"{(chains['contracts'] > 0).sum():,} ({(chains['contracts'] > 0).mean() * 100:.0f}%) traded that day; the rest carry "
             f"NSE's theoretical close and are never used as a price.")
    say(rep, "One row is one outcome for file 36's weekly trades: priced at its own strike, priced at a nearby traded strike, or dropped "
             "and why. A strike counts as traded only if both its call and its put changed hands that day.")
    cov = [{"outcome": "priced at file 36's own strike", "weeks": n_exact},
           {"outcome": "priced at a nearby traded strike (50 or 100 points away)", "weeks": n_near}]
    for why in ("no traded strike within 100", "expiry not in the file", "no file for the day"):
        cov.append({"outcome": f"dropped: {why}", "weeks": int(status.get(why, 0))})
    cov.append({"outcome": "file 36's weekly trades in all", "weeks": n36})
    ct = pd.DataFrame(cov).set_index("outcome")
    ct["share of file 36's weeks"] = [f"{v / n36 * 100:.0f}%" for v in ct["weeks"]]
    rep.table(ct, floatfmt="g")
    n_mis = int((~p["exp_match"]).sum())
    mis = ", ".join(f"{d.date()} (traded contract expired {e.date()}, file 36 settles {x.date()})"
                    for d, e, x in zip(p.index[~p["exp_match"]], p["expiry"][~p["exp_match"]], p["exit"][~p["exp_match"]]))
    drop_years = dropped.groupby(dropped.index.year).size()
    say(rep, f"What this table says: {len(p)} of {n36} weeks ({len(p) / n36 * 100:.0f}%) have a real traded price, "
             f"{n_near} of them at a nearby strike; {len(dropped)} are dropped"
             + (f", by year {', '.join(f'{y}: {c}' for y, c in drop_years.items())}." if len(dropped) else ", so no period is missing.")
             + f" File 36 also skipped {len(skipped36)} weeks with no India VIX print; they stay out.")
    say(rep, f"On {n_mis} priced week{'s' if n_mis != 1 else ''} the traded weekly expired on a different day from file 36's calendar"
             + (f": {mis}. File 36's payout date is kept, as the rule says." if n_mis else ", so every week settles where file 36 said."))

    # ------------------------------------------------------------------ the gap
    rep.h("How far the formula was from the traded premium", 2)
    say(rep, "One row is a group of the priced weeks. The premium is the whole straddle (call plus put) for one lot; the gap is formula "
             "minus real, so plus means the formula promised the seller more than the market paid. The share is of the real premium.")

    def gap_row(label, e):
        return {"weeks": label, "how many": len(e), "real premium, Rs": f"{e['real'].mean() * LOT:,.0f}",
                "formula premium, Rs": f"{e['formula'].mean() * LOT:,.0f}", "gap, Rs": rs(e["gap_rs"].mean()),
                "gap, % of real premium": f"{e['gap_rs'].mean() / (e['real'].mean() * LOT) * 100:+.1f}",
                "median week's gap, %": f"{e['gap_pct'].median():+.1f}",
                "weeks the formula was higher": of((e["gap_rs"] > 0).sum(), len(e))}
    grows = [gap_row("all priced weeks", p), gap_row("train half, 2019-2023", TR), gap_row("test half, 2024 on", T)]
    for k, e in p.groupby(p["tdays"].clip(2, 5)):
        lab = {2: "2 trading days to expiry", 3: "3 trading days to expiry", 4: "4 trading days to expiry",
               5: "5 trading days to expiry"}[k]
        grows.append(gap_row(lab, e))
    rep.table(pd.DataFrame(grows).set_index("weeks"), floatfmt="g")
    say(rep, f"What this table says: across {len(p)} weeks the formula was {gap_all:+.1f}% above the traded premium "
             f"(Rs {gap_rs_all:,.0f} a lot), and {gap_far_pct:+.1f}% on the weeks 3 or more days out, against file 43's +11.2% from one "
             f"year of 1-minute prices. The middle 80% of weeks ran from {p['gap_pct'].quantile(0.1):+.0f}% to "
             f"{p['gap_pct'].quantile(0.9):+.0f}%.")

    # ------------------------------------------------------------------ the money
    rep.h("The money, one lot, after cost", 2)
    say(rep, "One row is one half of the record, priced one way. Only the REAL rows are evidence; the formula rows are file 36's own "
             "premium on the very same weeks and strikes, charged the same cost, so the premium is the only thing that differs.")

    def money(label, s):
        return {"half, priced how": label, "weeks": s["n"], "weeks that made money": s["win"],
                "profit per week, Rs": rs(s["mean_rs"]), "t-stat": f"{s['t']:+.2f}", "total, Rs": rs(s["total_rs"]),
                "worst week, Rs": rs(s["worst_rs"]), "worst losing run, Rs": rs(s["dd_rs"]),
                "months of profit to recover it": f"{s['dd_months']:.0f}" if np.isfinite(s["dd_months"]) else "never (average is a loss)"}
    mt = pd.DataFrame([money("TEST 2024 on, REAL traded premium", st),
                       money("TEST 2024 on, formula premium (not evidence)", S[("test", "formula")]),
                       money("FULL since Feb 2019, REAL traded premium", sf),
                       money("FULL since Feb 2019, formula premium (not evidence)", S[("full", "formula")]),
                       money("TRAIN 2019-2023, REAL traded premium", S[("train", "real")])]).set_index("half, priced how")
    rep.table(mt, floatfmt="g")
    say(rep, f"What this table says: on the test half the real premium leaves Rs {st['mean_rs']:+,.0f} a week (t {st['t']:.2f}) where "
             f"the formula showed Rs {S[('test', 'formula')]['mean_rs']:+,.0f} (t {S[('test', 'formula')]['t']:.2f}); since 2019 it is "
             f"Rs {sf['mean_rs']:+,.0f} (t {sf['t']:.2f}) against Rs {S[('full', 'formula')]['mean_rs']:+,.0f}.")
    say(rep, f"The t-stat is on file 36's basis, each week's profit as a percent of the index; on plain rupees it is "
             f"{tstat(T['net_rs_real']):.2f} on test and {tstat(p['net_rs_real']):.2f} in full. The cost averaged "
             f"Rs {p['cost_real'].mean():,.0f} a week, {p['cost_real'].sum() / (p['real'] * LOT).sum() * 100:.2f}% of the real premium.")

    # ------------------------------------------------------------------ year by year
    rep.h("Year by year, on real prices", 2)
    say(rep, "One row is one calendar year of file 36's weeks, grouped by entry date: how many were priced, the formula's gap that year, "
             "and what the real-price trade made after cost. Years before 2024 are the train half.")
    yrows = []
    for y, e in p.groupby(p.index.year):
        yrows.append({"year": y, "weeks priced": f"{len(e)} of {int((wk.index.year == y).sum())}",
                      "real premium, Rs": f"{e['real'].mean() * LOT:,.0f}",
                      "formula gap, %": f"{e['gap_rs'].mean() / (e['real'].mean() * LOT) * 100:+.1f}",
                      "profit per week, Rs": rs(e["net_rs_real"].mean()), "total for the year, Rs": rs(e["net_rs_real"].sum()),
                      "weeks that made money": of((e["net_rs_real"] > 0).sum(), len(e)),
                      "worst week, Rs": rs(e["net_rs_real"].min())})
    yt = pd.DataFrame(yrows).set_index("year")
    rep.table(yt, floatfmt="g")
    gy = p.groupby(p.index.year)["net_rs_real"].sum()
    gg = p.groupby(p.index.year).apply(lambda e: e["gap_rs"].mean() / (e["real"].mean() * LOT) * 100)
    say(rep, f"What this table says: {int((gy > 0).sum())} of {len(gy)} years finished positive on real prices; the formula ran above "
             f"the market in {int((gg > 0).sum())} of {len(gg)} years, from {gg.min():+.0f}% ({gg.idxmin()}) to {gg.max():+.0f}% "
             f"({gg.idxmax()}).")

    # ------------------------------------------------------------------ settlement check
    rep.h("A check: the settlement price instead of the close", 2)
    sp_gap = (p["settle_prem"] - p["real"]).mean() / p["real"].mean() * 100
    n_same = int(np.isclose(p["settle_prem"], p["real"], atol=0.01).sum())
    ss, ssf = S[("test", "settle")], S[("full", "settle")]
    ud = p[p["source"] == "udiff"]
    last_gap = ((ud["ce_last"] + ud["pe_last"]) - ud["real"]).mean() / ud["real"].mean() * 100 if len(ud) else np.nan
    und_gap = (ud["underlying"] - ud["S_in"]).abs().median() if len(ud) else np.nan
    if n_same == len(p):
        say(rep, f"The settlement price (NSE's end-of-day mark for each contract) equals the traded close to the paisa on all "
                 f"{len(p)} entry days, so in this file the two are one number and pricing at settlement gives the identical "
                 f"Rs {ss['mean_rs']:+,.0f} a week (t {ss['t']:.2f}) on test. This check cannot move the verdict.")
    else:
        say(rep, f"The settlement price (NSE's end-of-day mark for each contract) sat {sp_gap:+.2f}% from the traded close on average "
                 f"and matched it on {of(n_same, len(p))} weeks. Pricing the entry at settlement instead gives Rs {ss['mean_rs']:+,.0f} a "
                 f"week (t {ss['t']:.2f}) on test and Rs {ssf['mean_rs']:+,.0f} (t {ssf['t']:.2f}) in full.")
    if len(ud):
        lt = ud.copy()
        lt["ltp"] = lt["ce_last"] + lt["pe_last"]
        lt_net = (lt["ltp"] - lt["payoff"]) * LOT - [costs.option_round_trip(a_ * LOT, b_ * LOT, legs=2)
                                                      for a_, b_ in zip(lt["ltp"], lt["payoff"])]
        lt_t = tstat(lt_net / (lt["S_in"] * LOT) * 100)
        say(rep, f"A second check. From 2024 NSE's file also carries each contract's last traded price, {last_gap:+.2f}% from the close "
                 f"on average. Priced at the last trade, the {len(lt)} weeks since 2024 make Rs {lt_net.mean():+,.0f} a week "
                 f"(t {lt_t:.2f}). NSE's own index level in the file sits a median {und_gap:.0f} points from file 36's index close.")

    # ------------------------------------------------------------------ sizing
    rep.h("What this is worth on the test capital", 2)
    say(rep, f"Margin is assumed at 13% of the contract value (index x {LOT}), about Rs {sz['margin_per_lot']:,.0f} a lot at test-period "
             f"index levels. Earnings are the test-half average on real prices; the worst run is the worst on the whole real-price record "
             f"since 2019, Rs {sz['dd_per_lot']:,.0f} a lot.")
    sizing_table(rep, sz, st["mean_rs"], "week")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    say(rep, f"{'PASS' if gate else 'FAIL'}. File 36's gate needs, on its {st['n']} test weeks, a profit after cost with a t-stat above 2 "
             f"and a worst run under 24 months of average profit. On real traded premiums the week averages Rs {st['mean_rs']:+,.0f} a lot "
             f"at t {st['t']:.2f}" + ("; both parts hold." if gate else f"; it fails: {'; '.join(fails)}."))
    lost = S[("test", "formula")]["mean_rs"] - st["mean_rs"]
    pub = m.stats(wk[wk.index >= test_from], m.COST)          # file 36's own published test-half figures
    say(rep, ("File 36's PASS stands on real prices." if gate else
              f"File 36's PASS is withdrawn. File 36 reported Rs {pub['mean_rs']:,.0f} a week at t {pub['t']:.2f} with its {m.COST:g}% cost; "
              f"on these same weeks and "
              f"this file's cost the formula shows Rs {S[('test', 'formula')]['mean_rs']:+,.0f}, and Rs {lost:,.0f} of that "
              f"({lost / S[('test', 'formula')]['mean_rs'] * 100:.0f}%) was premium the market never paid."))
    say(rep, "Not covered here: row 45 also asks for file 35's monthly strangle to be re-priced. That file already failed on the "
             "formula; its strikes sit 5% out of the money, where the formula's error need not match the at-the-money one measured here, "
             "so it is left for its own run.")
    worst = p["net_rs_real"].idxmin()
    say(rep, f"What no table here prices: the bid-ask spread (the cost is statutory only), and the tail. The worst real week, entered "
             f"{worst.date()}, lost Rs {abs(p.loc[worst, 'net_rs_real']):,.0f} a lot, and a short straddle's loss has no ceiling.")

    rep.h("The three things to take away", 2)
    say(rep, f"1. {'PASS' if gate else 'FAIL'}. Re-priced on the premium the market really traded, file 36's weekly straddle makes "
             f"Rs {st['mean_rs']:+,.0f} a lot a week on its test half at t {st['t']:.2f}, and Rs {sf['mean_rs']:+,.0f} at "
             f"t {sf['t']:.2f} since 2019. " + ("It still clears its gate." if gate else "That does not clear its gate."))
    say(rep, f"2. The formula overstated the premium a seller collects by {gap_all:.0f}% on file 36's own {len(p)} weeks, in "
             f"{int((gg > 0).sum())} of {len(gg)} years. " + (f"File 43's one-year 11% is confirmed in direction, and here it is "
             f"{'larger' if gap_far_pct > 11.2 + 3 else 'smaller' if gap_far_pct < 11.2 - 3 else 'about the same size'} "
             f"({gap_far_pct:.0f}% at 3 or more days out)." if gap_all > 0 else "File 43's 11% is not confirmed here."))
    say(rep, f"3. {len(p)} of {n36} weeks were priced from real trades ({n_near} at a nearby strike, {len(dropped)} dropped). "
             + ("The project keeps a working strategy." if gate else "The project has no confirmed working strategy."))
    rep.save()


if __name__ == "__main__":
    main()
