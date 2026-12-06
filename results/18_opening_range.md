Is it working after cost? NO. It loses about Rs 12,329 per month on the test capital at the risk-managed size, and the worst run on record cost Rs 757,437 (76% of capital).

# Step 18 - is the first hour of NIFTY predictable from its opening range?

What was tested. The opening-range rules from the user's video, made mechanical before the data was touched: take the high and low of the
first 5, 15 or 30 one-minute bars; go long if the first close after the window is above the midpoint and short if below (the midpoint rule),
or trade the bounce off the midpoint (the retest rule), or trade the break of the range (plain ORB); exit at 10:15 or at 15:15, with and
without a stop at the far side of the range; and, as a control, just be long from the end of the window to the same exit. 36 rule variants
in all on NIFTY 1-minute bars, 2015-01-09 to 2026-05-14, 2,208 training days before 2024-01-01 and 583 test days from it. The cost is
0.0568% of the index per round trip at the discount broker, from costs.py; rupees are for one futures lot of 75 at the index level of each trade.

What happened. The variant that did best on the training days, 'ORB (break H/L) / stop / exit 15:15' with a 30-minute range, made -0.0065%
of the index per trade after cost there and -0.0325% on the test days, Rs -620 a trade for one lot on 564 trades, about Rs -12,329 a month.
Of the 36 rule variants, 0 made money after cost on the test days. Being long unconditionally from the end of the window loses too: the
index's drift is earned overnight, not between 09:20 and 15:15.

Why. The direction signals in the first minutes are worth a few thousandths of a percent of the index, and a round trip of a few hundredths
of a percent is an order of magnitude bigger. The first hour's direction says nothing tradeable about the rest of the day either: the up-
hour-then-up-rest count pattern is there on the training days (chi-square p 2.8e-05, the chance the rows differ by luck) and gone on the
test days (p 0.33). The published ORB edge (Zarattini and Aziz 2023, QQQ) comes from a 10-to-1 profit target on trend days with a 24% win
rate, which a fixed-time exit cannot capture; nothing here was tuned after the fact, and the shuffled-history null the spec describes does
not change a verdict in which every variant loses anyway.

## Every variant on the TEST days, 2024-01-01 to 2026-05-14, after cost

One row is one rule with one stop setting and one exit time, at one opening-range length N, one lot. 'Profit per trade' is after the round
trip; 't-stat' is the average divided by its luck-wobble (above 2 in size is hard to get by chance); 'worst losing run' is the largest fall
from a high point to a later low point of the running rupee total. Sorted by profit per trade, best first.

| rule                                                     |   trades | trades that made money   |   profit per trade, % of index |   profit per trade, Rs (one lot) |   t-stat |   profit per month, Rs (one lot) |   worst losing run, Rs (one lot) |
|:---------------------------------------------------------|---------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------------:|---------------------------------:|
| N=30: retest (bounce off M) / no stop / exit 15:15       |      429 | 199 of 429 (46%)         |                         -0.017 |                             -307 |   -0.610 |                           -4,642 |                         -190,417 |
| N=30: retest (bounce off M) / stop / exit 15:15          |      429 | 146 of 429 (34%)         |                         -0.025 |                             -469 |   -1.150 |                           -7,092 |                         -241,897 |
| N=30: ORB (break H/L) / no stop / exit 15:15             |      564 | 268 of 564 (48%)         |                         -0.028 |                             -547 |   -1.210 |                          -10,872 |                         -530,017 |
| N=15: ORB (break H/L) / no stop / exit 15:15             |      578 | 273 of 578 (47%)         |                         -0.032 |                             -649 |   -1.320 |                          -13,224 |                         -607,261 |
| N=30: ORB (break H/L) / stop / exit 15:15                |      564 | 245 of 564 (43%)         |                         -0.033 |                             -620 |   -1.570 |                          -12,329 |                         -471,566 |
| N=15: ORB (break H/L) / stop / exit 15:15                |      578 | 233 of 578 (40%)         |                         -0.035 |                             -671 |   -1.670 |                          -13,663 |                         -511,136 |
| N=30: midpoint (cross M) / no stop / exit 15:15          |      583 | 280 of 583 (48%)         |                         -0.035 |                             -647 |   -1.400 |                          -13,283 |                         -451,958 |
| N=30: midpoint (cross M) / stop / exit 15:15             |      583 | 221 of 583 (38%)         |                         -0.043 |                             -798 |   -2.120 |                          -16,398 |                         -498,188 |
| N=15: retest (bounce off M) / stop / exit 15:15          |      451 | 131 of 451 (29%)         |                         -0.045 |                             -846 |   -2.220 |                          -13,436 |                         -423,308 |
| N=30: retest (bounce off M) / no stop / exit 10:15       |      246 | 84 of 246 (34%)          |                         -0.047 |                             -832 |   -4.300 |                           -7,214 |                         -204,751 |
| N=15: midpoint (cross M) / stop / exit 15:15             |      583 | 200 of 583 (34%)         |                         -0.050 |                             -929 |   -2.600 |                          -19,082 |                         -605,346 |
| N=30: retest (bounce off M) / stop / exit 10:15          |      246 | 79 of 246 (32%)          |                         -0.051 |                             -900 |   -4.870 |                           -7,800 |                         -221,398 |
| N=15: retest (bounce off M) / no stop / exit 15:15       |      451 | 205 of 451 (45%)         |                         -0.054 |                             -970 |   -1.890 |                          -15,405 |                         -495,698 |
| N=15: retest (bounce off M) / no stop / exit 10:15       |      325 | 122 of 325 (38%)         |                         -0.056 |                             -996 |   -4.630 |                          -11,406 |                         -337,152 |
| N=15: retest (bounce off M) / stop / exit 10:15          |      325 | 114 of 325 (35%)         |                         -0.057 |                           -1,017 |   -5.150 |                          -11,639 |                         -340,449 |
| N=15: midpoint (cross M) / no stop / exit 15:15          |      583 | 274 of 583 (47%)         |                         -0.059 |                           -1,059 |   -2.280 |                          -21,754 |                         -678,809 |
| N=30: midpoint (cross M) / no stop / exit 10:15          |      583 | 217 of 583 (37%)         |                         -0.062 |                           -1,127 |   -7.270 |                          -23,147 |                         -657,815 |
| N=30: hold (long from window end) / no stop / exit 15:15 |      583 | 257 of 583 (44%)         |                         -0.063 |                           -1,175 |   -2.490 |                          -24,141 |                         -767,329 |
| N=30: hold (long from window end) / no stop / exit 10:15 |      583 | 225 of 583 (39%)         |                         -0.064 |                           -1,149 |   -7.260 |                          -23,605 |                         -677,357 |
| N=30: midpoint (cross M) / stop / exit 10:15             |      583 | 213 of 583 (37%)         |                         -0.065 |                           -1,169 |   -7.740 |                          -24,019 |                         -682,561 |
| N=30: ORB (break H/L) / no stop / exit 10:15             |      394 | 125 of 394 (32%)         |                         -0.065 |                           -1,186 |   -7.580 |                          -16,467 |                         -470,156 |
| N=30: ORB (break H/L) / stop / exit 10:15                |      394 | 123 of 394 (31%)         |                         -0.066 |                           -1,202 |   -7.800 |                          -16,685 |                         -476,328 |
| N=15: hold (long from window end) / no stop / exit 15:15 |      583 | 265 of 583 (45%)         |                         -0.067 |                           -1,248 |   -2.580 |                          -25,641 |                         -779,400 |
| N=5: retest (bounce off M) / no stop / exit 10:15        |      376 | 137 of 376 (36%)         |                         -0.067 |                           -1,209 |   -5.360 |                          -16,021 |                         -468,515 |
| N=15: hold (long from window end) / no stop / exit 10:15 |      583 | 236 of 583 (40%)         |                         -0.068 |                           -1,222 |   -6.070 |                          -25,106 |                         -712,618 |
| N=5: ORB (break H/L) / stop / exit 15:15                 |      579 | 196 of 579 (34%)         |                         -0.069 |                           -1,264 |   -3.440 |                          -25,793 |                         -807,859 |
| N=5: midpoint (cross M) / no stop / exit 10:15           |      583 | 227 of 583 (39%)         |                         -0.071 |                           -1,272 |   -5.900 |                          -26,124 |                         -762,593 |
| N=15: midpoint (cross M) / stop / exit 10:15             |      583 | 219 of 583 (38%)         |                         -0.071 |                           -1,283 |   -6.840 |                          -26,349 |                         -748,615 |
| N=5: hold (long from window end) / no stop / exit 15:15  |      583 | 262 of 583 (45%)         |                         -0.072 |                           -1,343 |   -2.610 |                          -27,584 |                         -831,404 |
| N=15: midpoint (cross M) / no stop / exit 10:15          |      583 | 229 of 583 (39%)         |                         -0.072 |                           -1,297 |   -6.500 |                          -26,632 |                         -759,457 |
| N=5: hold (long from window end) / no stop / exit 10:15  |      583 | 232 of 583 (40%)         |                         -0.072 |                           -1,317 |   -5.960 |                          -27,049 |                         -768,232 |
| N=15: ORB (break H/L) / stop / exit 10:15                |      510 | 192 of 510 (38%)         |                         -0.073 |                           -1,319 |   -6.850 |                          -23,706 |                         -678,208 |
| N=15: ORB (break H/L) / no stop / exit 10:15             |      510 | 194 of 510 (38%)         |                         -0.073 |                           -1,326 |   -6.700 |                          -23,817 |                         -681,365 |
| N=5: midpoint (cross M) / stop / exit 15:15              |      583 | 159 of 583 (27%)         |                         -0.077 |                           -1,372 |   -4.110 |                          -28,175 |                         -822,491 |
| N=5: retest (bounce off M) / stop / exit 10:15           |      376 | 110 of 376 (29%)         |                         -0.077 |                           -1,386 |   -7.380 |                          -18,359 |                         -526,466 |
| N=5: midpoint (cross M) / stop / exit 10:15              |      583 | 192 of 583 (33%)         |                         -0.080 |                           -1,436 |   -7.470 |                          -29,496 |                         -842,396 |
| N=5: ORB (break H/L) / stop / exit 10:15                 |      556 | 204 of 556 (37%)         |                         -0.082 |                           -1,476 |   -7.470 |                          -28,921 |                         -823,091 |
| N=5: ORB (break H/L) / no stop / exit 10:15              |      556 | 212 of 556 (38%)         |                         -0.085 |                           -1,535 |   -7.200 |                          -30,060 |                         -853,682 |
| N=5: retest (bounce off M) / stop / exit 15:15           |      468 | 104 of 468 (22%)         |                         -0.087 |                           -1,550 |   -5.520 |                          -25,564 |                         -752,591 |
| N=5: ORB (break H/L) / no stop / exit 15:15              |      579 | 255 of 579 (44%)         |                         -0.098 |                           -1,766 |   -3.620 |                          -36,025 |                       -1,121,345 |
| N=5: midpoint (cross M) / no stop / exit 15:15           |      583 | 250 of 583 (43%)         |                         -0.102 |                           -1,815 |   -3.730 |                          -37,283 |                       -1,127,697 |
| N=5: retest (bounce off M) / no stop / exit 15:15        |      468 | 197 of 468 (42%)         |                         -0.107 |                           -1,906 |   -3.960 |                          -31,427 |                         -959,719 |

What this table says: the best of the 42 rows on the TEST days is 'N=30: retest (bounce off M) / no stop / exit 15:15' at -0.0173% per
trade, and no row is above zero after cost.

## Every variant on the TRAIN days, 2015-01-09 to 2023-12-29, after cost

One row is one rule with one stop setting and one exit time, at one opening-range length N, one lot. 'Profit per trade' is after the round
trip; 't-stat' is the average divided by its luck-wobble (above 2 in size is hard to get by chance); 'worst losing run' is the largest fall
from a high point to a later low point of the running rupee total. Sorted by profit per trade, best first.

| rule                                                     |   trades | trades that made money   |   profit per trade, % of index |   profit per trade, Rs (one lot) |   t-stat |   profit per month, Rs (one lot) |   worst losing run, Rs (one lot) |
|:---------------------------------------------------------|---------:|:-------------------------|-------------------------------:|---------------------------------:|---------:|---------------------------------:|---------------------------------:|
| N=30: ORB (break H/L) / stop / exit 15:15                |     2179 | 984 of 2179 (45%)        |                         -0.006 |                             -117 |   -0.490 |                           -2,361 |                         -442,992 |
| N=15: ORB (break H/L) / stop / exit 15:15                |     2197 | 914 of 2197 (42%)        |                         -0.019 |                             -237 |   -1.440 |                           -4,831 |                         -698,080 |
| N=30: midpoint (cross M) / stop / exit 15:15             |     2208 | 839 of 2208 (38%)        |                         -0.021 |                             -234 |   -1.690 |                           -4,798 |                         -675,983 |
| N=30: ORB (break H/L) / no stop / exit 15:15             |     2179 | 1069 of 2179 (49%)       |                         -0.023 |                             -257 |   -1.370 |                           -5,195 |                         -745,980 |
| N=30: retest (bounce off M) / stop / exit 15:15          |     1646 | 520 of 1646 (32%)        |                         -0.026 |                             -280 |   -2.060 |                           -4,289 |                         -497,839 |
| N=15: midpoint (cross M) / stop / exit 15:15             |     2204 | 755 of 2204 (34%)        |                         -0.027 |                             -328 |   -2.160 |                           -6,708 |                         -886,698 |
| N=5: ORB (break H/L) / stop / exit 15:15                 |     2207 | 757 of 2207 (34%)        |                         -0.036 |                             -396 |   -2.960 |                           -8,118 |                         -987,531 |
| N=5: midpoint (cross M) / stop / exit 15:15              |     2206 | 646 of 2206 (29%)        |                         -0.037 |                             -414 |   -3.130 |                           -8,481 |                       -1,041,309 |
| N=5: retest (bounce off M) / stop / exit 15:15           |     1767 | 428 of 1767 (24%)        |                         -0.037 |                             -373 |   -3.680 |                           -6,124 |                         -755,258 |
| N=15: retest (bounce off M) / stop / exit 15:15          |     1684 | 465 of 1684 (28%)        |                         -0.045 |                             -459 |   -4.220 |                           -7,175 |                         -786,180 |
| N=5: retest (bounce off M) / no stop / exit 10:15        |     1386 | 559 of 1386 (40%)        |                         -0.046 |                             -447 |   -5.850 |                           -5,756 |                         -628,984 |
| N=15: ORB (break H/L) / no stop / exit 15:15             |     2197 | 1061 of 2197 (48%)       |                         -0.046 |                             -467 |   -2.590 |                           -9,532 |                       -1,156,214 |
| N=15: midpoint (cross M) / no stop / exit 15:15          |     2204 | 1040 of 2204 (47%)       |                         -0.046 |                             -521 |   -2.590 |                          -10,661 |                       -1,225,668 |
| N=5: retest (bounce off M) / stop / exit 10:15           |     1386 | 490 of 1386 (35%)        |                         -0.048 |                             -445 |   -7.400 |                           -5,735 |                         -625,533 |
| N=30: midpoint (cross M) / no stop / exit 15:15          |     2208 | 1046 of 2208 (47%)       |                         -0.056 |                             -508 |   -3.170 |                          -10,421 |                       -1,210,566 |
| N=30: retest (bounce off M) / no stop / exit 15:15       |     1646 | 744 of 1646 (45%)        |                         -0.058 |                             -525 |   -3.320 |                           -8,023 |                         -883,236 |
| N=5: midpoint (cross M) / no stop / exit 10:15           |     2206 | 930 of 2206 (42%)        |                         -0.058 |                             -550 |   -7.710 |                          -11,284 |                       -1,215,746 |
| N=5: ORB (break H/L) / no stop / exit 15:15              |     2207 | 1020 of 2207 (46%)       |                         -0.059 |                             -586 |   -3.320 |                          -12,012 |                       -1,386,278 |
| N=30: midpoint (cross M) / stop / exit 10:15             |     2208 | 780 of 2208 (35%)        |                         -0.059 |                             -530 |  -13.410 |                          -10,874 |                       -1,174,666 |
| N=30: retest (bounce off M) / stop / exit 10:15          |      885 | 256 of 885 (29%)         |                         -0.059 |                             -523 |  -10.920 |                           -4,303 |                         -472,090 |
| N=5: midpoint (cross M) / no stop / exit 15:15           |     2206 | 1027 of 2206 (47%)       |                         -0.059 |                             -602 |   -3.220 |                          -12,333 |                       -1,414,806 |
| N=30: hold (long from window end) / no stop / exit 10:15 |     2208 | 819 of 2208 (37%)        |                         -0.059 |                             -551 |  -12.850 |                          -11,308 |                       -1,221,352 |
| N=30: midpoint (cross M) / no stop / exit 10:15          |     2208 | 781 of 2208 (35%)        |                         -0.061 |                             -553 |  -13.480 |                          -11,341 |                       -1,222,991 |
| N=30: retest (bounce off M) / no stop / exit 10:15       |      885 | 258 of 885 (29%)         |                         -0.061 |                             -549 |  -10.660 |                           -4,516 |                         -494,999 |
| N=5: midpoint (cross M) / stop / exit 10:15              |     2206 | 832 of 2206 (38%)        |                         -0.062 |                             -578 |   -9.500 |                          -11,838 |                       -1,278,487 |
| N=5: retest (bounce off M) / no stop / exit 15:15        |     1767 | 788 of 1767 (45%)        |                         -0.063 |                             -614 |   -3.560 |                          -10,089 |                       -1,129,875 |
| N=30: ORB (break H/L) / stop / exit 10:15                |     1368 | 418 of 1368 (31%)        |                         -0.064 |                             -589 |  -13.090 |                           -7,490 |                         -806,137 |
| N=30: ORB (break H/L) / no stop / exit 10:15             |     1368 | 418 of 1368 (31%)        |                         -0.064 |                             -592 |  -13.080 |                           -7,519 |                         -809,235 |
| N=15: retest (bounce off M) / no stop / exit 15:15       |     1684 | 751 of 1684 (45%)        |                         -0.065 |                             -642 |   -3.720 |                          -10,040 |                       -1,099,721 |
| N=15: midpoint (cross M) / stop / exit 10:15             |     2204 | 824 of 2204 (37%)        |                         -0.067 |                             -629 |  -11.070 |                          -12,889 |                       -1,389,962 |
| N=15: ORB (break H/L) / stop / exit 10:15                |     1866 | 653 of 1866 (35%)        |                         -0.067 |                             -614 |  -11.380 |                          -10,650 |                       -1,146,159 |
| N=5: ORB (break H/L) / no stop / exit 10:15              |     2129 | 822 of 2129 (39%)        |                         -0.067 |                             -645 |   -9.940 |                          -12,769 |                       -1,374,256 |
| N=15: midpoint (cross M) / no stop / exit 10:15          |     2204 | 852 of 2204 (39%)        |                         -0.068 |                             -642 |  -10.740 |                          -13,139 |                       -1,416,857 |
| N=15: ORB (break H/L) / no stop / exit 10:15             |     1866 | 656 of 1866 (35%)        |                         -0.068 |                             -624 |  -11.230 |                          -10,820 |                       -1,164,470 |
| N=5: ORB (break H/L) / stop / exit 10:15                 |     2129 | 792 of 2129 (37%)        |                         -0.070 |                             -650 |  -10.640 |                          -12,863 |                       -1,384,389 |
| N=15: retest (bounce off M) / stop / exit 10:15          |     1173 | 371 of 1173 (32%)        |                         -0.070 |                             -636 |  -11.900 |                           -6,932 |                         -748,678 |
| N=5: hold (long from window end) / no stop / exit 10:15  |     2208 | 889 of 2208 (40%)        |                         -0.070 |                             -634 |   -8.980 |                          -13,007 |                       -1,409,484 |
| N=15: hold (long from window end) / no stop / exit 10:15 |     2208 | 847 of 2208 (38%)        |                         -0.070 |                             -647 |  -11.030 |                          -13,275 |                       -1,438,000 |
| N=15: retest (bounce off M) / no stop / exit 10:15       |     1173 | 388 of 1173 (33%)        |                         -0.074 |                             -674 |  -11.350 |                           -7,345 |                         -793,123 |
| N=30: hold (long from window end) / no stop / exit 15:15 |     2208 | 991 of 2208 (45%)        |                         -0.083 |                             -764 |   -4.730 |                          -15,677 |                       -1,743,290 |
| N=5: hold (long from window end) / no stop / exit 15:15  |     2208 | 996 of 2208 (45%)        |                         -0.094 |                             -847 |   -5.180 |                          -17,376 |                       -1,952,862 |
| N=15: hold (long from window end) / no stop / exit 15:15 |     2208 | 990 of 2208 (45%)        |                         -0.094 |                             -860 |   -5.260 |                          -17,644 |                       -1,966,013 |

What this table says: the best of the 42 rows on the TRAIN days is 'N=30: ORB (break H/L) / stop / exit 15:15' at -0.0065% per trade, and no
row is above zero after cost.

## What this is worth on the test capital

One futures lot is about Rs 1,809,244 of index at test-period levels and needs about Rs 235,202 of margin at 13%. Earnings are for the
training-best variant on the test days; the worst run is its worst on the whole record.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots whose worst run on record stays at or under 20% of capital;
'all-in' is the most the margin allows.

| size         |   lots |   margin needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|--------------------:|-----------------------:|-----------------------:|---------------------------------:|
| risk-managed |      1 |             235,202 |                -12,329 |               -757,437 |                               76 |
| all-in       |      4 |             940,807 |                -49,317 |             -3,029,749 |                              303 |

What this table says: at the risk-managed size of 1 lot it makes about Rs -12,329 per month and the worst run on record would have cost Rs
757,437; all-in at 4 lots the same run costs Rs 3,029,749, 303% of the capital. Even one lot breaks the 20% limit, so the risk-managed row
is shown at one lot and is not a size this capital can carry.
