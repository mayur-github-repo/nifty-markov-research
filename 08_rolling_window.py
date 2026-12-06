"""
Step 7: how do the probabilities DRIFT over time?  (rolling window)

Take a window of WINDOW trading days (default 250 = about one year). Compute the key probabilities inside it.
Slide the window forward by STEP days and recompute. One row of output per window, so you can see WHEN
an effect appeared or faded instead of comparing two snapshots.

Columns per window (all from tradeable minute-bar prices):
    P(up|up)      chance the day closes up when yesterday closed up        (step 1, row UP)
    P(up|down)    same when yesterday closed down                          (step 1, row DOWN)
    spread        P(up|up) - P(up|down) in points; the "memory". Its +/- is about 2x the single-row margin.
    gap up%       share of days that opened above yesterday's close        (step 2)
    session up%   share of days that closed above their open               (step 2)
    mean gap%     average overnight move per day                           (step 3's raw material)
    big-gap fill% share of |gap| > 0.5% days that were fully erased by the close   (step 5)

Run:  .venv/bin/python 08_rolling_window.py                    (defaults: window 250, step 63 = quarterly rows)
      .venv/bin/python 08_rolling_window.py --window 125 --step 21      six-month window, monthly rows
      add --plot to also save results/08_rolling_window.png, --save for the table
"""
import argparse
import numpy as np
import pandas as pd
from mclib import Report, RESULTS, load_tradeable_daily, add_legs


def window_stats(w: pd.DataFrame) -> dict:
    day = w.dropna(subset=["day_pct"])
    prev_up = day["day_pct"].shift(1) > 0
    cur_up = day["day_pct"] > 0
    ok = day["day_pct"].shift(1).notna()
    p_uu = cur_up[ok & prev_up].mean(); p_ud = cur_up[ok & ~prev_up].mean()
    n_u, n_d = int((ok & prev_up).sum()), int((ok & ~prev_up).sum())
    big = w[w["gap_pct"].abs() > 0.5]
    fill = np.where(big["gap_pct"] > 0, big["day_pct"] < 0, big["day_pct"] > 0)
    return {"days": len(day), "P(up|up)%": p_uu * 100, "P(up|down)%": p_ud * 100, "spread pts": (p_uu - p_ud) * 100,
            "spread +/-": 1.96 * np.sqrt(p_uu * (1 - p_uu) / max(n_u, 1) + p_ud * (1 - p_ud) / max(n_d, 1)) * 100,
            "gap up%": (w["gap_pct"] > 0).mean() * 100, "session up%": (w["sess_pct"] > 0).mean() * 100,
            "mean gap%": w["gap_pct"].mean(), "big gaps": len(big), "big-gap fill%": fill.mean() * 100 if len(big) else np.nan}


def rolling(d: pd.DataFrame, window: int, step: int) -> pd.DataFrame:
    rows = {}
    for end in range(window, len(d) + 1, step):
        w = d.iloc[end - window:end]
        rows[w.index[-1].date()] = window_stats(w)
    return pd.DataFrame(rows).T.rename_axis("window ends")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--window", type=int, default=250); ap.add_argument("--step", type=int, default=63)
    ap.add_argument("--start", default=None); ap.add_argument("--save", action="store_true"); ap.add_argument("--plot", action="store_true")
    a = ap.parse_args()
    d = add_legs(load_tradeable_daily()).loc[a.start:].dropna(subset=["gap_pct", "sess_pct"])
    rep = Report("08_rolling_window", f"Step 7 - Rolling {a.window}-day window, stepped every {a.step} days", save=a.save)
    t = rolling(d, a.window, a.step)
    rep.text(f"Each row = the {a.window} trading days ending on that date. Full-sample values for comparison: "
             f"P(up|up) {window_stats(d)['P(up|up)%']:.1f}%, P(up|down) {window_stats(d)['P(up|down)%']:.1f}%, "
             f"gap up {window_stats(d)['gap up%']:.1f}%, session up {window_stats(d)['session up%']:.1f}%.")
    rep.table(t, floatfmt=".1f")
    rep.text("Reading guide: a spread is only meaningful when it is larger than its +/-. Watch gap up% and mean gap% fall after 2021.")
    if a.plot:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(3, 1, figsize=(11, 9), sharex=True)
        x = pd.to_datetime(t.index)
        ax[0].plot(x, t["P(up|up)%"], label="P(up | yesterday up)"); ax[0].plot(x, t["P(up|down)%"], label="P(up | yesterday down)")
        ax[0].axhline(50, color="grey", lw=0.8); ax[0].set_ylabel("%"); ax[0].legend(); ax[0].set_title(f"Rolling {a.window}-day window")
        ax[1].plot(x, t["gap up%"], label="gap up %"); ax[1].plot(x, t["session up%"], label="session up %"); ax[1].axhline(50, color="grey", lw=0.8)
        ax[1].set_ylabel("%"); ax[1].legend()
        ax[2].bar(x, t["mean gap%"], width=40, label="mean gap % per day"); ax[2].axhline(0, color="grey", lw=0.8); ax[2].set_ylabel("%"); ax[2].legend()
        RESULTS.mkdir(exist_ok=True); out = RESULTS / "08_rolling_window.png"; fig.tight_layout(); fig.savefig(out, dpi=120)
        print(f"[saved {out}]")
    rep.save()
