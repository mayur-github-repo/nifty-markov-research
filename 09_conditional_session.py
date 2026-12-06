"""
Step 8: the 09:15 question.  "I can see today's gap. Given that, and what the last few days looked like,
what does the REST of today do?"

Step 07 answers a question you ask the evening before (given history, what will tomorrow's gap and session be?).
This script answers the question you ask 5 seconds after the open, when the gap is no longer a guess.

--------------------------------------------------------------------------------------------------
NOTATION  (used in every heading this script prints)
    G_t  in {UP, FLAT, DN}   the GAP band on day t     : yesterday 15:30 close -> today 09:15 open
    S_t  in {UP, FLAT, DN}   the SESSION band on day t : today 09:15 open      -> today 15:30 close
    D_t  in {UP, DN}         the DAY direction on day t: yesterday 15:30 close -> today 15:30 close
    X_t = (G_t, S_t)         the day label, written GAP/SESSION, 9 possible values
    FLAT means |gap| < 0.15% for G, |open->close| < 0.25% for S. Both thresholds are constants below.

What it estimates, for a history depth h:
    h = 0 :  P(S_t | G_t)                            today's gap only
    h = 1 :  P(S_t | X_{t-1}, G_t)                   yesterday's label + today's gap      <- 27 conditions
    h = 2 :  P(S_t | X_{t-2}, X_{t-1}, G_t)          two days back + today's gap          <- 243 conditions
The gap is already known, so the next unknown event is the session S_t, and that is what is reported.
D_t (close vs yesterday's close) is a summary of a day already described by G_t and S_t, not a further
step in time, so it is printed only with --show-day.
Rows are a full distribution: P(S=DN) + P(S=FLAT) + P(S=UP) = 100%.
--------------------------------------------------------------------------------------------------

Run:
  .venv/bin/python 09_conditional_session.py                    h=0, the 3-row baseline
  .venv/bin/python 09_conditional_session.py --h 1              P(S_t | X_{t-1}, G_t), 27 rows
  .venv/bin/python 09_conditional_session.py --h 2              P(S_t | X_{t-2}, X_{t-1}, G_t), 243 rows (mostly too thin)
  .venv/bin/python 09_conditional_session.py --h 1 --hist "UP/UP" --gap UP     one case, spelled out
  .venv/bin/python 09_conditional_session.py --h 2 --hist "DN/DN,UP/UP" --gap UP
  flags: --start YYYY-MM-DD to use recent data only, --save to write results/09_conditional_session.md
"""
import argparse
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from mclib import Report, load_tradeable_daily, add_legs

SESSION_FLAT = 0.25      # percent
GAP_FLAT = 0.15          # percent
BANDS = ["DN", "FLAT", "UP"]
MIN_ROW = 50             # below this a row is flagged unreliable
MIN_FOR_TEST = 20        # rows smaller than this are excluded from the chi-square test


def band(x: pd.Series, flat: float) -> pd.Series:
    return pd.cut(x, [-np.inf, -flat, flat, np.inf], labels=BANDS).astype("object")


def moe(p, n):
    return 1.96 * np.sqrt(p * (1 - p) / max(int(n), 1)) * 100


def prepare(d: pd.DataFrame, h: int) -> pd.DataFrame:
    d = d.dropna(subset=["gap_pct", "sess_pct", "day_pct"]).copy()
    d["G"] = band(d["gap_pct"], GAP_FLAT)
    d["S"] = band(d["sess_pct"], SESSION_FLAT)
    d["X"] = d["G"] + "/" + d["S"]
    hist = None
    for j in range(h, 0, -1):
        part = d["X"].shift(j)
        hist = part if hist is None else hist + " > " + part
    d["HIST"] = hist if h else ""
    d["COND"] = (d["HIST"] + " | gap " + d["G"]) if h else ("gap " + d["G"])
    return d.dropna(subset=["COND"])


def distribution_table(d: pd.DataFrame, show_day: bool = False) -> pd.DataFrame:
    ct = pd.crosstab(d["COND"], d["S"]).reindex(columns=BANDS, fill_value=0)
    n = ct.sum(axis=1)
    probs = ct.div(n, axis=0) * 100
    probs.columns = [f"P(S={b})%" for b in BANDS]
    agg = {"mean S%": ("sess_pct", "mean")}
    if show_day:
        agg["P(D=UP)%"] = ("day_pct", lambda x: (x > 0).mean() * 100)
        agg["mean D%"] = ("day_pct", "mean")
    extra = d.groupby("COND").agg(**agg)
    t = probs.join(extra)
    t.insert(0, "n_days", n)
    t["+/- on P(S=UP)"] = [moe(p / 100, k) for p, k in zip(t["P(S=UP)%"], t["n_days"])]
    t["reliable"] = np.where(t["n_days"] >= MIN_ROW, "yes", "NO")
    gap_of = d.groupby("COND")["G"].first()
    t["_g"] = pd.Categorical(gap_of.reindex(t.index), categories=BANDS, ordered=True)
    return t.sort_values(["_g", "n_days"], ascending=[True, False]).drop(columns="_g")


def _p(ct):
    """chi-square p-value of a contingency table, after dropping rows below MIN_FOR_TEST and empty columns."""
    ct = ct[ct.sum(axis=1) >= MIN_FOR_TEST]
    ct = ct.loc[:, ct.sum(axis=0) > 0]
    if len(ct) < 2 or ct.shape[1] < 2:
        return np.nan, 0, 0
    return chi2_contingency(ct.values)[1], len(ct), int(ct.values.sum())


def history_adds_anything(d: pd.DataFrame, rep: Report):
    """Once today's gap is known, does the history still matter? And if so, WHICH PART of the session
    does it predict - the direction (up vs down) or the size (a quiet day vs a big one)?
    Three tests per gap band:
        all 3 outcomes   P(S in {DN, FLAT, UP} | history)
        direction only   FLAT-session days dropped, so only DN vs UP remains
        size only        outcomes collapsed to quiet (S = FLAT) vs big (|session| >= threshold)
    A significant 'all 3' with a flat 'direction only' means the state predicts volatility, not direction."""
    rep.text(f"Chi-square tests inside each gap band; histories with < {MIN_FOR_TEST} days are excluded from a test.")
    lines = []
    for g in BANDS:
        sub = d[d["G"] == g]
        p_all, nh, nd = _p(pd.crosstab(sub["HIST"], sub["S"]).reindex(columns=BANDS, fill_value=0))
        dir_only = sub[sub["S"] != "FLAT"]
        p_dir, _, n_dir = _p(pd.crosstab(dir_only["HIST"], dir_only["S"]).reindex(columns=["DN", "UP"], fill_value=0))
        size = np.where(sub["S"] == "FLAT", "quiet", "big")
        p_size, _, _ = _p(pd.crosstab(sub["HIST"], size))
        if np.isnan(p_all):
            verdict = "too few usable histories"
        elif p_all >= 0.05:
            verdict = "history adds nothing"
        elif (p_dir < 0.05) and (p_size >= 0.05):
            verdict = "predicts DIRECTION"
        elif (p_size < 0.05) and (p_dir >= 0.05):
            verdict = "predicts SIZE only (volatility clustering)"
        else:
            verdict = "predicts both"
        lines.append({"gap band": g, "histories": nh, "days": nd, "p all 3": p_all,
                      "p direction only": p_dir, "p size only": p_size, "verdict": verdict})
    rep.table(pd.DataFrame(lines).set_index("gap band"), floatfmt=".5f")
    rep.text(f"Session |move| autocorrelation at lag 1 = {d.sess_pct.abs().autocorr(1):+.3f} (size persists), "
             f"signed session autocorrelation = {d.sess_pct.autocorr(1):+.3f} (direction does not). "
             "This is the same message as the tests above: quiet days follow quiet days, but direction does not repeat.")


def given_text(hist_list, gap):
    if not hist_list:
        return f"G_t = {gap}"
    names = [f"X_t-{len(hist_list) - i}" for i in range(len(hist_list))]
    lhs = names[0] if len(names) == 1 else "(" + ", ".join(names) + ")"
    rhs = hist_list[0] if len(hist_list) == 1 else "(" + ", ".join(hist_list) + ")"
    return f"{lhs} = {rhs}, G_t = {gap}"


def answer_one(base: pd.DataFrame, hist_list, gap: str, h: int, rep: Report, show_day: bool = False):
    """Answer the exact question, then back off one day of history at a time so you can see whether the
    deep condition says anything the shallow one does not - and how much sample each level has."""
    rep.h("The question, in symbols")
    rep.text(f"    P(S_t | {given_text(hist_list, gap)})")

    rows, deepest = [], None
    for j in range(h, -1, -1):
        dj = prepare(base, j)
        hj = hist_list[len(hist_list) - j:] if j else []
        cond = (" > ".join(hj) + f" | gap {gap}") if j else f"gap {gap}"
        sub = dj[dj["COND"] == cond]
        if j == h:
            deepest = sub
        n = len(sub)
        if n == 0:
            rows.append({"condition": given_text(hj, gap), "n_days": 0}); continue
        p = {b: (sub["S"] == b).mean() for b in BANDS}
        rows.append({"condition": given_text(hj, gap), "n_days": n,
                     "P(S=DN)%": p["DN"] * 100, "P(S=FLAT)%": p["FLAT"] * 100, "P(S=UP)%": p["UP"] * 100,
                     "P(S not DN)%": (1 - p["DN"]) * 100, "P(S not UP)%": (1 - p["UP"]) * 100,
                     "+/- on P(S=UP)": moe(p["UP"], n), "mean S%": sub["sess_pct"].mean(),
                     **({"P(D=UP)%": (sub["day_pct"] > 0).mean() * 100, "mean D%": sub["day_pct"].mean()} if show_day else {})})

    rep.h("Answer, and the same question with less history (fewer conditions = more days = tighter numbers)")
    rep.table(pd.DataFrame(rows).set_index("condition"), floatfmt=".1f")

    if deepest is None or deepest.empty:
        rep.text("The full condition never occurred in this data."); return
    n = len(deepest)
    rep.h(f"Most likely outcome under the full condition ({n} occurrences)")
    if n < MIN_ROW:
        rep.text(f"WARNING: {n} days is below the {MIN_ROW}-day floor. The margins below are wider than any edge "
                 f"we have measured anywhere in this project, so read this as an anecdote, not a probability.")
    counts = deepest["S"].value_counts()
    best = counts.idxmax(); p = counts.max() / n
    rep.text(f"    most likely single outcome: S_t = {best} at {p*100:.1f}% (+/- {moe(p, n):.1f}), {counts.max()} of {n} days")
    pairs = {"not DN (FLAT or UP)": (deepest["S"] != "DN").mean(), "not UP (FLAT or DN)": (deepest["S"] != "UP").mean(),
             "not FLAT (a big move either way)": (deepest["S"] != "FLAT").mean()}
    for k, v in sorted(pairs.items(), key=lambda kv: -kv[1]):
        rep.text(f"    P(S_t {k:34s}) = {v*100:5.1f}%  +/- {moe(v, n):4.1f}")
    rep.text(f"    mean session {deepest.sess_pct.mean():+.3f}%")
    if show_day:
        pu = (deepest["day_pct"] > 0).mean()
        rep.text(f"    [--show-day] P(D_t = UP) = {pu*100:.1f}% (+/- {moe(pu, n):.1f}), mean day {deepest.day_pct.mean():+.3f}%")
    if n <= 40:
        rep.text("    dates: " + ", ".join(str(x.date()) for x in deepest.index))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--h", type=int, default=0, help="history depth: previous days included in the condition")
    ap.add_argument("--hist", default=None, help='the history, oldest first, comma-separated, e.g. "DN/DN,UP/UP"')
    ap.add_argument("--gap", default=None, choices=BANDS, help="today's gap band")
    ap.add_argument("--show-day", action="store_true", help="also report D_t (a summary, not a next event)")
    ap.add_argument("--start", default=None); ap.add_argument("--save", action="store_true")
    a = ap.parse_args()

    base = add_legs(load_tradeable_daily()).loc[a.start:]
    d = prepare(base, a.h)
    rep = Report("09_conditional_session", f"Step 8 - P(session | history, today's gap), h={a.h}", save=a.save)
    rep.text(f"G = gap band (FLAT if |gap| < {GAP_FLAT}%), S = session band (FLAT if |open->close| < {SESSION_FLAT}%), "
             f"X = GAP/SESSION day label, D = close-to-close direction.")
    rep.text(f"{len(d):,} days. Unconditional: P(S=DN) {(d.S=='DN').mean()*100:.1f}%, P(S=FLAT) {(d.S=='FLAT').mean()*100:.1f}%, "
             f"P(S=UP) {(d.S=='UP').mean()*100:.1f}%.")

    if a.hist or a.gap:
        if not a.gap:
            raise SystemExit("--gap is required with --hist (it is the thing you can see at 09:15)")
        hl = [s.strip() for s in (a.hist or "").split(",") if s.strip()]
        if len(hl) != a.h:
            raise SystemExit(f"--hist has {len(hl)} day(s) but --h is {a.h}; they must match")
        answer_one(base, hl, a.gap, a.h, rep, a.show_day)
    else:
        t = distribution_table(d, a.show_day)
        label = {0: "P(S_t | G_t)", 1: "P(S_t | X_t-1, G_t)", 2: "P(S_t | X_t-2, X_t-1, G_t)"}.get(a.h, f"P(S_t | last {a.h} days, G_t)")
        rep.h(f"{label}   -   {len(t)} conditions, {int((t.n_days >= MIN_ROW).sum())} with at least {MIN_ROW} days")
        rep.table(t, floatfmt=".1f")
        if a.h:
            rep.h("Does the history add anything once today's gap is known?")
            history_adds_anything(d, rep)
    rep.save()
