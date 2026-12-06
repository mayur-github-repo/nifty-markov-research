"""
Step 1: the simplest Markov chain on NIFTY 50 daily closes.

States:  UP   = today's close > yesterday's close,  DOWN = otherwise.
Question: given today's state, what is the probability of tomorrow's state?
The transition matrix is estimated by counting (today, tomorrow) pairs and dividing each row by its total.

Run:  .venv/bin/python 01_two_state_daily.py        (add --save to write results/01_two_state_daily.md)
"""
import pandas as pd
from mclib import Report, cli_args, load_official_daily, load_tradeable_daily, add_legs, transition_report, stationary_distribution

ORDER = ["UP", "DOWN"]


def two_state(d: pd.DataFrame, label: str, rep: Report):
    d = d.dropna(subset=["DAY"])
    ties = int((d["day_pct"] == 0).sum())
    tr = transition_report(d["DAY"], d["DAY"].shift(-1), f"{label}: today's direction -> tomorrow's direction",
                           positive="UP", row_order=ORDER, col_order=ORDER,
                           notes=[f"{d.index.min().date()} to {d.index.max().date()}; {ties} zero-return days counted as DOWN."])
    rep.transition(tr)
    pi = stationary_distribution(tr.probs)
    P2 = tr.probs @ tr.probs
    rep.text(f"Stationary distribution (long-run share of days): UP {pi['UP']*100:.1f}%, DOWN {pi['DOWN']*100:.1f}%.  "
             f"Two-step matrix P@P, P(UP in 2 days | today UP) = {P2.loc['UP','UP']*100:.1f}%, "
             f"| today DOWN) = {P2.loc['DOWN','UP']*100:.1f}%  -> memory fades after one day.")


if __name__ == "__main__":
    args = cli_args()
    rep = Report("01_two_state_daily", "Step 1 - Two-state daily Markov chain (UP/DOWN)", save=args.save)
    off = add_legs(load_official_daily(args.start or "1996-01-01"))
    rep.h("Official daily close (NSE close = last-30-minute average)")
    two_state(off, f"{off.index.min().year}+", rep)
    for y in ("2015", "2021"):
        if off.index.min().year < int(y): two_state(off.loc[y:], f"{y}+", rep)
    rep.h("Tradeable close (last 1-minute bar before 15:30)")
    trd = add_legs(load_tradeable_daily()).loc[args.start:]
    two_state(trd, f"{trd.index.min().year}+", rep)
    if trd.index.min().year < 2021: two_state(trd.loc["2021":], "2021+", rep)
    rep.save()
