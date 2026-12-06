"""
cell29_improved.py - the owner's cell 29 query, improved for live use (research row 71, results/71_colab_probability.md).

Paste this whole file into ONE Colab cell. It only reads events_df and prints. It never places, changes or cancels an order.

WHAT ROW 71 FOUND FIRST (2026-10-02), so the printout is read the right way
    Run at every minute 09:20-14:25 of 2020-2026 against earlier days only, the machine's "60% or more" readings came
    true about 46-53% of the time, and buying the at-the-money option on them lost money after cost in every year.
    The printout below therefore shows the reading WITH its 95% range and the share needed to break even, so a reading
    whose range reaches down to the break-even is visibly not an edge.

WHAT CHANGED FROM CELL 29, AND WHY
    1. Only days BEFORE today are matched (today = the `today` you pass, else today's date in India). Cell 29 matched
       against every row of events_df, including today's own earlier minutes and, in a backtest, the future.
    2. Fast: one boolean filter, one pass for the 15-minute rule, and a numpy walk forward per matched trade
       (cell 29 re-scanned the whole table for every trade).
    3. The walk forward stops at 15:15 (`cap_time`), as the research measured it, and the default horizon is 50 minutes,
       your live setting (cell 29's own default was 10).
    4. It prints the matched count, the target-first share with its 95% range, the share needed to break even after
       option cost and time decay for the chosen size at the measured bid-ask spread, and the expected rupees per lot.
    5. build_events_df below rebuilds cell 25's table in seconds (cell 25's row-by-row search takes hours) with VIX
       forward-filled only, never backward.

USE
    events_df = build_events_df(os.path.join(DATA_DIR, "NIFTY 50_minute.csv"),
                                os.path.join(DATA_DIR, "INDIA VIX_minute.csv"))     # or cell 25's events_df.csv
    res = query_pattern_live(events_df, current_pct=-0.97, high_pct=-0.04, high_time="9:15", low_pct=-0.99,
                             low_time="12:05", current_time="13:35", target_pct=-0.10, stop_loss_pct=0.10,
                             india_vix=14.2, today="2026-05-15", days_to_expiry=1)
    The inputs are cell 29's, in cell 29's units: percentages of yesterday's LAST MINUTE close (not the official close),
    times as "HH:MM", target_pct > 0 for a rise (a call), < 0 for a fall (a put).

THE RUPEE FIGURES (MONEY below) are measured, not modelled: the after-cost rupees of ONE LOT OF 75 of the bought
at-the-money weekly NIFTY option, entered at a minute's close and sold at the close of the minute the index first touched
its target or stop (else at 50 minutes or 15:15), averaged over every minute 09:20-14:25 of 2020-01-01 to 2024-10-31
(Kaggle one-minute chains) and 2025-01-01 to 2026-05-14 (the Dhan file), real traded prices, the discount broker charges plus the
measured bid-ask spread (costs.py, row 62). They are scaled to `lot` exactly (charges and spread are per unit).
They were measured for 1:1 trades of 0.10%, 0.20% and 0.30% held up to 50 minutes; for any other target, stop or horizon
the tool interpolates and says so.
"""
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

# MONEY[(size %, "call" or "put", expiry group)] = (target first, stop first, neither), rupees per lot of 75, after cost
MONEY = {
    (0.10, "call", "expiry day"): (701, -721, -281),
    (0.10, "call", "1 day before"): (694, -763, -102),
    (0.10, "call", "2+ days"): (692, -772, -75),
    (0.10, "call", "all"): (694, -759, -125),
    (0.10, "put", "expiry day"): (716, -769, -325),
    (0.10, "put", "1 day before"): (690, -767, -206),
    (0.10, "put", "2+ days"): (666, -781, -197),
    (0.10, "put", "all"): (682, -775, -226),
    (0.20, "call", "expiry day"): (1525, -1229, -294),
    (0.20, "call", "1 day before"): (1398, -1334, -56),
    (0.20, "call", "2+ days"): (1389, -1363, -48),
    (0.20, "call", "all"): (1419, -1328, -102),
    (0.20, "put", "expiry day"): (1509, -1344, -343),
    (0.20, "put", "1 day before"): (1405, -1373, -268),
    (0.20, "put", "2+ days"): (1359, -1412, -235),
    (0.20, "put", "all"): (1401, -1390, -265),
    (0.30, "call", "expiry day"): (2389, -1597, -267),
    (0.30, "call", "1 day before"): (2111, -1797, -55),
    (0.30, "call", "2+ days"): (2039, -1848, -33),
    (0.30, "call", "all"): (2128, -1785, -88),
    (0.30, "put", "expiry day"): (2328, -1796, -306),
    (0.30, "put", "1 day before"): (2117, -1902, -240),
    (0.30, "put", "2+ days"): (2045, -1951, -229),
    (0.30, "put", "all"): (2119, -1908, -248),
}
MEASURED_SIZES = (0.10, 0.20, 0.30)
MEASURED_LOT = 75
ROW71_TEST_REALISED = "on 2020-2026 the 0.10% machine's 60-70% readings came true 46.2% of the time, its 70-80% readings 53.2%"


def _minute_index(hhmm):
    hh, mm = map(int, str(hhmm).split(":"))
    return hh * 60 + mm - (9 * 60 + 15)


def _wilson(k, n, z=1.96):
    if n <= 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half, centre + half


def _interp(size, which, side, group):
    """One of the measured averages at any size: linear between the measured sizes, scaled in proportion outside them."""
    xs = np.array(MEASURED_SIZES)
    ys = np.array([MONEY[(s, side, group)][which] for s in MEASURED_SIZES], float)
    if size <= xs[0]:
        return ys[0] * (size / xs[0]) if which < 2 else ys[0]
    if size >= xs[-1]:
        return ys[-1] * (size / xs[-1]) if which < 2 else ys[-1]
    return float(np.interp(size, xs, ys))


def build_events_df(nifty_csv, vix_csv):
    """Cell 25's events_df in seconds: the same columns and the same numbers (checked number for number against cell 25
    in row 71), with VIX forward-filled only. Both files: the Kaggle minute files (date, open, high, low, close, ...)."""
    nifty = pd.read_csv(nifty_csv)
    vix = pd.read_csv(vix_csv)
    nifty["date"] = pd.to_datetime(nifty["date"])
    vix["date"] = pd.to_datetime(vix["date"])
    nifty = nifty.sort_values("date").reset_index(drop=True)
    vix = vix.set_index("date").sort_index()
    df = nifty.merge(vix["close"].rename("vix"), left_on="date", right_index=True, how="left")
    df["vix"] = df["vix"].ffill()                                   # forward fill only: never a later VIX
    ts = df["date"]
    day = ts.dt.normalize()
    first = day.ne(day.shift())
    last_close = df.groupby(day)["close"].last()
    ref_day = last_close.shift(1)
    ref_day.iloc[0] = df.loc[first, "close"].iloc[0]                # first day: its own first close (cell 25)
    ref = day.map(ref_day).to_numpy(float)
    mi = (ts.dt.hour * 60 + ts.dt.minute - 555).to_numpy()
    hsf = df.groupby(day)["high"].cummax().to_numpy()
    lsf = df.groupby(day)["low"].cummin().to_numpy()
    prev_h = np.r_[-np.inf, hsf[:-1]]
    prev_l = np.r_[np.inf, lsf[:-1]]
    prev_h[first.to_numpy()] = -np.inf
    prev_l[first.to_numpy()] = np.inf
    mh = pd.Series(np.where(df["high"].to_numpy() > prev_h, mi, np.nan)).ffill().astype(int).to_numpy()
    ml = pd.Series(np.where(df["low"].to_numpy() < prev_l, mi, np.nan)).ffill().astype(int).to_numpy()
    c = df["close"].to_numpy(float)
    return pd.DataFrame({
        "date": ts.dt.date, "timestamp": ts, "minute_index": mi,
        "current_pct": ((c - ref) / ref) * 100.0, "high_so_far_pct": ((hsf - ref) / ref) * 100.0,
        "minute_of_high_so_far": mh, "low_so_far_pct": ((lsf - ref) / ref) * 100.0, "minute_of_low_so_far": ml,
        "high_low_order": np.where(mh < ml, "high_then_low", np.where(ml < mh, "low_then_high", "same")),
        "vix": df["vix"].to_numpy(float), "open": df["open"].to_numpy(float), "high": df["high"].to_numpy(float),
        "low": df["low"].to_numpy(float), "close": c})


def query_pattern_live(events_df, current_pct, high_pct, high_time, low_pct, low_time, current_time, target_pct,
                       stop_loss_pct, india_vix, high_low_order="Any", price_tol=0.10, high_low_tol=0.15,
                       current_time_tol_min=30, high_low_time_tol_min=60, vix_tol_frac=0.25, hit_target_within_min=50,
                       min_gap_between_trades_min=15, today=None, cap_time="15:15", lot=65, days_to_expiry=None,
                       show=True):
    """Cell 29's query_pattern with the same inputs, matching only days before `today`. Prints and returns the matched
    count, the target-first share with its 95% range, the break-even share and the expected rupees per lot. No orders."""
    if np.sign(target_pct) == np.sign(stop_loss_pct) or target_pct == 0:
        raise ValueError("target_pct and stop_loss_pct must have opposite signs")
    if today is None:
        today = (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).date()      # India date
    today = pd.Timestamp(today).date()
    dates = pd.to_datetime(events_df["date"]).dt.date.to_numpy()
    cur_idx, hi_idx, lo_idx = _minute_index(current_time), _minute_index(high_time), _minute_index(low_time)
    cap_idx = _minute_index(cap_time)
    mi = events_df["minute_index"].to_numpy(int)
    v = events_df["vix"].to_numpy(float)
    m = dates < today                                               # earlier days only
    m &= (mi >= cur_idx - current_time_tol_min) & (mi <= cur_idx + current_time_tol_min)
    m &= np.abs(events_df["current_pct"].to_numpy(float) - current_pct) <= price_tol
    m &= np.abs(events_df["high_so_far_pct"].to_numpy(float) - high_pct) <= high_low_tol
    m &= np.abs(events_df["low_so_far_pct"].to_numpy(float) - low_pct) <= high_low_tol
    mh = events_df["minute_of_high_so_far"].to_numpy(float)
    ml = events_df["minute_of_low_so_far"].to_numpy(float)
    m &= (mh >= hi_idx - high_low_time_tol_min) & (mh <= hi_idx + high_low_time_tol_min)
    m &= (ml >= lo_idx - high_low_time_tol_min) & (ml <= lo_idx + high_low_time_tol_min)
    if high_low_order != "Any":
        m &= events_df["high_low_order"].to_numpy() == high_low_order
    m &= (v >= india_vix * (1 - vix_tol_frac)) & (v <= india_vix * (1 + vix_tol_frac))
    cand = np.flatnonzero(m)
    # cell 29's one-trade-per-gap rule, day by day, in time order
    order = np.lexsort((mi[cand], dates[cand]))
    cand = cand[order]
    kept, last_day, last_min = [], None, -10 ** 9
    for r in cand:
        if dates[r] != last_day:
            last_day, last_min = dates[r], -10 ** 9
        if mi[r] - last_min >= min_gap_between_trades_min:
            kept.append(r)
            last_min = mi[r]
    kept = np.array(kept, int)
    # walk forward on the same day's bars, never past cap_time; a bar touching both levels is the stop (cell 29)
    hi_, lo_, cl_ = (events_df[k].to_numpy(float) for k in ("high", "low", "close"))
    ts_sorted = np.argsort(pd.to_datetime(events_df["timestamp"]).to_numpy(), kind="stable")
    rank = np.empty(len(ts_sorted), int)
    rank[ts_sorted] = np.arange(len(ts_sorted))
    target_n = stop_n = neither_n = 0
    times = []
    for r in kept:
        entry = cl_[r]
        t_price = entry * (1 + target_pct / 100)
        s_price = entry * (1 + stop_loss_pct / 100)
        end = min(mi[r] + hit_target_within_min, cap_idx)
        k = rank[r] + 1
        outcome = None
        while k < len(ts_sorted):
            j = ts_sorted[k]
            if dates[j] != dates[r] or mi[j] > end:
                break
            ht = hi_[j] >= t_price if target_pct > 0 else lo_[j] <= t_price
            hs = hi_[j] >= s_price if stop_loss_pct > 0 else lo_[j] <= s_price
            if ht and hs:
                outcome = "stop"
            elif ht:
                outcome = "target"
                times.append(mi[j] - mi[r])
            elif hs:
                outcome = "stop"
            if outcome:
                break
            k += 1
        if outcome == "target":
            target_n += 1
        elif outcome == "stop":
            stop_n += 1
        else:
            neither_n += 1
    n = len(kept)
    share = target_n / n if n else float("nan")
    lo95, hi95 = _wilson(target_n, n)
    side = "call" if target_pct > 0 else "put"
    group = "all" if days_to_expiry is None else ("expiry day" if days_to_expiry <= 0 else
                                                 "1 day before" if days_to_expiry == 1 else "2+ days")
    size_t, size_s = abs(target_pct), abs(stop_loss_pct)
    exact = (size_t == size_s and round(size_t, 2) in MEASURED_SIZES and hit_target_within_min == 50)
    scale = lot / MEASURED_LOT
    w = _interp(size_t, 0, side, group) * scale
    l_ = _interp(size_s, 1, side, group) * scale
    u = _interp(size_t, 2, side, group) * scale
    q = neither_n / n if n else 0.0
    breakeven = (-(1 - q) * l_ - q * u) / (w - l_) if w > l_ else float("nan")
    expected = (target_n * w + stop_n * l_ + neither_n * u) / n if n else float("nan")
    if show:
        print("=" * 90)
        print(f"Matched against days before {today}: {n} past trades "
              f"(one per {min_gap_between_trades_min} minutes a day), {len(cand)} matching minutes before that rule")
        if n == 0:
            print("No match: the machine has nothing to say for these inputs.")
        else:
            print(f"  target first {target_n} ({100 * share:.1f}%), stop first {stop_n} ({100 * stop_n / n:.1f}%), "
                  f"neither within {hit_target_within_min} min / {cap_time}: {neither_n} ({100 * q:.1f}%)")
            print(f"  target-first share {100 * share:.1f}%, 95% range {100 * lo95:.1f}% to {100 * hi95:.1f}%"
                  + ("" if n >= 30 else "   (fewer than 30 matches: row 71 would not trade on this)"))
            print(f"  break-even share for a bought at-the-money {side}: {100 * breakeven:.1f}% "
                  f"(option cost, time decay and the measured spread, {group if group != 'all' else 'all expiry days'})")
            print(f"  expected after-cost rupees per lot of {lot}: Rs {expected:+,.0f}")
            if np.isfinite(lo95) and lo95 > breakeven:
                verdict = "the whole 95% range is above the break-even"
            elif np.isfinite(hi95) and hi95 < breakeven:
                verdict = "the whole 95% range is BELOW the break-even: a bought option loses here"
            else:
                verdict = "the 95% range includes the break-even: no evidence of an edge"
            print(f"  reading: {verdict}.")
            print(f"  remember: {ROW71_TEST_REALISED} (row 71); readings run high.")
            if times:
                print(f"  minutes to target: mean {np.mean(times):.1f}, 90th percentile {np.percentile(times, 90):.0f}")
        if not exact:
            print("  note: rupees were measured for 1:1 trades of 0.10/0.20/0.30% held up to 50 minutes; these inputs "
                  "differ, so they are interpolated")
        print("  This tool only prints. It never places an order.")
        print("=" * 90)
    return {"N_total": n, "N_success": target_n, "N_stop": stop_n, "N_neither": neither_n,
            "targetProbability": share, "range95": (lo95, hi95), "breakeven_share": breakeven,
            "expected_rs_per_lot": expected, "lot": lot, "side": side, "money_measured_exactly": exact,
            "mean_time_to_target": float(np.mean(times)) if times else float("nan"),
            "trades_used": events_df.iloc[kept][["date", "minute_index"]] if n else events_df.iloc[[]][["date", "minute_index"]]}
