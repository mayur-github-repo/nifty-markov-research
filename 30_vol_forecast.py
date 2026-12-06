"""
Step 30 - can a volatility forecast size a short straddle better than the VIX alone?

THE QUESTION
Direction is dead in this project (steps 1-19). Volatility SIZE is the one thing that looked predictable
everywhere. This script asks the pre-registered question of roadmap row 30: does a forecast of tomorrow's
move size, built from India VIX plus trailing realised vol, beat (a) the base rate, (b) the VIX alone and
(c) 20-day realised vol alone out of sample, and does sizing a 1-day short straddle by it add anything
over sizing by the VIX alone? A short straddle that makes money on every day is NOT forecast skill: it is
the variance risk premium (implied vol above realised vol), which the VIX alone already gives you.

PRE-REGISTERED DESIGN (fixed before the first number was looked at)
    target        |r(t+1)| where r is the OFFICIAL close-to-close % return from data/NIFTY 50_day.csv.
                  The official close is the target because index options settle on it.
    bands         small / medium / large, cut at the 33rd and 67th percentiles of |r(t+1)| on TRAIN only.
    features      known at close t: log VIX(t); 5-day VIX change log(VIX(t)/VIX(t-5)); log RV20 (std of r
                  over the trailing 20 days incl. t); log RV5 (same, 5 days); |r(t)|; |session(t)| =
                  |close(t)/open(t) - 1| from the same daily file.
    models        fit on TRAIN only: (a) base rate = TRAIN band shares; (b) VIX-alone: multinomial
                  logistic on log VIX; (c) RV20-alone: multinomial logistic on log RV20; (d) full:
                  multinomial logistic on all six features; (e) lookup: VIX tercile (cuts on TRAIN VIX)
                  -> band frequencies k/n.  Neither sklearn nor statsmodels is installed in .venv, so the
                  logistic models are a plain numpy softmax (reference class 'small', features standardised
                  on TRAIN, L2 weight 0.001 on the non-intercept coefficients, fixed in advance and not
                  tuned), minimised with scipy L-BFGS using an analytic gradient. Deterministic.
    split         TRAIN = --start (2010-01-01) .. day before --test-from; TEST = --test-from (2024-01-01)
                  .. end of the daily file (2026-05-19).
    scoring       on TEST: log-loss (mean -ln p of the realised band, p floored at 1e-9) and Brier (sum over
                  the 3 bands of (p - 1[band])^2, mean over days), same discipline as step 11. Paired
                  bootstrap of the per-day log-loss difference, 2,000 draws, seed 7, 95% interval.
    trade         1-day short ATM straddle, K = S(t), priced by Black-Scholes with sigma = VIX(t)/100,
                  T = 1/252, r = 6.5%, q = 1.2%. Payoff at expiry / S(t) = |r(t+1)| exactly, so
                  P&L (% of spot) = premium - |r(t+1)| - 2 x cost, cost 0.10% per leg (--cost).
                  Variants: (1) constant size every TEST day; (2) trade only on days the VIX-alone model
                  puts its highest probability on 'small'; (3) same with the full model; (4) same with
                  RV20-alone. Untraded days contribute 0.
    PASS          (roadmap row 30) full beats base rate AND VIX-alone AND RV20-alone by TEST log-loss, AND
                  variant (3) total net > variant (2) total net on TEST.

Run:
  .venv/bin/python 30_vol_forecast.py                       print everything from the saved VIX snapshot
  .venv/bin/python 30_vol_forecast.py --refresh             re-download India VIX (^INDIAVIX) from Yahoo first
  .venv/bin/python 30_vol_forecast.py --save                also write results/30_vol_forecast.md
  flags: --start 2010-01-01, --test-from 2024-01-01, --cost 0.10 (per leg, %), --seed 7
"""
import argparse
import sys
import textwrap
from datetime import datetime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import logsumexp
from scipy.stats import norm

from mclib import DATA, Report, load_official_daily

BANDS = ["small", "medium", "large"]
FEATURES = ["log VIX", "VIX 5d change", "log RV20", "log RV5", "abs r(t)", "abs session(t)"]   # "abs" not |.|: no pipes in table cells
VIX_CSV = DATA / "INDIA VIX_yahoo_daily.csv"
VIX_TICKER = "^INDIAVIX"
IST = ZoneInfo("Asia/Kolkata")
SETTLED_HOUR = 16          # a day counts as finished only from 16:00 IST
L2 = 1e-3
RATE, DIV, T_DAY = 0.065, 0.012, 1 / 252
WRAP = 140


def say(rep: Report, text: str):
    rep.text(textwrap.fill(text, WRAP))


def kn(k, n) -> str:
    return f"{int(k)}/{int(n)} ({(k / n * 100 if n else 0):.1f}%)"


# ----------------------------------------------------------------------------- data
def refresh_snapshot():
    import yfinance as yf
    d = yf.download(VIX_TICKER, start="2007-01-01", end="2030-01-01", interval="1d", auto_adjust=False, progress=False)
    if d is None or len(d) == 0:
        sys.exit(f"Yahoo returned no rows for {VIX_TICKER}; the VIX snapshot was not written.")
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = d[["Open", "High", "Low", "Close"]].rename(columns=str.lower)
    n_raw = len(d)
    d = d[d["close"].notna() & (d["close"] > 0)]          # Yahoo's live partial day has a NaN close
    n_missing = n_raw - len(d)
    d.index.name = "date"
    now = datetime.now(IST)
    today = d.index.date == now.date()
    if now.hour < SETTLED_HOUR and today.any():   # Yahoo's row for an unfinished day is a live quote, not a close
        print(f"[{VIX_CSV.name}: {now.date()} is today and the clock reads {now:%H:%M} IST, before "
              f"{SETTLED_HOUR:02d}:00: that row is a live quote and was not saved]")
        d = d[~today]
    d.to_csv(VIX_CSV)
    print(f"[refreshed {VIX_CSV.name}: {len(d)} rows ({n_missing} dropped for missing close), "
          f"{d.index.min().date()} to {d.index.max().date()}]")


def load_vix() -> pd.Series:
    if not VIX_CSV.exists():
        sys.exit(f"{VIX_CSV} not found. Run once with --refresh to download {VIX_TICKER} from Yahoo.")
    v = pd.read_csv(VIX_CSV, parse_dates=["date"]).set_index("date").sort_index()["close"]
    return v[v.notna() & (v > 0)]


def build(start: str):
    """Official NIFTY daily closes as the spine. Returns, session moves, RV windows and the target are computed on the
    FULL spine first, so a day without a VIX print never turns a close-to-close return into a two-day return. VIX
    features are computed on the VIX series itself (5-day change = 5 VIX prints back), left-joined, and only then
    are rows with any missing feature dropped (those days are not forecastable, but they stay in the return chain).
    Cut to --start last, so the 20-day warm-up does not eat the first TRAIN month."""
    nf = load_official_daily("2007-01-01")
    vix = load_vix()
    df = nf.copy()
    df["r"] = (df["close"] / df["close"].shift(1) - 1) * 100
    df["sess"] = (df["close"] / df["open"] - 1) * 100
    df["rv20"] = df["r"].rolling(20).std()
    df["rv5"] = df["r"].rolling(5).std()
    df["log RV20"] = np.log(df["rv20"])
    df["log RV5"] = np.log(df["rv5"])
    df["abs r(t)"] = df["r"].abs()
    df["abs session(t)"] = df["sess"].abs()
    df["target"] = df["r"].abs().shift(-1)                 # |r(t+1)|: the size of tomorrow's official move
    vf = pd.DataFrame({"vix": vix, "log VIX": np.log(vix), "VIX 5d change": np.log(vix / vix.shift(5))})
    df = df.join(vf, how="left")
    after = df.index >= vix.index.min()
    info = {"nifty_days": len(df), "pre_vix": int((~after).sum()), "no_vix": int((after & df["vix"].isna()).sum()),
            "vix_first": vix.index.min().date(), "vix_last": vix.index.max().date(), "vix_rows": len(vix)}
    df = df.loc[start:].dropna(subset=FEATURES + ["target"])
    return df, info


# ----------------------------------------------------------------------------- softmax model
class Softmax:
    """Multinomial logistic regression, reference class = BANDS[0]. Features standardised on the fit sample.
    Loss = mean cross-entropy + L2/2 * sum(non-intercept coef^2). L-BFGS with analytic gradient."""
    def __init__(self, cols, l2=L2):
        self.cols, self.l2 = list(cols), l2

    def _design(self, df):
        X = (df[self.cols].values - self.mu) / self.sd
        return np.hstack([np.ones((len(X), 1)), X])

    def fit(self, df, y):
        self.mu, self.sd = df[self.cols].values.mean(0), df[self.cols].values.std(0)
        X, n, p = self._design(df), len(df), len(self.cols) + 1
        Y = np.eye(3)[y]
        mask = np.ones((p, 2)); mask[0, :] = 0                      # no penalty on the intercepts

        def f(w):
            W = w.reshape(p, 2)
            Z = np.hstack([np.zeros((n, 1)), X @ W])
            lse = logsumexp(Z, axis=1)
            loss = -(np.sum(Z * Y, axis=1) - lse).mean() + self.l2 / 2 * np.sum((W * mask) ** 2)
            P = np.exp(Z - lse[:, None])
            G = X.T @ (P - Y)[:, 1:] / n + self.l2 * W * mask
            return loss, G.ravel()

        res = minimize(f, np.zeros(p * 2), jac=True, method="L-BFGS-B", options={"maxiter": 2000, "gtol": 1e-9})
        self.W, self.converged = res.x.reshape(p, 2), bool(res.success)
        return self

    def predict(self, df):
        Z = np.hstack([np.zeros((len(df), 1)), self._design(df) @ self.W])
        return np.exp(Z - logsumexp(Z, axis=1)[:, None])


# ----------------------------------------------------------------------------- scoring
def per_day_logloss(P, y):
    return -np.log(np.clip(P[np.arange(len(y)), y], 1e-9, None))


def brier(P, y):
    return ((P - np.eye(3)[y]) ** 2).sum(axis=1).mean()


def calibration(P, y, label):
    """Rows = the band the model gives the highest probability; columns = what actually happened, as k/n."""
    pred = P.argmax(axis=1)
    rows = []
    for b in range(3):
        m = pred == b
        n = int(m.sum())
        row = {"predicted band": BANDS[b], "days": n}
        for a in range(3):
            row[f"realised {BANDS[a]}"] = kn(int((y[m] == a).sum()), n) if n else "0/0"
        rows.append(row)
    return pd.DataFrame(rows).set_index("predicted band")


# ----------------------------------------------------------------------------- straddle
def bs_straddle_pct(vix):
    """Black-Scholes ATM straddle (K = S) as % of spot, sigma = VIX/100, one trading day to expiry."""
    s = np.asarray(vix, dtype=float) / 100
    sq = s * np.sqrt(T_DAY)
    d1 = ((RATE - DIV) * T_DAY + 0.5 * s ** 2 * T_DAY) / sq
    d2 = d1 - sq
    call = np.exp(-DIV * T_DAY) * norm.cdf(d1) - np.exp(-RATE * T_DAY) * norm.cdf(d2)
    put = np.exp(-RATE * T_DAY) * norm.cdf(-d2) - np.exp(-DIV * T_DAY) * norm.cdf(-d1)
    return (call + put) * 100


def trade_stats(gross, net, traded):
    """gross/net are per-day P&L in % of spot over the whole calendar; traded is a boolean mask."""
    g, nt = gross[traded], net[traded]
    n = int(traded.sum())
    if n == 0:
        return {"days traded": kn(0, len(traded)), "mean gross %": np.nan, "mean net %": np.nan, "t (net)": np.nan,
                "hit rate (net > 0)": "0/0", "total net %": 0.0, "max drawdown %": 0.0, "worst day net %": np.nan}
    cum = np.cumsum(np.where(traded, net, 0.0))
    dd = float((np.maximum.accumulate(np.concatenate([[0.0], cum])) [1:] - cum).max())
    t = nt.mean() / (nt.std(ddof=1) / np.sqrt(n)) if n > 1 and nt.std(ddof=1) > 0 else np.nan
    return {"days traded": kn(n, len(traded)), "mean gross %": g.mean(), "mean net %": nt.mean(), "t (net)": t,
            "hit rate (net > 0)": kn((nt > 0).sum(), n), "total net %": nt.sum(), "max drawdown %": dd,
            "worst day net %": nt.min()}


def fmt_stats(d):
    out = {}
    for k, v in d.items():
        out[k] = v if isinstance(v, str) else ("n/a" if pd.isna(v) else (f"{v:+.4f}" if "net" in k or "gross" in k else f"{v:.2f}"))
    return out


# ----------------------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--refresh", action="store_true", help="re-download the India VIX snapshot from Yahoo first")
    ap.add_argument("--start", default="2010-01-01", help="first TRAIN day")
    ap.add_argument("--test-from", default="2024-01-01", help="first TEST day")
    ap.add_argument("--cost", type=float, default=0.10, help="cost per leg, %% of spot (two legs in a straddle)")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    if a.refresh:
        refresh_snapshot()

    df, info = build(a.start)
    tr = df.loc[:pd.Timestamp(a.test_from) - pd.Timedelta(days=1)]
    te = df.loc[a.test_from:]
    rep = Report("30_vol_forecast", "Step 30 - volatility forecast for premium selling", save=a.save)

    # ---------------------------------------------------------------- header / pre-registration
    rep.h("What this step tests, fixed in advance")
    say(rep, f"Data: NIFTY 50 OFFICIAL daily closes from data/NIFTY 50_day.csv, and India VIX daily closes from Yahoo "
             f"({VIX_TICKER}, snapshot data/{VIX_CSV.name}: {info['vix_rows']:,} rows, {info['vix_first']} to "
             f"{info['vix_last']}). Returns and the target are computed on the full NIFTY calendar first; the VIX is then joined on "
             f"date and days with no VIX print are dropped as forecast rows only ({info['no_vix']:,} NIFTY days since "
             f"{info['vix_first']} had no VIX print; {info['pre_vix']:,} days predate the VIX), so no close-to-close return "
             "is ever stretched across a missing day. The target is the OFFICIAL close-to-close move because index "
             "options settle on the official close, not on the last traded print.")
    say(rep, "Target: |r(t+1)|, the size of tomorrow's official close-to-close % move, cut into three bands "
             "(small / medium / large) at the 33rd and 67th percentiles of TRAIN. Features known at today's close: "
             "log VIX(t); the 5-day VIX change log(VIX(t)/VIX(t-5)), five VIX prints back; log RV20 and log RV5 (std of r over the trailing "
             "20 and 5 days); |r(t)|; |session(t)| = |close/open - 1| from the same daily file.")
    say(rep, "Models, all fit on TRAIN only: (a) base rate; (b) VIX-alone: multinomial logistic on log VIX; (c) RV20-alone: "
             "multinomial logistic on log RV20; (d) full: multinomial logistic on all six features; (e) lookup: VIX tercile "
             "-> band frequencies k/n. Neither sklearn nor statsmodels is installed, so the logistic models are a plain numpy "
             f"softmax (reference class 'small', features standardised on TRAIN, L2 weight {L2:g} on non-intercept "
             "coefficients, fixed in advance, not tuned) minimised with scipy L-BFGS and an analytic gradient.")
    say(rep, f"Split: TRAIN {tr.index.min().date()} to {tr.index.max().date()} ({len(tr):,} days); TEST "
             f"{te.index.min().date()} to {te.index.max().date()} ({len(te):,} days; the last forecast day is the day before the "
             "daily file ends, because the file's last close is that day's realised outcome). Scoring on TEST: log-loss and Brier "
             "(lower is better), each model against the base rate; paired bootstrap of the per-day log-loss difference, "
             f"2,000 draws, seed {a.seed}.")
    say(rep, f"Trade: 1-day short ATM straddle (K = S(t)) priced by Black-Scholes with sigma = VIX(t)/100, T = 1/252, "
             f"r = {RATE*100:.1f}%, q = {DIV*100:.1f}%. Because K = S(t), the payoff at expiry divided by S(t) is exactly "
             f"|r(t+1)|, so P&L in % of spot = premium - |r(t+1)| - {2*a.cost:.2f}% ({a.cost:.2f}% per leg, two legs). "
             "Variants: (1) constant size every TEST day; (2) trade only when the VIX-alone model puts its highest "
             "probability on 'small'; (3) same with the full model; (4) same with RV20-alone. Untraded days count 0.")
    say(rep, "PASS rule (roadmap row 30): the full forecast beats the base rate AND VIX-alone AND RV20-alone by log-loss "
             "on TEST, AND variant (3) adds total net over variant (2) on TEST. A positive result for variant (1) is the "
             "variance risk premium, not forecast skill.")
    say(rep, "Caveats stated up front: NIFTY options expire weekly, so a fresh 1-day ATM straddle every day is a pricing "
             "construct, not a product; and the VIX is a 30-day implied vol used here to price a 1-day option, which ignores "
             "the term structure. Both affect every variant equally, so the comparison between variants still stands.")

    # ---------------------------------------------------------------- bands
    lo, hi = np.percentile(tr["target"], [100 / 3, 200 / 3])
    to_band = lambda x: np.where(x <= lo, 0, np.where(x <= hi, 1, 2))
    y_tr, y_te = to_band(tr["target"].values), to_band(te["target"].values)

    rep.h("Band cuts and base rates")
    say(rep, f"One row per band. 'range' is the size of the next-day official move that lands in the band, cut on TRAIN at "
             f"{lo:.3f}% and {hi:.3f}%; the TRAIN and TEST columns are how many days fell in each band, as k/n. If TEST "
             "volatility differs from TRAIN the TEST shares drift away from one third; that drift is itself information "
             "the base rate cannot use.")
    ranges = [f"0 to {lo:.3f}%", f"{lo:.3f}% to {hi:.3f}%", f"above {hi:.3f}%"]
    bt = pd.DataFrame({"range": ranges,
                       "TRAIN days": [kn((y_tr == b).sum(), len(y_tr)) for b in range(3)],
                       "TEST days": [kn((y_te == b).sum(), len(y_te)) for b in range(3)]}, index=BANDS)
    bt.index.name = "band"
    rep.table(bt)
    base_p = np.array([(y_tr == b).mean() for b in range(3)])

    # ---------------------------------------------------------------- fit models
    models = {"VIX-alone": Softmax(["log VIX"]).fit(tr, y_tr),
              "RV20-alone": Softmax(["log RV20"]).fit(tr, y_tr),
              "full": Softmax(FEATURES).fit(tr, y_tr)}
    P_tr = {"base rate": np.tile(base_p, (len(tr), 1))}
    P_te = {"base rate": np.tile(base_p, (len(te), 1))}
    # lookup (e): VIX tercile on TRAIN -> band frequencies
    v_lo, v_hi = np.percentile(tr["vix"], [100 / 3, 200 / 3])
    vt = lambda v: np.where(v <= v_lo, 0, np.where(v <= v_hi, 1, 2))
    vt_tr, vt_te = vt(tr["vix"].values), vt(te["vix"].values)
    look = np.array([[(y_tr[vt_tr == t] == b).mean() for b in range(3)] for t in range(3)])
    P_tr["VIX-tercile lookup"], P_te["VIX-tercile lookup"] = look[vt_tr], look[vt_te]
    for name, m in models.items():
        P_tr[name], P_te[name] = m.predict(tr), m.predict(te)

    rep.h("Lookup (e): VIX tercile -> next-day move band, raw counts")
    say(rep, f"One row per VIX tercile (cuts on TRAIN VIX: {v_lo:.2f} and {v_hi:.2f}). Each band column is how many days in "
             "that tercile were followed by a small / medium / large official move, as k/n. TRAIN first, then TEST with "
             "the same VIX cuts; a TEST row with mostly 'small' days is a calm regime, and the base rate cannot see it.")
    vranges = [f"VIX <= {v_lo:.2f}", f"{v_lo:.2f} < VIX <= {v_hi:.2f}", f"VIX > {v_hi:.2f}"]
    for label, yy, tt in (("TRAIN", y_tr, vt_tr), ("TEST", y_te, vt_te)):
        rows = []
        for t in range(3):
            m = tt == t
            rows.append({"VIX tercile": vranges[t], "days": int(m.sum()),
                         **{f"next {BANDS[b]}": kn((yy[m] == b).sum(), m.sum()) for b in range(3)}})
        lt = pd.DataFrame(rows).set_index("VIX tercile")
        rep.text(f"{label}:")
        rep.table(lt)

    rep.h("Full model: fitted coefficients (standardised features)")
    say(rep, "One row per feature. The two columns are the log-odds change of 'medium' and of 'large' relative to 'small' for "
             "a one-standard-deviation rise in the feature, fitted on TRAIN. Positive means the feature pushes tomorrow's "
             "move towards that band. Reported so the reader can see which inputs the full model actually leans on.")
    W = models["full"].W
    ct = pd.DataFrame(W[1:], index=FEATURES, columns=["medium vs small", "large vs small"])
    ct.index.name = "feature"
    rep.table(ct, floatfmt="+.3f")
    say(rep, f"Optimiser converged: VIX-alone {models['VIX-alone'].converged}, RV20-alone {models['RV20-alone'].converged}, "
             f"full {models['full'].converged}.")

    # ---------------------------------------------------------------- score
    rep.h("Scoring on TEST: log-loss and Brier against the base rate")
    say(rep, "One row per model. 'TRAIN log-loss' is in-sample (the fit saw these days) and is shown only for reference; "
             "the TEST columns are the honest ones. Log-loss is the mean of -ln(probability given to the band that "
             "happened); Brier is the mean squared distance between the probability vector and the outcome; both are "
             "errors, LOWER IS BETTER. 'vs base' is TEST log-loss minus the base-rate row: negative = better than base. "
             f"The base rate gives about 1/3 to each band, so its log-loss is close to ln 3 = {np.log(3):.4f} by construction.")
    ll_te = {k: per_day_logloss(P, y_te) for k, P in P_te.items()}
    ll_tr = {k: per_day_logloss(P, y_tr) for k, P in P_tr.items()}
    order = ["base rate", "VIX-tercile lookup", "VIX-alone", "RV20-alone", "full"]
    st = pd.DataFrame({"TRAIN log-loss": [ll_tr[k].mean() for k in order],
                       "TEST log-loss": [ll_te[k].mean() for k in order],
                       "TEST Brier": [brier(P_te[k], y_te) for k in order]}, index=order)
    st["vs base"] = st["TEST log-loss"] - st.loc["base rate", "TEST log-loss"]
    st["beats base"] = np.where(st["vs base"] < 0, "YES", "no")
    st.index.name = "model"
    rep.table(st, floatfmt=("", ".4f", ".4f", ".4f", "+.4f", ""))

    rep.h("How big a log-loss gain is meaningful at this sample size")
    say(rep, f"One row per comparison. The per-day log-loss difference (first model minus second) is resampled with "
             f"replacement over the {len(te):,} TEST days, 2,000 draws, seed {a.seed}. 'mean' is the observed mean "
             "difference (negative = first model better), 'SE' its bootstrap standard error, and the 2.5% / 97.5% columns "
             "are the 95% interval. A gain whose interval includes zero is indistinguishable from no gain.")
    rng = np.random.default_rng(a.seed)
    idx = rng.integers(0, len(te), size=(2000, len(te)))
    pairs = [("full", "VIX-alone"), ("full", "RV20-alone"), ("full", "base rate"), ("VIX-alone", "base rate"),
             ("RV20-alone", "base rate")]
    rows, boot = [], {}
    for x1, x2 in pairs:
        d = ll_te[x1] - ll_te[x2]
        b = d[idx].mean(axis=1)
        boot[(x1, x2)] = (d.mean(), b.std(ddof=1), np.percentile(b, 2.5), np.percentile(b, 97.5))
        rows.append({"comparison": f"{x1} minus {x2}", "mean": d.mean(), "SE": b.std(ddof=1),
                     "2.5%": np.percentile(b, 2.5), "97.5%": np.percentile(b, 97.5)})
    bt2 = pd.DataFrame(rows).set_index("comparison")
    rep.table(bt2, floatfmt=("", "+.4f", ".4f", "+.4f", "+.4f"))
    fv = boot[("full", "VIX-alone")]
    say(rep, f"At n = {len(te):,} TEST days the bootstrap SE of the full-minus-VIX log-loss difference is {fv[1]:.4f}, so a "
             f"gain smaller than about {1.96*fv[1]:.3f} in log-loss (the interval half-width) cannot be told from zero here.")

    rep.h("Calibration on TEST: what happened when each model called a band")
    say(rep, "One table per model. A row is the band the model gave its highest probability; the three 'realised' columns "
             "are how often each band actually happened on those days, as k/n. A useful model has the diagonal cell "
             "(predicted small -> realised small, and so on) well above one third. A model that never calls a band "
             "shows 0 days for it.")
    for name in ("VIX-alone", "RV20-alone", "full"):
        rep.text(f"{name}:")
        rep.table(calibration(P_te[name], y_te, name))

    # ---------------------------------------------------------------- VIX vs realised
    rep.h("Implied vs realised: the variance risk premium on its own")
    say(rep, "One row per statistic, TRAIN and TEST columns. 'mean VIX / sqrt(252)' is the daily move the VIX implies; "
             "'std of r' is the like-for-like realised figure; 'mean abs r(t+1)' is what a straddle actually pays out (about 0.80 x "
             "std for normal moves); 'mean BS straddle premium' is what the short seller collects per day before cost. The "
             "gap between premium and mean abs r is the variance risk premium: it is earned by selling every day with no "
             "forecast at all, so a positive constant-size result below is NOT forecast skill.")
    prem_tr, prem_te = bs_straddle_pct(tr["vix"].values), bs_straddle_pct(te["vix"].values)
    vr = pd.DataFrame({"TRAIN": [tr["vix"].mean(), tr["vix"].mean() / np.sqrt(252), tr["r"].std(), tr["target"].mean(),
                                 prem_tr.mean(), prem_tr.mean() - tr["target"].mean()],
                       "TEST": [te["vix"].mean(), te["vix"].mean() / np.sqrt(252), te["r"].std(), te["target"].mean(),
                                prem_te.mean(), prem_te.mean() - te["target"].mean()]},
                      index=["mean VIX (annual %)", "mean VIX / sqrt(252) (daily %)", "std of r (daily %)",
                             "mean abs r(t+1) (daily %)", "mean BS straddle premium (% of spot)",
                             "premium minus mean abs r, before cost (%)"])
    vr.index.name = "statistic"
    rep.table(vr, floatfmt=("", ".4f", ".4f"))

    # ---------------------------------------------------------------- trade
    rep.h(f"Short 1-day ATM straddle on TEST, cost {a.cost:.2f}% per leg")
    say(rep, "One column per sizing variant, one row per statistic, all on the TEST calendar. 'days traded' is k/n of TEST "
             "days on which the variant sold the straddle; 'mean gross' and 'mean net' are the average P&L per traded day "
             "in % of spot, before and after the two-leg cost; 't (net)' is mean net over its standard error; 'hit rate' "
             "is traded days with net > 0, as k/n; 'total net' sums every traded day; 'max drawdown' is the largest fall of "
             "the cumulative net curve from its peak; 'worst day' is the single worst net day.")
    gross = prem_te - te["target"].values
    net = gross - 2 * a.cost
    variants = {"(1) constant": np.ones(len(te), dtype=bool),
                "(2) VIX-alone says small": P_te["VIX-alone"].argmax(axis=1) == 0,
                "(3) full says small": P_te["full"].argmax(axis=1) == 0,
                "(4) RV20-alone says small": P_te["RV20-alone"].argmax(axis=1) == 0}
    stats = {k: trade_stats(gross, net, m) for k, m in variants.items()}
    tt = pd.DataFrame({k: fmt_stats(v) for k, v in stats.items()})
    tt.index.name = "statistic"
    rep.table(tt)
    say(rep, "Reference, TRAIN in-sample, constant size only: mean gross "
             f"{(prem_tr - tr['target'].values).mean():+.4f}%, mean net {(prem_tr - tr['target'].values - 2*a.cost).mean():+.4f}% "
             f"per day over {len(tr):,} days. The forecast-sized variants are not shown on TRAIN because the models were fit there.")

    # ---------------------------------------------------------------- verdict
    ll = st["TEST log-loss"]
    p1 = ll["full"] < ll["base rate"]
    p2 = ll["full"] < ll["VIX-alone"]
    p3 = ll["full"] < ll["RV20-alone"]
    p4 = stats["(3) full says small"]["total net %"] > stats["(2) VIX-alone says small"]["total net %"]
    PF = lambda b: "PASS" if b else "FAIL"
    rep.h("Verdict")
    rep.text(f"1. Data: India VIX {info['vix_first']} to {info['vix_last']} ({VIX_TICKER}); TRAIN {len(tr):,} days, TEST {len(te):,} days; "
             f"band cuts {lo:.3f}% / {hi:.3f}%.")
    rep.text(f"2. TEST log-loss: base {ll['base rate']:.4f}, lookup {ll['VIX-tercile lookup']:.4f}, VIX-alone {ll['VIX-alone']:.4f}, "
             f"RV20-alone {ll['RV20-alone']:.4f}, full {ll['full']:.4f}.")
    rep.text(f"3. Full minus VIX-alone log-loss: {fv[0]:+.4f}, 95% bootstrap interval [{fv[2]:+.4f}, {fv[3]:+.4f}]; "
             f"gains below {1.96*fv[1]:.3f} are noise at n = {len(te):,}.")
    rep.text(f"4. {PF(p1)}: full beats base rate by TEST log-loss ({ll['full']:.4f} vs {ll['base rate']:.4f}).")
    rep.text(f"5. {PF(p2)}: full beats VIX-alone by TEST log-loss ({ll['full']:.4f} vs {ll['VIX-alone']:.4f}).")
    rep.text(f"6. {PF(p3)}: full beats RV20-alone by TEST log-loss ({ll['full']:.4f} vs {ll['RV20-alone']:.4f}).")
    s2, s3 = stats["(2) VIX-alone says small"], stats["(3) full says small"]
    rep.text(f"7. {PF(p4)}: full-sized straddle total net {s3['total net %']:+.2f}% vs VIX-sized {s2['total net %']:+.2f}% on TEST "
             f"(constant size {stats['(1) constant']['total net %']:+.2f}%, RV20-sized {stats['(4) RV20-alone says small']['total net %']:+.2f}%). "
             f"Read with care: per traded day the full model made {s3['mean net %']:+.4f}% vs {s2['mean net %']:+.4f}% for VIX-alone, on "
             f"{s3['days traded']} vs {s2['days traded']} days, so a smaller total loss here means fewer days traded, not better days.")
    rep.text(f"8. Cost: every variant is negative after {2*a.cost:.2f}% per straddle. Constant-size gross is {stats['(1) constant']['mean gross %']:+.4f}% "
             f"per day, so the round trip must cost under about {stats['(1) constant']['mean gross %']/2:.3f}% per leg before even the plain "
             "variance premium clears cost on TEST.")
    rep.text(f"9. Implied vs realised on TEST: premium {prem_te.mean():.4f}% vs mean |r| {te['target'].mean():.4f}% per day "
             f"(gap {prem_te.mean() - te['target'].mean():+.4f}% before cost, {prem_te.mean() - te['target'].mean() - 2*a.cost:+.4f}% after); "
             "this gap is the variance risk premium and is available with no forecast.")
    overall = p1 and p2 and p3 and p4
    rep.text(f"10. OVERALL {PF(overall)}: " + (
        "the full forecast beats every single-feature benchmark out of sample and its sizing adds net over VIX-alone sizing."
        if overall else
        "roadmap row 30's pre-registered bar is not cleared; the parts that fail are marked FAIL above. Line 7 compares two "
        "losing strategies, so whichever way it falls it is about days traded, not skill. Do not tune the features or the "
        "L2 weight to rescue it."))
    rep.save()
