# Markov-chain order selection and stock-direction Markov chains: literature notes

Compiled 2026-09-09 from public web sources (all "Source: Web"; validate before forwarding). **unverified** = seen only in an abstract, search snippet or secondary citation.

## Topic 1: choosing the order of a discrete Markov chain

**Setup.** S states, order k, n observations. n_{i1…ik j} = count of transitions from history (i1…ik) to j; n_{i1…ik·} = row total; MLE p̂ = n_{i1…ik j}/n_{i1…ik·}. Maximised log-likelihood (Katz 1981 eq. 2.1, following Billingsley 1961):

  L_k = Σ n_{i1…ik j} · ln p̂_{i1…ik j}  (over cells with positive counts)

Free parameters of an order-k chain: **S^k (S−1)**.

**LR / chi-square test of order** (Anderson & Goodman 1957, https://projecteuclid.org/euclid.aoms/1177707039; Billingsley 1961, https://projecteuclid.org/euclid.aoms/1177705136). H0: order k vs H1: order m > k:

  η_{k,m} = −2 (L_k − L_m) ~ χ², df = (S^m − S^k)(S−1).

Anderson & Goodman also give the Pearson form Σ(obs − exp)²/exp and the k = 0 (independence) vs k = 1 case.

**AIC** (Tong 1975, J. Appl. Prob. 12:488-497, https://www.cambridge.org/core/services/aop-cambridge-core/content/view/F275B63B7FB34BBE62E50A74D23BA9BF/S0021900200048294a.pdf/div-class-title-determination-of-the-order-of-a-markov-chain-by-akaike-s-information-criterion-div.pdf): AIC(k) = −2 L_k + 2 S^k (S−1), minimise over k. Equivalent difference form against max order m: AIC(k) = η_{k,m} − 2(S^m − S^k)(S−1) (Katz eq. 2.2; Singer et al. 2014 eq. 7, https://arxiv.org/pdf/1403.1070).

**BIC** (Katz 1981, Technometrics 23(3):243-249, https://www.stat.cmu.edu/technometrics/80-89/VOL-23-03/v2303243.pdf): BIC(k) = −2 L_k + ln(n) · S^k (S−1); difference form BIC(k) = η_{k,m} − (S^m − S^k)(S−1) ln n (eq. 3.1). BIC penalty exceeds AIC's once n ≥ 8.

**Consistency.** Katz Theorem 1: AIC is inconsistent with positive asymptotic probability of over-estimating order; for a 2-state true-order-1 chain the over-fit probability is 0.135 (max order 3) and ≈0.170 (max order 4). Theorem 2: BIC is consistent. On Tel Aviv rainfall AIC (Gates & Tong) chose order 2, BIC order 1 with posterior P(order 2) < 0.01. Confirmed by Baigorri 2012 ("AIC inconsistent, BIC consistent but less efficient on small samples", https://arxiv.org/abs/1211.0266), Papapetrou & Kugiumtzis 2013 (orders > 1 need large data, https://arxiv.org/abs/1301.0148) and Singer et al. 2014 ("BIC exhibits a tendency to suggest lower orders than AIC … BIC is asymptotically consistent").

**Sample size.**
- General chi-square rule (Cochran 1954, via https://www.tandfonline.com/doi/full/10.1080/00031305.2017.1286260): no expected cell < 1, ≤ 20 % of cells < 5, all ≥ 5 for 2×2. An S-state order-k chain has S^{k+1} cells, so a binary order-k chain needs n ≫ 5·2^{k+1} merely for the χ² approximation.
- Markov-specific (Katz §4 simulations, 2-state order-1 chain): with strong persistence (p = .425, ρ = .412) BIC is "nearly always" right for n ≥ 200 and AIC over-fits at its asymptotic rate from n ≥ 100. With weak persistence (p = .380, ρ = .099) **both criteria under-estimate order 1** at small n and BIC only beats AIC at n = 1,500. Katz concludes higher-than-first-order chains "need not be considered" for rainfall. Daily stock direction is in this weak regime.
- Singer et al.: parameters grow exponentially in k; raw likelihood always favours higher order, so a penalty is mandatory and "the more data we observe, the more amenable we are towards more complex models".

## Topic 2: Markov chains applied to stock / index direction

| Paper | Market | States | Order / tested? | Sample | Key finding |
|---|---|---|---|---|---|
| Parimyndhan & Kannan 2024, J. Electrical Systems 20-7s:2294-2301 (low-tier), https://journal.esrgroups.org/jes/article/download/3964/2918/7178 | NIFTY 50 daily close | 4 = non-overlapping pairs of up/down days: HH, HL, LH, LL | Order 1 on pair sequence, assumed, untested. Not a true 2nd-order daily chain (HH→LL non-zero) | 495 days (PDF gives both Sep 2020 and Sep 2021 as start; 247 pairs) | TPM rows HH (.41 .22 .13 .24), HL (.23 .12 .29 .36), LH (.37 .29 .16 .18), LL (.28 .23 .28 .21); stationary (.331 .215 .208 .246) ≈ marginals; mild HH persistence (.41 vs .33) |
| Verma & Jha 2025, SSRN, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5063966 | NIFTY 50 daily close | 3: up / down / flat (flat = 0.2 %, effectively binary) | Order 1 assumed; untested (**unverified**, abstract) | 493 days, Dec 2022–Dec 2024 | Long-run .5639 up / .4341 down / .0020 flat: base rates, not dependence |
| Niraimathi & Prabhadevi 2025, IJASRET 9(8) (low-tier), https://www.ijasret.com/VolumeArticles/FullTextPDF/1588_8.STOCK_MARKET_TREND_ANALYSIS_AND_PREDICTION_USINGMARKOV_CHAIN_ON_NATIONAL_STOCK_EXCHANGE.pdf | ITC Ltd, single NSE stock | 2: up / down | Order 1 assumed; untested | 700 days, Apr 2020–Jan 2023 | P(up\|up) = .5014, P(up\|down) = .5058: ≈0.5 pp, no usable memory |
| Vasanthi, Subha & Nambi 2011, J. Banking Fin. Services & Insurance Res. 1(1):72-91, cited in https://www.researchgate.net/publication/362075778 | BSE Sensex etc. | bull / bear | Order 1 (**unverified**, secondary) | **unverified** | TPMs for direction forecast; effect sizes unavailable |
| Bhusal 2017, IJSER 8(10) (low-tier), https://www.researchgate.net/publication/326929460 | NEPSE (Nepal) | 3: up / same / down | Order 1 assumed (**unverified**, abstract) | 2,741 days, 2007–2017 | Stationary .3855 / .1707 / .4436 |
| Doubleday & Esunge 2011, J. Math. & Stat. 7(2):103-106, https://thescipub.com/abstract/jmssp.2011.103.106 | DJIA + 5 stocks | gain/loss; or small/moderate/large gain or loss | Order 1 assumed | not in abstract | Portfolio TPM ≈ DJIA TPM; no dependence claim |
| Fielitz & Bhargava 1973, Operations Research 21(6):1183-1199 (peer-reviewed), https://pubsonline.informs.org/doi/10.1287/opre.21.6.1183 | 200 NYSE stocks, daily and weekly | 3: up / down / small, thresholds from MAD of log-price changes | Order **tested** (χ² tests of order and stationarity) | Dec 1963–Nov 1968 | Daily: "first- or higher-order nonstationary" chain (short memory, shifting TPM); **no dependence at weekly lags** |
| McQueen & Thorley 1991, J. Finance 46(1):239-263 (peer-reviewed), https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.1991.tb03751.x | US **annual** real returns | 2: high / low | Conditioned on prior years (2nd-order, **unverified**) | postwar | Low returns follow runs of high returns: annual mean reversion |
| Okafor (n.d.), SSRN, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3645482 | stock returns (**unverified**) | **unverified** | AIC → order 2, BIC → order 1 (**unverified**, snippet) | **unverified** | AIC-over-BIC over-fit pattern on financial data |

Related, not a plain chain: Fievet & Sornette 2016, arXiv:1610.03724 (https://arxiv.org/abs/1610.03724) fit decision trees to 20 years of S&P 500 return signs; some trees significant at 99 % but break even with buy-and-hold at 21 bp transaction cost; anomalies cluster in crises.

**Overnight-return anomaly.**
- Cooper, Cliff & Gulen 2008, SSRN https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1004081 (PDF https://assets.super.so/e46b77e7-ee08-445e-b43f-4ffd88ae0a0e/files/d0749895-bc80-4bf5-9b53-fed6eed60914.pdf): S&P 500 constituents 1993–2006, TAQ data. Night (close-to-open) mean +2.82 to +4.76 bp/day (t = 3.86–17.83); day (open-to-close) −2.85 to +0.22 bp (t = −6.02–0.16). Equity premium "solely due to overnight returns"; robust across stocks, indexes, futures, NYSE/Nasdaq, weekdays; partly high opens fading in the first hour.
- Boyarchenko, Larsen & Whelan 2021, NY Fed, https://libertystreeteconomics.newyorkfed.org/2021/05/the-overnight-drift-in-us-equity-returns: S&P 500 futures 1998–2019, overnight 2.6 % of 4.3 % annualised close-to-close; "opening reversal" negative until midday.
- Knuteson 2020, arXiv:2010.01727 (https://arxiv.org/pdf/2010.01727): world indices overnight "wildly positive", intraday "disturbingly negative"; India coverage **unverified**.
- India: no peer-reviewed paper found. Blog, no code: Zerodha "In The Money", Oct 2025, https://inthemoneybyzerodha.substack.com/p/the-overnight-drift-why-markets-move — NIFTY 2000–2025: overnight muted pre-2010, consistently positive overnight / negative intraday after the Oct 2010 NSE pre-open auction; Sensex shows it back to 2000. **unverified**.

## Takeaways for a NIFTY 50 daily up/down chain

- All Indian papers found fit order 1 by assumption; their "long-run" outputs are the marginal up frequency (~0.55–0.56). None tests order or independence; none is in a strong venue.
- The one peer-reviewed order test on daily direction (Fielitz & Bhargava) finds weak, non-stationary lag-1 memory and nothing at weekly lags; ITC data show P(up|up) − P(up|down) ≈ 0.5 pp. Expect 0.5–2 pp transition-probability differences, not 5–10.
- Select with BIC (Katz), report AIC and the Anderson-Goodman LR test beside it; AIC over-fits a binary order-1 chain ~14–17 % of the time asymptotically.
- With S = 2, n ≈ 2,500 days, orders 0–5 are estimable (2^{k+1} cells; k = 5 gives 64 cells, ~39 expected each, above Cochran's floor). Data is not the constraint; signal is.
- Katz's ρ is P(1|1) − P(1|0); his "weak" case ρ = .099 needs n ~ 1,500 before BIC out-performs AIC. The ITC data imply |ρ| ≈ .004, ~20× weaker, so a BIC pick of order 0 or 1 on NIFTY is the expected result ("no exploitable memory"), not a data shortage.
- Test stationarity across sub-periods; Fielitz & Bhargava and McQueen & Thorley both find shifting TPMs.
- The overnight/intraday split (US night ≈ +3–5 bp/day vs day ≈ 0) is bigger and better documented than daily-direction memory; for NIFTY only blog evidence exists, so a close-to-open / open-to-close decomposition is the higher-value experiment.
- Any edge must clear ~20 bp round-trip costs (Fievet & Sornette break-even); a 1–2 pp shift in P(up) cannot.
