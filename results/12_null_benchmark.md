# Step 11 - what pure noise produces from the same search

Real history: 2,789 days, 9 distinct GAP/SESSION labels. Search settings copied from step 9: families G0, G1, G2, S0, S1, S2, minimum 50 days per case, six events per case, best event chosen by Wilson lower bound, edge measured against the base rate.

Repetitions: 300 per null. Random seed 7, so re-running gives identical numbers.

## What the search found on the REAL data

Cases clearing 50 days: 53.  Cases with an edge of at least 10 points: 4.  Largest edge found anywhere: 13.1 points.

## What the same search found on data with no memory at all

Each column is one kind of fake history. Read the pairs: 'mean ...' is what noise produced on average, 'real ...' is what the actual NIFTY data produced. The two 'P(...)' rows are the ones that matter: they are the probability that pure noise matches or beats the real result. A P above about 0.05 means the real result is not distinguishable from noise.

|                                |   iid |   block (20d) |
|:-------------------------------|------:|--------------:|
| mean reliable cases            | 51.58 |         53.17 |
| real reliable cases            | 53.00 |         53.00 |
| mean cases with edge >= 10     |  2.40 |          9.38 |
| real cases with edge >= 10     |  4.00 |          4.00 |
| P(noise gives >= 4 such cases) |  0.24 |          1.00 |
| mean largest edge              | 13.03 |         18.59 |
| 95th pct of largest edge       | 17.39 |         24.27 |
| real largest edge              | 13.12 |         13.12 |
| P(noise beats real max)        |  0.44 |          0.98 |

## The honest bar

iid: an edge must exceed 17.4 points to be outside the top 5% of what this search produces from noise. The project's best is 13.1 points.

block (20d): an edge must exceed 24.3 points to be outside the top 5% of what this search produces from noise. The project's best is 13.1 points.

Note this is a bar for the BEST case in an enumeration, which is the right comparison when you pick the winner after looking. If you fix one case in advance and test only that, the ordinary significance test applies instead and the bar is far lower.
