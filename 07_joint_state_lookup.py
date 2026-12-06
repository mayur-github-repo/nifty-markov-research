"""
Step 6: "If I tell you what the last few days did (gap and session, direction AND size), what does tomorrow do?"

Each day is described by two labels in the order they happen, GAP/SESSION :
    GAP     = yesterday's 15:30 close -> today's 09:15 open :   DN (< -0.15%)   FLAT (-0.15..+0.15%)   UP (> +0.15%)
    SESSION = today's 09:15 open      -> today's 15:30 close:   DN (< -0.25%)   FLAT (-0.25..+0.25%)   UP (> +0.25%)
So "UP/DN" means: gapped UP at the open, then the session went DOWN. The overall close-to-close change is NOT
part of the label; it is the sum of the two legs and can be anything (a UP/DN day may end flat, up or down).

The chain's state is the last k+1 days of P/Q, oldest first, e.g. k=1 -> "DN/UP > UP/FLAT"  (yesterday > today).
You are standing at today's close, so the NEXT UNKNOWN EVENT is tomorrow's gap. That is all this script
predicts by default:
    P(gap up)   chance tomorrow opens above today's close,  G(t+1) = open(t+1) vs close(t)
    mean gap%   the typical SIZE of that move
Tomorrow's session is two steps away and is NOT reported here: once you have seen the gap, ask the
09:15 question with 09_conditional_session.py (or 10_all_cases.py --gap ...). Pass --show-later to
override and print tomorrow's session and day columns anyway.
(For "the gap already happened, now what?" use 09_conditional_session.py: it conditions on today's gap with
three bands and returns the full session distribution.)
The +/- column is the 95% margin of error. If it is bigger than the difference from the base rate, ignore that row.

Run:
  .venv/bin/python 07_joint_state_lookup.py                 all 9 states of today (k=0)
  .venv/bin/python 07_joint_state_lookup.py --k 1           yesterday + today (81 states; most rows too thin)
  .venv/bin/python 07_joint_state_lookup.py --k 1 --query "UP/DN,FLAT/UP"     just one history: yesterday gap UP + session DN, today gap FLAT + session UP
  add --start 2024-05-15 to use recent data only, --save to write results/07_joint_state_lookup.md
"""
import argparse
import numpy as np
import pandas as pd
from mclib import Report, load_tradeable_daily, add_legs

SESSION_FLAT = 0.25     # percent; |session move| below this = FLAT
GAP_FLAT = 0.15         # percent; |gap| below this = FLAT
MIN_ROW = 50            # rows with fewer days are printed but flagged as unreliable


def band(x: pd.Series, flat: float) -> pd.Series:
    return pd.cut(x, [-np.inf, -flat, flat, np.inf], labels=["DN", "FLAT", "UP"]).astype("object")


def add_states(d: pd.DataFrame, k: int) -> pd.DataFrame:
    d = d.copy()
    d["PQ"] = (band(d["gap_pct"], GAP_FLAT) + "/" + band(d["sess_pct"], SESSION_FLAT)).where(d["sess_pct"].notna() & d["gap_pct"].notna())
    hist = d["PQ"].shift(k)
    for j in range(k - 1, -1, -1):
        hist = hist + " > " + d["PQ"].shift(j)
    d["STATE"] = hist
    d["t_gap"] = d["gap_pct"].shift(-1)           # tomorrow's gap
    d["t_sess"] = d["sess_pct"].shift(-1)         # tomorrow's session
    d["t_day"] = d["day_pct"].shift(-1)           # tomorrow's close vs today's close
    return d.dropna(subset=["STATE", "t_gap", "t_sess", "t_day"])


def moe(p, n):
    return 1.96 * np.sqrt(p * (1 - p) / max(n, 1)) * 100


def outcome_table(d: pd.DataFrame, show_later: bool = False) -> pd.DataFrame:
    g = d.groupby("STATE")
    t = pd.DataFrame({"n_days": g.size(),
                      "P(gap up)%": g["t_gap"].apply(lambda x: (x > 0).mean() * 100),
                      "mean gap%": g["t_gap"].mean()})
    t["+/- (gap)"] = [moe(p / 100, n) for p, n in zip(t["P(gap up)%"], t["n_days"])]
    if show_later:
        t["P(session up)%"] = g["t_sess"].apply(lambda x: (x > 0).mean() * 100)
        t["P(day up)%"] = g["t_day"].apply(lambda x: (x > 0).mean() * 100)
        t["mean session%"] = g["t_sess"].mean()
        t["mean day%"] = g["t_day"].mean()
    t["reliable"] = np.where(t["n_days"] >= MIN_ROW, "yes", "NO (too few days)")
    return t.sort_values("n_days", ascending=False)


def base_line(d: pd.DataFrame) -> str:
    return (f"Base rates over these {len(d):,} days (what tomorrow does if you know nothing): gap up {(d.t_gap > 0).mean()*100:.1f}%, "
            f"session up {(d.t_sess > 0).mean()*100:.1f}%, day up {(d.t_day > 0).mean()*100:.1f}%; "
            f"mean gap {d.t_gap.mean():+.3f}%, mean session {d.t_sess.mean():+.3f}%.")


def answer_query(d: pd.DataFrame, state: str, rep: Report, show_later: bool = False):
    sub = d[d["STATE"] == state]
    rep.h(f"Query: {state}")
    if len(sub) == 0:
        rep.text("This history never occurred in the data."); return
    n = len(sub)
    pg, ps, pd_ = (sub.t_gap > 0).mean(), (sub.t_sess > 0).mean(), (sub.t_day > 0).mean()
    rep.text(f"Seen {n} times{'' if n >= MIN_ROW else '  (fewer than ' + str(MIN_ROW) + ' -> unreliable)'}.")
    rep.text(f"Next unknown event = tomorrow's gap, G(t+1) = open(t+1) vs close(t).")
    rep.text(f"P(gap UP) = {pg*100:.1f}%  +/- {moe(pg, n):.1f},  mean gap {sub.t_gap.mean():+.3f}%.")
    if show_later:
        rep.text(f"[--show-later, two steps ahead] session up {ps*100:.1f}% (+/- {moe(ps, n):.1f}), "
                 f"day up {pd_*100:.1f}% (+/- {moe(pd_, n):.1f}).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=0, help="how many PREVIOUS days to include (0 = today only)")
    ap.add_argument("--query", default=None, help='one history, oldest first, e.g. "UP/DN,FLAT/UP" (k+1 states, each GAP/SESSION)')
    ap.add_argument("--show-later", action="store_true", help="also print tomorrow's session/day (two steps ahead)")
    ap.add_argument("--start", default=None); ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    rep = Report("07_joint_state_lookup", f"Step 6 - Joint gap/session state lookup (k={a.k})", save=a.save)
    d = add_states(add_legs(load_tradeable_daily()).loc[a.start:], a.k)
    rep.text(f"State = GAP/SESSION of the last {a.k+1} day(s), oldest first. GAP is FLAT if |gap| < {GAP_FLAT}%, SESSION is FLAT if |open->close| < {SESSION_FLAT}%.")
    rep.text(base_line(d))
    if a.query:
        answer_query(d, " > ".join(s.strip() for s in a.query.split(",")), rep, a.show_later)
    else:
        t = outcome_table(d, a.show_later)
        rep.h(f"What tomorrow did, for each state of the last {a.k+1} day(s)   ({len(t)} states seen, "
              f"{int((t.n_days >= MIN_ROW).sum())} with at least {MIN_ROW} days)")
        rep.table(t, floatfmt=".1f")
    rep.save()
