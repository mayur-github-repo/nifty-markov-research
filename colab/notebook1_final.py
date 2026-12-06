# ===== FINAL, corrected 2026-09-18 (see colab/notebook1_review.md) =====
#
# WHAT THIS CELL DOES, IN ONE PARAGRAPH
# ------------------------------------
# The trade you described: mark the 09:15-10:15 high and low; when price is inside that range
# after 10:15, enter; aim for a tiny target (5 points) with a much wider stop (2x, 3x, 5x, 10x
# the target); "the target will always be achieved, maybe we just need a bigger stop".
# This cell tests exactly that, long and short, for targets 5/10/20/30 points and stops 2x/3x/
# 5x/10x, with a 15:15 time stop, and charges the real the discount broker NIFTY-futures round trip on every
# trade. It prints, for every row, the win rate you REALISED next to the win rate you NEEDED.
# Nothing here looks at the future: the range is built only from bars up to 10:15, the entry is
# a bar's close, and the exit search starts on the NEXT bar.
#
# FIVE WORDS YOU NEED BEFORE READING THE TABLE (plain English)
# -----------------------------------------------------------
# in-sample (IS) / TRAIN   The years the rule was designed and tuned on (here 2015-2019). Any number
#                          measured here is flattering, because the rule was chosen while looking at
#                          this data. Think "the exam the student wrote the questions for".
# out-of-sample (OOS) / TEST  Years the rule never saw while it was being designed (here 2020 onward).
#                          Only these numbers count as evidence. Think "the exam set by someone else".
# t-stat                   The average profit divided by its "luck wobble" (the amount the average
#                          would move if you re-ran history with different luck). It tells you how many
#                          wobbles the average is away from zero. Above +2: hard to get by luck alone,
#                          probably real. Between -2 and +2: indistinguishable from nothing. Below -2:
#                          you are LOSING money, and you can be confident about it.
# win rate after cost      The share of trades that ended with more rupees than they started with, AFTER
#                          paying brokerage, STT, exchange charges, stamp duty and GST. A trade that hit
#                          its 5-point target but paid 13 points of charges is a LOSS here, not a win.
# drawdown                 The largest fall from a running-total peak to a later trough. It is the worst
#                          stretch you would have had to sit through with this rule. "Worst drawdown
#                          Rs 3,00,000" means at some point you were three lakh below your best-ever total.
# break-even win rate      The win rate you would NEED just to end flat. Before cost it is
#                          stop / (target + stop): a 5-point target with a 10-point stop needs 66.7%.
#                          After cost you pay c points win or lose, so it is (stop + c) / (target + stop).
#                          If this is above 100% the trade cannot break even at ANY win rate.
#
# WHAT CHANGED FROM YOUR NOTEBOOK (the three edits in the review, plus the ones needed to run it)
# ---------------------------------------------------------------------------------------------
#  1. The 09:15-10:15 range and the entry inside it now exist (no cell in the notebook built them).
#  2. Target and stop are in INDEX POINTS, not percent, and the stop is 2-10x the target, not half.
#  3. Cost is charged on every trade, and the break-even win rate is printed beside the realised one.
#  4. Days are filtered the way the rest of the project does it: 09:15-15:30 only, >= 300 bars a day.
#  5. A bar that touches both target and stop counts as the STOP (your own rule from cell 17, point 7).
#  6. No exit is ever taken on the entry bar itself (your cells 21/26/29 already got this right).
#
# HOW TO READ THE RUPEE COLUMNS
# 'profit per trade Rs per lot' is the after-cost average in rupees for ONE lot (75 units).
# 'total Rs on the test capital @13% margin' assumes you put the full the test capital to work on EVERY trade (as many
# lots as 13% margin allows at that day's price) and keep doing so even while losing, with no compounding.
# It is a scale for the rest of the row, not a forecast of an account: a losing rule shows a total far
# below -the test capital because the rule is assumed to be re-funded every day.

import os
import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------- settings
DATA_DIR = os.environ.get('NIFTY_DATA_DIR', 'data')   # folder with the Kaggle minute files; on Colab e.g. '/content/drive/MyDrive/nifty'
DATA_PATH = os.path.join(DATA_DIR, 'NIFTY 50_minute.csv')
DATA_PATH = os.environ.get('NIFTY_MINUTE_CSV', DATA_PATH)   # or set this env var; used for the local test run

RANGE_START, RANGE_END = '09:15', '10:15'     # the opening range, both ends inclusive
TIME_STOP = '15:15'                           # flat at the close of the 15:15 bar, no matter what
TARGETS_PTS = [5, 10, 20, 30]                 # index points in your favour
STOP_MULTIPLES = [2, 3, 5, 10]                # stop = multiple x target, against you
SIDES = {'short': -1, 'long': +1}             # short = proxy for buying a put; long = the control
TRAIN_END = '2019-12-31'                      # TRAIN = up to here (in-sample); TEST = after (out-of-sample)
MIN_BARS_PER_DAY = 300                        # a normal session has 375 one-minute bars; fewer = outage day
LOT = 75                                      # NIFTY futures lot size (current); change if NSE changes it
CAPITAL_RS = 1_000_000                        # The test capital
MARGIN_FRAC = 0.13                            # 13% of contract value blocked as margin

# ----------------------------------------------------------------------------- cost (copied from costs.py)
# Copied verbatim from simple-MC/costs.py, verified 2026-09-17 against zerodha.com/charges and the NSE
# levies page (NSE circular FA64232 for the 1 Apr 2026 STT change). Colab does not have costs.py, so
# the rates live here. The discount broker = zero brokerage; everything else is statutory and the same at every
# broker. Result: 0.0568% of contract value per round trip, i.e. about 13.3 points at NIFTY 23,400.
# (The review's tables used an older 0.059% figure = 13.8 points; the verdict does not change.)
BROKERAGE = {"discount": 0.0, "shoonya": 0.0, "zerodha": 20.0, "dhan": 20.0}
DEFAULT_BROKER = "discount"


def _gst(*charges):
    return 0.18 * sum(charges)


def futures_round_trip(notional, broker=DEFAULT_BROKER):
    """Rupees to buy and sell one futures position of this contract value."""
    b = BROKERAGE[broker] * 2                       # brokerage, two orders
    stt = 0.0005 * notional                         # STT 0.05% of the SELL side (from 1 Apr 2026)
    txn = 0.0000183 * 2 * notional                  # NSE transaction charge 0.00183%, both sides
    sebi = 0.000001 * 2 * notional                  # SEBI Rs 10 per crore, both sides
    ipft = 0.000001 * 2 * notional                  # IPFT Rs 10 per crore, both sides
    stamp = 0.00002 * notional                      # stamp duty 0.002% on the BUY side
    return b + stt + txn + sebi + ipft + stamp + _gst(b, txn, sebi, ipft)


def cost_in_points(entry_price, lot=LOT):
    """Round-trip cost per lot, expressed in index points, at this entry level."""
    return futures_round_trip(entry_price * lot) / lot


# ----------------------------------------------------------------------------- load and filter
if not os.path.exists(DATA_PATH):
    try:
        from google.colab import drive      # running in Colab: mount Drive first
        drive.mount('/content/drive')
    except ImportError:
        raise FileNotFoundError(f"Data file not found: {DATA_PATH}. Edit DATA_PATH at the top.")

mn = pd.read_csv(DATA_PATH, parse_dates=['date']).set_index('date').sort_index()
mn = mn.between_time('09:15', '15:30')                       # drop stray out-of-hours rows
bars_per_day = mn.groupby(mn.index.normalize()).size()
good_days = bars_per_day.index[bars_per_day >= MIN_BARS_PER_DAY]
mn = mn[mn.index.normalize().isin(good_days)]
print(f"Data: {mn.index.min().date()} to {mn.index.max().date()}, {len(mn):,} one-minute bars, "
      f"{len(good_days):,} full days kept, {int((bars_per_day < MIN_BARS_PER_DAY).sum())} short days dropped")

# ----------------------------------------------------------------------------- one trade a day
range_end_t = pd.Timestamp(RANGE_END).time()
time_stop_t = pd.Timestamp(TIME_STOP).time()

days = []   # one dict per day that produced a trade: entry, and the bars available for the exit
no_trade_days = 0
entry_times = []
for day, g in mn.groupby(mn.index.normalize()):
    t = g.index.time
    rng = g[(t >= pd.Timestamp(RANGE_START).time()) & (t <= range_end_t)]
    if len(rng) < 30:                      # opening hour missing or badly broken: skip the day
        no_trade_days += 1
        continue
    hi, lo = rng['high'].max(), rng['low'].min()          # built ONLY from bars up to 10:15
    after = g[(t > range_end_t) & (t <= time_stop_t)]     # candidate entry and exit bars
    inside = after[(after['close'] >= lo) & (after['close'] <= hi)]
    if inside.empty:                       # price never came back inside the range: no trade
        no_trade_days += 1
        continue
    e_ts = inside.index[0]
    e_pos = after.index.get_loc(e_ts)
    fut = after.iloc[e_pos + 1:]           # exit search starts on the NEXT bar, never the entry bar
    if fut.empty:
        no_trade_days += 1
        continue
    days.append({'date': day, 'entry_time': e_ts, 'entry': float(inside['close'].iloc[0]),
                 'range_hi': hi, 'range_lo': lo,
                 'high': fut['high'].to_numpy(), 'low': fut['low'].to_numpy(),
                 'close': fut['close'].to_numpy(), 'n_bars': len(fut)})
    entry_times.append(e_ts.time())

print(f"Trades: {len(days):,} days produced a trade, {no_trade_days} did not.")
et = pd.Series(entry_times).astype(str).value_counts()
print(f"Entry time: {et.iloc[0] / len(entry_times):.1%} of entries are at {et.index[0]} "
      f"(the first bar after 10:15 is almost always still inside the range)")
widths = pd.Series([d['range_hi'] - d['range_lo'] for d in days])
print(f"Opening-range width: median {widths.median():.1f} points, so a 5-point target is "
      f"{5 / widths.median():.1%} of the range.")


# ----------------------------------------------------------------------------- simulate one config
def simulate(target, stop, side):
    """One trade per day. Returns a DataFrame with one row per trade.
    side = +1 long, -1 short. Target and stop are in index points from the entry close.
    Rule for a bar that touches both levels: the STOP is assumed to have come first."""
    rows = []
    for d in days:
        e = d['entry']
        if side > 0:
            hit_t = d['high'] >= e + target
            hit_s = d['low'] <= e - stop
        else:
            hit_t = d['low'] <= e - target
            hit_s = d['high'] >= e + stop
        it = int(np.argmax(hit_t)) if hit_t.any() else None
        is_ = int(np.argmax(hit_s)) if hit_s.any() else None
        if is_ is not None and (it is None or is_ <= it):     # stop first, or same bar => stop
            gross, outcome, bars = -stop, 'stop', is_ + 1
        elif it is not None:
            gross, outcome, bars = target, 'target', it + 1
        else:                                                  # neither: flat at the 15:15 close
            gross, outcome, bars = side * (d['close'][-1] - e), 'time', d['n_bars']
        c = cost_in_points(e)
        rows.append((d['date'], e, gross, c, gross - c, outcome, bars))
    tr = pd.DataFrame(rows, columns=['date', 'entry', 'gross_pts', 'cost_pts', 'net_pts', 'outcome', 'bars_held'])
    # Fixed-rupee sizing, no compounding: how many lots the test capital buys at 13% margin on THIS entry level.
    # (2015 entries near 8,000 get about 3x the lots of 2024 entries near 24,000; that is what fixed
    # capital does, and it is stated here so the total is not misread.)
    tr['lots'] = np.floor(CAPITAL_RS / (MARGIN_FRAC * tr['entry'] * LOT)).astype(int)
    tr['net_rs'] = tr['net_pts'] * LOT * tr['lots']
    return tr


def summarise(tr, target, stop, side_name, period):
    """One row of the results table, in plain-English columns."""
    n = len(tr)
    if n == 0:
        return None
    net = tr['net_pts']
    mean_cost = tr['cost_pts'].mean()
    se = net.std(ddof=1) / np.sqrt(n) if n > 1 else np.nan
    equity = tr['net_rs'].cumsum()
    drawdown = (equity - equity.cummax()).min()
    return {
        'period': period,
        'side': side_name,
        'target pts': target,
        'stop pts': stop,
        'trades': n,
        'target hit first %': 100 * (tr['outcome'] == 'target').mean(),
        'stop hit first %': 100 * (tr['outcome'] == 'stop').mean(),
        'time-stop %': 100 * (tr['outcome'] == 'time').mean(),
        'win rate after cost %': 100 * (net > 0).mean(),
        'break-even win rate after cost %': 100 * (stop + mean_cost) / (target + stop),
        'break-even before cost %': 100 * stop / (target + stop),
        'avg cost pts': mean_cost,
        'profit per trade pts (before cost)': tr['gross_pts'].mean(),
        'profit per trade pts (after cost)': net.mean(),
        't-stat': net.mean() / se if se and se > 0 else np.nan,
        'profit per trade Rs per lot': net.mean() * LOT,
        'total Rs on the test capital @13% margin': tr['net_rs'].sum(),
        'worst drawdown Rs': drawdown,
    }


# ----------------------------------------------------------------------------- run every config
results = []
for side_name, side in SIDES.items():
    for target in TARGETS_PTS:
        for mult in STOP_MULTIPLES:
            stop = target * mult
            tr = simulate(target, stop, side)
            train = tr[tr['date'] <= pd.Timestamp(TRAIN_END)]
            test = tr[tr['date'] > pd.Timestamp(TRAIN_END)]
            for period, part in (('ALL', tr), ('TRAIN (IS)', train), ('TEST (OOS)', test)):
                r = summarise(part, target, stop, side_name, period)
                if r:
                    results.append(r)

res = pd.DataFrame(results)

pd.set_option('display.width', 250)
pd.set_option('display.max_columns', 30)
pd.set_option('display.float_format', lambda v: f'{v:,.1f}')

show_cols = ['side', 'target pts', 'stop pts', 'trades', 'target hit first %', 'stop hit first %', 'time-stop %',
             'win rate after cost %', 'break-even win rate after cost %', 'break-even before cost %', 'avg cost pts',
             'profit per trade pts (before cost)', 'profit per trade pts (after cost)', 't-stat', 'profit per trade Rs per lot',
             'total Rs on the test capital @13% margin', 'worst drawdown Rs']

for period in ('ALL', 'TRAIN (IS)', 'TEST (OOS)'):
    block = res[res['period'] == period].sort_values(['side', 'target pts', 'stop pts'], ascending=[False, True, True])
    print("\n" + "=" * 120)
    print(f"{period}: {int(block['trades'].max()):,} trades per row, one per day. Read 'win rate after cost %' "
          f"against 'break-even win rate after cost %'. A row makes money only if the first is ABOVE the second, "
          f"and you can trust it only if 't-stat' is above +2.")
    print("=" * 120)
    print(block[show_cols].to_string(index=False))

# ----------------------------------------------------------------------------- the verdict, in words
oos = res[res['period'] == 'TEST (OOS)']
winners = oos[(oos['profit per trade pts (after cost)'] > 0) & (oos['t-stat'] > 2)]
best = oos.sort_values('profit per trade pts (after cost)', ascending=False).iloc[0]
print("\n" + "-" * 120)
print(f"VERDICT on TEST (out-of-sample, {pd.Timestamp(TRAIN_END).year + 1} onward):")
if winners.empty:
    print("  No target/stop/side combination makes money after cost with a t-stat above 2.")
else:
    print(f"  {len(winners)} combinations make money after cost with t > 2:")
    print(winners[show_cols].to_string(index=False))
print(f"  Least bad row: {best['side']} target {best['target pts']:.0f} / stop {best['stop pts']:.0f}: "
      f"{best['profit per trade pts (after cost)']:+.2f} points per trade after cost, t = {best['t-stat']:+.1f}, "
      f"win rate {best['win rate after cost %']:.1f}% against a break-even of "
      f"{best['break-even win rate after cost %']:.1f}%.")
five = oos[(oos['target pts'] == 5) & (oos['side'] == 'short')]
print(f"  Your original trade (short, 5-point target): break-even win rate after cost is "
      f"{five['break-even win rate after cost %'].min():.0f}% to {five['break-even win rate after cost %'].max():.0f}%. "
      f"Above 100% means no win rate can ever pay for the round trip, because the cost "
      f"({five['avg cost pts'].mean():.1f} points) is bigger than the whole target (5 points).")
print("  A wider stop raises the realised win rate AND the required one together; cost is what decides it.")

# ====================================================================================================
# LOCAL RUN, 2026-09-18, .venv/bin/python on data/NIFTY 50_minute.csv (2.9 s). Your Colab run should match
# these numbers exactly if the Kaggle file is the same version (2015-01-09 to 2026-05-15).
# ====================================================================================================
# Data: 2015-01-09 to 2026-05-14, 1,047,570 one-minute bars, 2,794 full days kept, 5 short days dropped
# Trades: 2,786 days produced a trade, 8 did not.
# Entry time: 92.3% of entries are at 10:16:00 (the first bar after 10:15 is almost always still inside the range)
# Opening-range width: median 70.7 points, so a 5-point target is 7.1% of the range.
#
# ========================================================================================================================
# ALL: 2,786 trades per row, one per day. Read 'win rate after cost %' against 'break-even win rate after cost %'. A row makes money only if the first is ABOVE the second, and you can trust it only if 't-stat' is above +2.
# ========================================================================================================================
#  side  target pts  stop pts  trades  target hit first %  stop hit first %  time-stop %  win rate after cost %  break-even win rate after cost %  break-even before cost %  avg cost pts  profit per trade pts (before cost)  profit per trade pts (after cost)  t-stat  profit per trade Rs per lot  total Rs on the test capital @13% margin  worst drawdown Rs
# short           5        10    2786                65.0              35.0          0.0                   12.0                             122.9                      66.7           8.4                                -0.2                               -8.7   -56.8                       -651.0                    -11,515,073.2      -11,502,805.5
# short           5        15    2786                74.4              25.6          0.0                   13.7                             117.2                      75.0           8.4                                -0.1                               -8.5   -47.4                       -640.7                    -11,242,823.2      -11,244,325.1
# short           5        25    2786                83.3              16.6          0.1                   15.4                             111.4                      83.3           8.4                                 0.0                               -8.4   -37.6                       -632.0                    -10,988,288.2      -10,990,133.6
# short           5        50    2786                90.1               8.5          1.5                   16.3                             106.2                      90.9           8.4                                -0.1                               -8.5   -27.9                       -639.1                    -11,201,783.2      -11,204,282.5
# short          10        20    2786                68.0              31.8          0.2                   45.9                              94.8                      66.7           8.4                                 0.4                               -8.0   -29.2                       -601.3                    -10,432,594.4      -10,505,593.7
# short          10        30    2786                76.4              22.8          0.8                   51.0                              96.1                      75.0           8.4                                 0.7                               -7.7   -23.7                       -579.9                    -10,077,705.7      -10,133,455.0
# short          10        50    2786                82.6              13.9          3.6                   54.7                              97.4                      83.3           8.4                                 0.5                               -7.9   -19.3                       -592.9                    -10,469,449.4      -10,540,198.7
# short          10       100    2786                85.7               5.8          8.5                   56.7                              98.6                      90.9           8.4                                -0.7                               -9.1   -16.2                       -681.9                    -11,965,515.7      -11,999,515.0
# short          20        40    2786                65.2              28.1          6.7                   66.3                              80.7                      66.7           8.4                                 1.2                               -7.2   -14.0                       -542.8                     -8,702,854.4       -8,957,920.0
# short          20        60    2786                69.8              18.6         11.6                   71.2                              85.5                      75.0           8.4                                 0.7                               -7.7   -12.6                       -577.5                     -9,618,371.9       -9,948,320.1
# short          20       100    2786                72.6               9.2         18.2                   73.9                              90.4                      83.3           8.4                                -0.5                               -9.0   -12.0                       -672.3                    -11,207,408.2      -11,527,682.9
# short          20       200    2786                73.6               1.8         24.6                   75.0                              94.7                      90.9           8.4                                -1.4                               -9.8   -11.2                       -734.0                    -12,335,284.4      -12,659,635.4
# short          30        60    2786                58.7              23.3         18.0                   62.0                              76.0                      66.7           8.4                                 1.1                               -7.3   -10.1                       -550.0                     -9,378,596.9       -9,623,838.1
# short          30        90    2786                61.4              13.7         24.9                   64.8                              82.0                      75.0           8.4                                -0.0                               -8.5   -10.0                       -634.0                    -10,755,251.9      -11,068,259.0
# short          30       150    2786                62.8               4.7         32.5                   66.3                              88.0                      83.3           8.4                                -0.9                               -9.3    -9.6                       -697.6                    -12,039,851.9      -12,331,854.2
# short          30       300    2786                63.1               0.6         36.3                   66.5                              93.5                      90.9           8.4                                -1.2                               -9.6    -9.2                       -718.8                    -12,941,959.4      -13,233,961.7
#  long           5        10    2786                63.4              36.6          0.0                   11.8                             122.9                      66.7           8.4                                -0.5                               -8.9   -58.8                       -669.2                    -11,942,573.2      -11,944,075.1
#  long           5        15    2786                72.0              28.0          0.0                   13.2                             117.2                      75.0           8.4                                -0.6                               -9.0   -49.8                       -676.7                    -12,175,823.2      -12,177,325.1
#  long           5        25    2786                80.8              19.2          0.0                   14.8                             111.4                      83.3           8.4                                -0.8                               -9.2   -39.7                       -689.8                    -12,519,263.2      -12,520,765.1
#  long           5        50    2786                88.1              10.7          1.3                   16.1                             106.2                      90.9           8.4                                -1.2                               -9.6   -29.0                       -722.2                    -12,904,249.4      -12,906,094.8
#  long          10        20    2786                64.9              34.9          0.3                   42.3                              94.8                      66.7           8.4                                -0.5                               -8.9   -32.5                       -669.9                    -12,452,775.7      -12,462,133.9
#  long          10        30    2786                73.2              26.0          0.9                   48.1                              96.1                      75.0           8.4                                -0.6                               -9.0   -26.8                       -676.2                    -12,510,083.2      -12,514,850.7
#  long          10        50    2786                79.3              17.0          3.7                   52.4                              97.4                      83.3           8.4                                -1.3                               -9.7   -22.3                       -729.5                    -13,379,370.7      -13,425,527.3
#  long          10       100    2786                83.3               7.3          9.4                   54.3                              98.6                      90.9           8.4                                -2.2                              -10.6   -17.9                       -797.2                    -14,839,793.2      -14,885,949.8
#  long          20        40    2786                60.1              33.0          6.9                   61.2                              80.7                      66.7           8.4                                -1.8                              -10.3   -19.2                       -769.2                    -14,298,836.9      -14,335,671.9
#  long          20        60    2786                64.4              23.4         12.2                   65.8                              85.5                      75.0           8.4                                -3.2                              -11.6   -17.9                       -871.7                    -16,468,478.2      -16,451,279.9
#  long          20       100    2786                67.8              12.2         20.0                   69.4                              90.4                      83.3           8.4                                -4.3                              -12.7   -16.0                       -955.2                    -18,024,000.7      -18,080,283.4
#  long          20       200    2786                69.4               2.7         27.9                   71.1                              94.7                      90.9           8.4                                -4.9                              -13.3   -14.0                       -999.8                    -18,997,958.2      -19,054,240.9
#  long          30        60    2786                52.3              29.0         18.7                   56.4                              76.0                      66.7           8.4                                -3.9                              -12.4   -16.3                       -926.9                    -17,701,504.4      -17,676,043.1
#  long          30        90    2786                55.2              17.5         27.3                   59.6                              82.0                      75.0           8.4                                -5.0                              -13.4   -15.1                     -1,008.3                    -19,112,805.7      -19,164,090.7
#  long          30       150    2786                57.1               7.3         35.6                   61.7                              88.0                      83.3           8.4                                -6.2                              -14.7   -14.0                     -1,100.5                    -21,080,970.7      -21,131,338.2
#  long          30       300    2786                57.6               1.0         41.3                   62.3                              93.5                      90.9           8.4                                -6.2                              -14.6   -12.7                     -1,098.4                    -20,715,945.7      -20,766,313.2
#
# ...(TRAIN and TEST tables omitted here; they print in the same shape)...
#
# ------------------------------------------------------------------------------------------------------------------------
# VERDICT on TEST (out-of-sample, 2020 onward):
#   No target/stop/side combination makes money after cost with a t-stat above 2.
#   Least bad row: short target 30 / stop 60: -10.38 points per trade after cost, t = -10.0, win rate 64.9% against a break-even of 78.6%.
#   Your original trade (short, 5-point target): break-even win rate after cost is 110% to 138%. Above 100% means no win rate can ever pay for the round trip, because the cost (10.7 points) is bigger than the whole target (5 points).
#   A wider stop raises the realised win rate AND the required one together; cost is what decides it.
