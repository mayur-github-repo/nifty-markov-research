Is there a time of day and size where a 1:1 trade wins more often than it needs to, after option costs? YES. Buy the put at 15:00 after the
last 15 minutes fell, target and stop 0.12% (about 30 points): about Rs 9,623 a month on the test capital at 10 lots, worst run Rs 194,416 (19% of
capital).

But the money is the model's. It wins 63.3% of the test trades that reach a level; the break-even formula needs 51.7%, and counting the 39%
that reach neither by 15:15 and pay charges anyway, 53.2%. That leaves Rs +101 a trade at a t-stat of 3.95 (the average divided by its luck-
wobble, the amount chance alone moves it; above 2 is rarely luck), on a model of the option's price. On a year of real option prices it made
Rs +136 a trade where the model said Rs +196. PASS on the registered rule, NOT CONFIRMED as a tradeable edge.

# Step 51 - a 1:1 target and stop at any time of day, graded as a bought option

What was tested. On 2,791 days from 2015 to 2026-05-14, enter NIFTY at any of 24 times from 09:20 to 15:00 with a target the same size as
the stop (a 1:1 trade), 0.02% to 0.20% of the price (about 5 to 50 points today), long and short, out at 15:15 if neither is hit. The hit
rate is how often the target comes first. It is graded as buying the at-the-money option (the strike nearest the index), which moves about
half a point per index point (its delta).

What happened. Across all 168 time-and-size cells the hit rate stays near 50%. The largest distance is 4.1 luck-wobbles (how far chance
alone moves a hit rate): the short at 10:30 and 0.20% won 54.0%. 3 cells clear the 3.5 that chance alone reaches in a table this size, all
shorts at 0.20% entered at 09:20, 09:30, 10:30. The short beats the long by 0.99 percentage points pooled: NIFTY drifts down during the
session.

What it means. A bought option must beat its break-even hit rate, the win rate at which charges, spread and the time value lost while held
are just paid: 60% at 5 points, where the spread alone (about Rs 14 on an ordinary day, as row 62 measured it) is 8% of the target, and 51%
at 50. Of the 20 cells chosen on 2015-2019, 3 cleared the 2020-26 luck bar (15:00 short), and 3 also made money after option costs.

## The rule, frozen in this file's header before the run

```
ROADMAP ROW 51, AS REGISTERED 2026-10-01 BEFORE ITS DATA WAS READ (printed in the report as written)
| 51 | 1:1 TARGET AND STOP AT ANY TIME OF DAY (the user's request, 2026-10-01: 'it won't always be 50%') | on
1-minute NIFTY, enter long or short at the close of the 09:20 bar or any 15-minute bar from 09:30 to 15:00 (24
slots); target equals stop at 0.02, 0.04, 0.06, 0.08, 0.12, 0.16 and 0.20% of price, which is about 5, 10, 15, 20,
30, 40 and 50 points at 25,000; a bar touching both counts as the stop; time stop at the 15:15 close. The
measurement is the chance the target is hit first, against 50% and against the small drift NIFTY has intraday. The
full unconditional table is reported. A conditional search (last 15 minutes up or down, last hour up or down,
position in the day's range so far, gap direction, above or below the open, expiry day or not, yesterday's session
direction) selects its best cells on TRAIN only and grades them once on TEST. NULL: flip the sign of each trade's
path AFTER entry at random, keeping the history that conditions it, 200 times, to set the bar for the best cell |
`NIFTY 50_minute.csv`; the 242-day one-minute option workbook to check the best cells on real option prices | TRAIN
2015-2019, TEST 2020 to 2026-05; a points-only table on 2023 onward | graded as an OPTION trade: charges from
costs.py plus a half-spread, and the net cost of holding an option measured on real prices; the futures figure
shown alongside once | a TRAIN-selected cell holds its direction on TEST beyond the max-statistic bar AND makes
money after option costs on TEST | not run | PROPOSED |

THE RULE (expands row 51; this block is printed in the report as written)
    data       data/NIFTY 50_minute.csv, 1-minute NIFTY spot, 09:15-15:30 (mclib's filter), days with at least 300
               bars (mclib.MIN_BARS) and both the 09:15 and the 15:15 bar present. Slot 0 = the 09:15 bar, slot
               360 = the 15:15 bar.
    entry      at the CLOSE of the bar labelled 09:20 (slot 5) or of any bar from 09:30 to 15:00 every 15 minutes
               (slots 15, 30, ..., 345): 24 entry times. A (day, time) is a trade only if that bar is present.
    sizes      target = stop = 0.02, 0.04, 0.06, 0.08, 0.12, 0.16, 0.20% of the entry price (about 5 to 50 points
               at NIFTY 25,000). Long: target above, stop below. Short: the mirror.
    exits      the bars after the entry bar through slot 360 are scanned. Target touched first = a win; stop
               touched first = a loss; a bar whose high and low touch both levels = the STOP; neither by the 15:15
               close = a timeout, closed at that close. Fills for the money: the target at exactly its level, the
               stop at its level or at the bar's open if that is already past it (file 47's rule).
    hit rate   targets / (targets + stops): the chance the target is hit first among trades that resolve before
               15:15. Luck-wobble = sqrt(p(1-p)/n). Distance from 50% = (p - 0.5) / sqrt(0.25/n), in luck-wobbles.
               The 300-trade minimum is applied to these resolved trades, the n a hit rate rests on.
    drift      long minus short hit rate in each cell. The same-minute rule books a stop for BOTH sides, which
               pushes both below 50%; the difference cancels that and isolates NIFTY's intraday drift.
    split      TRAIN 2015-01-09 to 2019-12-31, TEST 2020-01-01 to 2026-05-15. The full grid uses every year.
    conditions read at the entry bar's close from the day so far and the day before; 18 values in all:
               every day; last 15 minutes up / down (close against the close 15 bars earlier; from 09:30); last 60
               minutes up / down (from 10:15); place in the day's range so far, (close - low) / (high - low) over
               09:15 to the entry bar: lower, middle or upper third; overnight gap (today's 09:15 open against
               yesterday's last close) up above +0.15%, flat, down below -0.15%; price above / below the day's
               09:15 open; expiry day or not (monthly NIFTY expiries before 2019-02-14, weekly from then, file 36's
               calendar loaded read-only); yesterday's session (its close against its open) up above +0.25%,
               flat, down below -0.25%. A zero move counts as down (mclib's convention). A value that cannot be
               read (no bar, a zero range, no valid yesterday) leaves that trade out of that condition only.
    search     a cell = entry time x size x condition value. Long and short in a cell are mirror images and count
               as ONE test, scored by the better side: max(distance of the long, distance of the short). This
               departs from a plain |distance from 50%| for one reason: the same-minute rule pushes both sides
               below 50%, so a long far below 50% does not make the short a winner. On TRAIN every cell with at
               least 300 resolved trades is ranked by that score; the top 20 and their better side are frozen and
               graded ONCE on TEST.
    NULL       for each (day, entry time) one random sign, shared by every size and condition. A flip mirrors
               the path after entry around the entry price, which turns the long's outcome into the short's
               exactly; the history before entry, and so every condition, is untouched. 200 repetitions, numpy
               default_rng(51). On each: the largest better-side score anywhere in the grid, over cells with at
               least 300 resolved trades. The 95th percentile of the 200 is the bar. It is computed on TEST, where
               the verdict is read; the same bar on TRAIN is shown for the selection, and on all years for the
               full unconditional table.
    points     the same grid on 2023-01-01 to 2026-05-15 with literal 5, 10, 15, 20, 30, 40, 50 points.
    OPTION     a bought at-the-money option (the strike nearest the index): the call for long, the put for short,
               one lot of 75, delta 0.5 (an at-the-money option moves about half a point per index point). Rupee
               target W = 0.5 x the index move x 75. Charges C = costs.option_round_trip(premium x 75, premium
               out x 75, legs=1) at the discount broker + an ASSUMED half-spread of Rs 0.50 per unit per side (Rs 75 a round
               trip) + the net cost of time. Break-even hit rate = 0.5 + C / (2W).
    premium    typical at-the-money premium = the median, over the workbook's days and the 24 entry times, of
               (call close + put close) / 2 at the strike nearest the index, as a share of the index; ordinary
               and expiry days separately. A trade's premium = that share x its entry price.
    time cost  the net cost of holding one at-the-money option, measured on file 43's own trade in the workbook:
               the straddle sold at the 10:16 close and bought back at the 15:15 close fell Rs 107.8 a lot in
               price on ordinary days, Rs 53.9 per option over 299 minutes, and Rs 759 per option on expiry days
               (recomputed at run time). Row 43's headline Rs +59 is that SELLER'S figure after his own charges;
               a buyer pays his own charges on top, so the Rs 30 per option quoted when this file was commissioned
               is shown as a sensitivity only. Charged per minute held, prorated linearly, scaled by entry price /
               the workbook's median index. APPROXIMATE: time decay is not linear in the day; file 52 measures it.
    money      per trade, at its own entry level: + W on a target; minus 0.5 x the stop move x 75 on a stop;
               0.5 x the move to the 15:15 close x 75 on a timeout; less C, each day charged its own ordinary or
               expiry-day time cost. The grids show break-even at NIFTY 25,000, which is what he needs today.
    futures    one column: the break-even hit rate for one NIFTY futures lot (delta 1, no time cost),
               0.5 + costs.futures_round_trip(price x 75) / (2 x move x 75). Shown for the instrument he does not trade.
    real price for the five of the 20 with the highest TEST score, on the workbook's days (2025-07-03 to
               2026-06-30): the index path from sheet Spot_1min; buy the call (long) or put (short) at the close
               of the entry bar, at the workbook strike nearest the index then; sell it at the close of the bar in
               which the index touched its target or stop, or at 15:15. The workbook holds only the 09:15
               at-the-money strike on most days, so a later entry trades an option that has drifted in or out of
               the money. Charges and spread as above; no time cost, which is inside the real prices.
    PASS       a TRAIN-selected cell's TEST score, on its TRAIN side, is above the TEST null bar AND its TEST
               average rupees per trade after option costs, at its own entry levels, is above zero.
    sizing     only if it passes: The test capital; a bought option needs its premium, not margin; all-in = capital /
               (premium x 75); risk-managed = the most lots whose worst run on TEST stays at or under 20%.

KNOWN LIMITS, stated up front
    One-minute bars cannot say which level was touched first inside a minute; the rule counts that as a stop,
    which is cautious and matters most at the small sizes. The option is modelled with a fixed delta of 0.5 and a
    prorated time cost; the only real-price check is one year. Index spot, not futures, drives every exit.
```

## The data

Source: data/NIFTY 50_minute.csv, one-minute NIFTY index bars. 2,791 days pass the cleaning (at least 300 bars, the 09:15 and 15:15 bars
present): 1,219 in TRAIN (2015-2019) and 1,572 in TEST (2020 to 2026-05-14). That gives 66,975 day-and-time entries, each traded at 7 sizes
both ways.

Expiry days: 426 in all, 95 in TRAIN (mostly monthly, since NIFTY weekly options began in February 2019) and 331 in TEST. On the 210 days
both this calendar and the option workbook cover, they agree on 209 of 210 (100%).

Option inputs, measured on the workbook: file 43's straddle, sold at 10:16 and bought back at 15:15, fell Rs 107.8 a lot on 187 ordinary
days, so one option loses Rs 53.9 of value in 299 minutes; on 53 expiry days Rs 759. A typical at-the-money premium is 0.48% of the index
(Rs 120 at 25,000), 0.20% on expiry day.

That cost of time is approximate: it is one five-hour average spread evenly over the minutes, and time value does not fall evenly through
the day, least of all on expiry day. File 52 measures it properly. The Rs 30 figure quoted when this file was commissioned is row 43's
seller profit after his charges, not the option's price fall.

## What each size has to beat, as a bought option

One row is one size of target and stop, worked at NIFTY 25,000. The rupee target is half the index move times the lot of 75, because an at-
the-money option moves about half as much as the index. Charges are the discount broker's exact round trip on a typical premium plus the bid-ask
spread row 62 measured, at the average that size's ordinary-day trades paid at their own entry and exit minutes.

| size, % of price   |   points at 25,000 |   rupee target per lot, Rs |   charges and spread per trade, Rs |   average minutes to target or stop |   time cost at that hold, ordinary day, Rs |   hit rate needed, ordinary day, % |   hit rate needed, expiry day, % |   FUTURES, not his instrument: hit rate needed, % |   trades where one minute touched both levels, % |
|:-------------------|-------------------:|---------------------------:|-----------------------------------:|------------------------------------:|-------------------------------------------:|-----------------------------------:|---------------------------------:|--------------------------------------------------:|-------------------------------------------------:|
| 0.02%              |                  5 |                        188 |                                 36 |                                   2 |                                          0 |                               59.6 |                             56.1 |                                          over 100 |                                              6.2 |
| 0.04%              |                 10 |                        375 |                                 36 |                                   4 |                                          1 |                               54.9 |                             53.8 |                                          over 100 |                                              1.0 |
| 0.06%              |                 15 |                        562 |                                 36 |                                   8 |                                          1 |                               53.3 |                             53.4 |                                              97.3 |                                              0.3 |
| 0.08%              |                 20 |                        750 |                                 36 |                                  13 |                                          2 |                               52.5 |                             53.4 |                                              85.5 |                                              0.1 |
| 0.12%              |                 30 |                      1,125 |                                 36 |                                  26 |                                          5 |                               51.8 |                             53.8 |                                              73.7 |                                              0.0 |
| 0.16%              |                 40 |                      1,500 |                                 36 |                                  41 |                                          7 |                               51.4 |                             54.0 |                                              67.7 |                                              0.0 |
| 0.20%              |                 50 |                      1,875 |                                 36 |                                  55 |                                         10 |                               51.2 |                             54.2 |                                              64.2 |                                              0.0 |

What this table says: at 5 points the option needs 59.6%, because the spread alone is 8% of a Rs 188 target; at 50 points 51.2%. A futures
lot pays about Rs 1,065 a round trip, so it needs 64.2% even at 50 points, and at 5 or 10 points it loses even if every trade wins.

## Every entry time and size, long: how often the target is hit first, 2015-2026

One row is one entry time and one column one size; a cell is the long's hit rate in percent over 2015-2026, target first out of trades that
hit either level. A * marks a cell further above 50% than the luck bar of 3.5 wobbles. The last rows are what a bought option needs.

| entry time                           |   0.02% (~5 pts) |   0.04% (~10 pts) |   0.06% (~15 pts) |   0.08% (~20 pts) |   0.12% (~30 pts) |   0.16% (~40 pts) |   0.20% (~50 pts) |
|:-------------------------------------|-----------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| 09:20                                |             39.1 |              48.4 |              49.3 |              49.9 |              48.4 |              47.4 |              46.4 |
| 09:30                                |             41.4 |              47.7 |              47.6 |              47.9 |              48.2 |              47.5 |              46.6 |
| 09:45                                |             44.9 |              49.5 |              48.3 |              49.1 |              47.3 |              47.5 |              47.2 |
| 10:00                                |             46.0 |              49.0 |              49.4 |              48.9 |              47.8 |              47.3 |              46.9 |
| 10:15                                |             48.3 |              50.5 |              50.4 |              49.1 |              48.4 |              47.1 |              46.9 |
| 10:30                                |             47.6 |              50.1 |              49.0 |              48.2 |              46.9 |              47.1 |              46.0 |
| 10:45                                |             47.3 |              49.8 |              48.9 |              48.6 |              48.3 |              47.3 |              47.7 |
| 11:00                                |             47.9 |              48.5 |              47.9 |              47.2 |              47.3 |              47.4 |              47.7 |
| 11:15                                |             47.1 |              48.2 |              48.8 |              47.9 |              48.1 |              49.4 |              49.6 |
| 11:30                                |             49.1 |              48.6 |              49.7 |              49.9 |              49.4 |              49.2 |              49.8 |
| 11:45                                |             49.5 |              50.1 |              50.9 |              51.0 |              50.7 |              51.5 |              51.6 |
| 12:00                                |             47.9 |              48.8 |              48.3 |              49.6 |              50.6 |              50.0 |              49.4 |
| 12:15                                |             49.0 |              50.7 |              51.3 |              51.3 |              50.7 |              50.5 |              50.0 |
| 12:30                                |             48.4 |              50.9 |              50.5 |              50.9 |              50.7 |              50.4 |              50.7 |
| 12:45                                |             47.8 |              49.2 |              51.1 |              50.8 |              50.9 |              50.0 |              49.7 |
| 13:00                                |             48.6 |              50.9 |              52.2 |              51.7 |              51.5 |              51.1 |              49.7 |
| 13:15                                |             48.7 |              50.9 |              50.3 |              50.2 |              50.5 |              50.4 |              48.8 |
| 13:30                                |             49.2 |              50.9 |              51.5 |              52.7 |              51.0 |              51.7 |              50.2 |
| 13:45                                |             49.6 |              50.5 |              51.0 |              52.6 |              51.2 |              49.8 |              49.0 |
| 14:00                                |             49.9 |              51.2 |              50.6 |              49.6 |              48.8 |              48.9 |              48.5 |
| 14:15                                |             47.2 |              48.8 |              48.3 |              48.9 |              48.5 |              48.3 |              49.1 |
| 14:30                                |             46.5 |              47.9 |              48.6 |              48.1 |              47.9 |              48.2 |              47.8 |
| 14:45                                |             45.3 |              48.5 |              48.1 |              49.5 |              50.1 |              50.1 |              48.8 |
| 15:00                                |             44.6 |              48.5 |              48.0 |              47.9 |              45.7 |              45.0 |              44.0 |
| NEEDED, option, ordinary day         |             59.6 |              54.9 |              53.3 |              52.5 |              51.8 |              51.4 |              51.2 |
| NEEDED, option, expiry day           |             56.1 |              53.8 |              53.4 |              53.4 |              53.8 |              54.0 |              54.2 |
| one minute touched both, % of trades |              6.2 |               1.0 |               0.3 |               0.1 |               0.0 |               0.0 |               0.0 |

What this table says: 0 of 168 long cells make money after option costs at NIFTY 25,000 across every year, counting the trades that reach
neither level; the best is 13:30 at 0.08%, Rs -1 a trade. None clears the luck bar. The 5-point column sits low because a minute touching
both levels, 22% of 5-point trades at 09:20, is booked as a stop.

## Every entry time and size, short: how often the target is hit first, 2015-2026

One row is one entry time and one column one size; a cell is the short's hit rate in percent over 2015-2026, target first out of trades that
hit either level. A * marks a cell further above 50% than the luck bar of 3.5 wobbles. The last rows are what a bought option needs.

| entry time                           |   0.02% (~5 pts) |   0.04% (~10 pts) |   0.06% (~15 pts) |   0.08% (~20 pts) |   0.12% (~30 pts) |   0.16% (~40 pts) |   0.20% (~50 pts) |
|:-------------------------------------|-----------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| 09:20                                |             38.9 |              46.9 |              49.2 |              49.7 |              51.6 |              52.6 |             53.6* |
| 09:30                                |             44.6 |              50.0 |              51.8 |              51.9 |              51.6 |              52.4 |             53.4* |
| 09:45                                |             46.6 |              49.4 |              51.2 |              50.8 |              52.6 |              52.4 |              52.7 |
| 10:00                                |             47.3 |              49.7 |              50.3 |              50.9 |              52.2 |              52.6 |              53.1 |
| 10:15                                |             46.8 |              48.9 |              49.4 |              50.9 |              51.6 |              52.9 |              53.1 |
| 10:30                                |             47.2 |              49.2 |              50.8 |              51.8 |              53.1 |              52.9 |             54.0* |
| 10:45                                |             48.7 |              49.5 |              50.9 |              51.1 |              51.6 |              52.7 |              52.3 |
| 11:00                                |             48.5 |              50.8 |              51.9 |              52.7 |              52.7 |              52.5 |              52.2 |
| 11:15                                |             49.1 |              51.4 |              51.1 |              52.1 |              51.9 |              50.5 |              50.3 |
| 11:30                                |             47.3 |              50.8 |              50.2 |              50.0 |              50.5 |              50.8 |              50.1 |
| 11:45                                |             46.8 |              49.3 |              49.0 |              48.9 |              49.3 |              48.5 |              48.3 |
| 12:00                                |             48.7 |              50.7 |              51.5 |              50.4 |              49.4 |              50.0 |              50.5 |
| 12:15                                |             47.8 |              48.9 |              48.5 |              48.6 |              49.2 |              49.5 |              50.0 |
| 12:30                                |             47.4 |              48.6 |              49.3 |              49.0 |              49.2 |              49.6 |              49.3 |
| 12:45                                |             48.6 |              50.3 |              48.8 |              49.2 |              49.1 |              50.0 |              50.3 |
| 13:00                                |             46.9 |              48.5 |              47.5 |              48.3 |              48.4 |              48.8 |              50.3 |
| 13:15                                |             47.0 |              48.4 |              49.4 |              49.7 |              49.4 |              49.6 |              51.2 |
| 13:30                                |             45.7 |              48.5 |              48.2 |              47.2 |              49.0 |              48.3 |              49.8 |
| 13:45                                |             44.5 |              48.8 |              48.8 |              47.3 |              48.7 |              50.2 |              51.0 |
| 14:00                                |             44.3 |              48.0 |              49.3 |              50.3 |              51.1 |              51.1 |              51.5 |
| 14:15                                |             46.0 |              50.3 |              51.4 |              51.0 |              51.4 |              51.7 |              50.9 |
| 14:30                                |             46.6 |              50.9 |              51.0 |              51.8 |              52.1 |              51.8 |              52.2 |
| 14:45                                |             48.6 |              50.8 |              51.7 |              50.5 |              49.9 |              49.9 |              51.2 |
| 15:00                                |             45.9 |              50.1 |              51.8 |              51.9 |              54.2 |              55.0 |              56.0 |
| NEEDED, option, ordinary day         |             59.6 |              54.9 |              53.3 |              52.5 |              51.8 |              51.4 |              51.2 |
| NEEDED, option, expiry day           |             56.1 |              53.8 |              53.4 |              53.4 |              53.8 |              54.0 |              54.2 |
| one minute touched both, % of trades |              6.2 |               1.0 |               0.3 |               0.1 |               0.0 |               0.0 |               0.0 |

What this table says: 22 of 168 short cells make money after option costs at NIFTY 25,000 across every year, counting the trades that reach
neither level; the best is 09:20 at 0.20%, Rs +76 a trade. 3 clear the luck bar (10:30 at 0.20%, 09:20 at 0.20%, 09:30 at 0.20%). The
5-point column sits low because a minute touching both levels, 22% of 5-point trades at 09:20, is booked as a stop.

## Long minus short: the drift, with the same-minute rule cancelled

One row is one entry time; a cell is the long's hit rate minus the short's, in percentage points, 2015-2026. A positive number means the
index more often went up the distance first. The last row pools every entry time.

| entry time                           |   0.02% (~5 pts) |   0.04% (~10 pts) |   0.06% (~15 pts) |   0.08% (~20 pts) |   0.12% (~30 pts) |   0.16% (~40 pts) |   0.20% (~50 pts) |
|:-------------------------------------|-----------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| 09:20                                |             +0.2 |              +1.6 |              +0.2 |              +0.3 |              -3.2 |              -5.1 |              -7.3 |
| 09:30                                |             -3.2 |              -2.3 |              -4.2 |              -4.0 |              -3.4 |              -4.8 |              -6.8 |
| 09:45                                |             -1.8 |              +0.1 |              -2.8 |              -1.7 |              -5.3 |              -4.9 |              -5.5 |
| 10:00                                |             -1.2 |              -0.7 |              -0.9 |              -1.9 |              -4.3 |              -5.3 |              -6.2 |
| 10:15                                |             +1.5 |              +1.6 |              +0.9 |              -1.8 |              -3.2 |              -5.9 |              -6.3 |
| 10:30                                |             +0.5 |              +0.9 |              -1.8 |              -3.5 |              -6.2 |              -5.9 |              -8.0 |
| 10:45                                |             -1.4 |              +0.3 |              -2.0 |              -2.5 |              -3.3 |              -5.4 |              -4.6 |
| 11:00                                |             -0.7 |              -2.3 |              -3.9 |              -5.5 |              -5.5 |              -5.1 |              -4.5 |
| 11:15                                |             -1.9 |              -3.2 |              -2.3 |              -4.2 |              -3.7 |              -1.2 |              -0.7 |
| 11:30                                |             +1.8 |              -2.2 |              -0.5 |              -0.1 |              -1.1 |              -1.6 |              -0.3 |
| 11:45                                |             +2.7 |              +0.8 |              +1.9 |              +2.1 |              +1.5 |              +3.0 |              +3.3 |
| 12:00                                |             -0.8 |              -1.9 |              -3.2 |              -0.8 |              +1.2 |              -0.0 |              -1.1 |
| 12:15                                |             +1.2 |              +1.9 |              +2.8 |              +2.7 |              +1.5 |              +1.0 |              -0.0 |
| 12:30                                |             +1.0 |              +2.4 |              +1.3 |              +1.8 |              +1.5 |              +0.9 |              +1.4 |
| 12:45                                |             -0.8 |              -1.0 |              +2.3 |              +1.6 |              +1.8 |              +0.0 |              -0.6 |
| 13:00                                |             +1.7 |              +2.4 |              +4.7 |              +3.4 |              +3.1 |              +2.2 |              -0.5 |
| 13:15                                |             +1.6 |              +2.5 |              +0.9 |              +0.4 |              +1.1 |              +0.8 |              -2.3 |
| 13:30                                |             +3.5 |              +2.3 |              +3.3 |              +5.5 |              +2.0 |              +3.3 |              +0.4 |
| 13:45                                |             +5.1 |              +1.7 |              +2.3 |              +5.2 |              +2.5 |              -0.4 |              -2.0 |
| 14:00                                |             +5.6 |              +3.2 |              +1.3 |              -0.6 |              -2.3 |              -2.2 |              -2.9 |
| 14:15                                |             +1.3 |              -1.5 |              -3.1 |              -2.2 |              -2.9 |              -3.5 |              -1.8 |
| 14:30                                |             -0.1 |              -3.0 |              -2.4 |              -3.7 |              -4.2 |              -3.6 |              -4.4 |
| 14:45                                |             -3.3 |              -2.3 |              -3.7 |              -1.0 |              +0.2 |              +0.1 |              -2.4 |
| 15:00                                |             -1.3 |              -1.6 |              -3.8 |              -4.0 |              -8.5 |             -10.0 |             -12.1 |
| all entry times (luck-wobble by day) | +0.46 (+/- 0.39) |  -0.02 (+/- 0.39) |  -0.52 (+/- 0.43) |  -0.58 (+/- 0.50) |  -1.60 (+/- 0.67) |  -2.11 (+/- 0.83) |  -2.94 (+/- 0.99) |

What this table says: pooled over every time and size the long trails the short by 0.99 points, luck-wobble 0.49 (each day counted once,
since one day's trades move together). The short leads in the morning and most at 15:00, -12.1 points at 0.20%; from about 11:45 to 13:45
the long leads.

## The conditional search: 20 cells chosen on 2015-2019, graded once on 2020-2026

2,548 cells (entry time x size x condition, long and short counted once) had at least 300 resolved TRAIN trades. One row is one of the 20
with the largest TRAIN score, its side frozen there. The TEST bar, 4.03 wobbles, is what the best cell of the whole grid reaches on sign-
flipped paths 1 time in 20.

| TRAIN rank   |   entry time |            size |                       condition |   side, chosen on TRAIN |   TRAIN resolved trades |   TRAIN hit rate, % |   TRAIN distance from 50%, wobbles |   TEST resolved trades |   TEST hit rate, % |   TEST distance from 50%, wobbles |   above the TEST bar |   TEST hit rate needed after option costs, % |   the same, counting trades that reach neither level, % |   TEST rupees per trade after option costs |   t-stat |   PASS |
|:-------------|-------------:|----------------:|--------------------------------:|------------------------:|------------------------:|--------------------:|-----------------------------------:|-----------------------:|-------------------:|----------------------------------:|---------------------:|---------------------------------------------:|--------------------------------------------------------:|-------------------------------------------:|---------:|-------:|
| 1            |        15:00 | 0.12% (~30 pts) |            last 15 minutes down |                   short |                     400 |                64.0 |                              +5.60 |                    449 |               63.3 |                             +5.62 |                  yes |                                         51.7 |                                                    53.2 |                                       +101 |    +3.95 |   PASS |
| 2            |        10:30 | 0.20% (~50 pts) |            below the day's open |                   short |                     673 |                59.7 |                              +5.05 |                    790 |               52.9 |                             +1.64 |                   no |                                         52.4 |                                                    52.9 |                                         -1 |    -0.02 |      - |
| 3            |        10:30 | 0.16% (~40 pts) |            below the day's open |                   short |                     686 |                58.7 |                              +4.58 |                    811 |               51.2 |                             +0.67 |                   no |                                         52.5 |                                                    53.0 |                                        -40 |    -0.98 |      - |
| 4            |        15:00 | 0.12% (~30 pts) |            last 60 minutes down |                   short |                     419 |                61.1 |                              +4.54 |                    470 |               59.1 |                             +3.97 |                   no |                                         51.7 |                                                    53.6 |                                        +56 |    +2.21 |      - |
| 5            |        10:30 | 0.12% (~30 pts) |               not an expiry day |                   short |                    1122 |                56.5 |                              +4.36 |                   1241 |               50.1 |                             +0.09 |                   no |                                         52.0 |                                                    52.5 |                                        -41 |    -1.65 |      - |
| 6            |        14:15 | 0.16% (~40 pts) | middle third of the day's range |                   short |                     310 |                62.3 |                              +4.32 |                    349 |               51.0 |                             +0.37 |                   no |                                         51.6 |                                                    51.8 |                                        -14 |    -0.27 |      - |
| 7            |        13:30 | 0.08% (~20 pts) |                       every day |                    long |                    1218 |                56.2 |                              +4.30 |                   1567 |               50.0 |                             -0.03 |                   no |                                         53.1 |                                                    53.3 |                                        -38 |    -2.59 |      - |
| 8            |        10:00 | 0.20% (~50 pts) |            below the day's open |                   short |                     674 |                58.2 |                              +4.24 |                    838 |               50.5 |                             +0.28 |                   no |                                         52.1 |                                                    51.9 |                                        -39 |    -0.80 |      - |
| 9            |        13:00 | 0.12% (~30 pts) |                          gap up |                    long |                     634 |                58.4 |                              +4.21 |                    743 |               49.3 |                             -0.40 |                   no |                                         52.5 |                                                    51.8 |                                        -40 |    -1.31 |      - |
| 10           |        13:30 | 0.08% (~20 pts) |            last 15 minutes down |                    long |                     582 |                58.6 |                              +4.15 |                    771 |               52.4 |                             +1.33 |                   no |                                         53.0 |                                                    53.4 |                                        -11 |    -0.54 |      - |
| 11           |        10:30 | 0.20% (~50 pts) |               not an expiry day |                   short |                    1077 |                56.3 |                              +4.11 |                   1188 |               50.7 |                             +0.46 |                   no |                                         51.4 |                                                    51.8 |                                        -31 |    -0.77 |      - |
| 12           |        10:00 | 0.20% (~50 pts) |               not an expiry day |                   short |                    1091 |                56.2 |                              +4.09 |                   1202 |               49.5 |                             -0.35 |                   no |                                         51.4 |                                                    51.4 |                                        -53 |    -1.30 |      - |
| 13           |        13:00 | 0.08% (~20 pts) |            above the day's open |                    long |                     491 |                59.1 |                              +4.02 |                    740 |               48.8 |                             -0.66 |                   no |                                         53.1 |                                                    53.5 |                                        -53 |    -2.46 |      - |
| 14           |        10:15 | 0.16% (~40 pts) |            last 60 minutes down |                   short |                     609 |                58.1 |                              +4.01 |                    758 |               51.7 |                             +0.94 |                   no |                                         52.1 |                                                    52.5 |                                        -18 |    -0.43 |      - |
| 15           |        10:30 | 0.20% (~50 pts) |                       every day |                   short |                    1171 |                55.8 |                              +4.00 |                   1508 |               52.5 |                             +1.96 |                   no |                                         52.4 |                                                    52.7 |                                         -6 |    -0.17 |      - |
| 16           |        14:15 | 0.16% (~40 pts) |            below the day's open |                   short |                     606 |                58.1 |                              +3.98 |                    684 |               51.5 |                             +0.76 |                   no |                                         51.7 |                                                    51.5 |                                         -1 |    -0.03 |      - |
| 17           |        15:00 | 0.08% (~20 pts) |            last 15 minutes down |                   short |                     512 |                58.8 |                              +3.98 |                    609 |               59.1 |                             +4.50 |                  yes |                                         52.5 |                                                    52.7 |                                        +59 |    +3.00 |   PASS |
| 18           |        15:00 | 0.12% (~30 pts) |  lower third of the day's range |                   short |                     319 |                61.1 |                              +3.98 |                    350 |               61.1 |                             +4.17 |                  yes |                                         51.8 |                                                    53.3 |                                        +86 |    +2.71 |   PASS |
| 19           |        10:30 | 0.16% (~40 pts) |               not an expiry day |                   short |                    1110 |                55.9 |                              +3.96 |                   1222 |               50.2 |                             +0.11 |                   no |                                         51.6 |                                                    52.2 |                                        -46 |    -1.40 |      - |
| 20           |        13:00 | 0.08% (~20 pts) |                          gap up |                    long |                     641 |                57.7 |                              +3.91 |                    753 |               48.5 |                             -0.84 |                   no |                                         53.2 |                                                    53.0 |                                        -49 |    -2.39 |      - |

What this table says: 15 of 20 stayed on their TRAIN side of 50% on TEST, 3 cleared the bar of 4.03, and 4 made money after option costs; 3
did both. The money column counts every trade, including those that reach neither level.

The luck bars. On TRAIN the best real cell scored 5.60 against a TRAIN bar of 4.12; on TEST the bar is 4.03. Both come from 200 histories in
which each trade's path after entry was flipped up-for-down at random, which keeps every condition and removes any real lean.

With the Rs 30 cost of time instead of the measured Rs 54, the best TEST cell barely moves (needs 51.7%, makes Rs +101 a trade), because it
is held only minutes.

Added after the first run and not part of the grade: the column counting trades that reach neither level, the per-cell money in the grid
sentences, the passing cell's year table and money by outcome, its figure worked at NIFTY 25,000 and as a futures lot, and the real-price
split by expiry day.

## The passing cell, year by year: buy the put at 15:00 after the last 15 minutes fell, target and stop 0.12% (about 30 points)

One row is one calendar year of the test half, one lot, after option costs at that year's own index level. 'Reached a level' counts trades
that hit the target or the stop before 15:15.

| year   |   trades |   reached a level |   target first, % of those |   rupees per trade after option costs |   total for the year, Rs |
|:-------|---------:|------------------:|---------------------------:|--------------------------------------:|-------------------------:|
| 2020   |      115 |                87 |                       56.3 |                                   +10 |                   +1,191 |
| 2021   |      120 |                80 |                       63.7 |                                  +132 |                  +15,857 |
| 2022   |       94 |                74 |                       81.1 |                                  +335 |                  +31,483 |
| 2023   |      111 |                47 |                       63.8 |                                   +36 |                   +3,997 |
| 2024   |      138 |                81 |                       49.4 |                                   -53 |                   -7,273 |
| 2025   |      113 |                43 |                       69.8 |                                  +140 |                  +15,793 |
| 2026   |       44 |                37 |                       64.9 |                                  +296 |                  +13,045 |

What this table says: 6 of 7 years finished positive after option costs; the target came first in more than half of the resolved trades in 6
of 7 years.

Where the money goes: 284 trades hit the target and made Rs +787 each on average, 165 hit the stop and made Rs -849, and 286 reached neither
by 15:15 and made Rs -33. Expiry days: Rs -47 a trade on 162; other days Rs +143 on 573.

Not graded, added after the run: at today's index level the same record makes more, because the rupee target grows with the index and the
spread does not; worked at NIFTY 25,000, Rs +147 a trade (t 4.38, on the model's cost of time). As a futures lot, the instrument he does not
trade, the same trades make Rs -544 each at their own levels.

## What this is worth on the test capital

One row is a position size. A bought option needs its premium, not margin: about Rs 5,972 a lot at test-period levels. Risk-managed is the
most lots whose worst losing run on the test half stays at or under 20% of capital; all-in is the most the premium allows. Profit is the
test-half monthly average.

| size         |   lots |   premium paid, Rs |   profit per month, Rs |   worst single trade, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------:|-------------------:|-----------------------:|-------------------------:|-----------------------:|---------------------------------:|
| risk-managed |     10 |             59,715 |                 +9,623 |                  -12,159 |               -194,416 |                               19 |
| all-in       |    167 |            997,246 |               +160,698 |                 -203,057 |             -3,246,748 |                              325 |

What this table says: at 10 lots it makes about Rs +9,623 a month, 11.5% of capital a year, and the worst run on record cost Rs 194,416.
All-in at 167 lots the same run would cost 325% of capital.

## In his own units: literal points, 2023 to 2026-05

One row is one entry time and one column a fixed number of index points; a cell is the long's hit rate in percent, 828 days from 2023. The
last rows are what a bought option needs at NIFTY 25,000.

| entry time                           |   5 pts |   10 pts |   15 pts |   20 pts |   30 pts |   40 pts |   50 pts |
|:-------------------------------------|--------:|---------:|---------:|---------:|---------:|---------:|---------:|
| 09:20                                |    42.0 |     50.0 |     53.1 |     52.2 |     48.2 |     46.9 |     47.4 |
| 09:30                                |    44.2 |     49.4 |     49.0 |     51.3 |     49.0 |     47.7 |     47.8 |
| 09:45                                |    46.5 |     50.4 |     50.5 |     48.7 |     48.1 |     48.2 |     47.8 |
| 10:00                                |    44.1 |     49.6 |     50.2 |     52.4 |     48.5 |     48.6 |     48.4 |
| 10:15                                |    49.8 |     49.6 |     52.9 |     52.3 |     51.3 |     49.2 |     48.4 |
| 10:30                                |    50.4 |     51.6 |     49.6 |     50.5 |     48.4 |     48.0 |     48.8 |
| 10:45                                |    47.3 |     48.9 |     46.7 |     48.2 |     48.9 |     49.6 |     49.1 |
| 11:00                                |    43.7 |     47.0 |     48.4 |     46.9 |     46.6 |     49.2 |     49.0 |
| 11:15                                |    47.6 |     47.7 |     49.2 |     48.7 |     49.0 |     49.2 |     48.6 |
| 11:30                                |    48.7 |     51.2 |     51.9 |     49.9 |     50.1 |     50.0 |     49.0 |
| 11:45                                |    48.4 |     48.4 |     51.8 |     50.4 |     50.7 |     50.5 |     48.9 |
| 12:00                                |    46.1 |     47.2 |     48.7 |     50.4 |     49.3 |     49.7 |     48.4 |
| 12:15                                |    44.6 |     48.7 |     51.8 |     52.9 |     50.6 |     49.2 |     47.4 |
| 12:30                                |    49.8 |     51.8 |     50.4 |     50.5 |     48.7 |     49.2 |     48.3 |
| 12:45                                |    47.3 |     49.2 |     51.1 |     49.5 |     48.3 |     47.1 |     46.4 |
| 13:00                                |    44.9 |     49.8 |     51.1 |     47.6 |     49.1 |     48.9 |     47.6 |
| 13:15                                |    48.9 |     48.6 |     48.9 |     48.7 |     47.8 |     46.1 |     46.0 |
| 13:30                                |    47.8 |     47.7 |     49.8 |     49.4 |     47.3 |     47.3 |     47.4 |
| 13:45                                |    48.4 |     50.7 |     50.6 |     50.1 |     48.2 |     49.0 |     49.4 |
| 14:00                                |    50.6 |     50.0 |     48.4 |     47.3 |     47.5 |     47.8 |     48.3 |
| 14:15                                |    47.1 |     47.9 |     47.4 |     47.3 |     47.9 |     50.5 |     48.3 |
| 14:30                                |    42.5 |     45.8 |     46.2 |     49.1 |     48.7 |     48.8 |     48.7 |
| 14:45                                |    47.3 |     49.1 |     49.0 |     48.0 |     48.6 |     47.5 |     48.9 |
| 15:00                                |    45.7 |     49.2 |     47.3 |     47.7 |     48.5 |     49.5 |     45.9 |
| NEEDED, option, ordinary day         |    59.6 |     54.9 |     53.3 |     52.6 |     51.9 |     51.5 |     51.3 |
| NEEDED, option, expiry day           |    56.3 |     54.4 |     54.3 |     54.6 |     55.0 |     55.2 |     55.1 |
| one minute touched both, % of trades |     4.5 |      0.5 |      0.1 |      0.0 |      0.0 |      0.0 |      0.0 |

What this table says: 1 of 168 long cells make money after option costs at their own index levels since 2023, counting trades that reach
neither level; the best is 09:20 at 15 points, Rs +2 a trade, 53.1% on 828 resolved trades (luck-wobble 1.7). This table is description, not
a test.

One row is one entry time and one column a fixed number of index points; a cell is the short's hit rate in percent, 828 days from 2023. The
last rows are what a bought option needs at NIFTY 25,000.

| entry time                           |   5 pts |   10 pts |   15 pts |   20 pts |   30 pts |   40 pts |   50 pts |
|:-------------------------------------|--------:|---------:|---------:|---------:|---------:|---------:|---------:|
| 09:20                                |    42.6 |     47.1 |     46.3 |     47.8 |     51.8 |     53.1 |     52.6 |
| 09:30                                |    44.9 |     48.7 |     50.8 |     48.6 |     51.0 |     52.3 |     52.2 |
| 09:45                                |    45.5 |     48.8 |     49.3 |     51.3 |     51.9 |     51.8 |     52.2 |
| 10:00                                |    49.4 |     49.4 |     49.5 |     47.6 |     51.5 |     51.4 |     51.6 |
| 10:15                                |    45.8 |     49.9 |     47.1 |     47.7 |     48.7 |     50.8 |     51.6 |
| 10:30                                |    44.9 |     47.8 |     50.4 |     49.5 |     51.6 |     52.0 |     51.2 |
| 10:45                                |    49.3 |     50.8 |     53.3 |     51.8 |     51.1 |     50.4 |     50.9 |
| 11:00                                |    53.9 |     53.0 |     51.6 |     53.1 |     53.4 |     50.8 |     51.0 |
| 11:15                                |    50.4 |     52.1 |     50.7 |     51.3 |     51.0 |     50.8 |     51.4 |
| 11:30                                |    47.9 |     48.4 |     48.1 |     50.1 |     49.9 |     50.0 |     51.0 |
| 11:45                                |    48.9 |     51.3 |     48.2 |     49.6 |     49.3 |     49.5 |     51.1 |
| 12:00                                |    51.3 |     52.7 |     51.3 |     49.6 |     50.7 |     50.3 |     51.6 |
| 12:15                                |    51.9 |     50.8 |     47.9 |     46.9 |     49.4 |     50.8 |     52.6 |
| 12:30                                |    47.7 |     47.9 |     49.6 |     49.5 |     51.3 |     50.8 |     51.7 |
| 12:45                                |    51.0 |     50.5 |     48.7 |     50.5 |     51.7 |     52.9 |     53.6 |
| 13:00                                |    51.9 |     49.9 |     48.7 |     52.3 |     50.8 |     51.0 |     52.4 |
| 13:15                                |    48.9 |     51.3 |     51.1 |     51.3 |     52.2 |     53.9 |     54.0 |
| 13:30                                |    49.3 |     51.8 |     50.1 |     50.5 |     52.7 |     52.7 |     52.6 |
| 13:45                                |    48.6 |     49.2 |     49.4 |     49.9 |     51.8 |     51.0 |     50.6 |
| 14:00                                |    45.7 |     49.8 |     51.6 |     52.7 |     52.5 |     52.2 |     51.7 |
| 14:15                                |    49.0 |     51.6 |     52.4 |     52.7 |     52.1 |     49.5 |     51.7 |
| 14:30                                |    53.7 |     53.8 |     53.8 |     50.9 |     51.3 |     51.2 |     51.3 |
| 14:45                                |    49.8 |     50.5 |     50.8 |     52.0 |     51.4 |     52.5 |     51.1 |
| 15:00                                |    46.0 |     50.0 |     52.5 |     52.1 |     51.5 |     50.5 |     54.1 |
| NEEDED, option, ordinary day         |    59.6 |     54.9 |     53.3 |     52.6 |     51.9 |     51.5 |     51.3 |
| NEEDED, option, expiry day           |    56.3 |     54.4 |     54.3 |     54.6 |     55.0 |     55.2 |     55.1 |
| one minute touched both, % of trades |     4.5 |      0.5 |      0.1 |      0.0 |      0.0 |      0.0 |      0.0 |

What this table says: 12 of 168 short cells make money after option costs at their own index levels since 2023, counting trades that reach
neither level; the best is 09:20 at 40 points, Rs +40 a trade, 53.1% on 817 resolved trades (luck-wobble 1.7). This table is description,
not a test.

## Real option prices: the five best TEST cells, 2025-07 to 2026-06

One row is one of the five cells with the highest TEST score, traded on the workbook's real one-minute call and put prices. These days sit
mostly inside the test half, so this is a second price source, not a fresh period. The workbook holds only the 09:15 at-the-money strike on
most days, so a later entry buys an option already in or out of the money; the last-but-one column shows by how much.

| entry time   |            size |                      condition |   side |   trades on real prices |   index hit rate, % |   real option, Rs per trade after cost |   t-stat |   the model's figure on the same trades, Rs |   strike in the money at entry, points (median; the 09:15 strike) |   trades with an option bar missing |
|:-------------|----------------:|-------------------------------:|-------:|------------------------:|--------------------:|---------------------------------------:|---------:|--------------------------------------------:|------------------------------------------------------------------:|------------------------------------:|
| 15:00        | 0.12% (~30 pts) |           last 15 minutes down |  short |                     124 |                67.6 |                                   +136 |    +1.37 |                                        +196 |                                                               +23 |                                   3 |
| 15:00        | 0.08% (~20 pts) |           last 15 minutes down |  short |                     124 |                69.1 |                                   +102 |    +1.29 |                                        +173 |                                                               +23 |                                   3 |
| 15:00        | 0.12% (~30 pts) | lower third of the day's range |  short |                      98 |                64.8 |                                   +188 |    +1.44 |                                        +190 |                                                               +90 |                                   1 |
| 15:00        | 0.12% (~30 pts) |           last 60 minutes down |  short |                     127 |                62.7 |                                    +64 |    +0.65 |                                        +128 |                                                               +50 |                                   1 |
| 10:30        | 0.20% (~50 pts) |                      every day |  short |                     240 |                55.8 |                                    +96 |    +0.73 |                                        +132 |                                                                -3 |                                   3 |

What this table says: 5 of 5 made money on real prices, 713 trades averaging Rs +111 after cost, against the model's Rs +158 on the same
trades. One year is indicative only.

For the headline cell: 124 real trades made Rs +136 each where the model said Rs +196, a shortfall of Rs 61 a trade. On 27 expiry days real
Rs +278 against the model's Rs +146; on 97 other days real Rs +96 against Rs +210. The exit is at the minute's close, not at the level.

## Verdict

PASS on the registered rule. Row 51 needs a cell chosen on 2015-2019 to keep its side of 50% on 2020-26 beyond the luck bar AND make money
after option costs there. Buy the put at 15:00 after the last 15 minutes fell, target and stop 0.12% (about 30 points) scored 5.62 wobbles
against a bar of 4.03 and made Rs +101 a trade.

2 more passed: buy the put at 15:00 after the last 15 minutes fell, target and stop 0.08% (about 20 points) (4.50 wobbles, Rs +59 a trade);
buy the put at 15:00 with the index in the lower third of the day's range so far, target and stop 0.12% (about 30 points) (4.17 wobbles, Rs
+86 a trade).

NOT CONFIRMED as a tradeable edge. The lean is solid, the money is the model's: Rs +101 a trade at t 3.95. The one real-price year fell Rs
61 a trade short of the model, less than the test half's Rs 101 margin at its own index levels, and less than half of the Rs 147 it would
make at today's level.

The model puts the test half's profit on ordinary days (Rs +143 a trade there, Rs -47 on expiry days). On the 97 ordinary days of the real-
price year the put made Rs +96 a trade against the model's Rs +210, a gap of Rs 114, larger than that ordinary-day margin.

Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been measured.

The futures verdict differs: a futures lot pays about Rs 1,065 a round trip against about Rs 36 for an option, so it needs 74% at 0.12%
where the option needs about 52%.

What no table here prices: a day whose quotes at 15:00 sit wider than row 62's median, and the true fall in time value over the last
quarter-hour, especially on expiry day. File 52 measures the second.

## The three things to take away

1. Unconditionally, a 1:1 trade is close to a coin toss at every time and size: the largest distance from 50% is 4.1 luck-wobbles, and the
best unconditional cell makes Rs +76 a trade after option costs. NIFTY drifts down in the session, so the short wins 1.0 percentage points
more often.

2. A bought option needs 60% at 5 points and 51% at 50 on an ordinary day. At 5 points the measured spread is 8% of the target; charges and
the time value make up the rest of the bill, and a minute touching both levels is booked as a stop.

3. One lean holds. Buy the put at 15:00 after the last 15 minutes fell, target and stop 0.12% (about 30 points): the target came first 64%
of the time on 2015-19 and 63% on 2020-26. It passes, but its money is Rs +101 a trade at t 3.95. The next test is the real cost of time in
the last quarter-hour.

## Appendix: every cell of the full table, 2015-2026

One row is one entry time and size. 'Stops first' includes the minutes that touched both levels. The hit rate is targets first out of trades
that resolved before 15:15, with its luck-wobble; minutes are averaged over every trade.

| entry time   |            size |   trades |   timeouts at 15:15 |   one minute touched both |   long: targets first |   long: stops first |   long: hit rate, % +/- wobble |   short: targets first |   short: stops first |   short: hit rate, % +/- wobble |   average minutes to target, stop or 15:15 |
|:-------------|----------------:|---------:|--------------------:|--------------------------:|----------------------:|--------------------:|-------------------------------:|-----------------------:|---------------------:|--------------------------------:|-------------------------------------------:|
| 09:20        |  0.02% (~5 pts) |     2791 |                   0 |                       613 |                  1092 |                1699 |                   39.1 +/- 0.9 |                   1086 |                 1705 |                    38.9 +/- 0.9 |                                          1 |
| 09:20        | 0.04% (~10 pts) |     2791 |                   0 |                       131 |                  1352 |                1439 |                   48.4 +/- 0.9 |                   1308 |                 1483 |                    46.9 +/- 0.9 |                                          2 |
| 09:20        | 0.06% (~15 pts) |     2791 |                   0 |                        42 |                  1377 |                1414 |                   49.3 +/- 0.9 |                   1372 |                 1419 |                    49.2 +/- 0.9 |                                          3 |
| 09:20        | 0.08% (~20 pts) |     2791 |                   0 |                        11 |                  1394 |                1397 |                   49.9 +/- 0.9 |                   1386 |                 1405 |                    49.7 +/- 0.9 |                                          5 |
| 09:20        | 0.12% (~30 pts) |     2791 |                   0 |                         0 |                  1351 |                1440 |                   48.4 +/- 0.9 |                   1440 |                 1351 |                    51.6 +/- 0.9 |                                         12 |
| 09:20        | 0.16% (~40 pts) |     2791 |                  10 |                         0 |                  1319 |                1462 |                   47.4 +/- 0.9 |                   1462 |                 1319 |                    52.6 +/- 0.9 |                                         26 |
| 09:20        | 0.20% (~50 pts) |     2791 |                  35 |                         0 |                  1278 |                1478 |                   46.4 +/- 0.9 |                   1478 |                 1278 |                    53.6 +/- 0.9 |                                         46 |
| 09:30        |  0.02% (~5 pts) |     2790 |                   0 |                       389 |                  1156 |                1634 |                   41.4 +/- 0.9 |                   1245 |                 1545 |                    44.6 +/- 0.9 |                                          1 |
| 09:30        | 0.04% (~10 pts) |     2790 |                   0 |                        66 |                  1330 |                1460 |                   47.7 +/- 0.9 |                   1394 |                 1396 |                    50.0 +/- 0.9 |                                          2 |
| 09:30        | 0.06% (~15 pts) |     2790 |                   0 |                        19 |                  1327 |                1463 |                   47.6 +/- 0.9 |                   1444 |                 1346 |                    51.8 +/- 0.9 |                                          4 |
| 09:30        | 0.08% (~20 pts) |     2790 |                   0 |                         7 |                  1336 |                1454 |                   47.9 +/- 0.9 |                   1447 |                 1343 |                    51.9 +/- 0.9 |                                          6 |
| 09:30        | 0.12% (~30 pts) |     2790 |                   0 |                         3 |                  1346 |                1444 |                   48.2 +/- 0.9 |                   1441 |                 1349 |                    51.6 +/- 0.9 |                                         16 |
| 09:30        | 0.16% (~40 pts) |     2790 |                   7 |                         3 |                  1323 |                1460 |                   47.5 +/- 0.9 |                   1457 |                 1326 |                    52.4 +/- 0.9 |                                         31 |
| 09:30        | 0.20% (~50 pts) |     2790 |                  40 |                         1 |                  1281 |                1469 |                   46.6 +/- 1.0 |                   1468 |                 1282 |                    53.4 +/- 1.0 |                                         54 |
| 09:45        |  0.02% (~5 pts) |     2791 |                   0 |                       238 |                  1252 |                1539 |                   44.9 +/- 0.9 |                   1301 |                 1490 |                    46.6 +/- 0.9 |                                          1 |
| 09:45        | 0.04% (~10 pts) |     2791 |                   0 |                        31 |                  1381 |                1410 |                   49.5 +/- 0.9 |                   1379 |                 1412 |                    49.4 +/- 0.9 |                                          3 |
| 09:45        | 0.06% (~15 pts) |     2791 |                   0 |                        14 |                  1349 |                1442 |                   48.3 +/- 0.9 |                   1428 |                 1363 |                    51.2 +/- 0.9 |                                          5 |
| 09:45        | 0.08% (~20 pts) |     2791 |                   0 |                         4 |                  1370 |                1421 |                   49.1 +/- 0.9 |                   1417 |                 1374 |                    50.8 +/- 0.9 |                                          9 |
| 09:45        | 0.12% (~30 pts) |     2791 |                   0 |                         2 |                  1321 |                1470 |                   47.3 +/- 0.9 |                   1468 |                 1323 |                    52.6 +/- 0.9 |                                         21 |
| 09:45        | 0.16% (~40 pts) |     2791 |                  15 |                         1 |                  1319 |                1457 |                   47.5 +/- 0.9 |                   1456 |                 1320 |                    52.4 +/- 0.9 |                                         41 |
| 09:45        | 0.20% (~50 pts) |     2791 |                  59 |                         1 |                  1290 |                1442 |                   47.2 +/- 1.0 |                   1441 |                 1291 |                    52.7 +/- 1.0 |                                         65 |
| 10:00        |  0.02% (~5 pts) |     2791 |                   0 |                       187 |                  1285 |                1506 |                   46.0 +/- 0.9 |                   1319 |                 1472 |                    47.3 +/- 0.9 |                                          1 |
| 10:00        | 0.04% (~10 pts) |     2791 |                   0 |                        35 |                  1368 |                1423 |                   49.0 +/- 0.9 |                   1388 |                 1403 |                    49.7 +/- 0.9 |                                          3 |
| 10:00        | 0.06% (~15 pts) |     2791 |                   0 |                         7 |                  1379 |                1412 |                   49.4 +/- 0.9 |                   1405 |                 1386 |                    50.3 +/- 0.9 |                                          6 |
| 10:00        | 0.08% (~20 pts) |     2791 |                   0 |                         5 |                  1366 |                1425 |                   48.9 +/- 0.9 |                   1420 |                 1371 |                    50.9 +/- 0.9 |                                         11 |
| 10:00        | 0.12% (~30 pts) |     2791 |                   1 |                         1 |                  1334 |                1456 |                   47.8 +/- 0.9 |                   1455 |                 1335 |                    52.2 +/- 0.9 |                                         26 |
| 10:00        | 0.16% (~40 pts) |     2791 |                  21 |                         1 |                  1311 |                1459 |                   47.3 +/- 0.9 |                   1458 |                 1312 |                    52.6 +/- 0.9 |                                         48 |
| 10:00        | 0.20% (~50 pts) |     2791 |                  83 |                         1 |                  1270 |                1438 |                   46.9 +/- 1.0 |                   1437 |                 1271 |                    53.1 +/- 1.0 |                                         74 |
| 10:15        |  0.02% (~5 pts) |     2791 |                   0 |                       137 |                  1348 |                1443 |                   48.3 +/- 0.9 |                   1306 |                 1485 |                    46.8 +/- 0.9 |                                          2 |
| 10:15        | 0.04% (~10 pts) |     2791 |                   0 |                        17 |                  1409 |                1382 |                   50.5 +/- 0.9 |                   1365 |                 1426 |                    48.9 +/- 0.9 |                                          4 |
| 10:15        | 0.06% (~15 pts) |     2791 |                   0 |                         5 |                  1406 |                1385 |                   50.4 +/- 0.9 |                   1380 |                 1411 |                    49.4 +/- 0.9 |                                          7 |
| 10:15        | 0.08% (~20 pts) |     2791 |                   0 |                         2 |                  1369 |                1422 |                   49.1 +/- 0.9 |                   1420 |                 1371 |                    50.9 +/- 0.9 |                                         13 |
| 10:15        | 0.12% (~30 pts) |     2791 |                   5 |                         0 |                  1349 |                1437 |                   48.4 +/- 0.9 |                   1437 |                 1349 |                    51.6 +/- 0.9 |                                         31 |
| 10:15        | 0.16% (~40 pts) |     2791 |                  31 |                         0 |                  1299 |                1461 |                   47.1 +/- 1.0 |                   1461 |                 1299 |                    52.9 +/- 1.0 |                                         55 |
| 10:15        | 0.20% (~50 pts) |     2791 |                 102 |                         0 |                  1260 |                1429 |                   46.9 +/- 1.0 |                   1429 |                 1260 |                    53.1 +/- 1.0 |                                         81 |
| 10:30        |  0.02% (~5 pts) |     2790 |                   0 |                       145 |                  1329 |                1461 |                   47.6 +/- 0.9 |                   1316 |                 1474 |                    47.2 +/- 0.9 |                                          2 |
| 10:30        | 0.04% (~10 pts) |     2790 |                   0 |                        19 |                  1398 |                1392 |                   50.1 +/- 0.9 |                   1373 |                 1417 |                    49.2 +/- 0.9 |                                          4 |
| 10:30        | 0.06% (~15 pts) |     2790 |                   0 |                         6 |                  1367 |                1423 |                   49.0 +/- 0.9 |                   1417 |                 1373 |                    50.8 +/- 0.9 |                                          8 |
| 10:30        | 0.08% (~20 pts) |     2790 |                   0 |                         1 |                  1345 |                1445 |                   48.2 +/- 0.9 |                   1444 |                 1346 |                    51.8 +/- 0.9 |                                         15 |
| 10:30        | 0.12% (~30 pts) |     2790 |                   2 |                         1 |                  1307 |                1481 |                   46.9 +/- 0.9 |                   1480 |                 1308 |                    53.1 +/- 0.9 |                                         34 |
| 10:30        | 0.16% (~40 pts) |     2790 |                  38 |                         0 |                  1295 |                1457 |                   47.1 +/- 1.0 |                   1457 |                 1295 |                    52.9 +/- 1.0 |                                         58 |
| 10:30        | 0.20% (~50 pts) |     2790 |                 111 |                         0 |                  1233 |                1446 |                   46.0 +/- 1.0 |                   1446 |                 1233 |                    54.0 +/- 1.0 |                                         85 |
| 10:45        |  0.02% (~5 pts) |     2790 |                   0 |                       109 |                  1321 |                1469 |                   47.3 +/- 0.9 |                   1360 |                 1430 |                    48.7 +/- 0.9 |                                          2 |
| 10:45        | 0.04% (~10 pts) |     2790 |                   0 |                        18 |                  1390 |                1400 |                   49.8 +/- 0.9 |                   1382 |                 1408 |                    49.5 +/- 0.9 |                                          4 |
| 10:45        | 0.06% (~15 pts) |     2790 |                   0 |                         5 |                  1365 |                1425 |                   48.9 +/- 0.9 |                   1420 |                 1370 |                    50.9 +/- 0.9 |                                          9 |
| 10:45        | 0.08% (~20 pts) |     2790 |                   0 |                         6 |                  1357 |                1433 |                   48.6 +/- 0.9 |                   1427 |                 1363 |                    51.1 +/- 0.9 |                                         16 |
| 10:45        | 0.12% (~30 pts) |     2790 |                   6 |                         3 |                  1345 |                1439 |                   48.3 +/- 0.9 |                   1436 |                 1348 |                    51.6 +/- 0.9 |                                         36 |
| 10:45        | 0.16% (~40 pts) |     2790 |                  38 |                         1 |                  1301 |                1451 |                   47.3 +/- 1.0 |                   1450 |                 1302 |                    52.7 +/- 1.0 |                                         59 |
| 10:45        | 0.20% (~50 pts) |     2790 |                 132 |                         1 |                  1268 |                1390 |                   47.7 +/- 1.0 |                   1389 |                 1269 |                    52.3 +/- 1.0 |                                         86 |
| 11:00        |  0.02% (~5 pts) |     2791 |                   0 |                       100 |                  1336 |                1455 |                   47.9 +/- 0.9 |                   1355 |                 1436 |                    48.5 +/- 0.9 |                                          2 |
| 11:00        | 0.04% (~10 pts) |     2791 |                   0 |                        18 |                  1354 |                1437 |                   48.5 +/- 0.9 |                   1419 |                 1372 |                    50.8 +/- 0.9 |                                          5 |
| 11:00        | 0.06% (~15 pts) |     2791 |                   0 |                         5 |                  1338 |                1453 |                   47.9 +/- 0.9 |                   1448 |                 1343 |                    51.9 +/- 0.9 |                                         10 |
| 11:00        | 0.08% (~20 pts) |     2791 |                   0 |                         3 |                  1317 |                1474 |                   47.2 +/- 0.9 |                   1471 |                 1320 |                    52.7 +/- 0.9 |                                         17 |
| 11:00        | 0.12% (~30 pts) |     2791 |                   6 |                         1 |                  1316 |                1469 |                   47.3 +/- 0.9 |                   1468 |                 1317 |                    52.7 +/- 0.9 |                                         37 |
| 11:00        | 0.16% (~40 pts) |     2791 |                  56 |                         1 |                  1297 |                1438 |                   47.4 +/- 1.0 |                   1437 |                 1298 |                    52.5 +/- 1.0 |                                         61 |
| 11:00        | 0.20% (~50 pts) |     2791 |                 135 |                         1 |                  1268 |                1388 |                   47.7 +/- 1.0 |                   1387 |                 1269 |                    52.2 +/- 1.0 |                                         85 |
| 11:15        |  0.02% (~5 pts) |     2789 |                   0 |                       105 |                  1315 |                1474 |                   47.1 +/- 0.9 |                   1369 |                 1420 |                    49.1 +/- 0.9 |                                          2 |
| 11:15        | 0.04% (~10 pts) |     2789 |                   0 |                        11 |                  1344 |                1445 |                   48.2 +/- 0.9 |                   1434 |                 1355 |                    51.4 +/- 0.9 |                                          5 |
| 11:15        | 0.06% (~15 pts) |     2789 |                   0 |                         5 |                  1360 |                1429 |                   48.8 +/- 0.9 |                   1424 |                 1365 |                    51.1 +/- 0.9 |                                         11 |
| 11:15        | 0.08% (~20 pts) |     2789 |                   0 |                         2 |                  1335 |                1454 |                   47.9 +/- 0.9 |                   1452 |                 1337 |                    52.1 +/- 0.9 |                                         18 |
| 11:15        | 0.12% (~30 pts) |     2789 |                   8 |                         1 |                  1338 |                1443 |                   48.1 +/- 0.9 |                   1442 |                 1339 |                    51.9 +/- 0.9 |                                         38 |
| 11:15        | 0.16% (~40 pts) |     2789 |                  49 |                         2 |                  1353 |                1387 |                   49.4 +/- 1.0 |                   1385 |                 1355 |                    50.5 +/- 1.0 |                                         60 |
| 11:15        | 0.20% (~50 pts) |     2789 |                 139 |                         2 |                  1315 |                1335 |                   49.6 +/- 1.0 |                   1333 |                 1317 |                    50.3 +/- 1.0 |                                         82 |
| 11:30        |  0.02% (~5 pts) |     2790 |                   0 |                        99 |                  1371 |                1419 |                   49.1 +/- 0.9 |                   1320 |                 1470 |                    47.3 +/- 0.9 |                                          2 |
| 11:30        | 0.04% (~10 pts) |     2790 |                   0 |                        19 |                  1355 |                1435 |                   48.6 +/- 0.9 |                   1416 |                 1374 |                    50.8 +/- 0.9 |                                          5 |
| 11:30        | 0.06% (~15 pts) |     2790 |                   0 |                         4 |                  1386 |                1404 |                   49.7 +/- 0.9 |                   1400 |                 1390 |                    50.2 +/- 0.9 |                                         10 |
| 11:30        | 0.08% (~20 pts) |     2790 |                   0 |                         2 |                  1393 |                1397 |                   49.9 +/- 0.9 |                   1395 |                 1395 |                    50.0 +/- 0.9 |                                         18 |
| 11:30        | 0.12% (~30 pts) |     2790 |                   6 |                         2 |                  1375 |                1409 |                   49.4 +/- 0.9 |                   1407 |                 1377 |                    50.5 +/- 0.9 |                                         37 |
| 11:30        | 0.16% (~40 pts) |     2790 |                  62 |                         2 |                  1341 |                1387 |                   49.2 +/- 1.0 |                   1385 |                 1343 |                    50.8 +/- 1.0 |                                         59 |
| 11:30        | 0.20% (~50 pts) |     2790 |                 180 |                         1 |                  1301 |                1309 |                   49.8 +/- 1.0 |                   1308 |                 1302 |                    50.1 +/- 1.0 |                                         80 |
| 11:45        |  0.02% (~5 pts) |     2791 |                   0 |                       103 |                  1381 |                1410 |                   49.5 +/- 0.9 |                   1307 |                 1484 |                    46.8 +/- 0.9 |                                          2 |
| 11:45        | 0.04% (~10 pts) |     2791 |                   0 |                        15 |                  1399 |                1392 |                   50.1 +/- 0.9 |                   1377 |                 1414 |                    49.3 +/- 0.9 |                                          5 |
| 11:45        | 0.06% (~15 pts) |     2791 |                   0 |                         4 |                  1420 |                1371 |                   50.9 +/- 0.9 |                   1367 |                 1424 |                    49.0 +/- 0.9 |                                         11 |
| 11:45        | 0.08% (~20 pts) |     2791 |                   0 |                         3 |                  1423 |                1368 |                   51.0 +/- 0.9 |                   1365 |                 1426 |                    48.9 +/- 0.9 |                                         19 |
| 11:45        | 0.12% (~30 pts) |     2791 |                  12 |                         0 |                  1410 |                1369 |                   50.7 +/- 0.9 |                   1369 |                 1410 |                    49.3 +/- 0.9 |                                         38 |
| 11:45        | 0.16% (~40 pts) |     2791 |                  67 |                         1 |                  1402 |                1322 |                   51.5 +/- 1.0 |                   1321 |                 1403 |                    48.5 +/- 1.0 |                                         59 |
| 11:45        | 0.20% (~50 pts) |     2791 |                 183 |                         1 |                  1347 |                1261 |                   51.6 +/- 1.0 |                   1260 |                 1348 |                    48.3 +/- 1.0 |                                         80 |
| 12:00        |  0.02% (~5 pts) |     2791 |                   0 |                        96 |                  1336 |                1455 |                   47.9 +/- 0.9 |                   1359 |                 1432 |                    48.7 +/- 0.9 |                                          2 |
| 12:00        | 0.04% (~10 pts) |     2791 |                   0 |                        14 |                  1362 |                1429 |                   48.8 +/- 0.9 |                   1415 |                 1376 |                    50.7 +/- 0.9 |                                          5 |
| 12:00        | 0.06% (~15 pts) |     2791 |                   0 |                         5 |                  1349 |                1442 |                   48.3 +/- 0.9 |                   1437 |                 1354 |                    51.5 +/- 0.9 |                                         11 |
| 12:00        | 0.08% (~20 pts) |     2791 |                   1 |                         1 |                  1383 |                1407 |                   49.6 +/- 0.9 |                   1406 |                 1384 |                    50.4 +/- 0.9 |                                         18 |
| 12:00        | 0.12% (~30 pts) |     2791 |                  14 |                         0 |                  1405 |                1372 |                   50.6 +/- 0.9 |                   1372 |                 1405 |                    49.4 +/- 0.9 |                                         36 |
| 12:00        | 0.16% (~40 pts) |     2791 |                  79 |                         1 |                  1355 |                1357 |                   50.0 +/- 1.0 |                   1356 |                 1356 |                    50.0 +/- 1.0 |                                         56 |
| 12:00        | 0.20% (~50 pts) |     2791 |                 204 |                         1 |                  1279 |                1308 |                   49.4 +/- 1.0 |                   1307 |                 1280 |                    50.5 +/- 1.0 |                                         76 |
| 12:15        |  0.02% (~5 pts) |     2791 |                   0 |                        91 |                  1367 |                1424 |                   49.0 +/- 0.9 |                   1333 |                 1458 |                    47.8 +/- 0.9 |                                          2 |
| 12:15        | 0.04% (~10 pts) |     2791 |                   0 |                        11 |                  1416 |                1375 |                   50.7 +/- 0.9 |                   1364 |                 1427 |                    48.9 +/- 0.9 |                                          5 |
| 12:15        | 0.06% (~15 pts) |     2791 |                   0 |                         4 |                  1432 |                1359 |                   51.3 +/- 0.9 |                   1355 |                 1436 |                    48.5 +/- 0.9 |                                         10 |
| 12:15        | 0.08% (~20 pts) |     2791 |                   0 |                         3 |                  1432 |                1359 |                   51.3 +/- 0.9 |                   1356 |                 1435 |                    48.6 +/- 0.9 |                                         17 |
| 12:15        | 0.12% (~30 pts) |     2791 |                  19 |                         1 |                  1406 |                1366 |                   50.7 +/- 0.9 |                   1365 |                 1407 |                    49.2 +/- 0.9 |                                         35 |
| 12:15        | 0.16% (~40 pts) |     2791 |                  94 |                         0 |                  1362 |                1335 |                   50.5 +/- 1.0 |                   1335 |                 1362 |                    49.5 +/- 1.0 |                                         54 |
| 12:15        | 0.20% (~50 pts) |     2791 |                 244 |                         0 |                  1273 |                1274 |                   50.0 +/- 1.0 |                   1274 |                 1273 |                    50.0 +/- 1.0 |                                         72 |
| 12:30        |  0.02% (~5 pts) |     2790 |                   0 |                       117 |                  1350 |                1440 |                   48.4 +/- 0.9 |                   1323 |                 1467 |                    47.4 +/- 0.9 |                                          2 |
| 12:30        | 0.04% (~10 pts) |     2790 |                   0 |                        14 |                  1421 |                1369 |                   50.9 +/- 0.9 |                   1355 |                 1435 |                    48.6 +/- 0.9 |                                          5 |
| 12:30        | 0.06% (~15 pts) |     2790 |                   0 |                         5 |                  1410 |                1380 |                   50.5 +/- 0.9 |                   1375 |                 1415 |                    49.3 +/- 0.9 |                                         10 |
| 12:30        | 0.08% (~20 pts) |     2790 |                   2 |                         3 |                  1418 |                1370 |                   50.9 +/- 0.9 |                   1367 |                 1421 |                    49.0 +/- 0.9 |                                         16 |
| 12:30        | 0.12% (~30 pts) |     2790 |                  18 |                         1 |                  1406 |                1366 |                   50.7 +/- 0.9 |                   1365 |                 1407 |                    49.2 +/- 0.9 |                                         32 |
| 12:30        | 0.16% (~40 pts) |     2790 |                  92 |                         0 |                  1361 |                1337 |                   50.4 +/- 1.0 |                   1337 |                 1361 |                    49.6 +/- 1.0 |                                         50 |
| 12:30        | 0.20% (~50 pts) |     2790 |                 234 |                         0 |                  1296 |                1260 |                   50.7 +/- 1.0 |                   1260 |                 1296 |                    49.3 +/- 1.0 |                                         67 |
| 12:45        |  0.02% (~5 pts) |     2790 |                   0 |                       101 |                  1333 |                1457 |                   47.8 +/- 0.9 |                   1356 |                 1434 |                    48.6 +/- 0.9 |                                          2 |
| 12:45        | 0.04% (~10 pts) |     2790 |                   0 |                        14 |                  1374 |                1416 |                   49.2 +/- 0.9 |                   1402 |                 1388 |                    50.3 +/- 0.9 |                                          5 |
| 12:45        | 0.06% (~15 pts) |     2790 |                   0 |                         3 |                  1426 |                1364 |                   51.1 +/- 0.9 |                   1361 |                 1429 |                    48.8 +/- 0.9 |                                         10 |
| 12:45        | 0.08% (~20 pts) |     2790 |                   3 |                         2 |                  1415 |                1372 |                   50.8 +/- 0.9 |                   1370 |                 1417 |                    49.2 +/- 0.9 |                                         16 |
| 12:45        | 0.12% (~30 pts) |     2790 |                  30 |                         0 |                  1405 |                1355 |                   50.9 +/- 1.0 |                   1355 |                 1405 |                    49.1 +/- 1.0 |                                         32 |
| 12:45        | 0.16% (~40 pts) |     2790 |                 125 |                         0 |                  1333 |                1332 |                   50.0 +/- 1.0 |                   1332 |                 1333 |                    50.0 +/- 1.0 |                                         47 |
| 12:45        | 0.20% (~50 pts) |     2790 |                 292 |                         0 |                  1241 |                1257 |                   49.7 +/- 1.0 |                   1257 |                 1241 |                    50.3 +/- 1.0 |                                         63 |
| 13:00        |  0.02% (~5 pts) |     2791 |                   0 |                       124 |                  1357 |                1434 |                   48.6 +/- 0.9 |                   1310 |                 1481 |                    46.9 +/- 0.9 |                                          2 |
| 13:00        | 0.04% (~10 pts) |     2791 |                   0 |                        14 |                  1422 |                1369 |                   50.9 +/- 0.9 |                   1355 |                 1436 |                    48.5 +/- 0.9 |                                          5 |
| 13:00        | 0.06% (~15 pts) |     2791 |                   0 |                         6 |                  1458 |                1333 |                   52.2 +/- 0.9 |                   1327 |                 1464 |                    47.5 +/- 0.9 |                                          9 |
| 13:00        | 0.08% (~20 pts) |     2791 |                   2 |                         2 |                  1441 |                1348 |                   51.7 +/- 0.9 |                   1346 |                 1443 |                    48.3 +/- 0.9 |                                         15 |
| 13:00        | 0.12% (~30 pts) |     2791 |                  32 |                         3 |                  1421 |                1338 |                   51.5 +/- 1.0 |                   1335 |                 1424 |                    48.4 +/- 1.0 |                                         29 |
| 13:00        | 0.16% (~40 pts) |     2791 |                 139 |                         3 |                  1354 |                1298 |                   51.1 +/- 1.0 |                   1295 |                 1357 |                    48.8 +/- 1.0 |                                         44 |
| 13:00        | 0.20% (~50 pts) |     2791 |                 326 |                         0 |                  1226 |                1239 |                   49.7 +/- 1.0 |                   1239 |                 1226 |                    50.3 +/- 1.0 |                                         59 |
| 13:15        |  0.02% (~5 pts) |     2791 |                   0 |                       119 |                  1359 |                1432 |                   48.7 +/- 0.9 |                   1313 |                 1478 |                    47.0 +/- 0.9 |                                          2 |
| 13:15        | 0.04% (~10 pts) |     2791 |                   0 |                        18 |                  1422 |                1369 |                   50.9 +/- 0.9 |                   1351 |                 1440 |                    48.4 +/- 0.9 |                                          5 |
| 13:15        | 0.06% (~15 pts) |     2791 |                   0 |                         7 |                  1404 |                1387 |                   50.3 +/- 0.9 |                   1380 |                 1411 |                    49.4 +/- 0.9 |                                          9 |
| 13:15        | 0.08% (~20 pts) |     2791 |                   4 |                         3 |                  1398 |                1389 |                   50.2 +/- 0.9 |                   1386 |                 1401 |                    49.7 +/- 0.9 |                                         14 |
| 13:15        | 0.12% (~30 pts) |     2791 |                  52 |                         1 |                  1384 |                1355 |                   50.5 +/- 1.0 |                   1354 |                 1385 |                    49.4 +/- 1.0 |                                         27 |
| 13:15        | 0.16% (~40 pts) |     2791 |                 173 |                         0 |                  1320 |                1298 |                   50.4 +/- 1.0 |                   1298 |                 1320 |                    49.6 +/- 1.0 |                                         41 |
| 13:15        | 0.20% (~50 pts) |     2791 |                 373 |                         0 |                  1181 |                1237 |                   48.8 +/- 1.0 |                   1237 |                 1181 |                    51.2 +/- 1.0 |                                         54 |
| 13:30        |  0.02% (~5 pts) |     2790 |                   0 |                       141 |                  1374 |                1416 |                   49.2 +/- 0.9 |                   1275 |                 1515 |                    45.7 +/- 0.9 |                                          2 |
| 13:30        | 0.04% (~10 pts) |     2790 |                   0 |                        17 |                  1419 |                1371 |                   50.9 +/- 0.9 |                   1354 |                 1436 |                    48.5 +/- 0.9 |                                          4 |
| 13:30        | 0.06% (~15 pts) |     2790 |                   0 |                         8 |                  1437 |                1353 |                   51.5 +/- 0.9 |                   1345 |                 1445 |                    48.2 +/- 0.9 |                                          8 |
| 13:30        | 0.08% (~20 pts) |     2790 |                   5 |                         3 |                  1467 |                1318 |                   52.7 +/- 0.9 |                   1315 |                 1470 |                    47.2 +/- 0.9 |                                         12 |
| 13:30        | 0.12% (~30 pts) |     2790 |                  74 |                         1 |                  1384 |                1332 |                   51.0 +/- 1.0 |                   1331 |                 1385 |                    49.0 +/- 1.0 |                                         25 |
| 13:30        | 0.16% (~40 pts) |     2790 |                 208 |                         0 |                  1334 |                1248 |                   51.7 +/- 1.0 |                   1248 |                 1334 |                    48.3 +/- 1.0 |                                         37 |
| 13:30        | 0.20% (~50 pts) |     2790 |                 421 |                         0 |                  1189 |                1180 |                   50.2 +/- 1.0 |                   1180 |                 1189 |                    49.8 +/- 1.0 |                                         49 |
| 13:45        |  0.02% (~5 pts) |     2791 |                   0 |                       164 |                  1385 |                1406 |                   49.6 +/- 0.9 |                   1242 |                 1549 |                    44.5 +/- 0.9 |                                          2 |
| 13:45        | 0.04% (~10 pts) |     2791 |                   0 |                        20 |                  1409 |                1382 |                   50.5 +/- 0.9 |                   1362 |                 1429 |                    48.8 +/- 0.9 |                                          4 |
| 13:45        | 0.06% (~15 pts) |     2791 |                   0 |                         6 |                  1424 |                1367 |                   51.0 +/- 0.9 |                   1361 |                 1430 |                    48.8 +/- 0.9 |                                          8 |
| 13:45        | 0.08% (~20 pts) |     2791 |                   7 |                         4 |                  1463 |                1321 |                   52.6 +/- 0.9 |                   1317 |                 1467 |                    47.3 +/- 0.9 |                                         12 |
| 13:45        | 0.12% (~30 pts) |     2791 |                  90 |                         2 |                  1383 |                1318 |                   51.2 +/- 1.0 |                   1316 |                 1385 |                    48.7 +/- 1.0 |                                         24 |
| 13:45        | 0.16% (~40 pts) |     2791 |                 264 |                         0 |                  1258 |                1269 |                   49.8 +/- 1.0 |                   1269 |                 1258 |                    50.2 +/- 1.0 |                                         35 |
| 13:45        | 0.20% (~50 pts) |     2791 |                 521 |                         0 |                  1112 |                1158 |                   49.0 +/- 1.0 |                   1158 |                 1112 |                    51.0 +/- 1.0 |                                         45 |
| 14:00        |  0.02% (~5 pts) |     2791 |                   0 |                       162 |                  1392 |                1399 |                   49.9 +/- 0.9 |                   1237 |                 1554 |                    44.3 +/- 0.9 |                                          1 |
| 14:00        | 0.04% (~10 pts) |     2791 |                   0 |                        22 |                  1429 |                1362 |                   51.2 +/- 0.9 |                   1340 |                 1451 |                    48.0 +/- 0.9 |                                          4 |
| 14:00        | 0.06% (~15 pts) |     2791 |                   1 |                         4 |                  1411 |                1379 |                   50.6 +/- 0.9 |                   1375 |                 1415 |                    49.3 +/- 0.9 |                                          7 |
| 14:00        | 0.08% (~20 pts) |     2791 |                  12 |                         3 |                  1379 |                1400 |                   49.6 +/- 0.9 |                   1397 |                 1382 |                    50.3 +/- 0.9 |                                         11 |
| 14:00        | 0.12% (~30 pts) |     2791 |                 126 |                         3 |                  1301 |                1364 |                   48.8 +/- 1.0 |                   1361 |                 1304 |                    51.1 +/- 1.0 |                                         21 |
| 14:00        | 0.16% (~40 pts) |     2791 |                 339 |                         0 |                  1199 |                1253 |                   48.9 +/- 1.0 |                   1253 |                 1199 |                    51.1 +/- 1.0 |                                         32 |
| 14:00        | 0.20% (~50 pts) |     2791 |                 622 |                         0 |                  1053 |                1116 |                   48.5 +/- 1.1 |                   1116 |                 1053 |                    51.5 +/- 1.1 |                                         40 |
| 14:15        |  0.02% (~5 pts) |     2791 |                   0 |                       190 |                  1318 |                1473 |                   47.2 +/- 0.9 |                   1283 |                 1508 |                    46.0 +/- 0.9 |                                          2 |
| 14:15        | 0.04% (~10 pts) |     2791 |                   0 |                        23 |                  1363 |                1428 |                   48.8 +/- 0.9 |                   1405 |                 1386 |                    50.3 +/- 0.9 |                                          4 |
| 14:15        | 0.06% (~15 pts) |     2791 |                   3 |                         9 |                  1346 |                1442 |                   48.3 +/- 0.9 |                   1433 |                 1355 |                    51.4 +/- 0.9 |                                          7 |
| 14:15        | 0.08% (~20 pts) |     2791 |                  24 |                         3 |                  1352 |                1415 |                   48.9 +/- 1.0 |                   1412 |                 1355 |                    51.0 +/- 1.0 |                                         10 |
| 14:15        | 0.12% (~30 pts) |     2791 |                 175 |                         1 |                  1270 |                1346 |                   48.5 +/- 1.0 |                   1345 |                 1271 |                    51.4 +/- 1.0 |                                         19 |
| 14:15        | 0.16% (~40 pts) |     2791 |                 433 |                         0 |                  1138 |                1220 |                   48.3 +/- 1.0 |                   1220 |                 1138 |                    51.7 +/- 1.0 |                                         28 |
| 14:15        | 0.20% (~50 pts) |     2791 |                 752 |                         0 |                  1001 |                1038 |                   49.1 +/- 1.1 |                   1038 |                 1001 |                    50.9 +/- 1.1 |                                         35 |
| 14:30        |  0.02% (~5 pts) |     2791 |                   0 |                       191 |                  1298 |                1493 |                   46.5 +/- 0.9 |                   1302 |                 1489 |                    46.6 +/- 0.9 |                                          1 |
| 14:30        | 0.04% (~10 pts) |     2791 |                   0 |                        32 |                  1338 |                1453 |                   47.9 +/- 0.9 |                   1421 |                 1370 |                    50.9 +/- 0.9 |                                          3 |
| 14:30        | 0.06% (~15 pts) |     2791 |                  15 |                        10 |                  1350 |                1426 |                   48.6 +/- 0.9 |                   1416 |                 1360 |                    51.0 +/- 0.9 |                                          6 |
| 14:30        | 0.08% (~20 pts) |     2791 |                  47 |                         4 |                  1319 |                1425 |                   48.1 +/- 1.0 |                   1421 |                 1323 |                    51.8 +/- 1.0 |                                          9 |
| 14:30        | 0.12% (~30 pts) |     2791 |                 269 |                         1 |                  1208 |                1314 |                   47.9 +/- 1.0 |                   1313 |                 1209 |                    52.1 +/- 1.0 |                                         17 |
| 14:30        | 0.16% (~40 pts) |     2791 |                 610 |                         0 |                  1051 |                1130 |                   48.2 +/- 1.1 |                   1130 |                 1051 |                    51.8 +/- 1.1 |                                         24 |
| 14:30        | 0.20% (~50 pts) |     2791 |                 942 |                         0 |                   884 |                 965 |                   47.8 +/- 1.2 |                    965 |                  884 |                    52.2 +/- 1.2 |                                         29 |
| 14:45        |  0.02% (~5 pts) |     2791 |                   0 |                       170 |                  1264 |                1527 |                   45.3 +/- 0.9 |                   1357 |                 1434 |                    48.6 +/- 0.9 |                                          1 |
| 14:45        | 0.04% (~10 pts) |     2791 |                   2 |                        21 |                  1352 |                1437 |                   48.5 +/- 0.9 |                   1416 |                 1373 |                    50.8 +/- 0.9 |                                          3 |
| 14:45        | 0.06% (~15 pts) |     2791 |                  33 |                         5 |                  1326 |                1432 |                   48.1 +/- 1.0 |                   1427 |                 1331 |                    51.7 +/- 1.0 |                                          6 |
| 14:45        | 0.08% (~20 pts) |     2791 |                 120 |                         2 |                  1321 |                1350 |                   49.5 +/- 1.0 |                   1348 |                 1323 |                    50.5 +/- 1.0 |                                          9 |
| 14:45        | 0.12% (~30 pts) |     2791 |                 506 |                         1 |                  1144 |                1141 |                   50.1 +/- 1.0 |                   1140 |                 1145 |                    49.9 +/- 1.0 |                                         15 |
| 14:45        | 0.16% (~40 pts) |     2791 |                 925 |                         0 |                   934 |                 932 |                   50.1 +/- 1.2 |                    932 |                  934 |                    49.9 +/- 1.2 |                                         19 |
| 14:45        | 0.20% (~50 pts) |     2791 |                1304 |                         0 |                   726 |                 761 |                   48.8 +/- 1.3 |                    761 |                  726 |                    51.2 +/- 1.3 |                                         22 |
| 15:00        |  0.02% (~5 pts) |     2791 |                   0 |                       264 |                  1246 |                1545 |                   44.6 +/- 0.9 |                   1281 |                 1510 |                    45.9 +/- 0.9 |                                          1 |
| 15:00        | 0.04% (~10 pts) |     2791 |                  28 |                        40 |                  1340 |                1423 |                   48.5 +/- 1.0 |                   1383 |                 1380 |                    50.1 +/- 1.0 |                                          2 |
| 15:00        | 0.06% (~15 pts) |     2791 |                 190 |                         5 |                  1248 |                1353 |                   48.0 +/- 1.0 |                   1348 |                 1253 |                    51.8 +/- 1.0 |                                          4 |
| 15:00        | 0.08% (~20 pts) |     2791 |                 446 |                         3 |                  1124 |                1221 |                   47.9 +/- 1.0 |                   1218 |                 1127 |                    51.9 +/- 1.0 |                                          6 |
| 15:00        | 0.12% (~30 pts) |     2791 |                1076 |                         2 |                   784 |                 931 |                   45.7 +/- 1.2 |                    929 |                  786 |                    54.2 +/- 1.2 |                                          9 |
| 15:00        | 0.16% (~40 pts) |     2791 |                1587 |                         0 |                   542 |                 662 |                   45.0 +/- 1.4 |                    662 |                  542 |                    55.0 +/- 1.4 |                                         11 |
| 15:00        | 0.20% (~50 pts) |     2791 |                1970 |                         0 |                   361 |                 460 |                   44.0 +/- 1.7 |                    460 |                  361 |                    56.0 +/- 1.7 |                                         13 |

What this table says: 468,825 trades per side in all; timeouts are rare at the small sizes and common late in the day at the large ones.
