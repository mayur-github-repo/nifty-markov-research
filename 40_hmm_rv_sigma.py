"""
ROW 40 (AMENDED 2026-10-15) - the two-input hidden Markov model (daily return plus intraday realised volatility), tied
transition-dependent emissions, K = 3, as a forecaster and as the sigma that places row 77's strangle strikes.

THE ROW (as amended in research/roadmap.md row 40 on 2026-10-15, before any two-input model was fitted or any of its
forecasts was lined up with a return or a trade; it follows research/baum-papers-read.md sections 5 and 6)
    MODEL: hidden pair-state Z_t = (X_(t-1), X_t), K = 3 base states; transitions masked and tied ((i,j) -> (j,l) with
    a_jl); first-day pair probability pi_i a_ij. Daily observation y_t = (official close-to-close log return in %,
    natural log of that day's realised volatility in % from the 24 bar-to-bar log differences of its 15-minute closes,
    never across the overnight gap). Emissions bivariate Gaussian: one per stay pair (i,i) and ONE shared by every switch
    pair (i != j); full covariance, eigenvalues floored at 0.0025, |correlation| <= 0.99; 28 free parameters. A day
    without its 25 bars keeps its place with log-emission 0 for every pair-state and adds no emission weight.
    FIT: Baum-Welch on the pair-states; 2-D k-means on standardised coordinates plus 4 seeded random starts, 20 rounds
    each, the best run to convergence (tolerance 1e-4, at most 300 rounds), plus last year's fit as a warm start;
    sticky 0.9 diagonal at start; seed 7; base states relabelled calmest first by their stay emission's return variance.
    WALK-FORWARD: first fit 2015-01-09 to 2019-12-31, refit at each year end on everything before; forward filter only.
    FORECASTS at day t's close: tomorrow's return as the mixture over pairs (i,j) weighted P(X_t=i | data to t) a_ij;
    the variance to an expiry N trading days ahead as the sum of each day's predictive mixture variance.
    BASELINES (zero-mean bell curves, scale c fitted on each fit's training years): India VIX, RV20, intraday RV alone;
    and the training base rate.
    STRIKES: row 77 exactly ('always trade', 1.5 sigma, nearest traded strike, first close to last close of the week),
    with sigma to expiry from the HMM, LEVEL-MATCHED by one constant fixed on the Mondays of 2015-2019 so its average
    equals India VIX's average sigma there. Reported: RV20 and intraday RV level-matched the same way; the HMM unscaled.
    SCORED 2020-01-01 to 2026-07-24 and 2024-01-01 on; strangle weeks with entries 2020-01-06 to 2026-07-20.
    PASS: BOTH (1) tomorrow's return-band log-loss below every baseline on 2020+ AND 2024+; AND (2) the HMM-placed
    strangle minus the published VIX-placed one, paired by week, above zero with a plain t above 2.

THE DHAN VALIDATION RULE (fixed before the overlap was compared): 15-minute closes built from the Dhan one-minute spot
(the spot at 09:29, 09:44, ..., 15:29) are used after the 15-minute file ends only if, on their common full days, the
log realised volatility of the two sources correlates at 0.95 or more and their median log ratio is within 0.05.

Run:  .venv/bin/python 40_hmm_rv_sigma.py [--save]
WRITES ONLY with --save: results/40_hmm_rv_sigma.md, results/40_forecasts.csv (one row a scored day) and
results/40_trades.csv (one row a week and sigma source). DOWNLOADS NOTHING.
"""
import importlib.util
import re
import textwrap
import time

import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import norm

import dhan_loader as dl
import mclib
from mclib import CAPITAL, DD_LIMIT, ROOT, Report, of, worst_run_rs

K = 3
NP = K * K                                   # pair-states
EIG_FLOOR = 0.0025
RHO_MAX = 0.99
SHORT_RUN, MAX_ITER, TOL = 20, 300, 1e-4
SEED = 7
FIT_START = pd.Timestamp("2015-01-09")
FIRST_SCORE_YEAR = 2020
LAST_DAY = pd.Timestamp("2026-07-24")
LAST_ENTRY = pd.Timestamp("2026-07-20")
Z = 1.5
LOT = 65
BANDS = ["small", "medium", "large"]
WRAP = 140
LOG2PI = np.log(2 * np.pi)
SOURCES = ["India VIX (published)", "HMM, level-matched", "RV20, level-matched", "intraday RV, level-matched",
           "HMM, unscaled"]


def load_module(name, fname):
    spec = importlib.util.spec_from_file_location(name, ROOT / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def say(rep, text):
    rep.text(textwrap.fill(text, WRAP))


def tstat(x):
    x = np.asarray(x, float)
    s = x.std(ddof=1) if len(x) > 2 else 0.0
    return float(x.mean() / (s / np.sqrt(len(x)))) if s > 0 else float("nan")


def fmt(df, f):
    out = df.copy()
    for col, spec in f.items():
        out[col] = [spec.format(v) if isinstance(v, (int, float, np.floating, np.integer)) and np.isfinite(v) else v
                    for v in out[col]]
    return out


# ----------------------------------------------------------------------------- realised volatility
def rv_from_closes(df):
    """df: day, close (the 25 fifteen-minute closes of each day, in time order). Returns log RV in % per full day."""
    out = {}
    for d, g in df.groupby("day"):
        c = g["close"].to_numpy(float)
        if len(c) != 25 or not np.all(np.isfinite(c)) or np.any(c <= 0):
            continue
        rv = np.sqrt(np.sum(np.diff(np.log(c)) ** 2)) * 100
        out[d] = np.log(rv)
    return pd.Series(out, dtype=float)


def kaggle_rv():
    q = pd.read_csv(ROOT / "data" / "NIFTY 50_15minute.csv", parse_dates=["date"])
    hm = q["date"].dt.strftime("%H:%M")
    q = q[(hm >= "09:15") & (hm <= "15:15")].assign(day=q["date"].dt.normalize())
    return rv_from_closes(q[["day", "close"]])


def dhan_rv():
    s = dl.load_spot()
    marks = [f"{h:02d}:{m:02d}" for h in range(9, 16) for m in (14, 29, 44, 59)]
    marks = [x for x in marks if "09:29" <= x <= "15:29"]
    assert len(marks) == 25
    hm = s.index.strftime("%H:%M")
    q = pd.DataFrame({"day": s.index.normalize(), "hm": hm, "close": s.to_numpy()})
    q = q[q["hm"].isin(marks)].sort_values(["day", "hm"])
    return rv_from_closes(q[["day", "close"]])


# ----------------------------------------------------------------------------- the tied pair-state HMM
def emit_index():
    """pair-state z = i*K + j -> emission index: i for a stay pair (i,i), K for every switch pair."""
    return np.array([i if i == j else K for i in range(K) for j in range(K)])


EIDX = emit_index()
FROM = np.repeat(np.arange(K), K)            # i of each pair-state
TO = np.tile(np.arange(K), K)                # j of each pair-state


def fix_cov(c):
    w, v = np.linalg.eigh((c + c.T) / 2)
    c = (v * np.maximum(w, EIG_FLOOR)) @ v.T
    lim = RHO_MAX * np.sqrt(c[0, 0] * c[1, 1])
    if abs(c[0, 1]) > lim:
        c[0, 1] = c[1, 0] = np.sign(c[0, 1]) * lim
    return c


def log_emissions(y, ok, mu, cov):
    """T x (K+1) log densities of the K stay emissions and the switch emission; 0 on days without an observation."""
    T = len(y)
    out = np.zeros((T, K + 1))
    for e in range(K + 1):
        d = y - mu[e]
        inv = np.linalg.inv(cov[e])
        q = np.einsum("ti,ij,tj->t", d, inv, d)
        out[:, e] = -0.5 * q - 0.5 * np.log(np.linalg.det(cov[e])) - LOG2PI
    out[~ok] = 0.0
    return out


def pair_matrix(A):
    """K^2 x K^2 pair-state transition: (i,j) -> (j,l) with A[j,l], zero elsewhere (masked and tied)."""
    TP = np.zeros((NP, NP))
    for z in range(NP):
        j = TO[z]
        for l in range(K):
            TP[z, j * K + l] = A[j, l]
    return TP


def forward_backward(y, ok, p, need_backward=True):
    LE = log_emissions(y, ok, p["mu"], p["cov"])[:, EIDX]          # T x NP
    m = LE.max(axis=1, keepdims=True)
    B = np.exp(LE - m)
    TP = pair_matrix(p["A"])
    init = (p["pi"][:, None] * p["A"]).reshape(-1)
    T = len(y)
    alpha = np.empty((T, NP))
    scale = np.empty(T)
    a = init * B[0]
    scale[0] = a.sum()
    alpha[0] = a / scale[0]
    for t in range(1, T):
        a = (alpha[t - 1] @ TP) * B[t]
        scale[t] = a.sum()
        alpha[t] = a / scale[t]
    ll = float(np.sum(np.log(scale)) + m.sum())
    if not need_backward:
        return alpha, None, ll
    beta = np.empty((T, NP))
    beta[-1] = 1.0
    for t in range(T - 2, -1, -1):
        beta[t] = TP @ (B[t + 1] * beta[t + 1]) / scale[t + 1]
    gamma = alpha * beta
    gamma /= gamma.sum(axis=1, keepdims=True)
    return alpha, gamma, ll


def em_step(y, ok, p):
    _, g, ll = forward_backward(y, ok, p)
    pi = g[0].reshape(K, K).sum(axis=1)
    cnt = g.sum(axis=0).reshape(K, K)
    A = cnt / cnt.sum(axis=1, keepdims=True)
    mu, cov = np.empty((K + 1, 2)), np.empty((K + 1, 2, 2))
    yo, go = y[ok], g[ok]
    for e in range(K + 1):
        w = go[:, EIDX == e].sum(axis=1)
        sw = w.sum()
        if sw < 1e-8:
            mu[e], cov[e] = p["mu"][e], p["cov"][e]
            continue
        mu[e] = (w[:, None] * yo).sum(axis=0) / sw
        d = yo - mu[e]
        cov[e] = fix_cov((w[:, None, None] * np.einsum("ti,tj->tij", d, d)).sum(axis=0) / sw)
    return {"pi": pi / pi.sum(), "A": A, "mu": mu, "cov": cov}, ll


def run_em(y, ok, p, max_iter):
    ll_old = -np.inf
    for it in range(max_iter):
        p_new, ll = em_step(y, ok, p)
        if ll - ll_old < TOL:
            return p, ll, it
        p, ll_old = p_new, ll
    _, _, ll = forward_backward(y, ok, p, need_backward=False)
    return p, ll, max_iter


def sticky(mu, cov):
    A = np.full((K, K), 0.1 / (K - 1))
    np.fill_diagonal(A, 0.9)
    return {"pi": np.ones(K) / K, "A": A, "mu": np.asarray(mu, float), "cov": np.asarray(cov, float)}


def kmeans_init(y):
    m, s = y.mean(axis=0), y.std(axis=0)
    zs = (y - m) / s
    cen = np.column_stack([np.zeros(K), np.quantile(zs[:, 1], (np.arange(K) + 0.5) / K)])
    for _ in range(20):
        lab = np.argmin(((zs[:, None, :] - cen[None]) ** 2).sum(axis=2), axis=1)
        cen = np.array([zs[lab == k].mean(axis=0) if (lab == k).any() else cen[k] for k in range(K)])
    lab = np.argmin(((zs[:, None, :] - cen[None]) ** 2).sum(axis=2), axis=1)
    mu = [y[lab == k].mean(axis=0) if (lab == k).sum() > 2 else m for k in range(K)] + [m]
    cov = [fix_cov(np.cov(y[lab == k].T)) if (lab == k).sum() > 2 else fix_cov(np.cov(y.T)) for k in range(K)]
    cov += [fix_cov(np.cov(y.T))]
    return sticky(mu, cov)


def random_init(y, rng):
    m, s, C = y.mean(axis=0), y.std(axis=0), np.cov(y.T)
    mu = [m + rng.normal(0, 0.2, 2) * s for _ in range(K)] + [m]
    cov = [fix_cov(C * np.exp(rng.uniform(-0.9, 0.9))) for _ in range(K)] + [fix_cov(C)]
    return sticky(mu, cov)


def relabel(p):
    o = np.argsort(p["cov"][:K, 0, 0])
    oe = np.concatenate([o, [K]])
    return {"pi": p["pi"][o], "A": p["A"][np.ix_(o, o)], "mu": p["mu"][oe], "cov": p["cov"][oe]}


def fit(y, ok, rng, warm=None):
    yo = y[ok]
    cands = [kmeans_init(yo)] + [random_init(yo, rng) for _ in range(4)]
    if warm is not None:
        cands.append({k: warm[k].copy() for k in ("pi", "A", "mu", "cov")})
    short = [run_em(y, ok, c, SHORT_RUN) for c in cands]
    best = max(range(len(short)), key=lambda i: short[i][1])
    p, ll, it = run_em(y, ok, short[best][0], MAX_ITER)
    p = relabel(p)
    p.update(ll=ll, iters=SHORT_RUN + it, start=("k-means" if best == 0 else "warm" if best == 5 else f"random{best}"))
    return p


def fit_plain(y, ok, rng):
    """The plain bivariate K = 3 HMM (no switch emission) for the BIC comparison: emission index = destination."""
    global EIDX
    keep = EIDX
    EIDX = TO.copy()
    try:
        p = fit(y, ok, rng)
    finally:
        EIDX = keep
    return p


# ----------------------------------------------------------------------------- forecasts from a fit
def base_marginal(alpha):
    """P(X_t = j | data to t) from the pair-state filter."""
    return alpha.reshape(-1, K, K).sum(axis=1)


def day_mixture(pX, p):
    """For each row of pX = P(X_(t+h-1) = i), the weights over pair-states (i,j) of day t+h and their return means/sds."""
    w = (pX[:, :, None] * p["A"][None]).reshape(len(pX), NP)
    mu_r = p["mu"][EIDX, 0]
    sd_r = np.sqrt(p["cov"][EIDX, 0, 0])
    return w, mu_r, sd_r


def mixture_var(w, mu, sd):
    m1 = (w * mu).sum(axis=1)
    return (w * (sd ** 2 + mu ** 2)).sum(axis=1) - m1 ** 2


def horizon_var(pX, p, n):
    """Sum over h = 1..n of the day-ahead predictive return variance, starting from P(X_t) rows pX."""
    tot = np.zeros(len(pX))
    cur = pX.copy()
    for _ in range(int(n)):
        w, mu, sd = day_mixture(cur, p)
        tot += mixture_var(w, mu, sd)
        cur = cur @ p["A"]
    return tot


def band_probs_mixture(w, mu, sd, c1, c2):
    z = lambda c: norm.cdf((c - mu[None]) / sd[None])
    small = (w * (z(c1) - z(-c1))).sum(axis=1)
    large = (w * (1 - z(c2) + z(-c2))).sum(axis=1)
    return np.column_stack([small, 1 - small - large, large]).clip(1e-9, 1)


def band_probs_normal(sd, c1, c2):
    small = norm.cdf(c1 / sd) - norm.cdf(-c1 / sd)
    large = 2 * (1 - norm.cdf(c2 / sd))
    return np.column_stack([small, 1 - small - large, large]).clip(1e-9, 1)


def log_loss(P, y):
    return float(-np.log(P[np.arange(len(y)), y]).mean())


def band_of(a, c1, c2):
    return np.where(a < c1, 0, np.where(a < c2, 1, 2))


# ----------------------------------------------------------------------------- main
def main():
    args = mclib.cli_args()
    t0 = time.time()
    rep = Report("40_hmm_rv_sigma", "Row 40 (amended) - the two-input HMM as a forecaster and as the sigma that places "
                                     "row 77's strikes", save=args.save)
    r76 = load_module("r76_for_40", "76_weekly_otm_selling.py")
    r77 = load_module("r77_for_40", "77_monday_friday_strangle.py")

    # ---------------- step 1: realised volatility, and the Dhan validation
    kr = kaggle_rv()
    drv = dhan_rv()
    common = kr.index.intersection(drv.index)
    corr = float(np.corrcoef(kr[common], drv[common])[0, 1])
    med = float(np.median(drv[common] - kr[common]))
    dhan_ok = corr >= 0.95 and abs(med) <= 0.05
    print(f"[rv] 15-minute file {len(kr)} full days to {kr.index.max().date()}; Dhan {len(drv)} full days; common {len(common)}: "
          f"correlation of log RV {corr:.4f}, median log ratio {med:+.4f} -> {'USE DHAN' if dhan_ok else 'STOP'}", flush=True)
    if not dhan_ok:
        print("The Dhan rule failed; stopping before any model is fitted.")
        return 1
    lrv = pd.concat([kr, drv[drv.index > kr.index.max()]]).sort_index()

    # ---------------- observations on the official trading days
    close = r76.load_close()                                  # the whole file: expiries and exits may fall after LAST_DAY
    r = (np.log(close[close.index <= LAST_DAY]).diff() * 100).dropna()
    r = r[r.index >= FIT_START]
    days = r.index
    y = np.column_stack([r.to_numpy(), lrv.reindex(days).to_numpy()])
    ok = np.isfinite(y).all(axis=1)
    y[~ok, 1] = 0.0
    print(f"[data] {len(days)} days {days.min().date()} to {days.max().date()}, {int((~ok).sum())} without a full day of "
          f"15-minute bars", flush=True)

    vix = r76.load_vix()
    vprev = vix.reindex(days).ffill()
    rv20 = np.sqrt((r ** 2).rolling(20).mean())
    irv = np.exp(lrv.reindex(days).ffill())                    # realised volatility in %, carried over a missing day
    nextcal = pd.Series(np.r_[(days[1:] - days[:-1]).days, np.nan], index=days)

    # ---------------- walk-forward fits
    rng = np.random.default_rng(SEED)
    years = list(range(FIRST_SCORE_YEAR, LAST_DAY.year + 1))
    fits, plain, filt = {}, {}, {}
    for Y in years:
        tr = days.year < Y
        p = fit(y[tr], ok[tr], rng, warm=fits.get(Y - 1))
        fits[Y] = p
        upto = days.year <= Y
        alpha, _, _ = forward_backward(y[upto], ok[upto], p, need_backward=False)
        sel = days[upto].year == Y
        filt[Y] = pd.DataFrame(base_marginal(alpha)[sel], index=days[upto][sel])
        if Y == FIRST_SCORE_YEAR:
            filt["fit-years"] = pd.DataFrame(base_marginal(alpha)[days[upto].year < Y], index=days[upto][days[upto].year < Y])
        if Y in (FIRST_SCORE_YEAR, years[-1]):
            plain[Y] = fit_plain(y[tr], ok[tr], np.random.default_rng(SEED))
        print(f"[fit] through {Y - 1}: log-lik {p['ll']:,.1f}, {p['iters']} rounds, best start {p['start']} "
              f"({time.time() - t0:.0f}s)", flush=True)
    pX = pd.concat([filt[Y] for Y in years]).sort_index()      # P(X_t | data to t), walk-forward, 2020 on

    # ---------------- step 2: tomorrow's return band, every scored day
    rows = []
    for Y in years:
        p = fits[Y]
        tr = days.year < Y
        xtr = r[tr].to_numpy()
        c1, c2 = np.quantile(np.abs(xtr), [1 / 3, 2 / 3])
        base = np.bincount(band_of(np.abs(xtr), c1, c2), minlength=3) / len(xtr)
        nxt_tr = r.shift(-1)[tr]
        scales = {}
        for name, sd in (("India VIX", vprev / 100 * np.sqrt(nextcal / 365) * 100), ("RV20", rv20), ("intraday RV", irv)):
            s = sd[tr]
            m_ = np.isfinite(s) & np.isfinite(nxt_tr) & (s > 0)
            scales[name] = (sd, float(np.sqrt(np.mean((nxt_tr[m_] / s[m_]) ** 2))))
        sc = [d for d in days[days.year == Y] if d < days.max()]
        tgt = r.shift(-1).reindex(sc).to_numpy()
        band = band_of(np.abs(tgt), c1, c2)
        w, mu, sd_ = day_mixture(pX.reindex(sc).to_numpy(), p)
        P_h = band_probs_mixture(w, mu, sd_, c1, c2)
        p_up = (w * (1 - norm.cdf(-mu[None] / sd_[None]))).sum(axis=1)
        rec = pd.DataFrame({"date": sc, "band": band, "up": (tgt > 0).astype(int), "hmm_p_up": p_up,
                            "base_up": float((xtr > 0).mean())})
        for j, b in enumerate(BANDS):
            rec[f"hmm_{b}"] = P_h[:, j]
            rec[f"base_{b}"] = base[j]
        for name, (sdser, c) in scales.items():
            P_b = band_probs_normal(c * sdser.reindex(sc).to_numpy(), c1, c2)
            for j, b in enumerate(BANDS):
                rec[f"{name}_{b}"] = P_b[:, j]
        rows.append(rec)
    F = pd.concat(rows, ignore_index=True)

    # ---------------- step 3: sigma to expiry on Mondays; level-matching on 2015-2019
    td_all = close.index
    pseudo_exps = r76.expiries(td_all[td_all >= pd.Timestamp("2014-12-01")])   # row 76's calendar, for 2015-2019
    panel_exps = pd.DatetimeIndex(sorted(pd.read_csv(r76.PANEL, usecols=["expiry"], parse_dates=["expiry"])["expiry"].unique()))

    def monday_table(lo, hi, use_pX, fit_for, exps):
        out = []
        weeks = pd.Series(days, index=days).groupby(days.to_period("W-SUN"))
        for _, dd in weeks:
            mon, fri = dd.iloc[0], dd.iloc[-1]
            if mon < lo or mon > hi or (fri - mon).days < 3 or mon not in vix.index:
                continue                                      # row 77's own week filters
            later = exps[exps > fri]
            if len(later) == 0:
                continue
            E = later[0]
            if E not in td_all:
                continue
            n = int(((td_all > mon) & (td_all <= E)).sum())
            cal = (E - mon).days
            p = fits[fit_for(mon)]
            px = use_pX.loc[[mon]].to_numpy() if mon in use_pX.index else None
            if px is None or not np.isfinite(vprev.get(mon, np.nan)):
                continue
            out.append({"mon": mon, "fri": fri, "expiry": E, "n": n, "cal": cal,
                        "vix": vprev[mon] / 100 * np.sqrt(cal / 365),
                        "hmm": float(np.sqrt(horizon_var(px, p, n)[0])) / 100,
                        "rv20": float(rv20.get(mon, np.nan)) / 100 * np.sqrt(n),
                        "irv": float(irv.get(mon, np.nan)) / 100 * np.sqrt(n)})
        return pd.DataFrame(out)

    fitw = monday_table(FIT_START, pd.Timestamp("2019-12-31"), filt["fit-years"], lambda m: FIRST_SCORE_YEAR, pseudo_exps)
    fitw = fitw.dropna()
    lvl = {k: float(fitw["vix"].mean() / fitw[k].mean()) for k in ("hmm", "rv20", "irv")}
    scw = monday_table(pd.Timestamp("2020-01-06"), LAST_ENTRY, pX, lambda m: m.year, panel_exps)
    print(f"[level] {len(fitw)} fit-year Mondays; constants: HMM {lvl['hmm']:.3f}, RV20 {lvl['rv20']:.3f}, "
          f"intraday RV {lvl['irv']:.3f}; {len(scw)} scored Mondays", flush=True)

    # ---------------- step 4: the strangles on real prices
    panel = pd.read_csv(r76.PANEL, parse_dates=["date", "expiry"],
                        usecols=["date", "expiry", "strike", "type", "close", "settle", "last", "contracts"])
    panel = panel.assign(px=panel["close"])
    traded = panel[(panel.contracts > 0) & (panel.px > 0)]
    sell_g = {k: g for k, g in traded.groupby(["date", "expiry", "type"])}
    px_all = panel.set_index(["date", "expiry", "type", "strike"]).sort_index()

    def strangle(weeks, sig_col):
        out = []
        for _, w in weeks.iterrows():
            mon, fri, E, sig = w["mon"], w["fri"], w["expiry"], w[sig_col]
            if not np.isfinite(sig) or sig <= 0:
                continue
            S0, S1 = close[mon], close[fri]
            legs, pnl = [], 0.0
            for kind, sgn in (("PE", -1), ("CE", 1)):
                ch = sell_g.get((mon, E, kind))
                sh = r77.snap(ch, S0 * np.exp(sgn * Z * sig), kind, 1e9) if ch is not None else None
                if sh is None:
                    break
                K_ = sh.strike
                try:
                    q = px_all.loc[(fri, E, kind, K_)]
                except KeyError:
                    q = None
                if q is None:
                    outp = r77.bs_price(S1, K_, (E - fri).days / 365, vix.get(fri, vix[mon]) / 100 * 1.25, kind)
                elif q.contracts > 0 and q.px > 0:
                    outp = float(q.px)
                else:
                    outp = float(q.settle)
                pnl += (float(sh.px) - outp) * LOT - r77.cost(float(sh.px), outp)
                legs.append(K_)
            if len(legs) < 2:
                continue
            out.append({"mon": mon, "pnl": pnl, "put": legs[0], "call": legs[1],
                        "breached": bool(S1 < legs[0] or S1 > legs[1])})
        return pd.DataFrame(out).set_index("mon")

    # step zero, before any scored week is priced: the paired difference on the 2019 weeks (inside the fit years)
    w19 = fitw[fitw["mon"] >= pd.Timestamp("2019-02-11")].copy()
    w19["hmm_lm"] = w19["hmm"] * lvl["hmm"]
    z19 = strangle(w19, "hmm_lm")["pnl"] - strangle(w19, "vix")["pnl"]
    z19 = z19.dropna()
    n_sc = len(scw)
    min_det = 2 * z19.std(ddof=1) / np.sqrt(n_sc)
    print(f"[step zero] 2019 weeks: paired difference sd Rs {z19.std(ddof=1):,.0f} on {len(z19)} weeks; the {n_sc} scored "
          f"weeks can show an average of about Rs {min_det:,.0f} a week at t 2", flush=True)

    scw["hmm_lm"] = scw["hmm"] * lvl["hmm"]
    scw["rv20_lm"] = scw["rv20"] * lvl["rv20"]
    scw["irv_lm"] = scw["irv"] * lvl["irv"]
    T = {}
    for name, col in zip(SOURCES, ["vix", "hmm_lm", "rv20_lm", "irv_lm", "hmm"]):
        T[name] = strangle(scw, col)
    # the published rule must be row 77's own result on these weeks
    pub = pd.read_csv(mclib.RESULTS / "77_trades_always.csv", parse_dates=["week_start"])
    pub = pub[pub["z"] == Z].set_index("week_start")["strangle_fri"]
    pv = pub.reindex(T[SOURCES[0]].index)
    tie_gap = float((T[SOURCES[0]]["pnl"] - pv).abs().max())
    missing = int(pv.isna().sum())
    print(f"[tie-out] India VIX strangle vs row 77's published weeks: {len(pv)} weeks, {missing} missing from row 77, "
          f"largest gap Rs {tie_gap:.4f}", flush=True)
    if not (tie_gap < 0.01 and missing == 0):
        print("TIE-OUT FAILED: the VIX-placed strangle is not row 77's. Stopping.")
        return 1

    write(rep, args, kr, drv, common, corr, med, days, ok, fits, plain, F, fitw, scw, lvl, T, z19, min_det, y)
    if args.save:
        F.round(5).to_csv(mclib.RESULTS / "40_forecasts.csv", index=False, date_format="%Y-%m-%d")
        tt = pd.concat([v.assign(source=k) for k, v in T.items()]).reset_index()
        sig = scw.set_index("mon")[["n", "cal", "vix", "hmm_lm", "rv20_lm", "irv_lm", "hmm"]]
        tt.merge(sig, left_on="mon", right_index=True).round(4).to_csv(mclib.RESULTS / "40_trades.csv", index=False,
                                                                       date_format="%Y-%m-%d")
    rep.save()
    print(f"[done] {time.time() - t0:.0f}s")
    return 0


def registered_row():
    text = (ROOT / "research" / "roadmap.md").read_text()
    m = re.search(r"^\| 40 \|.*$", text, flags=re.M)
    return m.group(0) if m else "(row 40 not found)"


def write(rep, args, kr, drv, common, corr, med, days, ok, fits, plain, F, fitw, scw, lvl, T, z19, min_det, y):
    # ---------------- forecast grade
    names = ["HMM", "base rate", "India VIX", "RV20", "intraday RV"]
    cols = {"HMM": "hmm", "base rate": "base", "India VIX": "India VIX", "RV20": "RV20", "intraday RV": "intraday RV"}
    LL = {}
    for per, lo in (("2020+", pd.Timestamp("2020-01-01")), ("2024+", pd.Timestamp("2024-01-01"))):
        sub = F[F["date"] >= lo]
        yb = sub["band"].to_numpy()
        for nm in names:
            P = sub[[f"{cols[nm]}_{b}" for b in BANDS]].to_numpy()
            LL[(per, nm)] = log_loss(P, yb)
        LL[(per, "days")] = len(sub)
    beats = {per: all(LL[(per, "HMM")] < LL[(per, nm)] for nm in names[1:]) for per in ("2020+", "2024+")}
    gate1 = beats["2020+"] and beats["2024+"]
    # ---------------- trade grade
    a, h = T[SOURCES[0]], T[SOURCES[1]]
    common_w = a.index.intersection(h.index)
    d = (h.loc[common_w, "pnl"] - a.loc[common_w, "pnl"])
    td = tstat(d)
    gate2 = bool(d.mean() > 0 and td > 2)
    rng = np.random.default_rng(SEED)
    months = d.index.to_period("M").astype(str)
    grp = [np.flatnonzero(months == m) for m in np.unique(months)]
    sums, cnts = np.array([d.to_numpy()[g].sum() for g in grp]), np.array([len(g) for g in grp])
    pick = rng.integers(0, len(grp), size=(5000, len(grp)))
    boot_sd = float((sums[pick].sum(axis=1) / cnts[pick].sum(axis=1)).std(ddof=1))
    passed = gate1 and gate2
    hs = h["pnl"]
    both = [nm for nm in names[1:] if all(LL[(per, "HMM")] < LL[(per, nm)] for per in ("2020+", "2024+"))]
    lost = [nm for nm in names[1:] if nm not in both]
    rep.headline = textwrap.fill(
        f"Is it working after cost? {'YES' if passed else 'NO'}. As a forecaster of tomorrow's move size the two-input HMM "
        f"beats {', '.join(both) if both else 'none of the baselines'} in both periods"
        f"{', but not ' + ' or '.join(lost) if lost else ''} (2020+: HMM {LL[('2020+', 'HMM')]:.4f}, India VIX "
        f"{LL[('2020+', 'India VIX')]:.4f}; lower is better). As the sigma that places row 77's strikes at India VIX's average "
        f"distance it made Rs {abs(d.mean()):,.0f} a lot a week {'more' if d.mean() > 0 else 'less'} than the published "
        f"strangle (t {td:+.2f}, +2 needed) over {len(d)} weeks: Rs {hs.mean():+,.0f} a week, worst run Rs "
        f"{worst_run_rs(hs.to_numpy()):,.0f} a lot.", WRAP)
    print("\n" + rep.headline)

    say(rep, "Terms are explained in plain words in GLOSSARY.md. Rupee figures are after the discount broker's charges and row 77's "
             "spread, per lot of 65 units.")
    say(rep, "What was tested. Row 32's hidden Markov model saw one number a day, the return, and turned out to know no more "
             "than a 20-day average. This model sees two: the return and how much the index churned inside the day "
             "(realised volatility from 15-minute bars), and gives the day a market switches state its own behaviour. It is "
             "graded twice: as a forecaster of tomorrow's move size, against India VIX and three simpler rules, and as the "
             "sigma that places the Monday-to-Friday strangle's strikes, against the published India VIX rule.")
    rep.h("The row, as registered (printed as written)")
    rep.text("```\n" + "\n".join(textwrap.wrap(registered_row(), 120)) + "\n```")

    rep.h("Step one: the second observation, and the Dhan check")
    say(rep, f"Realised volatility comes from data/NIFTY 50_15minute.csv: {len(kr):,} full days (25 bars) to "
             f"{kr.index.max().date()}. After that it is built the same way from the broker Dhan's one-minute index file, "
             f"which was first checked against the 15-minute file on the {len(common)} days both cover: the log realised "
             f"volatility of the two correlates {corr:.4f} and their median log ratio is {med:+.4f}, inside the rule fixed "
             f"before the check (0.95 and 0.05). Of {len(days):,} trading days from {days.min().date()} to "
             f"{days.max().date()}, {int((~ok).sum())} lack a full day of bars and carry no observation.")
    lr = y[ok, 1]
    say(rep, f"Sanity against research/baum-papers-read.md's targets (median 0.52%, log mean -0.63, log spread 0.44): median "
             f"{np.exp(np.median(lr)):.2f}%, log mean {lr.mean():.2f}, log spread {lr.std():.2f}; correlation of return with "
             f"log RV {np.corrcoef(y[ok, 0], lr)[0, 1]:+.2f}.")

    rep.h("The fitted model")
    say(rep, "One row is one yearly refit: the years it saw, its log-likelihood, the rounds it took and which start won. "
             "BIC is shown only against the plain two-input model with no switch emission, fitted on the same years, as "
             "research/baum-papers-read.md requires (bivariate against bivariate only); lower is better.")
    rows = []
    for Y, p in fits.items():
        tdays = int((days.year < Y).sum())
        row = {"fit through": Y - 1, "days": tdays, "log-lik": p["ll"], "rounds": p["iters"], "start": p["start"],
               "BIC, tied K = 3 (28)": -2 * p["ll"] + 28 * np.log(tdays)}
        row["BIC, plain K = 3 (23)"] = (-2 * plain[Y]["ll"] + 23 * np.log(tdays)) if Y in plain else np.nan
        rows.append(row)
    rep.table(fmt(pd.DataFrame(rows).set_index("fit through"), {"days": "{:,.0f}", "log-lik": "{:,.1f}", "rounds": "{:,.0f}",
                                                               "BIC, tied K = 3 (28)": "{:,.1f}",
                                                               "BIC, plain K = 3 (23)": "{:,.1f}"}))
    p = fits[max(fits)]
    say(rep, f"The last fit (through {max(fits) - 1}). One row is one emission: the three stay states, calmest first, and the "
             f"one shared by every switch day. 'return sd' and 'log RV mean' describe the bell curve; 'stay' is the chance "
             f"of staying in the state the next day.")
    em = pd.DataFrame({"return mean %": p["mu"][:, 0], "return sd %": np.sqrt(p["cov"][:, 0, 0]),
                       "log RV mean": p["mu"][:, 1], "RV at that mean %": np.exp(p["mu"][:, 1]),
                       "correlation": p["cov"][:, 0, 1] / np.sqrt(p["cov"][:, 0, 0] * p["cov"][:, 1, 1]),
                       "stay": list(np.diag(p["A"])) + [np.nan]},
                      index=["calm (stay)", "middle (stay)", "wild (stay)", "switch day"])
    rep.table(em, floatfmt=".3f")

    rep.h("Grade part 1: tomorrow's move size")
    say(rep, "One row is one forecaster; the columns are its log-loss on tomorrow's return band (small, medium or large, cut "
             "at the training years' thirds), LOWER IS BETTER; a forecaster that knows nothing scores about 1.0986. The three "
             "bell-curve baselines had their scale fitted on the same training years as each HMM refit.")
    t1 = pd.DataFrame({"2020+": [LL[("2020+", nm)] for nm in names], "2024+": [LL[("2024+", nm)] for nm in names]},
                      index=names)
    rep.table(t1, floatfmt=".4f")
    say(rep, f"Days scored: {LL[('2020+', 'days')]:,} (2020+) and {LL[('2024+', 'days')]:,} (2024+). Gate part 1 asked the HMM "
             f"to score below all four in both periods: 2020+ {'yes' if beats['2020+'] else 'no'}, 2024+ "
             f"{'yes' if beats['2024+'] else 'no'}, so part 1 {'passes' if gate1 else 'fails'}.")
    up = F[F["date"] >= pd.Timestamp("2020-01-01")]
    bl = lambda p_, y_: float(-(y_ * np.log(np.clip(p_, 1e-9, 1)) + (1 - y_) * np.log(np.clip(1 - p_, 1e-9, 1))).mean())
    say(rep, f"Direction, reported not graded: the HMM's chance of an up day scores {bl(up['hmm_p_up'], up['up']):.4f} "
             f"against the base rate's {bl(up['base_up'], up['up']):.4f} (lower is better), as in row 32.")

    rep.h("Grade part 2: the HMM as the sigma that places the strangle's strikes")
    say(rep, f"Every sigma here is to expiry, measured at Monday's close. To compare how sigma MOVES week to week rather than "
             f"how far out it sits, the HMM, RV20 and intraday-RV sigmas were multiplied by constants fixed on the "
             f"{len(fitw)} Mondays of 2015-2019 so their average equals India VIX's there: HMM {lvl['hmm']:.3f}, RV20 "
             f"{lvl['rv20']:.3f}, intraday RV {lvl['irv']:.3f}. A constant above 1 means the raw sigma sat below India VIX's, "
             f"the volatility premium options charge.")
    say(rep, f"Step zero, computed before any scored week was priced: on the 2019 weeks (inside the fit years) the "
             f"HMM-minus-VIX weekly difference had a spread of Rs {z19.std(ddof=1):,.0f}, so the {len(scw)} scored weeks can "
             f"show an average difference of about Rs {min_det:,.0f} a week at t 2.")
    say(rep, "One row is one way of placing the strikes, over the same weeks. 'Rs a week' is the average after cost; "
             "'distance' is the average sigma to expiry in % of the index; 'breached' counts weeks whose Friday close sat "
             "beyond a sold strike.")
    rows = []
    sigcol = dict(zip(SOURCES, ["vix", "hmm_lm", "rv20_lm", "irv_lm", "hmm"]))
    scw_i = scw.set_index("mon")
    for nm in SOURCES:
        t = T[nm]
        pnl = t["pnl"]
        rows.append({"strikes placed by": nm, "weeks": len(pnl), "Rs a week": pnl.mean(), "t": tstat(pnl),
                     "won %": (pnl > 0).mean() * 100, "worst week, Rs": pnl.min(), "worst run, Rs": -worst_run_rs(pnl.to_numpy()),
                     "distance %": scw_i.loc[t.index, sigcol[nm]].mean() * 100 * Z, "breached %": t["breached"].mean() * 100,
                     "2020-23, Rs a week": pnl[pnl.index < pd.Timestamp("2024-01-01")].mean(),
                     "2024 on, Rs a week": pnl[pnl.index >= pd.Timestamp("2024-01-01")].mean()})
    rep.table(fmt(pd.DataFrame(rows).set_index("strikes placed by"),
                  {"weeks": "{:,.0f}", "Rs a week": "{:+,.0f}", "t": "{:.2f}", "won %": "{:.0f}", "worst week, Rs": "{:,.0f}",
                   "worst run, Rs": "{:,.0f}", "distance %": "{:.2f}", "breached %": "{:.1f}",
                   "2020-23, Rs a week": "{:+,.0f}", "2024 on, Rs a week": "{:+,.0f}"}))
    say(rep, f"Gate part 2 asked whether the HMM-placed strangle made more than the published India VIX one, week by week "
             f"on the same {len(d)} weeks, by more than 2 luck-wobbles. It made Rs {d.mean():+,.0f} a week more, t {td:+.2f} "
             f"(month-block bootstrap: {d.mean() / boot_sd:+.2f}), so part 2 {'passes' if gate2 else 'fails'}.")
    rows = []
    for nm in SOURCES[2:]:
        t = T[nm]
        cw = a.index.intersection(t.index)
        dd = t.loc[cw, "pnl"] - a.loc[cw, "pnl"]
        rows.append({"strikes placed by": nm, "weeks": len(dd), "minus India VIX, Rs a week": dd.mean(), "t": tstat(dd)})
    say(rep, "Beside the grade: the other sigmas against India VIX the same way. One row is one sigma; the column is its "
             "weekly difference from the published strangle.")
    rep.table(fmt(pd.DataFrame(rows).set_index("strikes placed by"), {"weeks": "{:,.0f}", "minus India VIX, Rs a week":
                                                                      "{:+,.0f}", "t": "{:+.2f}"}))

    # ADDED AT REVIEW (2026-10-15), not graded: where the paired difference sits, and how far out each rule sold
    rep.h("Added at review, not graded: where the difference sits")
    rows = []
    sig_ratio = (scw_i.loc[common_w, "hmm_lm"] / scw_i.loc[common_w, "vix"])
    for lab, sel in (("2020-2023", d.index < pd.Timestamp("2024-01-01")), ("2024 on", d.index >= pd.Timestamp("2024-01-01")),
                     ("Thursday expiries (to Aug 2025)", d.index < pd.Timestamp("2025-09-01")),
                     ("Tuesday expiries (Sep 2025 on)", d.index >= pd.Timestamp("2025-09-01"))):
        x = d[sel]
        rows.append({"weeks": lab, "count": len(x), "HMM minus India VIX, Rs a week": x.mean(), "t": tstat(x),
                     "HMM sigma over VIX sigma": sig_ratio[sel].mean()})
    say(rep, "One row is one slice of the graded weeks. 'HMM sigma over VIX sigma' is the average ratio of the two sigmas to "
             "expiry: above 1 means the HMM rule sold farther out.")
    rep.table(fmt(pd.DataFrame(rows).set_index("weeks"), {"count": "{:,.0f}", "HMM minus India VIX, Rs a week": "{:+,.0f}",
                                                         "t": "{:+.2f}", "HMM sigma over VIX sigma": "{:.3f}"}))
    say(rep, "What this table says: the two rules were about even in 2020-2023 and the HMM fell behind from 2024, in both "
             "expiry calendars; its sigma sat above India VIX's after 2019 (the level was matched on 2015-2019), so it sold "
             "farther out on average and still finished beyond a strike more often: too wide in calm weeks, too narrow in the "
             "weeks that mattered.")

    rep.h("Verdict")
    say(rep, f"Part 1 (forecast): {'PASS' if gate1 else 'fail'}. Part 2 (strikes): {'PASS' if gate2 else 'fail'}. Row 40 "
             f"needed both: {'PASS' if passed else 'FAIL'}.")
    rep.h("What this says, in plain words")
    br = {nm: T[nm]["breached"].mean() * 100 for nm in SOURCES}
    bic0 = (-2 * fits[FIRST_SCORE_YEAR]["ll"] + 28 * np.log((days.year < FIRST_SCORE_YEAR).sum()),
            -2 * plain[FIRST_SCORE_YEAR]["ll"] + 23 * np.log((days.year < FIRST_SCORE_YEAR).sum()))
    say(rep, f"1. The second input helped, but not enough. With intraday volatility the HMM now forecasts tomorrow's move size "
             f"better than {', '.join(both) if both else 'none of the simple rules'} in both periods, which row 32's one-input "
             f"model could not do against the 20-day average. It still loses to India VIX (2020+ {LL[('2020+', 'HMM')]:.4f} "
             f"against {LL[('2020+', 'India VIX')]:.4f}; 2024+ {LL[('2024+', 'HMM')]:.4f} against "
             f"{LL[('2024+', 'India VIX')]:.4f}).")
    say(rep, f"2. As the sigma for strikes it was worse than India VIX. At the same average distance the HMM-placed strangle "
             f"made Rs {abs(d.mean()):,.0f} a week {'more' if d.mean() > 0 else 'less'} (t {td:+.2f}; step zero said a "
             f"difference of about Rs {min_det:,.0f} could be seen), and Friday closed beyond a sold strike in "
             f"{br[SOURCES[1]]:.1f}% of weeks against {br[SOURCES[0]]:.1f}%. India VIX is set by traders pricing what they "
             f"expect next (results, budgets, elections, global news); a model of past prices only knows what already "
             f"happened.")
    say(rep, f"3. The unscaled HMM, which sells closer because realised volatility sits below the price options charge, "
             f"made Rs {T[SOURCES[4]]['pnl'].mean() - a['pnl'].reindex(T[SOURCES[4]].index).mean():+,.0f} a week against "
             f"India VIX (inside luck) with a deeper worst run: that is the distance chosen, not the model, and rows 76-77 "
             f"already map distance.")
    say(rep, f"4. The switch-day emission did not earn its keep: BIC prefers the plain two-input model to the tied one "
             f"({bic0[1]:,.1f} against {bic0[0]:,.1f} on 2015-2019; lower is better).")
    say(rep, "5. With rows 32 (direction), 80 (a switch) and now 40 (a sigma for strikes), an HMM built on NIFTY's own prices "
             "has been tried in every role this project can trade, and in each one India VIX already knew what it knew.")


if __name__ == "__main__":
    raise SystemExit(main())
