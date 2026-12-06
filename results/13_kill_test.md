# Step 13: kill test - does the DN/UP -> gap UP case exist anywhere else?

## Verdict

**The case passes on 2 of 7 instruments outside NIFTY 50 while its mirror-image control, which has no reason to work, passes on 2 - including NIFTY AUTO, which passes both ways - so there is no evidence the condition picks out anything real.**


## What is being tested

Every day gets two labels. GAP compares today's open with yesterday's close: UP above +0.15%, DN below -0.15%, FLAT in between. SESSION compares today's close with today's open: UP above +0.25%, DN below -0.25%, FLAT in between. A day is written GAP/SESSION.


The case: yesterday was DN/UP (gapped down, then rose during the day) and today opened with an UP gap. The prediction: today's session will NOT be FLAT, i.e. it moves more than 0.25% from its own open, either way.


PASS needs all three of: edge >= 8 points over that instrument's own base rate, one-sided binomial p < 0.05 (the chance of seeing this many hits or more if the case were no better than the base rate), and n >= 50 days. Anything less is a FAIL.


NIFTY 50 is shown for reference only. It is the data the case was found in, so it cannot test itself and is excluded from the pass tally. Its row here reproduces the project's existing number exactly - the S1 line `X(t)=DN/UP, G(t+1)=UP` in results/10_all_cases.md - which is the check that this script labels days the same way step 9 does. The brief for this test quoted the case as roughly 87% on about 111 days; the project's own committed tables put it at 83.2% on 107 days in step 9 and 89.7% on the 78-day training half in step 11, and it is the step-9 number this script matches.


## Table 1: the pre-registered case, per instrument

Each row is one instrument. `days` is how many labelled trading days it has and `from`/`to` its date range; `base rate %` is how often ANY day is not-FLAT on that instrument; `n` is how many days matched the case; `case %` is how often those days were not-FLAT; `edge pts` is case minus base; `p` is the one-sided binomial p-value; `why` names the criteria that failed.

| instrument   |   days | from       | to         |   base rate % |   n |   case % |   edge pts |   p (one-sided) | verdict          | why                                          |
|:-------------|-------:|:-----------|:-----------|--------------:|----:|---------:|-----------:|----------------:|:-----------------|:---------------------------------------------|
| NIFTY 50     |   2789 | 2015-01-12 | 2026-05-14 |          70.1 | 107 |     83.2 |       13.1 |          0.0014 | PASS (in-sample) | the data the case was found in - not counted |
| NIFTY BANK   |   2789 | 2015-01-12 | 2026-05-14 |          75.8 | 157 |     81.5 |        5.7 |          0.0535 | FAIL             | edge<8, p>=0.05                              |
| NIFTY IT     |   2790 | 2015-01-12 | 2026-05-15 |          78.9 | 119 |     78.2 |       -0.7 |          0.6252 | FAIL             | edge<8, p>=0.05                              |
| NIFTY PHARMA |   2789 | 2015-01-12 | 2026-05-15 |          78.8 |  90 |     81.1 |        2.3 |          0.3505 | FAIL             | edge<8, p>=0.05                              |
| NIFTY FMCG   |   2789 | 2015-01-12 | 2026-05-15 |          73.9 | 104 |     82.7 |        8.8 |          0.0233 | PASS             | all three met                                |
| NIFTY AUTO   |   2788 | 2015-01-12 | 2026-05-14 |          79.7 | 123 |     88.6 |        8.9 |          0.0066 | PASS             | all three met                                |
| NIFTY METAL  |   2789 | 2015-01-12 | 2026-05-15 |          84.5 | 144 |     87.5 |        3.0 |          0.1888 | FAIL             | edge<8, p>=0.05                              |
| SENSEX       |   7156 | 1997-07-02 | 2026-09-09 |          77.5 | 327 |     83.2 |        5.7 |          0.0071 | FAIL             | edge<8                                       |



**2 of 7 instruments passed** (NIFTY FMCG, NIFTY AUTO). NIFTY 50 is not included in that count.


Those passes clear the 8-point bar by 0.8 to 0.9 points, against the 13.1 points the case showed on the NIFTY 50 data it was found in. Nothing outside NIFTY 50 reproduces the original size.


## Table 2: the control - the same case with the condition reversed

Same instruments, same outcome, but the condition is mirrored: yesterday UP/DN and today's gap DN. Columns mean exactly what they do in Table 1. There is no reason for the mirror image to work; if it scores as well as the real case, the real case is not picking out anything.

| instrument   |   days | from       | to         |   base rate % |   n |   case % |   edge pts |   p (one-sided) | verdict   | why             |
|:-------------|-------:|:-----------|:-----------|--------------:|----:|---------:|-----------:|----------------:|:----------|:----------------|
| NIFTY 50     |   2789 | 2015-01-12 | 2026-05-14 |          70.1 | 143 |     72.0 |        2.0 |          0.3402 | FAIL      | edge<8, p>=0.05 |
| NIFTY BANK   |   2789 | 2015-01-12 | 2026-05-14 |          75.8 | 171 |     78.9 |        3.1 |          0.1925 | FAIL      | edge<8, p>=0.05 |
| NIFTY IT     |   2790 | 2015-01-12 | 2026-05-15 |          78.9 | 147 |     87.8 |        8.9 |          0.0037 | PASS      | all three met   |
| NIFTY PHARMA |   2789 | 2015-01-12 | 2026-05-15 |          78.8 | 134 |     81.3 |        2.5 |          0.2746 | FAIL      | edge<8, p>=0.05 |
| NIFTY FMCG   |   2789 | 2015-01-12 | 2026-05-15 |          73.9 | 116 |     78.4 |        4.6 |          0.1560 | FAIL      | edge<8, p>=0.05 |
| NIFTY AUTO   |   2788 | 2015-01-12 | 2026-05-14 |          79.7 | 162 |     89.5 |        9.8 |          0.0007 | PASS      | all three met   |
| NIFTY METAL  |   2789 | 2015-01-12 | 2026-05-15 |          84.5 | 173 |     86.1 |        1.7 |          0.3168 | FAIL      | edge<8, p>=0.05 |
| SENSEX       |   7156 | 1997-07-02 | 2026-09-09 |          77.5 | 378 |     84.4 |        6.9 |          0.0006 | FAIL      | edge<8          |



The reversed condition passes the same bar on 2 of 7 instruments (NIFTY IT, NIFTY AUTO).


## Table 3: how independent are these tests really?

Each row is one instrument. `correlation with NIFTY 50` is the Pearson correlation of daily close-to-close returns against NIFTY 50's, on the days both have data; `overlap days` is how many days that is. A pass on something correlated 0.9 with NIFTY 50 is close to re-running the same test on the same market, not an independent confirmation.

| instrument   |   correlation with NIFTY 50 |   overlap days |
|:-------------|----------------------------:|---------------:|
| NIFTY BANK   |                        0.89 |           2789 |
| NIFTY IT     |                        0.60 |           2789 |
| NIFTY PHARMA |                        0.54 |           2788 |
| NIFTY FMCG   |                        0.66 |           2788 |
| NIFTY AUTO   |                        0.81 |           2788 |
| NIFTY METAL  |                        0.71 |           2788 |
| SENSEX       |                        0.99 |           2777 |



Reading the three tables together: a PASS in Table 1 only means something if the same instrument does NOT pass in Table 2, and if Table 3 shows it is not simply NIFTY 50 again under another name.


## Data notes

- Sector indices: all six requested files were obtained from the same Kaggle dataset (`debashis74017/nifty-50-minute-data`) and copied into `data/`. None were missing.

- Sector daily bars are built exactly the way `mclib.load_tradeable_daily` builds NIFTY 50's: 09:15-15:30 bars only, open = first bar's open, close = last bar's close, and a day is thrown out if it has fewer than 300 one-minute bars.

- **Sensex is not comparable in one respect**: it is not in the Kaggle set, so it comes from Yahoo (ticker ^BSESN) as ready-made daily bars. Its close is the exchange's OFFICIAL closing price rather than the last traded value of the index. That makes its session slightly different from the other instruments', where the close is a price you could have traded at.

- Sensex artefact days removed: 20 in total. Yahoo sometimes backfills the open from the close, which would fake exact-zero moves into the base rate. Counted by year below (a day can trip more than one check).

|   year |   missing or non-positive price |   open == close |   open == previous close |
|-------:|--------------------------------:|----------------:|-------------------------:|
|   1998 |                               0 |               0 |                        1 |
|   2000 |                               0 |               0 |                        1 |
|   2001 |                               0 |               0 |                        3 |
|   2002 |                               0 |               0 |                        2 |
|   2003 |                               0 |               0 |                        1 |
|   2005 |                               0 |               0 |                        1 |
|   2009 |                               0 |               0 |                        3 |
|   2010 |                               0 |               0 |                        6 |
|   2026 |                               1 |               0 |                        1 |



- Sensex history is far longer than the sector indices' (Yahoo goes back to 1997, the Kaggle minute files start in 2015). Its larger `n` is more days, not a stronger test of the same era.

- Testing 7 instruments at p < 0.05 means at most about 0.35 false passes are expected by chance alone - fewer than that in practice, because the 8-point edge bar is the harder of the two at these base rates, and because the instruments are correlated with each other (Table 3) rather than being independent tries. That is context for reading the result, not a reason to move the bar; the pass rule above is applied exactly as written.

- Nothing was unobtainable: every instrument on the list was tested.
