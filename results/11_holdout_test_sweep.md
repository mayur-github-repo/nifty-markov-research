# Step 10 - holdout test repeated at several split dates

One row per split date. The same test, re-run with the train/test boundary moved. If the edges were real, every row would show high sign survival and a positive correlation.

## Every split date

**sign survived %** of the cases that beat the base rate in train, how many still beat it in test. 50% is a coin flip. **mean drift** how far the test probability fell below the train probability, in percentage points. **correlation** between train edge and test edge across cases, with its p-value; a p-value above 0.05 means the pattern could easily be chance.

| split      |   train days |   test days |   cases tested |   cases w/ +edge in train |   sign survived % |   mean edge train |   mean edge test |   mean drift |   correlation |   p-value |
|:-----------|-------------:|------------:|---------------:|--------------------------:|------------------:|------------------:|-----------------:|-------------:|--------------:|----------:|
| 2020-01-01 |      1221.00 |     1568.00 |          24.00 |                     18.00 |             77.78 |              4.94 |             3.26 |        -4.89 |          0.23 |      0.28 |
| 2021-01-01 |      1472.00 |     1317.00 |          30.00 |                     23.00 |             69.57 |              5.20 |             3.94 |        -5.06 |          0.30 |      0.11 |
| 2022-01-01 |      1716.00 |     1072.00 |          32.00 |                     25.00 |             68.00 |              5.37 |             2.64 |        -7.32 |          0.36 |      0.05 |
| 2023-01-01 |      1963.00 |      825.00 |          28.00 |                     24.00 |             50.00 |              5.38 |            -0.19 |        -8.43 |          0.07 |      0.71 |
| 2024-01-01 |      2209.00 |      580.00 |          25.00 |                     20.00 |             60.00 |              6.02 |             2.17 |        -5.20 |         -0.16 |      0.43 |

## Verdict

Sign survival across splits: 50% to 78% (coin flip = 50%). Mean edge shrinks from +5.4 points in train to +2.4 in test. Probabilities drift down by 6.2 points on average. Splits where the correlation is unlikely to be chance: 1 of 5.
