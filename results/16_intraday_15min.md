Is it working after cost? NO. It loses about Rs 11,678 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 344,229 (34% of capital).

# Step 16 - would 15-minute bars fix the sample-size wall?

What was tested. NIFTY 15-minute bars, 2015-01-09 to 2026-05-18, 25 bars a day, 2,796 days. Each bar is banded up, flat or down (flat = a
move under 0.037%, the size that makes 30% of training bars flat), and the question is whether the bar just closed, the last two bars, the
first bar or first hour of the day, or the time of day tells you which way the next bar or the rest of the day goes, by enough to pay for
the trade. The best signal of each kind was chosen on the days before 2024-01-01 (TRAIN) and then read on the 585 days from it (TEST). The
cost is 0.0568% of the index per round trip at the discount broker, from costs.py; rupees are for one futures lot of 75 at the test period's average
index level.

What happened. The wall does move: 2,211 training days become 55,273 bars, and there is a real count pattern (after an up bar the next bar
leans down, after a down bar it leans up, by a few percentage points that a shuffled market cannot produce). But a 15-minute bar moves only
0.089% on average, so the pattern is worth thousandths of a percent per trade and the round trip is hundredths. The best signal chosen on
TRAIN, 'time of day: the 09:15 bar', made -0.0315% of the index per trade after cost on TEST, Rs -569 a trade for one lot, on 585 trades:
about 21 trades and Rs -11,678 a month. Every other candidate lost too.

Why. Direction memory from one 15-minute bar to the next exists but is tiny; what persists at this scale is the size of the moves (a big bar
is followed by big bars), which says nothing about direction. A break-even needs the up chance to beat the down chance by about 64
percentage points on TEST and the real tilt is a few. If anything at 15 minutes is worth pursuing it is the size pattern as a volatility
filter for the daily work, not a direction rule.

## The signals chosen on TRAIN, read on TEST, after cost

One row is one signal picked as the best of its kind on the training days, traded in its own direction on the test days, one lot. 'Profit
per trade' is after the 0.0568% round trip; 't-stat' is the average divided by its luck-wobble (above 2 in size is hard to get by chance);
'worst losing run' is the largest fall from a high point to a later low point of the running rupee total.

| signal                                 | direction   |   trades | trades that made money   |   profit per trade, % of index |   profit per trade, Rs (one lot) |   t-stat |   worst losing run, Rs (one lot) |
|:---------------------------------------|:------------|---------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------------:|
| time of day: the 09:15 bar             | short       |      585 | 265 of 585 (45%)         |                         -0.032 |                             -569 |   -2.540 |                         -344,229 |
| first hour->rest of day: after UP open | long        |      279 | 134 of 279 (48%)         |                         -0.035 |                             -627 |   -1.120 |                         -250,691 |
| bar->bar: after DN                     | long        |     4627 | 1360 of 4627 (29%)       |                         -0.054 |                             -976 |  -25.450 |                       -4,516,608 |
| two bars->bar: after DN>DN             | long        |     1444 | 442 of 1444 (31%)        |                         -0.056 |                           -1,017 |  -12.570 |                       -1,485,500 |
| first bar->rest of day: after UP open  | long        |      269 | 130 of 269 (48%)         |                         -0.063 |                           -1,138 |   -1.790 |                         -370,628 |

What this table says: no signal makes money after cost on the test days; the least bad is 'time of day: the 09:15 bar' at -0.0315% per
trade.

The same signals on the training days they were picked on, for comparison; one row is one signal.

| signal                                 | direction   |   trades | trades that made money   |   profit per trade, % of index |   profit per trade, Rs (one lot) |   t-stat |   worst losing run, Rs (one lot) |
|:---------------------------------------|:------------|---------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------------:|
| time of day: the 09:15 bar             | short       |     2210 | 1036 of 2210 (47%)       |                         -0.009 |                              -86 |   -1.360 |                         -259,144 |
| first hour->rest of day: after UP open | long        |      978 | 484 of 978 (49%)         |                         -0.041 |                             -380 |   -1.890 |                         -413,135 |
| bar->bar: after DN                     | long        |    18384 | 5691 of 18384 (31%)      |                         -0.060 |                             -559 |  -47.890 |                      -10,283,043 |
| two bars->bar: after DN>DN             | long        |     6204 | 2065 of 6204 (33%)       |                         -0.063 |                             -585 |  -26.450 |                       -3,632,874 |
| first bar->rest of day: after UP open  | long        |      977 | 465 of 977 (48%)         |                         -0.066 |                             -613 |   -2.910 |                         -686,245 |

What this table says: even on the days they were chosen on, none of the signals covers the cost.

## The count pattern behind it: this bar -> the next bar, TEST

One row is the band of the bar just closed; the three middle columns are how often the next bar of the same day was up, flat or down, as a
count out of the row's bars; 'extra chance' is that share minus the overall share, in percentage points; 'margin of error' is how far the
largest of the two could be off by chance at this many bars.

| bar just closed   |   bars | next bar up        | next bar flat      | next bar down      |   extra chance of up, points |   extra chance of down, points | largest of the two   |   margin of error, points |
|:------------------|-------:|:-------------------|:-------------------|:-------------------|-----------------------------:|-------------------------------:|:---------------------|--------------------------:|
| DN                |   4627 | 1729 of 4627 (37%) | 1396 of 4627 (30%) | 1502 of 4627 (32%) |                         +3.9 |                           +0.2 | UP +3.9 pts          |                       1.4 |
| UP                |   4731 | 1580 of 4731 (33%) | 1523 of 4731 (32%) | 1628 of 4731 (34%) |                         -0.1 |                           +2.2 | DN +2.2 pts          |                       1.4 |
| FLAT              |   4682 | 1394 of 4682 (30%) | 1893 of 4682 (40%) | 1395 of 4682 (30%) |                         -3.7 |                           -2.4 | DN -2.4 pts          |                       1.3 |

What this table says: after an up bar the next bar leans down and after a down bar it leans up, by a few points against base rates of up
4703 of 14040 (33%), flat 4812 of 14040 (34%), down 4525 of 14040 (32%); the same lean shows on TRAIN, where the largest such edge was 2.7
points against 0.7 points from 100 shuffled histories with no bar-to-bar memory, so the pattern is real and still too small to trade.

## What this is worth on the test capital

One futures lot is about Rs 1,808,937 of index at test-period levels and needs about Rs 235,162 of margin at 13%. Earnings and the worst run
are for 'time of day: the 09:15 bar' on the test days.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             235,162 |                -11,678 |               -344,229 |                               34 |
| all-in       |      4 |             940,647 |                -46,713 |             -1,376,917 |                              138 |

What this table says: at the risk-managed size of 1 lot it makes about Rs -11,678 per month and the worst run on record would have cost Rs
344,229; all-in at 4 lots the same run costs Rs 1,376,917, 138% of the capital. Even one lot breaks the 20% limit, so the risk-managed row
is shown at one lot and is not a size this capital can carry.
