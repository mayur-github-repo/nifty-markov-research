"""
Step 5: does the SIZE of the opening gap change what happens next?

Gap = today's 09:15 open vs yesterday's last tradeable close, in % of yesterday's close. Five bands:
    BIG_DN  < -0.5%   SMALL_DN  -0.5..-0.15%   FLAT  -0.15..+0.15%   SMALL_UP  +0.15..+0.5%   BIG_UP  > +0.5%
(gap std is ~0.64%, median +0.15%, so 0.5% is roughly a 1-sigma move.)

Tables, for the full sample and then for shorter recent windows (last 2y / 1y / 6m):
  A. gap band -> session direction (close > open?)          "after a big gap up, does the day continue or fade?"
  B. gap band -> full gap fill (close back past yesterday's close)
  C. gap band -> tomorrow's gap direction
  D. mean / median session return and day return per band (size, not just sign)
The +/- 95% column is the margin of error of each row's probability. Watch it explode as the window shrinks:
that is the trade-off between "recent data reflects the current market" and "recent data is too little to trust".

Run:  .venv/bin/python 06_gap_size_bands.py            (flags: --start 2024-01-01, --save)
"""
import numpy as np
import pandas as pd
from mclib import Report, cli_args, load_tradeable_daily, add_legs, transition_report

EDGES = [-np.inf, -0.5, -0.15, 0.15, 0.5, np.inf]
BANDS = ["BIG_DN", "SMALL_DN", "FLAT", "SMALL_UP", "BIG_UP"]
WINDOWS = {"full sample": None, "last 2 years": 2 * 365, "last 1 year": 365, "last 6 months": 182}


def add_bands(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    d["BAND"] = pd.cut(d["gap_pct"], EDGES, labels=BANDS).astype("object")
    d["next_GAP"] = d["GAP"].shift(-1)
    up_gap = d["gap_pct"] > 0
    filled = np.where(up_gap, d["day_pct"] < 0, d["day_pct"] > 0)
    d["FILL"] = pd.Series(np.where(filled, "FULL_FILL", "HOLDS"), index=d.index).where(d["gap_pct"].notna())
    return d


def analyse(d: pd.DataFrame, label: str, rep: Report, full: bool):
    ok = d.dropna(subset=["gap_pct", "sess_pct"])
    rep.h(f"{label}: {ok.index.min().date()} -> {ok.index.max().date()}, {len(ok):,} days")
    rep.text("Days per band: " + ", ".join(f"{b} {int((ok.BAND == b).sum())}" for b in BANDS))
    rep.transition(transition_report(d["BAND"], d["INTRA"], "A. gap band -> session direction", "IU",
                                     BANDS, ["IU", "ID"], header="gap band \\ session"))
    if full:
        rep.transition(transition_report(d["BAND"], d["FILL"], "B. gap band -> gap fully filled by the close?", "FULL_FILL",
                                         BANDS, ["FULL_FILL", "HOLDS"], header="gap band \\ by close"))
        rep.transition(transition_report(d["BAND"], d["next_GAP"], "C. gap band -> tomorrow's gap direction", "GU",
                                         BANDS, ["GU", "GD"], header="gap band \\ tomorrow"))
        rep.text("D. size of what follows, by band (session = open->close, day = yesterday's close -> today's close):")
        rep.table(ok.groupby("BAND")[["sess_pct", "day_pct"]].agg(["mean", "median"]).reindex(BANDS), floatfmt=".3f")


if __name__ == "__main__":
    args = cli_args()
    rep = Report("06_gap_size_bands", "Step 5 - Gap-size bands", save=args.save)
    d = add_bands(add_legs(load_tradeable_daily()).loc[args.start:])
    end = d.index.max()
    for label, days in WINDOWS.items():
        sub = d if days is None else d.loc[end - pd.Timedelta(days=days):]
        analyse(sub, label, rep, full=(days is None))
    rep.text("Reading guide: a row is only worth acting on if its edge vs base is larger than its +/- 95% margin. "
             "In the 6-month window most rows have 10-40 days and margins of 15-30 pts, wider than any edge seen in the full sample.")
    rep.save()
