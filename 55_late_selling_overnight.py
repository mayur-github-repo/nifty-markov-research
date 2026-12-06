"""
Step 55 - does late-day selling reverse overnight? After NIFTY falls more than 0.1% from 15:00 to 15:15, buy at the
15:29 close and sell at the next morning's open (and, separately, at its 09:30 close). Control: the same long trade on
days the index ROSE more than 0.1% over the same window. Graded after cost, as index futures and as a bought call.

ROADMAP ROW 55, AS REGISTERED 2026-10-01 BEFORE THIS OUTCOME WAS LOOKED AT (printed in the report as written)
| 55 | DOES LATE-DAY SELLING REVERSE OVERNIGHT? (a prediction of row 54's forced-selling explanation, registered
2026-10-01 before this outcome was looked at) | if the index falls more than 0.1% from the 15:00 close to the 15:15
close, buy at the 15:29 close and exit at the next day's open, and separately at the next day's 09:30 close;
control: days with a rise of the same size over the same window. If forced intraday selling pushes the close down,
the next open should recover it | `NIFTY 50_minute.csv`; row 51 never used the next day's open | TRAIN 2015-2019 /
TEST 2020-2026-05 | The discount broker futures cost, and as a bought at-the-money call using row 50's measured overnight
option decay | TEST next-open return after the fall beats the control by more than 2 luck-wobbles AND makes money
after cost | not run | PROPOSED, waits for row 50 |

THE RULE (expands row 55; written 2026-10-02 before any return in this file was computed; printed in the report as written)
    data       data/NIFTY 50_minute.csv, one-minute NIFTY spot. Bars are stamped by their opening minute: "the HH:MM
               close" is the close of the bar stamped HH:MM (the 15:29 bar covers 15:29:00-15:29:59); "the open" is the
               open of the 09:15 bar. mclib's clean-day rule: only bars from 09:15 to 15:30 count, and a day is clean
               with at least 300 of them (mclib.MIN_BARS).
    night      day t and day t+1, the next date in the minute file (any session, including the evening Muhurat
               sessions that lie outside 09:15-15:30). Both days must be clean; day t must hold its 15:00, 15:15 and
               15:29 bars and day t+1 its 09:15 and 09:30 bars. A night touching a day that is not clean is dropped
               and counted, and the nights either side are never joined into one longer night (row 50's convention).
    signal     r = day t's 15:15 close / its 15:00 close - 1. FALL day: r below -0.1% (a fall of more than 0.1%).
               RISE day, the control: r above +0.1%. Any other day: no trade. Exactly 0.1% either way is neither.
    trade      on FALL days, and separately on RISE days: buy at day t's 15:29 close; exit (1) at day t+1's open and,
               separately, (2) at day t+1's 09:30 close. The control is the same long trade, so the comparison is
               fall-days against rise-days.
    split      TRAIN = nights entered 2015-01-09 to 2019-12-31; TEST = nights entered 2020-01-01 to 2026-05-14.
               The file's last date, 2026-05-15, holds 246 bars, so it is not clean and the night into it is dropped.
               TEST decides.
    luck       the luck-wobble of the difference: Welch's two-sample t on the index returns in percent,
               (mean on fall days - mean on rise days) / sqrt(var_fall / n_fall + var_rise / n_rise). For futures it is
               the same before and after cost, since both kinds of day pay the same percent. The luck-wobble of one
               average is mean / (sd / sqrt(n)).
    unit       lot units: 75 (mclib.LOT, the project's lot) for nights entered before 2026-01-01, 65 from 2026-01-01
               (NSE's lot since the January 2026 contracts). Rupee figures are per lot at that night's own units.
    FUTURES    index futures, priced as the index: rupees per lot = (exit - entry) x units - costs.futures_round_trip
               (entry x units) at the discount broker, the trade's contract value. Percent after cost = rupees / (entry x units).
               No spread and no carry are charged (costs.py holds neither). The index's 09:15 open is computed from the
               stocks' pre-open auction prices; nobody can trade it and the futures open differs, so the next-open exit
               is an upper bound.
    OPTION     (graded) a bought at-the-money call, modelled with row 50's measured overnight option decay: the flat-
               night medians in results/50_overnight_decay.md lines 22-23. On the 94 ordinary test nights when the
               index opened within 0.1% of its 15:29 level, the straddle's first trade next morning was a median 0.9%
               ABOVE its 15:29 price; on the 20 of them in the one-minute workbook it was 3.9% below by 09:16 and 2.3%
               below by 09:30. Applied literally, to the call, on every kind of night:
                   call at the next open   = p x (1 + 0.009) + 0.5 x (index open - index 15:29 close)
                   call at the 09:30 close = p x (1 - 0.023) + 0.5 x (index 09:30 close - index 15:29 close)
               floored at zero, since a bought call cannot be worth less than nothing. Delta 0.5 is the project's
               at-the-money convention (rows 51 and 56). p, the call's price at 15:29, = s x the index's 15:29 close,
               where s is ONE number: the median over every TEST night with a real 15:29 price for the at-the-money
               call (REAL, below) of that price / the index's 15:29 close. s is a price level read before any outcome
               and is not fitted to returns. Row 50's 09:16 figure (3.9% below) is shown once, as the open exit a
               minute late, never the grade.
    opt cost   costs.option_round_trip(sale at exit x units, purchase at entry x units) at the discount broker, file 52's buyer
               bill (STT on the closing sale), PLUS an ASSUMED half-spread of Rs 0.50 a unit per side, 2 x 0.50 x units
               a trade. The same cost basis for the model and for real prices.
    REAL       (a labelled sensitivity, never the grade) the same call on real prices, TEST only.
               (a) nights entered 2020-01-01 to 2024-10-30: option_chain_loader.load_chain one-minute bars, nearest
               weekly expiry only, no bid or ask. Contract: the expiry in day t's file; if day t is that contract's
               last trading day (day t+1 falls after its expiry label), the night is skipped and counted, because the
               file holds no next-week contract. Strike: of the call strikes in day t's file, the one nearest the
               index's 15:29 close, ties to the lower. Entry: the close of its last trade at or before 15:29:59 on day t,
               which must be at or after 15:00. Exits on day t+1: (1) its first trade (the open of its first bar, NSE's
               official open on 99% of contract-days, rows 50 and 57), the literal reading of "the next day's open";
               (2) its first trade at or after 09:16:00, about a minute late, what a real order gets (row 57); (3) the
               close of its last trade at or before 09:30:59.
               (b) nights entered 2024-11-01 to 2026-05-13: NSE's daily file data/options/nifty_daily_panel.csv.gz,
               which has no minute prices. Contract: the nearest weekly expiry listed on day t that is also listed on
               day t+1; strike as (a); entry its `last` on day t (NSE's last traded price, the 15:29 trade); exit its
               `open` on day t+1 (the first trade). The leg must have traded on both days (contracts above 0), with
               last and open above 0; otherwise the night is skipped and counted.
    PASS       on TEST, for the next-open exit: (1) the FALL-day average return beats the RISE-day average by more
               than 2 luck-wobbles (the Welch t of fall minus rise above +2); AND (2) the FALL-day trade makes money
               after cost: its average rupees per trade after cost above zero. (2) is graded for each instrument. The
               row joins its two cost bases with "and", so the first-line answer is YES only if (1) holds and (2)
               holds for BOTH the futures and the modelled call; each instrument's own pass is stated beside it.
    sizing     the test capital, on the FALL-day next-open trade of each graded instrument. Futures margin: mclib.MARGIN_PCT
               (13%) of the TEST nights' average contract value; a bought call needs its premium, not margin.
               Risk-managed = the most whole lots whose worst losing run over the whole record (TRAIN and TEST) stays
               at or under 20% of capital (mclib.size_on_capital); all-in = the most lots the margin or premium
               allows. Rupees per month = the TEST total at that size / the TEST window's months.

KNOWN LIMITS, stated up front
    The index is not a futures price: the futures open differs from the index's auction open, and a futures price
    carries interest that a long holder gives up overnight (about 6.5% a year of the contract value per calendar day,
    row 17's convention), which is not charged here. The option model's delta is fixed at 0.5, so it ignores that a
    call gains faster than that on a big rise and loses slower on a big fall. Row 50's decay medians come from
    ordinary nights and from the straddle, not the call; nights over a weekend or into an expiry day decay more. The
    model's premium is one share of the index on every night, although the call costs less the day before expiry,
    and the train years had monthly options only. Real option prices have no bid or ask.

AMENDED 2026-10-02 AFTER THE FIRST RUN, on the coordinator's instruction (the owner's rule: realistic costs, never inflated)
    spread     the option spread is row 62's MEASURED half-spread (results/62_real_spread.md), costs.option_half_spread
               (minute, days to expiry), charged per unit on each side at the minute of that trade: Rs 0.50 in the 09:15
               minute (never quoted, kept cautious), Rs 0.125 from 09:16 to 09:19, Rs 0.10 on ordinary days from 09:20,
               Rs 0.075 the day before expiry, Rs 0.075 (Rs 0.025 from 14:00) on expiry day. It replaces the assumed
               Rs 0.50 in 'opt cost' everywhere. Days to expiry: file 36's calendar (as rows 51 and 56 used it) for the
               model, the contract's own expiry for real prices, counted in trading days (0 = expiry day). The half-
               spread that would erase each fall-day average is reported beside it. The rule, the split, the gate and the
               futures version are unchanged.

Run:  .venv/bin/python 55_late_selling_overnight.py          (prints)
      .venv/bin/python 55_late_selling_overnight.py --save   (also writes results/55_late_selling_overnight.md)
"""
import argparse
import importlib.util
import re
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import ttest_1samp

import costs
import option_chain_loader as ocl
from mclib import (CAPITAL, DATA, DD_LIMIT, LOT, MARGIN_PCT, MIN_BARS, RESULTS, ROOT, Report, load_official_daily, of,
                   size_on_capital)

WRAP = 140
MINUTE_CSV = DATA / "NIFTY 50_minute.csv"
PANEL_GZ = DATA / "options" / "nifty_daily_panel.csv.gz"
ROW50_MD = RESULTS / "50_overnight_decay.md"
TRAIN_FROM, TEST_FROM, TEST_TO = pd.Timestamp("2015-01-09"), pd.Timestamp("2020-01-01"), pd.Timestamp("2026-05-14")
LOT65_FROM = pd.Timestamp("2026-01-01")
UNITS_OLD, UNITS_NEW = LOT, 65                  # mclib.LOT (75) before 2026-01-01, 65 from then
THRESH = 0.1                                    # percent, 15:00 close -> 15:15 close
DELTA = 0.5
# The option spread: row 62's measured half-spread, costs.option_half_spread(minute, days to expiry), per unit per side
# (amended 2026-10-02 after the first run; the frozen rule's assumed Rs 0.50 is no longer used).
KAGGLE_TO, PANEL_FROM = pd.Timestamp("2024-10-31"), pd.Timestamp("2024-11-01")

# Row 50's measured overnight option decay, quoted from results/50_overnight_decay.md (lines 22-23 on 2026-10-02):
#   "On the 94 ordinary test nights when the index opened within 0.1% of its 15:29 level, the straddle's first trade
#    next morning was a median 0.9% above its 15:29 price. On the 20 of them in the workbook it was 3.9% below by
#    09:16 and 2.3% below by 09:30."
# As a change in the option's value from its 15:29 price: +0.9% at the first trade, -3.9% at 09:16, -2.3% at 09:30.
DECAY_OPEN, DECAY_0916, DECAY_0930 = +0.009, -0.039, -0.023
ROW50_QUOTE = [r"first trade next morning was a median 0\.9% above its 15:29 price",
               r"it was 3\.9% below by 09:16 and 2\.3% below by 09:30"]

FALL, RISE = "fall", "rise"
KIND_LABEL = {FALL: "fall days (down more than 0.1%, 15:00 to 15:15)",
              RISE: "rise days (up more than 0.1%, the control)"}


# ----------------------------------------------------------------------------- small helpers
def say(rep, text):
    lines = textwrap.wrap(text, WRAP)
    if len(lines) > 4:
        print(f"[style] paragraph of {len(lines)} lines: {text[:60]}...")
    rep.text("\n".join(lines))


def table(rep, df: pd.DataFrame, index=True):
    """A markdown table that keeps every cell exactly as formatted, numbers right-aligned."""
    ncol = df.shape[1] + (1 if index else 0)
    rep.parts.append(df.to_markdown(index=index, disable_numparse=True,
                                    colalign=("left",) + ("right",) * (ncol - 1)) + "\n")
    print(df.to_string(index=index))


def tstat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(ttest_1samp(x, 0.0).statistic) if len(x) > 1 and np.std(x) > 0 else np.nan


def welch(a, b):
    """Difference of two averages and its luck-wobble count (Welch's t)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    if len(a) < 2 or len(b) < 2:
        return np.nan, np.nan
    d = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return float(d), float(d / se) if se > 0 else np.nan


def f_rs(x):
    return f"{x:+,.0f}" if np.isfinite(x) else "n/a"


def f_t(x):
    return f"{x:+.2f}" if np.isfinite(x) else "n/a"


def f_pct(x, d=3):
    return f"{x:+.{d}f}" if np.isfinite(x) else "n/a"


def f_pts(x):
    return f"{x:+.1f}" if np.isfinite(x) else "n/a"


def months_between(a: pd.Timestamp, b: pd.Timestamp) -> float:
    return ((b - a).days + 1) / (365.25 / 12)


# ----------------------------------------------------------------------------- the index nights
def build_nights():
    """One row per night (day t, the next date in the file), with the bars the rule needs and why a night is dropped."""
    mn = pd.read_csv(MINUTE_CSV, parse_dates=["date"])
    mn["day"] = mn["date"].dt.normalize()
    mn["hm"] = mn["date"].dt.hour * 100 + mn["date"].dt.minute
    days = pd.DatetimeIndex(sorted(mn["day"].unique()))
    w = mn[(mn["hm"] >= 915) & (mn["hm"] <= 1530)]
    bars = w.groupby("day").size().reindex(days, fill_value=0)
    d = pd.DataFrame({"bars": bars, "clean": bars >= MIN_BARS}, index=days)
    for name, (hm, col) in {"o0915": (915, "open"), "c0930": (930, "close"), "c1500": (1500, "close"),
                            "c1515": (1515, "close"), "c1529": (1529, "close")}.items():
        s = w[w["hm"] == hm].set_index("day")[col]
        d[name] = s.reindex(days)
    t, n = d.iloc[:-1].copy(), d.iloc[1:].copy()
    N = pd.DataFrame({"t": t.index, "n": n.index})
    for c in ("clean", "c1500", "c1515", "c1529"):
        N[c + "_t"] = t[c].to_numpy()
    for c in ("clean", "o0915", "c0930"):
        N[c + "_n"] = n[c].to_numpy()
    why = np.where(~N["clean_t"].astype(bool) | ~N["clean_n"].astype(bool), "touches a day that is not clean",
                   np.where(N[["c1500_t", "c1515_t", "c1529_t", "o0915_n", "c0930_n"]].isna().any(axis=1),
                            "a needed bar is missing", ""))
    N["dropped"] = why
    N["half"] = np.where(N["t"] < TEST_FROM, "TRAIN", "TEST")
    N["units"] = np.where(N["t"] >= LOT65_FROM, UNITS_NEW, UNITS_OLD)
    N["r_sig"] = (N["c1515_t"] / N["c1500_t"] - 1) * 100
    N["kind"] = np.where(N["r_sig"] < -THRESH, FALL, np.where(N["r_sig"] > THRESH, RISE, "neither"))
    N.loc[N["dropped"] != "", "kind"] = "dropped"
    N["ret_open"] = (N["o0915_n"] / N["c1529_t"] - 1) * 100
    N["ret_0930"] = (N["c0930_n"] / N["c1529_t"] - 1) * 100
    N["pts_sig"] = N["c1515_t"] - N["c1500_t"]
    N["pts_1529"] = N["c1529_t"] - N["c1515_t"]
    N["pts_open"] = N["o0915_n"] - N["c1529_t"]
    N["pts_0930"] = N["c0930_n"] - N["c1529_t"]
    N["cal_days"] = (N["n"] - N["t"]).dt.days
    return d, N


# ----------------------------------------------------------------------------- money: futures and the modelled call
def futures_money(N):
    v = N["c1529_t"] * N["units"]
    cost = v.map(costs.futures_round_trip)
    for x in ("open", "0930"):
        exit_ = N["o0915_n"] if x == "open" else N["c0930_n"]
        N[f"fut_rs_{x}"] = (exit_ - N["c1529_t"]) * N["units"] - cost
        N[f"fut_pct_{x}"] = N[f"fut_rs_{x}"] / v * 100
    N["fut_value"] = v
    return N


def call_bill(p_in, p_out, units, h_in, h_out):
    """Rupees of cost for one bought call: The discount broker's bill (STT on the sale) plus row 62's measured half-spread on
    each side, h_in at the purchase minute and h_out at the sale minute (Rs per unit)."""
    return costs.option_round_trip(p_out * units, p_in * units, legs=1) + (h_in + h_out) * units


def load_module(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def trading_days():
    """Row 51's trading-day list for counting days to expiry: the official daily file's dates."""
    return load_official_daily("2014-01-01").index


def model_calendar(td):
    """Row 51's expiry calendar, read-only from file 36: monthly expiries before the first weekly one, weekly after."""
    f36 = load_module("f36", "36_short_vol_rescore.py")
    wk = f36.weekly_expiries(td)["expiry"]
    mo = f36.monthly_expiries(td)["expiry"]
    return pd.DatetimeIndex(sorted(set(mo[mo < f36.WEEKLY_FIRST_EXPIRY]) | set(wk)))


def days_to_expiry(td, day, E):
    """Trading days from `day` to the contract's last trading day (0 = expiry day); a holiday label steps back."""
    if pd.isna(E):
        return 2
    i_e = td.searchsorted(pd.Timestamp(E), side="right") - 1
    return int(i_e - td.searchsorted(pd.Timestamp(day)))


def add_model_dte(N, td, cal):
    """The model's contract each night: the first calendar expiry strictly after day t (on an expiry day, next week's)."""
    i = cal.searchsorted(N["t"], side="right")
    E = [cal[j] if j < len(cal) else pd.NaT for j in i]
    N["model_expiry"] = E
    N["dte_t"] = [days_to_expiry(td, t, e) for t, e in zip(N["t"], E)]
    N["dte_n"] = [days_to_expiry(td, n, e) for n, e in zip(N["n"], E)]
    return N


def hs(hhmm, dte):
    return costs.option_half_spread(hhmm, int(dte))


def model_call_value(p, move, decay):
    """Row 50's decay applied literally: the call's price after the night, at a fixed delta, floored at zero."""
    return np.maximum(0.0, p * (1 + decay) + DELTA * move)


MODEL_EXIT_MINUTE = {"open": "09:15", "0930": "09:30", "0916": "09:16"}


def option_model(N, s):
    N["opt_p"] = s * N["c1529_t"]
    h_in = np.array([hs("15:29", d) for d in N["dte_t"]])
    for x, mv, dec in (("open", "pts_open", DECAY_OPEN), ("0930", "pts_0930", DECAY_0930),
                       ("0916", "pts_open", DECAY_0916)):
        out = model_call_value(N["opt_p"], N[mv], dec)
        h_out = np.array([hs(MODEL_EXIT_MINUTE[x], d) for d in N["dte_n"]])
        bill = np.array([call_bill(a, b, u, hi, ho) if np.isfinite(a) and np.isfinite(b) else np.nan
                         for a, b, u, hi, ho in zip(N["opt_p"], out, N["units"], h_in, h_out)])
        N[f"opt_rs_{x}"] = (out - N["opt_p"]) * N["units"] - bill
        N[f"opt_spread_{x}"] = (h_in + h_out) * N["units"]          # rupees of spread paid, for the break-even
    return N


def check_model_signs():
    """On a night with no index move, the open exit is the 15:29 price x 1.009 and the 09:30 exit x 0.977."""
    p = 100.0
    assert abs(model_call_value(p, 0.0, DECAY_OPEN) - 100.9) < 1e-9
    assert abs(model_call_value(p, 0.0, DECAY_0930) - 97.7) < 1e-9
    assert model_call_value(p, -1000.0, DECAY_OPEN) == 0.0


def check_row50_quote():
    txt = " ".join(ROW50_MD.read_text().split())          # the report wraps its sentences across lines
    missing = [q for q in ROW50_QUOTE if not re.search(q, txt)]
    if missing:
        raise SystemExit(f"row 50's decay sentence has changed in {ROW50_MD.name}: {missing}")


# ----------------------------------------------------------------------------- real option prices (sensitivity)
def nearest_strike(strikes, level):
    k = np.sort(np.unique(np.asarray(strikes, float)))
    dist = np.abs(k - level)
    return float(k[np.flatnonzero(dist == dist.min())[0]])        # ties go to the lower strike


def real_kaggle(N):
    """REAL (a): nights entered 2020-01-01 to 2024-10-30 on one-minute chains. Returns one row per eligible night."""
    avail = set(ocl.available_days(TEST_FROM, KAGGLE_TO))
    cache = {}

    def calls(day):
        if day not in cache:
            df = ocl.load_chain(day)
            cache[day] = df[df["type"] == "CE"]
        return cache[day]

    rows = []
    sel = N[(N["kind"].isin([FALL, RISE, "neither"])) & (N["t"] >= TEST_FROM) & (N["n"] <= KAGGLE_TO)]
    for _, r in sel.iterrows():
        t, n = r["t"], r["n"]
        rec = {"t": t, "n": n, "kind": r["kind"], "src": "minute chains", "why": ""}
        if t not in avail or n not in avail:
            rec["why"] = "no chain file for one of the two days"
            rows.append(rec)
            continue
        ct = calls(t)
        exps = sorted(pd.Timestamp(e) for e in ct["expiry"].unique())
        E = exps[0]
        rec["expiry"] = E
        if n > E:
            rec["why"] = "starts on the contract's last day: no next-week contract in the file"
            rows.append(rec)
            continue
        ce = ct[ct["expiry"] == E]
        K = nearest_strike(ce["strike"].unique(), r["c1529_t"])
        leg = ce[ce["strike"] == K].sort_values("timestamp")
        hm = leg["timestamp"].dt.hour * 100 + leg["timestamp"].dt.minute
        late = leg[(hm >= 1500) & (hm <= 1529)]
        if late.empty:
            rec["why"] = "the at-the-money call did not trade from 15:00 to 15:29"
            rows.append(rec)
            continue
        cn = calls(n)
        nx = cn[(cn["expiry"] == E) & (cn["strike"] == K)].sort_values("timestamp")
        hmn = nx["timestamp"].dt.hour * 100 + nx["timestamp"].dt.minute
        if nx.empty:
            rec["why"] = "the contract has no trade next morning"
            rows.append(rec)
            continue
        a16 = nx[hmn >= 916]
        b30 = nx[(hmn >= 915) & (hmn <= 930)]
        mm = lambda ts: f"{ts.hour:02d}:{ts.minute:02d}"
        rec.update(strike=K, p_in=float(late["close"].iloc[-1]), x_first=float(nx["open"].iloc[0]),
                   x_0916=float(a16["open"].iloc[0]) if len(a16) else np.nan,
                   x_0930=float(b30["close"].iloc[-1]) if len(b30) else np.nan,
                   first_hm=int(hmn.iloc[0]), m_in=mm(late["timestamp"].iloc[-1]), m_first=mm(nx["timestamp"].iloc[0]),
                   m_0916=mm(a16["timestamp"].iloc[0]) if len(a16) else "09:16",
                   m_0930=mm(b30["timestamp"].iloc[-1]) if len(b30) else "09:30")
        rows.append(rec)
    return pd.DataFrame(rows)


def real_panel(N):
    """REAL (b): nights entered 2024-11-01 to 2026-05-13 on NSE's daily file (last trade in, first trade out)."""
    p = pd.read_csv(PANEL_GZ, parse_dates=["date", "expiry"])
    p = p[(p["type"] == "CE") & (p["date"] >= PANEL_FROM - pd.Timedelta(days=7))]
    by_day = {d: g for d, g in p.groupby("date")}
    rows = []
    sel = N[(N["kind"].isin([FALL, RISE, "neither"])) & (N["t"] >= PANEL_FROM) & (N["t"] <= TEST_TO)]
    for _, r in sel.iterrows():
        t, n = r["t"], r["n"]
        rec = {"t": t, "n": n, "kind": r["kind"], "src": "NSE daily file", "why": ""}
        gt, gn = by_day.get(t), by_day.get(n)
        if gt is None or gn is None:
            rec["why"] = "NSE's file for one of the two days is not on disk"
            rows.append(rec)
            continue
        nexp = {pd.Timestamp(e) for e in gn["expiry"].unique()}
        exps = sorted(pd.Timestamp(e) for e in gt["expiry"].unique() if pd.Timestamp(e) > t and pd.Timestamp(e) in nexp)
        if not exps:
            rec["why"] = "no weekly contract listed on both days"
            rows.append(rec)
            continue
        E = exps[0]
        rec["expiry"] = E
        ce = gt[gt["expiry"] == E]
        K = nearest_strike(ce["strike"].unique(), r["c1529_t"])
        a = ce[ce["strike"] == K].iloc[0]
        bb = gn[(gn["expiry"] == E) & (gn["strike"] == K)]
        if bb.empty:
            rec["why"] = "the contract is not in the next day's file"
            rows.append(rec)
            continue
        b = bb.iloc[0]
        if not (a["contracts"] > 0 and b["contracts"] > 0 and a["last"] > 0 and b["open"] > 0):
            rec["why"] = "the at-the-money call did not trade on both days"
            rows.append(rec)
            continue
        rec.update(strike=K, p_in=float(a["last"]), x_first=float(b["open"]), x_0916=np.nan, x_0930=np.nan,
                   m_in="15:29", m_first="09:15", m_0916="09:16", m_0930="09:30")
        rows.append(rec)
    return pd.DataFrame(rows)


def real_money(R, N, td):
    R = R.merge(N[["t", "units", "c1529_t", "pts_open", "pts_0930", "opt_p", "dte_t", "dte_n", "opt_rs_open",
                   "opt_rs_0916", "opt_rs_0930"]], on="t", how="left")
    ok = R["why"] == ""
    R["rdte_t"] = [days_to_expiry(td, t, e) for t, e in zip(R["t"], R["expiry"])]
    R["rdte_n"] = [days_to_expiry(td, n, e) for n, e in zip(R["n"], R["expiry"])]
    for x in ("first", "0916", "0930"):
        col = f"x_{x}"
        R[f"real_rs_{x}"] = np.nan
        R[f"real_spread_{x}"] = np.nan
        m = ok & R[col].notna()
        sub = R.loc[m]
        h_in = np.array([hs(a, d) for a, d in zip(sub["m_in"], sub["rdte_t"])])
        h_out = np.array([hs(b, d) for b, d in zip(sub[f"m_{x}"], sub["rdte_n"])])
        R.loc[m, f"real_rs_{x}"] = [(o - i) * u - call_bill(i, o, u, hi, ho) for i, o, u, hi, ho in
                                    zip(sub["p_in"], sub[col], sub["units"], h_in, h_out)]
        R.loc[m, f"real_spread_{x}"] = (h_in + h_out) * sub["units"].to_numpy()
    # the graded model on exactly the same nights, for comparison
    R["mod_rs_first"], R["mod_rs_0916"], R["mod_rs_0930"] = R["opt_rs_open"], R["opt_rs_0916"], R["opt_rs_0930"]
    return R


def breakeven_half_spread(rs, spread_paid, units):
    """The half-spread, Rs a unit a side, that would erase the average: the average before any spread over 2 x units."""
    before = np.asarray(rs, float) + np.asarray(spread_paid, float)
    ok = np.isfinite(before)
    if not ok.any():
        return np.nan
    v = before[ok].mean() / (2 * np.asarray(units, float)[ok].mean())
    return float(v) if v > 0 else 0.0


# ----------------------------------------------------------------------------- added after the first run, never the grade
def night_type(R, days):
    """Row 50's three kinds of night, for a real-price night from its contract's expiry: INTO EXPIRY if day t+1 is the
    contract's last trading day, WEEKEND OR HOLIDAY if more than one calendar day passes, ORDINARY otherwise."""
    nxt = dict(zip(days[:-1], days[1:]))
    out = []
    for t, n, E in zip(R["t"], R["n"], R["expiry"]):
        if pd.isna(E):
            out.append("unknown")
            continue
        E, a = pd.Timestamp(E), nxt.get(n)
        if n <= E and a is not None and a > E:
            out.append("into expiry")
        elif (n - t).days > 1:
            out.append("weekend or holiday")
        else:
            out.append("ordinary")
    return out


def last_hour_check(K):
    """Row 50's last-hour split (the 15:29 close against the 14:29 close) on this file's own nights."""
    mn = pd.read_csv(MINUTE_CSV, usecols=["date", "close"], parse_dates=["date"])
    c = mn[(mn["date"].dt.hour == 14) & (mn["date"].dt.minute == 29)]
    c1429 = pd.Series(c["close"].to_numpy(), index=c["date"].dt.normalize())
    K = K.copy()
    K["c1429"] = K["t"].map(c1429)
    out = {}
    for half in ("TRAIN", "TEST"):
        H = K[K["half"] == half]
        up, dn = H[H["c1529_t"] > H["c1429"]], H[H["c1529_t"] < H["c1429"]]
        _, t = welch(up["ret_open"], dn["ret_open"])
        fl = H[H["kind"] == FALL]
        out[half] = {"pts": up["pts_open"].mean() - dn["pts_open"].mean(), "t": t, "n_up": len(up), "n_dn": len(dn),
                     "fall_dn": float((fl["c1529_t"] < fl["c1429"]).mean())}
    return out


# ----------------------------------------------------------------------------- report
def stats(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return {"n": len(x), "mean": float(x.mean()) if len(x) else np.nan, "t": tstat(x), "win": int((x > 0).sum())}


def fraction_of(x, what):
    """'about a third of <what>' style wording for a ratio of two averages."""
    for lo, hi, w in ((0.0, 0.17, "under a sixth of"), (0.17, 0.29, "about a quarter of"), (0.29, 0.42, "about a third of"),
                      (0.42, 0.6, "about half of"), (0.6, 0.85, "about two thirds of"), (0.85, 1.15, "about the same as")):
        if lo <= x < hi:
            return f"{w} {what}"
    return f"{x:.1f} times {what}"


def columns(rep, row_sentence, cols):
    """The template: one sentence saying what one row is, then one line per column (name, meaning, unit)."""
    say(rep, row_sentence)
    rep.text("\n".join(textwrap.fill(f"- {name}: {meaning}", WRAP, subsequent_indent="  ") for name, meaning in cols))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    check_row50_quote()
    check_model_signs()

    d, N = build_nights()
    N = futures_money(N)
    # real option prices first: the model's premium share s is read from their 15:29 prices (a price level, not an outcome)
    R = pd.concat([real_kaggle(N), real_panel(N)], ignore_index=True)
    ent = R[R["p_in"].notna()].merge(N[["t", "c1529_t"]], on="t")
    share = ent["p_in"] / ent["c1529_t"]
    s = float(share.median())
    td = trading_days()
    N = add_model_dte(N, td, model_calendar(td))
    N = option_model(N, s)
    R = real_money(R, N, td)
    R["ntype"] = night_type(R, list(d.index))
    K = N[N["dropped"] == ""].copy()
    test, train = K[K["half"] == "TEST"], K[K["half"] == "TRAIN"]
    ft, rt = test[test["kind"] == FALL], test[test["kind"] == RISE]
    months = months_between(TEST_FROM, TEST_TO)
    per_month = len(ft) / months                      # fall-day trades a month on the test years

    # the gate
    g1_d, g1_t = welch(ft["ret_open"], rt["ret_open"])
    g1_pts = ft["pts_open"].mean() - rt["pts_open"].mean()
    g9_d, g9_t = welch(ft["ret_0930"], rt["ret_0930"])
    tr_f, tr_r = train[train["kind"] == FALL], train[train["kind"] == RISE]
    gT_d, gT_t = welch(tr_f["ret_open"], tr_r["ret_open"])
    gT_pts = tr_f["pts_open"].mean() - tr_r["pts_open"].mean()
    fut, opt = stats(ft["fut_rs_open"]), stats(ft["opt_rs_open"])
    fut_pct = stats(ft["fut_pct_open"])
    every = stats(test["fut_pct_open"])
    gate1, g2_fut, g2_opt = g1_t > 2, fut["mean"] > 0, opt["mean"] > 0
    passed = gate1 and g2_fut and g2_opt

    # real prices: the headline real figures
    def real_pair(col, src=None):
        G = R if src is None else R[R["src"] == src]
        f = G[(G["kind"] == FALL) & G[col].notna()]
        r = G[(G["kind"] == RISE) & G[col].notna()]
        return f, r
    rf_first, rr_first = real_pair("real_rs_first")
    rf_16, rr_16 = real_pair("real_rs_0916", "minute chains")
    real_first, real_16 = stats(rf_first["real_rs_first"]), stats(rf_16["real_rs_0916"])
    mod_same = float(rf_first["mod_rs_first"].mean())

    # sizing
    fut_margin = MARGIN_PCT / 100 * test["fut_value"].mean()
    opt_prem = float((test["opt_p"] * test["units"]).mean())
    rec_fall = K[K["kind"] == FALL].sort_values("t")
    sz_fut = size_on_capital(ft["fut_rs_open"].to_numpy(), fut_margin, rec_fall["fut_rs_open"].to_numpy())
    sz_opt = size_on_capital(ft["opt_rs_open"].to_numpy(), opt_prem, rec_fall["opt_rs_open"].to_numpy())
    rfs = rf_first.sort_values("t")
    real_prem = float((rfs["p_in"] * rfs["units"]).mean())
    sz_real = size_on_capital(rfs["real_rs_first"].to_numpy(), real_prem)
    pm = lambda mean, lots: mean * per_month * lots

    # extras
    carry = float((0.065 * ft["cal_days"] / 365 * ft["fut_value"]).mean())
    lh = last_hour_check(K)
    m16 = stats(ft["opt_rs_0916"])
    okR = R[R["real_rs_first"].notna()].copy()
    okR["share"] = okR["p_in"] / okR["c1529_t"] * 100
    okR["beyond"] = (okR["x_first"] - okR["p_in"] - DELTA * okR["pts_open"]) / okR["p_in"] * 100
    beyond = okR.groupby("ntype")["beyond"].median()
    flat = okR[(okR["ntype"] == "ordinary") & ((okR["pts_open"] / okR["c1529_t"]).abs() < 0.001)]
    flat_med = float(((flat["x_first"] / flat["p_in"] - 1) * 100).median())
    ratio = real_first["mean"] / mod_same if mod_same > 0 else np.nan
    share_f = {h: (K[K["half"] == h]["kind"] == FALL).mean() * 100 for h in ("TRAIN", "TEST")}
    share_r = {h: (K[K["half"] == h]["kind"] == RISE).mean() * 100 for h in ("TRAIN", "TEST")}

    title = ("Step 55 - does late-day selling reverse overnight? Buy at 15:29 after a 15:00-15:15 fall, sell next morning, "
             "against rise days")
    rep = Report("55_late_selling_overnight", title, a.save)
    ans = "YES" if passed else "NO"
    L_f, L_o = sz_fut["risk_lots"], sz_opt["risk_lots"]
    head = [f"Does late-day selling reverse overnight, and does buying it make money after cost? {ans}.",
            textwrap.fill(
                f"Futures: about Rs {pm(fut['mean'], L_f):+,.0f} a month on the test capital at the risk-managed {L_f} "
                f"lot{'s' if L_f != 1 else ''}, worst losing run (drawdown: the deepest fall of the running total) "
                f"Rs {sz_fut['risk_dd']:,.0f} ({sz_fut['risk_dd_pct']:.0f}% of capital). The bought call: "
                f"Rs {pm(opt['mean'], L_o):+,.0f} a month at {L_o} lots in the graded model (worst run "
                f"Rs {sz_opt['risk_dd']:,.0f}, {sz_opt['risk_dd_pct']:.0f}%), but on real prices only "
                f"Rs {pm(real_first['mean'], sz_real['risk_lots']):+,.0f} at {sz_real['risk_lots']} lots (worst run "
                f"Rs {sz_real['risk_dd']:,.0f}, {sz_real['risk_dd_pct']:.0f}%).", WRAP),
            "",
            "Every term is explained in plain words in GLOSSARY.md.",
            ""]
    paras = [
        "What was tested. When NIFTY fell more than 0.1% between 15:00 and 15:15, when brokers close their clients' "
        "intraday positions (row 54's explanation of row 51's selling pattern), buy at the 15:29 close and sell at the next "
        "morning's open. If forced selling pushed the close down, the morning should give it back. The control is the same "
        "purchase after a rise of the same size.",
        f"What happened. On the test years (2020 to May 2026, the half the verdict is read on) the trade after a fall gained "
        f"{g1_d:.3f}% more by the next open than after a rise, about {g1_pts:.1f} index points. That is {g1_t:.2f} luck-wobbles "
        f"(how many times bigger the gap is than chance alone moves it); the gate needs 2, so it fails. The train years "
        f"(2015-2019, the earlier half) lean the same way at {gT_t:.2f}.",
        f"What it means. As futures the fall-day trade made Rs {fut['mean']:+,.0f} a lot after cost ({fut_pct['t']:.2f} "
        f"luck-wobbles), an upper bound, since nobody can trade the index's opening auction; any ordinary night already earns "
        f"about {every['mean'] / fut_pct['mean'] * 100:.0f}% of that return. "
        f"The bought call, modelled with row 50's decay, made Rs {opt['mean']:+,.0f}; on the {real_first['n']} fall nights with "
        f"real option prices it made Rs {real_first['mean']:+,.0f} ({real_first['t']:.2f} luck-wobbles), within luck.",
    ]
    rep.headline = "\n".join(head) + "\n" + "\n\n".join(textwrap.fill(p_, WRAP) for p_ in paras)
    for p_ in paras:
        if len(textwrap.wrap(p_, WRAP)) > 4:
            print(f"[style] headline paragraph over 4 lines: {p_[:60]}")

    rep.h("The rule, frozen in this file's header before the run", 2)
    block = "ROADMAP ROW 55" + __doc__.split("ROADMAP ROW 55", 1)[1].split("\nRun:")[0]
    rep.text("```\n" + block.rstrip() + "\n```")
    say(rep, "Added after the first run, never part of the grade: the 'every night' rows, the year table, the comparison of "
             "the model with real prices by kind of night, the futures carry estimate, row 50's last-hour split on these "
             "nights, and the real-price rows of the sizing table. The rule, the split and the gate were not changed.")
    say(rep, "Changed after the first run, on the coordinator's instruction (see AMENDED above): the option spread is row 62's "
             "measured one instead of the assumed Rs 0.50 a side. At Rs 0.50 every option figure was about Rs 30 to 60 a trade lower, "
             "and no verdict changed.")

    # ------------------------------------------------------------------ the nights
    rep.h("The nights", 2)
    columns(rep, "One row is one half of the record. A night is a day and the next trading day in the minute file.",
            [("nights in the file", "every pair of back-to-back dates; a count"),
             ("dropped: touches a day that is not clean", "the day or the next day has fewer than 300 one-minute bars "
              "(Muhurat evenings, the one-hour Diwali sessions; two Saturday test sessions; the 2021-02-24 outage; the file's "
              "last, partial day); a count"),
             ("dropped: a needed bar is missing", "no 15:00, 15:15 or 15:29 bar on the day, or no 09:15 or 09:30 bar next "
              "morning; a count"),
             ("fall days", "kept nights when the index fell more than 0.1% from the 15:00 close to the 15:15 close; a count"),
             ("rise days", "kept nights when it rose more than 0.1%, the control; a count"),
             ("neither", "kept nights with a smaller move, when the rule does not trade; a count")])
    cnt = []
    for half in ("TRAIN", "TEST"):
        H = N[N["half"] == half]
        cnt.append({"half": half, "nights in the file": f"{len(H):,}",
                    "dropped: touches a day that is not clean": f"{(H['dropped'] == 'touches a day that is not clean').sum():,}",
                    "dropped: a needed bar is missing": f"{(H['dropped'] == 'a needed bar is missing').sum():,}",
                    "fall days": f"{(H['kind'] == FALL).sum():,}", "rise days": f"{(H['kind'] == RISE).sum():,}",
                    "neither": f"{(H['kind'] == 'neither').sum():,}"})
    table(rep, pd.DataFrame(cnt).set_index("half"))
    nd = int((N["dropped"] != "").sum())
    say(rep, f"What this table says: fall days are {share_f['TRAIN']:.0f}% of kept nights on the train years and "
             f"{share_f['TEST']:.0f}% on the test years, rise days {share_r['TRAIN']:.0f}% and {share_r['TEST']:.0f}%; "
             f"{nd} of {len(N):,} nights were dropped.")

    # ------------------------------------------------------------------ what the index did
    rep.h("What the index did", 2)
    columns(rep, "One row is one kind of day in one half; each cell is the index's average move in points over one stretch "
                 "of time on those nights. These are moves of the index, not trade profits.",
            [("nights", "a count"),
             ("15:00 to 15:15, points", "the move that picks the day, the signal; index points"),
             ("15:15 to 15:29, points", "the move after the signal and before the purchase; index points"),
             ("15:29 to the next open, points", "the overnight move the trade holds to exit 1; index points"),
             ("15:29 to the next 09:30 close, points", "the same to exit 2; index points")])
    pts = []
    for half in ("TRAIN", "TEST"):
        H = K[K["half"] == half]
        for kind, lab in ((FALL, "fall days"), (RISE, "rise days"), ("neither", "neither")):
            g = H[H["kind"] == kind]
            pts.append({"half and days": f"{half}, {lab}", "nights": f"{len(g):,}",
                        "15:00 to 15:15, points": f_pts(g["pts_sig"].mean()),
                        "15:15 to 15:29, points": f_pts(g["pts_1529"].mean()),
                        "15:29 to the next open, points": f_pts(g["pts_open"].mean()),
                        "15:29 to the next 09:30 close, points": f_pts(g["pts_0930"].mean())})
    table(rep, pd.DataFrame(pts).set_index("half and days"))
    nt = test[test["kind"] == "neither"]
    say(rep, f"What this table says: on the test years the index rose {ft['pts_open'].mean():.1f} points overnight after a "
             f"fall and {rt['pts_open'].mean():.1f} after a rise, against {nt['pts_open'].mean():.1f} on the other nights, so "
             f"a fall day sits only a little above an ordinary night and a rise day below it.")
    say(rep, f"Worth noticing: after the 15:00-15:15 fall the index did not keep falling into the close. It moved "
             f"{ft['pts_1529'].mean():+.1f} points from 15:15 to 15:29 on the test years and {tr_f['pts_1529'].mean():+.1f} "
             f"on the train years, so the purchase at 15:29 is not made at a pushed-down price.")

    # ------------------------------------------------------------------ the gate and futures
    rep.h("The gate, and the money as index futures", 2)
    columns(rep, "One row is one kind of day (fall days, rise days, the gap between them, which is the gate, or every "
                 "night for reference), in one half, at one exit, for the long trade as one NIFTY futures lot priced on the index.",
            [("nights", "a count"),
             ("after cost, % of contract value", "average profit per trade after the futures round trip, which is 0.057% "
              "of the contract value (the index times the lot's units); percent"),
             ("after cost, Rs a lot", "the same in rupees for one lot, 75 units before 2026 and 65 from January 2026; rupees"),
             ("luck-wobbles", "the percent average divided by its luck-wobble, the amount chance alone moves it (the "
              "t-stat); above 2 is rarely luck. On a 'fall minus rise' row it is Welch's version, for a gap between two "
              "groups, and it is the same before and after cost; a number"),
             ("nights that made money", "nights with a profit after cost, out of all; a count and percent")])
    rows = []
    for half in ("TRAIN", "TEST"):
        H = K[K["half"] == half]
        f, r = H[H["kind"] == FALL], H[H["kind"] == RISE]
        for x, xl in (("open", "next open"), ("0930", "next 09:30 close")):
            for lab, g in (("fall days", f), ("rise days", r)):
                st = stats(g[f"fut_pct_{x}"])
                rows.append({"half, exit, days": f"{half}, {xl}, {lab}", "nights": f"{len(g):,}",
                             "after cost, % of contract value": f_pct(st["mean"]),
                             "after cost, Rs a lot": f_rs(g[f"fut_rs_{x}"].mean()), "luck-wobbles": f_t(st["t"]),
                             "nights that made money": of((g[f"fut_rs_{x}"] > 0).sum(), len(g))})
            dd, tt = welch(f[f"ret_{x}"], r[f"ret_{x}"])
            rows.append({"half, exit, days": f"{half}, {xl}, fall minus rise", "nights": "",
                         "after cost, % of contract value": f_pct(dd),
                         "after cost, Rs a lot": f_rs(f[f"fut_rs_{x}"].mean() - r[f"fut_rs_{x}"].mean()),
                         "luck-wobbles": f_t(tt), "nights that made money": ""})
            st = stats(H[f"fut_pct_{x}"])
            rows.append({"half, exit, days": f"{half}, {xl}, every night", "nights": f"{len(H):,}",
                         "after cost, % of contract value": f_pct(st["mean"]),
                         "after cost, Rs a lot": f_rs(H[f"fut_rs_{x}"].mean()), "luck-wobbles": f_t(st["t"]),
                         "nights that made money": of((H[f"fut_rs_{x}"] > 0).sum(), len(H))})
    table(rep, pd.DataFrame(rows).set_index("half, exit, days"))
    say(rep, f"What this table says: on the test years the trade after a fall beat the trade after a rise by {g1_d:+.3f}% "
             f"at the next open, {g1_t:.2f} luck-wobbles, short of the 2 the gate needs; at 09:30 by {g9_d:+.3f}% "
             f"({g9_t:.2f}).")
    say(rep, f"Worth noticing: buying on every night made {every['mean']:+.3f}% after cost on the test years ({every['t']:.2f} "
             f"luck-wobbles), about {every['mean'] / fut_pct['mean'] * 100:.0f}% of the {fut_pct['mean']:+.3f}% after a fall. "
             f"That part is the ordinary overnight rise rows 4 and 27 measured; the extra after a fall, measured against a "
             f"rise, is the gap the gate finds within luck.")
    say(rep, f"Two limits on these futures figures. The index's 09:15 open is computed from the stocks' pre-open auction; "
             f"nobody can trade it, and the futures open differs, so the next-open exit is an upper bound. A futures price also "
             f"carries interest that a long holder gives up overnight: at row 17's 6.5% a year that is about Rs {carry:,.0f} a "
             f"lot a fall-day trade on the test years, not charged here because costs.py does not hold it.")

    # ------------------------------------------------------------------ year by year
    rep.h("Year by year on the test years", 2)
    columns(rep, "One row is one calendar year of the test half, at exit 1, the next open.",
            [("fall nights", "fall days that year; a count"),
             ("rise nights", "rise days that year; a count"),
             ("fall minus rise, points", "how much more the index rose overnight after a fall than after a rise; index points"),
             ("luck-wobbles", "Welch's t of that gap, on returns in percent; a number"),
             ("futures after a fall, Rs a lot after cost", "the fall-day trade's average profit that year; rupees")])
    yrows = []
    for y, H in test.groupby(test["t"].dt.year):
        f, r = H[H["kind"] == FALL], H[H["kind"] == RISE]
        _, tt = welch(f["ret_open"], r["ret_open"])
        yrows.append({"year": str(y), "fall nights": f"{len(f)}", "rise nights": f"{len(r)}",
                      "fall minus rise, points": f_pts(f["pts_open"].mean() - r["pts_open"].mean()), "luck-wobbles": f_t(tt),
                      "futures after a fall, Rs a lot after cost": f_rs(f["fut_rs_open"].mean())})
    Y = pd.DataFrame(yrows).set_index("year")
    table(rep, Y)
    npos = int((Y["fall minus rise, points"].str.startswith("+")).sum())
    nloss = int((Y["futures after a fall, Rs a lot after cost"].str.startswith("-")).sum())
    say(rep, f"What this table says: the gap is positive in {npos} of {len(Y)} years and never reaches 2 luck-wobbles in any "
             f"single year; the fall-day futures trade lost money in {nloss} of {len(Y)} years.")
    top = ft.nlargest(5, "ret_open")
    n20 = int((top["t"].dt.year == 2020).sum())
    say(rep, f"Worth noticing: {'all five' if n20 == 5 else f'{n20} of the five'} best fall-day nights of the test years came in "
             f"the 2020 crash and rebound" + (f", between {top['t'].min():%d %B} and {top['t'].max():%d %B %Y}." if n20 == 5 else "."))

    # ------------------------------------------------------------------ the modelled call
    rep.h("The money as a bought at-the-money call, modelled with row 50's decay (graded)", 2)
    say(rep, f"How the model prices the call. At 15:29 the at-the-money call (the strike nearest the index) costs "
             f"{s * 100:.3f}% of the index, the median real price on {len(share):,} test nights. Next morning it is worth that "
             f"price plus half the index move (delta, how far the option moves per index point, 0.5) plus row 50's decay: +0.9% "
             f"of its price by the first trade, -2.3% by 09:30, never below zero. Cost: The discount broker's bill plus row 62's measured "
             f"spread (Rs 0.50 a unit in the 09:15 minute, Rs 0.10 at 15:29 and 09:30 on ordinary days).")
    columns(rep, "One row is one kind of day (or the gap between fall and rise days), in one half, at one exit, for one "
                 "bought call priced by the model.",
            [("nights", "a count"),
             ("after cost, Rs a lot", "average profit per trade after cost for one lot; rupees"),
             ("luck-wobbles", "the t-stat of that average; on a 'fall minus rise' row, Welch's t of the gap; a number"),
             ("nights that made money", "nights with a profit after cost, out of all; a count and percent"),
             ("half-spread that erases it, Rs", "the bid-ask half-spread (half the gap between the best price to buy and "
              "the best price to sell), per unit on each side, at which the average would be zero; rupees (fall-day rows only)")])
    rows = []
    for half in ("TRAIN", "TEST"):
        H = K[K["half"] == half]
        f, r = H[H["kind"] == FALL], H[H["kind"] == RISE]
        for x, xl in (("open", "next open"), ("0930", "next 09:30 close")):
            for lab, g in (("fall days", f), ("rise days", r), ("every night", H)):
                st = stats(g[f"opt_rs_{x}"])
                be = (f"{breakeven_half_spread(g[f'opt_rs_{x}'], g[f'opt_spread_{x}'], g['units']):.2f}"
                      if lab == "fall days" else "")
                rows.append({"half, exit, days": f"{half}, {xl}, {lab}", "nights": f"{len(g):,}",
                             "after cost, Rs a lot": f_rs(st["mean"]), "luck-wobbles": f_t(st["t"]),
                             "nights that made money": of(st["win"], st["n"]), "half-spread that erases it, Rs": be})
                if lab == "rise days":
                    dr, tr = welch(f[f"opt_rs_{x}"], r[f"opt_rs_{x}"])
                    rows.append({"half, exit, days": f"{half}, {xl}, fall minus rise", "nights": "",
                                 "after cost, Rs a lot": f_rs(dr), "luck-wobbles": f_t(tr), "nights that made money": "",
                                 "half-spread that erases it, Rs": ""})
    table(rep, pd.DataFrame(rows).set_index("half, exit, days"))
    d_o, t_o = welch(ft["opt_rs_open"], rt["opt_rs_open"])
    ev_o = stats(test["opt_rs_open"])
    say(rep, f"What this table says: in the model the call makes money after a fall (Rs {opt['mean']:+,.0f} a trade on the "
             f"test years, {opt['t']:.2f} luck-wobbles), after a rise and on every night alike (Rs {ev_o['mean']:+,.0f}); the "
             f"gap between fall and rise days is Rs {d_o:+,.0f} at {t_o:.2f} luck-wobbles.")
    say(rep, f"Which price the model sells at: the morning's first trade, through row 50's first-trade figure, so it carries the "
             f"first trade's richness that rows 50 and 57 found. At row 50's figure for a minute later (3.9% below the 15:29 "
             f"price) the model makes Rs {m16['mean']:+,.0f} a fall-day trade on the test years ({m16['t']:.2f} luck-wobbles).")

    # ------------------------------------------------------------------ real prices
    rep.h("Sensitivity, never the grade: the same call on real option prices (test years)", 2)
    why = R[R["why"] != ""].groupby("why").size()
    say(rep, "The real at-the-money call of the nearest weekly expiry is bought at its 15:29 trade and sold next morning, "
             "one lot, at the same cost. Minute chains cover 2020-01 to 2024-10 and skip nights that start on an expiry day "
             "(that day's file has no next-week contract); NSE's daily file covers 2024-11 to 2026-05, at the first trade only.")
    say(rep, "The spread charged on every option trade in this report is row 62's measured one (costs.option_half_spread): "
             "Rs 0.50 a unit in the unquoted 09:15 minute, Rs 0.125 from 09:16, Rs 0.10 on ordinary days from 09:20 and "
             "Rs 0.075 to 0.025 near expiry, on each side at the minute of the trade.")
    columns(rep, "One row is one exit, on the test nights that have real prices for it.",
            [("fall nights", "fall days with a real price; a count"),
             ("fall: Rs a lot after cost", "average profit per trade after a fall; rupees"),
             ("fall: luck-wobbles", "the t-stat of that average; a number"),
             ("fall: the model on the same nights, Rs", "what the graded model says for exactly those nights; rupees"),
             ("rise nights", "rise days with a real price; a count"),
             ("rise: Rs a lot after cost", "average profit per trade after a rise; rupees"),
             ("rise: luck-wobbles", "the t-stat of that average; a number"),
             ("fall: half-spread that erases it, Rs", "the half-spread per unit on each side at which the fall-day average "
              "would be zero; rupees"),
             ("fall minus rise, Rs", "the gap between the two averages; rupees"),
             ("fall minus rise, luck-wobbles", "Welch's t of that gap; a number")])
    rows = []
    for x, xl, src in (("first", "first trade, 2020-01 to 2026-05", None),
                       ("first", "first trade, 2020-01 to 2024-10", "minute chains"),
                       ("0916", "first trade from 09:16, 2020-01 to 2024-10", "minute chains"),
                       ("0930", "09:30 close, 2020-01 to 2024-10", "minute chains")):
        f, r = real_pair(f"real_rs_{x}", src)
        dr, tr = welch(f[f"real_rs_{x}"], r[f"real_rs_{x}"])
        sf, sr = stats(f[f"real_rs_{x}"]), stats(r[f"real_rs_{x}"])
        be = breakeven_half_spread(f[f"real_rs_{x}"], f[f"real_spread_{x}"], f["units"])
        rows.append({"sold at": xl, "fall nights": f"{sf['n']:,}", "fall: Rs a lot after cost": f_rs(sf["mean"]),
                     "fall: luck-wobbles": f_t(sf["t"]), "fall: the model on the same nights, Rs": f_rs(f[f"mod_rs_{x}"].mean()),
                     "rise nights": f"{sr['n']:,}", "rise: Rs a lot after cost": f_rs(sr["mean"]),
                     "rise: luck-wobbles": f_t(sr["t"]), "fall: half-spread that erases it, Rs": f"{be:.2f}",
                     "fall minus rise, Rs": f_rs(dr), "fall minus rise, luck-wobbles": f_t(tr)})
    table(rep, pd.DataFrame(rows).set_index("sold at"))
    say(rep, f"What this table says: on real prices the fall-day call made Rs {real_first['mean']:+,.0f} a trade at the first "
             f"trade ({real_first['t']:.2f} luck-wobbles) where the model says Rs {mod_same:+,.0f} for the same nights; sold "
             f"from 09:16 it made Rs {real_16['mean']:+,.0f} ({real_16['t']:.2f}).")
    rk = stats(rf_first.loc[rf_first["src"] == "minute chains", "real_rs_first"])
    rp = stats(rf_first.loc[rf_first["src"] == "NSE daily file", "real_rs_first"])
    say(rep, f"Worth noticing: on the minute-chain years alone the first-trade sale cleared 2 luck-wobbles (Rs {rk['mean']:+,.0f}, "
             f"{rk['t']:.2f}), but that is the rich first trade: a minute later the same nights made Rs {real_16['mean']:+,.0f} "
             f"({real_16['t']:.2f}), and the {rp['n']} fall nights from 2024-11 on, at the first trade, made Rs {rp['mean']:+,.0f}.")
    nskip = int(why.get("starts on the contract's last day: no next-week contract in the file", 0))
    say(rep, f"Which price: the literal exit is the first trade, NSE's official open, which rows 50 and 57 found 4-14% richer "
             f"than a minute later, flattering anyone who sells at the open, as this buyer does; the realistic exit is the first "
             f"trade from 09:16. Kept test nights without a price: {int(why.sum()):,} of {len(R):,}, {nskip:,} of them starting "
             f"on an expiry day.")

    # ------------------------------------------------------------------ why the model is kind
    rep.h("Why the model is too kind", 2)
    columns(rep, "One row is one kind of night on the test years, over every kept night with a real price (fall days, "
                 "rise days and the rest).",
            [("nights", "a count"),
             ("real 15:29 price, % of the index", f"the median at-the-money call price at 15:29; percent. The model uses "
              f"{s * 100:.3f}% on every night"),
             ("real change beyond half the index move, % of its price", "by the first trade next morning, the median of "
              "(price change minus half the index move) over the 15:29 price; the model puts it at +0.9% on every night; percent"),
             ("real, Rs a lot after cost", "average profit of buying the call that night and selling at the first trade; rupees"),
             ("the model, Rs a lot after cost", "the model on the same nights; rupees")])
    rows = []
    for nt_ in ("ordinary", "weekend or holiday", "into expiry", "all"):
        g = okR if nt_ == "all" else okR[okR["ntype"] == nt_]
        rows.append({"kind of night": nt_, "nights": f"{len(g):,}", "real 15:29 price, % of the index": f"{g['share'].median():.3f}",
                     "real change beyond half the index move, % of its price": f"{g['beyond'].median():+.1f}",
                     "real, Rs a lot after cost": f_rs(g["real_rs_first"].mean()),
                     "the model, Rs a lot after cost": f_rs(g["mod_rs_first"].mean())})
    table(rep, pd.DataFrame(rows).set_index("kind of night"))
    say(rep, f"What this table says: by the first trade the real call lost about {abs(beyond.get('ordinary', np.nan)):.0f}% of "
             f"its price beyond half the index move on ordinary nights and {abs(beyond.get('into expiry', np.nan)):.0f}% into an "
             f"expiry day, where row 50's straddle figure, applied to the call, has it gaining 0.9%; the model overstates every "
             f"kind of night.")
    say(rep, f"Worth noticing: row 50's +0.9% was measured on the straddle (a call and a put together) on 2024-26 nights "
             f"the index opened flat. On the {len(flat)} ordinary test nights that opened within 0.1% of 15:29, the real call's "
             f"first trade was a median {abs(flat_med):.1f}% {'below' if flat_med < 0 else 'above'} its 15:29 price; it loses "
             f"more on nights the index moves, which a fixed half-point per index point leaves out.")

    # ------------------------------------------------------------------ row 50 context
    rep.h("What row 50 found, and whether row 55 agrees", 2)
    say(rep, f"Row 50, finished after this row was registered, found that the index tends to keep going overnight the way the "
             f"last hour went (the 15:29 close against the 14:29 close), about 10 points a night: the opposite of a reversal. "
             + (f"Row 55 does not agree in direction: after a 15:00-15:15 fall the next open was {g1_pts:.1f} points higher "
                f"than after a rise on the test years, a lean toward reversal. But at {g1_t:.2f} luck-wobbles it does not "
                f"overturn row 50 either." if g1_pts > 0 else
                f"Row 55 agrees: after a 15:00-15:15 fall the next open was {abs(g1_pts):.1f} points lower than after a rise "
                f"on the test years ({g1_t:.2f} luck-wobbles)."))
    say(rep, f"Added after the run, never the grade: on these same nights, a down last hour was followed by a next open "
             f"{lh['TEST']['pts']:.1f} points lower than an up last hour on the test years ({lh['TEST']['t']:.2f} luck-wobbles); "
             f"on the train years it opened {abs(lh['TRAIN']['pts']):.1f} points {'higher' if lh['TRAIN']['pts'] < 0 else 'lower'} "
             f"({abs(lh['TRAIN']['t']):.2f} luck-wobbles). So row 50's continuation shows on the test years here too, while the "
             f"15-minute window inside that hour leans the other way, within luck; {lh['TEST']['fall_dn'] * 100:.0f}% of test "
             f"fall days also had a down last hour.")

    # ------------------------------------------------------------------ sizing
    rep.h("What this is worth on the test capital", 2)
    columns(rep, "One row is one position size on the test capital for the fall-day trade sold at the next open, for one version "
                 "of the trade (the last two rows are the real-price sensitivity, never the grade).",
            [("lots", "risk-managed is the most whole lots whose worst losing run since 2015 (since 2020 for the real-price "
              "rows) stays at or under 20% of capital; all-in is the most the margin (futures, 13% of the contract value) "
              "or the premium (a bought call) allows; a count"),
             ("margin or premium needed, Rs", "what the position ties up; rupees"),
             ("profit per month, Rs", "the test years' average month at that size, from the average trade and "
              f"{per_month:.1f} fall-day trades a month; rupees"),
             ("worst losing run, Rs", "the deepest fall of the running total at that size; rupees"),
             ("worst losing run, % of capital", "the same as a share of the test capital; percent")])
    srows = []
    for lab, sz, mean in (("futures", sz_fut, fut["mean"]), ("bought call, the model", sz_opt, opt["mean"]),
                          ("bought call, real prices (sensitivity)", sz_real, real_first["mean"])):
        for size, L in (("risk-managed", sz["risk_lots"]), ("all-in", sz["all_in_lots"])):
            srows.append({"size": f"{lab}, {size}", "lots": f"{L}", "margin or premium needed, Rs": f"{sz['margin_per_lot'] * L:,.0f}",
                          "profit per month, Rs": f_rs(pm(mean, L)), "worst losing run, Rs": f"-{sz['dd_per_lot'] * L:,.0f}",
                          "worst losing run, % of capital": f"{sz['dd_per_lot'] * L / CAPITAL * 100:.0f}"})
    table(rep, pd.DataFrame(srows).set_index("size"))
    say(rep, f"What this table says: at {L_f} futures lot{'s' if L_f != 1 else ''} the trade makes about Rs "
             f"{pm(fut['mean'], L_f):+,.0f} a month with a worst run of Rs {sz_fut['risk_dd']:,.0f}; the model's "
             f"Rs {pm(opt['mean'], L_o):+,.0f} at {L_o} call lots shrinks to Rs {pm(real_first['mean'], sz_real['risk_lots']):+,.0f} "
             f"at {sz_real['risk_lots']} lots on real prices, sold at the rich first trade.")

    # ------------------------------------------------------------------ verdict
    rep.h("Verdict", 2)
    say(rep, f"Gate 1 asked whether, on the test years, the trade after a fall gained more by the next open than the same "
             f"trade after a rise, by more than 2 luck-wobbles. It gained {g1_d:+.3f}% more, about {g1_pts:.1f} points, at "
             f"{g1_t:.2f} luck-wobbles, so it {'passes' if gate1 else 'fails'}.")
    say(rep, f"Gate 2 asked whether the fall-day trade made money after cost. As futures it made Rs {fut['mean']:+,.0f} a lot "
             f"a trade ({fut_pct['t']:.2f} luck-wobbles) and as the modelled call Rs {opt['mean']:+,.0f} ({opt['t']:.2f}), so it "
             f"{'passes' if g2_fut and g2_opt else 'fails'} "
             f"for {'both' if g2_fut and g2_opt else 'at least one'}; a pass needs both gates.")
    rk_t = stats(rf_first.loc[rf_first["src"] == "minute chains", "real_rs_first"])["t"]
    say(rep, f"{'PASS' if passed else 'FAIL'}. The futures version and the call version both "
             f"{'pass' if passed else 'fail on gate 1'}. On real prices over 2020-26 the fall-day call's profit is within luck "
             f"({real_first['t']:.2f} luck-wobbles at the first trade), and so is its gap to rise days; on the 2020-24 minute "
             f"chains alone it reaches {rk_t:.2f} at the rich first trade but {real_16['t']:.2f} a minute later.")

    # ------------------------------------------------------------------ takeaways
    rep.h("The three things to take away", 2)
    say(rep, f"1. {'PASS' if passed else 'FAIL'}. A fall from 15:00 to 15:15 is followed by a slightly better night than a "
             f"rise, about {g1_pts:.1f} points on the test years, but at {g1_t:.2f} luck-wobbles chance could produce that. "
             f"Forced selling at the close does not measurably reverse overnight; the data neither show it nor rule it out.")
    say(rep, f"2. Part of the money is the ordinary overnight rise: buying every night made {every['mean']:+.3f}% after cost, "
             f"about {every['mean'] / fut_pct['mean'] * 100:.0f}% of the {fut_pct['mean']:+.3f}% after a fall, and the extra after "
             f"a fall is within luck. After the fall the index did not sink further into the close "
             f"({ft['pts_1529'].mean():+.1f} points from 15:15 to 15:29).")
    say(rep, f"3. Row 50's decay, applied to a call, is far too kind: a real call loses about "
             f"{abs(beyond.get('ordinary', np.nan)):.0f}% of its price overnight beyond the index move, not a gain of 0.9%. On "
             f"real prices the fall-day call made Rs {real_first['mean']:+,.0f} a lot a trade at the first trade, "
             f"{fraction_of(ratio, 'the model figure')} for the same nights, within luck.")
    rep.save()


if __name__ == "__main__":
    main()
