"""
Step 17 - turn-of-month long in NIFTY: the one pre-registered calendar rule.

THE QUESTION
research/features-that-work.md names exactly one strategy in the daily-bars-plus-calendar class with top-journal
international evidence (Etula et al., RFS 2020), peer-reviewed Indian in-sample support (Maher & Parikh 2013) and a
turnover that a 0.10% round trip can survive: buy the index at the close two sessions before the month ends, sell it
at the close three sessions into the new month. This script runs that rule, frozen as written there, on the Kaggle
daily file, and grades it on the four out-of-sample pass criteria. Nothing is tuned. If it fails, the calendar search
stops.

THE SPEC (copied verbatim from research/features-that-work.md, "One strategy to follow"; do not change it)

| Item | Specification |
|---|---|
| Instrument | NIFTY front-month futures, long only; if it expires (last Tuesday) inside the window, use the next month. |
| Primary rule (pre-registered) | Let T = last trading session of the calendar month. **Buy at the close of T-2, sell at the close of T+3** (5 sessions held: T-1, T, T+1, T+2, T+3): the classic four-day Lakonishok-Smidt / McConnell-Xu window plus one session, the T+1-settlement analog of Etula's reversal (India settles T+1 since Jan 2023, *unverified*). |
| Secondary rule (robustness only) | Etula window: buy close of T-4, sell close of T+3 (7 sessions). Report it; never switch to it if primary fails. |
| Cost | 0.05% per side, 0.10% per event, deducted before every statistic. Backtest is spot, trade is futures: add ~0.07-0.10%/event carry drag unless margin capital earns interest. |
| Expected edge (literature) | Etula (S&P 500, Jul-95 start): ~ +27.8% annualised on T-3..T-1 and ~ +33.3% on T+1..T+3, bracketing this window, versus an assumed ~ +10% unconditional -> roughly +0.4 to +0.6% excess per event. India ~ US scale is the hypothesis, not a fact. |
| Data split | Kaggle NIFTY daily. **In-sample 2000-2014** (sanity check only). **Out-of-sample 2015-today**, ~140 events, untouched until the rule is frozen. |
| Sample size | With 5-day sigma ~ 2.3-2.5% and target mean 0.5%, t=2 needs ~ (2x2.4/0.5)^2 ~ 90 events; OOS has ~140. Compute sigma from your own data. |
| Pass criteria (all, OOS only) | (i) Mean net event return > 0 with t > 2 (non-overlapping events, plain t-test). (ii) Mean event return beats same-length blocks starting on random non-window days, bootstrap p < 0.05 (reuse your MC null harness, shuffling month boundaries). (iii) Still positive after deleting the best calendar year. (iv) Positive in >= 60% of OOS years. |
| Fail action | If any of (i)-(iii) fails, TOM is dead for NIFTY at retail costs; stop the calendar search, do not tune the window. |

DEFINITIONS USED HERE (the file's own trading calendar; nothing external)
    T              the last row of each calendar month present in data/NIFTY 50_day.csv. A month whose last row is
                   also the last row of the file (the partial final month) has no T+3 and is dropped.
    event return   close[T+3] / close[T-2] - 1, in percent (primary); close[T+3] / close[T-4] - 1 (secondary).
                   Events whose window runs past either end of the file are dropped.
    net            gross - 2 x --cost (default 0.05% per side = 0.10% per event).
    carry          6.5% x calendar days from entry close to exit close / 365, the financing drag of holding the
                   futures instead of spot; shown as a third column, never hidden inside "net".
    period         by the date of T: pre = before 2000-01-01 (completeness only), IS = 2000-01-01 to the day before
                   --oos-from (sanity only), OOS = --oos-from onward (the verdict).
    non-window     a 5-session block entering at close j and exiting at close j+5 is "non-window" when its held
    block          sessions j+1..j+5 touch no event's held sessions T-1..T+3 (so j is outside [T-6, T+3] for every T).
                   The mean of all such blocks is the base rate the rule must beat.

Run:
  .venv/bin/python 17_turn_of_month.py
  .venv/bin/python 17_turn_of_month.py --save
  flags: --start YYYY-MM-DD (trim the data), --oos-from 2015-01-01, --is-from 2000-01-01, --cost 0.05 (per side, %),
         --carry-rate 6.5 (% per year), --draws 2000, --seed 7
"""
import argparse
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import ttest_1samp

from mclib import Report, load_official_daily, load_tradeable_daily

WRAP = 140
POSITIONS = list(range(-8, 4))          # T-8 .. T+3 for the Etula-shape table
PRIMARY = (-2, 3)                       # buy close T-2, sell close T+3
SECONDARY = (-4, 3)                     # buy close T-4, sell close T+3 (robustness only)
COLS3 = ["gross", "net", "net+carry"]


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def kn(k, n) -> str:
    return f"{int(k)}/{int(n)} ({(k / n * 100 if n else 0):.1f}%)"


# ----------------------------------------------------------------------------- events
def month_end_positions(df: pd.DataFrame) -> np.ndarray:
    """Row position of T = the last row of each calendar month in the file. The final month is kept only if a later
    month exists (otherwise its last row is just where the file stops, not a month-end)."""
    pos = pd.Series(np.arange(len(df)), index=df.index)
    last = pos.groupby(df.index.to_period("M")).last().values
    months = df.index.to_period("M")
    keep = [p for p in last if p + 1 < len(df) and months[p + 1] != months[p]]
    return np.array(keep, dtype=int)


def build_events(df: pd.DataFrame, t_pos: np.ndarray, entry_off: int, exit_off: int, cost_rt: float, carry_rate: float) -> pd.DataFrame:
    """One row per month-end T whose whole window fits inside the file."""
    n = len(df)
    close = df["close"].values
    dates = df.index
    rows = []
    for p in t_pos:
        a, b = p + entry_off, p + exit_off
        if a < 0 or b > n - 1:
            continue                                     # window truncated by the data edge -> dropped
        gross = (close[b] / close[a] - 1) * 100
        cal_days = (dates[b] - dates[a]).days
        carry = carry_rate * cal_days / 365
        rows.append({"T": dates[p], "entry": dates[a], "exit": dates[b], "cal_days": cal_days,
                     "gross": gross, "net": gross - cost_rt, "carry": carry, "net+carry": gross - cost_rt - carry})
    ev = pd.DataFrame(rows).set_index("T")
    ev["year"] = ev.index.year
    return ev


def assign_period(ev: pd.DataFrame, is_from: pd.Timestamp, oos_from: pd.Timestamp) -> pd.Series:
    return pd.Series(np.where(ev.index >= oos_from, "OOS", np.where(ev.index >= is_from, "IS", "pre")), index=ev.index)


# ----------------------------------------------------------------------------- statistics
def tstat(x: pd.Series):
    x = x.dropna()
    if len(x) < 2:
        return np.nan, np.nan
    res = ttest_1samp(x, 0.0)
    return float(res.statistic), float(res.pvalue)


def stats_block(ev: pd.DataFrame) -> pd.DataFrame:
    """Rows = statistics, columns = gross / net / net+carry, all in percent per event."""
    out = {}
    for c in COLS3:
        x = ev[c]
        t, p = tstat(x)
        eq = (1 + x / 100).cumprod()
        out[c] = {"n events": f"{len(x)}", "mean %": f"{x.mean():+.3f}", "median %": f"{x.median():+.3f}",
                  "sigma (std) %": f"{x.std(ddof=1):.3f}", "se of mean %": f"{x.std(ddof=1) / np.sqrt(len(x)):.3f}",
                  "t": f"{t:+.2f}", "p (two-sided)": f"{p:.4f}", "hit rate (>0)": kn((x > 0).sum(), len(x)),
                  "best event %": f"{x.max():+.2f}", "worst event %": f"{x.min():+.2f}",
                  "sum of returns %": f"{x.sum():+.1f}", "compounded %": f"{(eq.iloc[-1] - 1) * 100:+.1f}"}
    return pd.DataFrame(out)


def period_table(ev: pd.DataFrame, period: pd.Series, order=("pre", "IS", "OOS"), labels=None) -> pd.DataFrame:
    rows = []
    for per in order:
        e = ev[period == per]
        if e.empty:
            continue
        t, _ = tstat(e["net"])
        rows.append({"period": labels.get(per, per) if labels else per, "n": len(e),
                     "mean gross %": e["gross"].mean(), "mean net %": e["net"].mean(),
                     "mean net+carry %": e["net+carry"].mean(), "t (net)": t,
                     "hit rate (net>0)": kn((e["net"] > 0).sum(), len(e))})
    return pd.DataFrame(rows).set_index("period")


def per_year(ev: pd.DataFrame) -> pd.DataFrame:
    g = ev.groupby("year")
    out = pd.DataFrame({"n events": g.size(), "mean gross %": g["gross"].mean(), "mean net %": g["net"].mean(),
                        "hit rate (net>0)": [kn((e["net"] > 0).sum(), len(e)) for _, e in g],
                        "total net %": g["net"].sum(), "total net+carry %": g["net+carry"].sum()})
    out.index.name = "year"
    return out


def position_table(df: pd.DataFrame, t_pos: np.ndarray, period_of_T: pd.Series, positions=POSITIONS) -> pd.DataFrame:
    """Mean close-to-close daily return at each position relative to T, for IS and OOS (columns), with se and n."""
    day = (df["close"] / df["close"].shift(1) - 1) * 100
    dayv = day.values
    n = len(df)
    rows = []
    for k in positions:
        rec = {"position": f"T{k:+d}" if k else "T"}
        for per in ("OOS", "IS"):
            idx = [p + k for p in t_pos if period_of_T.iloc[list(t_pos).index(p)] == per and 1 <= p + k <= n - 1]
            x = pd.Series(dayv[idx]).dropna()
            rec[f"{per} mean %"] = x.mean()
            rec[f"{per} se %"] = x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan
            rec[f"{per} n"] = len(x)
        rows.append(rec)
    return pd.DataFrame(rows).set_index("position")


def nonwindow_blocks(df: pd.DataFrame, t_pos: np.ndarray, hold: int, start: pd.Timestamp, end: pd.Timestamp, entry_off: int, exit_off: int) -> pd.Series:
    """Gross return of every 'hold'-session block (enter close j, exit close j+hold) whose held sessions j+1..j+hold
    touch none of the event windows' held sessions T+entry_off+1 .. T+exit_off, with entry date in [start, end]."""
    n = len(df)
    close = df["close"].values
    banned = np.zeros(n, dtype=bool)                    # banned[j] = block starting at j overlaps some window
    for p in t_pos:
        lo, hi = p + entry_off + 1 - hold, p + exit_off   # j+hold >= lo+hold  and  j+1 <= hi  -> overlap
        banned[max(lo, 0):min(hi, n - 1) + 1] = True
    dates = df.index
    js = [j for j in range(n - hold) if not banned[j] and start <= dates[j] <= end]
    r = pd.Series([(close[j + hold] / close[j] - 1) * 100 for j in js], index=dates[js])
    return r


def bootstrap_p(pool: np.ndarray, n_events: int, observed_mean: float, draws: int, seed: int):
    """Count-matched means of random non-window blocks (with replacement). One-sided: share of draws >= observed."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(pool), size=(draws, n_events))
    means = pool[idx].mean(axis=1)
    k = int((means >= observed_mean).sum())
    return k, means


def max_drawdown(x: pd.Series) -> float:
    """Largest peak-to-trough fall, in percent, of an equity line compounded event by event."""
    eq = (1 + x / 100).cumprod()
    dd = eq / eq.cummax() - 1
    return float(dd.min() * 100)


def check_markdown(path) -> list:
    """Sanity check of the saved report: equal pipe counts within each table, no line over 200 chars."""
    problems = []
    block = []
    for i, line in enumerate(path.read_text().splitlines(), 1):
        if len(line) > 200:
            problems.append(f"line {i}: {len(line)} chars")
        if line.startswith("|"):
            block.append((i, line.count("|")))
        else:
            if block and len({c for _, c in block}) > 1:
                problems.append(f"table ending line {block[-1][0]}: unequal pipe counts {sorted({c for _, c in block})}")
            block = []
    return problems


# ----------------------------------------------------------------------------- report helpers (text only)
PERIOD_COLS = [
    ("period", "which years the events fall in, and whether they are in-sample (flattering) or out-of-sample (the evidence)"),
    ("n", "how many month-end events the row rests on (a count)"),
    ("mean gross %", "the average return per event before any cost, as a percent of the money at risk"),
    ("mean net %", "the same average after the round-trip trading cost, as a percent"),
    ("mean net+carry %", "the same after cost and after futures carry (the financing drag of holding a futures contract instead of "
                         "the index itself), as a percent"),
    ("t (net)", "t-stat of the net mean: how many luck-wobbles the average is from zero; above 2 is hard to get by luck (no unit)"),
    ("hit rate (net>0)", "how many events made money after cost, written k/n with the percent in brackets"),
]
YEAR_COLS = [
    ("year", "the calendar year of T, the month's last session"),
    ("n events", "how many month-ends fell in that year (a count; 12 for a full year)"),
    ("mean gross %", "the average return per event before cost, as a percent"),
    ("mean net %", "the average return per event after the round-trip cost, as a percent"),
    ("hit rate (net>0)", "how many of the year's events made money after cost, as k/n"),
    ("total net %", "the year's event returns added up, after cost, as a percent"),
    ("total net+carry %", "the same total after cost and futures carry, as a percent"),
]
STATS_ROWS = [
    ("n events", "how many month-end events the column rests on (a count)"),
    ("mean %", "the average return per event: add up all the events and divide by n (percent)"),
    ("median %", "the middle event when all are sorted; half above, half below; not moved by a few huge events (percent)"),
    ("sigma (std) %", "standard deviation: how spread out single events are around the mean; bigger means noisier (percent)"),
    ("se of mean %", "standard error: how much the average itself would wobble if history were re-run with different luck; "
                     "sigma divided by the square root of n (percent)"),
    ("t", "t-stat: the mean divided by its SE, so how many luck-wobbles the average is from zero; above 2 is hard to get by luck (no unit)"),
    ("p (two-sided)", "p-value: the chance that pure luck gives an average at least this far from zero, in either direction; "
                      "0.05 means 1 in 20; smaller is better (a probability from 0 to 1)"),
    ("hit rate (>0)", "how many events made money, as k/n"),
    ("best event % / worst event %", "the single largest gain and the single largest loss (percent)"),
    ("sum of returns %", "all the event returns added up (percent)"),
    ("compounded %", "what 1 unit invested only during the events grew to, minus 1, so gains earn on gains (percent)"),
]
THREE_COLS = [
    ("gross", "the return before any cost"),
    ("net", "the return after the round-trip trading cost"),
    ("net+carry", "the return after cost and after futures carry"),
]


def cols(rep: Report, row: str, columns, rows=None):
    """Before a table: one sentence saying what one row is, then one line per column (name, plain meaning, unit)."""
    say(rep, row)
    rep.text("\n".join(textwrap.fill(f"- {name}: {meaning}", WRAP, subsequent_indent="  ") for name, meaning in columns))
    if rows:
        rep.text("The rows:")
        rep.text("\n".join(textwrap.fill(f"- {name}: {meaning}", WRAP, subsequent_indent="  ") for name, meaning in rows))


def says(rep: Report, text: str):
    say(rep, "What this table says: " + text)


def notice(rep: Report, text: str):
    say(rep, "Worth noticing: " + text)


def cmp_word(a: float, b: float, tol: float = 0.0) -> str:
    if abs(a - b) <= tol:
        return "about the same as"
    return "larger than" if a > b else "smaller than"


def above_below(x: float, bar: float) -> str:
    return "above" if x > bar else "below"


def one_in(p: float) -> str:
    """'about 1 time in N' for a p-value; guarded for p at or near zero."""
    if not np.isfinite(p) or p <= 0:
        return "essentially never"
    if p >= 1:
        return "every time"
    return f"about 1 time in {1 / p:,.0f}"


def day(ts) -> str:
    return pd.Timestamp(ts).strftime("%a %d %b %Y")


# ----------------------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="also write results/17_turn_of_month.md")
    ap.add_argument("--start", default=None, help="drop rows before this date (default: whole file, 1990-07-03)")
    ap.add_argument("--is-from", default="2000-01-01", help="first day of the in-sample period")
    ap.add_argument("--oos-from", default="2015-01-01", help="first day of the out-of-sample period (the verdict)")
    ap.add_argument("--cost", type=float, default=0.05, help="cost per side in percent")
    ap.add_argument("--carry-rate", type=float, default=6.5, help="futures financing rate, percent per year")
    ap.add_argument("--draws", type=int, default=2000, help="bootstrap draws for criterion (ii)")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    cost_rt = 2 * a.cost
    is_from, oos_from = pd.Timestamp(a.is_from), pd.Timestamp(a.oos_from)

    df = load_official_daily(start=a.start or "1990-01-01")
    df = df[df["close"].notna()]
    t_pos = month_end_positions(df)
    ev = build_events(df, t_pos, *PRIMARY, cost_rt, a.carry_rate)
    ev2 = build_events(df, t_pos, *SECONDARY, cost_rt, a.carry_rate)
    per, per2 = assign_period(ev, is_from, oos_from), assign_period(ev2, is_from, oos_from)
    period_of_T = pd.Series(np.where(df.index[t_pos] >= oos_from, "OOS", np.where(df.index[t_pos] >= is_from, "IS", "pre")))
    oos, ins, pre = ev[per == "OOS"], ev[per == "IS"], ev[per == "pre"]
    oos2 = ev2[per2 == "OOS"]
    labels = {"pre": f"{df.index.min().year}-{is_from.year - 1} (completeness)", "IS": f"{is_from.year}-{oos_from.year - 1} in-sample",
              "OOS": f"{oos_from.year}-{df.index.max().year} OUT-OF-SAMPLE"}
    hold = PRIMARY[1] - PRIMARY[0]

    # statistics reused by several sections (same calls as before; computed once, up front)
    t_oos, p_oos = tstat(oos["net"])
    t_nc, p_nc = tstat(oos["net+carry"])
    t_is, _ = tstat(ins["net"]) if len(ins) > 1 else (np.nan, np.nan)
    sigma = float(oos["net"].std(ddof=1))
    mu_obs = float(oos["net"].mean())
    se_oos = sigma / np.sqrt(len(oos))
    last_year = df.index.max().year

    rep = Report("17_turn_of_month", "Step 17 - turn-of-month long in NIFTY: the pre-registered rule, graded", save=a.save)
    say(rep, "Terms are explained in plain words in GLOSSARY.md (project root).")

    # ------------------------------------------------------------------ what the strategy is
    rep.h("What this strategy is, in one paragraph", 2)
    say(rep, "Turn-of-month (TOM) is the handful of trading days around the end of one month and the start of the next. The claim in "
             "the literature is that the index tends to rise over those days more than on ordinary days. The rule here buys the NIFTY "
             "index at the close two sessions before the month's last session, sells it at the close of the third session of the new "
             "month, and stays out of the market until the next month-end.")
    ex = oos.iloc[-1] if len(oos) else ev.iloc[-1]
    say(rep, "T-2 and T+3 count trading sessions, not calendar days, from T, the last session of the month. T-2 is two sessions before "
             "T; T+3 is the third session of the new month. Weekends and holidays are skipped. A concrete case, the last event in the "
             f"file: T was {day(ex.name)}, so the buy was at the close of {day(ex['entry'])} and the sell at the close of "
             f"{day(ex['exit'])}, {int(ex['cal_days'])} calendar days later.")
    say(rep, "Why anyone thinks it works: salaries, pension contributions and fund inflows arrive around month-end and get invested in "
             "the first days of the new month, so there is steady institutional buying then. Etula et al. (2020) document the pattern "
             "in the US and Maher and Parikh (2013) reported it for India, on past data only. Whether it is still there in NIFTY after "
             "costs is the question this script answers; the mechanism is the hypothesis, not a fact.")

    rep.h("How to read in-sample vs out-of-sample here", 2)
    say(rep, f"In-sample means the data used to find or check the rule: here {is_from.year}-{oos_from.year - 1}. Any number measured "
             "there is flattering, because the rule was chosen while people were looking at that data. It is shown as a sanity check "
             "only: does the code see what the papers saw?")
    say(rep, f"Out-of-sample (OOS) means data the rule never saw while it was being chosen: here {oos_from.year} onward, {len(oos)} "
             "events. Only these numbers count as evidence, and every pass/fail grade in the Verdict uses OOS numbers alone. Rows "
             f"marked '{labels['pre']}' are older, thin data kept for completeness and used for nothing.")

    # ------------------------------------------------------------------ header
    rep.h("The rule (pre-registered in research/features-that-work.md; printed verbatim, not tuned)", 2)
    say(rep, "T = last trading session of the calendar month. PRIMARY: buy at the close of T-2, sell at the close of T+3 "
             "(5 sessions held: T-1, T, T+1, T+2, T+3). SECONDARY (robustness only, never switched to): buy close T-4, sell close T+3.")
    say(rep, f"Cost: {a.cost:.2f}% per side = {cost_rt:.2f}% per event. Futures carry: shown separately as r x days/365 with "
             f"r = {a.carry_rate:.1f}% (about 0.09-0.12% per 5-7 calendar-day event); three columns per table: gross, net of cost, "
             f"net of cost and carry.")
    say(rep, "In plain words: 'gross' is what the event made before any cost. 'Net' is after the round-trip cost of buying and selling. "
             "'Carry' is the extra drag of holding a futures contract instead of the index: a futures price sits above the spot price "
             f"by roughly the interest rate for the days held, so a typical event here costs about {oos['carry'].mean():.2f}%. The "
             "backtest is on the spot index; a retail trader would hold futures, so carry is shown as a third column, never hidden.")
    say(rep, f"SPLIT: in-sample {is_from.date()} to {(oos_from - pd.Timedelta(days=1)).date()} (sanity only, one table), "
             f"OUT-OF-SAMPLE {oos_from.date()} to {df.index.max().date()} ({len(oos)} events). The OOS numbers are the verdict. "
             f"{df.index.min().year}-{is_from.year - 1} is shown as a third row for completeness only.")
    say(rep, "PASS CRITERIA (all four, OOS only; each is graded PASS/FAIL in the Verdict): (i) mean net event return > 0 with "
             "t > 2 (plain t-test over non-overlapping events); (ii) mean event return beats same-length (5-session) blocks "
             f"starting on random non-window days, count-matched, bootstrap p < 0.05, {a.draws:,} draws, seed {a.seed}; "
             "(iii) still positive after deleting the best calendar year; (iv) positive in >= 60% of OOS years.")
    say(rep, "The statistics in those criteria, in plain words. 'Mean' is the average return per event. The 't-stat' is how many "
             "luck-wobbles that average is away from zero; above 2 is hard to get by luck. A 'bootstrap' re-draws thousands of fake "
             "histories from the real data to see what luck alone produces; its 'p-value' is the share of fake histories that beat "
             "the real result, so smaller is better and 0.05 means 1 in 20.")
    say(rep, "FAIL ACTION: if any of (i)-(iii) fails, TOM is dead for NIFTY at retail costs; stop the calendar search, "
             "do not tune the window.")

    rep.h("Data", 2)
    say(rep, f"data/NIFTY 50_day.csv (Kaggle daily), {df.index.min().date()} to {df.index.max().date()}, {len(df):,} rows. The "
             "close in this file is NSE's OFFICIAL close, which is a 30-minute average of the last half hour, not the last trade. "
             "Over a 5-session hold that averaging artifact is a few points on each end and is checked against the minute file "
             "(15:29 close) further down.")
    say(rep, f"Trading calendar: the file's own rows. T = the last row of each calendar month present; {len(t_pos)} month-ends "
             f"qualify (the partial final month, ending {df.index.max().date()}, is not a month-end and is dropped). Events whose "
             f"window runs past either end of the file are dropped: primary rule {len(ev)} events kept ({len(t_pos) - len(ev)} dropped), "
             f"secondary rule {len(ev2)} kept ({len(t_pos) - len(ev2)} dropped).")
    say(rep, f"Each event belongs to the period of its T. An event with T in December {oos_from.year - 1} exits in January "
             f"{oos_from.year} but counts as in-sample.")
    thin = pd.Series(np.arange(len(df)), index=df.index).groupby(df.index.to_period("M")).size()
    thin = thin[thin.index.year < is_from.year]
    if len(thin):
        say(rep, f"Caution on the {df.index.min().year}-{is_from.year - 1} rows: the early Kaggle data is thin ({int(thin.min())} to "
                 f"{int(thin.max())} rows per month; a normal month has 20-22), so 'T-2' and 'T+3' there can be several calendar "
                 "days apart from what they mean today. Shown for completeness, not used for any decision.")
    say(rep, f"Carry per event in the OOS period: mean {oos['carry'].mean():.3f}%, from {oos['carry'].min():.3f}% to "
             f"{oos['carry'].max():.3f}% (calendar days from entry close to exit close: {oos['cal_days'].min()} to "
             f"{oos['cal_days'].max()}, mean {oos['cal_days'].mean():.1f}; a window over a weekend or a holiday costs more)."
             + (f" In the thin 1990s rows a window spans up to {pre['cal_days'].max()} calendar days, another reason that period "
                "is for completeness only." if len(pre) else ""))

    # ------------------------------------------------------------------ primary by period
    rep.h("Primary rule (T-2 -> T+3) by period", 2)
    cols(rep, "A row is one period of the data; its numbers are averages over all the month-end events that fall in that period.",
         PERIOD_COLS)
    rep.table(period_table(ev, per, labels=labels), floatfmt=("", ".0f", "+.3f", "+.3f", "+.3f", "+.2f", ""))
    says(rep, f"out-of-sample the rule made {mu_obs:+.3f}% per event after cost over {len(oos)} events"
              + (f", {cmp_word(mu_obs, ins['net'].mean())} the in-sample {ins['net'].mean():+.3f}%" if len(ins) else "")
              + f"; its t-stat of {t_oos:+.2f} is {above_below(t_oos, 2)} the bar of 2.")
    if len(ins) and ins["net"].mean() > 0 and mu_obs < ins["net"].mean():
        notice(rep, f"the out-of-sample average is {mu_obs / ins['net'].mean() * 100:.0f}% of the in-sample one. Shrinkage of this "
                    "kind is the normal fate of a rule when it moves from the data it was found on to fresh data; the in-sample "
                    "number was always going to flatter.")

    rep.h(f"OUT-OF-SAMPLE detail, primary rule, {oos_from.date()} to {df.index.max().date()}", 3)
    cols(rep, "A row is one statistic of the per-event return; the three columns are the same events measured three ways.",
         THREE_COLS, rows=STATS_ROWS)
    rep.table(stats_block(oos))
    close_mm = abs(mu_obs - oos["net"].median()) <= se_oos
    says(rep, f"after cost the average event made {mu_obs:+.3f}% and the median event {oos['net'].median():+.3f}%; they are "
              + ("within one SE of each other, so a few huge events are not doing the work" if close_mm
                 else "more than one SE apart, so a few big events do much of the work")
              + f". The average is {t_oos:+.2f} luck-wobbles from zero; luck alone gives that {one_in(p_oos)} (p = {p_oos:.4f}).")
    if t_nc < 2:
        notice(rep, f"once futures carry is charged as well, the average falls to {oos['net+carry'].mean():+.3f}% and the t-stat to "
                    f"{t_nc:+.2f}, below the bar of 2 (p = {p_nc:.4f}, luck gives that {one_in(p_nc)}). The instrument matters.")

    if len(ins) > 1:
        rep.h(f"In-sample detail, primary rule, {is_from.date()} to {(oos_from - pd.Timedelta(days=1)).date()} (sanity only)", 3)
        say(rep, "This is the period the literature's Indian result (Maher & Parikh 2013) overlaps; it is not evidence for or "
                 "against the rule, only a check that the code sees what the paper saw.")
        cols(rep, "A row is one statistic of the per-event return, in-sample; the rows mean the same as in the OOS table above.",
             THREE_COLS)
        rep.table(stats_block(ins))
        says(rep, f"in-sample the rule made {ins['net'].mean():+.3f}% per event after cost with a t-stat of {t_is:+.2f}, "
                  f"{cmp_word(ins['net'].mean(), mu_obs)} the out-of-sample {mu_obs:+.3f}%. This is the flattering number, not "
                  "evidence; it confirms the code sees the effect the paper described.")

    # ------------------------------------------------------------------ secondary
    rep.h("Secondary rule (T-4 -> T+3, the Etula window) by period: robustness only", 2)
    say(rep, "This rule is reported because the spec asks for it; it is never graded and never adopted, whatever the primary does.")
    cols(rep, "A row is one period of the data, for the 7-session window (buy close T-4, sell close T+3).", PERIOD_COLS)
    rep.table(period_table(ev2, per2, labels=labels), floatfmt=("", ".0f", "+.3f", "+.3f", "+.3f", "+.2f", ""))
    says(rep, f"the 7-session window made {oos2['net'].mean():+.3f}% per event after cost out-of-sample, "
              f"{cmp_word(oos2['net'].mean(), mu_obs)} the primary rule's {mu_obs:+.3f}%.")
    if oos2["net"].mean() > mu_obs:
        notice(rep, "the window that was not chosen did better out of sample. The spec forbids switching to it, and that is the point "
                    "of pre-registering: picking the best window after seeing the result is exactly how flattering numbers are made.")

    # ------------------------------------------------------------------ base rate & bootstrap (ii)
    rep.h("Base rate: 5-session blocks that touch no window (criterion ii)", 2)
    pool_oos = nonwindow_blocks(df, t_pos, hold, oos_from, df.index.max(), *PRIMARY)
    pool_is = nonwindow_blocks(df, t_pos, hold, is_from, oos_from - pd.Timedelta(days=1), *PRIMARY)
    k_boot, boot_means = bootstrap_p(pool_oos.values, len(oos), oos["gross"].mean(), a.draws, a.seed)
    p_boot = k_boot / a.draws
    say(rep, "The base rate is what an ordinary 5-session hold returns when no month-end is involved. Every conditional number must "
             "be compared to it: if the rule only matches the base rate, the calendar told you nothing. A block enters at close j "
             "and exits at close j+5; it counts as 'non-window' when its held sessions j+1..j+5 touch none of the held sessions "
             "T-1..T+3 of any month-end.")
    cols(rep, "A row is one period; its numbers describe every ordinary 5-session hold in that period that touches no month-end window.", [
        ("period", "which years the blocks fall in"),
        ("blocks", "how many such non-window 5-session blocks exist in the period (a count)"),
        ("mean gross %", "the average return of an ordinary 5-session hold before cost; the base rate the rule must beat, not zero (percent)"),
        ("mean net %", "the same average after the same round-trip cost (percent)"),
        ("sigma %", "standard deviation: how spread out single blocks are around their mean (percent)"),
        ("hit rate (gross>0)", "how many blocks were positive before cost, as k/n"),
    ])
    base = pd.DataFrame([{"period": labels[p], "blocks": len(pool), "mean gross %": pool.mean(), "mean net %": pool.mean() - cost_rt,
                          "sigma %": pool.std(ddof=1), "hit rate (gross>0)": kn((pool > 0).sum(), len(pool))}
                         for p, pool in (("IS", pool_is), ("OOS", pool_oos))]).set_index("period")
    rep.table(base, floatfmt=("", ".0f", "+.3f", "+.3f", ".3f", ""))
    says(rep, f"an ordinary 5-session hold out-of-sample returned {pool_oos.mean():+.3f}% before cost and "
              f"{pool_oos.mean() - cost_rt:+.3f}% after, so the bar the rule must clear is {pool_oos.mean():+.3f}%, not zero; the "
              f"rule's {oos['gross'].mean():+.3f}% gross is {cmp_word(oos['gross'].mean(), pool_oos.mean())} that.")
    say(rep, f"The bootstrap for criterion (ii): {a.draws:,} fake histories, seed {a.seed}. Each one picks {len(oos)} OOS non-window "
             "blocks at random (the same block may be picked twice) and averages them, so it shows what an average of "
             f"{len(oos)} ordinary holds looks like by luck. Because every block is 5 sessions, cost is identical on both sides, so "
             "comparing gross to gross is the same test as net to net.")
    say(rep, f"Result: the real events averaged {oos['gross'].mean():+.3f}% gross. Fake histories that reached at least that: "
             f"{kn(k_boot, a.draws)}, so the one-sided bootstrap p is {p_boot:.4f} (one-sided: we only ask whether luck reaches this "
             f"high, not this far in either direction). The fake histories averaged {boot_means.mean():+.3f}%; nine in ten fell "
             f"between {np.quantile(boot_means, 0.05):+.3f}% and {np.quantile(boot_means, 0.95):+.3f}%.")

    # ------------------------------------------------------------------ per year (iii, iv)
    rep.h("Per year, primary rule, OUT-OF-SAMPLE (criteria iii and iv)", 2)
    py_oos = per_year(oos)
    say(rep, f"{last_year} is partial ({int(py_oos.loc[last_year, 'n events'])} events) and is counted as a year in (iv)."
        if last_year in py_oos.index else "Every year in the table is complete.")
    cols(rep, "A row is one calendar year (of T) in the out-of-sample period.", YEAR_COLS)
    rep.table(py_oos, floatfmt=("", ".0f", "+.3f", "+.3f", "", "+.2f", "+.2f"))
    best_year = int(py_oos["total net %"].idxmax())
    worst_year = int(py_oos["total net %"].idxmin())
    oos_wo_best = oos[oos["year"] != best_year]
    t_wo, _ = tstat(oos_wo_best["net"])
    pos_years = int((py_oos["total net %"] > 0).sum())
    n_years = len(py_oos)
    partial = last_year in py_oos.index and py_oos.loc[last_year, "n events"] < 12
    full = py_oos[py_oos.index != last_year] if partial else py_oos
    pos_full, n_full = int((full["total net %"] > 0).sum()), len(full)
    says(rep, f"{kn(pos_years, n_years)} out-of-sample years were positive after cost; the best year was {best_year} "
              f"({py_oos.loc[best_year, 'total net %']:+.2f}%) and the worst {worst_year} ({py_oos.loc[worst_year, 'total net %']:+.2f}%).")
    last3 = py_oos.tail(3)
    neg3 = int((last3["total net %"] < 0).sum())
    if len(last3) == 3 and neg3 >= 2:
        notice(rep, f"{neg3}/3 of the most recent years ({int(last3.index[0])}-{int(last3.index[-1])}) were negative after cost. "
                    "The gain sits in the middle of the period, not at its end.")
    say(rep, f"Best OOS year by total net return: {best_year} ({py_oos.loc[best_year, 'total net %']:+.2f}% over "
             f"{int(py_oos.loc[best_year, 'n events'])} events). Without it: n = {len(oos_wo_best)}, mean net "
             f"{oos_wo_best['net'].mean():+.3f}%, mean net+carry {oos_wo_best['net+carry'].mean():+.3f}%, t (net) = {t_wo:+.2f}.")
    say(rep, f"Years with positive total net return: {kn(pos_years, n_years)}; the 60% bar is {int(np.ceil(0.6 * n_years))}/{n_years}. "
             + (f"On complete calendar years only (dropping the {last_year} stub): {kn(pos_full, n_full)}, which would "
                f"{'pass' if pos_full / n_full >= 0.6 else 'fail'}; the grade below keeps the count declared before the run, "
                f"{last_year} included." if partial else ""))

    if len(pre) + len(ins):
        rep.h("Per year, primary rule, in-sample and earlier (for the record)", 3)
        say(rep, "These are the years before the out-of-sample period. This is the record of where the in-sample mean came from, "
                 "not a second sanity check; nothing here is graded.")
        cols(rep, "A row is one calendar year (of T) before the out-of-sample period; same columns as the table above.", YEAR_COLS)
        py_old = per_year(pd.concat([pre, ins]))
        rep.table(py_old, floatfmt=("", ".0f", "+.3f", "+.3f", "", "+.2f", "+.2f"))
        py_is = py_old[py_old.index >= is_from.year]
        says(rep, f"{kn((py_old['total net %'] > 0).sum(), len(py_old))} of these years were positive after cost"
                  + (f"; in the in-sample years alone, {kn((py_is['total net %'] > 0).sum(), len(py_is))}, against "
                     f"{kn(pos_years, n_years)} out-of-sample" if len(py_is) else "") + ".")

    # ------------------------------------------------------------------ position table
    rep.h("The daily shape around the month-end: T-8 to T+3", 2)
    daily = (df["close"] / df["close"].shift(1) - 1) * 100
    d_oos, d_is = daily[daily.index >= oos_from], daily[(daily.index >= is_from) & (daily.index < oos_from)]
    say(rep, "This table asks which single sessions around the month-end carry the return. Etula's US shape is negative on T-8..T-4 "
             "and positive on T-3..T+3; the held sessions here are T-1..T+3. For scale, an ordinary day's mean return is "
             f"{d_oos.mean():+.3f}% OOS ({len(d_oos.dropna()):,} days) and {d_is.mean():+.3f}% in-sample ({len(d_is.dropna()):,} days).")
    cols(rep, "A row is one session counted from T (T-1 is the session before the month's last session, T+1 the first session of the "
              "new month); OOS columns first, then in-sample.", [
        ("position", "the session, counted in trading sessions from T"),
        ("OOS mean %", "the average close-to-close return of that session over the out-of-sample months (percent)"),
        ("OOS se %", "standard error of that average: how much it would wobble with different luck (percent)"),
        ("OOS n", "how many out-of-sample months the average rests on (a count)"),
        ("IS mean %", "the same average over the in-sample months (percent)"),
        ("IS se %", "its standard error (percent)"),
        ("IS n", "how many in-sample months (a count)"),
    ])
    pos_tab = position_table(df, t_pos, period_of_T)
    rep.table(pos_tab, floatfmt=("", "+.3f", ".3f", ".0f", "+.3f", ".3f", ".0f"))
    held = [f"T{k:+d}" if k else "T" for k in range(PRIMARY[0] + 1, PRIMARY[1] + 1)]
    oos_top = pos_tab["OOS mean %"].idxmax()
    is_top = pos_tab["IS mean %"].nlargest(3).index.tolist()
    says(rep, f"out-of-sample the strongest single session is {oos_top} ({pos_tab.loc[oos_top, 'OOS mean %']:+.3f}%), and the five "
              f"held sessions average {pos_tab.loc[held, 'OOS mean %'].mean():+.3f}% a day against {d_oos.mean():+.3f}% for an "
              "ordinary day.")
    if pos_tab.loc[is_top, "OOS mean %"].mean() < pos_tab.loc[held, "OOS mean %"].mean():
        notice(rep, f"the sessions that carried the in-sample effect are not the ones carrying it out-of-sample. In-sample the three "
                    f"strongest were {', '.join(is_top)} (averaging {pos_tab.loc[is_top, 'IS mean %'].mean():+.3f}%); out-of-sample "
                    f"those same three average {pos_tab.loc[is_top, 'OOS mean %'].mean():+.3f}%, below the held sessions together. "
                    "The OOS gain is spread thinly and evenly over the window rather than sitting in a spike.")

    # ------------------------------------------------------------------ compound, drawdown, power
    rep.h(f"Compounding and drawdown, primary rule, {oos_from.date()} onward", 2)
    span_years = (df.index.max() - oos_from).days / 365.25
    bh = (df["close"].iloc[-1] / df.loc[df.index >= oos_from, "close"].iloc[0] - 1) * 100
    say(rep, "Compounding means each event's gain or loss is applied to the running total, so gains earn on gains. Drawdown is the "
             "largest fall from a peak to a later trough in that running total: the worst stretch you would have had to sit through. "
             f"For reference only, buy-and-hold of the index over the same dates returned {bh:+.1f}%; that is a different exposure "
             f"(in the market every day, not {len(oos) * hold} sessions).")
    cols(rep, "A row is one way of measuring the return; each row is the equity line built by compounding the OOS events one after "
              "another, flat between events.", [
        ("return measure", "gross, net of cost, or net of cost and carry"),
        ("n events", "how many events were compounded (a count)"),
        ("sessions in market", f"n events x {hold} sessions held (a count of trading sessions)"),
        ("compounded %", "what 1 unit grew to over all the events, minus 1 (percent)"),
        ("per year %", f"the compounded result spread evenly over the {span_years:.1f} calendar years of the period (percent per year)"),
        ("max drawdown %", "the largest fall from a peak to a later trough of the equity line; more negative is worse (percent)"),
        ("worst event %", "the single worst event (percent)"),
    ])
    comp = []
    for c in COLS3:
        x = oos[c]
        final = float((1 + x / 100).prod())
        comp.append({"return measure": c, "n events": len(x), "sessions in market": len(x) * hold,
                     "compounded %": (final - 1) * 100, "per year %": (final ** (1 / span_years) - 1) * 100,
                     "max drawdown %": max_drawdown(x), "worst event %": x.min()})
    comp_df = pd.DataFrame(comp).set_index("return measure")
    rep.table(comp_df, floatfmt=("", ".0f", ".0f", "+.2f", "+.2f", ".2f", "+.2f"))
    says(rep, f"after cost, 1 unit grew {comp_df.loc['net', 'compounded %']:+.2f}% over {span_years:.1f} years, "
              f"{comp_df.loc['net', 'per year %']:+.2f}% a year, with a worst fall of {comp_df.loc['net', 'max drawdown %']:.2f}% along "
              f"the way; after carry as well, {comp_df.loc['net+carry', 'compounded %']:+.2f}% in total.")
    share = {}
    for name, e, lo, hi in (("OOS", oos, oos_from, df.index.max()), ("IS", ins, is_from, oos_from - pd.Timedelta(days=1))):
        d = daily[(daily.index >= lo) & (daily.index <= hi)].dropna()
        share[name] = (e["gross"].sum(), d.sum(), len(e) * hold, len(d))
    if bh > comp_df.loc["net", "compounded %"]:
        notice(rep, f"buy-and-hold ({bh:+.1f}%) beat the rule ({comp_df.loc['net', 'compounded %']:+.2f}% net) over the same dates. "
                    f"The rule is in the market only {kn(share['OOS'][2], share['OOS'][3])} of the sessions; it is a claim about when "
                    "the index's gain arrives, not a way to beat holding the index.")
    say(rep, "Where the index's gain fell: adding up simple daily returns, the OOS windows hold "
             f"{share['OOS'][0]:+.0f} of the period's {share['OOS'][1]:+.0f} percentage points in {kn(share['OOS'][2], share['OOS'][3])} "
             f"of the sessions"
             + (f"; in-sample the windows held {share['IS'][0]:+.0f} of {share['IS'][1]:+.0f} points in {kn(share['IS'][2], share['IS'][3])} "
                "of the sessions" if len(ins) else "")
             + ". The in-sample concentration is the effect the literature describes; the OOS number is what is left of it.")

    n_target = (2 * sigma / 0.5) ** 2
    n_obs = (2 * sigma / mu_obs) ** 2 if mu_obs > 0 else np.nan
    say(rep, f"How many events a t-stat of 2 needs, from the observed OOS sigma of {sigma:.3f}% per event: n = (2 x sigma / mean)^2. "
             f"At the spec's target mean of 0.50% that is {n_target:.0f} events (OOS has {len(oos)}). At the observed net mean of "
             f"{mu_obs:+.3f}% it is " + (f"{n_obs:,.0f} events ({n_obs / 12:,.0f} years of month-ends)." if mu_obs > 0
                                          else "not reachable: the observed mean is not positive."))

    # ------------------------------------------------------------------ cross-check with the tradeable close
    rep.h("Cross-check: the same events priced at the last minute bar instead of the official close", 2)
    td = load_tradeable_daily()
    td = td[td["valid"]]
    matched = oos[oos["entry"].isin(td.index) & oos["exit"].isin(td.index)].copy()
    tclose = td["close"]
    matched["gross_t"] = (tclose.loc[matched["exit"]].values / tclose.loc[matched["entry"]].values - 1) * 100
    matched["net_t"] = matched["gross_t"] - cost_rt
    matched["nc_t"] = matched["net_t"] - matched["carry"]
    say(rep, f"The same {len(matched)} OOS events (of {len(oos)}; the rest have an entry or exit day missing or flagged invalid in the "
             f"minute file, whose valid days run {td.index.min().date()} to {td.index.max().date()}) are priced twice: with the official "
             "30-minute-average close from the daily file, and with the 15:29 minute-bar close you could actually trade. A small "
             "difference means the averaging artifact does not matter for a 5-session hold.")
    cols(rep, "A row is one definition of the closing price; both rows use the same events.",
         [("close used", "which closing price the events were priced at")] + PERIOD_COLS[1:])
    t_off, _ = tstat(matched["net"])
    t_tr, _ = tstat(matched["net_t"])
    xc = pd.DataFrame([
        {"close used": "official (daily file, 30-min average)", "n": len(matched), "mean gross %": matched["gross"].mean(),
         "mean net %": matched["net"].mean(), "mean net+carry %": matched["net+carry"].mean(), "t (net)": t_off,
         "hit rate (net>0)": kn((matched["net"] > 0).sum(), len(matched))},
        {"close used": "tradeable (minute file, 15:29 bar)", "n": len(matched), "mean gross %": matched["gross_t"].mean(),
         "mean net %": matched["net_t"].mean(), "mean net+carry %": matched["nc_t"].mean(), "t (net)": t_tr,
         "hit rate (net>0)": kn((matched["net_t"] > 0).sum(), len(matched))},
    ]).set_index("close used")
    rep.table(xc, floatfmt=("", ".0f", "+.3f", "+.3f", "+.3f", "+.2f", ""))
    d_close = matched["gross_t"].mean() - matched["gross"].mean()
    says(rep, f"pricing at the tradeable close changes the average by {d_close:+.3f}% per event and the t-stat from {t_off:+.2f} to "
              f"{t_tr:+.2f}; that is {'small' if abs(d_close) < abs(matched['net'].mean()) / 4 else 'not small'} next to the "
              f"{matched['net'].mean():+.3f}% average, so the official-close artifact "
              f"{'does not change the picture' if abs(d_close) < abs(matched['net'].mean()) / 4 else 'matters here'}.")
    if (t_off > 2) != (t_tr > 2):
        notice(rep, f"the t-stat sits so close to the bar of 2 that the choice of closing price moves it across ({t_off:+.2f} vs "
                    f"{t_tr:+.2f}). A result that thin should be read as 'borderline', not as 'proven'.")
    say(rep, f"Per-event difference (tradeable minus official): mean {d_close:+.4f}%, "
             f"largest absolute {(matched['gross_t'] - matched['gross']).abs().max():.3f}%.")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict (OUT-OF-SAMPLE, primary rule)", 2)
    c1 = mu_obs > 0 and t_oos > 2
    c2 = p_boot < 0.05
    c3 = oos_wo_best["net"].mean() > 0
    c4 = pos_years / n_years >= 0.6
    g = lambda ok: "PASS" if ok else "FAIL"
    say(rep, "Each gate below is one of the four pre-registered pass criteria, graded on the out-of-sample events only. The plain "
             "sentence is the finding; the numbers in brackets are the same thing said in statistics.")
    lines = [
        f"1. Gate 1 (criterion i) asked whether the average event made money after costs by more than luck would explain. It made "
        f"{mu_obs:+.3f}% per event across {len(oos)} events. The luck wobble (SE) is {se_oos:.3f}%, so the average is "
        f"{t_oos:+.2f} wobbles from zero (the t-stat); luck alone would give a result this far from zero {one_in(p_oos)} "
        f"(two-sided p = {p_oos:.3f}). The bar is an average above zero and a t-stat above 2: {g(c1)}. After futures carry as well, "
        f"the average is {oos['net+carry'].mean():+.3f}%.",
        f"2. Gate 2 (criterion ii) asked whether the events beat an ordinary 5-session hold, not just zero. Ordinary non-window "
        f"blocks averaged {pool_oos.mean():+.3f}% ({len(pool_oos):,} blocks); the events averaged {oos['gross'].mean():+.3f}%, both "
        f"before cost. Of {a.draws:,} fake histories built from ordinary blocks, {kn(k_boot, a.draws)} reached the events' average, "
        f"a bootstrap p of {p_boot:.4f}. The bar is p below 0.05: {g(c2)}.",
        f"3. Gate 3 (criterion iii) asked whether one lucky year is doing all the work. The best year was {best_year} "
        f"({py_oos.loc[best_year, 'total net %']:+.2f}% after cost). Without it the remaining {len(oos_wo_best)} events still average "
        f"{oos_wo_best['net'].mean():+.3f}% after cost, {t_wo:+.2f} wobbles from zero. The bar is an average above zero: {g(c3)}.",
        f"4. Gate 4 (criterion iv) asked whether the rule made money in most years, not only in total. {kn(pos_years, n_years)} "
        f"out-of-sample years ended positive after cost"
        + (f" (the {last_year} stub of {int(py_oos.loc[last_year, 'n events'])} events counts as a year, as declared before the run)"
           if partial else "")
        + f". The bar is 60%, which here means {int(np.ceil(0.6 * n_years))}/{n_years}: {g(c4)}.",
    ]
    failed_stop = [name for name, ok in (("i", c1), ("ii", c2), ("iii", c3)) if not ok]
    if failed_stop:
        lines.append(f"5. FAIL ACTION: criterion ({', '.join(failed_stop)}) failed. TOM is dead for NIFTY at retail costs; the calendar "
                     "search stops here and the window is not tuned. The secondary rule above is a robustness readout, not a fallback.")
    elif not c4:
        lines.append("5. Gates 1-3 pass and gate 4 fails. The fail action does not fire (it needs a fail in gates 1-3), so the rule is "
                     "not stopped, but it did not make money in enough separate years; that caveat travels with any use of it.")
    else:
        lines.append("5. All four pass. The rule survives its own pre-registered test; next is the instrument choice "
                     "(futures carry vs options) in the roadmap, not further tuning.")
    excess = oos["gross"].mean() - pool_oos.mean()
    lines.append(f"6. Scale: the papers led us to expect +0.4 to +0.6% per event above an ordinary hold. The observed OOS excess over "
                 f"the base rate is {excess:+.3f}% per event, gross, which is "
                 f"{'inside' if 0.4 <= excess <= 0.6 else ('below' if excess < 0.4 else 'above')} that range.")
    recent = oos[oos["year"] >= last_year - 2]
    below2 = sum(t < 2 for t in (t_oos, t_nc, t_wo))
    lines.append(f"7. Margins, read before using any of this: the t-stat of {t_oos:+.2f} clears the bar of 2 by {t_oos - 2:+.2f}. "
                 f"After carry it is {t_nc:+.2f} (p = {p_nc:.2f}; luck gives that {one_in(p_nc)}). Without {best_year} it is {t_wo:+.2f}. "
                 f"{below2} of these three t-stats are below 2, so the result is thin.")
    lines.append(f"8. Recency: the last {len(recent)} events ({last_year - 2}-{last_year}) average {recent['net'].mean():+.3f}% after cost "
                 f"({kn((recent['net'] > 0).sum(), len(recent))} positive), "
                 f"{cmp_word(recent['net'].mean(), mu_obs)} the whole-period {mu_obs:+.3f}%. "
                 + ("The effect is in the OOS record as a whole, not in its recent years." if recent["net"].mean() < mu_obs
                    else "The recent years are holding up at least as well as the whole record."))
    lines.append(f"9. Shape: the three sessions that carried the in-sample effect ({', '.join(is_top)}) average "
                 f"{pos_tab.loc[is_top, 'OOS mean %'].mean():+.3f}% a day out-of-sample against {pos_tab.loc[held, 'OOS mean %'].mean():+.3f}% "
                 "for the five held sessions together (position table above); the OOS window's daily means are small and even, not a spike.")
    for ln in lines:
        rep.text(textwrap.fill(ln, WRAP, subsequent_indent="   "))   # wrapped lines stay inside the same list item

    rep.h("The three things to take away", 3)
    takeaways = [
        f"1. Out-of-sample, the rule made {mu_obs:+.2f}% per event after cost over {len(oos)} events, {t_oos:.1f} luck-wobbles above "
        f"zero, and beat an ordinary 5-session hold in {100 - p_boot * 100:.0f}% of fake histories; gates 1-3 "
        f"{'pass' if c1 and c2 and c3 else 'do not all pass'}, so the effect is {'real but thin' if c1 and c2 and c3 else 'not shown'}.",
        f"2. Once futures carry is charged the average falls to {oos['net+carry'].mean():+.2f}% per event with a t-stat of "
        f"{t_nc:+.2f}, {above_below(t_nc, 2)} the bar of 2; whether this is tradeable depends on the instrument, not the calendar.",
        f"3. It was positive in {kn(pos_years, n_years)} years (gate 4 {g(c4)}) and the last {len(recent)} events averaged "
        f"{recent['net'].mean():+.2f}% after cost, {cmp_word(recent['net'].mean(), mu_obs)} the whole record; "
        + ("do not count on it in any single year." if recent["net"].mean() < mu_obs else "recent years are consistent with the record."),
    ]
    for ln in takeaways:
        rep.text(textwrap.fill(ln, WRAP, subsequent_indent="   "))

    path = rep.save()
    if path:
        probs = check_markdown(path)
        print("[markdown check]", "ok" if not probs else "; ".join(probs))
