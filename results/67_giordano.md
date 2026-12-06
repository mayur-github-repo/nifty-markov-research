Does Giordano's ranked model beat its benchmark after cost on the months after it was published? NO.

Does the same engine on Indian ETFs beat holding NIFTYBEES after cost? NO.

On the test capital, all-in, which is also the risk-managed size because its worst fall stayed under 20% of capital, the Indian version made about
Rs 110,523 a year after cost in 2019-2026 (10.8% a year compounded) and its worst fall on record cost Rs 175,359 (18% of capital); holding
NIFTYBEES made Rs 130,006 a year, worst fall Rs 306,569.

# Rows 67 and 68: Giordano's ranked allocation models after publication, and the same engine on Indian ETFs

Plain-word terms: GLOSSARY.md at the project root; the new ones are glossed below. The papers, their rules and every frozen choice:
research/giordano-aam-raam.md. Every return here is after cost, except one labelled check of the papers' printed Sharpe ratios, done their
way. Paper and web sources are named where used; check them before quoting outside the project.

Gioele Giordano's two award-winning papers rank a list of ETFs each month on momentum (how much each rose over four months), volatility (how
much it swings) and correlation (how closely it moves with the others), shift each by a trend flag, and hold the best five. RAAM (2018)
printed a Sharpe ratio (yearly return over its yearly swings) of 1.94 and AAM (2019) 2.53, with no cost charged and nothing subtracted for
cash.

Neither printed figure survives publication. Run unchanged on the 100 and 88 months since each paper became public, and computed exactly the
papers' way, RAAM's Sharpe ratio is 0.62 and AAM's 0.77; even a lucky run of these months would stop near 1.61 and 1.65. After cost and over
the T-bill rate (what short US government bills paid), RAAM trails its own 12-ETF base and AAM trails the S&P 500.

What that means: most of the gap is there before publication. On the papers' own months the rules as written reach only 1.03 and 0.91, and
the printed tables beat them in 9 of 9 and 13 of 13 calendar years covered. So the rules as written, completed with the choices frozen here,
track the papers' timing but not their returns: an ordinary diversified portfolio. On Indian ETFs it tied NIFTYBEES on Sharpe ratio, with a
smaller worst fall and less money.

## Words used in this report

- Sharpe ratio: the yearly return above what cash earned, divided by the yearly volatility of the monthly returns. Higher is better; the
benchmark rows below show what an ordinary portfolio scores.
- momentum: how much an ETF's price rose over the last 84 trading days, about four months.
- volatility: how much a price swings from day to day, scaled to a year; here a RiskMetrics average that weights recent days more.
- correlation: how closely two price series move together, from -1 (opposite) to +1 (in step). An ETF's average correlation with the others
says how little it diversifies them.
- average true range: the average size of one day's price range, high to low, counting overnight gaps; here over 42 days.
- trend flag: +2 after the price breaks more than one average true range above its 63-day highest close; -2 after its low comes within one
average true range of its 105-day lowest low. It shifts the ranking only.
- rebalance: resetting holdings to their target weights; every portfolio here does it at each month's last close.
- benchmark: the plain alternative a model must beat: for RAAM its 12 ETFs held equally (the papers' 'Core 7Twelve'), for AAM the S&P 500
fund SPY, for the Indian version holding NIFTYBEES.
- one-way turnover: the share of the portfolio bought at a monthly change; the cost is charged on it.
- bootstrap: re-drawing fake histories from the real months, here in 12-month chunks so that runs of good and bad months stay together,
5,000 times, to see how far luck alone moves a result.
- luck-wobble: the typical size of that luck movement (the standard deviation of the 5,000 re-drawn results). A difference 2 wobbles above
zero is rarely luck; under 1 is indistinguishable from nothing.
- formula cross-check: the Jobson-Korkie test with Memmel's correction: the same comparison of two Sharpe ratios by formula instead of
re-drawing; reported beside the graded one.
- deepest fall: the largest drop from a month-end peak to a later month-end low, compounded.
- worst run: the same idea in rupees on the test capital with profits not reinvested, the project's usual measure.

## The two rows as registered (verbatim, written before any price was read)

One row is one registered test, copied from research/roadmap.md before this run read any price; the columns are the registry's own.

| # | idea | exact rule | data file | split | cost | pass criterion | result | status |
|---|---|---|---|---|---|---|---|---|
| 67 | Giordano RAAM and AAM, unchanged, after publication (the decisive test) (registered 2026-10-02 from research/giordano-aam-raam.md, section 7, before any price was read; cost amended at registration under the owner's never-inflate-costs rule) | Two arms. RAAM: rank VV, IJH, IJR, EFA, EEM, RWR, DBC, VAW, AGG, TIP, IGOV monthly by TOTAL RANK = (wM Rank(M) + wV Rank(V) + wC Rank(C) - T) + M/11; hold the 5 lowest at 20% each, each slot to SHY if its M <= 0. AAM: same score with wT, on XLY, XLV, XLU, XLP, XLK, XLI, XLF, XLE, XLB, VOX, RWR: best 5 at 20% each if M > 0; the weight left over is split equally over the best 3 of FXY, FXF, GLD, IEF, SH, TLT, SHY ranked the same way (M/7), each of those to SHY if its M <= 0. Factors, band and weights as frozen above (steps 1-2). Decide at the last session's close, hold the following month | yfinance daily OHLC, split- and dividend-adjusted, for the 28 tickers (12 RAAM, 18 AAM, RWR and SHY in both), plus SPY (benchmark) and BIL (SPDR 1-3 Month T-Bill ETF, the cash rate for every Sharpe ratio) (free; downloaded in phase 2) | calibration on the paper's own months (steps 1-2), never graded; GRADED: RAAM June 2018 to the last complete month (100 months to Sep 2026); AAM June 2019 to the last complete month (88 months to Sep 2026); the months between the paper's data end and publication reported, not graded | 0.05% of the value moved on each monthly change (one-way turnover: the sum of the weight increases times 0.05%), a STATED ASSUMPTION for liquid US ETFs at a zero-commission broker (half the bid-ask plus slippage; no US spread is measured in this project), the benchmark charged the same on its own changes; the break-even cost reported. costs.py's 0.2222% is an Indian share-delivery figure with stock STT and does not apply to US ETFs | For each arm, its Sharpe ratio after cost minus its paper's benchmark's over the same months must be above zero by more than 2.24 luck-wobbles (12-month block bootstrap of the difference, 5,000 draws, seed 7; the Jobson-Korkie-Memmel formula test reported beside it as a cross-check, not graded). Every graded Sharpe is the yearly average return in excess of BIL, divided by yearly volatility: with cash at zero, the lower-volatility side would gain about 0.1 to 0.2 of Sharpe for nothing. Benchmark: RAAM against its own passive base, the 12 ETFs at 8.33% each, reset monthly (the paper's "Core 7Twelve"); AAM against SPY, the benchmark of its main charts (its other one, the Salient index, is not in the free data this test uses). 2.24 is the project's 2.0 raised for two arms. PASS if either arm clears it. Reported, not graded: each arm against the other benchmark; yearly growth; deepest fall; 2020 and 2022; the one-session-delay version; and whether the printed Sharpe (1.94, 2.53) lies inside the 95% range of the new one, computed the paper's way, before cost and with no interest subtracted, because the paper charged nothing | not run | PROPOSED |
| 68 | Giordano's ranking engine on Indian ETFs (registered 2026-10-02 from research/giordano-aam-raam.md, section 7, before any price was read; cost amended at registration under the owner's never-inflate-costs rule) | RAAM's rule exactly as frozen for row (a), weights from row (a)'s step 2, on 9 ranked ETFs: NIFTYBEES, JUNIORBEES, BANKBEES, PSUBNKBEES, INFRABEES, MON100, HNGSNGBEES, GOLDBEES, LTGILTBEES (ranks 1 to 9, tie-break M/9); hold the 5 lowest totals at 20% each, each to LIQUIDBEES if its M <= 0; decide at the last session's close (in practice at 15:15 on the last trading day), hold the following month | data/eod2_data/daily/*.csv for the 10 ETFs, aligned on NIFTYBEES's trading days; cash return = the Nifty 1D Rate index that LIQUIDBEES tracks (free, fetched in phase 2), else a flat 6.5% a year, the project's cash rate from row 35 | TRAIN: the first month the warm-up allows after LTGILTBEES's July 2016 start (about Jan 2017) to Dec 2018, about 24 months, code checks only, reported, no gate, nothing tuned; TEST: Jan 2019 to the last complete month in the files (92 months to Aug 2026), the verdict | Indian ETF delivery cost at the discount broker from a new costs.etf_round_trip(notional, kind) that phase 2 adds to costs.py (a new function only, no existing one changed), each rate sourced: no STT on gold, gilt or liquid ETFs and 0.001% on the SALE of equity ETF units; stamp duty 0.015% on purchases; exchange, SEBI and GST at costs.py's equity rates; depository charges from the discount broker's charge page; charged on one-way turnover each month; the break-even cost reported. costs.py's 0.2222% share-delivery figure (0.1% STT both sides) overstates ETF costs and is not used | TEST: Sharpe ratio after cost minus that of NIFTYBEES held throughout is above zero by more than 2 luck-wobbles (12-month block bootstrap, 5,000 draws, seed 7; the Jobson-Korkie-Memmel formula test reported beside it, not graded). Each Sharpe is the yearly average return in excess of the row's cash series (the Nifty 1D Rate index, or the 6.5% fallback), divided by yearly volatility. Reported: the same on TRAIN; against an equal-weight hold of the 9 ETFs; yearly growth; worst run in rupees on the test capital all-in and at the risk-managed size (worst fall at most 20% of capital); months in cash; cost paid | not run | PROPOSED |

Frozen before any price was downloaded (F1 to F14 in 67_giordano.py's header): a long signal wins a same-day clash in the trend flag; Chart
8's switches sit on the 15th of each named month; the flag in force today is the one yesterday set; volatility is seeded on the first 21
days; ties go to the ETF the paper lists first.

## The verdicts

Row 67's gate asked whether either model's Sharpe ratio after cost, over the T-bill rate, beat its benchmark's by more than 2.24
luck-wobbles on the months after publication. RAAM's was 0.08 below its 12-ETF base (0.31 against 0.39), -0.31 wobbles; AAM's was 0.39 below
SPY's (0.47 against 0.87), -1.58 wobbles. Neither clears the bar, so row 67 fails.

Row 68's gate asked whether the Indian version's Sharpe ratio after cost, over the Nifty 1D Rate, beat holding NIFTYBEES by more than 2
luck-wobbles on Jan 2019 to Aug 2026. It was 0.02 above (0.49 against 0.47), +0.07 wobbles: indistinguishable from luck, so row 68 fails.

## Row 67: the papers' models on the months after publication

One row is one of the papers' two models on the months after it became public, decided at each month's last close with the weights frozen in
step 2, and charged 0.05% of every dollar moved.

- model: which paper's model
- months graded: how many monthly returns, and which
- benchmark: what the registration says it must beat
- model's Sharpe after cost: yearly return above the T-bill fund BIL, over yearly volatility
- benchmark's Sharpe after cost: the same for the benchmark, charged the same cost on its own changes
- difference: model minus benchmark
- luck-wobble: how far luck alone typically moves that difference
- difference in luck-wobbles: the difference divided by the wobble
- bar: what it had to exceed
- formula cross-check, wobbles: the formula version of the same test, not graded
- verdict: against the bar

| model | months graded | benchmark | model's Sharpe after cost | benchmark's Sharpe after cost | difference | luck-wobble | difference in luck-wobbles | bar | formula cross-check, wobbles | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| RAAM | 100 (Jun 2018 to Sep 2026) | its 12 ETFs equally | 0.31 | 0.39 | -0.08 | 0.26 | -0.31 | 2.24 | -0.33 | fails |
| AAM | 88 (Jun 2019 to Sep 2026) | SPY (S&P 500) | 0.47 | 0.87 | -0.39 | 0.25 | -1.58 | 2.24 | -1.16 | fails |

What this table says: neither model beat its benchmark after publication; both were behind, AAM by 1.6 wobbles.

Worth noticing: BIL paid 2.6% a year over RAAM's months; with cash counted as zero, as in the papers, every Sharpe ratio here would look
higher.


One row is one model. **The one table computed the papers' way: before cost, with nothing subtracted for cash** (the average month
compounded to a year, over yearly volatility), so that it can be set against the printed figures.

- model: which paper
- printed in the paper: the Sharpe ratio the paper reported for its whole table
- the paper's own table, same months as the rebuild: the printed monthly table on the months the rebuild can cover (100 for RAAM from Aug 2009, 139 for AAM from Aug 2007)
- the rules rebuilt, on those months: the frozen rebuild on the same months: in-sample, its weights were picked on them
- paper minus rebuild, average month: how much more the printed table made each month, before cost
- after publication: the rebuild on the graded months, the same formula
- 95% range of luck around it: where 95 of 100 re-drawn histories put it (12-month blocks, 5,000 draws)
- printed value inside that range: could the printed figure be this model with different luck

| model | printed in the paper | the paper's own table, same months as the rebuild | the rules rebuilt, on those months | paper minus rebuild, average month | after publication | 95% range of luck around it | printed value inside that range |
|---|---|---|---|---|---|---|---|
| RAAM | 1.94 | 1.62 | 1.03 | +0.38% | 0.62 | -0.10 to 1.61 | no |
| AAM | 2.53 | 2.45 | 0.91 | +0.77% | 0.77 | 0.01 to 1.65 | no |

What this table says: both printed Sharpe ratios lie well above anything the months after publication allow, and most of the fall is already
there on the papers' own months, where the rules as written make far less than the printed tables.

Worth noticing: the printed tables beat the rebuild in 9 of 9 calendar years (RAAM) and 13 of 13 (AAM), the first and last only partly
covered, though the two move together month to month: a steady extra return that the text, completed with the choices frozen here, does not
produce; the grid searched only the weights, not the other gaps the papers leave.


One row is one portfolio over one model's graded months, all after the same 0.05% cost on every dollar moved.

- portfolio: the model or a benchmark, and the months
- yearly growth after cost: the steady yearly rate that gives the same end value
- yearly volatility: how much the monthly returns swing, scaled to a year
- Sharpe after cost: yearly return above BIL, over yearly volatility
- deepest fall: largest month-end peak-to-low drop
- 2020: that calendar year's return (the Covid crash)
- 2022: that calendar year's return (shares and bonds fell together)

| portfolio | yearly growth after cost | yearly volatility | Sharpe after cost | deepest fall | 2020 | 2022 |
|---|---|---|---|---|---|---|
| RAAM, Jun 2018 to Sep 2026 | 5.2% | 9.6% | 0.31 | -12.5% | +11.5% | -7.3% |
| its 12 ETFs equally, same months | 6.7% | 11.8% | 0.39 | -18.9% | +9.2% | -12.8% |
| SPY, same months | 15.0% | 16.5% | 0.78 | -23.9% | +18.3% | -18.2% |
| AAM, Jun 2019 to Sep 2026 | 7.4% | 10.6% | 0.47 | -16.2% | +5.2% | -8.8% |
| SPY, same months | 16.6% | 16.4% | 0.87 | -23.9% | +18.3% | -18.2% |
| RAAM's 12 ETFs equally, same months | 7.9% | 11.9% | 0.48 | -18.9% | +9.2% | -12.8% |

What this table says: both models swung less and fell less than their benchmarks but earned so much less that their Sharpe ratios were
lower; AAM grew at less than half SPY's rate.

Worth noticing: both models lost less than their benchmarks in 2022, and RAAM beat its base in 2020: stepping aside helped in the falls, as
the papers say, but over the whole span it gave up more return than it saved.


One row is one model; every figure here is reported, not graded, and after cost.

- model: which paper
- against the other benchmark: Sharpe difference after cost, and in luck-wobbles
- decided one session later: its Sharpe after cost if each change is traded at the next session's close, and the difference from its benchmark
- break-even cost per dollar moved: the cost at which the model would merely tie its benchmark
- months with a slot in SHY: months with at least one slot parked in the short-Treasury fund
- bought each month, average: one-way turnover
- after the data end, before publication: the months between the paper's last table month and its release, model against benchmark, compounded

| model | against the other benchmark | decided one session later | break-even cost per dollar moved | months with a slot in SHY | bought each month, average | after the data end, before publication |
|---|---|---|---|---|---|---|
| RAAM | SPY: -0.47 (-1.30 wobbles) | 0.28 (-0.11 against its benchmark) | none: behind even at zero cost | 29 of 100 (average 15%) | 33% | 6 months: +2.2% against +1.9% |
| AAM | RAAM's 12 ETFs equally: -0.01 (-0.04 wobbles) | 0.41 (-0.46 against its benchmark) | none: behind even at zero cost | 28 of 88 (average 7%) | 35% | 3 months: -1.3% against -0.8% |

What this table says: no variant rescues either model: one session's delay makes both worse, and neither has a cost low enough to beat its
benchmark.

Worth noticing: a third of the portfolio changes hands each month, so the 0.05% cost takes only about 0.2% a year; cost is not what sank
them.


## Row 68: the RAAM engine on nine Indian ETFs

One row is one stretch of months for the Indian version: RAAM's frozen rule and weights on NIFTYBEES, JUNIORBEES, BANKBEES, PSUBNKBEES,
INFRABEES, MON100, HNGSNGBEES, GOLDBEES and LTGILTBEES, a failing slot parked in LIQUIDBEES, charged costs.etf_round_trip on every rupee
bought.

- window: which months, and their role
- months: how many monthly returns
- model's Sharpe after cost: yearly return above the Nifty 1D Rate (what LIQUIDBEES earns), over yearly volatility
- NIFTYBEES's Sharpe after cost: the same for NIFTYBEES bought once and held
- difference: model minus NIFTYBEES
- luck-wobble: how far luck alone typically moves that difference
- difference in luck-wobbles: the difference over the wobble; the TEST row had to exceed 2
- formula cross-check, wobbles: the formula version, not graded
- against all nine held equally: model minus an equal-weight hold of the nine ETFs reset every month (the Indian 'Core 7Twelve'), and in wobbles

| window | months | model's Sharpe after cost | NIFTYBEES's Sharpe after cost | difference | luck-wobble | difference in luck-wobbles | formula cross-check, wobbles | against all nine held equally |
|---|---|---|---|---|---|---|---|---|
| TRAIN, Jan 2017 to Dec 2018 (reported, no gate) | 24 | 0.21 | 0.81 | -0.61 | 0.22 | -2.79 | -1.12 | -0.42 (-2.49 wobbles) |
| TEST, Jan 2019 to Aug 2026 (the verdict) | 92 | 0.49 | 0.47 | +0.02 | 0.27 | +0.07 | +0.05 | -0.30 (-0.96 wobbles) |
| both, Jan 2017 to Aug 2026 (reported) | 116 | 0.44 | 0.53 | -0.09 | 0.26 | -0.35 | -0.30 | -0.32 (-1.28 wobbles) |

What this table says: on the test months the model tied NIFTYBEES (a difference of a few hundredths, far inside luck), so it fails; holding
all nine equally did better than the model, by just under one wobble.

Worth noticing: the TRAIN row's wobble rests on two 12-month blocks per re-drawn history, too few to trust; its formula cross-check is the
better guide there, and TRAIN carries no gate anyway.


One row is one portfolio over TEST (Jan 2019 to Aug 2026) or over TRAIN and TEST together (Jan 2017 to Aug 2026), every one charged the same
ETF costs.

- portfolio: which portfolio, and over which months
- yearly growth after cost: the steady yearly rate that gives the same end value
- yearly volatility: how much the monthly returns swing, scaled to a year
- Sharpe after cost: yearly return above the Nifty 1D Rate, over yearly volatility
- deepest fall: largest month-end peak-to-low drop
- 2020: that calendar year's return
- 2022: that calendar year's return

| portfolio | yearly growth after cost | yearly volatility | Sharpe after cost | deepest fall | 2020 | 2022 |
|---|---|---|---|---|---|---|
| the model, TEST | 10.8% | 12.1% | 0.49 | -12.0% | +21.6% | +9.4% |
| the model, both | 10.2% | 11.8% | 0.44 | -16.7% | +21.6% | +9.4% |
| NIFTYBEES held, TEST | 12.2% | 16.7% | 0.47 | -28.8% | +15.4% | +5.5% |
| NIFTYBEES held, both | 13.1% | 15.9% | 0.53 | -28.8% | +15.4% | +5.5% |
| all nine held equally, TEST | 15.8% | 13.5% | 0.79 | -19.4% | +11.4% | +8.8% |
| all nine held equally, both | 15.3% | 13.1% | 0.76 | -19.4% | +11.4% | +8.8% |

What this table says: the model fell less than half as far as NIFTYBEES but grew more slowly, and all nine held equally grew fastest with a
smaller fall than NIFTYBEES.

Worth noticing: the model trails the equal-weight hold by 0.30 in Sharpe, 0.96 wobbles: reported only, and not tested as a strategy of its
own.


One row is one way to put the test capital to work, profits not reinvested. 'Risk-managed' is the most capital whose worst run on record (TRAIN
and TEST together) stays within 20% of capital, the rest earning the Nifty 1D Rate; 'all-in' is the whole the test capital.

- portfolio and size: which portfolio, at which size
- share of the test capital in it: the rest sits in cash
- profit a year, 2019-2026: the average month's rupees on TEST times 12, after cost
- worst run on record: the largest fall of the running rupee total, Jan 2017 to Aug 2026
- worst run, % of capital: that fall as a share of the test capital

| portfolio and size | share of the test capital in it | profit a year, 2019-2026 | worst run on record | worst run, % of capital |
|---|---|---|---|---|
| the model, risk-managed | 100% | Rs 110,523 | Rs 175,359 | 18% |
| the model, all-in | 100% | Rs 110,523 | Rs 175,359 | 18% |
| NIFTYBEES held, risk-managed | 65% | Rs 102,518 | Rs 198,795 | 20% |
| NIFTYBEES held, all-in | 100% | Rs 130,006 | Rs 306,569 | 31% |

What this table says: the model needs no scaling down (its worst run was 18% of capital), and at equal risk it made Rs 110,523 a year
against Rs 102,518 for NIFTYBEES scaled to the same 20% limit; that edge is the same tie the gate measured, not money beyond luck.


One row is one stretch of months for the Indian version; every figure is reported, not graded.

- window: which months
- months with some cash: months with at least one slot parked in LIQUIDBEES
- average share in cash: the average weight in LIQUIDBEES
- bought each month, average: one-way turnover
- charges paid on the test capital: all the charges costs.etf_round_trip took, over the window and a year
- break-even cost per rupee moved: the cost at which the model would merely tie NIFTYBEES
- cash earned (Nifty 1D Rate): what the parking place paid, which every Sharpe ratio here subtracts

| window | months with some cash | average share in cash | bought each month, average | charges paid on the test capital | break-even cost per rupee moved | cash earned (Nifty 1D Rate) |
|---|---|---|---|---|---|---|
| TRAIN, Jan 2017 to Dec 2018 | 9 of 24 | 13% | 30% | Rs 3,164 (Rs 1,582 a year) | none: behind even at zero cost | 6.1% a year |
| TEST, Jan 2019 to Aug 2026 | 34 of 92 | 13% | 30% | Rs 12,225 (Rs 1,595 a year) | 0.108% | 5.2% a year |

What this table says: cost did not decide the verdict: the charges were about Rs 1,595 a year on the test capital, and the tie with NIFTYBEES
holds up to 0.108% cost per rupee moved, three times the 0.035% charged; unmeasured bid-ask spreads would come out of that margin.

Worth noticing: LTGILTBEES did not trade on 185 sessions in 2016-2017; carrying its last price over those days makes it look calmer and less
correlated than it was, which flatters its volatility and correlation ranks in TRAIN. It traded almost every day from 2019, so TEST is clean
of this.


## Calibration on the papers' own months (steps 1 and 2, frozen before any later month was computed)

Frozen in results/67_giordano_calibration.json, SHA-256 e813b7be5941ac43...; the grading code refuses to run without that file or if its
hash does not match. Recomputed later on the full files, the calibration months give the same correlations to six decimals (0.900002 and
0.823498), so no later price leaked into them.

One row is one reading of the trend flag's lower band, computed on VAW for every session from July 2004 to November 2017 (3,380 sessions)
and compared day by day with the spells read off the paper's Chart 8 (ATR is the average true range).

- lower band: which formula
- days agreeing with Chart 8: share of sessions where the flag equals the chart's
- days long (+2): share of sessions the flag says long
- switches: how many times the flag changes
- agreeing if switches sit on the 1st / month end: the same agreement under two other placements of the chart's switches, a check only
- kept: the reading used from here on

| lower band | days agreeing with Chart 8 | days long (+2) | switches | agreeing if switches sit on the 1st / month end | kept |
|---|---|---|---|---|---|
| printed: highest low of 105 days + ATR | 48.5% | 2% | 111 | 48.9% / 47.9% | no |
| mirror: lowest low of 105 days + ATR | 94.0% | 57% | 15 | 91.7% / 91.3% | yes |
| Chart 8 itself (JOTA 2020, page 115) | - | 52% | 17 | - | - |

What this table says: the printed band cannot be what the paper ran (it says short on 98% of days); its mirror reproduces Chart 8 on 94% of
days, above the 80% the registration asked, so the trend flag counts as recovered.

Worth noticing: the mirror makes 15 switches against the chart's 17, the printed band 111: the band behaves as if 'highest low' should read
'lowest low'.


One row is one model. For every weight set on a grid of tenths (36 for RAAM, 84 for AAM), the model was run before cost on the paper's own
months and its monthly returns correlated with the paper's printed monthly table; within 0.01 of the best, the set nearest equal weights was
kept.

- model: which paper
- months compared: how many monthly returns, from the first month every ETF had enough history
- weights kept: the frozen factor weights, in that order
- correlation with the paper's table: how closely the rebuilt months track the printed months (1 = exactly)
- best on the grid: the highest correlation any set reached, and that set
- equal weights: the correlation with every factor weighted the same, printed beside it as registered
- paper's month-to-month swings reproduced: the correlation squared: the share of the printed table's ups and downs the rebuild explains
- allocation on the paper's own date: overlap with the paper's printed allocation (RAAM 28 Nov 2017, AAM 19 Feb 2019)

| model | months compared | weights kept | correlation with the paper's table | best on the grid | equal weights | paper's month-to-month swings reproduced | allocation on the paper's own date |
|---|---|---|---|---|---|---|---|
| RAAM | 100 (from Aug 2009) | 0.6, 0.3, 0.1 (momentum, volatility, correlation) | 0.900 | 0.907 at 0.7, 0.2, 0.1 | 0.812 | 81% | 60% of the paper's weights matched |
| AAM | 139 (from Aug 2007) | 0.2, 0.2, 0.3, 0.3 (momentum, volatility, correlation, trend) | 0.823 | 0.830 at 0.3, 0.4, 0.1, 0.2 | 0.812 | 68% | 47% of the paper's weights matched |

What this table says: both papers were rebuilt well enough to test (correlations of 0.90 and 0.82, above the 0.80 the registration
required): the rebuild rises and falls with the printed months, RAAM's closely, AAM's more loosely.

Worth noticing: equal weights track almost as well (0.81 for both), so the weights matter less than the shared factors; and a high
correlation says nothing about level, where the rebuild falls short every year (the Sharpe table above).


## Costs

One row is one kind of Indian ETF, bought and later sold for Rs 2 lakh (one 20% slot of the test capital) at the discount broker, from the new
costs.etf_round_trip; every rate is sourced in its docstring.

- kind: the cost kind
- ETFs: which of row 68's ETFs it covers
- STT (sale): securities transaction tax: 0.001% of the sale for equity-oriented funds only (NSE circular NSE/FATAX/73524, 31 March 2026); none on gold, gilt, liquid or foreign-share ETFs
- stamp duty (purchase): 0.015% of the purchase (the broker's published charges page)
- exchange + SEBI + GST: NSE 0.00297% and SEBI 0.0001% of each side, plus 18% GST on them (costs.py's equity rates)
- depository charge (sale): Rs 20 + 18% GST per ETF per day sold (the broker's published charges page)
- round trip: the total, in rupees
- % of the trade: the total as a share of Rs 2 lakh

| kind | ETFs | STT (sale) | stamp duty (purchase) | exchange + SEBI + GST | depository charge (sale) | round trip | % of the trade |
|---|---|---|---|---|---|---|---|
| equity | NIFTYBEES, JUNIORBEES, BANKBEES, PSUBNKBEES, INFRABEES | Rs 2 | Rs 30 | Rs 14.49 | Rs 23.60 | Rs 70.09 | 0.0350% |
| international | MON100, HNGSNGBEES | Rs 0 | Rs 30 | Rs 14.49 | Rs 23.60 | Rs 68.09 | 0.0340% |
| gold | GOLDBEES | Rs 0 | Rs 30 | Rs 14.49 | Rs 23.60 | Rs 68.09 | 0.0340% |
| gilt | LTGILTBEES | Rs 0 | Rs 30 | Rs 14.49 | Rs 23.60 | Rs 68.09 | 0.0340% |
| liquid | LIQUIDBEES | Rs 0 | Rs 30 | Rs 14.49 | Rs 23.60 | Rs 68.09 | 0.0340% |

What this table says: an ETF round trip costs about 0.035% of the money moved, a sixth of the 0.2222% share-delivery figure (which carries
0.1% STT on both sides).

Worth noticing: the depository charge is flat, so a small rebalancing trade pays proportionally more; the backtest charges a full round trip
on every rupee bought, small trades included. Bid-ask spreads are not included, and both broker pages showed NSE's charge at 0.00307% on
2026-10-02 (Rs 0.40 more on Rs 2 lakh), left at costs.py's rate.


Row 67's cost is the registered assumption of 0.05% of every dollar moved for liquid US ETFs at a zero-commission broker (half the bid-ask
plus slippage); this project has measured no US spread.

## Data, and the facts the design asked to confirm

One row is one US ETF downloaded from yfinance on 2026-10-02 into data/etf/us/ (daily OHLC; every price is scaled by the split- and
dividend-adjusted close).

- ticker: the ETF
- first trading day in yfinance: its first daily row
- dividends paid: dividend records in the file
- splits: split records in the file
- days missing against SPY's calendar: sessions with no row after its start

| ticker | first trading day in yfinance | dividends paid | splits | days missing against SPY's calendar |
|---|---|---|---|---|
| AGG | 2003-09-29 | 276 | 0 | 0 |
| DBC | 2006-02-06 | 9 | 0 | 0 |
| EEM | 2003-04-14 | 47 | 2 | 0 |
| EFA | 2001-08-27 | 47 | 1 | 0 |
| FXF | 2006-06-26 | 36 | 0 | 0 |
| FXY | 2007-02-13 | 0 | 0 | 0 |
| GLD | 2004-11-18 | 0 | 0 | 0 |
| IEF | 2002-07-30 | 291 | 0 | 0 |
| IGOV | 2009-01-30 | 105 | 1 | 0 |
| IJH | 2000-05-26 | 108 | 2 | 0 |
| IJR | 2000-05-26 | 106 | 2 | 0 |
| RWR | 2001-08-27 | 98 | 1 | 0 |
| SH | 2006-06-21 | 36 | 2 | 0 |
| SHY | 2002-07-30 | 290 | 0 | 0 |
| TIP | 2003-12-05 | 202 | 0 | 0 |
| TLT | 2002-07-30 | 289 | 0 | 0 |
| VAW | 2004-01-30 | 55 | 0 | 0 |
| VOX | 2004-09-29 | 55 | 0 | 0 |
| VV | 2004-01-30 | 91 | 0 | 0 |
| XLB | 1998-12-22 | 111 | 1 | 0 |
| XLE | 1998-12-22 | 112 | 1 | 0 |
| XLF | 1998-12-22 | 111 | 1 | 0 |
| XLI | 1998-12-22 | 110 | 0 | 0 |
| XLK | 1998-12-22 | 85 | 1 | 0 |
| XLP | 1998-12-22 | 111 | 0 | 0 |
| XLU | 1998-12-22 | 112 | 1 | 0 |
| XLV | 1998-12-22 | 106 | 0 | 0 |
| XLY | 1998-12-22 | 111 | 1 | 0 |
| SPY | 1993-01-29 | 136 | 0 | 0 |
| BIL | 2007-05-30 | 128 | 1 | 0 |

What this table says: every ticker is complete from its start; IGOV (January 2009) sets RAAM's first usable month and FXY (February 2007)
sets AAM's, so the calibration could not cover the papers' first years.

Worth noticing: the papers' early months used stand-in series they never name ('interpolations ... with consistent historical series'); no
rebuild can check those months.


One row is one Indian ETF from data/eod2_data/daily, the data the row registered.

- ETF: the fund
- first day in eod2: its first row
- unit splits eod2 had not adjusted (fixed here): days the price fell 10x or 100x because units were split; every earlier price is divided by the split here
- sessions with no trade, Jul 2016 to Aug 2026: NIFTYBEES sessions with no row; the last price is carried over
- last dividend (Trendlyne): its most recent dividend, from trendlyne.com's dividend pages (web source)

| ETF | first day in eod2 | unit splits eod2 had not adjusted (fixed here) | sessions with no trade, Jul 2016 to Aug 2026 | last dividend (Trendlyne) |
|---|---|---|---|---|
| NIFTYBEES | 2002-01-08 | 1:10 on 2019-12-19 | 0 | 12 Mar 2012 |
| JUNIORBEES | 2003-03-06 | 1:10 on 2004-02-11 | 0 | 13 Jul 2009 |
| BANKBEES | 2004-06-04 | 1:10 on 2019-12-19 | 0 | 14 Dec 2006 |
| PSUBNKBEES | 2007-11-01 | 1:10 on 2019-12-19 | 0 | 10 Nov 2009 |
| INFRABEES | 2010-10-05 | none | 1 | never |
| MON100 | 2011-03-31 | 1:10 on 2021-06-17 | 1 | never |
| HNGSNGBEES | 2010-03-18 | 1:10 on 2019-12-19 | 57 | never |
| GOLDBEES | 2007-03-19 | 1:100 on 2019-12-19 | 0 | never |
| LTGILTBEES | 2016-07-14 | none | 205 | none found (price keeps its coupons: +6.5% a year) |
| LIQUIDBEES | 2003-07-16 | none | 0 | pays daily, reinvested as units |

What this table says: eod2 had not adjusted seven ETF unit splits, contrary to its README, and none of the nine has paid a dividend since
2012, so no dividend add-back was needed.

Worth noticing: yfinance's .NS prices are split-adjusted but put each split one day late, and they miss the 2009-2012 dividends that
Trendlyne lists; so the row's own eod2 files were used, with the splits divided out.


- LIQUIDBEES's price sat at Rs 1,000.00 from start to end (it pays its return as daily dividends reinvested as units), so the cash return is
the Nifty 1D Rate index it tracks, fetched from niftyindices.com (daily, 2015 on) into data/etf/nifty_1d_rate_index.csv; the 6.5% fallback
was not needed.
- STT is charged only on the sale of equity-oriented fund units (NSE circular NSE/FATAX/73524, row 2A); an equity-oriented fund must hold at
least 65% in shares of listed Indian companies (Income-tax Act section 112A), so MON100 and HNGSNGBEES, which hold foreign shares, pay none,
like the gold, gilt and liquid ETFs.
- LTGILTBEES has 205 sessions without a trade since July 2016, 185 of them in 2016-2017; every ETF sits on NIFTYBEES's sessions with the
last price carried over, as registered. Its close of 16 March 2020 (+19% in a day, reversed the next day, 1,057 trades) is a real print in
both eod2 and yfinance and was left in.
- The Salient Risk Parity Index, the papers' other benchmark, is not in yfinance's free data; it is dropped, not replaced, as registered.

## The three things to take away

1. The printed Sharpe ratios of 1.94 and 2.53 did not survive publication: run unchanged, the models made 0.62 and 0.77 the papers' own way,
and after cost and cash they trailed their benchmarks.
2. Most of the shortfall is already there on the papers' own months (1.03 and 0.91 rebuilt, against 1.62 and 2.45 printed for the same
months): the printed returns cannot be rebuilt from the papers' text as it stands.
3. On Indian ETFs the engine is a calmer NIFTYBEES, not a better one: a tied Sharpe ratio, a smaller worst fall, less money (Rs 110,523
against Rs 130,006 a year on the test capital). It is not an edge for the owner.
