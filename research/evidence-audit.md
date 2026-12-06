# Evidence audit — simple-MC after 10 analysis steps

Read-only audit of `NOTES.md`, `README.md`, `research/`, `results/`, scripts 01–11. Step 04 re-run.

## 1. Verdict in three sentences

The project found exactly one real thing — the overnight-return anomaly (gross overnight +1983% vs
session-only −87%, 2015–2026, step 04) — and it is not tradeable: breakeven 0.055%/side full sample,
0.032%/side out of sample, `overnight_all` −34% on 2022+ at 0.05%/side. Everything produced after step 5
(the 3,280-case enumeration, the straddle candidate, the two-day-history rows) is statistically
indistinguishable from what the same procedure produces on data with no memory at all: my Monte Carlo
below puts the project's single best result, a 13.1-pt edge, at the *median* of the null's best result.
Nothing solid yet — this line of work has been measuring its own search procedure, not the market.

## 2. The scoreboard

"Costs" = was a P&L or cost model ever applied. Only step 04 has one; everything from step 05 onward is
hit-rate-only.

| finding | measured effect size | sample | survives costs | survives out-of-sample | status |
|---|---|---|---|---|---|
| 1-day close-to-close momentum | P(UP\|UP) 57% vs P(UP\|DOWN) 49%, spread 7.9 pts official → 6.1 tradeable; open-to-open −1.8, p=0.36 | 7,554 pairs | never tested | no: last 2y p=0.32 | **dead** — averaging artifact plus the overnight anomaly in disguise |
| Overnight/gap anomaly (the fact) | gap up 67% of days, session up 47%; mean gap +0.112%/day; 39% of daily variance; every year 2015–24 | 2,793 days | n/a | holds 2015–24, breaks 2025 (57%) and 2026 (46%, 89 days) | **alive as a fact** — pre-specified, matches Cooper–Cliff–Gulen 2008 |
| `overnight_all` backtest | +1983% gross → +28% at 0.05%/side; breakeven 0.0555%/side | 2,789 nights | **no** (mean gap 0.111% vs ~0.10% round trip) | **no**: 2022+ −33.8%, breakeven 0.0316% | **dead** |
| `overnight_after_up` filtered | +76.6%, Sharpe 0.76, DD −18.6%; breakeven 0.0702%/side | 1,475 nights | marginal | not a real test: filter invisible pre-2022 (72.6 vs 69.2, p=0.1378); 2022+ +16.7% vs B&H +36.6% | **unproven** |
| Volatility clustering | \|session\| autocorr +0.251 vs signed −0.071; size-only p=6e-07, direction-only p=0.13 | 2,789 days | never tested | not tested | **alive as a fact** — textbook ARCH/GARCH, never compared to implied vol |
| Gap size → session (BIG_DN bounce) | BIG_DN session-up 54.6% vs base 46.9%, mean session +0.08% | n=218, ±6.6 | no | no: 2y window not significant (36–39 days, ±16) | **dead** |
| Gap fill / "big gaps hold" | full fill 14%/19% for big gaps vs 34% base; 3%/5% in the 2y window | 2,789 days | no | holds in both windows | **dead as an edge** — largely arithmetic; the fill threshold scales with gap size |
| Straddle case: gap DN→session UP, then gap UP → session not FLAT | 83.2% vs 70.1% base, edge +13.1 | n=107 | no cost/premium model | **no**: holdout train 89.7% → test 64.3%, −25 pts on 28 days; forward 3/3, p=0.19 | **dead** |
| X(t-2)=UP/UP, X(t-1)=UP/UP, G=UP → D=UP | 74.1% vs 53.0%, ±11.7 | n=54 | no | untested; zero occurrences 2024 and 2026; ~5 fires/yr | **unproven, effectively untestable** |
| Order selection | BIC picks order 1 (barely) / 0; OOS log-loss 0.692 vs ln2=0.693 — nothing beats order 0 | 2,789 / 7,554 | n/a | replicates in the 2y window (BIC → order 0 everywhere) | **alive** — the most solid result here, and it is a negative |
| Holdout "residual ~2 pt edge" | train +5.4 → test +2.4 pts; sign survival 50–78%; drift −6.2 pts | 24–32 nested cases/split | no | 1 of 5 splits p<0.05; 2023 split: survival 50%, test edge −0.19, r=0.07 | **unproven** — nested cases (G0⊂G1⊂G2), overlapping test windows: ~one observation, not five |

Counts: **dead 6, unproven 3, alive 3** — all three "alive" entries are facts or negative results, not edges.

## 3. How much of this is multiple-comparisons artifact

Essentially all of it. I ran the null explicitly (400 reps, seed 7): draw 2,789 iid days from the empirical
9-cell (G,S) joint taken from the G1 rows of `results/10_all_cases.md`
(213/154/203/308/261/252/530/420/447), then run the project's own procedure — all eight families, n≥50
filter, best of six events by max Wilson lower bound, edge vs the same sample's base rate. On data with
**zero** day-to-day memory:

- reliable cases (n≥50): **51.7 expected** vs **53 found** — the yield is exactly what pure noise gives.
- cases with a ≥10-point edge: **2.5 ± 1.6 expected** vs **4 found**. P(≥4 by chance) = **0.26**.
- largest edge anywhere in the enumeration: **mean 13.2 pts, median 12.9, 95th pct 17.9**. The project's
  best is **13.1 pts**. P(null max ≥ 13.1) = **0.45**.

By hand: at n=50, p≈0.70, SE = sqrt(0.7·0.3/50) = 6.5 pts, so a 10-pt edge is 1.54σ, one-sided p≈6%;
across ~50 reliable cases that alone predicts ~3 hits. This is *conservative*: real sessions have
\|move\| autocorrelation +0.251, inflating spurious FLAT/not-FLAT edges above the iid null — and six of the
top eight edges in `10_all_cases.md` are FLAT or not-FLAT events. The effective search is larger still:
6 events per case, ≥3 gap-FLAT thresholds (0.10/0.16/0.25 — NOTES records the top case *changing identity*
at each), 5 holdout splits. NOTES' own "312 estimates, ~16 by chance" uses a different criterion (edge
above its own margin) and ignores max-selection over events and thresholds.

## 4. The single most damning problem

**The discovery procedure produces the same output on memoryless data as on NIFTY.** 53 reliable cases, a
best edge of 13 points, a handful of 10-point rows — all reproduced by iid simulation. Until the pipeline
can show, against its own null, that it would *not* have found these, nothing it emits is evidence.
Aggravating: `results/10_all_cases.md`, called "THE analysis document" in NOTES, carries **no**
multiple-comparisons warning (that warning lived in the deleted `10_enumerate_rank.py`); and the not-FLAT
threshold of 0.25% was chosen to balance band shares, not from option economics, so an 83% hit rate on
\|move\|>0.25% says nothing about P&L against a real premium.

## 5. What would actually constitute evidence

1. **Freeze and commit the hypothesis first.** One file, dated commit, before new data is touched: bands
   (gap ±0.15%, session ±0.25%), the condition, the single event, the pass threshold. No re-tuning.
2. **Cross-instrument kill test (codeable tomorrow).** Apply the frozen straddle case to BANKNIFTY minute
   data 2015–2026, then Sensex/FINNIFTY. Pass = edge ≥8 pts, one-sided binomial p<0.05, n≥50; fail =
   anything less. Asymmetric by design: BANKNIFTY correlates ~0.85 with NIFTY, so a hit is weak
   confirmation but a miss kills the case.
3. **Null-calibrated significance, not raw binomial.** For any FLAT/not-FLAT event the benchmark must be a
   block bootstrap or GARCH series preserving \|return\| autocorrelation. Pass = observed edge above the
   95th percentile of 1,000 null replications of the *whole enumeration*, i.e. above ~18 pts, not 10.
4. **A P&L, not a hit rate.** Convert every surviving case into a dated position with an explicit cost
   (0.05%/side minimum) and, for straddles, a quoted premium series. Pass = positive net return and
   Sharpe >0.5 after costs on data never used for selection.
5. **Forward-test the one pre-specified hypothesis.** `overnight_all` on Yahoo `^NSEI` from 2026-05-20,
   fixed 0.05%/side, checked monthly, stopping rule at 250 days. Pass = mean gap/night >0.10% at p<0.05.
   It is the only hypothesis here specified before the data was seen.
6. **Accept the power arithmetic.** NOTES computed it: ~46 occurrences for 80% power on a +17.4-pt edge,
   ~1,180 trading days at a 3.9% firing rate — five years. A daily-frequency single-instrument edge this
   size cannot be validated in useful time. Move to a universe where occurrences accumulate, or stop.

## 6. What to stop doing

- **Re-enumerating with new bands.** Volatility-scaled bands (NOTES: "highest-value next step") is the same
  mining through a new lens; it will produce a fresh best-of-3,280 row at ~13 pts, because that is what the
  null gives. Admissible only as *one* pre-registered hypothesis.
- **More FLAT thresholds.** NOTES already shows the winner changing identity at 0.10/0.16/0.25 — that is
  the definition of a threshold-mined result.
- **Deeper history.** G3 (729 cases) and S3 (2,187) yield **zero** rows with n≥50 on 2,789 days: a hard
  arithmetic wall, not a data problem.
- **More holdout splits.** Five overlapping test windows on one series is one observation.
- **`--query` on anecdotes.** n=17 at 35.3% ±22.7 is not a probability.
- **Reading 3-of-3 forward hits as encouraging** (p=0.19; luck does that one time in five), or the residual
  ~2-pt holdout edge as "consistent with Simons' subtle anomalies" — that is rationalising a number inside
  its own noise band.

Verification note: `results/` files for steps 01–09 do not exist despite NOTES citing them. I re-ran
`04_overnight_backtest.py`; every quoted number reproduced exactly (+28.3%, breakeven 0.0555%, 2022+
−33.8% / 0.0316%, after_up +76.6% / Sharpe 0.76 / DD −18.6%, Table A pre-2022 p=0.1378). NOTES is
reproducible and honest. The problem is not bookkeeping, it is the search.
