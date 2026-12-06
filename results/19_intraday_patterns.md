Is it working after cost? NO. It loses about Rs 15,829 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 1,012,695 (101% of capital).

# Step 19 - consolidation breakout, failed breakout (PO3), fair value gap and inverse FVG on 15-minute and 5-minute NIFTY 50 bars

What was tested. Four chart patterns short-term traders use, each written down as a fixed mechanical rule before the data was run: a
breakout from a tight box of the last 8 bars, held 4 bars with a stop at the box midpoint (P1); a breakout that closes back inside the box
within two bars, traded the other way (P2, the 'power of three'); a three-bar imbalance of at least 0.05% that price comes back to and holds
(P3, the fair value gap); and the same zone once price has broken through it, traded the other way (P4). Every trade is out by 15:15, one at
a time. NIFTY 15-minute bars, with P1 and P3 also on 5-minute bars, training days before 2024-01-01 and test days from it. The cost is
0.0568% of the index per round trip at the discount broker, from costs.py; rupees are for one futures lot of 75 at the index level of each trade.

What happened. The pattern that did best on the training days, P1 consolidation breakout on 15-minute bars, made -0.0341% of the index per
trade after cost there and -0.0580% on the test days, Rs -1,065 a trade for one lot on 424 trades, about Rs -15,829 a month. Of the 6
pattern-and-timeframe combinations, 0 made money after cost on the test days. The patterns fire often enough to test (the counts are below);
they do not pay.

Why. Each pattern moves the index a little in the expected direction, a few thousandths of a percent per trade, and the round trip is
hundredths. The direction bands after a signal sit within a few percentage points of what every bar does. No peer-reviewed study tests these
labels; the one practitioner backtest found traced the fair-value-gap 'edge' to look-ahead inside the bar, which is why every entry here is
at a bar close. The shuffled-history null the spec describes does not change a verdict in which every pattern loses anyway.

## 15-min bars, TEST days (585 days): every pattern after cost

One row is one pattern, long and short signals together; the control is simply long for 4 bars, again and again. 'Profit per trade' is after
the round trip; 't-stat' is the average divided by its luck-wobble (above 2 in size is hard to get by chance); 'worst losing run' is the
largest fall from a high point to a later low point of the running rupee total. Sorted by profit per trade, best first.

| pattern                   |   trades | trades that made money   |   profit per trade, % of index |   profit per trade, Rs (one lot) |   t-stat |   profit per month, Rs (one lot) |   worst losing run, Rs (one lot) |
|:--------------------------|---------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------------:|---------------------------------:|
| P4 inverse FVG            |       63 | 30 of 63 (48%)           |                         -0.002 |                              -18 |   -0.050 |                              -41 |                          -42,640 |
| P2 failed breakout (PO3)  |      205 | 65 of 205 (32%)          |                         -0.050 |                             -919 |   -4.230 |                           -6,608 |                         -202,960 |
| P3 fair value gap         |      583 | 242 of 583 (42%)         |                         -0.050 |                             -904 |   -4.640 |                          -18,486 |                         -532,721 |
| P1 consolidation breakout |      424 | 123 of 424 (29%)         |                         -0.058 |                           -1,065 |   -7.230 |                          -15,829 |                         -451,365 |
| P5 control (long R bars)  |     3510 | 1296 of 3510 (37%)       |                         -0.063 |                           -1,141 |  -13.730 |                         -140,509 |                       -4,022,502 |

What this table says: the best pattern here is 'P4 inverse FVG' at -0.0017% per trade after cost; box range below 0.336% counts as a
consolidation (the training 30th percentile).

## 15-min bars, TRAIN days (2,211 days): every pattern after cost

One row is one pattern, long and short signals together; the control is simply long for 4 bars, again and again. 'Profit per trade' is after
the round trip; 't-stat' is the average divided by its luck-wobble (above 2 in size is hard to get by chance); 'worst losing run' is the
largest fall from a high point to a later low point of the running rupee total. Sorted by profit per trade, best first.

| pattern                   |   trades | trades that made money   |   profit per trade, % of index |   profit per trade, Rs (one lot) |   t-stat |   profit per month, Rs (one lot) |   worst losing run, Rs (one lot) |
|:--------------------------|---------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------------:|---------------------------------:|
| P1 consolidation breakout |     1706 | 629 of 1706 (37%)        |                         -0.034 |                             -326 |   -7.340 |                           -5,173 |                         -561,330 |
| P3 fair value gap         |     2296 | 949 of 2296 (41%)        |                         -0.044 |                             -422 |   -6.860 |                           -8,997 |                         -977,457 |
| P2 failed breakout (PO3)  |      793 | 271 of 793 (34%)         |                         -0.061 |                             -618 |   -8.180 |                           -4,555 |                         -492,026 |
| P5 control (long R bars)  |    13264 | 5145 of 13264 (39%)      |                         -0.070 |                             -643 |  -23.580 |                          -79,214 |                       -8,535,275 |
| P4 inverse FVG            |      267 | 104 of 267 (39%)         |                         -0.077 |                             -665 |   -3.550 |                           -1,650 |                         -177,563 |

What this table says: the best pattern here is 'P1 consolidation breakout' at -0.0341% per trade after cost; box range below 0.336% counts
as a consolidation (the training 30th percentile).

## 5-min bars, TEST days (585 days): every pattern after cost

One row is one pattern, long and short signals together; the control is simply long for 12 bars, again and again. 'Profit per trade' is
after the round trip; 't-stat' is the average divided by its luck-wobble (above 2 in size is hard to get by chance); 'worst losing run' is
the largest fall from a high point to a later low point of the running rupee total. Sorted by profit per trade, best first.

| pattern                   |   trades | trades that made money   |   profit per trade, % of index |   profit per trade, Rs (one lot) |   t-stat |   profit per month, Rs (one lot) |   worst losing run, Rs (one lot) |
|:--------------------------|---------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------------:|---------------------------------:|
| P3 fair value gap         |     1105 | 458 of 1105 (41%)        |                         -0.049 |                             -885 |   -5.460 |                          -34,292 |                         -987,622 |
| P1 consolidation breakout |      604 | 155 of 604 (26%)         |                         -0.062 |                           -1,142 |   -9.910 |                          -24,193 |                         -691,993 |
| P5 control (long R bars)  |     3510 | 1296 of 3510 (37%)       |                         -0.063 |                           -1,143 |  -13.730 |                         -140,745 |                       -4,029,239 |

What this table says: the best pattern here is 'P3 fair value gap' at -0.0491% per trade after cost; box range below 0.333% counts as a
consolidation (the training 30th percentile).

## 5-min bars, TRAIN days (2,211 days): every pattern after cost

One row is one pattern, long and short signals together; the control is simply long for 12 bars, again and again. 'Profit per trade' is
after the round trip; 't-stat' is the average divided by its luck-wobble (above 2 in size is hard to get by chance); 'worst losing run' is
the largest fall from a high point to a later low point of the running rupee total. Sorted by profit per trade, best first.

| pattern                   |   trades | trades that made money   |   profit per trade, % of index |   profit per trade, Rs (one lot) |   t-stat |   profit per month, Rs (one lot) |   worst losing run, Rs (one lot) |
|:--------------------------|---------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------------:|---------------------------------:|
| P1 consolidation breakout |     2285 | 789 of 2285 (35%)        |                         -0.040 |                             -376 |  -10.310 |                           -7,982 |                         -860,988 |
| P3 fair value gap         |     4821 | 1950 of 4821 (40%)       |                         -0.047 |                             -437 |   -9.250 |                          -19,580 |                       -2,107,258 |
| P5 control (long R bars)  |    13260 | 5144 of 13260 (39%)      |                         -0.070 |                             -644 |  -23.560 |                          -79,360 |                       -8,550,951 |

What this table says: the best pattern here is 'P1 consolidation breakout' at -0.0395% per trade after cost; box range below 0.333% counts
as a consolidation (the training 30th percentile).

## How often the patterns appear, 15-minute bars, TEST days

One row is one kind of event on the test days: how many times it happened and how many per trading day.

| event                                              |   how many times |   per trading day |
|:---------------------------------------------------|-----------------:|------------------:|
| consolidation windows                              |             3770 |             6.440 |
| breakouts (long)                                   |              366 |             0.630 |
| breakouts (short)                                  |              308 |             0.530 |
| failed breakouts (close back in box within 2 bars) |              229 |             0.390 |
| FVG bullish                                        |              651 |             1.110 |
| FVG bearish                                        |              620 |             1.060 |
| FVG never revisited same day                       |              431 |             0.740 |
| FVG re-entered and held (P3 signal)                |              735 |             1.260 |
| FVG closed through (inverted)                      |              105 |             0.180 |
| inverted FVG retested (P4 signal)                  |               79 |             0.140 |

What this table says: the patterns are common enough that the trade counts above are not the problem; the size of the move is.

## What this is worth on the test capital

One futures lot is about Rs 1,808,937 of index at test-period levels and needs about Rs 235,162 of margin at 13%. Earnings are for P1
consolidation breakout on the test days; the worst run is its worst on the whole record.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             235,162 |                -15,829 |             -1,012,695 |                              101 |
| all-in       |      4 |             940,647 |                -63,316 |             -4,050,779 |                              405 |

What this table says: at the risk-managed size of 1 lot it makes about Rs -15,829 per month and the worst run on record would have cost Rs
1,012,695; all-in at 4 lots the same run costs Rs 4,050,779, 405% of the capital. Even one lot breaks the 20% limit, so the risk-managed row
is shown at one lot and is not a size this capital can carry.
