"""
Row 60 discovery peek - the closing dip, IN-SAMPLE on the Kaggle chains 2020-01 to 2024-10 (NOT a grade).

WHY IT EXISTS
Row 56 found that after 15:00 an at-the-money option sheds value far faster than an even spread over the day. Before asking
for a new download, this peek measured the registered row-60 cells on the years where that was found. The numbers it prints
are quoted in NOTES.md (2026-10-01, "ROW 50 FAILS; THE CLOSING DIP") and the row-60 agent must reproduce them as a tie-out.

PART 1  sell the at-the-money call + put at an entry minute's close, buy both back at an exit minute's close.
        Strike = nearest the index close at the entry minute with both legs traded at entry and exit (fill=False).
        One lot of 75 (the 2020-24 lot). Cost: costs.option_round_trip per leg (sold to open) plus a half-spread h per leg
        per side, h = 0, 0.25, 0.50, 1.00; also the buyback at a FULL spread (h = 0.50 in, 1.00 out). Cells: 15:00 and
        15:01 to 15:15 and 15:29, and the same 15- and 29-minute sales at 10:30 and 13:00 as a time-of-day control.
PART 2  the path of the 15:00 straddle to 15:29 at minute marks (fill=True, all marks present), mean, median and
        trimmed mean per lot, by year, ordinary and expiry days apart. Before any cost.

Run:  .venv/bin/python 60_peek_close_dip.py          (about 6 minutes; prints only, writes nothing)
"""
import sys
import time

import numpy as np
import pandas as pd

from costs import option_round_trip
from option_chain_loader import INDEX_MINUTE, available_days, load_chain

LOT = 75
CELLS = [("15:00", "15:15"), ("15:00", "15:29"), ("15:01", "15:15"), ("15:01", "15:29"),
         ("10:30", "10:45"), ("10:30", "10:59"), ("13:00", "13:15"), ("13:00", "13:29")]
MARKS = ["15:00", "15:05", "15:10", "15:15", "15:20", "15:25", "15:27", "15:28", "15:29"]


def stat(v):
    v = np.asarray(v, float)
    n, m, sd = len(v), v.mean(), v.std(ddof=1)
    return n, m, sd, m / (sd / np.sqrt(n))


def nearest_pair(px, spot, need):
    """First strike, nearest the spot and within 100 points, whose call and put both have a price at every minute in need."""
    for s in sorted(px.index.get_level_values(0).unique(), key=lambda k: abs(k - spot)):
        if abs(s - spot) > 100:
            return None
        try:
            ce, pe = px.loc[(s, "CE")], px.loc[(s, "PE")]
        except KeyError:
            continue
        if all(m in ce.index and m in pe.index for m in need) and \
                np.isfinite(ce[need].astype(float)).all() and np.isfinite(pe[need].astype(float)).all():
            return s, ce, pe
    return None


def main():
    idx = pd.read_csv(INDEX_MINUTE, parse_dates=["date"]).set_index("date")["close"]
    days = available_days("2020-01-01", "2024-10-31")
    times = sorted({t for c in CELLS for t in c})
    rows, path, t0 = [], [], time.time()
    for k, d in enumerate(days):
        day = pd.Timestamp(d)
        for fill in (False, True):
            ch = load_chain(d, fill=fill)
            want = MARKS if fill else times
            ch = ch[ch["timestamp"].dt.strftime("%H:%M").isin(want)]
            if ch.empty:
                continue
            ch = ch.assign(hm=ch["timestamp"].dt.strftime("%H:%M"))
            px = ch.pivot_table(index=["strike", "type"], columns="hm", values="close", aggfunc="last")
            is_exp = day.normalize() == pd.Timestamp(ch["expiry"].iloc[0]).normalize()
            if not fill:
                for e, x in CELLS:
                    ts = pd.Timestamp(f"{day.date()} {e}:00")
                    if ts not in idx.index or e not in px.columns or x not in px.columns:
                        continue
                    got = nearest_pair(px, float(idx.loc[ts]), [e, x])
                    if got is None:
                        continue
                    s, ce, pe = got
                    gross = LOT * ((ce[e] + pe[e]) - (ce[x] + pe[x]))
                    chg = option_round_trip(LOT * ce[e], LOT * ce[x]) + option_round_trip(LOT * pe[e], LOT * pe[x])
                    rows.append(dict(day=day, year=day.year, cell=f"{e}->{x}", expiry_day=is_exp,
                                     strike_off=s - float(idx.loc[ts]), prem_in=ce[e] + pe[e], gross=gross, charges=chg))
            else:
                ts = pd.Timestamp(f"{day.date()} 15:00:00")
                if ts not in idx.index:
                    continue
                got = nearest_pair(px, float(idx.loc[ts]), MARKS)
                if got is None:
                    continue
                s, ce, pe = got
                path.append(dict(day=day, year=day.year, expiry_day=is_exp, **{m: LOT * (ce[m] + pe[m]) for m in MARKS}))
        if k % 200 == 0:
            print(f"  {k}/{len(days)} days, {time.time() - t0:.0f}s", flush=True)
    df, pa = pd.DataFrame(rows), pd.DataFrame(path)

    print("\nPART 1. One row = one cell on one kind of day; Rs per lot of 75 per day after the discount broker charges and a half-spread h")
    out = []
    for (cell, ex), g in df.groupby(["cell", "expiry_day"], sort=False):
        base = g["gross"] - g["charges"]
        r = {"cell": cell, "day": "expiry" if ex else "ordinary", "days": len(g)}
        for h in (0.0, 0.25, 0.50, 1.00):
            _, m, _, t = stat(base - 300 * h)
            r[f"h {h:.2f}"] = f"{m:+.0f} (t {t:+.2f})"
        _, m, sd, t = stat(base - 450 * 0.50)
        r["h 0.50, full-spread exit"] = f"{m:+.0f} (t {t:+.2f})"
        r["sd"] = round(sd)
        r["break-even h"] = round(base.mean() / 300, 3)
        out.append(r)
    print(pd.DataFrame(out).to_string(index=False))
    g = df[df.cell == "15:00->15:29"].sort_values("day")
    net = g.gross - g.charges - 150
    eq = net.cumsum()
    print(f"\n15:00->15:29, all days at h 0.50: {len(g)} days, Rs {net.mean():+.0f} a lot a day "
          f"(t {stat(net)[3]:.2f}), worst run Rs {(eq.cummax() - eq).max():,.0f} a lot; by year "
          f"{net.groupby(g.year.values).mean().round(0).to_dict()}")

    print("\nPART 2. Straddle value per lot relative to its 15:00 value, before any cost")
    M = MARKS[1:]
    for ex, g in pa.groupby("expiry_day"):
        d = g[M].sub(g["15:00"], axis=0)
        print(f"{'EXPIRY' if ex else 'ORDINARY'} days, n={len(g)}")
        print("  mean    " + "  ".join(f"{m} {d[m].mean():+6.0f}" for m in M))
        print("  median  " + "  ".join(f"{m} {d[m].median():+6.0f}" for m in M))
        print("  trimmed " + "  ".join(f"{m} {d[m].clip(d[m].quantile(.02), d[m].quantile(.98)).mean():+6.0f}" for m in M))
        fall = pd.DataFrame({"year": g["year"], "15:00 to 15:29": g["15:00"] - g["15:29"],
                             "15:15 to 15:29": g["15:15"] - g["15:29"], "15:28 to 15:29": g["15:28"] - g["15:29"]})
        print(fall.groupby("year").mean().round(1).to_string())
        print(f"  median fall 15:00 to 15:29 = {(g['15:29'] / g['15:00'] - 1).median() * 100:+.2f}% of a "
              f"Rs {g['15:00'].median():,.0f} straddle")


if __name__ == "__main__":
    sys.exit(main())
