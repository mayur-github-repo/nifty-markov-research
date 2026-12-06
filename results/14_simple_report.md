# The simple table - what happened next, and how often

2,789 trading days, 2015-01-12 to 2026-05-14. Cases shown: every one that occurred at least 20 times. Nothing is dropped.

**Warning.** These are historical counts from a search over thousands of cases. A separate
null test (results/12_null_benchmark.md) shows this same search pulls a 13-point best edge out
of pure noise, the same as the best found here, so every row below is a hypothesis, not proof.

What the two words mean:

- **gap** = a day's open vs the previous close. UP above +0.15%, DN below -0.15%, else FLAT.
- **session** = a day's close vs its own open. UP above +0.25%, DN below -0.25%, else FLAT.

What the columns mean:

- **case** = what you already know; **n** = how many days in history matched it (small n, weak evidence).
- **UP% / FLAT% / DN%** = share of those n days where the predicted move landed in that band.
- **not UP%** = FLAT + DN. **not DN%** = UP + FLAT. Two bands added, so these are always the larger numbers.
- **best / fraction** = the biggest of the five and its raw count: 34/107 = happened 34 times in
  107 days. It is always a "not" event because those add two bands; read UP% / DN% for direction.
- **95% low** = the lowest true probability that could plausibly have produced what we saw, given how few days it was measured on; rank by this when comparing rows of different sizes.
- **trust** = "too few" when the case happened fewer than 50 times.

Rows are sorted with the highest probability at the top.

## Table A - at today's close, predicting TOMORROW'S GAP

With nothing known at all, over all 2,789 days: UP 50.1%, FLAT 29.4%, DN 20.4%, not UP 49.9%, not DN 79.6%.

| case | n | UP% | FLAT% | DN% | not UP% | not DN% | best | fraction | 95% low | trust |
|---|---|---|---|---|---|---|---|---|---|---|
| yesterday gap UP, session FLAT; today gap DN, session UP | 26 | 69.2% | 23.1% | 7.7% | 30.8% | 92.3% | not DN | 24/26 | 75.9% | too few |
| yesterday gap FLAT, session FLAT; today gap UP, session FLAT | 45 | 55.6% | 35.6% | 8.9% | 44.4% | 91.1% | not DN | 41/45 | 79.3% | too few |
| yesterday gap UP, session FLAT; today gap UP, session UP | 57 | 59.6% | 29.8% | 10.5% | 40.4% | 89.5% | not DN | 51/57 | 78.9% | ok |
| yesterday gap FLAT, session DN; today gap FLAT, session UP | 27 | 51.9% | 37.0% | 11.1% | 48.1% | 88.9% | not DN | 24/27 | 71.9% | too few |
| yesterday gap UP, session UP; today gap UP, session FLAT | 103 | 48.5% | 39.8% | 11.7% | 51.5% | 88.3% | not DN | 91/103 | 80.7% | ok |
| yesterday gap FLAT, session DN; today gap UP, session FLAT | 33 | 63.6% | 24.2% | 12.1% | 36.4% | 87.9% | not DN | 29/33 | 72.7% | too few |
| yesterday gap FLAT, session DN; today gap UP, session UP | 48 | 60.4% | 27.1% | 12.5% | 39.6% | 87.5% | not DN | 42/48 | 75.3% | too few |
| yesterday gap FLAT, session FLAT; today gap FLAT, session UP | 32 | 50.0% | 37.5% | 12.5% | 50.0% | 87.5% | not DN | 28/32 | 71.9% | too few |
| yesterday gap UP, session FLAT; today gap FLAT, session UP | 32 | 56.2% | 31.2% | 12.5% | 43.8% | 87.5% | not DN | 28/32 | 71.9% | too few |
| yesterday gap FLAT, session FLAT; today gap FLAT, session FLAT | 31 | 38.7% | 48.4% | 12.9% | 61.3% | 87.1% | not DN | 27/31 | 71.1% | too few |
| yesterday gap UP, session DN; today gap DN, session UP | 53 | 54.7% | 32.1% | 13.2% | 45.3% | 86.8% | not DN | 46/53 | 75.2% | ok |
| yesterday gap UP, session DN; today gap UP, session UP | 96 | 61.5% | 25.0% | 13.5% | 38.5% | 86.5% | not DN | 83/96 | 78.2% | ok |
| yesterday gap UP, session UP; today gap FLAT, session UP | 36 | 63.9% | 22.2% | 13.9% | 36.1% | 86.1% | not DN | 31/36 | 71.3% | too few |
| yesterday gap UP, session FLAT; today gap UP, session FLAT | 78 | 44.9% | 41.0% | 14.1% | 55.1% | 85.9% | not DN | 67/78 | 76.5% | ok |
| today gap FLAT, session UP | 252 | 51.2% | 34.1% | 14.7% | 48.8% | 85.3% | not DN | 215/252 | 80.4% | ok |
| yesterday gap FLAT, session UP; today gap UP, session UP | 34 | 64.7% | 20.6% | 14.7% | 35.3% | 85.3% | not DN | 29/34 | 69.9% | too few |
| yesterday gap FLAT, session DN; today gap DN, session DN | 27 | 55.6% | 29.6% | 14.8% | 44.4% | 85.2% | not DN | 23/27 | 67.5% | too few |
| today gap UP, session FLAT | 420 | 52.4% | 32.4% | 15.2% | 47.6% | 84.8% | not DN | 356/420 | 81.0% | ok |
| today gap UP, session UP | 447 | 59.1% | 24.2% | 16.8% | 40.9% | 83.2% | not DN | 372/447 | 79.5% | ok |
| yesterday gap UP, session DN; today gap FLAT, session FLAT | 41 | 53.7% | 29.3% | 17.1% | 46.3% | 82.9% | not DN | 34/41 | 68.7% | too few |
| today gap DN, session UP | 203 | 52.7% | 30.0% | 17.2% | 47.3% | 82.8% | not DN | 168/203 | 77.0% | ok |
| yesterday gap DN, session FLAT; today gap FLAT, session DN | 23 | 43.5% | 39.1% | 17.4% | 56.5% | 82.6% | not DN | 19/23 | 62.9% | too few |
| yesterday gap FLAT, session UP; today gap FLAT, session UP | 23 | 39.1% | 43.5% | 17.4% | 60.9% | 82.6% | not DN | 19/23 | 62.9% | too few |
| yesterday gap UP, session DN; today gap FLAT, session DN | 57 | 50.9% | 31.6% | 17.5% | 49.1% | 82.5% | not DN | 47/57 | 70.6% | ok |
| yesterday gap UP, session DN; today gap UP, session FLAT | 56 | 51.8% | 30.4% | 17.9% | 48.2% | 82.1% | not DN | 46/56 | 70.2% | ok |
| yesterday gap FLAT, session UP; today gap FLAT, session FLAT | 28 | 42.9% | 39.3% | 17.9% | 57.1% | 82.1% | not DN | 23/28 | 64.4% | too few |
| yesterday gap FLAT, session FLAT; today gap UP, session UP | 38 | 55.3% | 26.3% | 18.4% | 44.7% | 81.6% | not DN | 31/38 | 66.6% | too few |
| yesterday gap UP, session UP; today gap UP, session UP | 74 | 58.1% | 23.0% | 18.9% | 41.9% | 81.1% | not DN | 60/74 | 70.7% | ok |
| yesterday gap DN, session UP; today gap FLAT, session DN | 31 | 51.6% | 29.0% | 19.4% | 48.4% | 80.6% | not DN | 25/31 | 63.7% | too few |
| yesterday gap UP, session UP; today gap FLAT, session DN | 31 | 67.7% | 12.9% | 19.4% | 32.3% | 80.6% | not DN | 25/31 | 63.7% | too few |
| yesterday gap UP, session DN; today gap DN, session DN | 50 | 54.0% | 26.0% | 20.0% | 46.0% | 80.0% | not DN | 40/50 | 67.0% | ok |
| yesterday gap FLAT, session FLAT; today gap DN, session UP | 20 | 30.0% | 50.0% | 20.0% | 70.0% | 80.0% | not DN | 16/20 | 58.4% | too few |
| today gap FLAT, session FLAT | 261 | 46.4% | 33.3% | 20.3% | 53.6% | 79.7% | not DN | 208/261 | 74.4% | ok |
| yesterday gap FLAT, session DN; today gap FLAT, session FLAT | 29 | 48.3% | 31.0% | 20.7% | 51.7% | 79.3% | not DN | 23/29 | 61.6% | too few |
| today gap DN, session FLAT | 154 | 50.6% | 28.6% | 20.8% | 49.4% | 79.2% | not DN | 122/154 | 72.1% | ok |
| yesterday gap FLAT, session DN; today gap DN, session FLAT | 24 | 41.7% | 37.5% | 20.8% | 58.3% | 79.2% | not DN | 19/24 | 59.5% | too few |
| yesterday gap FLAT, session UP; today gap UP, session FLAT | 47 | 48.9% | 29.8% | 21.3% | 51.1% | 78.7% | not DN | 37/47 | 65.1% | too few |
| yesterday gap UP, session DN; today gap FLAT, session UP | 56 | 42.9% | 35.7% | 21.4% | 57.1% | 78.6% | not DN | 44/56 | 66.2% | ok |
| yesterday gap FLAT, session DN; today gap DN, session UP | 23 | 34.8% | 43.5% | 21.7% | 65.2% | 78.3% | not DN | 18/23 | 58.1% | too few |
| yesterday gap UP, session UP; today gap FLAT, session FLAT | 41 | 43.9% | 34.1% | 22.0% | 56.1% | 78.0% | not DN | 32/41 | 63.3% | too few |
| yesterday gap UP, session FLAT; today gap UP, session DN | 85 | 48.2% | 29.4% | 22.4% | 51.8% | 77.6% | not DN | 66/85 | 67.7% | ok |
| yesterday gap DN, session DN; today gap DN, session DN | 22 | 54.5% | 22.7% | 22.7% | 45.5% | 77.3% | not DN | 17/22 | 56.6% | too few |
| yesterday gap UP, session FLAT; today gap FLAT, session FLAT | 57 | 49.1% | 28.1% | 22.8% | 50.9% | 77.2% | not DN | 44/57 | 64.8% | ok |
| yesterday gap DN, session UP; today gap UP, session DN | 52 | 51.9% | 25.0% | 23.1% | 48.1% | 76.9% | not DN | 40/52 | 63.9% | ok |
| yesterday gap DN, session DN; today gap UP, session UP | 39 | 59.0% | 17.9% | 23.1% | 41.0% | 76.9% | not DN | 30/39 | 61.7% | too few |
| yesterday gap UP, session UP; today gap DN, session UP | 26 | 65.4% | 11.5% | 23.1% | 34.6% | 76.9% | not DN | 20/26 | 57.9% | too few |
| yesterday gap DN, session FLAT; today gap UP, session UP | 25 | 56.0% | 20.0% | 24.0% | 44.0% | 76.0% | not DN | 19/25 | 56.6% | too few |
| today gap FLAT, session DN | 308 | 44.8% | 31.2% | 24.0% | 55.2% | 76.0% | not DN | 234/308 | 70.9% | ok |
| yesterday gap DN, session UP; today gap UP, session UP | 36 | 52.8% | 22.2% | 25.0% | 47.2% | 75.0% | not DN | 27/36 | 58.9% | too few |
| yesterday gap UP, session UP; today gap DN, session DN | 32 | 53.1% | 21.9% | 25.0% | 46.9% | 75.0% | not DN | 24/32 | 57.9% | too few |
| yesterday gap FLAT, session FLAT; today gap FLAT, session DN | 24 | 41.7% | 33.3% | 25.0% | 58.3% | 75.0% | not DN | 18/24 | 55.1% | too few |
| yesterday gap DN, session DN; today gap FLAT, session DN | 20 | 50.0% | 25.0% | 25.0% | 50.0% | 75.0% | not DN | 15/20 | 53.1% | too few |
| yesterday gap FLAT, session UP; today gap FLAT, session DN | 35 | 25.7% | 45.7% | 28.6% | 74.3% | 71.4% | not UP | 26/35 | 57.9% | too few |
| yesterday gap UP, session DN; today gap UP, session DN | 81 | 34.6% | 39.5% | 25.9% | 65.4% | 74.1% | not DN | 60/81 | 63.6% | ok |
| yesterday gap FLAT, session FLAT; today gap UP, session DN | 38 | 36.8% | 36.8% | 26.3% | 63.2% | 73.7% | not DN | 28/38 | 58.0% | too few |
| yesterday gap UP, session UP; today gap UP, session DN | 87 | 44.8% | 28.7% | 26.4% | 55.2% | 73.6% | not DN | 64/87 | 63.4% | ok |
| today gap DN, session DN | 213 | 50.7% | 22.5% | 26.8% | 49.3% | 73.2% | not DN | 156/213 | 66.9% | ok |
| today gap UP, session DN | 530 | 44.0% | 29.1% | 27.0% | 56.0% | 73.0% | not DN | 387/530 | 69.1% | ok |
| yesterday gap UP, session DN; today gap DN, session FLAT | 40 | 40.0% | 32.5% | 27.5% | 60.0% | 72.5% | not DN | 29/40 | 57.2% | too few |
| yesterday gap DN, session DN; today gap UP, session DN | 45 | 46.7% | 24.4% | 28.9% | 53.3% | 71.1% | not DN | 32/45 | 56.6% | too few |
| yesterday gap FLAT, session UP; today gap UP, session DN | 48 | 39.6% | 31.2% | 29.2% | 60.4% | 70.8% | not DN | 34/48 | 56.8% | too few |
| yesterday gap DN, session DN; today gap UP, session FLAT | 24 | 54.2% | 16.7% | 29.2% | 45.8% | 70.8% | not DN | 17/24 | 50.8% | too few |
| yesterday gap DN, session FLAT; today gap UP, session DN | 37 | 51.4% | 18.9% | 29.7% | 48.6% | 70.3% | not DN | 26/37 | 54.2% | too few |
| yesterday gap UP, session FLAT; today gap FLAT, session DN | 47 | 42.6% | 27.7% | 29.8% | 57.4% | 70.2% | not DN | 33/47 | 56.0% | too few |
| yesterday gap DN, session DN; today gap DN, session UP | 22 | 54.5% | 13.6% | 31.8% | 45.5% | 68.2% | not DN | 15/22 | 47.3% | too few |
| yesterday gap FLAT, session DN; today gap FLAT, session DN | 40 | 32.5% | 35.0% | 32.5% | 67.5% | 67.5% | not UP | 27/40 | 52.0% | too few |
| yesterday gap FLAT, session DN; today gap UP, session DN | 57 | 43.9% | 21.1% | 35.1% | 56.1% | 64.9% | not DN | 37/57 | 51.9% | ok |
| yesterday gap UP, session FLAT; today gap DN, session DN | 20 | 50.0% | 10.0% | 40.0% | 50.0% | 60.0% | not DN | 12/20 | 38.7% | too few |

## Table B - at 09:15 tomorrow with the gap on screen, predicting TOMORROW'S SESSION

With nothing known at all, over all 2,789 days: UP 32.4%, FLAT 29.9%, DN 37.7%, not UP 67.6%, not DN 62.3%.

| case | n | UP% | FLAT% | DN% | not UP% | not DN% | best | fraction | 95% low | trust |
|---|---|---|---|---|---|---|---|---|---|---|
| yesterday gap UP, session UP; today gap UP, session DN; tomorrow's gap FLAT | 25 | 48.0% | 40.0% | 12.0% | 52.0% | 88.0% | not DN | 22/25 | 70.0% | too few |
| yesterday gap UP, session DN; today gap FLAT, session UP; tomorrow's gap FLAT | 20 | 15.0% | 25.0% | 60.0% | 85.0% | 40.0% | not UP | 17/20 | 64.0% | too few |
| yesterday gap UP, session FLAT; today gap UP, session UP; tomorrow's gap UP | 34 | 17.6% | 41.2% | 41.2% | 82.4% | 58.8% | not UP | 28/34 | 66.5% | too few |
| yesterday gap UP, session UP; today gap UP, session UP; tomorrow's gap UP | 43 | 32.6% | 48.8% | 18.6% | 67.4% | 81.4% | not DN | 35/43 | 67.4% | too few |
| yesterday gap UP, session FLAT; today gap UP, session FLAT; tomorrow's gap UP | 35 | 20.0% | 37.1% | 42.9% | 80.0% | 57.1% | not UP | 28/35 | 64.1% | too few |
| today gap DN, session FLAT; tomorrow's gap FLAT | 44 | 20.5% | 27.3% | 52.3% | 79.5% | 47.7% | not UP | 35/44 | 65.5% | too few |
| yesterday gap FLAT, session DN; today gap UP, session UP; tomorrow's gap UP | 29 | 20.7% | 27.6% | 51.7% | 79.3% | 48.3% | not UP | 23/29 | 61.6% | too few |
| yesterday gap UP, session DN; today gap FLAT, session UP; tomorrow's gap UP | 24 | 20.8% | 41.7% | 37.5% | 79.2% | 62.5% | not UP | 19/24 | 59.5% | too few |
| yesterday gap UP, session FLAT; today gap FLAT, session FLAT; tomorrow's gap UP | 28 | 42.9% | 35.7% | 21.4% | 57.1% | 78.6% | not DN | 22/28 | 60.5% | too few |
| yesterday gap UP, session FLAT; today gap UP, session FLAT; tomorrow's gap FLAT | 32 | 21.9% | 43.8% | 34.4% | 78.1% | 65.6% | not UP | 25/32 | 61.2% | too few |
| yesterday gap UP, session UP; today gap UP, session FLAT; tomorrow's gap UP | 50 | 22.0% | 32.0% | 46.0% | 78.0% | 54.0% | not UP | 39/50 | 64.8% | ok |
| yesterday gap FLAT, session UP; today gap UP, session UP; tomorrow's gap UP | 22 | 31.8% | 45.5% | 22.7% | 68.2% | 77.3% | not DN | 17/22 | 56.6% | too few |
| today gap UP, session FLAT; tomorrow's gap FLAT | 136 | 23.5% | 41.9% | 34.6% | 76.5% | 65.4% | not UP | 104/136 | 68.7% | ok |
| today gap UP, session FLAT; tomorrow's gap UP | 220 | 25.9% | 35.5% | 38.6% | 74.1% | 61.4% | not UP | 163/220 | 67.9% | ok |
| yesterday gap UP, session UP; today gap FLAT, session UP; tomorrow's gap UP | 23 | 26.1% | 47.8% | 26.1% | 73.9% | 73.9% | not UP | 17/23 | 53.5% | too few |
| today gap FLAT, session UP; tomorrow's gap UP | 129 | 26.4% | 36.4% | 37.2% | 73.6% | 62.8% | not UP | 95/129 | 65.4% | ok |
| today gap FLAT, session UP; tomorrow's gap FLAT | 86 | 26.7% | 32.6% | 40.7% | 73.3% | 59.3% | not UP | 63/86 | 63.1% | ok |
| yesterday gap UP, session DN; today gap FLAT, session FLAT; tomorrow's gap UP | 22 | 36.4% | 36.4% | 27.3% | 63.6% | 72.7% | not DN | 16/22 | 51.8% | too few |
| today gap FLAT, session FLAT; tomorrow's gap FLAT | 87 | 36.8% | 35.6% | 27.6% | 63.2% | 72.4% | not DN | 63/87 | 62.2% | ok |
| yesterday gap UP, session DN; today gap UP, session FLAT; tomorrow's gap UP | 29 | 27.6% | 37.9% | 34.5% | 72.4% | 65.5% | not UP | 21/29 | 54.3% | too few |
| yesterday gap FLAT, session FLAT; today gap UP, session FLAT; tomorrow's gap UP | 25 | 32.0% | 40.0% | 28.0% | 68.0% | 72.0% | not DN | 18/25 | 52.4% | too few |
| today gap UP, session UP; tomorrow's gap UP | 264 | 28.0% | 39.0% | 33.0% | 72.0% | 67.0% | not UP | 190/264 | 66.3% | ok |
| today gap FLAT, session DN; tomorrow's gap FLAT | 96 | 28.1% | 30.2% | 41.7% | 71.9% | 58.3% | not UP | 69/96 | 62.2% | ok |
| yesterday gap UP, session DN; today gap UP, session DN; tomorrow's gap FLAT | 32 | 28.1% | 25.0% | 46.9% | 71.9% | 53.1% | not UP | 23/32 | 54.6% | too few |
| yesterday gap UP, session DN; today gap UP, session DN; tomorrow's gap UP | 28 | 53.6% | 17.9% | 28.6% | 46.4% | 71.4% | not DN | 20/28 | 52.9% | too few |
| yesterday gap FLAT, session DN; today gap UP, session FLAT; tomorrow's gap UP | 21 | 28.6% | 38.1% | 33.3% | 71.4% | 66.7% | not UP | 15/21 | 50.0% | too few |
| yesterday gap UP, session DN; today gap UP, session DN; tomorrow's gap DN | 21 | 47.6% | 23.8% | 28.6% | 52.4% | 71.4% | not DN | 15/21 | 50.0% | too few |
| today gap UP, session UP; tomorrow's gap FLAT | 108 | 33.3% | 38.0% | 28.7% | 66.7% | 71.3% | not DN | 77/108 | 62.1% | ok |
| yesterday gap UP, session DN; today gap UP, session UP; tomorrow's gap UP | 59 | 32.2% | 39.0% | 28.8% | 67.8% | 71.2% | not DN | 42/59 | 58.6% | ok |
| yesterday gap UP, session FLAT; today gap UP, session DN; tomorrow's gap UP | 41 | 36.6% | 34.1% | 29.3% | 63.4% | 70.7% | not DN | 29/41 | 55.5% | too few |
| yesterday gap UP, session UP; today gap UP, session FLAT; tomorrow's gap FLAT | 41 | 29.3% | 36.6% | 34.1% | 70.7% | 65.9% | not UP | 29/41 | 55.5% | too few |
| today gap FLAT, session UP; tomorrow's gap DN | 37 | 29.7% | 37.8% | 32.4% | 70.3% | 67.6% | not UP | 26/37 | 54.2% | too few |
| yesterday gap UP, session FLAT; today gap FLAT, session DN; tomorrow's gap UP | 20 | 30.0% | 30.0% | 40.0% | 70.0% | 60.0% | not UP | 14/20 | 48.1% | too few |
| yesterday gap DN, session DN; today gap UP, session UP; tomorrow's gap UP | 23 | 30.4% | 39.1% | 30.4% | 69.6% | 69.6% | not UP | 16/23 | 49.1% | too few |
| yesterday gap UP, session UP; today gap UP, session DN; tomorrow's gap DN | 23 | 30.4% | 34.8% | 34.8% | 69.6% | 65.2% | not UP | 16/23 | 49.1% | too few |
| tomorrow's gap FLAT | 821 | 30.7% | 31.8% | 37.5% | 69.3% | 62.5% | not UP | 569/821 | 66.1% | ok |
| today gap FLAT, session DN; tomorrow's gap DN | 74 | 31.1% | 32.4% | 36.5% | 68.9% | 63.5% | not UP | 51/74 | 57.7% | ok |
| today gap DN, session UP; tomorrow's gap FLAT | 61 | 31.1% | 18.0% | 50.8% | 68.9% | 49.2% | not UP | 42/61 | 56.4% | ok |
| today gap UP, session FLAT; tomorrow's gap DN | 64 | 40.6% | 28.1% | 31.2% | 59.4% | 68.8% | not DN | 44/64 | 56.6% | ok |
| today gap DN, session FLAT; tomorrow's gap DN | 32 | 31.2% | 21.9% | 46.9% | 68.8% | 53.1% | not UP | 22/32 | 51.4% | too few |
| today gap FLAT, session FLAT; tomorrow's gap UP | 121 | 31.4% | 37.2% | 31.4% | 68.6% | 68.6% | not UP | 83/121 | 59.9% | ok |
| tomorrow's gap UP | 1398 | 32.0% | 30.0% | 37.9% | 68.0% | 62.1% | not UP | 950/1398 | 65.5% | ok |
| today gap DN, session FLAT; tomorrow's gap UP | 78 | 32.1% | 20.5% | 47.4% | 67.9% | 52.6% | not UP | 53/78 | 57.0% | ok |
| yesterday gap UP, session UP; today gap UP, session DN; tomorrow's gap UP | 39 | 33.3% | 28.2% | 38.5% | 66.7% | 61.5% | not UP | 26/39 | 51.0% | too few |
| yesterday gap UP, session DN; today gap UP, session UP; tomorrow's gap FLAT | 24 | 45.8% | 20.8% | 33.3% | 54.2% | 66.7% | not DN | 16/24 | 46.7% | too few |
| yesterday gap DN, session DN; today gap UP, session DN; tomorrow's gap UP | 21 | 38.1% | 28.6% | 33.3% | 61.9% | 66.7% | not DN | 14/21 | 45.4% | too few |
| yesterday gap FLAT, session FLAT; today gap UP, session UP; tomorrow's gap UP | 21 | 33.3% | 28.6% | 38.1% | 66.7% | 61.9% | not UP | 14/21 | 45.4% | too few |
| yesterday gap UP, session UP; today gap FLAT, session DN; tomorrow's gap UP | 21 | 33.3% | 9.5% | 57.1% | 66.7% | 42.9% | not UP | 14/21 | 45.4% | too few |
| today gap DN, session UP; tomorrow's gap DN | 35 | 34.3% | 20.0% | 45.7% | 65.7% | 54.3% | not UP | 23/35 | 49.2% | too few |
| yesterday gap UP, session DN; today gap FLAT, session DN; tomorrow's gap UP | 29 | 34.5% | 24.1% | 41.4% | 65.5% | 58.6% | not UP | 19/29 | 47.3% | too few |
| today gap DN, session UP; tomorrow's gap UP | 107 | 34.6% | 16.8% | 48.6% | 65.4% | 51.4% | not UP | 70/107 | 56.0% | ok |
| today gap UP, session UP; tomorrow's gap DN | 75 | 34.7% | 22.7% | 42.7% | 65.3% | 57.3% | not UP | 49/75 | 54.1% | ok |
| today gap UP, session DN; tomorrow's gap UP | 233 | 41.2% | 24.0% | 34.8% | 58.8% | 65.2% | not DN | 152/233 | 58.9% | ok |
| today gap FLAT, session DN; tomorrow's gap UP | 138 | 34.8% | 23.9% | 41.3% | 65.2% | 58.7% | not UP | 90/138 | 57.0% | ok |
| yesterday gap FLAT, session UP; today gap UP, session FLAT; tomorrow's gap UP | 23 | 34.8% | 30.4% | 34.8% | 65.2% | 65.2% | not UP | 15/23 | 44.9% | too few |
| today gap UP, session DN; tomorrow's gap DN | 143 | 37.1% | 28.0% | 35.0% | 62.9% | 65.0% | not DN | 93/143 | 56.9% | ok |
| today gap DN, session DN; tomorrow's gap FLAT | 48 | 35.4% | 22.9% | 41.7% | 64.6% | 58.3% | not UP | 31/48 | 50.4% | too few |
| tomorrow's gap DN | 570 | 35.6% | 27.0% | 37.4% | 64.4% | 62.6% | not UP | 367/570 | 60.4% | ok |
| today gap FLAT, session FLAT; tomorrow's gap DN | 53 | 37.7% | 26.4% | 35.8% | 62.3% | 64.2% | not DN | 34/53 | 50.7% | ok |
| yesterday gap FLAT, session DN; today gap UP, session DN; tomorrow's gap UP | 25 | 36.0% | 20.0% | 44.0% | 64.0% | 56.0% | not UP | 16/25 | 44.5% | too few |
| today gap DN, session DN; tomorrow's gap UP | 108 | 36.1% | 22.2% | 41.7% | 63.9% | 58.3% | not UP | 69/108 | 54.5% | ok |
| today gap UP, session DN; tomorrow's gap FLAT | 154 | 36.4% | 26.6% | 37.0% | 63.6% | 63.0% | not UP | 98/154 | 55.8% | ok |
| yesterday gap DN, session UP; today gap UP, session DN; tomorrow's gap UP | 27 | 37.0% | 25.9% | 37.0% | 63.0% | 63.0% | not UP | 17/27 | 44.2% | too few |
| yesterday gap UP, session DN; today gap DN, session DN; tomorrow's gap UP | 27 | 37.0% | 22.2% | 40.7% | 63.0% | 59.3% | not UP | 17/27 | 44.2% | too few |
| yesterday gap UP, session DN; today gap DN, session UP; tomorrow's gap UP | 29 | 37.9% | 13.8% | 48.3% | 62.1% | 51.7% | not UP | 18/29 | 44.0% | too few |
| today gap DN, session DN; tomorrow's gap DN | 57 | 38.6% | 22.8% | 38.6% | 61.4% | 61.4% | not UP | 35/57 | 48.4% | ok |
| yesterday gap UP, session FLAT; today gap UP, session DN; tomorrow's gap FLAT | 25 | 44.0% | 16.0% | 40.0% | 56.0% | 60.0% | not DN | 15/25 | 40.7% | too few |
| yesterday gap FLAT, session DN; today gap UP, session DN; tomorrow's gap DN | 20 | 40.0% | 20.0% | 40.0% | 60.0% | 60.0% | not UP | 12/20 | 38.7% | too few |

Table A: 68 rows. Table B: 68 rows. Same data and same counting as step 9; only the layout differs.
