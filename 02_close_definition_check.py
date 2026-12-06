"""
Step 1b: does the UP->UP effect survive when we use a price you can actually trade at?

NSE's official daily close is the average of the last 30 minutes, not the last trade.
Averaging then differencing induces positive autocorrelation by construction (Working, 1960).
So we rebuild the 2x2 matrix with the last 09:15-15:30 minute bar as "close" and compare.

Run:  .venv/bin/python 02_close_definition_check.py
"""
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

def two_state_table(close: pd.Series, label: str):
    ret = close.pct_change().dropna()
    ties = (ret == 0).sum()
    state = pd.Series(np.where(ret > 0, "UP", "DOWN"), index=ret.index)
    nxt = state.shift(-1)
    df = pd.DataFrame({"s": state, "n": nxt}).dropna()
    counts = pd.crosstab(df.s, df.n).reindex(index=["UP","DOWN"], columns=["UP","DOWN"], fill_value=0)
    P = counts.div(counts.sum(axis=1), axis=0)
    base = (df.n == "UP").mean()
    _, p, _, _ = chi2_contingency(counts.values)
    spread = P.loc["UP","UP"] - P.loc["DOWN","UP"]
    print(f"\n--- {label}: {len(df):,} day-pairs, ties(ret==0)={ties} ---")
    print((P*100).round(1).to_string())
    print(f"base P(UP)={base*100:.1f}%  after UP={P.loc['UP','UP']*100:.1f}%  after DOWN={P.loc['DOWN','UP']*100:.1f}%  "
          f"row spread={spread*100:.1f} pts  chi2 p={p:.4f}")
    return spread

day = pd.read_csv("data/NIFTY 50_day.csv", parse_dates=["date"]).set_index("date").sort_index()
mn  = pd.read_csv("data/NIFTY 50_minute.csv", parse_dates=["date"]).set_index("date").sort_index()
mn  = mn.between_time("09:15", "15:30")
last_bar = mn.groupby(mn.index.normalize())["close"].last()          # last tradeable print of the day
first_bar = mn.groupby(mn.index.normalize())["open"].first()         # 09:15 open
# align on the same trading days so the comparison is apples to apples
common = day.index.intersection(last_bar.index)
official = day.loc[common, "close"]
lastbar  = last_bar.loc[common]

s1 = two_state_table(official, "OFFICIAL daily close (30-min average), 2015+")
s2 = two_state_table(lastbar,  "LAST MINUTE BAR close (tradeable), 2015+")
s3 = two_state_table(first_bar.loc[common], "09:15 OPEN to next 09:15 OPEN (also tradeable), 2015+")
print(f"\nRow-spread: official={s1*100:.1f}  last-bar={s2*100:.1f}  open-to-open={s3*100:.1f} pts")
