Is it working after cost? NO. It loses about Rs 6,024 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 853,628 (85% of capital).

# Step 31 - does an intraday pattern that worked over the last 2-6 months keep working next month? (rolling-window persistence)

What was tested. 23 fixed intraday rules on NIFTY, all written down in steps 16, 18 and 19 before this file was run: bar-to-bar rules and
fixed-slot rules on 15-minute bars, the step-19 chart patterns, and the step-18 opening-range rules on 1-minute bars. Each month, hold the
rule that did best over the last 2, 3 or 6 months and see what it does in the month that follows, from 2015-01 to 2026-04. The cost is
0.0568% of the index per round trip at the discount broker, from costs.py; rupees are for one futures lot of 75.

What happened. At the 3-month window the picked rule made -0.0253% of the index a trade after cost, about Rs 6,024 a month against one lot,
and 44 of 132 (33%) months were above zero. A rule picked at random did -0.0488%. No way of picking that a trader could follow made money
after cost at any of the three window lengths; the rule held most often was S2.

Why this file still matters even though the answer is no. Its central finding does not depend on the cost at all: the rankings of the rules
do repeat from one window to the next, but only because a few rules are permanently better than the rest, and that is measured on the
returns themselves with nothing subtracted.

Shuffle each rule's windows over time and the same agreement appears (Table 7). So the repetition is not a pattern that works for a while
and then stops; it is a fixed pecking order, and the short window adds nothing to knowing it.

## The user's hypothesis (his words, 2026-09-12)

"A pattern only works for a while. Analyse only the last 2-6 months of intraday data, find the pattern that is working now, trade it, stop
when it stops, then look for the next one. Do not discard it because it failed over the last six months; that was a different window."

This script tests that claim as stated: a fixed family of intraday rules, each rule's trades computed once over the whole history, then,
month by month, the rule that did best over the trailing 2, 3 or 6 months is traded in the following month. If patterns persist for a while,
the trailing-window pick should beat a random pick next month, and the ranking of the rules in one window should be correlated with their
ranking in the next.

## Pre-registered test (roadmap row 31; written before the numbers were seen)

1. Rule family: 23 fixed rules from steps 16, 18 and 19, listed in the first table. No parameter is tuned here; the step-19 box threshold is
fixed on pre-2024 bars exactly as in step 19, the step-18 rules use N=15 and N=30 with the stop.

2. 15-minute rules: the bar return is open -> close for the first bar of a day and close -> close within the day for every later bar (step
16's definition); UP = return > 0, DN = return < 0, a zero-return bar is neither. A transition rule enters at the signal bar's close and
exits at the next bar's close, same day only. 'Long the 09:30 bar' means enter at the 09:15 bar's close, exit at the 09:30 bar's close.

2 (continued). The 15:15-bar slot rules and any transition trade on the day's last bar exit at that bar's close, which is 15:30, after the
project's 15:15 decision cutoff. The step-18 and step-19 rules are out by 15:15.

3. Cost: the project's one figure from costs.py, a NIFTY futures round trip at the discount broker, 0.0568% of the index, charged on every trade of
every rule. Every number in every table below is after it.

4. Aggregation: per rule and calendar month, trade count and summed return. Trailing window W in {2, 3, 6} months. A rule is eligible for
ranking at month M when it has at least 20 trades in the window (--min-trades).

5. Ways of picking the rule to trade: (a) best trailing after-cost mean per trade; (b) best trailing mean with no cost subtracted; (c) 'stop
when it stops': keep the held rule while its after-cost mean over the most recent month is above zero (with at least one trade), otherwise
re-pick as in (a); (d) hindsight-best of month M+1 itself among rules with at least 5 trades that month (an upper bound nobody can trade);
(e) random pick among the eligible rules each month, 500 tries, seed 7.

6. Scoring: every month with a pick and at least one trade of the picked rule in M+1 is one observation, its value the picked rule's after-
cost mean per trade in M+1. Reported: the mean over months; its t-stat, which is that mean divided by its luck-wobble, the amount the mean
alone would move if the same history were re-run with different luck; the months that made money as a count out of the total; and the
running total in percent of the index, a simple sum over all trades taken with nothing reinvested.

7. Persistence: the month axis is cut into adjacent non-overlapping W-month windows. Per pair of consecutive windows, the Spearman rank
correlation of the rules' mean per trade: how similarly the two windows order the rules, from -1 for exactly reversed through 0 for no
relation to +1 for identical (rules with at least 20 trades in both windows, at least 5 rules).

7 (continued). That correlation is averaged over pairs and reported with its luck-wobble, its t-stat and a p-value, which is how often the
same average turns up when the rule names are shuffled inside each pair (2,000 shuffles). Also: top-3 rules of one window that sit in the
top half of the next.

7 (continued, 2). Both use the 16 non-redundant rules; the 7 exact short mirrors are dropped because a mirror's rank is fixed by its twin's
(mirrors stay in the ways of picking, where a trader would choose between long and short).

8. Pass, per window length: the average rank agreement above zero at a p-value below 0.05, AND the after-cost mean of way (a) in the month
after the pick above the random-pick 95th percentile. The ranking question is settled on the raw returns with no cost subtracted, because
the user's claim is about patterns persisting; tradability is graded after cost.

9. Note, known before running: because every rule pays the same flat cost per trade, ranking by the trailing after-cost mean and by the
trailing mean with no cost subtracted is the same ranking, so variants (a) and (b) must coincide. Both rows are printed as pre-registered.

## Data

15-minute bars (step 16 loader): 2015-01-09 to 2026-05-18, 09:15-15:30, days with fewer than 20 bars dropped; 2,796 days, 69,898 bars.
Step-19 patterns on the same file: 2,796 days, box threshold 0.336% of the box midpoint (30th percentile of pre-2024 8-bar ranges, as in
step 19).

1-minute bars (step 18 loader): 2015-01-09 to 2026-05-14, 2,791 days kept of 2,799 (5 short days and 3 days lacking a 09:15 or 15:15 bar
dropped).

Month grid: 2015-01 to 2026-04, 136 calendar months. Both files stop in mid-May 2026, so May 2026 is a partial month and its 882 trades are
dropped; the last decision month is 2026-03 (traded in 2026-04). 229,739 trades in total across the 23 rules.

## Table 1 - the rule family over the whole history, after cost

One row is one rule over every trade it took between 2015-01 and 2026-04. 'Profit per trade' is after the round trip, once as a percent of
the index and once in rupees for one futures lot of 75 at an index level of 20,703; 't-stat' is the average divided by its luck-wobble, the
amount the average alone would move if the same history were re-run with different luck (above 2 in size is hard to get by chance).

| rule   | what it does                                    | bars   |   trades |   profit per trade, % of index |   profit per trade, Rs (one lot) |   t-stat |
|:-------|:------------------------------------------------|:-------|---------:|-------------------------------:|---------------------------------:|---------:|
| T1     | after UP bar: long next bar                     | 15-min |    33819 |                        -0.0572 |                             -887 |   -76.71 |
| T2     | after UP bar: short next bar [mirror of T1]     | 15-min |    33819 |                        -0.0564 |                             -876 |   -75.73 |
| T3     | after DN bar: long next bar                     | 15-min |    32891 |                        -0.0586 |                             -910 |   -70.27 |
| T4     | after DN bar: short next bar [mirror of T3]     | 15-min |    32891 |                        -0.0550 |                             -854 |   -65.91 |
| T5     | after UP,UP bars: long next bar                 | 15-min |    16075 |                        -0.0550 |                             -853 |   -51.20 |
| T6     | after UP,UP bars: short next bar [mirror of T5] | 15-min |    16075 |                        -0.0586 |                             -910 |   -54.62 |
| T7     | after DN,DN bars: long next bar                 | 15-min |    15042 |                        -0.0599 |                             -931 |   -47.42 |
| T8     | after DN,DN bars: short next bar [mirror of T7] | 15-min |    15042 |                        -0.0536 |                             -833 |   -42.44 |
| S1     | long the 09:15 bar (open -> close)              | 15-min |     2784 |                        -0.0998 |                           -1,549 |   -16.62 |
| S2     | short the 09:15 bar [mirror of S1]              | 15-min |     2784 |                        -0.0138 |                             -215 |    -2.30 |
| S3     | long the 09:30 bar (09:15 close -> 09:30 close) | 15-min |     2785 |                        -0.0659 |                           -1,024 |   -18.01 |
| S4     | short the 09:30 bar [mirror of S3]              | 15-min |     2785 |                        -0.0477 |                             -740 |   -13.02 |
| S5     | long the 15:15 bar (15:00 close -> 15:15 close) | 15-min |     2785 |                        -0.0553 |                             -859 |   -24.87 |
| S6     | short the 15:15 bar [mirror of S5]              | 15-min |     2785 |                        -0.0582 |                             -904 |   -26.18 |
| P1L    | P1 box breakout, long side (step 19)            | 15-min |     1141 |                        -0.0448 |                             -695 |    -9.34 |
| P1S    | P1 box breakout, short side (step 19)           | 15-min |      986 |                        -0.0316 |                             -491 |    -4.67 |
| P2     | P2 failed breakout / PO3 (step 19)              | 15-min |      995 |                        -0.0593 |                             -920 |    -9.27 |
| P3     | P3 fair value gap (step 19)                     | 15-min |     2869 |                        -0.0454 |                             -704 |    -8.09 |
| P4     | P4 inverse FVG (step 19)                        | 15-min |      326 |                        -0.0641 |                             -996 |    -3.44 |
| O15    | ORB N=15, stop, exit 15:15 (step 18)            | 1-min  |     2766 |                        -0.0213 |                             -330 |    -1.87 |
| O30    | ORB N=30, stop, exit 15:15 (step 18)            | 1-min  |     2734 |                        -0.0108 |                             -168 |    -0.95 |
| M15    | midpoint N=15, stop, exit 15:15 (step 18)       | 1-min  |     2778 |                        -0.0308 |                             -478 |    -2.91 |
| M30    | midpoint N=30, stop, exit 15:15 (step 18)       | 1-min  |     2782 |                        -0.0249 |                             -387 |    -2.28 |

What this table says: 0 of the 23 rules make money after cost over the whole history; the least bad is O30 at -0.0108% of the index a trade
and the worst is S1 at -0.0998%. Trades per month, all rules pooled: 1,689.

Worth noticing: rules with fewer than 20 trades in a typical 2-month window are rarely eligible to be ranked at W=2: P1L, P1S, P2, P4.

## Table 2, trailing window 2 months - what the picked rule did in the following month, after cost

One row is one way of picking the rule to trade. 'Months' counts the decision months whose pick actually traded in the following month, out
of 134 possible; way (a) skipped 0 month(s) where the pick had no trade next month. 'Profit per trade' is the average over those months of
the picked rule's after-cost result per trade in the month it was traded.

't-stat' is that average divided by its luck-wobble across months; 'total' adds the after-cost result of every trade taken, nothing
reinvested. The last two rows are the random-pick yardstick over 500 tries: its average, and the value only 5 tries in 100 beat.

| way of picking                                          |   months |   profit per trade, % of index | t-stat   | months that made money   |   total, % of index |
|:--------------------------------------------------------|---------:|-------------------------------:|:---------|:-------------------------|--------------------:|
| (a) picked by the trailing after-cost mean              |      134 |                        -0.0233 | -2.75    | 43 of 134 (32%)          |              -59.30 |
| (b) picked by the trailing mean with no cost subtracted |      134 |                        -0.0233 | -2.75    | 43 of 134 (32%)          |              -59.30 |
| (c) stop when it stops                                  |      134 |                        -0.0216 | -2.72    | 45 of 134 (34%)          |              -54.89 |
| (d) picked with hindsight (upper bound)                 |      134 |                        +0.0817 | +10.30   | 118 of 134 (88%)         |             +195.99 |
| (e) random pick, average of the tries                   |      134 |                        -0.0482 | -        | 17 of 134 on average     |             -615.28 |
| (e) random pick, 95th highest in 100 tries              |      134 |                        -0.0388 | -        | -                        |             -514.87 |

What this table says: at a trailing window of 2 months the best-looking rule made -0.0233% of the index a trade in the month after it was
picked, against -0.0482% for a rule picked at random and +0.0817% for the rule you would have picked with hindsight.

Worth noticing: at this window way (a) picked 12 different rules in 86 separate holdings, held 1.56 months each on average, most often S2 in
37 of 134 (28%) of months; way (c) picked 12 different rules in 69 holdings, 1.94 months each, most often S2 in 37 of 134 (28%).

## Table 2, trailing window 3 months - what the picked rule did in the following month, after cost

One row is one way of picking the rule to trade. 'Months' counts the decision months whose pick actually traded in the following month, out
of 133 possible; way (a) skipped 1 month(s) where the pick had no trade next month. 'Profit per trade' is the average over those months of
the picked rule's after-cost result per trade in the month it was traded.

't-stat' is that average divided by its luck-wobble across months; 'total' adds the after-cost result of every trade taken, nothing
reinvested. The last two rows are the random-pick yardstick over 500 tries: its average, and the value only 5 tries in 100 beat.

| way of picking                                          |   months |   profit per trade, % of index | t-stat   | months that made money   |   total, % of index |
|:--------------------------------------------------------|---------:|-------------------------------:|:---------|:-------------------------|--------------------:|
| (a) picked by the trailing after-cost mean              |      132 |                        -0.0253 | -2.98    | 44 of 132 (33%)          |              -62.02 |
| (b) picked by the trailing mean with no cost subtracted |      132 |                        -0.0253 | -2.98    | 44 of 132 (33%)          |              -62.02 |
| (c) stop when it stops                                  |      133 |                        -0.0214 | -2.49    | 46 of 133 (35%)          |              -53.99 |
| (d) picked with hindsight (upper bound)                 |      133 |                        +0.0804 | +10.19   | 117 of 133 (88%)         |             +190.93 |
| (e) random pick, average of the tries                   |      133 |                        -0.0488 | -        | 17 of 133 on average     |             -590.64 |
| (e) random pick, 95th highest in 100 tries              |      133 |                        -0.0397 | -        | -                        |             -490.00 |

What this table says: at a trailing window of 3 months the best-looking rule made -0.0253% of the index a trade in the month after it was
picked, against -0.0488% for a rule picked at random and +0.0804% for the rule you would have picked with hindsight.

Worth noticing: at this window way (a) picked 11 different rules in 73 separate holdings, held 1.82 months each on average, most often S2 in
34 of 133 (26%) of months; way (c) picked 11 different rules in 57 holdings, 2.33 months each, most often S2 in 33 of 133 (25%).

## Table 2, trailing window 6 months - what the picked rule did in the following month, after cost

One row is one way of picking the rule to trade. 'Months' counts the decision months whose pick actually traded in the following month, out
of 130 possible; way (a) skipped 1 month(s) where the pick had no trade next month. 'Profit per trade' is the average over those months of
the picked rule's after-cost result per trade in the month it was traded.

't-stat' is that average divided by its luck-wobble across months; 'total' adds the after-cost result of every trade taken, nothing
reinvested. The last two rows are the random-pick yardstick over 500 tries: its average, and the value only 5 tries in 100 beat.

| way of picking                                          |   months |   profit per trade, % of index | t-stat   | months that made money   |   total, % of index |
|:--------------------------------------------------------|---------:|-------------------------------:|:---------|:-------------------------|--------------------:|
| (a) picked by the trailing after-cost mean              |      129 |                        -0.0271 | -2.53    | 43 of 129 (33%)          |              -72.55 |
| (b) picked by the trailing mean with no cost subtracted |      129 |                        -0.0271 | -2.53    | 43 of 129 (33%)          |              -72.55 |
| (c) stop when it stops                                  |      129 |                        -0.0216 | -2.10    | 43 of 129 (33%)          |              -65.55 |
| (d) picked with hindsight (upper bound)                 |      130 |                        +0.0781 | +9.83    | 114 of 130 (88%)         |             +182.23 |
| (e) random pick, average of the tries                   |      129 |                        -0.0489 | -        | 17 of 129 on average     |             -551.98 |
| (e) random pick, 95th highest in 100 tries              |      129 |                        -0.0389 | -        | -                        |             -452.98 |

What this table says: at a trailing window of 6 months the best-looking rule made -0.0271% of the index a trade in the month after it was
picked, against -0.0489% for a rule picked at random and +0.0781% for the rule you would have picked with hindsight.

Worth noticing: at this window way (a) picked 10 different rules in 54 separate holdings, held 2.41 months each on average, most often S2 in
37 of 130 (28%) of months; way (c) picked 9 different rules in 41 holdings, 3.17 months each, most often S2 in 40 of 130 (31%).

## Table 3 - does the ranking of the rules in one window carry into the next?

One row is one trailing window length. 'Window pairs' counts adjacent non-overlapping stretches of that many months with at least 5 rules
active in both. 'Rank agreement' is the Spearman rank correlation: how similarly the rules are ordered in the two windows, from -1 (exactly
reversed) through 0 (no relation) to +1 (identical order), averaged over pairs.

'Luck-wobble of that average' is its standard error over the pairs and 't-stat' is the average divided by it. 'Chance of getting it by
shuffling' is how often the same average appears when the rule names are shuffled inside each pair, over 2,000 shuffles. This question is
settled on the raw returns with no cost subtracted, because one flat charge per trade cannot reorder anything.

| trailing window   |   window pairs |   rules in each pair |   rank agreement |   luck-wobble of that average |   t-stat |   chance of getting it by shuffling |
|:------------------|---------------:|---------------------:|-----------------:|------------------------------:|---------:|------------------------------------:|
| 2 months          |             67 |                 12.7 |           +0.197 |                         0.045 |    +4.38 |                              0.0005 |
| 3 months          |             44 |                 13.2 |           +0.227 |                         0.062 |    +3.68 |                              0.0005 |
| 6 months          |             21 |                 14.4 |           +0.314 |                         0.075 |    +4.18 |                              0.0005 |

What this table says: the ranking does carry over, by +0.197 at 2 months, +0.227 at 3 months, +0.314 at 6 months. Table 7 asks whether that
is patterns coming and going, or simply the same rules being permanently better than the rest.

## Table 4 - the 3-month window, way (a), year by year after cost

One row is one calendar year of the month that was actually traded. 'Months' counts traded months with at least one trade; 'profit per
trade' averages the monthly figures; 'profit per month' is that year's average month in rupees for one futures lot; 'total' adds the after-
cost result of every trade taken that year.

|   year |   months |   profit per trade, % of index |   profit per month, Rs (one lot) | months that made money   |   total, % of index |   different rules held |
|-------:|---------:|-------------------------------:|---------------------------------:|:-------------------------|--------------------:|-----------------------:|
|   2015 |        9 |                        +0.0332 |                           +3,874 | 6 of 9 (67%)             |               +5.94 |                      3 |
|   2016 |       12 |                        -0.0145 |                           -1,276 | 5 of 12 (42%)            |               -2.44 |                      3 |
|   2017 |       12 |                        -0.0341 |                           -3,826 | 4 of 12 (33%)            |               -6.51 |                      5 |
|   2018 |       11 |                        -0.0112 |                           -1,997 | 4 of 11 (36%)            |               -2.76 |                      5 |
|   2019 |       12 |                        -0.0281 |                           -4,971 | 3 of 12 (25%)            |               -7.20 |                      6 |
|   2020 |       12 |                        -0.0440 |                           -9,699 | 3 of 12 (25%)            |              -12.98 |                      5 |
|   2021 |       12 |                        -0.0573 |                          -10,603 | 4 of 12 (33%)            |              -10.94 |                      6 |
|   2022 |       12 |                        +0.0124 |                           +3,825 | 7 of 12 (58%)            |               +3.18 |                      4 |
|   2023 |       12 |                        -0.0305 |                           -8,933 | 1 of 12 (8%)             |               -7.61 |                      3 |
|   2024 |       12 |                        -0.0505 |                          -15,645 | 2 of 12 (17%)            |              -10.21 |                      6 |
|   2025 |       12 |                        -0.0364 |                          -12,931 | 4 of 12 (33%)            |               -8.23 |                      7 |
|   2026 |        4 |                        -0.0280 |                           -9,845 | 1 of 4 (25%)             |               -2.26 |                      2 |

What this table says: 2 of 12 years finished above zero after cost; the best was 2015 and the worst 2021.

## Table 5 - do the best three rules of one window stay in the better half of the next?

One row is one trailing window length. The first column counts the best three rules of a window that land in the better half of the
following window, pooled over every window pair; the second counts window pairs whose rank agreement was above zero. Pure chance would give
about half in each column.

| trailing window   | best three stayed in the better half   | window pairs that agreed at all   |
|:------------------|:---------------------------------------|:----------------------------------|
| 2 months          | 133 of 201 (66%)                       | 49 of 67 (73%)                    |
| 3 months          | 92 of 132 (70%)                        | 32 of 44 (73%)                    |
| 6 months          | 46 of 63 (73%)                         | 16 of 21 (76%)                    |

What this table says: the best three rules of a window stay in the better half of the next one far more often than half the time, at every
window length.

## Table 6 - how many rules were picked, and how long each was held

One row is one trailing window length and one way of picking. 'Different rules picked' counts the distinct rules held over the whole
history; 'separate holdings' counts the runs; 'months held on average' is months per run; the last two columns name the rule held most often
and how much of the time.

| trailing window, way of picking   |   different rules picked |   separate holdings |   months held on average | rule held most often   | share of months it was held   |
|:----------------------------------|-------------------------:|--------------------:|-------------------------:|:-----------------------|:------------------------------|
| 2 months, (a)                     |                       12 |                  86 |                     1.56 | S2                     | 37 of 134 (28%)               |
| 2 months, (c)                     |                       12 |                  69 |                     1.94 | S2                     | 37 of 134 (28%)               |
| 3 months, (a)                     |                       11 |                  73 |                     1.82 | S2                     | 34 of 133 (26%)               |
| 3 months, (c)                     |                       11 |                  57 |                     2.33 | S2                     | 33 of 133 (25%)               |
| 6 months, (a)                     |                       10 |                  54 |                     2.41 | S2                     | 37 of 130 (28%)               |
| 6 months, (c)                     |                        9 |                  41 |                     3.17 | S2                     | 40 of 130 (31%)               |

What this table says: the trailing-window pick is not one pattern held for a long stretch; it changes rule every few months and keeps
returning to the same handful of names.

## Diagnostics added after the first run (not part of the pre-registered grade)

The first run showed the rankings agreeing at every window length with the SAME rules at the top (short the 09:15 bar, the step-18 opening-
range rules) and the same at the bottom (long the 09:15 bar) in nearly every window. That is a permanent difference between rules, the
opposite of 'works for a while, then stops'.

Two checks separate the two readings. They were added after seeing Table 3 and are reported as diagnostics, not as the graded test.

Table 7 puts the Table 3 agreement against a shuffled-time yardstick: each rule's window results are shuffled over time, independently per
rule (2,000 shuffles, seed 7), so every rule keeps its own long-run standing and only the order in time is lost. A real value inside the
shuffled band means adjacent windows agree only because some rules are permanently better than others.

One row is one trailing window length. The columns are the real rank agreement from Table 3, the average and the 95th highest in 100 of the
shuffled-time yardstick, and how often shuffling matched or beat the real value.

| trailing window   |   real rank agreement |   shuffled-time average |   shuffled-time 95th highest in 100 |   how often shuffling beat it |
|:------------------|----------------------:|------------------------:|------------------------------------:|------------------------------:|
| 2 months          |                +0.197 |                  +0.140 |                              +0.198 |                        0.0530 |
| 3 months          |                +0.227 |                  +0.200 |                              +0.266 |                        0.2574 |
| 6 months          |                +0.314 |                  +0.332 |                              +0.407 |                        0.6657 |

What this table says: the real agreement sits inside the shuffled-time band at every window length, so the rankings line up because the same
rules are permanently better, not because a pattern is working just now.

Table 8 is way (f), 'best so far': at each decision month pick the rule with the best after-cost mean over ALL months up to that point (at
least 20 trades), the long-window opposite of the user's short window. Decisions start at the same month as the trailing-window pick so both
are scored on the same months. If (f) is no worse than (a), the short window adds nothing.

One row is one trailing window length and one way of picking, after cost. The columns are the months scored, the profit per trade, the
months that made money, the running total in percent of the index and how many different rules were held.

| trailing window, way of picking   |   months |   profit per trade, % of index |   profit per trade, Rs (one lot) | months that made money   |   total, % of index |   different rules held |
|:----------------------------------|---------:|-------------------------------:|---------------------------------:|:-------------------------|--------------------:|-----------------------:|
| 2 months, (a) trailing window     |      134 |                        -0.0233 |                             -362 | 43 of 134 (32%)          |              -59.30 |                     12 |
| 2 months, (f) best so far         |      134 |                        -0.0132 |                             -206 | 54 of 134 (40%)          |              -38.81 |                      3 |
| 3 months, (a) trailing window     |      132 |                        -0.0253 |                             -392 | 44 of 132 (33%)          |              -62.02 |                     11 |
| 3 months, (f) best so far         |      133 |                        -0.0146 |                             -226 | 53 of 133 (40%)          |              -42.06 |                      3 |
| 6 months, (a) trailing window     |      129 |                        -0.0271 |                             -420 | 43 of 129 (33%)          |              -72.55 |                     10 |
| 6 months, (f) best so far         |      130 |                        -0.0178 |                             -277 | 50 of 130 (38%)          |              -49.47 |                      3 |

What this table says: using all the history does at least as well as the short trailing window at every window length, so throwing away old
data on the grounds that it was 'a different window' is not supported here.

## What this is worth on the test capital

The trade priced here is way (a) at the 3-month window: every month, hold the rule that did best over the last 3 months, one NIFTY futures
lot of 75. Margin is assumed at 13% of the contract value, about Rs 201,850 a lot at an index level of 20,703. Earnings and the worst run
are both read over the whole record, 132 traded months, because nothing here is fitted on a training half.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             201,850 |                 -6,024 |               -853,628 |                               85 |
| all-in       |      4 |             807,401 |                -24,097 |             -3,414,513 |                              341 |

What this table says: at the risk-managed size of 1 lot it makes about Rs -6,024 per month and the worst run on record would have cost Rs
853,628; all-in at 4 lots the same run costs Rs 3,414,513, 341% of the capital. Even one lot breaks the 20% limit, so the risk-managed row
is shown at one lot and is not a size this capital can carry.

## Verdict

Trailing window 2 months. The rankings of two adjacent windows agree by +0.197 over 67 pairs (luck-wobble 0.045; shuffling the rule names
reproduces it almost never), and the best three of a window stay in the better half of the next 133 of 201 (66%) times, so the persistence
test is met.

Trailing window 2 months, the money. The rule picked this way made -0.0233% of the index a trade after cost over 134 months, 43 of 134 (32%)
of them above zero, against -0.0482% for a random pick and +0.0817% for the rule chosen with hindsight. It beats the random-pick bar: yes.
Grade: PASS.

Trailing window 3 months. The rankings of two adjacent windows agree by +0.227 over 44 pairs (luck-wobble 0.062; shuffling the rule names
reproduces it almost never), and the best three of a window stay in the better half of the next 92 of 132 (70%) times, so the persistence
test is met.

Trailing window 3 months, the money. The rule picked this way made -0.0253% of the index a trade after cost over 132 months, 44 of 132 (33%)
of them above zero, against -0.0488% for a random pick and +0.0804% for the rule chosen with hindsight. It beats the random-pick bar: yes.
Grade: PASS.

Trailing window 6 months. The rankings of two adjacent windows agree by +0.314 over 21 pairs (luck-wobble 0.075; shuffling the rule names
reproduces it almost never), and the best three of a window stay in the better half of the next 46 of 63 (73%) times, so the persistence
test is met.

Trailing window 6 months, the money. The rule picked this way made -0.0271% of the index a trade after cost over 129 months, 43 of 129 (33%)
of them above zero, against -0.0489% for a random pick and +0.0781% for the rule chosen with hindsight. It beats the random-pick bar: yes.
Grade: PASS.

Ways (a) and (b) give the same rows in every table, as item 9 of the test said they would: one flat charge per trade shifts every rule by
the same amount and cannot reorder them.

'Stop when it stops' against plain re-picking, profit per trade after cost: 2 months, (a) -0.0233% against (c) -0.0216%; 3 months, (a)
-0.0253% against (c) -0.0214%; 6 months, (a) -0.0271% against (c) -0.0216%.

No way of picking that a real trader could follow makes money after cost at any window length. Only the hindsight upper bound, which nobody
can trade, is above zero. Beating the random-pick bar, where it happens, means 'less bad', not 'profitable'.

Is the agreement between windows more than permanently better and worse rules? At 2 months the real +0.197 against a shuffled-time average
of +0.140 (95th highest in 100: +0.198, shuffling beats it 0.053 of the time); at 3 months the real +0.227 against a shuffled-time average
of +0.200 (95th highest in 100: +0.266, shuffling beats it 0.257 of the time); at 6 months the real +0.314 against a shuffled-time average
of +0.332 (95th highest in 100: +0.407, shuffling beats it 0.666 of the time).

Most of the agreement is the permanent kind: the same rules sit at the top and the bottom of nearly every window. Nothing beyond that is
detectable at any window length.

Grades: 2 months PASS, 3 months PASS, 6 months PASS. In one sentence: the written criterion passes at 2 months, 3 months, 6 months only
because some rules are permanently better than others and the trailing pick finds them, which makes it less bad than a random pick; no way
of picking a trader could follow makes money after cost, and using the whole history does at least as well as the short window, so 'find the
pattern that is working now' is not a strategy.

## The three things to take away

1. Nothing here pays. At the 3-month window the picked rule loses 0.0253% of the index a trade after cost, about Rs 6,024 a month on one
lot, and the worst run on record cost Rs 853,628, 85% of the test capital. The picked rule does find something: it makes about +0.0315% of the
index a trade with nothing subtracted, but the round trip costs 0.0568% and takes more than all of it.

2. The rankings do persist, and that is not about money at all. It is measured on the raw returns with nothing subtracted, and it says only
that the same handful of rules is permanently better than the rest. A shuffled-time yardstick reproduces it (Table 7), which is exactly what
a fixed pecking order looks like and exactly what 'a pattern works for a while, then stops' does not.

3. Using the whole history is at least as good as using the last few months, at every window length tested (Table 8). The argument for
throwing away old data because it was 'a different window' is not supported by this family of rules on this history.
