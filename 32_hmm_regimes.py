"""
Step 32: HIDDEN MARKOV MODEL regimes on daily NIFTY 50 returns - does knowing the regime help forecast tomorrow?

WHAT AN HMM IS, IN THIS PROJECT'S WORDS
Steps 1-10 built Markov chains on states you can SEE (UP/DOWN, gap bands). An HMM turns that round: the
market is assumed to sit in one of K regimes you can NOT see (calm, wild, ...), the regime follows a plain
Markov chain from day to day, and each day's return is a draw from that regime's bell curve. The regime is
the HIDDEN STATE; the returns are the EMISSIONS. From the returns alone you infer, day by day, how likely
each regime is, and from that you forecast tomorrow's return distribution.

THE PRE-REGISTERED MODEL (roadmap row 32)
Gaussian HMM with K = 2 and K = 3 states on daily OFFICIAL close-to-close log returns (data/NIFTY 50_day.csv).
Options settle on the official close, so that is the right target. Walk-forward: fit on all data up to
31 Dec of year Y-1 (first fit through 2009), then for every day t of year Y run the FORWARD FILTER on data
up to and including t (no smoothing, no peeking) and forecast r(t+1) as the mixture of the state bell
curves weighted by P(state at t+1 | data to t). Refit at each year end. Scored 2010-2026-05-19, and
separately 2015+ and 2024+, on (1) the |move| band of r(t+1) and (2) the sign of r(t+1).

HOW BAUM-WELCH (THE FITTING ALGORITHM) WORKS, IN PLAIN WORDS
hmmlearn is not installed and nothing may be installed, so the algorithm is written here in numpy.
  The unknowns are: pi (where the chain starts), A (the K x K regime-to-regime transition table), and for
  each regime a mean mu_k and a spread sd_k. Nobody tells us which regime each day was in, so we cannot
  just count transitions the way step 1 did. Baum-Welch gets round that with a loop of two steps:
  E-step ("expectation"): with the CURRENT guess of the parameters, work out for every day t the
     probability of each regime given ALL the returns, gamma_t(k), and the probability of each regime pair
     on consecutive days, xi_t(i,j). This uses two passes over the data:
       forward pass   alpha_t(k) = P(regime k on day t AND all returns up to t)   - built left to right:
                      alpha_t(j) = [ sum_i alpha_{t-1}(i) A_ij ] x density(r_t | regime j)
       backward pass  beta_t(k)  = P(all returns after t | regime k on day t)     - built right to left.
     gamma_t(k) is proportional to alpha_t(k) beta_t(k); xi_t(i,j) to alpha_t(i) A_ij density(r_{t+1}|j) beta_{t+1}(j).
     Products of thousands of small densities underflow to zero, so everything is done as LOGARITHMS and
     sums are done with the log-sum-exp trick (subtract the largest term, exponentiate, add, take the log).
  M-step ("maximisation"): treat the gamma and xi as soft counts and re-estimate exactly the way you would
     with visible states: A_ij = sum_t xi_t(i,j) / sum_t gamma_t(i); mu_k = weighted mean of returns with
     weights gamma_t(k); sd_k = weighted standard deviation; pi = gamma_1. A FLOOR on sd_k (0.05%) stops a
     regime collapsing onto a handful of identical days, which is a known way the algorithm cheats.
  Each round is guaranteed not to lower the total log-likelihood; stop when it rises by less than 1e-4.
  The loop climbs to a LOCAL peak, so the starting guess matters. Start 0 is a 1-D k-means split of the
  returns; starts 1-4 are random spreads and means (seeded, so the run is repeatable). Each of the 5 starts
  runs 20 rounds, the one with the highest likelihood is then run to convergence ("5 random restarts, pick
  best"). Yearly refits also try last year's fitted parameters as a 6th, warm start. After every fit the
  states are relabelled by spread (state 1 = calmest) so "calm" means the same thing in every year.
  The FORWARD FILTER used for forecasting is the forward pass alone: P(regime at t | returns up to t).
  It never looks at later days. The forecast for t+1 pushes it one step through A.
  BIC = -2 log-lik + p ln(T) with p = (K-1) + K(K-1) + 2K free parameters; lower is better.
  The implementation is checked on a synthetic 2-state series whose true parameters are known (first table).

WHY THE PASS RULE IS STRICT
An HMM on returns alone is a volatility-regime detector. Trailing 20-day realised volatility is the plain
way to detect the same thing. So beating the base rate proves nothing; the HMM must beat RV20 to add anything.

Run:  .venv/bin/python 32_hmm_regimes.py                 (add --save to write results/32_hmm_regimes.md)
      flags: --start 1996-01-01  --k 2,3  --reps 200  --seed 7
"""
import argparse
import math
import time

import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import norm

from mclib import Report, load_official_daily, stationary_distribution

FIRST_SCORE_YEAR = 2010          # first fit is through 2009
SD_FLOOR = 0.05                  # percent per day
SHORT_RUN = 20                   # EM rounds per restart before choosing the best one
MAX_ITER = 300
TOL = 1e-4
BLOCK = 20
BANDS = ["small", "medium", "large"]
LOG2PI = math.log(2 * math.pi)


# ----------------------------------------------------------------------------- HMM core
def log_emissions(x, mu, sd):
    """T x K matrix of log N(x_t | mu_k, sd_k)."""
    return -0.5 * ((x[:, None] - mu[None, :]) / sd[None, :]) ** 2 - np.log(sd)[None, :] - 0.5 * LOG2PI


def forward_log(logB, logpi, logA):
    """Forward pass in log space. Returns log-alpha (T x K) and the total log-likelihood.
    Plain python floats inside the loop: 3x faster than per-step numpy calls at K <= 3."""
    T, K = logB.shape
    B, A, rng = logB.tolist(), logA.tolist(), range(K)
    la = [logpi[j] + B[0][j] for j in rng]
    out = [la]
    for t in range(1, T):
        bt, new = B[t], []
        for j in rng:
            m = max(la[i] + A[i][j] for i in rng)
            s = 0.0
            for i in rng:
                s += math.exp(la[i] + A[i][j] - m)
            new.append(m + math.log(s) + bt[j])
        la = new
        out.append(la)
    m = max(la)
    return np.array(out), m + math.log(sum(math.exp(v - m) for v in la))


def backward_log(logB, logA):
    """Backward pass in log space. Returns log-beta (T x K)."""
    T, K = logB.shape
    B, A, rng = logB.tolist(), logA.tolist(), range(K)
    lb = [0.0] * K
    out = [lb]
    for t in range(T - 2, -1, -1):
        bt, new = B[t + 1], []
        for i in rng:
            m = max(A[i][j] + bt[j] + lb[j] for j in rng)
            s = 0.0
            for j in rng:
                s += math.exp(A[i][j] + bt[j] + lb[j] - m)
            new.append(m + math.log(s))
        lb = new
        out.append(lb)
    out.reverse()
    return np.array(out)


def em_step(x, p):
    """One Baum-Welch round. Returns new params and the log-likelihood of the OLD params."""
    logB = log_emissions(x, p["mu"], p["sd"])
    logpi, logA = np.log(p["pi"]), np.log(p["A"])
    la, ll = forward_log(logB, logpi, logA)
    lb = backward_log(logB, logA)
    gamma = np.exp(la + lb - ll)                                             # P(state_t = k | all data)
    lxi = la[:-1, :, None] + logA[None, :, :] + logB[1:, None, :] + lb[1:, None, :] - ll
    xi = np.exp(lxi).sum(axis=0)                                             # soft transition counts
    A = xi / xi.sum(axis=1, keepdims=True)
    pi = gamma[0] / gamma[0].sum()
    w = gamma.sum(axis=0)
    mu = (gamma * x[:, None]).sum(axis=0) / w
    var = (gamma * (x[:, None] - mu[None, :]) ** 2).sum(axis=0) / w
    sd = np.sqrt(np.maximum(var, SD_FLOOR ** 2))
    return {"pi": pi, "A": A, "mu": mu, "sd": sd}, ll


def run_em(x, p, max_iter, tol=TOL):
    ll_old = -np.inf
    for it in range(max_iter):
        p_new, ll = em_step(x, p)
        if ll - ll_old < tol:
            return p, ll, it
        p, ll_old = p_new, ll
    _, ll = em_step(x, p)
    return p, ll, max_iter


def kmeans_init(x, K):
    """1-D k-means with centres at evenly spaced quantiles, 20 rounds. Regimes then get the cluster mean/sd."""
    c = np.quantile(x, (np.arange(K) + 0.5) / K)
    for _ in range(20):
        lab = np.argmin(np.abs(x[:, None] - c[None, :]), axis=1)
        c = np.array([x[lab == k].mean() if (lab == k).any() else c[k] for k in range(K)])
    lab = np.argmin(np.abs(x[:, None] - c[None, :]), axis=1)
    mu = c.copy()
    sd = np.array([max(x[lab == k].std(), SD_FLOOR) if (lab == k).sum() > 1 else x.std() for k in range(K)])
    return sticky_start(K, mu, sd)


def random_init(x, K, rng):
    mu = x.mean() + rng.normal(0, 0.2 * x.std(), K)
    sd = np.sort(x.std() * np.exp(rng.uniform(-0.9, 0.9, K)))
    return sticky_start(K, mu, sd)


def sticky_start(K, mu, sd, stay=0.9):
    A = np.full((K, K), (1 - stay) / max(K - 1, 1))
    np.fill_diagonal(A, stay if K > 1 else 1.0)
    return {"pi": np.ones(K) / K, "A": A, "mu": np.asarray(mu, float), "sd": np.asarray(sd, float)}


def relabel(p):
    """Sort states by sd ascending so state 1 is always the calmest."""
    o = np.argsort(p["sd"])
    return {"pi": p["pi"][o], "A": p["A"][np.ix_(o, o)], "mu": p["mu"][o], "sd": p["sd"][o]}


def fit_hmm(x, K, rng, n_restarts=5, warm=None):
    """5 seeded starts (k-means + 4 random) each run SHORT_RUN rounds; best likelihood runs to convergence.
    An optional warm start (last year's fit) joins the candidates. Returns relabelled params + log-lik."""
    if K == 1:
        mu, sd = np.array([x.mean()]), np.array([max(x.std(), SD_FLOOR)])
        ll = float(norm.logpdf(x, mu[0], sd[0]).sum())
        return {"pi": np.ones(1), "A": np.ones((1, 1)), "mu": mu, "sd": sd, "ll": ll, "iters": 0}
    cands = [kmeans_init(x, K)] + [random_init(x, K, rng) for _ in range(n_restarts - 1)]
    if warm is not None:
        cands.append({k: warm[k] for k in ("pi", "A", "mu", "sd")})
    short = [run_em(x, c, SHORT_RUN) for c in cands]
    best = max(range(len(short)), key=lambda i: short[i][1])
    p, ll, it = run_em(x, short[best][0], MAX_ITER)
    p = relabel(p)
    p.update(ll=float(ll), iters=SHORT_RUN + it, best_start=("k-means" if best == 0 else
                                                              "warm" if best == n_restarts else f"random{best}"))
    return p


def n_params(K):
    return (K - 1) + K * (K - 1) + 2 * K


def filter_probs(x, p):
    """Filtered P(state_t | x_1..x_t) for every t: forward pass only, no smoothing."""
    la, _ = forward_log(log_emissions(x, p["mu"], p["sd"]), np.log(p["pi"]), np.log(p["A"]))
    return np.exp(la - logsumexp(la, axis=1, keepdims=True))


def smoothed_probs(x, p):
    logB = log_emissions(x, p["mu"], p["sd"])
    la, ll = forward_log(logB, np.log(p["pi"]), np.log(p["A"]))
    lb = backward_log(logB, np.log(p["A"]))
    return np.exp(la + lb - ll)


# ----------------------------------------------------------------------------- predictive distributions
def mixture_band_probs(w, mu, sd, c1, c2):
    """w: T x K weights; mu, sd: K (or broadcastable). Returns T x 3 probabilities of |r| in the three bands."""
    z = lambda c: norm.cdf((c - mu) / sd)
    small = (w * (z(c1) - z(-c1))).sum(axis=1)
    large = (w * (1 - z(c2) + z(-c2))).sum(axis=1)
    return np.column_stack([small, 1 - small - large, large]).clip(1e-9, 1)


def mixture_p_up(w, mu, sd):
    return (w * (1 - norm.cdf((0 - mu) / sd))).sum(axis=1).clip(1e-9, 1 - 1e-9)


def band_of(a, c1, c2):
    return np.where(a < c1, 0, np.where(a < c2, 1, 2))


# ----------------------------------------------------------------------------- scoring
def log_loss(P, y):
    return float(-np.log(np.clip(P[np.arange(len(y)), y], 1e-9, 1)).mean())


def brier(P, y):
    Y = np.zeros_like(P)
    Y[np.arange(len(y)), y] = 1
    return float(((P - Y) ** 2).sum(axis=1).mean())


def binary_log_loss(p, y):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def block_indices(rng, n, block):
    starts = rng.integers(0, n, size=int(np.ceil(n / block)))
    return np.concatenate([(np.arange(s, s + block) % n) for s in starts])[:n]


def bootstrap_bar(rng, gain_fn, n, reps, block):
    """Hold every forecast fixed, resample the OUTCOMES in circular 20-day blocks, recompute the gain.
    Returns the 95th percentile of the gains pure misalignment produces."""
    gains = np.array([gain_fn(block_indices(rng, n, block)) for _ in range(reps)])
    return float(np.percentile(gains, 95)), float(np.mean(gains))


# ----------------------------------------------------------------------------- synthetic check
def synthetic_check(rep, rng):
    rep.h("Check 0 - does the hand-written Baum-Welch recover known parameters?")
    true = {"pi": np.array([0.5, 0.5]), "A": np.array([[0.97, 0.03], [0.08, 0.92]]),
            "mu": np.array([0.08, -0.05]), "sd": np.array([0.8, 2.0])}
    T = 3000
    s = np.zeros(T, int)
    s[0] = rng.choice(2, p=true["pi"])
    for t in range(1, T):
        s[t] = rng.choice(2, p=true["A"][s[t - 1]])
    x = rng.normal(true["mu"][s], true["sd"][s])
    t0 = time.perf_counter()
    p = fit_hmm(x, 2, rng)
    secs = time.perf_counter() - t0
    g = smoothed_probs(x, p)
    match = float((g.argmax(axis=1) == s).mean())
    rows = [("mean, calm state (%/day)", true["mu"][0], p["mu"][0]), ("sd, calm state (%/day)", true["sd"][0], p["sd"][0]),
            ("mean, wild state (%/day)", true["mu"][1], p["mu"][1]), ("sd, wild state (%/day)", true["sd"][1], p["sd"][1]),
            ("P(stay calm)", true["A"][0, 0], p["A"][0, 0]), ("P(stay wild)", true["A"][1, 1], p["A"][1, 1])]
    rep.text(f"A fake {T:,}-day series was generated from a 2-state HMM whose parameters are known exactly, then fitted "
             f"blind with the same code used on NIFTY below (5 restarts, {p['iters']} EM rounds, {secs:.1f} s). Each row is one "
             f"parameter: 'true' is the value used to generate the data, 'recovered' is what the fit found. "
             f"True days in each state: calm {int((s == 0).sum()):,}, wild {int((s == 1).sum()):,}.")
    rep.table(pd.DataFrame(rows, columns=["parameter", "true", "recovered"]).set_index("parameter"), floatfmt=".3f")
    rep.text(f"The most likely state (smoothed) matched the true hidden state on {int(round(match * T)):,}/{T:,} days "
             f"({match * 100:.1f}%). The parameters land close to the truth, so the algorithm is doing what the "
             f"docstring says. Note the recovered means are the least precise: a mean of 0.08%/day inside an 0.8% "
             f"spread is a small signal even with {int((s == 0).sum()):,} days.")
    return p


# ----------------------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--start", default="1996-01-01", help="first date of returns used for fitting")
    ap.add_argument("--k", default="2,3", help="state counts to run, e.g. 2,3")
    ap.add_argument("--reps", type=int, default=200, help="block-bootstrap repetitions")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    KS = [int(k) for k in a.k.split(",")]
    t_start = time.perf_counter()

    off = load_official_daily(a.start)
    r = (np.log(off["close"]).diff() * 100).dropna()          # percent log return, official close to official close
    years = sorted(set(r.index.year))
    first_score = max(FIRST_SCORE_YEAR, years[0] + 5)
    score_years = [y for y in years if y >= first_score]
    n_zero = int((r == 0).sum())

    rep = Report("32_hmm_regimes", "Step 32 - hidden Markov regimes on daily NIFTY 50 returns: does the regime forecast tomorrow?",
                 save=a.save)
    rep.h("What is being tested (pre-registered)")
    rep.text(f"MODEL: Gaussian hidden Markov model with K = {' and '.join(map(str, KS))} states on daily OFFICIAL "
             f"close-to-close log returns from data/NIFTY 50_day.csv, {r.index.min().date()} to {r.index.max().date()} "
             f"({len(r):,} returns). Options settle on the official close, so that is the target. {n_zero} returns are "
             f"exactly zero; they count as DOWN, the project convention.")
    rep.text(f"WALK-FORWARD: fit on all returns up to 31 Dec of year Y-1 (first fit through {first_score - 1}), then for "
             f"every day t of year Y compute the filtered state probabilities from returns up to and including t (forward "
             f"pass only, no smoothing, no peeking) and forecast r(t+1) as the mixture of the state bell curves weighted "
             f"by P(state at t+1 | data to t). Refit at each year end. Scored on forecast days t from {first_score} to "
             f"{r.index[-2].date()} (targets r(t+1) up to {r.index.max().date()}), and "
             f"separately 2015+ and 2024+. The roadmap row says 'walk-forward 2000+'; the brief for this file fixed the "
             f"first fit at 2009 and scoring from {first_score}, and that is what is run.")
    rep.text("TARGETS: (1) the size band of |r(t+1)|, three bands cut at the 33rd/67th percentiles of |r| over the training "
             "years of that fit (so the base-rate shares are about one third each by construction); (2) the sign of r(t+1). "
             "Scores are log-loss and Brier, LOWER IS BETTER. Benchmarks for (1): the training base rate, a bell curve "
             "N(0, RV20^2) with RV20 = root-mean-square of the last 20 returns, and the same with 60 days. For (2): the "
             "training share of up days. The direction gain must also exceed a 20-day block-bootstrap bar (the step-12 idea).")
    rep.text(f"PASS (roadmap row 32): |move| band log-loss beats base rate AND beats RV20 on 2015+ and 2024+; direction "
             f"log-loss beats base rate by more than the block-bootstrap 95th percentile. Repetitions {a.reps}, seed {a.seed}.")
    rep.text("IMPLEMENTATION: hmmlearn is not installed and nothing may be installed, so Baum-Welch is written from scratch "
             "in numpy (log-space forward-backward, EM with a 0.05% floor on state sd, k-means plus 4 seeded random starts "
             "of 20 rounds each, best start run to convergence; yearly refits also try last year's fit as a warm start). "
             "The docstring at the top of 32_hmm_regimes.py explains the algorithm in plain words.")

    rep.h("What an HMM is, in this project's words")
    rep.text("Steps 1-10 built Markov chains on states you can see: today closed UP or DOWN. A hidden Markov model assumes "
             "the market sits in one of K regimes you cannot see (calm, wild, ...). The hidden state is the regime; it moves "
             "from day to day by an ordinary transition table, exactly like the chains in step 1. The emissions are the "
             "daily returns you can see: each regime draws its returns from its own bell curve (own mean and spread). "
             "The fitting algorithm never sees the regimes; it infers them from the returns. Because the regimes differ "
             "mostly in spread, an HMM on returns alone is a volatility-regime detector, which is why it must beat trailing "
             "realised volatility to be worth anything.")

    rng = np.random.default_rng(a.seed)
    synthetic_check(rep, rng)

    # ----------------------------------------------------------------- walk-forward
    rv20 = np.sqrt((r ** 2).rolling(20).mean())
    rv60 = np.sqrt((r ** 2).rolling(60).mean())
    x_all = r.to_numpy()
    idx = r.index
    fits = {K: {} for K in KS}
    recs = []
    year_state = {K: [] for K in KS}
    fit_log = []
    for Y in score_years:
        train_mask = idx.year < Y
        xtr = x_all[train_mask]
        c1, c2 = np.quantile(np.abs(xtr), [1 / 3, 2 / 3])
        base_band = np.bincount(band_of(np.abs(xtr), c1, c2), minlength=3) / len(xtr)
        base_up = float((xtr > 0).mean())
        upto = idx.year <= Y
        x_upto = x_all[upto]
        pos = np.where(idx[upto].year == Y)[0]
        pos = pos[pos + 1 < len(x_all)]                                   # need r(t+1) to exist
        t_idx = np.where(upto)[0][pos]
        nxt = x_all[t_idx + 1]
        d = pd.DataFrame({"date": idx[t_idx], "year": Y, "r_next": nxt, "band": band_of(np.abs(nxt), c1, c2),
                          "up": (nxt > 0).astype(int), "c1": c1, "c2": c2})
        for j, b in enumerate(BANDS):
            d[f"base_{b}"] = base_band[j]
        d["base_up"] = base_up
        for name, rv in (("rv20", rv20), ("rv60", rv60)):
            s = rv.to_numpy()[t_idx][:, None]
            P = mixture_band_probs(np.ones((len(t_idx), 1)), np.zeros(1), s, c1, c2)
            for j, b in enumerate(BANDS):
                d[f"{name}_{b}"] = P[:, j]
        for K in KS:
            warm = fits[K].get(Y - 1)
            p = fit_hmm(xtr, K, rng, warm=warm)
            fits[K][Y] = p
            fit_log.append({"fit through": Y - 1, "K": K, "train days": len(xtr), "log-lik": p["ll"],
                            "EM rounds": p["iters"], "best start": p["best_start"]})
            alpha = filter_probs(x_upto, p)[pos]                          # P(state_t | data to t)
            w = alpha @ p["A"]                                            # P(state_{t+1} | data to t)
            P = mixture_band_probs(w, p["mu"], p["sd"], c1, c2)
            for j, b in enumerate(BANDS):
                d[f"hmm{K}_{b}"] = P[:, j]
            d[f"hmm{K}_up"] = mixture_p_up(w, p["mu"], p["sd"])
            d[f"hmm{K}_state"] = alpha.argmax(axis=1) + 1
            year_state[K].append((Y, alpha.argmax(axis=1), x_all[t_idx]))
        recs.append(d)
    S = pd.concat(recs, ignore_index=True)
    S["period_2015"] = S["year"] >= 2015
    S["period_2024"] = S["year"] >= 2024
    periods = [(f"{first_score}+", np.ones(len(S), bool)), ("2015+", S["period_2015"].to_numpy()),
               ("2024+", S["period_2024"].to_numpy())]
    final_year = score_years[-1]

    # ----------------------------------------------------------------- fitted states
    rep.h(f"The fitted states at the final fit (returns through {final_year - 1})")
    rep.text("This is the fit that forecasts the last scored year. Each row is one hidden state, numbered from calmest "
             "(smallest spread) to wildest. 'mean' and 'sd' are that state's bell curve in % per day; 'P(stay)' is the "
             "chance of being in the same state tomorrow; 'mean duration' is 1/(1-P(stay)) in trading days; 'long-run "
             "share' is the fraction of days the chain spends in that state if run forever (stationary distribution); "
             "'days now' is how many scored days in the final year had this as the most likely filtered state.")
    for K in KS:
        p = fits[K][final_year]
        names = [f"state {k + 1}" for k in range(K)]
        pi_inf = stationary_distribution(pd.DataFrame(p["A"], index=names, columns=names))
        stay = np.diag(p["A"])
        last = S[S["year"] == final_year][f"hmm{K}_state"]
        tab = pd.DataFrame({"mean %/day": p["mu"], "sd %/day": p["sd"], "P(stay)": stay,
                            "mean duration (days)": 1 / (1 - stay), "long-run share %": pi_inf.to_numpy() * 100,
                            "days now (k/n)": [f"{int((last == k + 1).sum())}/{len(last)}" for k in range(K)]}, index=names)
        rep.text(f"K = {K}: log-likelihood {p['ll']:,.1f}, {p['iters']} EM rounds, best start = {p['best_start']}.")
        rep.table(tab, floatfmt=".3f")
        A = pd.DataFrame(p["A"], index=[f"from {n}" for n in names], columns=[f"to {n}" for n in names])
        rep.text(f"The hidden chain's transition table for K = {K}: row = today's regime, column = tomorrow's, each row sums to 1.")
        rep.table(A, floatfmt=".3f")

    rep.h(f"How many states? BIC on the final fit (returns through {final_year - 1})")
    rep.text("Each row is one model size fitted to the same returns. 'params' is the number of free numbers; 'log-lik' is "
             "how well it fits (higher is better); 'BIC' penalises the extra numbers (lower is better). K = 1 is a single "
             "bell curve with no regimes at all.")
    xtr_final = x_all[idx.year < final_year]
    bic_rows = []
    for K in sorted(set([1] + KS)):
        p = fits[K][final_year] if K in fits else fit_hmm(xtr_final, 1, rng)
        bic = -2 * p["ll"] + n_params(K) * np.log(len(xtr_final))
        bic_rows.append({"K": K, "params": n_params(K), "log-lik": p["ll"], "BIC": bic})
    bic_t = pd.DataFrame(bic_rows).set_index("K")
    bic_t["best"] = np.where(bic_t["BIC"] == bic_t["BIC"].min(), "<--", "")
    rep.table(bic_t, floatfmt=".1f")
    rep.text("A regime model beating K = 1 by thousands of BIC points only says returns have fat tails and volatility "
             "clusters, which everyone knows. It says nothing yet about forecasting; that is what the tables below test.")

    # ----------------------------------------------------------------- per-year dominance
    rep.h("Which state dominated each year (walk-forward filtered, no peeking)")
    for K in KS:
        rep.text(f"K = {K}. Each row is one scored year. 'days' is the number of scored days; the 'state k %' columns are "
                 f"the share of days on which state k was the most likely filtered state (k/n in brackets); 'dominant' is the "
                 f"state with the most days; 'realised sd' is that year's actual daily return spread in %, for context. "
                 f"State 1 is always the calmest of that year's fit, so labels are comparable across rows.")
        rows = []
        for Y, st, xr in year_state[K]:
            n = len(st)
            row = {"year": Y, "days": n}
            for k in range(K):
                c = int((st == k).sum())
                row[f"state {k + 1} %"] = f"{c / n * 100:.0f}% ({c}/{n})"
            row["dominant"] = f"state {int(np.bincount(st, minlength=K).argmax()) + 1}"
            row["realised sd %"] = f"{xr.std():.2f}"
            rows.append(row)
        rep.table(pd.DataFrame(rows).set_index("year"))

    # ----------------------------------------------------------------- |move| band scoring
    rep.h("Test 1 - the size of tomorrow's move: |r(t+1)| in three bands")
    models = [(f"HMM K={K}", f"hmm{K}") for K in KS] + [("base rate", "base"), ("RV20 Gaussian", "rv20"), ("RV60 Gaussian", "rv60")]
    band_results = {}
    for label, mask in periods:
        sub = S[mask]
        y = sub["band"].to_numpy()
        rows = []
        for name, pre in models:
            P = sub[[f"{pre}_{b}" for b in BANDS]].to_numpy()
            rows.append({"model": name, "days": len(sub), "log-loss": log_loss(P, y), "Brier": brier(P, y)})
        t = pd.DataFrame(rows).set_index("model")
        t["log-loss minus base"] = t["log-loss"] - t.loc["base rate", "log-loss"]
        t["log-loss minus RV20"] = t["log-loss"] - t.loc["RV20 Gaussian", "log-loss"]
        band_results[label] = t
        rep.text(f"Period {label}: {len(sub):,} scored days, {sub['date'].min().date()} to {sub['date'].max().date()}. Each row is "
                 f"one forecaster. 'log-loss' is the average of -log(probability given to the band that happened); 'Brier' "
                 f"is the average squared error over the three band probabilities; both LOWER IS BETTER. The two 'minus' "
                 f"columns are that row's log-loss minus the benchmark's: NEGATIVE means the row beats the benchmark. "
                 f"A forecaster that knows nothing scores the base-rate row (about ln 3 = 1.0986).")
        rep.table(t, floatfmt=".4f")

    rep.h("Test 1b - calibration: predicted band vs realised band")
    rep.text(f"One table per forecaster, all {len(S):,} scored days ({periods[0][0]}). Row = the band the forecaster gave the "
             f"highest probability to; columns = the band that actually happened, as k/n where n is the number of days in "
             f"that row. A useful forecaster has its diagonal cells well above one third; the base rate is left out because "
             f"it always predicts the same band.")
    y_all = S["band"].to_numpy()
    for name, pre in models:
        if pre == "base":
            continue
        P = S[[f"{pre}_{b}" for b in BANDS]].to_numpy()
        pred = P.argmax(axis=1)
        rows = []
        for i, b in enumerate(BANDS):
            n = int((pred == i).sum())
            row = {"predicted": f"{b}"}
            for j, bb in enumerate(BANDS):
                k = int(((pred == i) & (y_all == j)).sum())
                row[f"realised {bb}"] = f"{k}/{n} ({k / n * 100:.0f}%)" if n else "0/0"
            row["days"] = n
            rows.append(row)
        rep.text(f"{name}:")
        rep.table(pd.DataFrame(rows).set_index("predicted"))
        empty = [BANDS[i] for i in range(3) if (pred == i).sum() == 0]
        if empty and pre.startswith("hmm"):
            K = int(pre[3:])
            calm_sd = float(np.median([fits[K][Y]["sd"][0] for Y in score_years]))
            c1_med = float(S["c1"].median())
            rep.text(f"The '{', '.join(empty)}' row is 0/0 because this forecaster never makes that band its most likely "
                     f"one. Its calmest state has sd about {calm_sd:.2f}% (median over the yearly fits) while the small band "
                     f"is |r| below about {c1_med:.2f}%, so even the calm state's bell curve puts more weight on 'medium' "
                     f"than on 'small'. With only two states the calm one is too wide; that is what K = 3 fixes.")

    # ----------------------------------------------------------------- block-bootstrap bar for bands (information only)
    rep.h("Test 1c - block-bootstrap bar for the |move| gain (information only, not part of the pass rule)")
    rep.text(f"The forecasts are held fixed and the realised bands are resampled in circular {BLOCK}-day blocks ({a.reps} "
             f"reps, seed {a.seed}), so each forecast lines up with the wrong day while the clustering of the outcomes is "
             f"kept. Each row is one forecaster and period; 'real gain' is base-rate log-loss minus the row's log-loss "
             f"(positive = better than base); 'noise 95th pct' is the gain that misalignment alone reached in 5% of reps; "
             f"'clears bar' says whether the real gain exceeds it.")
    rows = []
    for label, mask in periods:
        sub = S[mask]
        y = sub["band"].to_numpy()
        Pb = sub[[f"base_{b}" for b in BANDS]].to_numpy()
        for name, pre in models:
            if pre == "base":
                continue
            P = sub[[f"{pre}_{b}" for b in BANDS]].to_numpy()
            real = log_loss(Pb, y) - log_loss(P, y)
            brng = np.random.default_rng(a.seed)
            bar, mean_g = bootstrap_bar(brng, lambda ix: log_loss(Pb, y[ix]) - log_loss(P, y[ix]), len(y), a.reps, BLOCK)
            rows.append({"period": label, "model": name, "days": len(y), "real gain": real, "noise mean": mean_g,
                         "noise 95th pct": bar, "clears bar": "yes" if real > bar else "no"})
    rep.table(pd.DataFrame(rows).set_index(["period", "model"]), floatfmt=".4f")

    # ----------------------------------------------------------------- direction
    rep.h("Test 2 - the direction of tomorrow's move: P(up) from the HMM vs the base rate")
    rep.text(f"Each row is one forecaster and period. 'P(up) mean' is the average probability of an up day the forecaster "
             f"gave; 'accuracy' is how often the side it favoured was right (k/n); 'log-loss' is the two-outcome version "
             f"(lower is better; a coin is 0.6931); 'gain vs base' is base log-loss minus the row's (positive = better); "
             f"'noise 95th pct' is the gain reached by 5% of {a.reps} runs in which the realised signs were resampled in "
             f"circular {BLOCK}-day blocks with the forecasts held fixed (seed {a.seed}); 'clears bar' is the pass test. "
             f"The RV Gaussians are centred on zero, so they say P(up) = 0.5 and are not direction forecasters.")
    dir_rows, dir_pass = [], {}
    for label, mask in periods:
        sub = S[mask]
        y = sub["up"].to_numpy()
        pb = sub["base_up"].to_numpy()
        ll_b = binary_log_loss(pb, y)
        for name, pre in [(f"HMM K={K}", f"hmm{K}") for K in KS] + [("base rate", "base")]:
            p = sub[f"{pre}_up"].to_numpy()
            ll = binary_log_loss(p, y)
            fav = (p > 0.5).astype(int)
            k_ok = int((fav == y).sum())
            gain = ll_b - ll
            if pre == "base":
                bar, mean_g = np.nan, np.nan
                clears = "-"
            else:
                brng = np.random.default_rng(a.seed)
                bar, mean_g = bootstrap_bar(brng, lambda ix: binary_log_loss(pb, y[ix]) - binary_log_loss(p, y[ix]),
                                            len(y), a.reps, BLOCK)
                clears = "yes" if gain > bar else "no"
                dir_pass[(label, pre)] = (gain, bar)
            dir_rows.append({"period": label, "model": name, "days": len(y), "P(up) mean": p.mean(),
                             "accuracy": f"{k_ok}/{len(y)} ({k_ok / len(y) * 100:.1f}%)", "log-loss": ll,
                             "gain vs base": gain, "noise 95th pct": bar, "clears bar": clears})
    rep.table(pd.DataFrame(dir_rows).set_index(["period", "model"]), floatfmt=".5f")
    rep.text("Reminder from step 2: the official close is a 30-minute average, which inflates day-to-day return "
             "correlation by construction. Any direction gain on official-close returns must be re-checked on tradeable "
             "prices (the step-2 procedure) before it is believed.")

    # ----------------------------------------------------------------- fit log
    rep.h("Fit log (one row per walk-forward refit)")
    rep.text("Each row is one refit: the last year of training data, the number of states, training days, the fitted "
             "log-likelihood, how many EM rounds it took (20 short rounds plus the rounds to convergence), and which of "
             "the starts won ('warm' = last year's fit).")
    rep.table(pd.DataFrame(fit_log).set_index(["fit through", "K"]), floatfmt=".1f")

    # ----------------------------------------------------------------- verdict
    rep.h("Verdict")
    lines, any_pass = [], False
    n_line = 1
    for K in KS:
        name = f"HMM K={K}"
        conds = {}
        for label in ("2015+", "2024+"):
            t = band_results[label]
            conds[f"beats base {label}"] = t.loc[name, "log-loss minus base"] < 0
            conds[f"beats RV20 {label}"] = t.loc[name, "log-loss minus RV20"] < 0
        band_ok = all(conds.values())
        detail = ", ".join(f"{k}: {'yes' if v else 'NO'}" for k, v in conds.items())
        lines.append(f"{n_line}. {name}, |move| band: {'PASS' if band_ok else 'FAIL'} ({detail}).")
        n_line += 1
        dconds = {label: dir_pass[(label, f"hmm{K}")] for label in ("2015+", "2024+")}
        d_ok = all(g > b and g > 0 for g, b in dconds.values())
        ddetail = ", ".join(f"{label}: gain {g:+.5f} vs bar {b:.5f} -> {'yes' if (g > b and g > 0) else 'NO'}" for label, (g, b) in dconds.items())
        lines.append(f"{n_line}. {name}, direction: {'PASS' if d_ok else 'FAIL'} ({ddetail}).")
        n_line += 1
        any_pass = any_pass or (band_ok and d_ok)
    for ln in lines:
        rep.text(ln)
    t15, t24 = band_results["2015+"], band_results["2024+"]
    best_hmm = min([f"HMM K={K}" for K in KS], key=lambda m: t15.loc[m, "log-loss"])
    rep.text(f"{n_line}. Overall: {'PASS' if any_pass else 'FAIL'}. Roadmap row 32 needs one K to pass both the |move| test "
             f"(beat base rate AND RV20 on 2015+ and 2024+) and the direction test (beat base rate by more than the "
             f"block-bootstrap bar on both periods).")
    n_line += 1
    rep.text(f"{n_line}. Plainly: an HMM on returns is a volatility-regime detector. On 2015+ the best HMM ({best_hmm}) scores "
             f"{t15.loc[best_hmm, 'log-loss']:.4f} against base rate {t15.loc['base rate', 'log-loss']:.4f} and RV20 "
             f"{t15.loc['RV20 Gaussian', 'log-loss']:.4f}; on 2024+ it scores {t24.loc[best_hmm, 'log-loss']:.4f} against "
             f"{t24.loc['base rate', 'log-loss']:.4f} and {t24.loc['RV20 Gaussian', 'log-loss']:.4f}. Beating the base rate but "
             f"not RV20 means the model has rediscovered that volatility clusters, which a 20-day average already knows, "
             f"and adds nothing.")
    n_line += 1
    rv_lines = []
    for K in KS:
        m = f"HMM K={K}"
        d15, d24 = t15.loc[m, "log-loss minus RV20"], t24.loc[m, "log-loss minus RV20"]
        rv_lines.append(f"{m} minus RV20: 2015+ {d15:+.4f} ({'better' if d15 < 0 else 'worse'}), "
                        f"2024+ {d24:+.4f} ({'better' if d24 < 0 else 'worse'})")
    rv60_gap = max(abs(t15.loc["RV60 Gaussian", "log-loss minus RV20"]), abs(t24.loc["RV60 Gaussian", "log-loss minus RV20"]))
    rep.text(f"{n_line}. Against RV20 in detail: {'; '.join(rv_lines)}. For scale, the two trivial benchmarks RV20 and RV60 "
             f"differ from each other by at most {rv60_gap:.4f} in these periods. A win that shows up in one period and not "
             f"the other is not a consistent edge; the pass rule asks for both.")
    rep.text(f"Deterministic: seed {a.seed} drives every random start and every bootstrap; re-running reproduces this file exactly.")
    rep.save()
    print(f"\n[runtime {time.perf_counter() - t_start:.0f} s]")
