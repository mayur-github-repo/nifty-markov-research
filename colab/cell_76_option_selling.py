# ===== WEEKLY NIFTY OPTION SELLING: sigma, strike finder and real-price backtest (row 76, added 2026-10-14) =====
#
# WHAT THIS CELL ANSWERS
#   1. How often does NIFTY really stay inside 1 and 2 standard deviations by a weekly expiry? Three ways of measuring sigma:
#        full-sample  the std of every daily return x sqrt(days)   <- what cell 5 does (68-95-99.7). It looks ahead and mixes calm
#                     and wild years, so a calm week looks "safer" than the premium you collect for it. That is where ~80% comes from.
#        trailing     the std of the last 20 daily returns x sqrt(days)   (only uses the past)
#        India VIX    VIX / 100 x sqrt(calendar days to expiry / 365)     (what the option price itself is charging)
#   2. For an entry k trading days before expiry (k = 1 the day before, k = 5 the previous expiry day), which z gives a 90% historical
#      win for a sold put, a sold call, and a strangle. Read on 2008-2018, checked on 2019 on.
#   3. Today's strikes for the next weekly expiry at those distances.
#   4. (PART B, needs the NSE option file) the trade itself on REAL NSE closing prices 2019-2026, after the discount broker charges and spread,
#      naked and hedged (a wing bought WING_EXTRA sigmas further out), with margin, worst week, worst run and CAGR on your capital.
#
# THE ONE THING TO KNOW FIRST (row 76): 2019 to Aug 2025, far out-of-the-money selling paid on holds with NO WEEKEND inside and earned
# little or nothing on holds across a weekend. k means a different day since expiry moved to Tuesday (Sep 2025): k = 2 was a Tuesday
# entry, now it is a Friday entry held over the weekend. Today only k = 1 (Monday close) avoids the weekend. Part B prints the split.
#
# HOW TO RUN: set the parameters, run the cell. Part B runs only if PANEL_FILE exists (upload data/options/nifty_daily_panel.csv.gz
# from the simple-MC project to Drive, or drag it into the Colab Files pane and point PANEL_FILE at /content/...).
# Margin is an ASSUMPTION (see MARGIN below), not an exchange SPAN figure: check your broker's margin calculator.

# ----------------------------------------------------------------------------- parameters
K_DAYS = 2                 # entry = this many trading days before expiry
Z = 2.0                    # distance of the sold strike, in India-VIX sigmas
STRUCTURE = 'strangle'     # 'put', 'call' or 'strangle'
HEDGED = False             # True = also BUY the same type WING_EXTRA sigmas further out (credit spread / iron condor)
WING_EXTRA = 1.0
NEXT_EXPIRY = None         # e.g. '2026-10-20'; None = the next Tuesday (move it yourself if Tuesday is a holiday)
CAPITAL = 1_000_000        # Rs
LOT = 65                   # NIFTY lot from January 2026
PANEL_FILE = 'data/options/nifty_daily_panel.csv.gz'   # on Colab, point this at your Drive copy
NIFTY_CSV = None           # optional local daily file with columns date, close (else Yahoo ^NSEI)
VIX_CSV = None             # optional local daily file with columns date, close (else Yahoo ^INDIAVIX)
HALF_SPREAD = 0.05         # Rs a unit paid on every opening trade (measured for out-of-the-money weeklies, 2023-2025)
MARGIN = {'naked_leg': 0.09, 'naked_strangle': 0.11, 'exposure': 0.02}   # share of notional (index x lot); hedged =
                                                                         # min(naked, width x lot + exposure x notional)

import os
import numpy as np
import pandas as pd
from scipy.stats import norm

KS = [1, 2, 3, 4, 5]
TUESDAY_FROM = pd.Timestamp('2025-09-01')       # NIFTY weekly expiry: Thursday until Aug 2025, Tuesday from Sep 2025
SPLIT_A = pd.Timestamp('2018-12-31')            # Part A: read the z on 2008-2018, check it on 2019 on
TRAIN_END = pd.Timestamp('2023-12-31')          # Part B: TRAIN 2019-2023, TEST 2024 on


# ----------------------------------------------------------------------------- data
def _yahoo(ticker):
    import yfinance as yf
    d = yf.download(ticker, start='2007-06-01', progress=False, auto_adjust=False)['Close']
    if isinstance(d, pd.DataFrame):
        d = d.iloc[:, 0]
    d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
    return d.dropna().astype(float)


def _csv(path):
    d = pd.read_csv(path, parse_dates=['date']).set_index('date')['close'].astype(float)
    d.index = d.index.normalize()
    return d[~d.index.duplicated()].sort_index()


close = _csv(NIFTY_CSV) if NIFTY_CSV else _yahoo('^NSEI')
vix = _csv(VIX_CSV) if VIX_CSV else _yahoo('^INDIAVIX')
close = close[close > 0]
print(f'NIFTY {close.index.min().date()} to {close.index.max().date()} ({len(close):,} days); '
      f'India VIX {vix.index.min().date()} to {vix.index.max().date()}')


def weekly_expiries(td):
    thu = pd.date_range(td.min(), TUESDAY_FROM - pd.Timedelta(days=1), freq='W-THU')
    tue = pd.date_range(TUESDAY_FROM, td.max(), freq='W-TUE')
    out = []
    for c in list(thu) + list(tue):
        i = td.searchsorted(c, side='right') - 1
        if i >= 0 and td[i] > c - pd.Timedelta(days=4):          # a holiday moves expiry to the previous trading day
            out.append(td[i])
    return pd.DatetimeIndex(sorted(set(out)))


# ----------------------------------------------------------------------------- PART A: sigma coverage
START_A = pd.Timestamp('2008-03-03')
lr = np.log(close).diff()
full_sd = lr[lr.index >= START_A].std()
trail_sd = lr.rolling(20).std()
td = close.index
rows = []
for E in weekly_expiries(td[td >= START_A]):
    j = td.get_loc(E)
    for k in KS:
        if j - k < 0:
            continue
        t0 = td[j - k]
        if t0 < START_A or t0 not in vix.index:
            continue
        cal = (E - t0).days
        rows.append({'expiry': E, 'entry': t0, 'k': k, 'cal': cal, 'r': np.log(close[E] / close[t0]),
                     'sig_full': full_sd * np.sqrt(k), 'sig_trail': trail_sd[t0] * np.sqrt(k),
                     'sig_vix': vix[t0] / 100 * np.sqrt(cal / 365)})
A = pd.DataFrame(rows).dropna()

cov = []
for name, col in (('full-sample (cell 5 method)', 'sig_full'), ('trailing 20-day', 'sig_trail'), ('India VIX', 'sig_vix')):
    x = A.r / A[col]
    cov.append({'sigma': name, 'inside 1 sd %': (x.abs() <= 1).mean() * 100, 'inside 1.5 sd %': (x.abs() <= 1.5).mean() * 100,
                'inside 2 sd %': (x.abs() <= 2).mean() * 100, 'put held at 1 sd %': (x >= -1).mean() * 100,
                'put held at 2 sd %': (x >= -2).mean() * 100, 'call held at 2 sd %': (x <= 2).mean() * 100})
cov.append({'sigma': 'textbook normal', 'inside 1 sd %': 68.3, 'inside 1.5 sd %': 86.6, 'inside 2 sd %': 95.4,
            'put held at 1 sd %': 84.1, 'put held at 2 sd %': 97.7, 'call held at 2 sd %': 97.7})
print(f'\nPART A. {A.expiry.nunique()} weekly expiries x entries k = 1..5 = {len(A):,} windows. '
      'Share of weeks that settled inside the band:')
print(pd.DataFrame(cov).set_index('sigma').round(1).to_string())

zt = []
zput = {}
tr, te = A[A.expiry <= SPLIT_A], A[A.expiry > SPLIT_A]
for k in KS:
    a, b = (tr.r / tr.sig_vix)[tr.k == k], (te.r / te.sig_vix)[te.k == k]
    zp, zc, zs = -a.quantile(0.10), a.quantile(0.90), a.abs().quantile(0.90)
    zput[k] = (zp, zc)
    zt.append({'k': k, 'median 1 sd % (VIX)': (A[A.k == k].sig_vix * 100).median(),
               'put z for 90%': zp, 'call z for 90%': zc, 'strangle z for 90%': zs,
               'put z for 95%': -a.quantile(0.05), 'call z for 95%': a.quantile(0.95),
               '2019+ put held %': (b >= -zp).mean() * 100, '2019+ call held %': (b <= zc).mean() * 100,
               '2019+ strangle held %': (b.abs() <= zs).mean() * 100})
print('\nThe z (in India-VIX sigmas) that 90% / 95% of weeks stayed inside, read on 2008-2018, checked on 2019 on:')
print(pd.DataFrame(zt).set_index('k').round(2).to_string())

# ----------------------------------------------------------------------------- strike finder for the next expiry
today = close.index.max()
S, V = close.iloc[-1], vix[vix.index <= today].iloc[-1]
if NEXT_EXPIRY:
    exp = pd.Timestamp(NEXT_EXPIRY)
else:
    exp = today + pd.Timedelta(days=(1 - today.weekday()) % 7 or 7)
cal = (exp - today).days
k_now = max(1, min(5, len(pd.bdate_range(today, exp)) - 1))
sig = V / 100 * np.sqrt(cal / 365)
weekend = cal > k_now
print(f'\nSTRIKES on {today.date()} (NIFTY {S:,.0f}, India VIX {V:.2f}) for expiry {exp.date()}: {cal} calendar days, '
      f'about k = {k_now}; 1 sd = {sig * 100:.2f}% = {S * sig:,.0f} points. '
      f'{"This hold SPANS A WEEKEND (the weak case in 2019-2025)." if weekend else "No weekend inside this hold."}')
fs = []
for lab, zp, zc in [('1.0 sd', 1, 1), ('1.5 sd', 1.5, 1.5), ('2.0 sd', 2, 2),
                    (f'90% one-sided (k={k_now})', *zput[k_now])]:
    fs.append({'distance': lab, 'sell put': round(S * np.exp(-zp * sig) / 50) * 50,
               'sell call': round(S * np.exp(zc * sig) / 50) * 50,
               'wing put': round(S * np.exp(-(zp + WING_EXTRA) * sig) / 50) * 50,
               'wing call': round(S * np.exp((zc + WING_EXTRA) * sig) / 50) * 50})
print(pd.DataFrame(fs).set_index('distance').to_string())
print('The quote is yesterday\'s close if the market is open. Not advice: a historical frequency is not a forecast.')


# ----------------------------------------------------------------------------- PART B: real NSE prices
def option_round_trip(prem_in, prem_out):
    """Rupees for one option leg at the discount broker (zero brokerage): STT 0.15% of the sell premium, NSE 0.03553% both sides,
    SEBI Rs 10/crore, IPFT Rs 50/crore, stamp 0.003% of the buy, GST 18% on the exchange+SEBI+IPFT charges."""
    turn = prem_in + prem_out
    txn, sebi, ipft = 0.0003553 * turn, 0.000001 * turn, 0.000005 * turn
    return 0.0015 * prem_in + txn + sebi + ipft + 0.00003 * prem_out + 0.18 * (txn + sebi + ipft)


def leg_cost(prem, pay):
    return option_round_trip(prem * LOT, pay * LOT) + HALF_SPREAD * LOT


def snap(chain, target, beyond, kind, max_off=100):
    c = chain
    if beyond is not None:
        c = c[c.strike < beyond] if kind == 'PE' else c[c.strike > beyond]
    if c.empty:
        return None
    r = c.loc[(c.strike - target).abs().idxmin()]
    return None if abs(r.strike - target) > max_off else r


def run_backtest(panel):
    groups = {key: g for key, g in panel.groupby(['date', 'expiry', 'type'])}
    out = []
    for E in sorted(panel.expiry.unique()):
        E = pd.Timestamp(E)
        if E < pd.Timestamp('2019-02-14') or E not in td:
            continue
        j = td.get_loc(E)
        ST = close[E]
        for k in KS:
            t0 = td[j - k]
            if t0 not in vix.index:
                continue
            S0, s = close[t0], vix[t0] / 100 * np.sqrt((E - t0).days / 365)
            for zlab, zp, zc in [('1.0', 1, 1), ('1.5', 1.5, 1.5), ('2.0', 2, 2), ('90%', *zput[k])]:
                legs = {}
                for kind, z, sgn in (('PE', zp, -1), ('CE', zc, 1)):
                    ch = groups.get((t0, E, kind))
                    sh = snap(ch, S0 * np.exp(sgn * z * s), None, kind) if ch is not None else None
                    if sh is None:
                        continue
                    K = sh.strike
                    pay = max(K - ST, 0) if kind == 'PE' else max(ST - K, 0)
                    leg = {'pnl': (sh.close - pay) * LOT - leg_cost(sh.close, pay), 'credit': sh.close * LOT, 'hit': pay > 0}
                    w = snap(ch, S0 * np.exp(sgn * (z + WING_EXTRA) * s), K, kind)
                    if w is not None:
                        wpay = max(w.strike - ST, 0) if kind == 'PE' else max(ST - w.strike, 0)
                        leg.update({'wpnl': (wpay - w.close) * LOT - leg_cost(w.close, wpay), 'wcredit': w.close * LOT,
                                    'width': abs(K - w.strike)})
                    legs[kind] = leg
                note = S0 * LOT
                for st, kinds in (('put', ['PE']), ('call', ['CE']), ('strangle', ['PE', 'CE'])):
                    if not all(kd in legs for kd in kinds):
                        continue
                    base = dict(expiry=E, k=k, z=zlab, structure=st)
                    naked_m = note * (MARGIN['naked_strangle'] if st == 'strangle' else MARGIN['naked_leg'])
                    out.append({**base, 'hedged': False, 'pnl': sum(legs[kd]['pnl'] for kd in kinds),
                                'credit': sum(legs[kd]['credit'] for kd in kinds),
                                'hit': any(legs[kd]['hit'] for kd in kinds), 'margin': naked_m})
                    if all('wpnl' in legs[kd] for kd in kinds):
                        width = max(legs[kd]['width'] for kd in kinds)
                        out.append({**base, 'hedged': True,
                                    'pnl': sum(legs[kd]['pnl'] + legs[kd]['wpnl'] for kd in kinds),
                                    'credit': sum(legs[kd]['credit'] - legs[kd]['wcredit'] for kd in kinds),
                                    'hit': any(legs[kd]['hit'] for kd in kinds),
                                    'margin': min(naked_m, width * LOT + MARGIN['exposure'] * note)})
    t = pd.DataFrame(out)
    t['half'] = np.where(t.expiry <= TRAIN_END, 'TRAIN', 'TEST')
    t['entry'] = [td[td.get_loc(e) - k] for e, k in zip(t.expiry, t.k)]
    t['era'] = np.where(t.expiry < TUESDAY_FROM, 'Thursday expiry', 'Tuesday expiry')
    t['weekend'] = (t.expiry - t.entry).dt.days > t.k          # calendar days > trading days: a weekend or holiday inside
    return t


def worst_run(x):
    c = np.concatenate([[0.0], np.cumsum(x)])
    return float((np.maximum.accumulate(c) - c).max())


def cagr(pnl, lots_per_rupee, years):
    eq, peak, mdd = 1.0, 1.0, 0.0
    for x in pnl:
        eq = max(eq * (1 + lots_per_rupee * x), 0)
        peak = max(peak, eq)
        mdd = max(mdd, 1 - eq / peak)
        if eq == 0:
            return -100.0, 100.0
    return (eq ** (1 / years) - 1) * 100, mdd * 100


def summarise(t):
    n_cells = t.groupby(['k', 'z', 'structure', 'hedged']).ngroups
    bar = norm.ppf(1 - 0.025 / n_cells)
    rows = []
    for (k, z, st, h), g in t.groupby(['k', 'z', 'structure', 'hedged']):
        g = g.sort_values('expiry')
        tst, trn = g[g.half == 'TEST'].pnl, g[g.half == 'TRAIN'].pnl
        tt = tst.mean() / (tst.std() / np.sqrt(len(tst)))
        ttr = trn.mean() / (trn.std() / np.sqrt(len(trn)))
        dd, m = worst_run(g.pnl.values), g.margin.mean()
        all_in = max(1, int(CAPITAL // m))
        lots = min(all_in, max(1, int(CAPITAL * 0.20 // dd))) if dd > 0 else all_in
        yrs = (g.expiry.max() - g.expiry.min()).days / 365.25
        c, mdd = cagr(g.pnl.values, lots / CAPITAL, yrs)
        rows.append({'k': k, 'z': z, 'structure': st, 'hedged': h, 'weeks': len(g), 'win %': (g.pnl > 0).mean() * 100,
                     'credit Rs': g.credit.mean(), 'TRAIN Rs/wk': trn.mean(), 'TRAIN t': ttr, 'TEST Rs/wk': tst.mean(),
                     'TEST t': tt, 'worst week': g.pnl.min(), 'worst run': dd, 'margin': m,
                     'return on margin %/yr': g.pnl.mean() * 52 / m * 100, 'lots (risk 20%)': lots,
                     'CAGR %': c, 'worst fall %': mdd,
                     'pass': (tst.mean() > 0) and (tt > bar) and (dd < 26 * tst.mean())})
    return pd.DataFrame(rows), bar


if os.path.exists(PANEL_FILE):
    P = pd.read_csv(PANEL_FILE, parse_dates=['date', 'expiry'], usecols=['date', 'expiry', 'strike', 'type', 'close', 'contracts'])
    P = P[(P.contracts > 0) & (P.close > 0)]            # untraded strikes carry NSE's theoretical close: never use them
    T = run_backtest(P)
    G, bar = summarise(T)
    pd.set_option('display.width', 250)
    print(f'\nPART B. Real NSE closing prices, {T.expiry.nunique()} weekly expiries {T.expiry.min().date()} to '
          f'{T.expiry.max().date()}, rupees per lot of {LOT} after cost. {len(G)} cells; pass = TEST t above {bar:.2f} '
          f'(Bonferroni) and worst run under 26 weeks of profit. Sorted by the weaker of TRAIN t and TEST t:')
    G['min t'] = G[['TRAIN t', 'TEST t']].min(axis=1)
    print(G.sort_values('min t', ascending=False).head(20).round(1).to_string(index=False))
    zl = {1.0: '1.0', 1.5: '1.5', 2.0: '2.0'}.get(Z, '90%')
    mine = T[(T.k == K_DAYS) & (T.z == zl) & (T.structure == STRUCTURE) & (T.hedged == HEDGED)].sort_values('expiry')
    if len(mine):
        print(f'\nYOUR CELL: k={K_DAYS}, z={zl}, {STRUCTURE}, {"hedged" if HEDGED else "naked"}')
        print(G[(G.k == K_DAYS) & (G.z == zl) & (G.structure == STRUCTURE) & (G.hedged == HEDGED)].round(1).to_string(index=False))
        print('\nRupees per lot, by year:')
        print(mine.groupby(mine.expiry.dt.year).pnl.agg(weeks='size', total='sum', worst='min',
                                                        won=lambda s: f'{(s > 0).mean() * 100:.0f}%').to_string())
        print('\nWorst five weeks:')
        print(mine.nsmallest(5, 'pnl')[['expiry', 'pnl', 'credit', 'margin']].round({'pnl': 0, 'credit': 0, 'margin': 0}).to_string(index=False))
    wk = T[~T.hedged & (T.z == zl) & (T.structure == STRUCTURE)]
    print(f'\nWEEKEND SPLIT for z={zl}, {STRUCTURE}, naked (rows pool the entry days k, so one week appears several times):')
    print(wk.groupby(['era', 'weekend']).pnl.agg(rows='size', mean='mean', worst='min',
                                                 won=lambda s: f'{(s > 0).mean() * 100:.0f}%').round(0).to_string())
    print('\nRead: the win rate is not the answer. A cell earns credit x (1 - what the breached weeks give back) - cost. '
          'Lots are sized so the worst run on record is 20% of capital (sized on the same data, so optimistic). '
          'Hedged cells skip weeks whose wing did not trade, which are often the crash weeks: they look safer than they were.')
else:
    print(f'\nPART B skipped: {PANEL_FILE} not found. Upload data/options/nifty_daily_panel.csv.gz from the simple-MC project.')
