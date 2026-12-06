"""
Step 2: split each day into two legs and build chains between them.

  overnight leg (GAP):   yesterday's close -> today's open     states GU (gap up) / GD (gap down)
  session   leg (INTRA): today's open      -> today's close    states IU (session up) / ID (session down)
  day direction (DAY):   yesterday's close -> today's close    states UP / DOWN (step 1)

Tables:
  A. today's DAY   -> tomorrow's GAP      "closed up today, will it gap up tomorrow?"
  B. today's INTRA -> tomorrow's GAP      same, using only the session leg
  C. today's GAP   -> today's INTRA       "gapped up, does the session continue (close>open) or fade?"
  D. (yesterday DAY, today GAP) -> today INTRA     second-order chain via state expansion
  E. today's GAP   -> full gap fill?      "gapped up, does it close below yesterday's close?"

Run:  .venv/bin/python 03_overnight_intraday.py     (add --save to write results/03_overnight_intraday.md)
"""
import numpy as np
import pandas as pd
from mclib import Report, cli_args, load_official_daily, load_tradeable_daily, add_legs, transition_report


def leg_chains(d: pd.DataFrame, label: str, rep: Report):
    d = d.copy()
    d["prev_DAY"] = d["DAY"].shift(1)
    d["next_GAP"] = d["GAP"].shift(-1)
    fill = np.where(d["GAP"] == "GU", d["day_pct"] < 0, d["day_pct"] > 0)
    d["FILL"] = pd.Series(np.where(fill, "FULL_FILL", "HOLDS"), index=d.index).where(d["GAP"].notna())
    ok = d.dropna(subset=["gap_pct", "sess_pct"])

    rep.h(f"{label}: {ok.index.min().date()} -> {ok.index.max().date()}, {len(ok):,} days")
    rep.text(f"Unconditional rates: P(gap up) = {(ok.GAP=='GU').mean()*100:.1f}%, P(session up) = {(ok.INTRA=='IU').mean()*100:.1f}%, "
             f"P(day up) = {(ok.DAY=='UP').mean()*100:.1f}%. Mean gap {ok.gap_pct.mean():+.3f}%/day, mean session {ok.sess_pct.mean():+.3f}%/day, "
             f"mean day {ok.day_pct.mean():+.3f}%/day. Overnight leg = {ok.gap_pct.var()/ok.day_pct.var()*100:.0f}% of daily variance. "
             f"Ties: gap==0 on {int((ok.gap_pct==0).sum())} days, session==0 on {int((ok.sess_pct==0).sum())} days.")

    rep.transition(transition_report(d["DAY"], d["next_GAP"], "A. today's DAY -> tomorrow's GAP", "GU",
                                     ["UP", "DOWN"], ["GU", "GD"]))
    rep.transition(transition_report(d["INTRA"], d["next_GAP"], "B. today's session (INTRA) -> tomorrow's GAP", "GU",
                                     ["IU", "ID"], ["GU", "GD"]))
    rep.transition(transition_report(d["GAP"], d["INTRA"], "C. today's GAP -> today's session (continue vs fade)", "IU",
                                     ["GU", "GD"], ["IU", "ID"], header="gap \\ session"))
    combo = (d["prev_DAY"] + "+" + d["GAP"]).where(d["prev_DAY"].notna() & d["GAP"].notna())
    rep.transition(transition_report(combo, d["INTRA"], "D. (yesterday DAY, today GAP) -> today's session  [2nd order via state expansion]",
                                     "IU", ["UP+GU", "UP+GD", "DOWN+GU", "DOWN+GD"], ["IU", "ID"], header="yesterday+gap \\ session"))
    rep.transition(transition_report(d["GAP"], d["FILL"], "E. today's GAP -> is the gap fully erased by the close?", "FULL_FILL",
                                     ["GU", "GD"], ["FULL_FILL", "HOLDS"], header="gap \\ by close"))
    rep.text("Mean session return by gap state (size, not just sign):")
    rep.table(ok.groupby("GAP")["sess_pct"].agg(["mean", "median", "count"]))

    yr = ok.groupby(ok.index.year).agg(days=("gap_pct", "size"), gap_up_pct=("gap_pct", lambda x: (x > 0).mean() * 100),
                                       sess_up_pct=("sess_pct", lambda x: (x > 0).mean() * 100),
                                       mean_gap=("gap_pct", "mean"), mean_sess=("sess_pct", "mean"), mean_day=("day_pct", "mean"))
    rep.text("Per-year stability check:")
    rep.table(yr, floatfmt=".2f")


if __name__ == "__main__":
    args = cli_args()
    rep = Report("03_overnight_intraday", "Step 2 - Overnight (gap) vs intraday (session) chains", save=args.save)
    leg_chains(add_legs(load_tradeable_daily()).loc[args.start:], "TRADEABLE minute-bar prices", rep)
    leg_chains(add_legs(load_official_daily(args.start or "1996-01-01")), "OFFICIAL daily file (cross-check; close-average artifact applies)", rep)
    rep.save()
