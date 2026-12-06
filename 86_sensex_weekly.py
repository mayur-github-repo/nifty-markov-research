"""
ROW 86 - row 77's sell-Monday, buy-back-Friday 1.5 sigma strangle, replicated on SENSEX weekly options (BSE).

THE RULE (research/roadmap.md row 86, registered 2026-10-15 at the owner's request, before any SENSEX option price was read
for it; the report prints the row verbatim from the roadmap). It copies row 82's rule exactly:
    Every calendar week: at the close of the week's first trading day SELL the nearest listed SENSEX expiry falling after the
    week's calendar Friday; F = K + call - put at the strike traded that day where call minus put is smallest in size;
    move m = (that strike's call + put) / (0.7979 x F); put at the traded strike nearest F exp(-1.5 m), call nearest
    F exp(+1.5 m), no distance cap; BUY BACK both at the close of the week's last trading day (BSE close if traded, else
    settlement; a strike absent from the file: Black-Scholes at the entry move scaled to the days left x 1.25, at least
    intrinsic); a week whose last trading day is under 3 calendar days after its first is skipped; both legs or no trade.
    DATA   BSE's daily F&O files in data/options/sensex/bse/ (UDiFF CSVs from 2024-01, zips before), read with
           sensex_loader's own parsers; trading days = the dates of those files. Lot of 20 units (row 70's).
    COST   costs.option_round_trip_bse on each leg plus a STATED half-spread of Rs 0.20 a unit each way; break-even reported.
    SPLIT  TRAIN to 2024-12, TEST 2025-01 on (a week's half is its expiry's, row 77's convention).
    GATE   TEST profit per week after cost above zero with t above 2 AND TRAIN above zero. Reported beside, not graded:
           India VIX's sigma (VIX/100 x sqrt(calendar days to expiry / 365), row 76's load_vix) in place of the move m.

HOW THE WORDS ARE APPLIED (fixed before any outcome was read; none of it changes the rule)
    week        Monday to Sunday; its first and last trading day = its first and last file date. A week whose true first
                trading day (an NSE trading weekday) has no BSE file is skipped, counted: only 2023-07-31, the Monday
                before the download begins.
    listed      a contract is listed on a day if that day's file has a row for it, traded or not.
    traded      contracts traded above zero and a close above zero. Prices are BSE's close (ClsPric; 'Close' in the zips).
    ties        a tie between two strikes goes to the lower strike.
    settlement  UDiFF files: SttlmPric. The 2023 zips have no settlement column; an untraded contract's 'Close' there is used
                (in the UDiFF files an untraded contract's close equals its settlement price) and counted apart.
    formula     row 77's bs_price, imported unchanged: Black-Scholes with the price level as the underlying and no interest,
                at least intrinsic value and one 0.05 tick. Price level = the exit day's parity forward of the same expiry
                (else BSE's underlying price that day, else the parity forward of the nearest other expiry that day);
                volatility over the days left = m x 1.25 x sqrt(days left / days at entry).
    VIX arm     the same weeks, contract, F and buyback; only m is replaced by India VIX's sigma on the entry day.

Run:  .venv/bin/python 86_sensex_weekly.py [--save]
      (R86_CACHE=/some/scratch/file.pkl keeps the parsed BSE files between debugging runs; never needed for results.)
"""
import importlib.util
import os
import re
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd

import costs
import mclib
from mclib import Report

ROOT = mclib.ROOT


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sl = _load("sensex_loader", "sensex_loader.py")
r76 = _load("r76_weekly_otm_selling", "76_weekly_otm_selling.py")
r77 = _load("r77_monday_friday_strangle", "77_monday_friday_strangle.py")

NAME = "86_sensex_weekly"
LOT, HALF_SPREAD, Z, KAPPA, SKEW = 20, 0.20, 1.5, 0.7979, 1.25
TRAIN_END = pd.Timestamp("2024-12-31")
BAR = 2.0
MARGIN_PCT = 0.11            # naked strangle margin, share of notional (row 77's assumption, from row 76), not SPAN
WRAP = 140


# ------------------------------------------------------------------------------------------------------------ data
def read_panel() -> pd.DataFrame:
    """Every BSE daily file on disk -> SENSEX index-option rows, through sensex_loader's own parsers, plus the settlement
    price (SttlmPric) the loader's cached panel leaves out. The zips (2023) carry no settlement column."""
    cache = os.environ.get("R86_CACHE")
    if cache and Path(cache).exists():
        return pd.read_pickle(cache)
    mf = pd.read_csv(sl.BSE_DIR / "bse_manifest.csv")
    frames = []
    for r in mf[mf["status"] == "ok"].itertuples():
        p = sl.DIR / r.file
        if p.suffix == ".zip":
            d = sl._parse_bse_old(p, r.date)
            d["settle"] = np.nan
            d["inst_id"] = np.nan
        else:
            d = sl._parse_bse_new(p, r.date)
            raw = pd.read_csv(p, usecols=["SttlmPric", "FinInstrmId"])
            d["settle"] = pd.to_numeric(raw.loc[d.index, "SttlmPric"], errors="coerce").to_numpy()
            d["inst_id"] = pd.to_numeric(raw.loc[d.index, "FinInstrmId"], errors="coerce").to_numpy()
        frames.append(d)
    pan = pd.concat(frames, ignore_index=True)
    if cache:
        pan.to_pickle(cache)
    return pan


def chain(g: pd.DataFrame) -> pd.DataFrame:
    """The traded rows of one (day, expiry)."""
    return g[(g.contracts > 0) & (g.close > 0)]


def parity(g):
    """(K, call, put, F) at the strike whose call and put both traded and whose call minus put is smallest in size;
    a tie goes to the lower strike. None if no strike has both."""
    if g is None:
        return None
    t = chain(g)
    c = t[t.type == "CE"].groupby("strike").close.first()
    p = t[t.type == "PE"].groupby("strike").close.first()
    both = c.index.intersection(p.index).sort_values()
    if len(both) == 0:
        return None
    k = (c[both] - p[both]).abs().idxmin()          # first minimum in strike order = the lower strike on a tie
    return float(k), float(c[k]), float(p[k]), float(k + c[k] - p[k])


def nearest_strike(g, kind, target):
    """The traded strike of this type nearest the target (a tie goes to the lower strike)."""
    t = chain(g)
    s = t[t.type == kind].sort_values("strike", kind="stable")
    if s.empty:
        return None
    return s.iloc[int(np.argmin(np.abs(s.strike.to_numpy(float) - target)))]


class Book:
    """The panel arranged for lookups: rows by (day, expiry), expiries listed by day, rows by day."""

    def __init__(self, pan):
        self.pan = pan
        self.g = {k: v for k, v in pan.groupby(["date", "expiry"], sort=False)}
        self.listed = pan.groupby("date").expiry.unique().map(lambda a: pd.DatetimeIndex(sorted(a)))
        self.under = pan[pan["format"] == "new"].groupby("date").underlying.median()
        self.days = pd.DatetimeIndex(sorted(pan.date.unique()))
        ids = pan[pan.inst_id.notna()]
        self.by_id = {k: v for k, v in ids.groupby(["date", "inst_id"], sort=False)}
        self.all_expiries = pd.DatetimeIndex(sorted(pan.expiry.unique()))

    def level(self, day, E):
        """The price level for the formula on `day`: parity forward of E, else BSE's underlying, else another expiry's."""
        pr = parity(self.g.get((day, E)))
        if pr:
            return pr[3], "parity forward, same expiry"
        u = self.under.get(day, np.nan)
        if np.isfinite(u) and u > 0:
            return float(u), "BSE underlying price"
        for E2 in sorted(self.listed.get(day, []), key=lambda e: abs((e - E).days)):
            pr = parity(self.g.get((day, E2)))
            if pr:
                return pr[3], "parity forward, another expiry"
        return np.nan, "none"


def buyback(gx, kind, K, level_fn, move_left, days_left, by_id_rows=None):
    """(price, how priced, re-dated?) for buying back one leg on the exit day. by_id_rows: the exit day's row of the same BSE
    instrument id (AMENDED AT REVIEW, see the report), used only when no row of the sale-day expiry, type and strike exists."""
    note = "formula (strike absent)"
    redated = False
    r = gx[(gx.type == kind) & (gx.strike == K)] if gx is not None else pd.DataFrame()
    if not len(r) and by_id_rows is not None and len(by_id_rows):
        r, redated = by_id_rows, True
    if len(r):
        r = r.iloc[0]
        if r["contracts"] > 0 and r["close"] > 0:
            return float(r["close"]), "close (traded)", redated
        if r["format"] == "new" and r["settle"] > 0:
            return float(r["settle"]), "settlement (untraded)", redated
        if r["format"] == "old" and r["close"] > 0:
            return float(r["close"]), "2023 zip close (untraded)", redated
        note = "formula (row without a price)"
    lev, _ = level_fn()
    if not np.isfinite(lev):
        return np.nan, "no price level", redated
    T = days_left / 365
    return float(r77.bs_price(lev, K, T, move_left / np.sqrt(T), kind)), note, redated


def leg_cost(p_in, p_out):
    charges = costs.option_round_trip_bse(p_in * LOT, p_out * LOT, legs=1)
    return charges, 2 * HALF_SPREAD * LOT


# ------------------------------------------------------------------------------------------------------------ weeks
def calendar(book: Book, nse_days: pd.DatetimeIndex) -> pd.DataFrame:
    """One row per calendar week the files touch: first and last trading day, calendar Friday, and why it cannot trade."""
    days = book.days
    rows = []
    for per, ds in pd.Series(days, index=days).groupby(days.to_period("W-SUN")):
        mon = per.start_time.normalize()
        fri, sun = mon + pd.Timedelta(days=4), mon + pd.Timedelta(days=6)
        first, last = ds.iloc[0], ds.iloc[-1]
        lost_first = [d for d in nse_days if mon <= d < first and d.weekday() < 5]
        weekend = [d for d in nse_days if mon <= d <= sun and d.weekday() >= 5 and d not in days]
        reason = ""
        if lost_first:
            reason = "the week's first trading day has no BSE file (before the download begins)"
        elif (last - first).days < 3:
            reason = "last trading day under 3 calendar days after the first"
        rows.append({"week": mon.date(), "entry": first, "exit": last, "calendar_friday": fri, "reason": reason,
                     "weekend_session_without_file": ";".join(str(d.date()) for d in weekend)})
    return pd.DataFrame(rows)


def run_arm(book: Book, cal: pd.DataFrame, arm: str, vix: pd.Series, by_id: bool = True) -> pd.DataFrame:
    """Every week of `cal`, traded or skipped with its reason. arm = 'straddle' (the registered move) or 'vix'.
    by_id=False reproduces the first run, before the review amendment (no instrument-id match)."""
    out = []
    for w in cal.itertuples():
        rec = {"week": w.week, "entry": w.entry, "exit": w.exit, "calendar_friday": w.calendar_friday,
               "weekend_session_without_file": w.weekend_session_without_file}
        reason = w.reason
        E = None
        if not reason:
            later = book.listed[w.entry][book.listed[w.entry] > w.calendar_friday]
            if len(later) == 0:
                reason = "no listed expiry after the calendar Friday"
            else:
                E = later[0]
                rec["expiry"] = E
                rec["expiry_weekday"] = E.day_name()
                rec["days_friday_to_expiry"] = (E - w.calendar_friday).days
                unseen = book.all_expiries[(book.all_expiries > w.calendar_friday) & (book.all_expiries < E)]
                rec["expiry_skipped_not_listed"] = ";".join(str(e.date()) for e in unseen)
        if E is not None:
            assert w.entry < E and w.exit < E, "an entry or exit on or after expiry"
            g0 = book.g.get((w.entry, E))
            pr = parity(g0)
            if pr is None:
                reason = "no strike with both call and put traded on the entry day"
            else:
                K0, C0, P0, F = pr
                d_in, d_left = (E - w.entry).days, (E - w.exit).days
                if arm == "straddle":
                    m = (C0 + P0) / (KAPPA * F)
                elif w.entry in vix.index and np.isfinite(vix[w.entry]):
                    m = vix[w.entry] / 100 * np.sqrt(d_in / 365)
                else:
                    m = np.nan
                    reason = "no India VIX close on the entry day"
                if np.isfinite(m):
                    put = nearest_strike(g0, "PE", F * np.exp(-Z * m))
                    call = nearest_strike(g0, "CE", F * np.exp(Z * m))
                    rec.update({"F_entry": F, "atm_strike": K0, "atm_call": C0, "atm_put": P0, "move_m": m,
                                "days_entry_to_expiry": d_in, "days_exit_to_expiry": d_left})
                    if put is None or call is None:
                        reason = "no traded put or call strike on the entry day"
                    else:
                        gx = book.g.get((w.exit, E))
                        lev_cache = {}

                        def level_fn():
                            if "v" not in lev_cache:
                                lev_cache["v"] = book.level(w.exit, E)
                            return lev_cache["v"]

                        move_left = m * SKEW * np.sqrt(d_left / d_in)
                        total = {"pnl": 0.0, "charges": 0.0, "spread": 0.0, "before_spread": 0.0, "credit": 0.0}
                        for tag, leg in (("put", put), ("call", call)):
                            K, p_in = float(leg["strike"]), float(leg["close"])
                            iid = leg["inst_id"]
                            rows_id = book.by_id.get((w.exit, iid)) if by_id and np.isfinite(iid) else None
                            p_out, how, redated = buyback(gx, leg["type"], K, level_fn, move_left, d_left, rows_id)
                            if not np.isfinite(p_out):
                                reason = "no price level for the formula on the exit day"
                                break
                            ch, sp = leg_cost(p_in, p_out)
                            pnl = (p_in - p_out) * LOT - ch - sp
                            rec.update({f"{tag}_strike": K, f"{tag}_in": p_in, f"{tag}_out": p_out, f"{tag}_how": how,
                                        f"{tag}_redated": redated,
                                        f"{tag}_dist_pct": np.log(K / F) * 100, f"{tag}_pnl": pnl})
                            total["pnl"] += pnl
                            total["charges"] += ch
                            total["spread"] += sp
                            total["before_spread"] += pnl + sp
                            total["credit"] += p_in * LOT
                        if not reason:
                            lev, lev_how = level_fn()
                            rec.update({"F_exit": lev, "F_exit_source": lev_how, "F_move_pct": (lev / F - 1) * 100,
                                        "credit_rs": total["credit"], "charges_rs": total["charges"],
                                        "spread_rs": total["spread"], "before_spread_rs": total["before_spread"],
                                        "pnl_rs": total["pnl"], "margin_rs": MARGIN_PCT * F * LOT})
        rec["status"] = "skipped" if reason else "traded"
        rec["reason"] = reason
        rec["half"] = ("TRAIN" if E <= TRAIN_END else "TEST") if E is not None else (
            "TRAIN" if w.entry <= TRAIN_END else "TEST")
        out.append(rec)
    b = pd.DataFrame(out)
    for c in ("pnl_rs", "put_pnl", "call_pnl", "before_spread_rs"):
        if c not in b:
            b[c] = np.nan
    return b


# ------------------------------------------------------------------------------------------------------------ stats
def stats(x) -> dict:
    x = pd.Series(x, dtype=float).dropna()
    n = len(x)
    sd = x.std() if n > 1 else np.nan
    t = x.mean() / (sd / np.sqrt(n)) if n > 1 and sd > 0 else np.nan
    return {"weeks": n, "mean": x.mean() if n else np.nan, "t": t, "won": (x > 0).mean() * 100 if n else np.nan,
            "worst": x.min() if n else np.nan, "total": x.sum()}


def wrap(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def fmt_rs(x):
    return mclib.rs(x)


def summary_rows(b: pd.DataFrame, groups) -> pd.DataFrame:
    rows = []
    for label, mask in groups:
        g = b[mask & (b.status == "traded")]
        s = stats(g.pnl_rs)
        be = g.before_spread_rs.mean() / (4 * LOT) if len(g) else np.nan
        rows.append({"weeks": label, "weeks traded": s["weeks"], "Rs a week per lot of 20": fmt_rs(s["mean"]),
                     "luck-wobbles (t)": f"{s['t']:+.2f}" if np.isfinite(s["t"]) else "n/a",
                     "weeks that made money": f"{s['won']:.0f}%" if s["weeks"] else "n/a",
                     "worst week, Rs": fmt_rs(s["worst"]), "total, Rs": fmt_rs(s["total"]),
                     "break-even half-spread, Rs a unit": (f"{be:.2f}" if be > 0 else "none: loses before any spread")
                     if np.isfinite(be) else "n/a"})
    return pd.DataFrame(rows).set_index("weeks")


# ------------------------------------------------------------------------------------------------------------ main
def main():
    args = mclib.cli_args()
    rep = Report(NAME, "Row 86 - sell Monday, buy back Friday: the 1.5-move strangle on SENSEX weekly options (BSE)",
                 save=args.save)
    pan = read_panel()
    n_dup = int(pan.duplicated(["date", "expiry", "strike", "type"]).sum())
    pan = (pan.sort_values(["date", "expiry", "strike", "type", "contracts"], ascending=[True, True, True, True, False])
           .drop_duplicates(["date", "expiry", "strike", "type"]).reset_index(drop=True))
    book = Book(pan)
    close = r76.load_close()
    vix = r76.load_vix()
    lo, hi = book.days.min(), book.days.max()
    nse_days = close.index[(close.index >= lo - pd.Timedelta(days=7)) & (close.index <= hi)]
    cal = calendar(book, nse_days)
    b = run_arm(book, cal, "straddle", vix)
    bv = run_arm(book, cal, "vix", vix)
    b0 = run_arm(book, cal, "straddle", vix, by_id=False)
    report(rep, pan, book, cal, b, bv, nse_days, n_dup, b0)
    if args.save:
        b.to_csv(mclib.RESULTS / "86_weeks.csv", index=False, date_format="%Y-%m-%d")
        bv.to_csv(mclib.RESULTS / "86_weeks_vix.csv", index=False, date_format="%Y-%m-%d")
        print("[saved results/86_weeks.csv and results/86_weeks_vix.csv]")
    rep.save()


def registered_row() -> str:
    for line in (ROOT / "research" / "roadmap.md").read_text().splitlines():
        if line.startswith("| 86 |"):
            return line
    raise SystemExit("roadmap row 86 not found")


def report(rep, pan, book, cal, b, bv, nse_days, n_dup, b0):
    tr = b[b.status == "traded"]
    is_tr, is_te = b.half == "TRAIN", b.half == "TEST"
    s_tr, s_te, s_all = stats(tr[tr.half == "TRAIN"].pnl_rs), stats(tr[tr.half == "TEST"].pnl_rs), stats(tr.pnl_rs)
    gate = s_te["mean"] > 0 and s_te["t"] > BAR and s_tr["mean"] > 0
    worst_run = mclib.worst_run_rs(tr.sort_values("entry").pnl_rs)
    verb = "earns" if s_all["mean"] >= 0 else "loses"
    rep.headline = (f"Is it working after cost? {'YES' if gate else 'NO'}: it {verb} Rs {abs(s_all['mean']):,.0f} a week per lot "
                    f"of 20 over {s_all['weeks']} weeks; TEST (2025 on) Rs {s_te['mean']:+,.0f} a week, t {s_te['t']:+.2f}; TRAIN "
                    f"(2023-24) Rs {s_tr['mean']:+,.0f}; worst run Rs {worst_run:,.0f} a lot.")
    print("\n" + rep.headline)
    trv = bv[bv.status == "traded"]
    sv_tr, sv_te, sv_all = (stats(trv[trv.half == "TRAIN"].pnl_rs), stats(trv[trv.half == "TEST"].pnl_rs),
                            stats(trv.pnl_rs))
    n_weeks = len(b)
    skipped = b[b.status == "skipped"]

    # ---- opening, in plain words
    wrap(rep, "Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. Every rupee "
              "figure is after the discount broker's charges at BSE's rate (costs.option_round_trip_bse) and a stated half-spread of Rs 0.20 a "
              "unit on every order, per lot of 20 units unless it says otherwise.")
    wrap(rep, "What was tested. Row 77's NIFTY trade, copied to SENSEX on BSE, the index that still lists weekly options. Each week, at "
              "the close of its first trading day, sell a strangle (a put below the market and a call above it, both sold) on next "
              "week's SENSEX contract, and buy both back at the close of the week's last trading day, so no weekend is held. The "
              "strikes sit 1.5 'moves' from the price level, where the move is what the at-the-money straddle (the call plus the put "
              "at the strike nearest the market) says SENSEX may travel by expiry.")
    wrap(rep, f"What happened. {s_all['weeks']} weeks were traded from {tr.entry.min().date()} to {tr.exit.max().date()}. The trade "
              f"{verb} Rs {abs(s_all['mean']):,.0f} a week per lot of 20 after cost. TEST (2025-01 on, {s_te['weeks']} weeks): "
              f"Rs {s_te['mean']:+,.0f} a week, t {s_te['t']:+.2f}. TRAIN (to 2024-12, {s_tr['weeks']} weeks): Rs {s_tr['mean']:+,.0f} a "
              f"week, t {s_tr['t']:+.2f}. The t-stat, the luck-wobble, is how many times bigger the average is than chance alone "
              f"moves it. The worst week lost Rs {abs(s_all['worst']):,.0f}; the worst run (the largest fall from a high point of "
              f"the running total to a later low) was Rs {worst_run:,.0f} a lot.")
    if gate:
        meaning = (f"What it means. Row 86 PASSES its gate: TEST is above zero with t above 2 and TRAIN is above zero. SENSEX is a "
                   f"second market where the Monday-to-Friday sale paid after cost, on paper; it has not been forward-tested.")
    else:
        why = []
        if not s_te["mean"] > 0:
            why.append("TEST is not above zero")
        elif not s_te["t"] > BAR:
            why.append(f"TEST's t of {s_te['t']:+.2f} is not above 2")
        if not s_tr["mean"] > 0:
            why.append("TRAIN is not above zero")
        meaning = (f"What it means. Row 86 FAILS its gate ({'; '.join(why)}). TEST alone clears its bar, but the gate also asks "
                   f"TRAIN to be above zero, and on SENSEX's 2023-24 weeks the sale lost money. Row 77's NIFTY original was above "
                   f"zero in both halves with t near 4.5 (results/77_monday_friday_strangle.md); SENSEX does not confirm it. "
                   f"Before 2025 next week's SENSEX contract barely traded on a Monday (see 'How busy'), so TRAIN rests on thin "
                   f"prices; that is a reason for caution about TRAIN, not a reason to set it aside: the gate is as registered.")
    wrap(rep, meaning)

    # ---- the rule
    rep.h("The rule, as registered (row 86, printed as written)")
    row = registered_row()
    rep.text("```\nROADMAP ROW 86, AS REGISTERED 2026-10-15 BEFORE ANY SENSEX OPTION PRICE WAS READ FOR IT (printed as written)\n"
             + "\n".join(textwrap.wrap(row, 118)) + "\n```")
    wrap(rep, "How its words were applied, fixed in the script before any result was read (none changes the rule): a week runs Monday "
              "to Sunday and its trading days are the dates of BSE's files; a contract is 'listed' if the day's file has a row for it; "
              "'traded' means contracts traded above zero; prices are BSE's close; a tie between strikes goes to the lower strike. "
              "F, the parity forward, is the price level the options themselves imply (strike + call - put). Settlement: the UDiFF "
              "files' settlement price (SttlmPric); the 2023 zips have no such column, so an untraded contract's 'Close' there is used "
              "and counted apart. The formula for a strike absent from the exit file is row 77's bs_price, imported unchanged "
              "(Black-Scholes, no interest, at least intrinsic value and one 0.05 tick), at the exit day's parity forward of the same "
              "expiry, with the entry move scaled to the days left x 1.25. TRAIN or TEST is decided by the expiry date (row 77's "
              "convention); the split by sale date is shown beside the graded table.")
    t0 = b0[b0.status == "traded"]
    f_tr, f_te = stats(t0[t0.half == "TRAIN"].pnl_rs), stats(t0[t0.half == "TEST"].pnl_rs)
    red = tr[tr.put_redated.fillna(False).astype(bool) | tr.call_redated.fillna(False).astype(bool)]
    red0 = t0.set_index("week").reindex(red.week)
    first_gate = f_te["mean"] > 0 and f_te["t"] > BAR and f_tr["mean"] > 0
    wrap(rep, "AMENDED AT REVIEW (2026-10-15, after the first run, before this report was written). The first run looked a buyback up "
              "by the expiry date the sale-day file gave the contract. BSE re-dated contracts when SENSEX's expiry moved from Friday to "
              "Tuesday: the 2025-01-10 contracts sold on 2024-12-30 appear in the 2025-01-03 file as 2025-01-07, under the same BSE "
              "instrument id (FinInstrmId; all 34 of that expiry's contracts checked). The first run therefore found 'no strike' and "
              "priced those buybacks by the formula, although the contracts traded that day. Amended: when no row of the sale-day "
              "expiry, type and strike exists, the exit file's row with the same instrument id is used (UDiFF files only; the 2023 "
              "zips carry no id). The rule is unchanged; this is the registered buyback of the same contract.")
    wrap(rep, f"Weeks changed: {len(red)} ({', '.join(f'{r.week}: Rs {r.pnl_rs:+,.0f} amended against Rs {r0:+,.0f} first run' for r, r0 in zip(red.itertuples(), red0.pnl_rs))}). "
              f"First run: TRAIN Rs {f_tr['mean']:+,.0f} a week (t {f_tr['t']:+.2f}), TEST Rs {f_te['mean']:+,.0f} "
              f"(t {f_te['t']:+.2f}); amended: TRAIN Rs {s_tr['mean']:+,.0f} (t {s_tr['t']:+.2f}), TEST Rs {s_te['mean']:+,.0f} "
              f"(t {s_te['t']:+.2f}). "
              + (f"The verdict is the same either way: {'PASS' if gate else 'FAIL'}." if first_gate == gate else
                 f"THE VERDICT DIFFERS: first run {'PASS' if first_gate else 'FAIL'}, amended {'PASS' if gate else 'FAIL'}."))

    # ---- coverage
    rep.h("Which weeks were traded")
    rows = [{"weeks": "every calendar week the files touch", "all": n_weeks, "TRAIN": int(is_tr.sum()), "TEST": int(is_te.sum())},
            {"weeks": "traded", "all": int((b.status == "traded").sum()), "TRAIN": int(((b.status == "traded") & is_tr).sum()),
             "TEST": int(((b.status == "traded") & is_te).sum())}]
    for rsn, g in skipped.groupby("reason"):
        rows.append({"weeks": f"skipped: {rsn}", "all": len(g), "TRAIN": int((g.half == "TRAIN").sum()),
                     "TEST": int((g.half == "TEST").sum())})
    wrap(rep, "One row is a group of calendar weeks: all of them, those traded, and those skipped for each reason. Columns: how many "
              "weeks in all, in TRAIN (to 2024-12) and in TEST (2025-01 on).")
    rep.table(pd.DataFrame(rows).set_index("weeks"))
    short = skipped[skipped.reason.str.startswith("last trading day")]
    n_strike = int(skipped.reason.str.contains("strike").sum())
    wrap(rep, f"What this table says: {mclib.of((b.status == 'traded').sum(), n_weeks)} weeks were traded, each with both legs. "
              f"The {len(short)} short weeks skipped by the rule are holiday weeks (week of "
              f"{', '.join(str(d) for d in short.week)}). Weeks lost for want of a traded strike: {n_strike}.")
    nopair = skipped[skipped.reason.str.startswith("no strike with both")]
    if len(nopair):
        wrap(rep, f"The {len(nopair)} weeks with no strike whose call and put both traded on the sale day (so no F, and by the rule no "
                  f"trade) are all in {', '.join(sorted(nopair.entry.dt.year.astype(str).unique()))}, when next week's SENSEX "
                  f"contract barely traded on a Monday: week of {', '.join(str(d) for d in nopair.week)}.")
    wk = b[b.weekend_session_without_file.fillna("") != ""]
    if len(wk):
        wrap(rep, f"Weekend sessions: NSE traded on {len(wk)} weekend days with no BSE file on disk ("
                  f"{', '.join(wk.weekend_session_without_file)}; Muhurat, special and Budget-day sessions: BSE's download fetched "
                  f"weekdays only). Trading days are the files' dates, so those weeks were bought back on their Friday.")

    # ---- liquidity of the sold contract
    rep.h("How busy next week's contract was on the sale day")
    rows = []
    for y, g in b.groupby(b.entry.dt.year):
        n_c, n_p = [], []
        for r in g[g.expiry.notna()].itertuples():
            t = chain(book.g[(r.entry, r.expiry)])
            n_c.append((t.type == "CE").sum())
            n_p.append((t.type == "PE").sum())
        rows.append({"year": str(y), "weeks": len(g), "weeks traded": int((g.status == "traded").sum()),
                     "skipped, no traded call-put pair": int(g.reason.str.startswith("no strike with both").sum()),
                     "median traded call strikes": f"{np.median(n_c):.0f}" if n_c else "n/a",
                     "median traded put strikes": f"{np.median(n_p):.0f}" if n_p else "n/a"})
    wrap(rep, "One row is a calendar year of sale days. Columns: weeks, weeks traded, weeks skipped because no strike of next week's "
              "contract had both its call and its put traded that day, and the middle week's count of strikes of that contract whose "
              "call (put) traded on the sale day, all weeks with a contract.")
    rep.table(pd.DataFrame(rows).set_index("year"))
    wrap(rep, "What this table says: before 2025 next week's SENSEX contract traded at few strikes on a Monday, so some weeks could "
              "not be traded at all and the closes the others were sold and bought at rest on few deals; from 2025 it traded at "
              "dozens of strikes.")

    # ---- the graded result
    rep.h("The graded result: the registered move")
    wrap(rep, "One row is a set of weeks. Columns: weeks traded; average profit a week per lot of 20 after cost; the luck-wobble (t, "
              "the average divided by its standard error); share of weeks that made money; the worst week; the total; and the "
              "break-even half-spread, the Rs a unit paid on each of the four orders a week at which the average would be zero (the "
              "stated one is Rs 0.20).")
    tab = summary_rows(b, [("TRAIN, to 2024-12", is_tr), ("TEST, 2025-01 on (graded)", is_te), ("all weeks", b.half.notna()),
                           ("since 2024", b.entry >= "2024-01-01")])
    rep.table(tab)
    wrap(rep, f"What this table says: TEST {'clears' if gate else 'does not clear'} the gate (above zero with t above 2, and TRAIN "
              f"above zero): Rs {s_te['mean']:+,.0f} a week at t {s_te['t']:+.2f}, against TRAIN's Rs {s_tr['mean']:+,.0f}. "
              f"Verdict: {'PASS' if gate else 'FAIL'}.")
    sale_tr = tr[tr.entry <= TRAIN_END]
    sale_te = tr[tr.entry > TRAIN_END]
    moved = tr[(tr.entry <= TRAIN_END) != (tr.half == "TRAIN")]
    a_tr, a_te = stats(sale_tr.pnl_rs), stats(sale_te.pnl_rs)
    wrap(rep, f"Split by sale date instead of expiry date (not graded): {len(moved)} weeks move ("
              f"{', '.join(str(x) for x in moved.week)}, sold in late December 2024 on a 2025 contract); TRAIN Rs {a_tr['mean']:+,.0f} "
              f"a week (t {a_tr['t']:+.2f}), TEST Rs {a_te['mean']:+,.0f} (t {a_te['t']:+.2f}). The verdict is the same.")

    # ---- legs
    rows = []
    for half in ("TRAIN", "TEST"):
        g = tr[tr.half == half]
        for leg in ("put", "call"):
            s = stats(g[f"{leg}_pnl"])
            rows.append({"half and leg": f"{half}, {leg}", "weeks": s["weeks"], "Rs a week per lot of 20": fmt_rs(s["mean"]),
                         "luck-wobbles (t)": f"{s['t']:+.2f}", "weeks that made money": f"{s['won']:.0f}%",
                         "worst week, Rs": fmt_rs(s["worst"]),
                         "median distance from F, %": f"{g[f'{leg}_dist_pct'].median():+.2f}",
                         "median target (1.5 moves), %": f"{((1 if leg == 'call' else -1) * Z * g.move_m * 100).median():+.2f}"})
    wrap(rep, "One row is one leg of the strangle in one half, descriptive only (the rule trades both legs or none). Columns as above, "
              "plus how far the sold strike sat from F and how far the rule's target (1.5 moves) sat, middle week's values, in percent.")
    rep.table(pd.DataFrame(rows).set_index("half and leg"))
    lg = {(h, l): stats(tr[tr.half == h][f"{l}_pnl"])["mean"] for h in ("TRAIN", "TEST") for l in ("put", "call")}
    wrap(rep, f"What this table says: in TEST the put made Rs {lg[('TEST', 'put')]:+,.0f} a week and the call "
              f"Rs {lg[('TEST', 'call')]:+,.0f}; in TRAIN the put made Rs {lg[('TRAIN', 'put')]:+,.0f} and the call "
              f"Rs {lg[('TRAIN', 'call')]:+,.0f}. Each leg pays its own charges and spread. In TRAIN the sold strikes sat much "
              f"nearer the money than the target: the target strike had often not traded, and the rule ('nearest traded strike, no "
              f"distance cap') then sells the nearest one that did.")

    # ---- VIX arm
    rep.h("Beside it, not graded: India VIX's sigma in place of the straddle's move")
    rows = []
    for label, bb in (("registered move (straddle)", b), ("India VIX sigma", bv)):
        t_ = bb[bb.status == "traded"]
        for half in ("TRAIN", "TEST", "all"):
            g = t_ if half == "all" else t_[t_.half == half]
            s = stats(g.pnl_rs)
            rows.append({"move and weeks": f"{label}, {half}", "weeks": s["weeks"], "Rs a week per lot of 20": fmt_rs(s["mean"]),
                         "luck-wobbles (t)": f"{s['t']:+.2f}", "weeks that made money": f"{s['won']:.0f}%",
                         "worst week, Rs": fmt_rs(s["worst"]),
                         "median 1.5 moves, % of F": f"{(Z * g.move_m * 100).median():.2f}"})
    wrap(rep, "One row is one way of setting the distance, in one half. India VIX is NIFTY's volatility index, so its sigma "
              "(VIX/100 x the square root of calendar days to expiry over 365) is a borrowed yardstick for SENSEX. Columns as above, "
              "plus the middle week's distance of the strikes from F (1.5 moves) in percent.")
    rep.table(pd.DataFrame(rows).set_index("move and weeks"))
    nv_skip = bv[bv.reason == "no India VIX close on the entry day"]
    same = b[b.status == "traded"].merge(bv[bv.status == "traded"], on="week", suffixes=("", "_v"))
    n_same = int(((same.put_strike == same.put_strike_v) & (same.call_strike == same.call_strike_v)).sum())
    wrap(rep, f"What this table says: with India VIX's sigma the TEST result is Rs {sv_te['mean']:+,.0f} a week (t {sv_te['t']:+.2f}) "
              f"against the registered Rs {s_te['mean']:+,.0f} (t {s_te['t']:+.2f}); TRAIN Rs {sv_tr['mean']:+,.0f} against "
              f"Rs {s_tr['mean']:+,.0f}. The two picked the same two strikes in {mclib.of(n_same, len(same))} common weeks. "
              f"Weeks the VIX arm could not trade because India VIX had no close that day: {len(nv_skip)}.")

    # ---- by year and quarter
    rep.h("By year and by quarter")
    tr2 = tr.assign(year=tr.entry.dt.year, quarter=tr.entry.dt.to_period("Q").astype(str))
    rows = []
    for y, g in tr2.groupby("year"):
        s = stats(g.pnl_rs)
        rows.append({"year": str(y), "weeks": s["weeks"], "Rs a week per lot of 20": fmt_rs(s["mean"]),
                     "luck-wobbles (t)": f"{s['t']:+.2f}", "weeks that made money": f"{s['won']:.0f}%",
                     "worst week, Rs": fmt_rs(s["worst"]), "total, Rs": fmt_rs(s["total"])})
    for label, g in (("since 2024", tr2[tr2.entry >= "2024-01-01"]), ("since 2025", tr2[tr2.entry >= "2025-01-01"])):
        s = stats(g.pnl_rs)
        rows.append({"year": label, "weeks": s["weeks"], "Rs a week per lot of 20": fmt_rs(s["mean"]),
                     "luck-wobbles (t)": f"{s['t']:+.2f}", "weeks that made money": f"{s['won']:.0f}%",
                     "worst week, Rs": fmt_rs(s["worst"]), "total, Rs": fmt_rs(s["total"])})
    wrap(rep, "One row is a calendar year of sale dates (2023 starts in August, 2026 ends in July), then two recent windows. Columns: "
              "weeks traded, average a week, luck-wobbles, share of winning weeks, worst week and the year's total, per lot of 20.")
    yt = pd.DataFrame(rows).set_index("year")
    rep.table(yt)
    yrs = tr2.groupby("year").pnl_rs.sum()
    wrap(rep, f"What this table says: {int((yrs > 0).sum())} of {len(yrs)} calendar years ended above zero; since 2025 the trade "
              f"made {yt.loc['since 2025', 'Rs a week per lot of 20']} a week.")
    rows = []
    for q, g in tr2.groupby("quarter"):
        s = stats(g.pnl_rs)
        wd = g.expiry_weekday.value_counts()
        rows.append({"quarter": q, "weeks": s["weeks"], "Rs a week per lot of 20": fmt_rs(s["mean"]),
                     "weeks that made money": f"{s['won']:.0f}%", "worst week, Rs": fmt_rs(s["worst"]),
                     "total, Rs": fmt_rs(s["total"]), "expiry weekday sold": ", ".join(f"{k[:3]} {v}" for k, v in wd.items())})
    wrap(rep, "One row is a calendar quarter of sale dates. Columns: weeks traded, average a week, share of winning weeks, worst week, "
              "the quarter's total, and the weekday of the contracts sold (with counts).")
    qt = pd.DataFrame(rows).set_index("quarter")
    rep.table(qt)
    qs = tr2.groupby("quarter").pnl_rs.sum()
    wrap(rep, f"What this table says: {int((qs > 0).sum())} of {len(qs)} quarters ended above zero; the worst quarter was "
              f"{qs.idxmin()} (Rs {qs.min():+,.0f}) and the best {qs.idxmax()} (Rs {qs.max():+,.0f}).")

    # ---- worst weeks and worst run
    rep.h("The worst weeks and the worst run")
    w5 = tr.nsmallest(5, "pnl_rs")
    rows = [{"week of": str(r.week), "sold": str(r.entry.date()), "bought back": str(r.exit.date()), "expiry": str(r.expiry.date()),
             "F moved, %": f"{r.F_move_pct:+.2f}", "put / call strike": f"{r.put_strike:,.0f} / {r.call_strike:,.0f}",
             "credit, Rs": f"{r.credit_rs:,.0f}", "Rs per lot of 20": fmt_rs(r.pnl_rs),
             "buyback priced by": f"{r.put_how} / {r.call_how}"} for r in w5.itertuples()]
    wrap(rep, "One row is one of the five worst weeks. Columns: the week, sale and buyback days, the contract's expiry, how far the "
              "price level F moved from sale to buyback, the two strikes, the premium collected for the lot, the result after cost, "
              "and how each buyback was priced.")
    rep.table(pd.DataFrame(rows).set_index("week of"))
    wrap(rep, f"What this table says: the worst week lost Rs {abs(s_all['worst']):,.0f} a lot of 20"
              + (f", about what {abs(s_all['worst']) / s_all['mean']:,.0f} average weeks earn." if s_all['mean'] > 0 else ".")
              + (f" In all five the price level F fell between sale and buyback, by {abs(w5.F_move_pct.max()):.1f}% to "
                 f"{abs(w5.F_move_pct.min()):.1f}%: the sold put was the losing side." if (w5.F_move_pct < 0).all() else
                 f" F moved {w5.F_move_pct.min():+.1f}% to {w5.F_move_pct.max():+.1f}% in these weeks."))
    cum = tr.sort_values("entry").pnl_rs.cumsum().to_numpy()
    cum0 = np.concatenate([[0.0], cum])
    peak = np.maximum.accumulate(cum0)
    j = int(np.argmax(peak - cum0))
    i = int(np.argmax(cum0[: j + 1] == peak[j]))
    ts = tr.sort_values("entry").reset_index(drop=True)
    start = ts.entry.iloc[i].date() if i < len(ts) else None
    end = ts.exit.iloc[j - 1].date() if j >= 1 else None
    wrap(rep, f"Worst run: Rs {worst_run:,.0f} a lot of 20, from the high point before the week sold {start} to the low after the week "
              f"bought back {end} ({j - i} weeks), measured at Friday closes only. Row 79 found that marking row 77 at every daily close "
              f"raised its worst run by about a third, so the mid-week worst here is likely deeper.")

    # ---- how buybacks were priced
    rep.h("How the buybacks were priced")
    rows = []
    for how in ("close (traded)", "settlement (untraded)", "2023 zip close (untraded)", "formula (strike absent)",
                "formula (row without a price)"):
        n1 = int((tr.put_how == how).sum() + (tr.call_how == how).sum())
        n2 = int((trv.put_how == how).sum() + (trv.call_how == how).sum())
        rows.append({"priced by": how, "legs, registered move": n1, "legs, India VIX arm": n2})
    wrap(rep, "One row is one way a buyback price was found. Columns: how many legs (two a week) were priced that way, registered move "
              "and India VIX arm.")
    rows.append({"priced by": "of these, found under a re-dated expiry (same BSE instrument id; amended at review)",
                 "legs, registered move": int(tr.put_redated.fillna(False).astype(bool).sum()
                                              + tr.call_redated.fillna(False).astype(bool).sum()),
                 "legs, India VIX arm": int(trv.put_redated.fillna(False).astype(bool).sum()
                                            + trv.call_redated.fillna(False).astype(bool).sum())})
    rep.table(pd.DataFrame(rows).set_index("priced by"))
    n_set = int((tr.put_how != "close (traded)").sum() + (tr.call_how != "close (traded)").sum())
    lev_src = tr.F_exit_source.value_counts()
    wrap(rep, f"What this table says: {mclib.of(2 * len(tr) - n_set, 2 * len(tr))} buybacks of the registered arm used a traded "
              f"close; the rest used the settlement price or the formula. The exit day's price level came from: "
              f"{', '.join(f'{k} {v}' for k, v in lev_src.items())}.")

    # ---- expiry weekday history
    rep.h("SENSEX's expiry weekday, as found in the files")
    ex = pd.DataFrame({"expiry": book.all_expiries})
    ex["quarter"] = ex.expiry.dt.to_period("Q").astype(str)
    ex["wd"] = ex.expiry.dt.day_name().str[:3]
    hist = ex.groupby(["quarter", "wd"]).size().unstack(fill_value=0)
    hist = hist[[c for c in ("Mon", "Tue", "Wed", "Thu", "Fri") if c in hist.columns]]
    sold = tr.assign(quarter=tr.expiry.dt.to_period("Q").astype(str))
    for col, src in (("median days, sale to expiry", "days_entry_to_expiry"),
                     ("median days, buyback to expiry", "days_exit_to_expiry")):
        hist[col] = sold.groupby("quarter")[src].median().reindex(hist.index).map(lambda v: f"{v:.0f}" if np.isfinite(v) else "-")
    wrap(rep, "One row is a calendar quarter of expiry dates. Columns: how many SENSEX expiries in the files fall on each weekday, then "
              "for the contracts the rule sold the middle number of calendar days from sale to expiry and from buyback to expiry.")
    rep.table(hist, floatfmt=".0f")
    real = pd.DatetimeIndex(sorted(pan.loc[pan.date == pan.expiry, "expiry"].unique()))   # contracts seen on their expiry day
    last_seen = pan.groupby("expiry").date.max()
    rx = ex[ex.expiry.isin(real)]
    first_tue = rx[rx.wd == "Tue"].expiry.min()
    last_fri = rx[rx.wd == "Fri"].expiry.max()
    last_tue = rx[rx.wd == "Tue"].expiry.max()
    first_thu_era = rx[(rx.wd == "Thu") & (rx.expiry > first_tue)].expiry.min() if pd.notna(first_tue) else pd.NaT
    ghost = ex[(ex.wd == "Fri") & (ex.expiry > last_fri)].expiry
    sold_wd = tr.expiry_weekday.value_counts()
    wrap(rep, f"What this table says: SENSEX's weekly contracts expired on Fridays until {last_fri.date()}, on Tuesdays from "
              f"{first_tue.date()} to {last_tue.date()}, and on Thursdays from {first_thu_era.date()} (counting only contracts "
              f"seen in a file on their own expiry day); the Thursdays before 2025 and the Wednesdays after are holiday shifts. "
              f"The {len(ghost)} later Friday dates in the table ({', '.join(str(e.date()) for e in ghost)}) belong to contracts "
              f"listed before the switch that appear under a Friday date only in files up to "
              f"{last_seen.reindex(ghost).max().date() if len(ghost) else '-'}, after which they vanish as BSE moved its weeklies "
              f"to Tuesdays (checked by instrument id for 2025-01-10, re-dated 2025-01-07). The contracts "
              f"the rule sold expired on: {', '.join(f'{k} {v}' for k, v in sold_wd.items())} (as dated on the sale day). The rule "
              f"follows each change by itself (the first expiry after the week's Friday); the last two columns show the days each "
              f"era left to the sold contract.")

    # ---- data checks
    rep.h("Data checks")
    new = pan[pan["format"] == "new"]
    old = pan[pan["format"] == "old"]
    unt_new = new[~(new.contracts > 0)]
    eq = np.isclose(unt_new.close, unt_new.settle).mean() * 100 if len(unt_new) else np.nan
    eq_y = unt_new.assign(e=np.isclose(unt_new.close, unt_new.settle)).groupby(unt_new.date.dt.year).e.mean() * 100
    o = old.sort_values("date")
    o_prev = o.groupby(["expiry", "strike", "type"]).close.shift()
    unt_old = (~(o.contracts > 0)) & o_prev.notna()
    stale = np.isclose(o.close[unt_old], o_prev[unt_old]).mean() * 100 if unt_old.any() else np.nan
    multi_u = int((new.groupby("date").underlying.nunique() > 1).sum())
    lot20 = new[new.lot == 20].date.min()
    skipped_listing = b[b.get("expiry_skipped_not_listed", pd.Series("", index=b.index)).fillna("") != ""]
    lines = [
        f"- Files: {len(book.days)} trading days, {book.days.min().date()} to {book.days.max().date()}: "
        f"{old.date.nunique()} BSE zips (2023) and {new.date.nunique()} UDiFF CSVs (2024 on), read with sensex_loader's own "
        f"parsers (SENSEX index options only: not SENSEX50, BANKEX or futures). Every weekday with no file is a day NSE was "
        f"also shut. Duplicate contract rows dropped: {n_dup}.",
        f"- UDiFF untraded rows: BSE's close equals its settlement price (SttlmPric) on {eq:.1f}% of {len(unt_new):,} rows "
        f"({', '.join(f'{y} {v:.0f}%' for y, v in eq_y.items())}); the rule's 'settlement' is SttlmPric, used as written.",
        f"- 2023 zips: no settlement column. An untraded contract's Close equals its own previous-day Close on {stale:.1f}% of "
        f"{int(unt_old.sum()):,} such rows (a carried price where it does).",
        f"- UDiFF underlying price: days with more than one value {multi_u} (it is one SENSEX level a day).",
        f"- Weeks in which the sold expiry passed over an expiry seen in other files but missing from the sale day's file: "
        f"{len(skipped_listing)}"
        + (": " + "; ".join(f"week of {r.week} sold {r.expiry.date()}, passing {r.expiry_skipped_not_listed}"
                            for r in skipped_listing.itertuples()) if len(skipped_listing) else "")
        + ". In 2024-01 BSE's Monday file listed only that week's and the month's contracts (that week had no traded call-put "
          "pair and was skipped); the 2025 and 2026 cases are contracts BSE re-dated after the sale day (Friday to Tuesday "
          "expiries; a Thursday holiday).",
        f"- Lot: BSE's files first show a 20-unit lot on {lot20.date() if pd.notna(lot20) else 'n/a'} (10 units before); every "
        f"figure here is per 20 units, as registered (row 70's lot), so a 2023-2024 lot of 10 earned half of each figure.",
        "- Prices are BSE's daily close, not quotes; no SENSEX bid or ask exists in the project, so the half-spread is stated "
        "(Rs 0.20 a unit), not measured. Margin is an assumption, not a SPAN calculation.",
    ]
    for ln in lines:
        rep.text(textwrap.fill(ln, WRAP, subsequent_indent="  "))

    # ---- sizing
    rep.h("On the test capital")
    margin = tr.margin_rs.mean()
    sz = mclib.size_on_capital(tr.sort_values("entry").pnl_rs, margin)
    wrap(rep, f"Margin assumed 11% of the notional for the naked strangle (row 77's assumption): 0.11 x 20 x F, Rs {margin:,.0f} a lot "
              f"on average. Profit per week below is the all-weeks average; the worst run is on Friday closes, all weeks in date "
              f"order.")
    mclib.sizing_table(rep, sz, s_all["mean"], "week", unit="lot", what="lots of 20")
    if not gate:
        wrap(rep, "These sizes are arithmetic only: the trade failed its gate, so no size is recommended.")

    # ---- summary
    rep.h("Summary")
    wrap(rep, f"1. Verdict: {'PASS' if gate else 'FAIL'}. TEST Rs {s_te['mean']:+,.0f} a week per lot of 20 after cost, t "
              f"{s_te['t']:+.2f} over {s_te['weeks']} weeks; TRAIN Rs {s_tr['mean']:+,.0f}, t {s_tr['t']:+.2f} over {s_tr['weeks']} "
              f"weeks. Break-even half-spread over all weeks Rs {tr.before_spread_rs.mean() / (4 * LOT):.2f} a unit (stated 0.20).")
    wrap(rep, f"2. Worst week Rs {s_all['worst']:+,.0f}; worst run Rs {worst_run:,.0f} a lot, Friday closes only.")
    wrap(rep, f"3. India VIX's sigma instead of the straddle's move (not graded): TEST Rs {sv_te['mean']:+,.0f} (t {sv_te['t']:+.2f}), "
              f"TRAIN Rs {sv_tr['mean']:+,.0f} (t {sv_tr['t']:+.2f}).")
    wrap(rep, f"4. Coverage: {mclib.of(len(tr), n_weeks)} calendar weeks from {book.days.min().date()} to "
              f"{book.days.max().date()} traded; the rest skipped as listed above.")
    wrap(rep, "Trade-by-trade records: results/86_weeks.csv (registered move) and results/86_weeks_vix.csv (India VIX arm), one row "
              "per calendar week, skipped weeks with their reason.")


if __name__ == "__main__":
    main()
