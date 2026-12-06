"""
Step 63 - THE OPEN-FADE BASKET. The frozen opening-gap fade traded on the stocks with the highest TRAIN (2010-2021)
fade profit per trade (the top third of stage one's 165, the frozen five left out), graded on the forward months after
2026-05-15, which no test had read for these stocks; the same basket on 2022-2026 is shown beside it as IN-SAMPLE.

ROADMAP ROW 63, AS REGISTERED (2026-10-02, before any day after 2026-05-15 was read for any stock but the frozen five).
Held below as ROW63, checked against research/roadmap.md on every run and printed in the report as written.

THE RULE (expands row 63; fixed in this header before any forward day of the basket was read)
    hash        23_stock_holdout.hard_rule(): the SHA-256 of results/22_frozen_rules.json's rules block must match the
                stored hash and roadmap row 22, and 22_freeze_rules.verify() must pass, before any price is read; then
                23's check_rules(): the frozen rule is the gap-fill fade with stage one's parameters (20, 15, 0.5).
    TRAIN       23's reproduce_train(): stage one's clipped loaders give back every frozen TRAIN number of the five and
                the TRAIN fade figure of all 165 stocks (the ranking's input) to the last printed digit.
    the trade   not re-implemented: 22_freeze_rules.rule_trades through 23's holdout_trades, the code row 23 graded.
                After a gap bigger than half the spread (sample standard deviation) of the previous 20 days' gaps,
                SHORT at the official open after a gap up, LONG after a gap down; a limit at yesterday's official close,
                counted filled when the day's range reaches it, exit there; otherwise out at the official close; no stop.
    the basket  rank the 165 by their TRAIN fade profit per trade (the frozen file's fade_per_stock_train, row 23's
                placebo TRAIN column), highest first. Top third = ranks 1-55, bottom third = ranks 111-165. The frozen
                five (MARICO, DABUR, OBEROIRLTY, GODREJCP, TRENT) are left out wherever they fall, and nothing is moved up
                to replace them: four sit in the top third (TRENT 7, OBEROIRLTY 25, MARICO 43, DABUR 53), so the basket
                is the other 51; GODREJCP is 57th, in the middle third. Controls: the bottom third (55 stocks) and all
                160 non-frozen stocks. A tie at either cut stops the run.
    TIE-OUT     before anything else: row 23's placebo figures on 2022-01-01 to 2026-05-15 at row 23's own cost, as
                printed in results/23_stock_holdout.md (123 of 165 stocks positive, the median stock Rs +96 a trade per
                Rs 1 lakh, ...), and the five's grade; then the five's forward trades against row 25's ledger
                (results/stock_forward_ledger.csv, read only): same trades, same direction, profit within whole-share
                rounding (2e-4 of the position, 25_stock_forward.py's own check). Any mismatch stops the run.
    FORWARD     eod2 daily prices on disk, 2026-05-18 (the first trading day after 2026-05-15) to the last day on disk;
                no git pull, no download. As 25_stock_forward.py does: the calendar is 23's session_list() (NIFTY's
                days, then eod2's market tracker), loaders start 2026-04-01 so the 20-day gap window is full on the
                first forward day, and no trade before 2026-05-16 counts. The frozen five's forward trades are computed
                only for the tie-out and are excluded from every group.
    IN-SAMPLE   the same groups on 2022-01-01 to 2026-05-15, from row 23's holdout trades; labelled in-sample because
                row 23's placebo was read on those years.
    survivorship  23's survivorship() on each stretch, as rows 23 and 25 apply it: a name stops from the first date
                the per-date F&O list has rows without it (eod2's ISIN symbol history, renames followed) and does not
                restart; a date with no rows carries the last known status forward (the list ends 2026-09-30).
    cost        costs.equity_round_trip(value, delivery=False) at the discount broker, proportional to the value (0.0352% a round
                trip, the frozen cost), PLUS the registered 0.05% full bid-ask spread, paid half in and half out:
                every figure uses net = row 23's net - 0.0005. One cost basis; nothing before cost is shown.
    break-even spread  the widest full bid-ask spread at which the average trade still makes money after costs.py's
                charge: the average trade after the full cost plus the 0.05% already charged (row 24's definition).
    GATE        forward basket: average trade after cost above zero, t above 2 with the luck-wobble on DAILY book
                returns (each day's trades added up at equal rupees, then t = mean / sd x sqrt(days) over every trading
                day of the stretch, a day without a trade counting as zero), at least 200 trades. Secondary: the
                basket's average trade after cost beats the bottom third's. The trade-level t is shown beside it,
                labelled flattering (it treats the trades of one day as independent).
    sizing      the test capital, equal rupees a trade, total open exposure on any day at most 5 x capital (Rs 50 lakh, the
                intraday margin). All-in = Rs 50 lakh / the basket names allowed to trade on 2026-05-18, rounded down
                to Rs 1,000 (a name trades at most once a day and names only drop out, so the cap holds every day).
                Risk-managed = the largest equal rupees a trade whose worst losing run on the whole record on disk (the
                basket's daily book, 2022-01-03 to the last forward day; mclib.worst_run_rs) stays at or under 20% of
                capital, rounded down to Rs 1,000 and capped at all-in. Both are read on the forward months only; the
                in-sample stretch stays per Rs 1 lakh, since the forward sizes would break the cap on its busy days.

KNOWN LIMITS, stated up front
    Every entry is a paper fill at NSE's official open, the pre-open call auction price; whether a retail order placed
    on the 9:07 indicative price fills near it is row 24's live log. The exit is NSE's official close (from 2026-08-03
    set by the closing auction for F&O stocks); the discount broker's automatic square-off of cash intraday positions moved to
    3:00 PM (web, unverified), so a live intraday position cannot be held to it. eod2 has no bid-ask and no
    intraday prices, so neither the 3:00 PM price nor the spread is measured here. The rule is not changed for either.

Run:
  .venv/bin/python 63_open_fade_basket.py          (prints everything)
  .venv/bin/python 63_open_fade_basket.py --save   (also writes results/63_open_fade_basket.md)
"""
import argparse
import importlib.util
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import costs
from mclib import CAPITAL, DD_LIMIT, check_markdown, of, worst_run_rs

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
REPORT = RESULTS / "63_open_fade_basket.md"
LEDGER = RESULTS / "stock_forward_ledger.csv"


def load_mod(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


s23 = load_mod("s23_for_row63", "23_stock_holdout.py")          # row 23's engine, reused, never restated

LAKH = s23.LAKH
HOLD_START, HOLD_END, WARMUP_START = s23.HOLD_START, s23.HOLD_END, s23.WARMUP_START
FWD_START, FWD_WARMUP = "2026-05-16", "2026-04-01"               # as 25_stock_forward.py
FIRST_FWD_DAY = pd.Timestamp("2026-05-18")
THIRD = 55
SPREAD = 0.0005                                                  # the registered full bid-ask spread, 0.05% a round trip
T_BAR, MIN_TRADES = 2.0, 200
EXPOSURE_CAP = 5 * CAPITAL                                       # Rs 50 lakh: the intraday margin limit on the test capital
CLOSE_AUCTION_FROM = pd.Timestamp("2026-08-03")                  # web: F&O stocks' official close set by a closing auction
PREOPEN_CHANGE_FROM = pd.Timestamp("2026-09-07")                 # web: pre-open order entry closes at random 9:08-9:10
LEDGER_TOL = 2e-4                                                # 25_stock_forward.py's own whole-share check

ROW63 = ("| 63 | THE OPEN-FADE BASKET (registered 2026-10-02 from row 23's placebo, before any day after 2026-05-15 was "
         "read for any stock but the frozen five) | the frozen gap-fade rule unchanged (row 22's table: when today's gap "
         "is larger than half the spread of the last 20 gaps, fade it at the official open, take profit at yesterday's "
         "close, else exit at the official close), traded on the third of stage one's 165 stocks with the highest TRAIN "
         "(2010-2021) fade profit per trade, from row 23's placebo TRAIN column, the frozen five left out; survivorship "
         'from the per-date F&O list; equal rupees a trade, total open exposure up to 5 times capital (intraday margin); '
         'controls beside it: the bottom third and all 160 | eod2 daily prices, 2026-05-18 to the last day on disk; the '
         "frozen five's forward trades (row 25) are the only trades read in those months, so they are excluded | the "
         'forward months decide; the 2022-2026 holdout is spent for this purpose and is shown as in-sample | cash intraday'
         ' from costs.py plus a 0.05% spread, with the break-even spread | the basket makes money after cost with t above '
         '2, the luck-wobble computed on DAILY book returns since trades on one day move together, at least 200 trades; '
         'and the top third beats the bottom third (secondary) | not run | PROPOSED |')

# What results/23_stock_holdout.md printed (placebo table, yardstick table, grade table, the added rank correlation) and
# what row 25's ledger holds; this run must give back every one of them before it reads a forward day of the basket.
ROW23_PRINTED = {
    "placebo: stocks that made money after cost": "123 of 165",
    "placebo: the median stock, Rs a trade per Rs 1 lakh": "+96",
    "placebo: the median stock in TRAIN, Rs": "+263",
    "placebo: least traded third, median stock, Rs": "+112",
    "placebo: middle third, median stock, Rs": "+96",
    "placebo: most traded third, median stock, Rs": "+44",
    "placebo: the frozen five, their average, Rs": "+186",
    "placebo: luck's bar from random five-stock baskets, Rs (p)": "+164 (0.019)",
    "placebo: TRAIN fade profit against 2022-2026 fade profit, rank correlation": "0.50",
    "grade: MARICO, trades / Rs a trade / luck-wobble": "505 / +270 / 6.65",
    "grade: DABUR, trades / Rs a trade / luck-wobble": "499 / +140 / 3.36",
    "grade: OBEROIRLTY, trades / Rs a trade / luck-wobble": "556 / +157 / 2.75",
    "grade: GODREJCP, trades / Rs a trade / luck-wobble": "539 / +170 / 3.65",
    "grade: TRENT, trades / Rs a trade / luck-wobble": "537 / +192 / 3.41",
}


def r1(pct) -> str:
    return s23.r1(pct)                                           # percent per trade as rupees per Rs 1 lakh, signed


# ----------------------------------------------------------------------------- the hard rule, TRAIN, the in-sample stretch
def in_sample_stretch():
    m22 = s23.load_mod("s22_row63", "22_freeze_rules.py")
    frozen, h = s23.hard_rule(m22)                               # nothing after 2021 is read before this returns
    m20 = s23.load_mod("s20_row63_clipped", "20_stock_screen.py")   # clipped at 2021-12-31, untouched
    five = s23.check_rules(frozen, m20)
    assert abs(s23.CASH_RT - m22.CASH_RT) < 1e-15, "the cash cost differs from the frozen one"
    for v in (50_000, LAKH, 2 * LAKH, 5 * LAKH):                 # proportional: the cost per rupee is the same at any size
        assert abs(costs.equity_round_trip(v, delivery=False) / v - s23.CASH_RT) < 1e-15
    reg = m20.registered_row_check(ROW63, 63)
    print(f"[hard rule] SHA-256 {h} verified; frozen at {frozen['frozen_at']}; row 63 {reg}")
    t0 = time.time()
    train = s23.reproduce_train(m20, m22, frozen, five)
    print(f"[train] the five and all {train['n_kept']} stocks reproduce the frozen TRAIN numbers ({time.time() - t0:.0f} s)")
    m20h = s23.load_mod("s20_row63_holdout", "20_stock_screen.py")
    cal = s23.holdout_calendar(m20h, WARMUP_START, HOLD_END)
    assert cal.max() <= pd.Timestamp(HOLD_END)
    meta = train["meta"]
    Bh = s23.unclipped_panel(m20h, meta, WARMUP_START, HOLD_END, cal)
    surv, cover = s23.survivorship(meta, cal, HOLD_START, HOLD_END)
    ends = {s: pd.Timestamp(Bh["info"][s]["last_train_day"]) for s in meta["symbol"]}
    stops = {}
    for s in meta["symbol"]:                                     # exactly as 23's compute()
        fa = surv.loc[s, "first_absent"]
        eod_end = ends[s] + pd.Timedelta(days=1) if ends[s] < cal[-1] else None
        cands = [d for d in (fa, eod_end) if d is not None and pd.notna(d)]
        stops[s] = min(cands) if cands else pd.Timestamp.max
    sessions = s23.session_list()
    trades = s23.holdout_trades(m20h, m22, None, Bh, meta, stops, HOLD_START, HOLD_END, sessions, with_options=False)
    cal_hold = cal[(cal >= pd.Timestamp(HOLD_START)) & (cal <= pd.Timestamp(HOLD_END))]
    return {"m22": m22, "frozen": frozen, "hash": h, "five": five, "reg": reg, "train": train, "meta": meta,
            "trades": trades, "cal": cal_hold, "surv": surv, "cover": cover, "stops": stops, "sessions": sessions,
            "flags": Bh["flags"]}


def tie_out_row23(ins):
    """Row 23's placebo and grade, recomputed at row 23's own cost before anything else; stop on any difference."""
    five, trades = ins["five"], ins["trades"]
    pl, luck = s23.placebo(trades, five, ins["train"]["train_mean"])
    thirds = pl.groupby("liquidity third", observed=True)["mean_pct"].median()
    rho = spearmanr(pl["train_mean_pct"], pl["mean_pct"]).statistic
    got = {
        "placebo: stocks that made money after cost": f"{luck['positive']} of {luck['stocks_with_trades']}",
        "placebo: the median stock, Rs a trade per Rs 1 lakh": r1(luck["median_165"]),
        "placebo: the median stock in TRAIN, Rs": r1(luck["train_median_165"]),
        "placebo: least traded third, median stock, Rs": r1(thirds["least traded third"]),
        "placebo: middle third, median stock, Rs": r1(thirds["middle third"]),
        "placebo: most traded third, median stock, Rs": r1(thirds["most traded third"]),
        "placebo: the frozen five, their average, Rs": r1(luck["five_mean"]),
        "placebo: luck's bar from random five-stock baskets, Rs (p)": f"{r1(luck['basket_95'])} ({luck['basket_p']:.3f})",
        "placebo: TRAIN fade profit against 2022-2026 fade profit, rank correlation": f"{rho:.2f}",
    }
    for s in five:
        st = s23.stats(trades[s]["net"])
        got[f"grade: {s}, trades / Rs a trade / luck-wobble"] = f"{st['n']} / {r1(st['mean_pct'])} / {st['t']:.2f}"
    rows = [{"figure": k, "row 23's report": v, "this run": got[k], "same?": "yes" if got[k] == v else "NO"}
            for k, v in ROW23_PRINTED.items()]
    bad = [r for r in rows if r["same?"] != "yes"]
    if bad:
        raise SystemExit(f"STOP: the tie-out with row 23 failed on {len(bad)} figures, e.g. {bad[:3]}")
    print(f"[tie-out] all {len(rows)} of row 23's printed figures come back exactly")
    return {"rows": rows, "placebo": pl, "luck": luck, "rho": rho}


# ----------------------------------------------------------------------------- the forward stretch
def forward_stretch(ins):
    sessions = ins["sessions"]
    data_end = sessions[-1]
    cal_f = sessions[(sessions >= pd.Timestamp(FWD_WARMUP)) & (sessions <= data_end)]
    m20f = s23.load_mod("s20_row63_forward", "20_stock_screen.py")
    end = data_end.date().isoformat()
    meta = ins["meta"]
    Bf = s23.unclipped_panel(m20f, meta, FWD_WARMUP, end, cal_f)
    surv, cover = s23.survivorship(meta, cal_f, FWD_START, end)
    stops = {s: (surv.loc[s, "first_absent"] if pd.notna(surv.loc[s, "first_absent"]) else pd.Timestamp.max)
             for s in meta["symbol"]}                            # as 25_stock_forward.py
    trades = s23.holdout_trades(m20f, ins["m22"], None, Bf, meta, stops, FWD_START, end, sessions, with_options=False)
    cal_fwd = cal_f[cal_f >= pd.Timestamp(FWD_START)]
    assert cal_fwd[0] == FIRST_FWD_DAY, f"the first forward day is {cal_fwd[0].date()}"
    last_day = {s: Bf["info"][s]["last_train_day"] for s in meta["symbol"]}
    return {"trades": trades, "cal": cal_fwd, "surv": surv, "cover": cover, "stops": stops, "data_end": data_end,
            "last_day": last_day, "flags": Bf["flags"]}


def tie_out_row25(fwd, five):
    """The five's forward trades from this run against row 25's stored ledger."""
    led = pd.read_csv(LEDGER, dtype={"date_in": str})
    led = led[pd.to_datetime(led["date_in"]) <= fwd["data_end"]]
    mine = []
    for s in five:
        for d, t in fwd["trades"][s].iterrows():
            mine.append({"date_in": d.date().isoformat(), "symbol": s, "dir": "short" if t["gap"] > 0 else "long",
                         "net": float(t["net"])})
    mine = pd.DataFrame(mine)
    both = led.merge(mine, on=["date_in", "symbol"], how="outer", indicator=True)
    only = both[both["_merge"] != "both"]
    if len(only):
        raise SystemExit(f"STOP: {len(only)} forward trades of the five differ from row 25's ledger: {only.head(3).to_dict('records')}")
    both["ledger_net"] = both["profit_after_cost_rs"] / both["position_rs"]
    diff = float((both["ledger_net"] - both["net"]).abs().max())
    same_dir = bool((both["direction"] == both["dir"]).all())
    if diff >= LEDGER_TOL or not same_dir:
        raise SystemExit(f"STOP: the five's forward trades differ from row 25's ledger (largest gap {diff:.6f}, "
                         f"directions agree: {same_dir})")
    out = {"trades": len(both), "first": both["date_in"].min(), "last": both["date_in"].max(), "max_diff": diff,
           "ledger_rs_2_lakh": float(led["profit_after_cost_rs"].mean()),
           "mine_rs_2_lakh": float(mine["net"].mean() * 2 * LAKH)}
    print(f"[tie-out] row 25's ledger: {out['trades']} trades {out['first']} to {out['last']}, same days and directions, "
          f"largest difference {diff * 100:.4f}% of the position (whole shares)")
    return out


# ----------------------------------------------------------------------------- the groups and their grades
def thirds(train_mean, five):
    order = sorted(train_mean, key=lambda s: (-train_mean[s], s))
    v = [train_mean[s] for s in order]
    if v[THIRD - 1] == v[THIRD] or v[-THIRD - 1] == v[-THIRD]:
        raise SystemExit("STOP: a tie in the TRAIN figure at a third's cut; the registered rule does not say how to break it")
    top, bottom, middle = order[:THIRD], order[-THIRD:], order[THIRD:-THIRD]
    groups = {"basket": [s for s in top if s not in five], "middle": [s for s in middle if s not in five],
              "bottom": [s for s in bottom if s not in five], "all160": [s for s in order if s not in five]}
    rank = {s: i + 1 for i, s in enumerate(order)}
    return groups, rank, {s: rank[s] for s in five}


def with_spread(trades):
    return {s: tr.assign(net=tr["net"] - SPREAD) for s, tr in trades.items()}


def grade(t63, names, cal):
    """Trade-level and daily-book figures for one group over one stretch, per Rs 1 lakh a trade."""
    parts = [t63[s] for s in names if len(t63[s])]
    pooled = pd.concat(parts) if parts else pd.DataFrame(columns=["net", "filled"])
    st = s23.stats(pooled["net"])
    day = s23.book_daily(t63, names, cal).sum(axis=1)            # each day's trades added up, a flat day = 0
    count = pd.Series(1, index=pooled.index).groupby(level=0).sum().reindex(cal, fill_value=0)
    t_day = float(day.mean() / day.std(ddof=1) * np.sqrt(len(day))) if len(day) > 1 and day.std() > 0 else np.nan
    dt = day[count > 0]
    t_traded = float(dt.mean() / dt.std(ddof=1) * np.sqrt(len(dt))) if len(dt) > 1 and dt.std() > 0 else np.nan
    per_stock = {s: float(t63[s]["net"].mean()) for s in names if len(t63[s])}
    return {"n": st["n"], "won": st["won"], "mean_pct": st["mean_pct"], "t_trade": st["t"], "t_day": t_day,
            "t_traded_days": t_traded, "days": int(len(day)), "days_traded": int((count > 0).sum()),
            "most_trades_one_day": int(count.max()) if len(count) else 0, "names_traded": len(per_stock),
            "names_positive": int(sum(v > 0 for v in per_stock.values())), "break_even_pct": st["mean_pct"] + SPREAD * 100,
            "fill_rate": float(pooled["filled"].astype(bool).mean()) if len(pooled) else np.nan, "daily": day,
            "count": count, "pooled": pooled, "best_day_share": float(day.max() / day.sum()) if day.sum() > 0 else np.nan}


def gap_between(t63, a, b, cal):
    """Luck-wobble of the gap between two groups: each day, a's average trade minus b's, on days both traded."""
    def day_mean(names):
        parts = [t63[s]["net"] for s in names if len(t63[s])]
        return pd.concat(parts).groupby(level=0).mean().reindex(cal) if parts else pd.Series(np.nan, index=cal)
    d = (day_mean(a) - day_mean(b)).dropna()
    t = float(d.mean() / d.std(ddof=1) * np.sqrt(len(d))) if len(d) > 1 else np.nan
    return {"mean_pct": float(d.mean() * 100), "t": t, "days": int(len(d))}


def sizing(t_in, t_fw, basket, cal_in, cal_fw, allowed, months):
    all_in = float(np.floor(EXPOSURE_CAP / allowed / 1000) * 1000)
    rec = {s: pd.concat([t_in[s], t_fw[s]]) for s in basket}
    cal_rec = cal_in.append(cal_fw)
    assert cal_rec.is_unique and cal_rec.is_monotonic_increasing
    rz = s23.risk_size(rec, basket, cal_rec)                     # row 23's: only its uncapped figure is used here
    risk = float(min(all_in, np.floor(rz["uncapped_rs"] / 1000) * 1000))
    daily_fw = s23.book_daily(t_fw, basket, cal_fw)
    w_in = worst_run_rs(s23.book_daily(t_in, basket, cal_in).sum(axis=1).to_numpy() * LAKH)
    w_fw = worst_run_rs(daily_fw.sum(axis=1).to_numpy() * LAKH)
    out = {"all_in_rs": all_in, "risk_rs": risk, "capped": bool(rz["uncapped_rs"] > all_in), "uncapped_rs": rz["uncapped_rs"],
           "w1_record": rz["worst_run_at_1_lakh"], "w1_in": w_in, "w1_fw": w_fw, "allowed": allowed, "sizes": {}}
    for lab, size in (("risk-managed", risk), ("all-in", all_in)):
        b = s23.book_at(size, daily_fw, months)
        b["record_worst_run_rs"] = rz["worst_run_at_1_lakh"] * size / LAKH
        b["most_open_value_rs"] = b["most_open_same_day"] * size
        out["sizes"][lab] = b
    return out


def day_t(net: pd.Series, cal) -> float:
    """t over every day of `cal` of the day's trades added up (a day without a trade counts as zero)."""
    day = net.groupby(level=0).sum().reindex(cal, fill_value=0.0)
    return float(day.mean() / day.std(ddof=1) * np.sqrt(len(day))) if len(day) > 1 and day.std() > 0 else np.nan


def dmy(d) -> str:
    return f"{d.day} {d.strftime('%b')}"


def slices(g, cal, size_rs):
    """The forward basket cut by exit and by the dates NSE's open and close changed (web-sourced dates)."""
    pooled, rows = g["pooled"], []
    filled = pooled["filled"].astype(bool).to_numpy()
    idx = pooled.index
    c1 = cal[cal < CLOSE_AUCTION_FROM]
    c2 = cal[(cal >= CLOSE_AUCTION_FROM) & (cal < PREOPEN_CHANGE_FROM)]
    c3 = cal[cal >= PREOPEN_CHANGE_FROM]
    cuts = [("exit: take-profit at yesterday's close", filled, cal),
            ("exit: held to the official close", ~filled, cal),
            (f"dates: {dmy(c1[0])} to {dmy(c1[-1])} (old open, old close)", idx < CLOSE_AUCTION_FROM, c1),
            (f"dates: {dmy(c2[0])} to {dmy(c2[-1])} (closing auction sets the close)",
             (idx >= CLOSE_AUCTION_FROM) & (idx < PREOPEN_CHANGE_FROM), c2),
            (f"dates: {dmy(c3[0])} to {dmy(c3[-1])} (new pre-open as well)", idx >= PREOPEN_CHANGE_FROM, c3)]
    for lab, m, c in cuts:
        sub = pooled[m]
        rows.append({"slice": lab, "days": len(c), "trades": len(sub), "share": len(sub) / len(pooled),
                     "mean_pct": float(sub["net"].mean() * 100) if len(sub) else np.nan, "t_day": day_t(sub["net"], c),
                     "total_rs": float(sub["net"].sum() * size_rs)})
    return rows


def by_month(g, cal, size_rs):
    pooled, rows = g["pooled"], []
    for (y, m), sub in pooled.groupby([pooled.index.year, pooled.index.month]):
        c = cal[(cal.year == y) & (cal.month == m)]
        day = sub["net"].groupby(level=0).sum().reindex(c, fill_value=0.0)
        rows.append({"month": pd.Timestamp(year=y, month=m, day=1).strftime("%b %Y"), "first": c[0], "last": c[-1],
                     "days": len(c), "trades": len(sub), "names": int(sub["symbol"].nunique()),
                     "mean_pct": float(sub["net"].mean() * 100), "t_day": day_t(sub["net"], c),
                     "total_rs": float(sub["net"].sum() * size_rs), "won_days": int((day > 0).sum())})
    return rows


# ----------------------------------------------------------------------------- run
def compute():
    t0 = time.time()
    ins = in_sample_stretch()
    tie23 = tie_out_row23(ins)                                   # BEFORE anything else is computed
    five = ins["five"]
    fwd = forward_stretch(ins)
    tie25 = tie_out_row25(fwd, five)
    groups, rank, five_rank = thirds(ins["train"]["train_mean"], five)
    print(f"[groups] basket {len(groups['basket'])}, middle {len(groups['middle'])}, bottom {len(groups['bottom'])}, "
          f"all {len(groups['all160'])}; frozen ranks {five_rank}")
    t_in, t_fw = with_spread(ins["trades"]), with_spread(fwd["trades"])
    for d in (t_in, t_fw):                                       # each pooled trade remembers its stock
        for s, tr in d.items():
            tr["symbol"] = s
    months_fw = (fwd["data_end"] - pd.Timestamp(FWD_START)).days / (365.25 / 12)
    G = {}
    for key in ("basket", "middle", "bottom", "all160"):
        G[("fwd", key)] = grade(t_fw, groups[key], fwd["cal"])
        G[("in", key)] = grade(t_in, groups[key], ins["cal"])
    gaps = {"fwd": gap_between(t_fw, groups["basket"], groups["bottom"], fwd["cal"]),
            "in": gap_between(t_in, groups["basket"], groups["bottom"], ins["cal"])}
    allowed = [s for s in groups["basket"] if fwd["stops"][s] > FIRST_FWD_DAY
               and fwd["last_day"][s] and pd.Timestamp(fwd["last_day"][s]) >= FIRST_FWD_DAY]
    size = sizing(t_in, t_fw, groups["basket"], ins["cal"], fwd["cal"], len(allowed), months_fw)
    gb = G[("fwd", "basket")]
    gate = {"mean_ok": gb["mean_pct"] > 0, "t_ok": gb["t_day"] > T_BAR, "n_ok": gb["n"] >= MIN_TRADES}
    gate["passes"] = all(gate.values())
    gate["secondary"] = G[("fwd", "basket")]["mean_pct"] > G[("fwd", "bottom")]["mean_pct"]
    risk = size["risk_rs"]
    res = {"ins": ins, "fwd": fwd, "tie23": tie23, "tie25": tie25, "groups": groups, "rank": rank, "five_rank": five_rank,
           "G": G, "gaps": gaps, "allowed": allowed, "size": size, "gate": gate, "months_fw": months_fw,
           "slices": slices(gb, fwd["cal"], risk), "months": by_month(gb, fwd["cal"], risk), "five": five}
    res.update(extras(res, t_in, t_fw))
    show(res)
    print(f"[done] {time.time() - t0:.0f} s")
    return res


def run_dates(day: pd.Series):
    """Where the worst losing run of a daily rupee series starts (its high) and ends (its low)."""
    cum = day.cumsum()
    dd = cum.cummax() - cum
    low = dd.idxmax()
    return cum.loc[:low].idxmax(), low


def timeline(G, cal_in, cal_fw):
    """In-sample years, then forward months: the basket beside the bottom third and all 160."""
    rows = []
    for stretch, cal, monthly in (("in", cal_in, False), ("fwd", cal_fw, True)):
        keys = sorted(set(zip(cal.year, cal.month))) if monthly else [(y, None) for y in sorted(set(cal.year))]
        for y, mth in keys:
            c = cal[(cal.year == y) & ((cal.month == mth) if monthly else True)]
            row = {"stretch": stretch, "first": c[0], "last": c[-1], "days": len(c)}
            for g in ("basket", "bottom", "all160"):
                p = G[(stretch, g)]["pooled"]
                sub = p[(p.index >= c[0]) & (p.index <= c[-1])]
                row[g] = {"n": len(sub), "mean_pct": float(sub["net"].mean() * 100) if len(sub) else np.nan,
                          "t_day": day_t(sub["net"], c)}
            rows.append(row)
    return rows


def extras(res, t_in, t_fw):
    groups, G, ins, fwd = res["groups"], res["G"], res["ins"], res["fwd"]
    tm = ins["train"]["train_mean"]
    rho = {}
    for w, t in (("in", t_in), ("fwd", t_fw)):
        xs = [(tm[s], float(t[s]["net"].mean())) for s in groups["all160"] if len(t[s])]
        rho[w] = {"rho": float(spearmanr([a for a, _ in xs], [b for _, b in xs]).statistic), "stocks": len(xs)}
    rec = {s: pd.concat([t_in[s], t_fw[s]]) for s in groups["basket"]}
    rec_day = s23.book_daily(rec, groups["basket"], ins["cal"].append(fwd["cal"])).sum(axis=1)
    fw_day = s23.book_daily(t_fw, groups["basket"], fwd["cal"]).sum(axis=1)
    p5 = pd.concat([t_fw[s] for s in res["five"]])
    five_fwd = {"n": len(p5), "mean_pct": float(p5["net"].mean() * 100), "t_day": day_t(p5["net"], fwd["cal"])}
    meta = ins["meta"].set_index("symbol")
    prices = {}
    for s in res["allowed"]:                                     # share price on the first forward day, for whole shares
        px = pd.read_csv(s23.DATA / "eod2_data" / "daily" / meta.loc[s, "eod2_file"], usecols=["Date", "Open"])
        hit = px[px["Date"].astype(str).str[:10] == FIRST_FWD_DAY.date().isoformat()]
        if len(hit):
            prices[s] = float(hit["Open"].iloc[0])
    liq = res["tie23"]["placebo"]["liquidity third"]
    left = {s: ins["stops"][s] for s in groups["basket"] if s not in res["allowed"]}
    return {"rho": rho, "record_run": run_dates(rec_day), "fwd_run": run_dates(fw_day), "five_fwd": five_fwd,
            "prices": prices, "liq": liq, "left": left, "timeline": timeline(G, ins["cal"], fwd["cal"])}


def show(res):
    G = res["G"]
    print("\n[the groups, after cash intraday cost and the 0.05% spread, per Rs 1 lakh a trade]")
    for (w, k), g in G.items():
        print(f"  {w:3s} {k:7s} names {g['names_traded']:3d} (+{g['names_positive']}) trades {g['n']:6d} per trade "
              f"{r1(g['mean_pct']):>5s} t(day) {g['t_day']:5.2f} t(traded days) {g['t_traded_days']:5.2f} t(trade) "
              f"{g['t_trade']:5.2f} days {g['days']} traded {g['days_traded']} most/day {g['most_trades_one_day']} "
              f"break-even {g['break_even_pct']:.3f}% fill {g['fill_rate']:.3f}")
    print(f"  gap basket-bottom: {res['gaps']}")
    print(f"[gate] {res['gate']}")
    sz = res["size"]
    print(f"[sizing] allowed {sz['allowed']} -> all-in Rs {sz['all_in_rs']:,.0f}; worst run at Rs 1 lakh: record "
          f"{sz['w1_record']:,.0f}, in-sample {sz['w1_in']:,.0f}, forward {sz['w1_fw']:,.0f}; risk-managed Rs {sz['risk_rs']:,.0f}")
    for lab, b in sz["sizes"].items():
        print(f"  {lab:12s} Rs {b['size_rs']:,.0f}: {b['per_month_rs']:+,.0f} a month, worst run fwd {b['worst_run_rs']:,.0f}, "
              f"record {b['record_worst_run_rs']:,.0f}, worst day {b['worst_day_rs']:+,.0f}, most open {b['most_open_same_day']} "
              f"= Rs {b['most_open_value_rs']:,.0f}")
    for r in res["slices"]:
        print(f"  slice {r}")
    for r in res["months"]:
        print(f"  month {r}")


# ----------------------------------------------------------------------------- the report
def signed(x, unit="Rs") -> str:
    """'Rs +76' / 'Rs -87' style for prose."""
    return f"{unit} {x}" if unit else x


def money(x) -> str:
    return f"{x:+,.0f}"


def be_cell(pct) -> str:
    return f"{pct:.3f}" if pct > 0 else "none: loses with no spread"


def period_label(row) -> str:
    a, b = row["first"], row["last"]
    if row["stretch"] == "in":
        return f"{a.year}" if not (a.year == 2026) else f"{a.year}, to {dmy(b)}"
    full_start = a.day <= 3
    full_end = (b + pd.offsets.BDay(1)).month != b.month
    return a.strftime("%b %Y") if full_start and full_end else f"{a.day}-{b.day} {a.strftime('%b %Y')}"


def write_report(res):
    m22 = s23.load_mod("s22_doc_row63", "22_freeze_rules.py")
    doc = m22.Doc()
    G, gate, sz, groups = res["G"], res["gate"], res["size"], res["groups"]
    gb, gbot, gall = G[("fwd", "basket")], G[("fwd", "bottom")], G[("fwd", "all160")]
    ib, ibot, iall = G[("in", "basket")], G[("in", "bottom")], G[("in", "all160")]
    risk, allin = sz["sizes"]["risk-managed"], sz["sizes"]["all-in"]
    nb, na = len(groups["basket"]), len(res["allowed"])
    fwd, ins = res["fwd"], res["ins"]
    end = fwd["data_end"]
    yes = "YES" if gate["passes"] else "NO"
    pm = risk["per_month_rs"]
    earn = "made" if pm >= 0 else "lost"
    t1 = gb["t_day"]
    wob = f"{abs(t1):.2f} luck-wobbles {'above' if t1 >= 0 else 'below'} zero"

    # ---- first line, the rupee line, plain English
    doc.para(f"Does a basket of the strongest opening-gap faders make money after cost on months no test had read? {yes}.")
    line2 = (f"At the risk-managed Rs {risk['size_rs']:,.0f} a trade it {earn} about Rs {abs(pm):,.0f} a month on the test capital; forward "
             f"worst losing run Rs {risk['worst_run_rs']:,.0f} ({risk['worst_run_rs'] / CAPITAL * 100:.0f}% of capital).")
    assert len(line2) <= m22.WRAP, "the rupee line must stay one line"
    doc.para(line2)
    doc.para(f"What happened. The frozen fade, trading against the opening gap, was run on the strongest faders of 2010-2021: the "
             f"top third of the 165 screened stocks, frozen five left out, {nb} stocks, {na} of them still on NSE's F&O list on 18 "
             f"May 2026. From then to {dmy(end)} {end.year}, months no test had read, they {'made' if gb['mean_pct'] > 0 else 'lost'} "
             f"Rs {abs(gb['mean_pct']) * 1000:,.0f} per Rs 1 lakh a trade after cost over {gb['n']:,} trades, {wob} (the t-stat: "
             f"the result over what chance alone moves it) on daily totals. The gate {'passes' if gate['passes'] else 'fails'}.")
    ctl = "lost too" if max(gbot["mean_pct"], gall["mean_pct"]) < 0 else "came out"
    doc.para(f"The controls {ctl}: Rs {r1(gbot['mean_pct'])} a trade for the bottom third and Rs {r1(gall['mean_pct'])} for all 160 "
             f"non-frozen stocks, so the top third {'beat' if gate['secondary'] else 'did not beat'} the bottom third. On 2022-2026, "
             f"read by row 23's placebo (the same rule on stocks nobody picked) and so in-sample, flattering, here, the basket made "
             f"Rs {r1(ib['mean_pct'])} a trade and the bottom third Rs {r1(ibot['mean_pct'])}; that order did not carry forward.")
    doc.para("The catch. Every entry is a paper fill at NSE's opening auction price, and every trade that missed its target exits "
             "at the official close, which a discount broker intraday position can no longer reach (web, unverified: it is squared off "
             "at 3:00 PM). These are reasons a live copy could differ, not reasons to expect better: on paper the basket loses "
             "even with no bid-ask spread at all."
             if gb["break_even_pct"] <= 0 else
             "The catch. Every entry is a paper fill at NSE's opening auction price, and every trade that missed its target exits "
             "at the official close, which a discount broker intraday position can no longer reach (web, unverified: it is squared off "
             "at 3:00 PM). Whether real orders get these prices is row 24's live log, not this file.")

    doc.h("Step 63 - the open-fade basket: the frozen gap fade on the strongest faders, graded on the forward months", 1)
    doc.para("Terms are explained in plain words in GLOSSARY.md (project root); the new ones are defined below at first use.")

    doc.h("Words used in this file")
    for term, gloss in (
            ("fade", "trade against the opening gap: sell after a gap up, buy after a gap down, aiming for yesterday's close."),
            ("official open, auction price, indicative price", "from 9:00 to about 9:08 NSE collects every order for a stock and "
                                                               "matches them at one price, the official open; while orders come "
                                                               "in it shows the price it would match at now, the indicative price."),
            ("TRAIN, in-sample", "data already looked at when a choice was made, so its figures flatter. The basket was chosen on "
                                 "2010-2021 (TRAIN), and 2022-2026 was read by row 23's placebo, so it is in-sample here too."),
            ("forward months", "the trading days after 2026-05-15, which no test had read for these stocks; only they decide."),
            ("placebo", "the same rule run on stocks nobody picked. Row 23 ran it on all 165 screened stocks."),
            ("top third, bottom third", "the 165 screened stocks ranked by their 2010-2021 fade profit per trade and cut into three "
                                        "groups of 55. The basket is the top third without the frozen five."),
            ("survivorship", "testing only names still around today flatters a test. Here a stock stops trading on the first day "
                             "NSE's per-date F&O list no longer carries it, as in row 23."),
            ("median", "the middle value when the figures are sorted."),
            ("luck-wobble (t-stat)", "how many times bigger the result is than the amount chance alone moves it; above 2 is hard "
                                     "to get by luck, and a minus sign means a loss."),
            ("daily book returns", "each day's trades added up first, then the luck-wobble is taken over days. Trades on one day "
                                   "move together, so treating them as separate bets (trade by trade) flatters any result."),
            ("break-even spread", "the widest bid-ask spread (the gap between the best price to buy and to sell), paid half on the "
                                  "way in and half on the way out, at which the average trade still makes money after cost."),
            ("worst losing run (drawdown)", "the deepest fall of the running rupee total from a high point to a later low."),
            ("risk-managed and all-in", "the largest equal rupees a trade whose worst losing run on record stays at or under 20% "
                                        "of the test capital; and the largest whose day's total stays within 5 times capital, Rs 50 "
                                        "lakh, the intraday margin."),
            ("rank correlation", "how alike two orderings of the same stocks are, from -1 (opposite) to +1 (the same order).")):
        doc.para(f"**{term}**: {gloss}")

    doc.h("The registered row, printed as written")
    doc.para(f"Row 63 of research/roadmap.md, registered 2026-10-02 before any forward day of these stocks was read. The copy held "
             f"in 63_open_fade_basket.py was checked against the roadmap on this run: it {ins['reg']}.")
    doc.code(m22.wrap_row(ROW63))
    doc.para("How it was read. The cost is costs.equity_round_trip(value, delivery=False) at the discount broker, 0.0352% of the value a "
             "round trip, plus the registered 0.05% spread, so 0.0852% in all; every figure below is after it. The trades are "
             "row 23's own code, unchanged; nothing in the rule was changed after the data was seen.")

    # ---- tie-out
    doc.h("First, the tie-out with rows 23 and 25")
    doc.para(f"Before any forward day of the basket was read, the script checked the frozen hash as 23_stock_holdout.py does "
             f"({ins['hash'][:16]}...), reproduced the frozen TRAIN numbers of all 165 stocks to the last digit, and rebuilt "
             f"row 23's placebo with row 23's code at row 23's cost (no spread). One row is one figure printed in "
             f"results/23_stock_holdout.md. The columns:")
    s23.columns(doc, [("figure", "the figure as row 23's report gives it; rupees are per Rs 1 lakh a trade, after row 23's cost."),
                      ("row 23's report", "the printed figure."), ("this run", "the same figure recomputed here."),
                      ("same?", "yes if the two agree to the printed digit.")])
    s23.table(doc, pd.DataFrame(res["tie23"]["rows"]))
    t25 = res["tie25"]
    doc.para(f"What this table says: all {len(res['tie23']['rows'])} figures come back exactly, so the engine below is row 23's. "
             f"This table alone is at row 23's cost, to match its printed figures; every other figure in this file includes the "
             f"0.05% spread.")
    doc.para(f"Worth noticing: the forward engine was checked the same way on the frozen five. It gives back all {t25['trades']} "
             f"trades of row 25's ledger ({t25['first']} to {t25['last']}) on the same days and sides, within whole-share "
             f"rounding. The five are then left out of every group below.")

    # ---- the basket and who could trade
    doc.h("The basket, and who was allowed to trade")
    liq, left = res["liq"], res["left"]
    ranked = lambda names: sorted(names, key=lambda s: res["rank"][s])
    def years(names):
        ys = sorted({left[s].year for s in names})
        return f"{ys[0]}" if len(ys) == 1 else f"{ys[0]}-{ys[-1]}"
    early = ranked([s for s, d in left.items() if d.year <= 2023])
    mid = ranked([s for s, d in left.items() if 2024 <= d.year <= 2025])
    late = ranked([s for s, d in left.items() if d.year >= 2026])
    bands = [("allowed to trade from 18 May 2026", ranked(res["allowed"]))]
    bands += [(f"left the F&O list in {years(b)}" + (", before 18 May" if b is late else ""), b) for b in (early, mid, late) if b]
    assert sum(len(b) for _, b in bands) == nb
    feb25 = sum(1 for d in left.values() if d == pd.Timestamp("2025-02-28"))
    doc.para(f"The ranking put four of the frozen five in the top third (TRENT 7th, OBEROIRLTY 25th, MARICO 43rd, DABUR 53rd), so "
             f"the basket is the other {nb}; nothing was moved up to replace them, and GODREJCP, 57th, sits in the middle third. "
             f"One row is a group of the {nb} by what NSE's per-date F&O list allowed. The columns:")
    s23.columns(doc, [("group", "what the list did."), ("stocks", "how many."),
                      ("from the least traded third", "how many are among the 55 stocks whose futures traded least on 2021-12-31."),
                      ("which", "the stocks, best 2010-2021 fader first.")])
    s23.table(doc, pd.DataFrame([{"group": lab, "stocks": len(b), "from the least traded third":
                                  str(int(sum(liq[s] == "least traded third" for s in b))), "which": ", ".join(b) if b else "-"}
                                 for lab, b in bands if b]))
    doc.para(f"What this table says: only {na} of the {nb} could trade in the forward months; the {nb - na} that had left F&O, "
             f"{feb25} of them on 28 Feb 2025, were mostly the thin stocks that faded best in 2010-2021.")
    doc.para("Worth noticing: the rule trades cash intraday, which needs no F&O status, but row 63 registered the F&O list as its "
             "survivorship rule, so it is followed; the forward results of the dropped stocks were not looked at.")
    cv = fwd["cover"]
    back = [s for s in groups["all160"] if ins["stops"][s] <= pd.Timestamp(HOLD_END) and fwd["stops"][s] > FIRST_FWD_DAY]
    where = ("bottom third" if all(s in groups["bottom"] for s in back) else
             "none in the basket" if not any(s in groups["basket"] for s in back) else "some in the basket")
    doc.para(f"The list has rows for {cv['days_with_rows']} of the {cv['holdout_days']} forward trading days and runs to "
             f"{cv['file_last']}, past the last price on disk ({end.date()}), so no status had to be carried forward. Each stretch "
             f"is read on its own, as rows 23 and 25 do: {' and '.join(back) if back else 'no stock'} ({where}) left the list "
             f"in 2022-2026, came back, and trade{'s' if len(back) == 1 else ''} in the forward months.")

    # ---- the grade
    doc.h("The grade: the basket against its controls")
    doc.para(f"One row is a group of stocks running the frozen rule over one stretch, after the cash intraday cost and the 0.05% "
             f"spread, per Rs 1 lakh a trade. The columns:")
    s23.columns(doc, [("which stocks", "the group; the basket is the top third without the frozen five."),
                      ("stretch", "the forward months, which decide, or 2022-2026, in-sample here."),
                      ("stocks that traded", "allowed by the F&O list and traded at least once."),
                      ("stocks that made money after cost", "of those, how many had a positive average trade."),
                      ("trades", "how many trades."),
                      ("profit per trade after cost, Rs", "the average trade, in rupees per Rs 1 lakh of position."),
                      ("luck-wobble, daily book (the gate)", f"each day's trades added up, then the wobble over the stretch's "
                                                             f"trading days ({gb['days']} forward, {ib['days']:,} in 2022-2026)."),
                      ("luck-wobble, trade by trade (flattering)", "the same, counting every trade as a separate bet."),
                      ("break-even spread, % of the price", "the widest bid-ask spread the average trade could pay and still break "
                                                            "even after costs.py's charge.")])
    rows = []
    for w, lab in (("fwd", "forward months (decides)"), ("in", "2022-2026 (IN-SAMPLE)")):
        for k, name in (("basket", f"the basket (top third, {nb} stocks)"), ("bottom", f"the bottom third ({len(groups['bottom'])})"),
                        ("all160", "all 160 non-frozen stocks")):
            g = G[(w, k)]
            rows.append({"which stocks": name, "stretch": lab, "stocks that traded": g["names_traded"],
                         "stocks that made money after cost": of(g["names_positive"], g["names_traded"]),
                         "trades": f"{g['n']:,}", "profit per trade after cost, Rs": r1(g["mean_pct"]),
                         "luck-wobble, daily book (the gate)": f"{g['t_day']:.2f}",
                         "luck-wobble, trade by trade (flattering)": f"{g['t_trade']:.2f}",
                         "break-even spread, % of the price": be_cell(g["break_even_pct"])})
    s23.table(doc, pd.DataFrame(rows))
    fw_means = {k: G[("fwd", k)]["mean_pct"] for k in ("basket", "bottom", "all160")}
    worst = min(fw_means, key=fw_means.get)
    doc.para(f"What this table says: in the forward months {'every group lost money after cost' if max(fw_means.values()) < 0 else 'the groups split'}"
             f" and the basket {'lost the most' if worst == 'basket' else 'was not the worst'}; in 2022-2026 the order was the other "
             f"way round, basket first and bottom third last.")
    doc.para(f"Worth noticing: trade by trade, every figure looks surer than it is, in both directions: {gb['t_trade']:.2f} against "
             f"{gb['t_day']:.2f} for the forward basket, {ib['t_trade']:.2f} against {ib['t_day']:.2f} for 2022-2026. That is why the "
             f"gate reads the daily book.")
    doc.para(f"Gate 1 asked whether the basket made money after cost in the forward months by more than luck would explain, with "
             f"the luck-wobble taken on daily book returns and at least {MIN_TRADES} trades. It {'made' if gb['mean_pct'] > 0 else 'lost'}"
             f" Rs {abs(gb['mean_pct']) * 1000:,.0f} per Rs 1 lakh a trade across {gb['n']:,} trades, {wob}, so it "
             f"{'passes' if gate['passes'] else 'fails'}.")
    gp = res["gaps"]["fwd"]
    doc.para(f"Gate 2, the secondary, asked whether the top third beat the bottom third. The basket's Rs {r1(gb['mean_pct'])} a trade "
             f"{'beats' if gate['secondary'] else 'is worse than'} the bottom third's Rs {r1(gbot['mean_pct'])}, so it "
             f"{'passes' if gate['secondary'] else 'fails'}. Day by day the gap is Rs {r1(gp['mean_pct'])} a trade, "
             f"{abs(gp['t']):.2f} luck-wobbles from zero: it could be luck, but it points the wrong way.")
    rh, f5 = res["rho"], res["five_fwd"]
    doc.para(f"Did the 2010-2021 ranking still sort the stocks? Across the {rh['fwd']['stocks']} stocks that traded in the forward "
             f"months, the rank correlation between a stock's TRAIN fade profit and its forward one was {rh['fwd']['rho']:+.2f}, "
             f"against {rh['in']['rho']:+.2f} on 2022-2026 for the same 160: in the forward months it sorted nothing.")
    doc.para(f"The frozen five, left out of every group here, made Rs {r1(f5['mean_pct'])} a trade at the same cost over the same "
             f"months (row 25's {f5['n']} trades, {f5['t_day']:.2f} luck-wobbles on daily returns): better than the basket, but "
             f"not beyond luck.")

    # ---- timeline
    doc.h("Year by year, then month by month")
    doc.para("One row is a calendar year of 2022-2026 (in-sample) or a calendar month of the forward months, after cost, per Rs 1 "
             "lakh a trade. The columns:")
    s23.columns(doc, [("period", f"the year or month; 2026's in-sample part ends 15 May, and the forward months run from 18 May to "
                                 f"{dmy(end)}, the last day on disk."),
                      ("stretch", "in-sample or forward."), ("trading days", "days NSE traded in the period."),
                      ("basket: trades", "how many trades the basket made."),
                      ("basket: profit per trade after cost, Rs", "the basket's average trade."),
                      ("basket: luck-wobble, daily book", "that period alone."),
                      ("bottom third: profit per trade after cost, Rs", "the bottom third's average trade."),
                      ("all 160: profit per trade after cost, Rs", "every non-frozen stock's trades pooled.")])
    rows = []
    for row in res["timeline"]:
        rows.append({"period": period_label(row), "stretch": "in-sample" if row["stretch"] == "in" else "forward",
                     "trading days": row["days"], "basket: trades": f"{row['basket']['n']:,}",
                     "basket: profit per trade after cost, Rs": r1(row["basket"]["mean_pct"]),
                     "basket: luck-wobble, daily book": f"{row['basket']['t_day']:.2f}",
                     "bottom third: profit per trade after cost, Rs": r1(row["bottom"]["mean_pct"]),
                     "all 160: profit per trade after cost, Rs": r1(row["all160"]["mean_pct"])})
    s23.table(doc, pd.DataFrame(rows))
    tl = res["timeline"]
    full_years = [r for r in tl if r["stretch"] == "in" and r["first"].year < 2026]
    y26 = next(r for r in tl if r["stretch"] == "in" and r["first"].year == 2026)
    fpos = [period_label(r) for r in tl if r["stretch"] == "fwd" and r["basket"]["mean_pct"] > 0]
    fworst = min((r for r in tl if r["stretch"] == "fwd"), key=lambda r: r["basket"]["mean_pct"])
    joined = (" and ".join(fpos) if len(fpos) <= 2 else ", ".join(fpos[:-1]) + " and " + fpos[-1]) if fpos else "no month"
    doc.para(f"What this table says: the basket made money in {sum(r['basket']['mean_pct'] > 0 for r in full_years)} of "
             f"{len(full_years)} full years from 2022 to 2025, then {'lost' if y26['basket']['mean_pct'] < 0 else 'made'} money in "
             f"2026's first four and a half months, before the forward months began; in the forward months only {joined} "
             f"{'was' if len(fpos) == 1 else 'were'} positive, and {period_label(fworst)} was the worst.")
    doc.para(f"Worth noticing: the bottom third and all 160 lost in 2026's in-sample months too (Rs {r1(y26['bottom']['mean_pct'])} "
             f"and Rs {r1(y26['all160']['mean_pct'])} a trade), so the turn is market-wide, not the basket's alone.")

    # ---- sizing
    doc.h("What the test capital can carry")
    doc.para(f"One row is a position size on the test capital for the basket over the forward months. All-in spreads Rs 50 lakh, 5 times "
             f"capital, the intraday margin, over the {na} basket stocks allowed on 18 May 2026; a stock trades at most once a "
             f"day, so the cap is never passed. Risk-managed is the largest equal amount whose worst losing run on the whole "
             f"record, 2022 to {end.strftime('%b %Y')}, stays at or under Rs 2 lakh, 20% of capital. The columns:")
    s23.columns(doc, [("size", "risk-managed or all-in."), ("rupees a trade", "the same for every trade."),
                      ("most trades open on one day", "the busiest forward day, and the rupees open that day."),
                      ("profit per month, Rs", f"the forward total after cost over {res['months_fw']:.1f} months ({gb['days']} "
                                               f"trading days, 18 May to {dmy(end)})."),
                      ("worst losing run in the forward months, Rs", "the book's deepest fall there, day by day."),
                      ("worst losing run on the whole record, Rs", f"the same over 2022 to {end.strftime('%b %Y')} at this size."),
                      ("worst single day, Rs", "the book's worst forward day.")])
    rows = []
    for lab, b in (("risk-managed", risk), ("all-in", allin)):
        rows.append({"size": lab, "rupees a trade": f"{b['size_rs']:,.0f}",
                     "most trades open on one day": f"{b['most_open_same_day']} (Rs {b['most_open_value_rs']:,.0f})",
                     "profit per month, Rs": money(b["per_month_rs"]),
                     "worst losing run in the forward months, Rs": f"-{b['worst_run_rs']:,.0f}",
                     "worst losing run on the whole record, Rs": f"-{b['record_worst_run_rs']:,.0f}",
                     "worst single day, Rs": money(b["worst_day_rs"])})
    s23.table(doc, pd.DataFrame(rows))
    doc.para(f"What this table says: at Rs {risk['size_rs']:,.0f} a trade the basket {earn} about Rs {abs(pm):,.0f} a month over "
             f"the forward months, and its worst run there cost Rs {risk['worst_run_rs']:,.0f}, "
             f"{risk['worst_run_rs'] / CAPITAL * 100:.0f}% of capital; all-in at Rs {allin['size_rs']:,.0f} scales both by "
             f"{allin['size_rs'] / risk['size_rs']:.1f}.")
    a, b = res["record_run"]
    doc.para(f"Worth noticing: the worst run on record began on {dmy(a)} {a.year}, inside the in-sample stretch, and was still "
             f"running on {dmy(b)} {b.year}; it is what holds the risk-managed size to Rs {risk['size_rs']:,.0f} a trade.")
    big = {s: p for s, p in res["prices"].items() if p > risk["size_rs"] / 3}
    over = ib["most_trades_one_day"] * allin["size_rs"] > EXPOSURE_CAP
    whole = []
    for s, p in big.items():
        k = int(risk["size_rs"] // p)
        whole.append(f"{s} ({k} share{'' if k == 1 else 's'} at Rs {p:,.0f} on 18 May)")
    doc.para("2022-2026 is not sized: "
             + (f"the forward all-in amount would pass the Rs 50 lakh cap on its busy days, when up to {ib['most_trades_one_day']} "
                f"basket stocks traded at once, and a second pair of sizes would be a ladder. " if over else
                "a second pair of sizes would be a ladder, so it stays per Rs 1 lakh a trade. ")
             + (f"At the risk-managed size {' and '.join(whole)} buy few whole shares; the figures assume the exact rupee amount."
                if whole else ""))

    # ---- the paper fill and the 3:00 PM square-off
    doc.h("What the paper fill and the 3:00 PM square-off mean")
    doc.para("Every entry here is a paper fill at the official open, the auction price. Whether a retail order placed on the 9:07 "
             "indicative price fills near it is row 24's live log, which needs the owner at the screen; daily prices cannot "
             "answer it.")
    doc.para("One row is a slice of the basket's forward trades, by how the trade ended or by the dates NSE changed its open and "
             "close (web-sourced dates). The columns:")
    s23.columns(doc, [("slice", "which trades."), ("trading days", "days in the slice."), ("trades", "how many."),
                      ("share of the forward trades", "in %."),
                      ("profit per trade after cost, Rs", "per Rs 1 lakh of position."),
                      ("luck-wobble, daily book", "each day's trades in the slice added up, over the slice's days.")])
    s23.table(doc, pd.DataFrame([{"slice": r["slice"], "trading days": r["days"], "trades": f"{r['trades']:,}",
                                  "share of the forward trades": f"{r['share'] * 100:.0f}%",
                                  "profit per trade after cost, Rs": r1(r["mean_pct"]),
                                  "luck-wobble, daily book": f"{r['t_day']:.2f}"} for r in res["slices"]]))
    sl = res["slices"]
    held = sl[1]
    neg_dates = sum(1 for r in sl[2:] if r["mean_pct"] < 0)
    doc.para(f"What this table says: trades that reached yesterday's close won Rs {r1(sl[0]['mean_pct'])} each and the "
             f"{held['share'] * 100:.0f}% held to the official close made Rs {r1(held['mean_pct'])} each; the basket lost in "
             f"{neg_dates} of the 3 date slices, so the loss does not start with the new open or close.")
    doc.para("Worth noticing: the two exit rows sort trades by how they ended, and a trade that reached its target wins by "
             "construction, so their large luck-wobbles only say the split is sharp, not that anything could be known in advance.")
    doc.para("Found on the web by row 23, unverified: since 7 Sep 2026 pre-open order entry closes at a random moment between 9:08 "
             "and 9:10, and the discount broker squares off cash intraday positions at 3:00 PM, so the frozen exit at the official close "
             "cannot be held in an intraday position.")
    doc.para(f"What that means here: {held['share'] * 100:.0f}% of the forward trades were held to the close. A live copy would have "
             f"closed them about half an hour earlier, at a price daily data does not show, and a target first touched after 3:00 "
             f"PM would be missed. The rule is not changed, so this is a paper result.")
    if gb["mean_pct"] < 0:
        need = -gb["mean_pct"] / held["share"]
        doc.para(f"For the basket's average trade to reach zero, each trade held to the close would have had to do about "
                 f"{need:.2f}% of its value better at 3:00 PM than at the official close; nothing on disk says it would, and a "
                 f"target missed after 3:00 PM would only add held trades.")

    # ---- take-aways
    doc.h("The three things to take away")
    doc.para(f"1. {yes}: on the forward months, 18 May to {dmy(end)} {end.year}, the basket of the strongest 2010-2021 faders still "
             f"on the F&O list ({na} of {nb}) {'made' if gb['mean_pct'] > 0 else 'lost'} Rs {abs(gb['mean_pct']) * 1000:,.0f} per Rs "
             f"1 lakh a trade after cost over {gb['n']:,} trades, {wob} on daily returns"
             + (", and lost even before the 0.05% spread" if gb["break_even_pct"] <= 0 else "")
             + f"; at the risk-managed Rs {risk['size_rs']:,.0f} a trade that is about Rs {pm:+,.0f} a month on the test capital.")
    doc.para(f"2. The many bets did not hold together: the ranking that sorted 2022-2026 (basket Rs {r1(ib['mean_pct'])}, bottom "
             f"third Rs {r1(ibot['mean_pct'])}, in-sample) sorted nothing in the forward months (basket Rs {r1(gb['mean_pct'])}, "
             f"bottom third Rs {r1(gbot['mean_pct'])}, all 160 Rs {r1(gall['mean_pct'])}), and the fade was already losing "
             f"across the board in early 2026.")
    doc.para(f"3. So, on paper, the opening-auction fade is not a tradeable many-bets strategy on these months. The open threads "
             f"are the frozen five's ledger (row 25: Rs {r1(f5['mean_pct'])} a trade at this cost, not beyond luck) and the "
             f"owner's spread log (row 24); a new basket would need a new registration and months nobody has read.")

    REPORT.write_text("\n".join(doc.lines).rstrip() + "\n")
    probs = check_markdown(REPORT)
    print(f"[saved] {REPORT.relative_to(ROOT)}; markdown check: {'ok' if not probs else '; '.join(probs)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    args = ap.parse_args()
    res = compute()
    if args.save:
        write_report(res)


if __name__ == "__main__":
    main()
