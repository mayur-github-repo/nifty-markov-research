"""
Step 46 - chart-structure matching: find the past days whose morning looked like today's, trade what they did next.

THE OWNER'S IDEA, IN HIS WORDS (2026-09-30)
    "The most important part of my Python files is that I try to find matching structure, based on the gap, the
    open, the high, the low, the timing of the high and low, the order of the high and low, and how far they are
    from the open price or the last close. I will see how many cases in history matched today's structure of the
    chart, and according to that I take the trade. Combine it with our Markov chain transition probabilities."

ROADMAP ROW 46, VERBATIM (research/roadmap.md line 70; printed in the report as written, not changed here)

| 46 | CHART-STRUCTURE MATCHING, the user's core Colab idea (registered 2026-09-30 before any data was read) | at 10:15 describe the day so far with ONLY information known by 10:15: gap % against yesterday's close; first-hour high and low as % above and below the open; price at 10:15 as % from the open; the MINUTE of the first-hour high and of the first-hour low; whether the high came before the low; and yesterday's Markov label GAP/SESSION. Standardise each feature on TRAIN only. For each day, find the k most similar EARLIER days by distance on those features; the forecast is the average 10:16-to-15:15 move of those neighbours; trade NIFTY futures in the forecast direction only when the forecast is larger than that day's exact round-trip cost; exit at 15:15. k = 10, 25, 50, 100; the k that is best on TRAIN is the only one graded on TEST. Variant: match within the same Markov label first, then by distance. Variant: decide at 11:15 on the first two hours instead. CONTROL: the same rule with k RANDOM earlier days instead of the k nearest; if nearest does not beat random, the matching adds nothing | `NIFTY 50_minute.csv` | TRAIN 2015-2019, TEST 2020-2026-05; neighbours are always strictly earlier than the day being forecast | The discount broker futures cost from costs.py, exact per trade on that day's contract value | TEST profit per trade after cost above zero with t above 2, AND nearest neighbours beat random neighbours by more than 2 luck-wobbles | not run | PROPOSED |

THE TEST, every convention fixed here before the first run
    data       1-minute NIFTY spot, data/NIFTY 50_minute.csv, 09:15-15:30. A day is usable when it has >= 300 bars and
               both its 09:15 and 15:15 bar (file 18 / 39's cleaning); a missing minute inside a usable day takes the
               last close before it. Slot 0 = the 09:15 bar, slot 60 = the 10:15 bar, slot 61 = 10:16, slot 360 =
               15:15. The file has no 15:30 bar; its last bar of a normal day is 15:29 (slot 374).
    window     MAIN: slots 0..60, the bars labelled 09:15 through 10:15 (file 39's first hour). The 10:15 bar closes
               at 10:16:00, so everything is known before the entry bar. Minute of the high / low runs 0..60.
               VARIANT B (11:15): slots 0..120, the bars 09:15 through 11:15, minutes 0..120.
    features   computed from the window only, never from later bars (the notebook's cell-23 bug wrote the whole day's
               high onto every minute; here the window is sliced before anything is measured):
                 gap %          today's 09:15 open against yesterday's 15:29 close (slot 374, last close at or before)
                 high %         window high above the open, in %
                 low %          open above the window low, in % (a positive number)
                 last %         the window's last close (the 10:15 bar, or 11:15 in B) against the open, in %
                 minute of high the first slot at which the window high was made
                 minute of low  the first slot at which the window low was made
                 high first     1 if minute of high < minute of low, else 0
                 label          yesterday's Markov label X(t-1) = G(t-1)/S(t-1), 9 values, from 10_all_cases.py's
                                band(): gap FLAT inside +/-0.15%, session FLAT inside +/-0.25%, on
                                mclib.add_legs(mclib.load_tradeable_daily()). Yesterday must be a usable day.
               The 7 numeric features are standardised with the TRAIN mean and standard deviation (and nothing else).
               The label is 9 one-hot 0/1 columns, unstandardised, so a label mismatch adds 2 to the squared
               distance (sqrt 2 to the distance). Distance = ordinary Euclidean on those 16 columns.
    neighbours For day i, candidates are usable days strictly before i (TRAIN and TEST alike, never a later day).
               Grading starts at the first day with at least max(k) = 100 earlier candidates, so every k is graded
               on the same days. Ties in distance go to the earlier day (stable sort).
    target     each day's own move from the 10:16 close (slot 61) to the 15:15 close (slot 360), % of index.
               Variant B: from the 11:16 close (slot 121) to the 15:15 close.
    forecast   mean target of the k neighbours. agreement = share of the k neighbours whose own move had the same
               sign as the forecast.
    trade      only when |forecast| > that day's exact round-trip cost as % of contract value, which is
               costs.futures_round_trip(entry x 75) / (entry x 75) x 100 at the discount broker (about 0.0568%; with zero
               brokerage it is the same percentage every day, only the rupee cost moves with the index). Long if the
               forecast is up, short if down, NIFTY futures proxied by spot, one lot of 75 held constant across
               history. Rupees = direction x (exit - entry) x 75 - costs.futures_round_trip(entry x 75).
    k          10, 25, 50, 100 (--k). The k with the largest TRAIN total rupees is the only one graded on TEST.
               Each version (main, A, B) picks its own k on TRAIN by that same rule.
    VARIANT A  same features, but a label mismatch adds 1000 to the distance, so all earlier days with yesterday's
               label come first by distance, and other labels fill in only when the label runs out of earlier days.
    CONTROL    the identical rule with k RANDOM earlier candidates instead of the k nearest (for A: random within the
               same label first, filled from others the same way), numpy default_rng(--seed = 7), --reps = 200
               repetitions, at each version's chosen k. The luck-wobble of the control is the standard deviation of
               the 200 random TEST profits per trade; the real result is scored as (real - random average) / that
               wobble, and by its rank among the 200.
    split      TRAIN = 2015 to 2019, TEST = 2020-01-01 to the end of the file (2026-05).
    agreement  TEST trades of the graded version are bucketed by agreement: under 60%, 60% to under 70%, 70% and
               over. "Strong agreement" = 70% and over, compared with the rest by a two-sample t (Welch).
    PASS (roadmap row 46)  on TEST, mean profit per trade after cost > 0 with t > 2, AND the nearest-neighbour TEST
               profit per trade beats the random control by more than 2 luck-wobbles. Graded on the MAIN version;
               variants A and B are reported alongside with the same two numbers.
    sizing     size_on_capital: margin 13% of the average TEST contract value; the worst run is taken over the
               whole graded record (TRAIN and TEST) at the chosen k; per month = TEST total / TEST calendar months.

Run:
  .venv/bin/python 46_chart_match.py
  .venv/bin/python 46_chart_match.py --save
  flags: --save, --start YYYY-MM-DD, --k 10,25,50,100, --reps 200, --seed 7
"""
import argparse
import textwrap

import numpy as np
import pandas as pd
from scipy import stats

import costs
from mclib import DATA, Report, add_legs, load_tradeable_daily, of, rs, size_on_capital, worst_run_rs

SLOTS = 375
FIRST_MIN = 9 * 60 + 15
MIN_BARS = 300
LOT = 75
CAPITAL = 1_000_000
MARGIN = 0.13
TIME_STOP = 360                 # the 15:15 bar
LAST_SLOT = 374                 # the 15:29 bar
GAP_FLAT, SESSION_FLAT = 0.15, 0.25
TRAIN_END, TEST_START = "2019-12-31", "2020-01-01"
LABEL_PENALTY = 1000.0
WRAP = 140
VERSIONS = {"main": dict(hour_end=60, same_label=False, name="10:15, all days matched"),
            "A": dict(hour_end=60, same_label=True, name="10:15, same Markov label first"),
            "B": dict(hour_end=120, same_label=False, name="11:15, first two hours")}
ROW_46 = __doc__.split("line 70; printed in the report as written, not changed here)\n\n")[1].split("\n")[0]
BUCKETS = [("under 60%", 0.0, 0.60), ("60% to under 70%", 0.60, 0.70), ("70% and over", 0.70, 1.01)]


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def band(x, flat):
    return pd.cut(x, [-np.inf, -flat, flat, np.inf], labels=["DN", "FLAT", "UP"]).astype("object")


def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


# ----------------------------------------------------------------------------- data
def load_days():
    mn = pd.read_csv(DATA / "NIFTY 50_minute.csv", parse_dates=["date"]).set_index("date").sort_index()
    mn = mn.between_time("09:15", "15:30")[["open", "high", "low", "close"]]
    mn.index = mn.index.floor("min")
    mn = mn.groupby(level=0).agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    day = mn.index.normalize()
    bars = pd.Series(1, index=day).groupby(level=0).size()
    slot = (mn.index.hour * 60 + mn.index.minute - FIRST_MIN).astype(int)
    arr = {c: pd.DataFrame({"day": day, "slot": slot, "v": mn[c].to_numpy()})
           .pivot(index="day", columns="slot", values="v").reindex(columns=range(SLOTS)) for c in mn.columns}
    all_days = arr["close"].index
    usable = (bars.reindex(all_days) >= MIN_BARS) & arr["close"][0].notna() & arr["close"][TIME_STOP].notna()
    C = arr["close"].ffill(axis=1)
    O = arr["open"].where(arr["open"].notna(), C)
    H = arr["high"].where(arr["high"].notna(), C)
    L = arr["low"].where(arr["low"].notna(), C)
    info = {"raw_days": len(all_days), "short_or_missing": int((~usable).sum())}
    return all_days, usable.to_numpy(), O.to_numpy(float), H.to_numpy(float), L.to_numpy(float), C.to_numpy(float), info


def build(start):
    all_days, usable, O, H, L, C, info = load_days()
    # yesterday's Markov label, the house definition (10_all_cases.py)
    d = add_legs(load_tradeable_daily())
    X = band(d["gap_pct"], GAP_FLAT) + "/" + band(d["sess_pct"], SESSION_FLAT)
    X = X.where(d["gap_pct"].notna() & d["sess_pct"].notna())
    label_y = X.shift(1).reindex(all_days)                  # the label of the previous row of the file = yesterday
    prev_usable = np.r_[False, usable[:-1]]
    prev_close = np.r_[np.nan, C[:-1, LAST_SLOT]]
    keep = usable & prev_usable & label_y.notna().to_numpy()
    info["no_yesterday"] = int((usable & ~keep).sum())
    days = all_days[keep]
    O, H, L, C, pc, lab = O[keep], H[keep], L[keep], C[keep], prev_close[keep], label_y.to_numpy()[keep]
    m = days >= pd.Timestamp(start) if start else np.ones(len(days), bool)
    days, O, H, L, C, pc, lab = days[m], O[m], H[m], L[m], C[m], pc[m], lab[m]
    feats = {}
    for v, cfg in VERSIONS.items():
        he = cfg["hour_end"]
        if v == "A":
            feats[v] = feats["main"]
            continue
        op = O[:, 0]
        win_h, win_l = H[:, :he + 1], L[:, :he + 1]           # ONLY the window's bars are sliced before measuring
        hi, lo = win_h.max(axis=1), win_l.min(axis=1)
        m_hi, m_lo = win_h.argmax(axis=1), win_l.argmin(axis=1)
        num = np.column_stack([(op / pc - 1) * 100, (hi / op - 1) * 100, (1 - lo / op) * 100,
                               (C[:, he] / op - 1) * 100, m_hi, m_lo, (m_hi < m_lo).astype(float)])
        entry, exit_ = C[:, he + 1], C[:, TIME_STOP]
        feats[v] = dict(num=num, entry=entry, exit=exit_, target=(exit_ / entry - 1) * 100)
    return days, lab, feats, info


# ----------------------------------------------------------------------------- the rule
def trade_rs(fc, entry, exit_):
    """Rupees per day for one lot after that day's exact cost; NaN where the forecast does not clear cost."""
    notional = entry * LOT
    cost_rs = np.array([costs.futures_round_trip(x) for x in notional])
    cost_pct = cost_rs / notional * 100
    go = np.abs(fc) > cost_pct
    pnl = np.sign(fc) * (exit_ - entry) * LOT - cost_rs
    return np.where(go, pnl, np.nan), cost_pct


def neighbour_order(Z, onehot, lab, same_label):
    """Row i = the candidate indices j < i ordered nearest first (only the first KMAX are kept)."""
    sq = (Z ** 2).sum(1)
    D2 = sq[:, None] + sq[None, :] - 2 * Z @ Z.T
    oh_sq = onehot.sum(1)
    D2 += oh_sq[:, None] + oh_sq[None, :] - 2 * onehot @ onehot.T
    D = np.sqrt(np.clip(D2, 0, None))
    if same_label:
        D += LABEL_PENALTY * (lab[:, None] != lab[None, :])
    n = len(D)
    D[np.triu_indices(n)] = np.inf                        # j >= i is the future (or today): never a neighbour
    return np.argsort(D, axis=1, kind="stable")


def run_version(v, days, lab, F, train, test, graded, ks, reps, seed, labels_all):
    cfg = VERSIONS[v]
    num = F["num"]
    mu, sd = num[train].mean(0), num[train].std(0, ddof=1)
    Z = (num - mu) / sd
    onehot = (lab[:, None] == np.array(labels_all)[None, :]).astype(float)
    order = neighbour_order(Z, onehot, lab, cfg["same_label"])
    tgt = F["target"]
    out = {"k": {}}
    gi = np.where(graded)[0]
    for k in ks:
        nb = order[gi, :k]
        nt = tgt[nb]
        fc = np.full(len(days), np.nan)
        fc[gi] = nt.mean(1)
        agree = np.full(len(days), np.nan)
        agree[gi] = (np.sign(nt) == np.sign(fc[gi])[:, None]).mean(1)
        pnl, cost_pct = trade_rs(fc, F["entry"], F["exit"])
        pnl[~graded] = np.nan
        out["k"][k] = dict(fc=fc, pnl=pnl, agree=agree, cost_pct=cost_pct)
    best_k = max(ks, key=lambda k: np.nansum(out["k"][k]["pnl"][train]))
    out["best_k"] = best_k
    # CONTROL: random earlier candidates, same k, same rule
    rng = np.random.default_rng(seed)
    n = len(days)
    ctrl = []
    earlier = np.tril(np.ones((n, n), bool), -1)[gi]
    same = (lab[gi][:, None] == lab[None, :]) if cfg["same_label"] else None
    for _ in range(reps):
        key = rng.random((len(gi), n))
        if same is not None:
            key = key + 2.0 * (~same)                     # same label first, others fill in
        key[~earlier] = np.inf
        pick = np.argpartition(key, best_k - 1, axis=1)[:, :best_k]
        fc = np.full(n, np.nan)
        fc[gi] = tgt[pick].mean(1)
        pnl, _ = trade_rs(fc, F["entry"], F["exit"])
        pnl[~graded] = np.nan
        ctrl.append((np.nanmean(pnl[test]), np.nansum(pnl[test]), np.isfinite(pnl[test]).sum(),
                     np.nanmean(pnl[train]), np.nansum(pnl[train]), np.isfinite(pnl[train]).sum()))
    out["ctrl"] = np.array(ctrl)
    return out


def summarise(pnl, mask):
    x = pnl[mask]
    x = x[np.isfinite(x)]
    return dict(n=len(x), mean=float(x.mean()) if len(x) else np.nan, t=tstat(x), total=float(x.sum()),
                wins=int((x > 0).sum()), worst=worst_run_rs(x))


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--start", default=None)
    ap.add_argument("--k", default="10,25,50,100")
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    ks = [int(x) for x in a.k.split(",")]
    kmax = max(ks)

    days, lab, feats, info = build(a.start)
    labels_all = sorted(pd.unique(lab))
    train = days <= pd.Timestamp(TRAIN_END)
    test = days >= pd.Timestamp(TEST_START)
    graded = np.arange(len(days)) >= kmax                 # at least max(k) earlier candidates
    train_g, test_g = train & graded, test & graded
    months_test = pd.Series(days[test]).dt.to_period("M").nunique()

    res = {v: run_version(v, days, lab, feats[v], train, test, graded, ks, a.reps, a.seed, labels_all) for v in VERSIONS}

    # ---------------------------------------------------------------- numbers
    M = res["main"]
    kb = M["best_k"]
    pnl = M["k"][kb]["pnl"]
    te, tr = summarise(pnl, test), summarise(pnl, train)
    def ctrl_score(r, real):
        c = r["ctrl"][:, 0]
        c = c[np.isfinite(c)]
        wob = c.std(ddof=1)
        return dict(avg=c.mean(), wob=wob, z=(real - c.mean()) / wob, rank=int((c < real).sum()), reps=len(c),
                    avg_trades=r["ctrl"][:, 2].mean(), avg_total=r["ctrl"][:, 1].mean())
    cs = ctrl_score(M, te["mean"])
    gate1 = te["mean"] > 0 and te["t"] > 2
    gate2 = cs["z"] > 2
    passed = gate1 and gate2

    entry = feats["main"]["entry"]
    margin_lot = MARGIN * np.nanmean(entry[test]) * LOT
    rec = pnl[graded]
    sz = size_on_capital(pnl[test][np.isfinite(pnl[test])], margin_lot, record_rs=rec[np.isfinite(rec)])
    per_month_1 = te["total"] / months_test
    per_month = per_month_1 * sz["risk_lots"]

    # ---------------------------------------------------------------- report
    rep = Report("46_chart_match", "Step 46 - matching today's chart structure to history, after cost", save=a.save)
    verb = "earns" if per_month >= 0 else "loses"
    rep.headline = (f"Does matching today's chart structure to history work, after cost? {'YES' if passed else 'NO'}. "
                    f"It {verb} about Rs {abs(per_month):,.0f} per month on the test capital at the risk-managed size "
                    f"({sz['risk_lots']} lot{'s' if sz['risk_lots'] != 1 else ''}"
                    f"), and the worst run on record cost "
                    f"Rs {sz['risk_dd']:,.0f} ({sz['risk_dd_pct']:.0f}% of capital).")
    print("\n" + rep.headline)
    rep.text("Terms are explained in plain words in GLOSSARY.md (project root).\n")

    ctrl_word = ("did better than" if gate2 else
                 "did no better than" if abs(cs["z"]) <= 2 else "did worse than")
    say(rep, f"What was tested. At 10:15 each day the morning so far was described by the gap from yesterday's close, how "
             f"far the first hour went above and below the open, where the price stood at 10:15, the minute of the first-hour "
             f"high and of the low, which came first, and yesterday's Markov label. The script found the earlier days whose "
             f"mornings looked most like today's and averaged what they did from 10:16 to 15:15.")
    say(rep, f"What happened. When that average beat the round-trip cost, one futures lot went that way at 10:16 and closed at "
             f"15:15. The number of similar days, {kb}, was picked on 2015-2019; on 2020-2026 it traded {te['n']:,} days and "
             f"made Rs {te['mean']:+,.0f} a trade after cost, t-stat {te['t']:.2f} (the average is {abs(te['t']):.1f} times its "
             f"luck-wobble, how far it would move if history re-ran with other luck; above 2 is hard to get by chance).")
    say(rep, f"The control is the heart of it. The same rule with {kb} RANDOM earlier days made Rs {cs['avg']:+,.0f} a trade "
             f"over {cs['reps']} re-draws. The real matching {ctrl_word} random history: {cs['z']:+.2f} control-wobbles, ahead "
             f"of {cs['rank']} of {cs['reps']} random runs."
             + (" The most similar days are not reliably better than any days at all, so the matching adds nothing we can "
                "count on." if not gate2 else " The matching is worth something beyond chance."))

    rep.h("The spec, printed as it was pre-registered")
    rep.text("```\n" + ROW_46 + "\n```\n")
    say(rep, f"Data: {info['raw_days']:,} days in the minute file; {info['short_or_missing']} dropped for under "
             f"{MIN_BARS} bars or a missing 09:15 or 15:15 bar, {info['no_yesterday']} more for having no usable "
             f"yesterday. {len(days):,} days remain, {days[0].date()} to {days[-1].date()}. Grading starts at "
             f"{days[graded][0].date()}, the first day with {kmax} earlier days to choose from: {int(train_g.sum()):,} "
             f"TRAIN days and {int(test_g.sum()):,} TEST days. Cost at the discount broker from costs.py: "
             f"{np.nanmean(M['k'][kb]['cost_pct']):.4f}% of contract value per round trip, charged on each day's own "
             f"entry.")

    # table 1: the choice of k on TRAIN
    rep.h("Choosing how many similar past days to use, on TRAIN only")
    say(rep, "One row is one choice of how many similar past days to average, on the 2015 to 2019 days only. Every "
             "rupee figure is one lot of 75 after that day's cost; the row with the largest total is the one graded.")
    rows = []
    for k in ks:
        s = summarise(M["k"][k]["pnl"], train)
        rows.append({"how many similar past days": k, "days traded": f"{s['n']:,}",
                     "days that made money": of(s["wins"], s["n"]), "profit per trade, Rs": rs(s["mean"]),
                     "t-stat": f"{s['t']:.2f}", "total, Rs": rs(s["total"]),
                     "chosen": "yes" if k == kb else ""})
    rep.table(pd.DataFrame(rows).set_index("how many similar past days"))
    say(rep, f"What this table says: {kb} similar past days made the most on TRAIN, Rs {rs(tr['total'])} in total, "
             f"so {kb} is the only choice carried to the test years.")

    # table 2: TRAIN vs TEST for the graded rule, and the control
    rep.h("The graded rule against the random-days control")
    say(rep, f"One row is one way of choosing the {kb} past days, in one half of the data. 'Random' is the average of "
             f"{cs['reps']} runs that averaged {kb} randomly chosen earlier days instead of the most similar ones.")
    ctr = M["ctrl"]
    rows = [
        {"past days used, half": "most similar, TRAIN", "days traded": f"{tr['n']:,}", "profit per trade, Rs": rs(tr["mean"]),
         "t-stat": f"{tr['t']:.2f}", "total, Rs": rs(tr["total"])},
        {"past days used, half": "random, TRAIN", "days traded": f"{ctr[:, 5].mean():,.0f}",
         "profit per trade, Rs": rs(np.nanmean(ctr[:, 3])), "t-stat": "", "total, Rs": rs(np.nanmean(ctr[:, 4]))},
        {"past days used, half": "most similar, TEST", "days traded": f"{te['n']:,}", "profit per trade, Rs": rs(te["mean"]),
         "t-stat": f"{te['t']:.2f}", "total, Rs": rs(te["total"])},
        {"past days used, half": "random, TEST", "days traded": f"{cs['avg_trades']:,.0f}",
         "profit per trade, Rs": rs(cs["avg"]), "t-stat": "", "total, Rs": rs(cs["avg_total"])},
    ]
    rep.table(pd.DataFrame(rows).set_index("past days used, half"))
    lo, hi = np.percentile(ctr[:, 0], [2.5, 97.5])
    say(rep, f"What this table says: on TEST the most similar days made Rs {rs(te['mean'])} a trade against Rs "
             f"{rs(cs['avg'])} for random days; 95 of 100 random runs landed between Rs {rs(lo)} and Rs {rs(hi)} a trade, "
             f"and the real result sits {cs['z']:+.2f} control-wobbles from their average, above {cs['rank']} of "
             f"{cs['reps']}. Random rows are averages over the runs, so they carry no t-stat.")

    # table 3: variants
    rep.h("The two variants, each picking its own number of days on TRAIN")
    say(rep, "One row is one version of the rule, graded on TEST at the number of similar days it picked on TRAIN. "
             "'Beat random by' is its TEST profit per trade minus the random average, in control-wobbles.")
    rows = []
    vscore = {}
    for v, cfg in VERSIONS.items():
        r = res[v]
        s = summarise(r["k"][r["best_k"]]["pnl"], test)
        c = ctrl_score(r, s["mean"])
        vscore[v] = (s, c, r["best_k"])
        rows.append({"version": cfg["name"], "similar past days chosen on TRAIN": r["best_k"],
                     "TEST days traded": f"{s['n']:,}", "TEST profit per trade, Rs": rs(s["mean"]),
                     "TEST t-stat": f"{s['t']:.2f}", "random days, TEST profit per trade, Rs": rs(c["avg"]),
                     "beat random by, control-wobbles": f"{c['z']:+.2f}",
                     "passes both tests": "yes" if (s["mean"] > 0 and s["t"] > 2 and c["z"] > 2) else "no"})
    rep.table(pd.DataFrame(rows).set_index("version"))
    sA, cA, kA = vscore["A"]
    sB, cB, kB = vscore["B"]
    say(rep, f"What this table says: matching within yesterday's Markov label first made Rs {rs(sA['mean'])} a trade "
             f"(t {sA['t']:.2f}, {cA['z']:+.2f} against random), and deciding at 11:15 made Rs {rs(sB['mean'])} "
             f"(t {sB['t']:.2f}, {cB['z']:+.2f} against random).")

    # table 4: agreement
    rep.h("Did it help when the similar days agreed with each other?")
    ag = M["k"][kb]["agree"]
    say(rep, f"One row is a group of TEST trades by agreement: the share of the {kb} similar past days whose own "
             f"10:16-to-15:15 move went the same way as the trade. It can be under half, because a few big moves can "
             f"pull the average one way while most days went the other.")
    rows = []
    tm = test & np.isfinite(pnl)
    for name, lo_, hi_ in BUCKETS:
        mm = tm & (ag >= lo_) & (ag < hi_)
        s = summarise(pnl, mm)
        rows.append({"neighbours that agreed": name, "TEST trades": f"{s['n']:,}",
                     "trades that made money": of(s["wins"], s["n"]) if s["n"] else "none",
                     "profit per trade, Rs": rs(s["mean"]) if s["n"] else "n/a",
                     "t-stat": f"{s['t']:.2f}" if s["n"] > 1 else "n/a"})
    rep.table(pd.DataFrame(rows).set_index("neighbours that agreed"))
    strong = pnl[tm & (ag >= 0.70)]
    rest = pnl[tm & (ag < 0.70)]
    if len(strong) > 1 and len(rest) > 1:
        wt = stats.ttest_ind(strong, rest, equal_var=False)
        gap_s, t_s, p_s = strong.mean() - rest.mean(), float(wt.statistic), float(wt.pvalue)
    else:
        gap_s, t_s, p_s = np.nan, np.nan, np.nan
    med_ag = np.nanmedian(ag[tm])
    say(rep, f"What this table says: the median trade had {med_ag * 100:.0f}% of its similar days agreeing. Strong-"
             f"agreement trades (70% and over, {len(strong):,} of them) made Rs {rs(gap_s)} a trade more than the rest, "
             f"{t_s:+.2f} luck-wobbles (p {p_s:.2f}, the chance luck alone gives a gap this big).")

    # table 5: sizing
    rep.h("What this is worth on the test capital")
    say(rep, f"Margin is assumed at 13% of the contract value, about Rs {margin_lot:,.0f} per lot at test-period index "
             f"levels. Earnings are the TEST average over {months_test} calendar months; the worst run is the worst on the "
             f"whole graded record since {days[graded][0].date()}.")
    say(rep, f"One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record "
             f"stays at or under 20% of capital; 'all-in' is the most the margin allows.")
    rows = []
    for label, nl in (("risk-managed", sz["risk_lots"]), ("all-in", sz["all_in_lots"])):
        rows.append({"size": label, "lots": nl, "margin needed, Rs": f"{margin_lot * nl:,.0f}",
                     "profit per month, Rs": rs(per_month_1 * nl), "worst losing run, Rs": f"-{sz['dd_per_lot'] * nl:,.0f}",
                     "worst losing run, % of capital": f"{sz['dd_per_lot'] * nl / CAPITAL * 100:.0f}"})
    rep.table(pd.DataFrame(rows).set_index("size"))
    note = "" if sz["fits_limit"] else " Even one lot breaks the 20% limit, so the risk-managed row is one lot and not a size this capital can carry."
    say(rep, f"What this table says: at {sz['risk_lots']} lot{'s' if sz['risk_lots'] != 1 else ''} it "
             f"{'makes' if per_month >= 0 else 'loses'} about Rs {abs(per_month):,.0f} a month and the worst run on record "
             f"would have cost Rs {sz['risk_dd']:,.0f}; all-in at {sz['all_in_lots']} lots the same run costs "
             f"Rs {sz['all_in_dd']:,.0f}, {sz['all_in_dd_pct']:.0f}% of the capital.{note}")

    # verdict
    rep.h("Verdict")
    say(rep, f"Row 46's pass criterion: TEST profit per trade after cost above zero with t above 2, AND the most similar "
             f"days beat random days by more than 2 luck-wobbles. First test: Rs {rs(te['mean'])} at t {te['t']:.2f}, "
             f"{'passed' if gate1 else 'failed'}. Second test: {cs['z']:+.2f} wobbles, {'passed' if gate2 else 'failed'}. "
             f"Result: {'PASS' if passed else 'FAIL'}.")
    say(rep, "What no table here prices: futures trade at a premium or discount to spot that moves during the day, the "
             "lot size was 25 to 75 over the years but is held at 75, and a live order at 10:16 fills a tick or two "
             "away from the bar's close.")

    rep.h("The three things to take away")
    for s in RESULT_TAKEAWAYS(passed, gate1, gate2, te, cs, kb, sA, cA, sB, cB, gap_s, t_s, len(strong)):
        say(rep, s + "\n")
    rep.save()


def RESULT_TAKEAWAYS(passed, gate1, gate2, te, cs, kb, sA, cA, sB, cB, gap_s, t_s, n_strong):
    one = (f"1. Matching the morning's shape to the {kb} most similar past days made Rs {rs(te['mean'])} a trade on the "
           f"test years at t {te['t']:.2f}, and random past days made Rs {rs(cs['avg'])}. "
           + ("The matching is worth something beyond chance." if gate2 else
              "Similar days forecast the afternoon no better than any days picked at random, so the matching adds nothing."))
    helped_A = cA["z"] > 2 and sA["mean"] > 0 and sA["t"] > 2
    helped_B = cB["z"] > 2 and sB["mean"] > 0 and sB["t"] > 2
    two = (f"2. Adding the Markov label as a filter {'helped' if helped_A else 'did not rescue it'} (Rs {rs(sA['mean'])} "
           f"a trade, {cA['z']:+.2f} against random), and waiting until 11:15 {'helped' if helped_B else 'did not either'} "
           f"(Rs {rs(sB['mean'])} a trade, {cB['z']:+.2f} against random).")
    good = np.isfinite(t_s) and t_s > 2 and gap_s > 0
    three = (f"3. A day where the similar days agreed strongly (70% or more went the same way, {n_strong:,} test trades) "
             f"{'did' if good else 'did not'} do reliably better: Rs {rs(gap_s)} a trade more than the rest, at "
             f"{t_s:+.2f} luck-wobbles. "
             + ("That is a usable filter." if good else
                "So agreement among the matches cannot tell a good-looking day from a bad one."))
    return [one, two, three]


if __name__ == "__main__":
    main()
