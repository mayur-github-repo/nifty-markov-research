"""
mclib — small shared toolkit for the simple-MC project.

Everything here is deterministic: same data + same code = same numbers.
    load_tradeable_daily()  one row per trading day from the minute file (prices you can trade at)
    load_official_daily()   the Kaggle daily file (official NSE close = last-30-min average)
    add_legs()              gap / session / day returns and their UP/DOWN states
    transition_report()     the standard transition table: counts, row probabilities, base rate, edge, chi-square p
    Report                  prints sections; writes results/<name>.md only when the script is run with --save
    cli_args()              --save and --start flags shared by all step scripts
"""
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
MIN_BARS = 300                  # a normal session has 375 one-minute bars; fewer = outage/special/partial day
CAPITAL = 1_000_000            # one fixed notional test capital, used for every sizing
DD_LIMIT = 0.20                # "risk-managed": the worst run on record may not exceed this share of capital
MARGIN_PCT = 13.0              # exchange margin assumed for one futures lot or one short-option lot, percent of contract value
LOT = 75                       # NIFTY lot size


# ----------------------------------------------------------------------------- data
def load_official_daily(start="1996-01-01") -> pd.DataFrame:
    df = pd.read_csv(DATA / "NIFTY 50_day.csv", parse_dates=["date"]).set_index("date").sort_index()
    df = df.loc[start:, ["open", "high", "low", "close"]].copy()
    df["valid"] = True
    return df


def load_tradeable_daily(min_bars=MIN_BARS) -> pd.DataFrame:
    """Collapse the 1-minute file to one row per day using 09:15-15:30 bars only.
    open  = first bar's open, close = last bar's close (the last tradeable print).
    valid = False on days with < min_bars bars (outage / special session / partial data)."""
    mn = pd.read_csv(DATA / "NIFTY 50_minute.csv", parse_dates=["date"]).set_index("date").sort_index()
    mn = mn.between_time("09:15", "15:30")
    g = mn.groupby(mn.index.normalize())
    df = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(),
                       "low": g["low"].min(), "close": g["close"].last(), "bars": g.size()})
    df["valid"] = df["bars"] >= min_bars
    return df


def add_legs(df: pd.DataFrame) -> pd.DataFrame:
    """Add the two legs of each day and their sign states.
    A gap needs both yesterday's close and today's open to be valid; a session needs today valid."""
    d = df.copy()
    prev_valid = d["valid"].shift(1, fill_value=False)
    d["gap_pct"] = (d["open"] / d["close"].shift(1) - 1) * 100
    d["sess_pct"] = (d["close"] / d["open"] - 1) * 100
    d["day_pct"] = (d["close"] / d["close"].shift(1) - 1) * 100
    d.loc[~(d["valid"] & prev_valid), ["gap_pct", "day_pct"]] = np.nan
    d.loc[~d["valid"], "sess_pct"] = np.nan
    d["GAP"] = sign_state(d["gap_pct"], "GU", "GD")
    d["INTRA"] = sign_state(d["sess_pct"], "IU", "ID")
    d["DAY"] = sign_state(d["day_pct"], "UP", "DOWN")
    return d


def sign_state(x: pd.Series, up: str, down: str) -> pd.Series:
    """UP if x > 0 else DOWN; NaN stays NaN. Ties (x == 0) count as DOWN and are reported separately."""
    s = pd.Series(np.where(x > 0, up, down), index=x.index, dtype="object")
    s[x.isna()] = np.nan
    return s


# ----------------------------------------------------------------------------- transition tables
@dataclass
class TransitionResult:
    title: str
    counts: pd.DataFrame          # rows = today's state, cols = tomorrow's state
    probs: pd.DataFrame           # each row sums to 1
    positive: str                 # the outcome column we call "positive"
    base_rate: float              # P(positive) ignoring the row state
    p_value: float                # chi-square test of independence between row and column
    n: int
    notes: list = field(default_factory=list)
    header: str = "today \\ tomorrow"

    def edge(self) -> pd.Series:
        return (self.probs[self.positive] - self.base_rate) * 100

    def margin(self) -> pd.Series:
        """95% margin of error (in pts) of P(positive) per row: 1.96 * sqrt(p(1-p)/n). Small rows -> wide margins."""
        p, n = self.probs[self.positive], self.counts.sum(axis=1)
        return 1.96 * np.sqrt(p * (1 - p) / n.clip(lower=1)) * 100

    def to_markdown(self) -> str:
        cols = list(self.probs.columns)
        head = f"| {self.header} | " + " | ".join(cols) + f" | n | P({self.positive}) | edge vs base | +/- 95% |"
        sep = "|" + "---|" * (len(cols) + 5)
        rows = []
        for s in self.probs.index:
            cells = " | ".join(f"{self.probs.loc[s, c]*100:.1f}%" for c in cols)
            rows.append(f"| **{s}** | {cells} | {int(self.counts.loc[s].sum())} | "
                        f"{self.probs.loc[s, self.positive]*100:.1f}% | {self.edge()[s]:+.1f} pts | {self.margin()[s]:.1f} pts |")
        verdict = ("rows differ: knowing today's state changes the odds" if self.p_value < 0.05
                   else "no significant difference: today's state does not change the odds")
        out = [f"### {self.title}", "", head, sep, *rows, "",
               f"n = {self.n:,} pairs. Base rate P({self.positive}) = {self.base_rate*100:.1f}%. "
               f"Chi-square p = {self.p_value:.4f} -> {verdict}."]
        out += [f"- {n}" for n in self.notes]
        return "\n".join(out) + "\n"

    def print(self):
        print()
        print(self.to_markdown())


def transition_report(cond: pd.Series, outcome: pd.Series, title: str, positive: str,
                      row_order=None, col_order=None, notes=None, header="today \\ tomorrow") -> TransitionResult:
    df = pd.DataFrame({"c": cond, "o": outcome}).dropna()
    counts = pd.crosstab(df["c"], df["o"])
    if row_order: counts = counts.reindex(index=row_order, fill_value=0)
    if col_order: counts = counts.reindex(columns=col_order, fill_value=0)
    probs = counts.div(counts.sum(axis=1), axis=0)
    base = float((df["o"] == positive).mean())
    _, p, _, _ = chi2_contingency(counts.values)
    return TransitionResult(title, counts, probs, positive, base, float(p), len(df), list(notes or []), header)


def stationary_distribution(P: pd.DataFrame) -> pd.Series:
    """pi such that pi = pi @ P (left eigenvector for eigenvalue 1)."""
    vals, vecs = np.linalg.eig(P.values.T)
    pi = np.real(vecs[:, np.argmin(np.abs(vals - 1))])
    return pd.Series(pi / pi.sum(), index=P.index)


# ----------------------------------------------------------------------------- report writer
def cli_args():
    """Shared command-line flags: --save writes results/<script>.md, --start YYYY-MM-DD trims the data."""
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--save", action="store_true", help="also write the printed report to results/<script>.md")
    p.add_argument("--start", default=None, help="first date to analyse, e.g. 2024-01-01 (default: whole file)")
    return p.parse_args()


class Report:
    """Prints as it goes. Nothing is written to disk unless save=True (from --save)."""
    def __init__(self, name: str, title: str, save: bool = False):
        self.name, self.title, self.parts, self.save_enabled = name, title, [], save
        self.headline = None            # the one-line answer written above the title (see headline() below)

    def answer(self, working: bool, rs_per_period: float, period: str, dd_rs: float, capital: float = CAPITAL,
               prefix: str = None):
        """Set and print the first line of the report: the yes/no answer in rupees on the user's capital."""
        self.headline = headline(working, rs_per_period, period, dd_rs, capital, prefix)
        print("\n" + self.headline)

    def h(self, text: str, level=2):
        self.parts.append("#" * level + " " + text + "\n")
        print("\n" + text)

    def text(self, text: str):
        self.parts.append(text + "\n")
        print(text)

    def table(self, df: pd.DataFrame, floatfmt=".3f", index=True):
        md = df.to_markdown(floatfmt=floatfmt, index=index) if hasattr(df, "to_markdown") else df.to_string()
        self.parts.append(md + "\n")
        print(df.to_string(index=index))

    def transition(self, tr: TransitionResult):
        self.parts.append(tr.to_markdown())
        tr.print()

    def save(self):
        if not self.save_enabled:
            return None
        RESULTS.mkdir(exist_ok=True)
        path = RESULTS / f"{self.name}.md"
        head = (self.headline + "\n\n") if self.headline else ""
        path.write_text(head + f"# {self.title}\n\n" + "\n".join(self.parts))
        print(f"\n[saved {path.relative_to(ROOT)}]")
        probs = check_markdown(path)
        print("[markdown check]", "ok" if not probs else "; ".join(probs))
        return path


# ----------------------------------------------------------------------------- rupees on the user's capital


def rs(x) -> str:
    """Rupees with a sign and thousands separators, for prose and tables."""
    return f"{x:+,.0f}" if np.isfinite(x) else "n/a"


def of(k, n) -> str:
    """'11 of 17 (65%)': the plain way a count out of a total is written in every report."""
    return f"{int(k)} of {int(n)} ({(k / n * 100 if n else 0):.0f}%)"


def worst_run_rs(x) -> float:
    """The worst losing run: the largest fall from a high point to a later low point of the running rupee total
    (added up trade by trade, nothing reinvested). Returned as a positive number of rupees; 0 if there is none."""
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return 0.0
    cum = np.concatenate([[0.0], np.cumsum(x)])
    return float((np.maximum.accumulate(cum) - cum).max())


def size_on_capital(per_trade_rs, margin_per_lot: float, record_rs=None, capital: float = CAPITAL,
                    dd_limit: float = DD_LIMIT) -> dict:
    """Two position sizes on the user's capital, from one lot's rupee results.
    per_trade_rs: rupees per trade at ONE lot in the window the verdict is read on.
    record_rs:    rupees per trade at one lot over the whole record, for the worst run (default: per_trade_rs).
    risk-managed = the most whole lots whose worst run on record stays at or under dd_limit of capital;
    all-in       = the most lots the margin allows. Both are capped so that all-in >= risk-managed >= 1."""
    per_trade_rs = np.asarray(per_trade_rs, float)
    dd1 = worst_run_rs(record_rs if record_rs is not None else per_trade_rs)
    all_in = int(capital // margin_per_lot) if margin_per_lot > 0 else 1
    risk = int((capital * dd_limit) // dd1) if dd1 > 0 else all_in
    fits = risk >= 1 and all_in >= 1
    risk = max(1, min(risk, max(all_in, 1)))
    all_in = max(all_in, 1)
    mean1 = float(np.nanmean(per_trade_rs)) if len(per_trade_rs) else float("nan")
    return {"dd_per_lot": dd1, "mean_per_trade_1lot": mean1, "margin_per_lot": margin_per_lot, "capital": capital,
            "risk_lots": risk, "all_in_lots": all_in, "fits_limit": fits,
            "risk_dd": dd1 * risk, "all_in_dd": dd1 * all_in,
            "risk_dd_pct": dd1 * risk / capital * 100, "all_in_dd_pct": dd1 * all_in / capital * 100}


def headline(working: bool, rs_per_period: float, period: str, dd_rs: float, capital: float = CAPITAL,
             prefix: str = None) -> str:
    """The first line of every report. `period` is 'week', 'month', 'night' or 'trade'."""
    verb = "earns" if rs_per_period >= 0 else "loses"
    answer = prefix if prefix else ("YES" if working else "NO")
    return (f"Is it working after cost? {answer}. It {verb} about Rs {abs(rs_per_period):,.0f} per {period} on "
            f"Rs {capital / 100000:.0f} lakh at the risk-managed size, and the worst run on record cost "
            f"Rs {dd_rs:,.0f} ({dd_rs / capital * 100:.0f}% of capital).")


def plural(n: int, unit: str) -> str:
    return f"{n} {unit}" if n == 1 else f"{n} {unit}s"


def sizing_table(rep: "Report", sz: dict, per_period_1lot: float, period: str, unit: str = "lot",
                 what: str = "lots"):
    """The two-size table every strategy report carries, with the sentence before and after it."""
    import textwrap
    wrap = lambda t: rep.text(textwrap.fill(t, 140))
    wrap(f"One row is a position size on Rs {sz['capital'] / 100000:.0f} lakh. 'Risk-managed' is the most whole {what} whose "
         f"worst run on record stays at or under {DD_LIMIT * 100:.0f}% of capital; 'all-in' is the most the margin allows.")
    rows = []
    for label, n in (("risk-managed", sz["risk_lots"]), ("all-in", sz["all_in_lots"])):
        rows.append({"size": label, what: n, "margin needed, Rs": f"{sz['margin_per_lot'] * n:,.0f}",
                     f"profit per {period}, Rs": rs(per_period_1lot * n),
                     "worst losing run, Rs": f"-{sz['dd_per_lot'] * n:,.0f}",
                     "worst losing run, % of capital": f"{sz['dd_per_lot'] * n / sz['capital'] * 100:.0f}"})
    rep.table(pd.DataFrame(rows).set_index("size"))
    note = "" if sz["fits_limit"] else (f" Even one {unit} breaks the {DD_LIMIT * 100:.0f}% limit, so the risk-managed row is shown at one "
                                        f"{unit} and is not a size this capital can carry.")
    wrap(f"What this table says: at the risk-managed size of {plural(sz['risk_lots'], unit)} it makes about "
         f"Rs {per_period_1lot * sz['risk_lots']:+,.0f} per {period} and the worst run on record would have cost "
         f"Rs {sz['risk_dd']:,.0f}; all-in at {plural(sz['all_in_lots'], unit)} the same run costs Rs {sz['all_in_dd']:,.0f}, "
         f"{sz['all_in_dd_pct']:.0f}% of the capital.{note}")


def check_markdown(path) -> list:
    """Sanity check of a saved report: equal pipe counts within each table, no prose line over 220 characters
    (table rows cannot be wrapped and are exempt from the length check)."""
    problems, block = [], []
    for i, line in enumerate(Path(path).read_text().splitlines(), 1):
        if len(line) > 220 and not line.startswith("|"):
            problems.append(f"line {i}: {len(line)} chars")
        if line.startswith("|"):
            block.append((i, line.count("|")))
        else:
            if block and len({c for _, c in block}) > 1:
                problems.append(f"table ending line {block[-1][0]}: unequal pipe counts {sorted({c for _, c in block})}")
            block = []
    return problems
