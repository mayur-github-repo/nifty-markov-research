# NIFTY Markov research: pre-registered tests on Indian index data

Python research into whether simple Markov states, intraday pattern matching and option-selling rules on NIFTY 50
make money after real trading costs. It started as a transition-matrix study on Kaggle minute data and grew into a
registry of about 100 tests. Each test's rule, data window, train/test split, cost and pass mark was written down
before its data was read, then graded once against a noise benchmark and after costs. Most ideas failed, and the
reports say so. The point of the repo is the process: pandas and NumPy pipelines, SciPy statistics, hidden Markov
models, holdout splits, null benchmarks and an audit tool that checks every published number against its source line.

Tools: Python 3, pandas, NumPy, SciPy, hmmlearn, matplotlib, kagglehub, yfinance, Google Colab.

## The question

Does the state the market is in now (yesterday's day, today's gap, the shape of the morning, a hidden volatility
regime) carry enough information about what comes next to pay for brokerage, taxes and the bid-ask spread? And if
a rule looks good, is it better than what the same search finds in pure noise?

## Method

1. Markov chains on discrete states. Each day is labelled by its overnight gap (UP, FLAT, DN) and its session
   (UP, FLAT, DN). The scripts build transition tables of order 0 to 4, compare orders by AIC, BIC and out-of-sample
   log-loss (`05_order_selection.py`) and enumerate thousands of conditional cases such as P(session UP | gap DN,
   yesterday UP), ranked by the Wilson lower bound (`10_all_cases.py`).
2. Hidden Markov models. Gaussian HMMs with 2 and 3 states, written from scratch with Baum-Welch and a yearly
   walk-forward fit (`32_hmm_regimes.py`), then a two-input version with India VIX (`40_hmm_rv_sigma.py`) and an
   HMM on/off switch for option trades (`80_hmm_switch.py`). The Colab notebook `02_hmm_regime_model.ipynb` fits
   hmmlearn models on minute features.
3. Intraday pattern matching with tolerance. Given today's move from yesterday's close, the day's high and low so
   far and the time each happened, find every past day that matched within a price tolerance (for example +-0.1%)
   and a time tolerance (for example +-10 minutes), then count how often a target was hit before a stop. This is the
   first Colab notebook (`notebooks/01_intraday_pattern_matching.ipynb`, tidied in `colab/`), and `71_colab_probability.py`
   tests it at every minute of 2020-2026 against random minutes.
4. Pre-registration. Every test is a row in `research/roadmap.md`, written before the data is read, with a dated
   amendment trail. Several cells in one row share a Bonferroni-corrected bar. Every fail gets a short post-mortem.
5. Noise benchmarks. `12_null_benchmark.py` runs the same case search on shuffled and block-bootstrapped histories,
   so a "best case" is compared with the best case noise produces.
6. Holdout and forward data. Train and test are split by date; later rows are graded only on months no earlier
   test had read, and the newest rules on forward weeks collected after registration.
7. Costs. One cost model (`costs.py`): exchange charges, STT, stamp duty, SEBI fee, GST and the measured option
   half-spread, at a zero-brokerage discount broker. Every report gives the after-cost figure only.
8. Audit. `tracker.py` re-reads 208 numbers in `research/strategy-tracker.md` and refuses to write the page if any
   number is not found word for word in the report it cites.

## Results

Rupee figures are after cost. Every number below is copied from the file named in its row. Nothing here has been
traded live. A paper pass means the rule met its own pre-written mark on historical data, nothing more.

Out of the registry's rows: 55 failed, 11 passed with caveats, 4 passed in part, 13 were measurements, 7 were not
strategies, 8 were never run and 2 were withdrawn (`research/strategy-tracker.md`, section 8).

### The Markov and pattern-matching questions: no usable edge

| test | result | source |
|---|---|---|
| Markov order selection on daily direction | No order beats order 0 out of sample: log-loss about 0.692 for every order, against 0.693 for a coin flip | `NOTES.md` (step 5) |
| All gap/session cases, ranked | Best edge found: 13.1 percentage points over the base rate. Noise from the same search gives up to 17.4 (iid) or 24.3 (20-day blocks) in its top 5% | `results/12_null_benchmark.md` |
| Holdout at 2023-01-01 | Of the 24 cases with a positive train edge, 50.0% stayed positive in test, the same as a coin flip | `results/11_holdout_test.md` |
| Kill test of the best case on 7 other indices | Passes on 2 of 7; its mirror-image control, which has no reason to work, also passes on 2 | `results/13_kill_test.md` |
| HMM regimes on daily returns (2 and 3 states) | FAIL. Beats the base rate on move size but not 20-day realised volatility; no direction forecast | `results/32_hmm_regimes.md` |
| HMM calm/wild switch on option trades | FAIL. It skipped the weeks that earned most and changed the result by Rs -283 a week | `results/80_hmm_switch.md` |
| Intraday pattern matching with tolerance (the Colab machine) | FAIL. Best cell loses about Rs 520 a month at its risk-managed size | `results/71_colab_probability.md` |
| Matching today's chart structure to history | FAIL. Loses about Rs 6,646 a month | `results/46_chart_match.md` |
| Search for any target and stop on NIFTY futures | FAIL. Best 2015-19 choice loses Rs 11,134 a month on 2020-26 | `results/47_find_combination.md` |

### Paper passes after cost, none proven live

| rule | paper result after cost | what is still open | source |
|---|---|---|---|
| Sell a NIFTY weekly strangle at Monday's close, buy it back at Friday's close (row 77) | Rs 953.1 a week per lot of 65 over 385 weeks, 83.1% of weeks positive; worst week Rs -23,981 | Forward paper weeks since 19 Oct 2026 average Rs -5,812 a week, below the backtest's lower band of Rs -1,326. Too early to judge | `results/77_monday_friday_strangle.md`, `research/strategy-tracker.md` (T1) |
| Sell the NIFTY straddle at 15:00, buy it back at 15:29 (row 60) | Rs +209 a day per lot of 75 on months no test had used (t +3.34) | Since 3 Aug 2026 NSE's F&O session runs to 15:40 with an averaged option close, so the rule needs a re-test on new data | `results/60_closing_dip.md`, tracker T3 |
| Sell the NIFTY straddle at the expiry-day open (row 48) | Rs +2,076 per expiry day per lot of 75 (2024-26, t 2.79) | Sold one minute later, at 09:16, it falls to Rs +1,275 (t 1.60) and fails its mark | `results/48_expiry_day.md`, `results/90_expiry_0916.md` |
| Fade five stocks' opening-auction move (rows 23, 25, 63) | About Rs 18,622 a month at Rs 2 lakh a stock in the 2022-26 holdout | Fading since the holdout; real fills at the auction price not checked | `results/23_stock_holdout.md`, tracker T6 |

The short-volatility passes share one risk: a fast one-way move. The week of 2 Nov 2026 lost Rs 50,420.73 a lot on
the forward paper strangle, a 3.06-sigma move, the largest weekly move since March 2008 (`research/strategy-tracker.md`, T1).

## Reproduce

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

These run with no market data, so you can try the repo before downloading anything:

```bash
.venv/bin/python tracker.py
.venv/bin/python costs.py
.venv/bin/python 01_two_state_daily.py --help
```

`tracker.py` checks all 208 tracked numbers against the reports in `results/` and prints a summary. `costs.py` prints
the cost table for an option leg, a straddle, a futures lot and an equity trade.

Then fetch the NIFTY minute data (commands in `DATA.md`) and run a step:

```bash
.venv/bin/python 01_two_state_daily.py
.venv/bin/python 12_null_benchmark.py
.venv/bin/python 32_hmm_regimes.py
```

Scripts print their results. Add `--save` to rewrite the report in `results/`. `run_all.py` runs a fixed list of
steps in order. `requirements.txt` pins the versions the reports were made with.

## Repo map

| path | what it holds |
|---|---|
| `01_*.py` to `97_*.py` | one script per registry row; the number matches the row in `research/roadmap.md` |
| `mclib.py` | shared data loading, transition tables, report writer and the `--save` / `--start` flags |
| `costs.py` | the single cost model every script uses |
| `option_chain_loader.py`, `banknifty_chain_loader.py`, `dhan_loader.py`, `sensex_loader.py` | loaders and caches for the option datasets |
| `27_collect_1515.py`, `33_collect_0915.py`, `collect_1min.py` | collectors that build forward data sets from Yahoo minute bars |
| `run_all.py`, `tracker.py` | run a fixed list of steps in order; audit the strategy tracker |
| `results/NN_*.md` | one report per row; the first line answers "is it working after cost?" |
| `research/roadmap.md` | the registry: every row's rule, data, split, cost, pass mark and result, with review gates |
| `research/strategy-tracker.md`, `research/strategy_tracker.json` | every strategy's numbers, each tied to its source line |
| `research/*.md` (others) | method notes: evidence audit, literature on Markov order selection and predictive features, option data sources |
| `notebooks/` | the two original Colab notebooks, outputs cleared, data paths moved to one config cell |
| `notebooks/nse_pairs_correlation_scan.py` | side study (jupytext percent format, opens as a notebook): ranks about 80 NSE stocks into pairs by the correlation of their hourly returns from Yahoo Finance. It is the first step of the pairs-trading method in [Spencer Pao's tutorial](https://github.com/SpencerPao/Quantitative_Strategies), which has no license, so none of its code is included. The registered pairs tests are rows 83, 91 and 93 |
| `colab/` | tidied single-file versions of the notebooks, two extra Colab cells and a written review of each notebook |
| `NOTES.md` | the dated design log |
| `SCRIPTS.md` | one line per script, and how to read a transition table |
| `GLOSSARY.md` | plain-language meanings of the statistics terms used in the reports |
| `DATA.md` | every dataset, its licence and the command that fetches it |

Some scripts and reports mention forward paper ledgers and a broker quote collector. Those are personal and are not
part of this repository, so the few scripts that read them will not find those files.

## Not investment advice

This is research code and its output. It is not investment advice and not a recommendation to trade any instrument.
Backtests on historical data can fail in live markets, and option selling can lose far more than it collects.
