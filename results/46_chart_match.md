Does matching today's chart structure to history work, after cost? NO. It loses about Rs 6,646 per month on the test capital at the risk-managed size (1 lot), and the worst run on record cost Rs 636,242 (64% of capital).

# Step 46 - matching today's chart structure to history, after cost

Terms are explained in plain words in GLOSSARY.md (project root).


What was tested. At 10:15 each day the morning so far was described by the gap from yesterday's close, how far the first hour went above and
below the open, where the price stood at 10:15, the minute of the first-hour high and of the low, which came first, and yesterday's Markov
label. The script found the earlier days whose mornings looked most like today's and averaged what they did from 10:16 to 15:15.

What happened. When that average beat the round-trip cost, one futures lot went that way at 10:16 and closed at 15:15. The number of similar
days, 25, was picked on 2015-2019; on 2020-2026 it traded 1,037 days and made Rs -493 a trade after cost, t-stat -1.58 (the average is 1.6
times its luck-wobble, how far it would move if history re-ran with other luck; above 2 is hard to get by chance).

The control is the heart of it. The same rule with 25 RANDOM earlier days made Rs -776 a trade over 200 re-draws. The real matching did no
better than random history: +1.07 control-wobbles, ahead of 173 of 200 random runs. The most similar days are not reliably better than any
days at all, so the matching adds nothing we can count on.

## The spec, printed as it was pre-registered

```
| 46 | CHART-STRUCTURE MATCHING, the user's core Colab idea (registered 2026-09-30 before any data was read) | at 10:15 describe the day so far with ONLY information known by 10:15: gap % against yesterday's close; first-hour high and low as % above and below the open; price at 10:15 as % from the open; the MINUTE of the first-hour high and of the first-hour low; whether the high came before the low; and yesterday's Markov label GAP/SESSION. Standardise each feature on TRAIN only. For each day, find the k most similar EARLIER days by distance on those features; the forecast is the average 10:16-to-15:15 move of those neighbours; trade NIFTY futures in the forecast direction only when the forecast is larger than that day's exact round-trip cost; exit at 15:15. k = 10, 25, 50, 100; the k that is best on TRAIN is the only one graded on TEST. Variant: match within the same Markov label first, then by distance. Variant: decide at 11:15 on the first two hours instead. CONTROL: the same rule with k RANDOM earlier days instead of the k nearest; if nearest does not beat random, the matching adds nothing | `NIFTY 50_minute.csv` | TRAIN 2015-2019, TEST 2020-2026-05; neighbours are always strictly earlier than the day being forecast | The discount broker futures cost from costs.py, exact per trade on that day's contract value | TEST profit per trade after cost above zero with t above 2, AND nearest neighbours beat random neighbours by more than 2 luck-wobbles | not run | PROPOSED |
```


Data: 2,799 days in the minute file; 8 dropped for under 300 bars or a missing 09:15 or 15:15 bar, 13 more for having no usable yesterday.
2,778 days remain, 2015-01-13 to 2026-05-14. Grading starts at 2015-06-17, the first day with 100 earlier days to choose from: 1,114 TRAIN
days and 1,564 TEST days. Cost at the discount broker from costs.py: 0.0568% of contract value per round trip, charged on each day's own entry.

## Choosing how many similar past days to use, on TRAIN only

One row is one choice of how many similar past days to average, on the 2015 to 2019 days only. Every rupee figure is one lot of 75 after
that day's cost; the row with the largest total is the one graded.

|   how many similar past days |   days traded | days that made money   |   profit per trade, Rs |   t-stat |   total, Rs | chosen   |
|-----------------------------:|--------------:|:-----------------------|-----------------------:|---------:|------------:|:---------|
|                           10 |           873 | 394 of 873 (45%)       |                   -296 |   -1.890 |    -258,659 |          |
|                           25 |           745 | 367 of 745 (49%)       |                    +31 |    0.180 |     +22,936 | yes      |
|                           50 |           659 | 307 of 659 (47%)       |                   -124 |   -0.680 |     -81,897 |          |
|                          100 |           545 | 263 of 545 (48%)       |                    -19 |   -0.100 |     -10,138 |          |

What this table says: 25 similar past days made the most on TRAIN, Rs +22,936 in total, so 25 is the only choice carried to the test years.

## The graded rule against the random-days control

One row is one way of choosing the 25 past days, in one half of the data. 'Random' is the average of 200 runs that averaged 25 randomly
chosen earlier days instead of the most similar ones.

| past days used, half   |   days traded |   profit per trade, Rs |   t-stat |   total, Rs |
|:-----------------------|--------------:|-----------------------:|---------:|------------:|
| most similar, TRAIN    |           745 |                    +31 |    0.180 |     +22,936 |
| random, TRAIN          |           753 |                   -294 |          |    -221,391 |
| most similar, TEST     |         1,037 |                   -493 |   -1.580 |    -511,732 |
| random, TEST           |         1,090 |                   -776 |          |    -845,047 |

What this table says: on TEST the most similar days made Rs -493 a trade against Rs -776 for random days; 95 of 100 random runs landed
between Rs -1,319 and Rs -255 a trade, and the real result sits +1.07 control-wobbles from their average, above 173 of 200. Random rows are
averages over the runs, so they carry no t-stat.

## The two variants, each picking its own number of days on TRAIN

One row is one version of the rule, graded on TEST at the number of similar days it picked on TRAIN. 'Beat random by' is its TEST profit per
trade minus the random average, in control-wobbles.

| version                        |   similar past days chosen on TRAIN |   TEST days traded |   TEST profit per trade, Rs |   TEST t-stat |   random days, TEST profit per trade, Rs |   beat random by, control-wobbles | passes both tests   |
|:-------------------------------|------------------------------------:|-------------------:|----------------------------:|--------------:|-----------------------------------------:|----------------------------------:|:--------------------|
| 10:15, all days matched        |                                  25 |              1,037 |                        -493 |        -1.580 |                                     -776 |                             1.070 | no                  |
| 10:15, same Markov label first |                                  50 |                882 |                        -456 |        -1.380 |                                     -570 |                             0.490 | no                  |
| 11:15, first two hours         |                                  25 |              1,047 |                        -389 |        -1.560 |                                     -799 |                             1.640 | no                  |

What this table says: matching within yesterday's Markov label first made Rs -456 a trade (t -1.38, +0.49 against random), and deciding at
11:15 made Rs -389 (t -1.56, +1.64 against random).

## Did it help when the similar days agreed with each other?

One row is a group of TEST trades by agreement: the share of the 25 similar past days whose own 10:16-to-15:15 move went the same way as the
trade. It can be under half, because a few big moves can pull the average one way while most days went the other.

| neighbours that agreed   |   TEST trades | trades that made money   |   profit per trade, Rs |   t-stat |
|:-------------------------|--------------:|:-------------------------|-----------------------:|---------:|
| under 60%                |           460 | 211 of 460 (46%)         |                   -254 |   -0.580 |
| 60% to under 70%         |           462 | 217 of 462 (47%)         |                   -872 |   -1.720 |
| 70% and over             |           115 | 58 of 115 (50%)          |                    +69 |    0.080 |

What this table says: the median trade had 60% of its similar days agreeing. Strong-agreement trades (70% and over, 115 of them) made Rs
+633 a trade more than the rest, +0.70 luck-wobbles (p 0.48, the chance luck alone gives a gap this big).

## What this is worth on the test capital

Margin is assumed at 13% of the contract value, about Rs 184,053 per lot at test-period index levels. Earnings are the TEST average over 77
calendar months; the worst run is the worst on the whole graded record since 2015-06-17.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             184,053 |                 -6,646 |               -636,242 |                               64 |
| all-in       |      5 |             920,266 |                -33,229 |             -3,181,210 |                              318 |

What this table says: at 1 lot it loses about Rs 6,646 a month and the worst run on record would have cost Rs 636,242; all-in at 5 lots the
same run costs Rs 3,181,210, 318% of the capital. Even one lot breaks the 20% limit, so the risk-managed row is one lot and not a size this
capital can carry.

## Verdict

Row 46's pass criterion: TEST profit per trade after cost above zero with t above 2, AND the most similar days beat random days by more than
2 luck-wobbles. First test: Rs -493 at t -1.58, failed. Second test: +1.07 wobbles, failed. Result: FAIL.

What no table here prices: futures trade at a premium or discount to spot that moves during the day, the lot size was 25 to 75 over the
years but is held at 75, and a live order at 10:16 fills a tick or two away from the bar's close.

## The three things to take away

1. Matching the morning's shape to the 25 most similar past days made Rs -493 a trade on the test years at t -1.58, and random past days
made Rs -776. Similar days forecast the afternoon no better than any days picked at random, so the matching adds nothing.

2. Adding the Markov label as a filter did not rescue it (Rs -456 a trade, +0.49 against random), and waiting until 11:15 did not either (Rs
-389 a trade, +1.64 against random).

3. A day where the similar days agreed strongly (70% or more went the same way, 115 test trades) did not do reliably better: Rs +633 a trade
more than the rest, at +0.70 luck-wobbles. So agreement among the matches cannot tell a good-looking day from a bad one.
