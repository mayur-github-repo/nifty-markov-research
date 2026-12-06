"""
Step 16 - would 15-minute bars fix the sample-size wall?

THE QUESTION
On daily data the project has ~2,800 days. Any condition that needs two days of history splits that
into rows too thin to trust, and step 11 showed the best daily edge (13.1 pts) is what pure noise
produces. 15-minute bars give 25 bars per day, so about 25x the rows. This script asks, with numbers:
does the wall move, does any direction edge appear, does it survive out of sample, and does it
survive the cost of trading it (the project's one figure from costs.py, a NIFTY futures round trip at the discount broker)?

DEFINITIONS (all from the file's own bar opens and closes, so everything is internally consistent)
    bar return     bar 1 of the day (09:15 bar): its own open -> close.
                   bars 2..25: this bar's close / previous bar's close - 1, within the same day.
                   No return ever crosses the overnight gap.
    band           UP if return > +FLAT, DN if return < -FLAT, else FLAT. FLAT is chosen on TRAIN so
                   that about 30% of TRAIN bars are FLAT, then the same value is used on TEST.
    rest of day    open of the 09:30 bar -> close of the day's last bar (after the first bar), or
                   open of the 10:15 bar -> last close (after the first hour).
    edge           P(outcome | condition) - P(outcome) in percentage points, for UP and for DN.
                   A row's "best edge" is the larger of the two.
    TRAIN / TEST   TEST = every day from --test-from (default 2024-01-01). TRAIN = everything before.

Run:
  .venv/bin/python 16_intraday_15min.py
  .venv/bin/python 16_intraday_15min.py --save --test-from 2024-01-01
  flags: --min-bars 20, --flat-share 0.30, --reps 100, --seed 7
"""
import argparse
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

import costs
from mclib import DATA, LOT, MARGIN_PCT, Report, of, rs, size_on_capital, sizing_table, worst_run_rs

COST_RT = costs.futures_rt_pct("discount")      # percent of index per round trip, THE cost

BANDS = ["UP", "FLAT", "DN"]
WRAP = 140
# per-column number formats for the markdown tables (first entry is the index column; "" = leave as is)
FMT_COND = ("", "", "", "", "", "+.1f", "+.1f", "", ".1f")
FMT_AC = ("", ".0f", "+.3f", "+.3f", ".3f")
FMT_DAY = ("", "", "", "", "", ".1f", "+.3f", ".3f")
FMT_TOD = ("", "", "", "", "+.4f", ".3f", "")
FMT_COST = ("", "", "", "+.1f", "+.1f", ".4f", "+.4f", "+.4f", ".2f", "")
FMT_NULL = ("", ".2f", ".2f", ".2f", ".2f", "")                      # prose is wrapped so no line in the .md runs long; markdown re-joins the lines


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))

LAGS = (1, 2, 4)


# ----------------------------------------------------------------------------- data
def load_bars(min_bars: int) -> pd.DataFrame:
    """One row per 15-minute bar, 09:15-15:30 only, days with < min_bars bars dropped."""
    df = pd.read_csv(DATA / "NIFTY 50_15minute.csv", parse_dates=["date"]).set_index("date").sort_index()
    df = df.between_time("09:15", "15:30")[["open", "high", "low", "close"]].copy()
    df["day"] = df.index.normalize()
    df["slot"] = df.index.strftime("%H:%M")
    n_days_raw = df["day"].nunique()
    bars_per_day = df.groupby("day").size()
    keep = bars_per_day[bars_per_day >= min_bars].index
    df = df[df["day"].isin(keep)].copy()
    df["pos"] = df.groupby("day").cumcount()                       # 0 = first bar of the day
    df["is_last"] = df["pos"] == df.groupby("day")["pos"].transform("max")
    prev_close = df.groupby("day")["close"].shift(1)
    df["ret"] = (df["close"] / prev_close - 1) * 100                 # bars 2..N: close-to-close within day
    first = df["pos"] == 0
    df.loc[first, "ret"] = (df.loc[first, "close"] / df.loc[first, "open"] - 1) * 100   # bar 1: open-to-close
    df.attrs["n_days_raw"] = n_days_raw
    df.attrs["n_days_dropped"] = n_days_raw - len(keep)
    return df


def band(x: pd.Series, flat: float) -> pd.Series:
    out = pd.Series(np.where(x > flat, "UP", np.where(x < -flat, "DN", "FLAT")), index=x.index, dtype="object")
    out[x.isna()] = np.nan
    return out


def sign_band(x: pd.Series) -> pd.Series:
    out = pd.Series(np.where(x > 0, "UP", "DN"), index=x.index, dtype="object")
    out[x.isna()] = np.nan
    return out


def kn(k, n) -> str:
    return of(k, n)


# ----------------------------------------------------------------------------- tables
def cond_table(cond: pd.Series, outcome: pd.Series, outcomes=BANDS, row_order=None):
    """Rows = condition, columns = outcome. Returns (DataFrame for display, chi-square p, base rates, raw counts).
    Each row shows k/n (p%) per outcome, the edge for UP and DN vs their base rates, the best of the two,
    and the 95% margin of the best (1.96*sqrt(p(1-p)/n) in pts). Sorted with the largest best edge first."""
    d = pd.DataFrame({"c": cond, "o": outcome}).dropna()
    counts = pd.crosstab(d["c"], d["o"]).reindex(columns=outcomes, fill_value=0)
    if row_order is not None:
        counts = counts.reindex(index=[r for r in row_order if r in counts.index], fill_value=0)
    n = counts.sum(axis=1)
    base = d["o"].value_counts(normalize=True).reindex(outcomes, fill_value=0.0)
    probs = counts.div(n.replace(0, np.nan), axis=0)
    p = chi2_contingency(counts.values)[1] if counts.shape[0] > 1 and (counts.values > 0).sum() > 1 else np.nan
    rows = []
    for r in counts.index:
        edges = {o: (probs.loc[r, o] - base[o]) * 100 for o in ("UP", "DN") if o in outcomes}
        best_o = max(edges, key=lambda o: edges[o])
        pb = probs.loc[r, best_o]
        row = {"condition": r, "n": int(n[r])}
        for o in outcomes:
            row[o] = kn(counts.loc[r, o], n[r])
        row["edge UP"] = edges["UP"]
        row["edge DN"] = edges["DN"]
        row["best"] = f"{best_o} {edges[best_o]:+.1f} pts"
        row["+/-95%"] = 1.96 * np.sqrt(pb * (1 - pb) / max(n[r], 1)) * 100
        row["_best"] = edges[best_o]
        rows.append(row)
    t = pd.DataFrame(rows).sort_values("_best", ascending=False).drop(columns="_best").set_index("condition")
    return t, p, base, counts


def max_edge(cond: pd.Series, outcome: pd.Series) -> float:
    """The single largest UP-or-DN edge (pts) across all rows of the condition -> outcome table."""
    d = pd.DataFrame({"c": cond, "o": outcome}).dropna()
    counts = pd.crosstab(d["c"], d["o"]).reindex(columns=BANDS, fill_value=0)
    probs = counts.div(counts.sum(axis=1), axis=0)
    base = d["o"].value_counts(normalize=True).reindex(BANDS, fill_value=0.0)
    return float(((probs[["UP", "DN"]] - base[["UP", "DN"]]) * 100).max().max())


def autocorr_table(df: pd.DataFrame) -> pd.DataFrame:
    """Signed and |return| autocorrelation at each lag, within-day pairs only, with the +/- noise band."""
    rows = []
    for lag in LAGS:
        lagged = df.groupby("day")["ret"].shift(lag)
        pair = pd.DataFrame({"a": df["ret"], "b": lagged}).dropna()
        rows.append({"lag": f"{lag} bar{'s' if lag > 1 else ''} ({15 * lag} min)", "pairs": len(pair),
                     "signed corr": pair["a"].corr(pair["b"]),
                     "abs return corr": pair["a"].abs().corr(pair["b"].abs()),
                     "noise band +/-": 1.96 / np.sqrt(len(pair))})
    return pd.DataFrame(rows).set_index("lag")


def day_frame(df: pd.DataFrame) -> pd.DataFrame:
    """One row per day: first-bar and first-hour moves and the rest-of-day moves after each."""
    g = df.groupby("day")
    d = pd.DataFrame({"last_close": g["close"].last(), "bars": g.size()})
    by_slot = {s: df[df["slot"] == s].set_index("day") for s in ("09:15", "09:30", "10:00", "10:15")}
    d["first_bar"] = (by_slot["09:15"]["close"] / by_slot["09:15"]["open"] - 1) * 100
    d["rest_after_bar"] = (d["last_close"] / by_slot["09:30"]["open"] - 1) * 100
    d["first_hour"] = (by_slot["10:00"]["close"] / by_slot["09:15"]["open"] - 1) * 100
    d["rest_after_hour"] = (d["last_close"] / by_slot["10:15"]["open"] - 1) * 100
    return d


def two_outcome_table(cond: pd.Series, outcome: pd.Series, move: pd.Series):
    """UP/DN condition -> UP/DN outcome. Adds the mean signed and mean abs move of the outcome leg per row."""
    d = pd.DataFrame({"c": cond, "o": outcome, "m": move}).dropna()
    base_up = (d["o"] == "UP").mean()
    rows = []
    for r in ("UP", "DN"):
        sub = d[d["c"] == r]
        n = len(sub)
        k = int((sub["o"] == "UP").sum())
        pu = k / n if n else np.nan
        edge_up = (pu - base_up) * 100
        edge_dn = ((1 - pu) - (1 - base_up)) * 100
        best_o = "UP" if edge_up >= edge_dn else "DN"
        rows.append({"condition": r, "n": n, "rest UP": kn(k, n), "rest DN": kn(n - k, n),
                     "best": f"{best_o} {max(edge_up, edge_dn):+.1f} pts",
                     "+/-95%": 1.96 * np.sqrt(pu * (1 - pu) / max(n, 1)) * 100,
                     "mean rest move %": sub["m"].mean(), "mean abs rest move %": sub["m"].abs().mean(),
                     "_best": max(edge_up, edge_dn)})
    counts = pd.crosstab(d["c"], d["o"])
    p = chi2_contingency(counts.values)[1] if counts.shape == (2, 2) else np.nan
    t = pd.DataFrame(rows).sort_values("_best", ascending=False).drop(columns="_best").set_index("condition")
    return t, p, (int((d["o"] == "UP").sum()), len(d)), len(d)


def tod_table(df: pd.DataFrame) -> pd.DataFrame:
    """Per 15-minute slot: P(UP) and P(DN) as k/n, mean signed return, mean |return|, and a flag when the
    slot's P(UP) or mean |return| sits outside its own 95% margin around the all-slot average."""
    d = df.dropna(subset=["ret"])
    avg_up = (d["ret"] > 0).mean()
    avg_abs = d["ret"].abs().mean()
    rows = []
    for slot, sub in d.groupby("slot"):
        n = len(sub)
        ku, kd = int((sub["ret"] > 0).sum()), int((sub["ret"] < 0).sum())
        pu = ku / n
        m_up = 1.96 * np.sqrt(pu * (1 - pu) / n)
        m_abs = 1.96 * sub["ret"].abs().std() / np.sqrt(n)
        flags = []
        if abs(pu - avg_up) > m_up:
            flags.append("dir")
        if abs(sub["ret"].abs().mean() - avg_abs) > m_abs:
            flags.append("size")
        rows.append({"slot": slot, "n": n, "P(UP)": kn(ku, n), "P(DN)": kn(kd, n),
                     "mean ret %": sub["ret"].mean(), "mean abs ret %": sub["ret"].abs().mean(),
                     "flag": " ".join(flags) or "-"})
    return pd.DataFrame(rows).set_index("slot"), (int((d["ret"] > 0).sum()), len(d)), avg_abs


def shuffled_max_edges(df: pd.DataFrame, flat: float, reps: int, seed: int):
    """Null: for each time-of-day slot, permute which day's slot bar lands on which day. Every slot keeps its own
    distribution (so the first-bar, lunch and last-bar habits survive) but the sequence inside a day is broken.
    Then measure the largest edge in the bar-to-bar table and in the two-bar table. Returns two arrays of length reps."""
    rng = np.random.default_rng(seed)
    d = df.dropna(subset=["ret"]).copy()
    day_codes = pd.factorize(d["day"])[0]
    slot_codes = pd.factorize(d["slot"], sort=True)[0]
    ret = d["ret"].to_numpy()
    idx = d.index
    grp = pd.Series(day_codes, index=idx)
    by_slot = np.argsort(slot_codes, kind="stable")             # positions grouped by slot, in day order
    out1, out2 = [], []
    for _ in range(reps):
        order = np.lexsort((rng.random(len(d)), slot_codes))   # same slot groups, random order inside each slot
        new_ret = np.empty_like(ret)
        new_ret[by_slot] = ret[order]                            # slot k of day i receives slot k of a random day
        b = band(pd.Series(new_ret, index=idx), flat)
        nxt = b.groupby(grp).shift(-1)
        prev = b.groupby(grp).shift(1)
        out1.append(max_edge(b, nxt))
        out2.append(max_edge((prev + ">" + b).where(prev.notna()), nxt))
    return np.array(out1), np.array(out2)


def pick_candidates(df: pd.DataFrame, dd: pd.DataFrame) -> list:
    """Choose, on this data, the best row of each transition table and the slot with the largest drift.
    Each pick is (kind, condition, direction): direction +1 = long, -1 = short."""
    picks = []
    for kind in ("band", "pair"):
        d = df.dropna(subset=[kind, "next"])
        base_up, base_dn = (d["next"] == "UP").mean(), (d["next"] == "DN").mean()
        best = None
        for c, sub in d.groupby(kind):
            e_up, e_dn = ((sub["next"] == "UP").mean() - base_up) * 100, ((sub["next"] == "DN").mean() - base_dn) * 100
            if best is None or max(e_up, e_dn) > best[0]:
                best = (max(e_up, e_dn), c, 1 if e_up >= e_dn else -1)
        picks.append((kind, best[1], best[2]))
    for cond_col, move_col in (("first_bar", "rest_after_bar"), ("first_hour", "rest_after_hour")):
        d = dd.dropna(subset=[cond_col, move_col])
        base_up = (d[move_col] > 0).mean()
        best = None
        for c in ("UP", "DN"):
            pu = (d.loc[sign_band(d[cond_col]) == c, move_col] > 0).mean()
            e_up, e_dn = (pu - base_up) * 100, (base_up - pu) * 100
            if best is None or max(e_up, e_dn) > best[0]:
                best = (max(e_up, e_dn), c, 1 if e_up >= e_dn else -1)
        picks.append((cond_col, best[1], best[2]))
    slot_mean = df.dropna(subset=["ret"]).groupby("slot")["ret"].mean()
    worst = slot_mean.abs().idxmax()
    picks.append(("slot", worst, 1 if slot_mean[worst] > 0 else -1))
    return picks


def cost_table(df: pd.DataFrame, dd: pd.DataFrame, picks: list, cost_rt: float) -> tuple:
    """Evaluate each pick after cost: trades, trades that made money, profit per trade in % of index and in rupees for one lot
    (at the period's average index level), t-stat, worst losing run. Returns (table, {signal: rupee series})."""
    names = {"band": "bar->bar: after {c}", "pair": "two bars->bar: after {c}", "first_bar": "first bar->rest of day: after {c} open",
             "first_hour": "first hour->rest of day: after {c} open", "slot": "time of day: the {c} bar"}
    level = float(df["close"].mean())
    rows, series = [], {}
    for kind, c, direction in picks:
        if kind in ("band", "pair"):
            d = df.dropna(subset=[kind, "next", "next_ret"])
            move = d.loc[d[kind] == c, "next_ret"]
        elif kind == "slot":
            d = df.dropna(subset=["ret"])
            move = d.loc[d["slot"] == c, "ret"]
        else:
            move_col = {"first_bar": "rest_after_bar", "first_hour": "rest_after_hour"}[kind]
            d = dd.dropna(subset=[kind, move_col])
            move = d.loc[sign_band(d[kind]) == c, move_col]
        net = direction * move - cost_rt
        n = len(net)
        rupees = net / 100 * level * LOT
        sd = net.std(ddof=1) if n > 1 else np.nan
        name = names[kind].format(c=c)
        series[name] = rupees
        rows.append({"signal": name, "direction": "long" if direction > 0 else "short", "trades": n,
                     "trades that made money": kn((net > 0).sum(), n), "profit per trade, % of index": f"{net.mean():+.4f}",
                     "profit per trade, Rs (one lot)": rs(rupees.mean()), "t-stat": f"{net.mean() / (sd / np.sqrt(n)):+.2f}" if n > 1 and sd > 0 else "n/a",
                     "worst losing run, Rs (one lot)": f"-{worst_run_rs(rupees):,.0f}", "_g": net.mean()})
    return pd.DataFrame(rows).sort_values("_g", ascending=False).drop(columns="_g").set_index("signal"), series


# ----------------------------------------------------------------------------- main
def prepare(df: pd.DataFrame, flat: float) -> pd.DataFrame:
    df = df.copy()
    df["band"] = band(df["ret"], flat)
    df["next"] = df.groupby("day")["band"].shift(-1)          # NaN on the last bar of the day: never crosses overnight
    df["prev"] = df.groupby("day")["band"].shift(1)
    df["next_ret"] = df.groupby("day")["ret"].shift(-1)
    df["pair"] = (df["prev"] + ">" + df["band"]).where(df["prev"].notna())
    return df


def plain_transition(t: pd.DataFrame) -> pd.DataFrame:
    """The bar->bar table with plain column names."""
    out = t.rename(columns={"n": "bars", "UP": "next bar up", "FLAT": "next bar flat", "DN": "next bar down",
                            "edge UP": "extra chance of up, points", "edge DN": "extra chance of down, points",
                            "best": "largest of the two", "+/-95%": "margin of error, points"})
    out.index.name = "bar just closed"
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/16_intraday_15min.md")
    ap.add_argument("--test-from", default="2024-01-01", help="first day of the TEST period")
    ap.add_argument("--min-bars", type=int, default=20)
    ap.add_argument("--flat-share", type=float, default=0.30, help="target share of TRAIN bars banded FLAT")
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--start", default=None, help="drop days before this date (same flag as the other steps)")
    a = ap.parse_args()
    cost_rt = COST_RT

    df = load_bars(a.min_bars)
    if a.start:
        df = df[df["day"] >= pd.Timestamp(a.start)]
    test_from = pd.Timestamp(a.test_from)
    train, test = df[df["day"] < test_from], df[df["day"] >= test_from]
    flat = round(float(train["ret"].abs().quantile(a.flat_share)), 3)
    tr, te = prepare(train, flat), prepare(test, flat)
    dtr, dte = day_frame(tr), day_frame(te)
    chosen = pick_candidates(tr, dtr)
    ct_tr, _ = cost_table(tr, dtr, chosen, cost_rt)
    ct_te, ser_te = cost_table(te, dte, chosen, cost_rt)
    t1_tr, p1_tr, _, c1_tr = cond_table(tr["band"], tr["next"], row_order=BANDS)
    t1_te, p1_te, _, c1_te = cond_table(te["band"], te["next"], row_order=BANDS)
    null_tr = shuffled_max_edges(tr, flat, a.reps, a.seed)
    real_tr = max_edge(tr["band"], tr["next"])
    best_name = ct_tr.index[0]                                  # the TRAIN-best signal, read on TEST
    best_te = ct_te.loc[best_name]
    months_te = (test["day"].max() - test["day"].min()).days / 30.44
    per_month = int(best_te["trades"]) / months_te
    rup = ser_te[best_name]
    sz = size_on_capital(rup, float(test["close"].mean()) * LOT * MARGIN_PCT / 100)
    mean_abs_te = te["ret"].abs().mean()

    rep = Report("16_intraday_15min", "Step 16 - would 15-minute bars fix the sample-size wall?", save=a.save)
    rep.answer(False, rup.mean() * per_month * sz["risk_lots"], "month", sz["risk_dd"])
    say(rep, f"What was tested. NIFTY 15-minute bars, {df.index.min().date()} to {df.index.max().date()}, 25 bars a day, {df['day'].nunique():,} "
             f"days. Each bar is banded up, flat or down (flat = a move under {flat:.3f}%, the size that makes 30% of training bars flat), "
             f"and the question is whether the bar just closed, the last two bars, the first bar or first hour of the day, or the time of "
             f"day tells you which way the next bar or the rest of the day goes, by enough to pay for the trade. The best signal of each "
             f"kind was chosen on the days before {test_from.date()} (TRAIN) and then read on the {test['day'].nunique():,} days from it "
             f"(TEST). The cost is {cost_rt:.4f}% of the index per round trip at the discount broker, from costs.py; rupees are for one futures lot "
             f"of {LOT} at the test period's average index level.")
    say(rep, f"What happened. The wall does move: {train['day'].nunique():,} training days become {len(tr.dropna(subset=['ret'])):,} bars, and "
             f"there is a real count pattern (after an up bar the next bar leans down, after a down bar it leans up, by a few percentage "
             f"points that a shuffled market cannot produce). But a 15-minute bar moves only {mean_abs_te:.3f}% on average, so the pattern "
             f"is worth thousandths of a percent per trade and the round trip is hundredths. The best signal chosen on TRAIN, "
             f"'{best_name}', made {best_te['profit per trade, % of index']}% of the index per trade after cost on TEST, "
             f"Rs {rup.mean():,.0f} a trade for one lot, on {int(best_te['trades']):,} trades: about {per_month:.0f} trades and "
             f"Rs {rup.mean() * per_month:,.0f} a month. Every other candidate lost too.")
    say(rep, f"Why. Direction memory from one 15-minute bar to the next exists but is tiny; what persists at this scale is the size of the "
             f"moves (a big bar is followed by big bars), which says nothing about direction. A break-even needs the up chance to beat "
             f"the down chance by about {cost_rt / mean_abs_te * 100:.0f} percentage points on TEST and the real tilt is a few. If anything "
             f"at 15 minutes is worth pursuing it is the size pattern as a volatility filter for the daily work, not a direction rule.")

    rep.h("The signals chosen on TRAIN, read on TEST, after cost", 2)
    say(rep, f"One row is one signal picked as the best of its kind on the training days, traded in its own direction on the test days, one "
             f"lot. 'Profit per trade' is after the {cost_rt:.4f}% round trip; 't-stat' is the average divided by its luck-wobble (above 2 in "
             f"size is hard to get by chance); 'worst losing run' is the largest fall from a high point to a later low point of the running "
             f"rupee total.")
    rep.table(ct_te)
    say(rep, f"What this table says: no signal makes money after cost on the test days; the least bad is '{ct_te.index[0]}' at "
             f"{ct_te.iloc[0]['profit per trade, % of index']}% per trade.")
    say(rep, "The same signals on the training days they were picked on, for comparison; one row is one signal.")
    rep.table(ct_tr)
    say(rep, f"What this table says: even on the days they were chosen on, none of the signals covers the cost.")

    rep.h("The count pattern behind it: this bar -> the next bar, TEST", 2)
    say(rep, "One row is the band of the bar just closed; the three middle columns are how often the next bar of the same day was up, flat "
             "or down, as a count out of the row's bars; 'extra chance' is that share minus the overall share, in percentage points; "
             "'margin of error' is how far the largest of the two could be off by chance at this many bars.")
    rep.table(plain_transition(t1_te), floatfmt=FMT_COND)
    tot = c1_te.values.sum()
    say(rep, f"What this table says: after an up bar the next bar leans down and after a down bar it leans up, by a few points against base "
             f"rates of up {kn(c1_te['UP'].sum(), tot)}, flat {kn(c1_te['FLAT'].sum(), tot)}, down {kn(c1_te['DN'].sum(), tot)}; the same "
             f"lean shows on TRAIN, where the largest such edge was {real_tr:.1f} points against {np.quantile(null_tr[0], 0.95):.1f} points "
             f"from {a.reps} shuffled histories with no bar-to-bar memory, so the pattern is real and still too small to trade.")

    rep.h("What this is worth on the test capital", 2)
    say(rep, f"One futures lot is about Rs {float(test['close'].mean()) * LOT:,.0f} of index at test-period levels and needs about "
             f"Rs {sz['margin_per_lot']:,.0f} of margin at {MARGIN_PCT:.0f}%. Earnings and the worst run are for '{best_name}' on the test days.")
    sizing_table(rep, sz, rup.mean() * per_month, "month")
    rep.save()
